"""Command line entry point: python -m dsloader <command> ..."""

import argparse
import collections
import itertools
import os
import sys
from contextlib import ExitStack
from typing import Optional

from . import textlog, values
from .guestmem import GuestMemory, locate, text_bytes
from .layout import Layout
from .process import FileMemory, ProcessMemory, find_dosbox_processes, is_dosbox_x, memory_file
from .savefile import load_party
from .search import OPS, SearchSession
from .files import find_file

DEFAULT_LAYOUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              "layouts", "shattered_lands.json")
SEARCH_FILE = ".dsloader-search.json"


class CliError(Exception):
    pass


def connect(args, started: Optional[int] = None) -> GuestMemory:
    """DOSBox's guest memory: in the process --pid names, else in STARTED (the pid of the DOSBox,
    or recompiled program, this Loader started: another DOSBox running beside it doesn't matter),
    else in the game started from this folder earlier if it still runs in DOSBox-X, else in the
    only DOSBox running (of several, the only one of the Options tab's engine: a DOSBox-X beside
    a DOSBox 0.74 is not taken for it, nor the other way). A game in DOSBox-X is read through its
    memory file (process.FileMemory), found by its process (launch.game_memory_file); the
    environment's DSLOADER_MEMORY_FILE names one outright (the playtest kit's)."""
    from . import launch
    pid = args.pid if args.pid is not None else started
    host_base = None if args.host_base is None else values.parse_int(args.host_base)
    if memory_file():
        return _located_file(memory_file(), pid or 0)
    if pid is None:
        pid, memory = launch.memory_game()
        if pid:
            return _located_file(memory, pid)
        pid = _the_dosbox(find_dosbox_processes(), launch.dosboxx.engine(launch.load_settings()))
    memory = launch.game_memory_file(pid) if host_base is None else ""
    if memory:
        return _located_file(memory, pid)
    return _located(pid, host_base)


def _the_dosbox(found, engine: str) -> int:
    """The one DOSBox of FOUND ((pid, name) each) to read: the only one; of several, the only one
    that is the ENGINE's kind (DOSBox-X, or not). CliError when there is none, or no telling."""
    from .dosboxx import DOSBOX_X
    if not found:
        raise CliError("No game is running. Start one with its Play button, top left.")
    mine = [(p, n) for p, n in found if is_dosbox_x(n) == (engine == DOSBOX_X)]
    if len(found) > 1 and len(mine) != 1:
        listing = ", ".join(f"{p} ({n})" for p, n in found)
        raise CliError(f"Several DOSBox processes are running: {listing}. Pick one with --pid.")
    return (mine or found)[0][0]


def _located_file(path: str, pid: int) -> GuestMemory:
    """The guest memory in DOSBox-X's memory file PATH (PID its process, 0 if not known)."""
    proc = FileMemory(path, pid)
    try:
        return locate(proc)
    except BaseException:
        proc.close()
        raise


def _located(pid: int, host_base=None) -> GuestMemory:
    """DOSBox's guest memory in process PID; the process handle closed again if it isn't found."""
    proc = ProcessMemory(pid)
    try:
        return locate(proc, host_base)
    except BaseException:
        proc.close()
        raise


def count(text: str) -> int:
    """A count given on the command line (--limit, --context, --range): 0 or more. A negative one
    dropped the last hit (--limit -1) or showed none of a hit's bytes (#771)."""
    n = int(text)
    if n < 0:
        raise argparse.ArgumentTypeError(f"{n} is less than 0")
    return n


def hexdump(data: bytes, start: int) -> str:
    lines = []
    for row in range(0, len(data), 16):
        chunk = data[row:row + 16]
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"{start + row:08x}  {' '.join(f'{b:02x}' for b in chunk):<48} {text}")
    return "\n".join(lines)


def cmd_processes(args) -> None:
    found = find_dosbox_processes()
    if not found:
        print("No DOSBox processes found.")
    for pid, name in found:
        try:
            from . import launch
            memory = launch.game_memory_file(pid)
            guest = _located_file(memory, pid) if memory else _located(pid)
            where = f"in its memory file {memory}" if memory else f"at host {guest.base:#x}"
            print(f"{pid:>7}  {name}  guest RAM: {guest.size // (1024 * 1024)} MB {where}")
            guest.proc.close()
        except Exception as e:
            print(f"{pid:>7}  {name}  ({e})")


def cmd_find_text(args) -> None:
    try:  # (a letter the game lacks: refused before reading, not searched as "?", #771)
        pattern = text_bytes(args.text)
    except ValueError as e:
        raise CliError(str(e)) from None
    guest = connect(args)
    data = guest.snapshot()
    hits = guest.find(pattern, ignore_case=not args.case_sensitive, data=data)
    print(f"{len(hits)} match(es) for {args.text!r}")
    for addr in hits[:args.limit]:
        print(f"\n== {addr:#x}")
        start = max(addr - args.context, 0)
        print(hexdump(data[start:addr + len(pattern) + args.context], start))  # (the match whole: #710)


def cmd_dump(args) -> None:
    guest = connect(args)
    addr = values.parse_int(args.address)
    print(hexdump(guest.read(addr, values.parse_int(args.length)), max(addr, 0)))  # (read clips below 0: labelled as read, #711)


def _print_candidates(session: SearchSession, limit: int) -> None:
    print(f"{len(session.candidates)} candidate(s)")
    for addr, v in itertools.islice(session.candidates.items(), limit):  # (only the rows shown: #788)
        print(f"  {addr:#010x}  {v}")


def cmd_search(args) -> None:
    guest = connect(args)
    lo, hi = 0, None
    if args.near is not None:
        near = values.parse_int(args.near)
        lo, hi = near - args.range, near + args.range + 1  # (the right-hand byte too: HI is exclusive, #778)
    session = SearchSession.start(guest.snapshot(), args.type, values.parse_int(args.value), lo, hi)
    session.save(SEARCH_FILE)
    _print_candidates(session, args.limit)


def cmd_next(args) -> None:
    if not os.path.exists(SEARCH_FILE):
        raise CliError("No search in progress. Start one with the 'search' command.")
    session = SearchSession.load(SEARCH_FILE)
    guest = connect(args)
    op, value = args.condition, None
    if op not in OPS:
        op, value = "eq", values.parse_int(args.condition)
        try:
            values.encode(value, session.vtype)  # (a value the search's type can't hold: refused, the candidates kept, #780)
        except ValueError as e:
            raise CliError(str(e)) from None
    session.refine(guest.snapshot(), op, value)
    session.save(SEARCH_FILE)
    _print_candidates(session, args.limit)


def cmd_save(args) -> None:
    from . import namedsaves
    layout = Layout.load(args.layout)
    if namedsaves.is_wotr_save(args.file):  # (Wake of the Ravager's: its records' sizes and places)
        mem, layout = _sequel_party(args.file, layout)
    else:
        mem = load_party(args.file, layout)
    slots = [layout.decode_slot(i, mem.read) for i in range(layout.count)]
    slots = [s for s in slots if s[0]]
    if not slots:
        raise CliError("No party members found in this save.")
    rows = [("Name", [s[0] for s in slots])]
    rows += [(label, [s[2][i][1] for s in slots]) for i, (label, _) in enumerate(slots[0][2])]
    width = max(len(label) for label, _ in rows) + 2
    cols = [max(len(r[1][c]) for r in rows) + 2 for c in range(len(slots))]
    for label, cells in rows:
        print(label.ljust(width) + "".join(cell.ljust(w) for cell, w in zip(cells, cols)))


def _sequel_party(path: str, sl_layout: Layout):
    """A Wake of the Ravager save's party and the layout to read it with, as cmd_save reads Shattered Lands':
    the sequel's layout (ravlog.apply_layout, and the window's party layout made from Shattered Lands'
    SL_LAYOUT, ravlog.window_layout), its sheets made the Loader's 48h first if the game wrote them 42h
    (ravager.resized_chunks)."""
    from . import gff, ravager, ravlog
    from .savefile import party_from_chunks
    ravlog.apply_layout()
    layout = Layout(ravlog.window_layout(sl_layout.raw), sl_layout.path)
    with open(path, "rb") as f:
        chunks = gff.read_gff(f.read())
    chunks.update(ravager.resized_chunks(chunks, ravager.SHEET_SIZE))
    return party_from_chunks(chunks, layout, path), layout


def cmd_checks(args) -> None:
    from . import gpl, launch
    if args.game_dir:  # (the folder given is the one checked, never a remembered one in its place: #708)
        if not os.path.isdir(args.game_dir):
            raise CliError(f"No folder {args.game_dir}.")
        game_dir = os.path.abspath(args.game_dir)
    else:
        game_dir = launch.find_game_dir()
        if game_dir is None:
            raise CliError("Can't find the game folder; pass --game-dir.")
    path = find_file(game_dir, "GPLDATA.GFF")
    if path is None:
        raise CliError(f"No GPLDATA.GFF in {game_dir}.")
    with open(path, "rb") as f:
        scripts, field_types = gpl.load_scripts(f.read())
    for c in gpl.checks(scripts, field_types):
        bonus = "" if c.bonus is None else f", bonus {c.bonus:+d}"
        print(f"{c.script} at {c.at:X}h: {c.what} ({c.kind} check), {c.who}{bonus}")
        if c.text:
            print("    " + " / ".join(t.strip() for t in c.text if t.strip())[:300])


def cmd_dicelog(args) -> None:
    from .launch import GameBusy, hold_game, locks_kept, release_game, say
    try:  # (told at once where another Loader has the game; else not held till there is one: _follow_once)
        hold_game("the dicelog command")
    except GameBusy as e:
        raise CliError(str(e)) from None
    release_game()
    try:
        with locks_kept(say):
            _follow(args)
    finally:
        release_game()


def _follow(args) -> None:
    """cmd_dicelog's work: the dice log printed as the game runs; DOSBox gone or unreadable
    (ProcessError), said and waited for again, as the window does, not a bare error."""
    import time
    from .launch import release_game
    from .process import ProcessError
    while True:
        try:
            _follow_once(args)
            return
        except ProcessError as e:
            print(f"DOSBox can't be read any more ({e}). Waiting for it...", flush=True)
            release_game()  # (the game has ended, or is about to: any Loader may start one while this waits)
            time.sleep(2)


def _follow_once(args) -> None:
    import time
    from . import folderlock, following, launch, ravlog
    from .guestmem import GuestMemoryError
    from .launch import SettingsUnreadable, add_learned_speakers, load_settings, set_pickpocketed
    while True:  # DOSBox may still be starting
        try:
            guest = connect(args)
            break
        except (CliError, GuestMemoryError) as e:
            print(f"{e} Waiting...", flush=True)
            time.sleep(2)
    with ExitStack() as connection:
        connection.callback(guest.proc.close)
        try:  # (one Loader at a time follows the game, from this folder or another: two would both make its changes)
            launch.hold_game("the dicelog command")
            lost = folderlock.follow(guest.proc.pid, "the dicelog command")
        except launch.GameBusy as e:
            raise CliError(str(e)) from None
        except OSError as e:
            raise CliError(f"The folder of the game that runs can't be read now ({e}). Run this command again.") from None
        if lost:
            launch.say(lost)
        while True:  # (read strictly: one held elsewhere isn't the defaults, every rule on, no pockets tried)
            try:
                settings = load_settings(strict=True)
                break
            except SettingsUnreadable as e:
                print(f"{e.strerror}. Waiting...", flush=True)
                time.sleep(1)
        log = None

        def let_go() -> None:
            if log is not None:
                try:
                    log.detach()
                finally:
                    log.close(stats_timeout=None)
        connection.callback(let_go)

        def new_log():
            nonlocal log
            log = ravlog.make(guest, record_everything=args.raw)  # (Wake of the Ravager's when its helper is loaded)
            following.prepare(log, settings)
            return log

        def attach() -> None:
            nonlocal log
            waiting = False
            while True:
                log = following.log_for(guest, log, new_log)
                attached, said = following.try_attach(log)
                if attached:
                    print(said, "Press Ctrl+C to stop.", flush=True)
                    return
                if not waiting:
                    print(f"{said} Waiting...", flush=True)
                    waiting = True
                time.sleep(1)

        saves = following.NamedSaves()
        try:
            attach()
            while True:
                if following.restarted(log):
                    print("The game restarted; attaching again.", flush=True)
                    attach()
                made, not_copied = saves.look(lambda: launch.running_dir(False), lambda: launch.running_dir(True))
                for name in made:
                    print(f"(Save copied to Named saves: {name})", flush=True)
                if not_copied:
                    print(f"({not_copied})", flush=True)
                for line in log.lines(show_all=args.all):
                    print(line, flush=True)
                learned, _ = log.save_learned(add_learned_speakers, set_pickpocketed)  # (one refused: next pass)
                if log.follow_switches():
                    print(f"(settings.json changed: quick save keys {'on' if log.quicksave.keys else 'off'}, "
                          f"autosave {'on' if log.quicksave.auto else 'off'})", flush=True)
                for portrait, name in learned.items():
                    print(f"(Portrait {portrait} is {name})", flush=True)
                for entry in log.take_dialogue():
                    if entry.chosen:
                        print(f"    > {entry.chosen}", flush=True)
                        continue
                    print(f"[{log.speaker(entry.portrait, log.area(), entry)}] {textlog.shown(entry.text)}", flush=True)
                    if entry.title:
                        print(f"    ({entry.title})", flush=True)
                    for n, reply in enumerate(entry.replies, 1):
                        print(f"    {n}. {reply}", flush=True)
                time.sleep(0.02)
        except KeyboardInterrupt:
            pass


def _game_dir(args) -> str:
    """The game folder: remembered, found, or asked for (and then remembered)."""
    from . import launch
    _engine_args(args)  # (the recompiled program first: with it the game folder needs no DOSBox)
    given = getattr(args, "game_dir", None)
    if given and not launch.is_game_dir(given):  # (never a remembered copy, with its own saves, in its place: #712)
        raise CliError(f"{given} has no {launch.game_dir_wanted()}.")
    if given and not launch.is_sl_dir(given):
        raise CliError(f"{launch.why_not_sl(given)}, or start the sequel with --ravager.")
    game_dir = launch.find_game_dir(given)
    if game_dir is None:
        import tkinter
        from tkinter import filedialog
        root = tkinter.Tk()
        root.withdraw()
        game_dir = filedialog.askdirectory(title="Where is Dark Sun: Shattered Lands installed?")
        root.destroy()
        if not game_dir:
            raise CliError("No game folder chosen.")
        if not launch.is_sl_dir(game_dir):
            raise CliError(f"{launch.why_not_sl(game_dir)}.")
    _remember(args, game_dir=os.path.abspath(game_dir))
    return os.path.abspath(game_dir)


def _remember(args, **more) -> None:
    """Save --window-scale and --fullscreen/--windowed (and `more`) to settings.json before the
    start, for either game: launch() reads the window from there."""
    from . import launch
    if getattr(args, "window_scale", None):
        more["window_scale"] = args.window_scale
    if getattr(args, "fullscreen", None) is not None:
        more["fullscreen"] = args.fullscreen
    launch.update_settings(more)


def _engine_args(args) -> None:
    """--recompiled PROGRAM: remembered, and this start uses it whatever engine the Options tab
    chose (Dark Sun Recompiled's own picker starts the mod this way, so that the Loader is there to
    switch on its rules, kits, shadows and the rest: launch.RECOMPILED_NOW); --dosbox: not again."""
    from . import launch
    if getattr(args, "recompiled", None):
        program = os.path.abspath(args.recompiled)
        if not os.path.isfile(program):
            raise CliError(f"{program} is not there; give the path of Dark Sun Recompiled's program (dsun.exe).")
        launch.update_settings({"recompiled": program})
        launch.RECOMPILED_NOW = program
    elif getattr(args, "dosbox", False):
        launch.update_settings({"recompiled": False})   # (also not the one found beside the mod)


def _ravager_dir(args) -> Optional[str]:
    """With --ravager: Wake of the Ravager's folder (given, chosen on the Options tab, or found);
    None without it."""
    if getattr(args, "ravager", None) is None:
        return None
    if args.ravager is not True and not args.ravager.strip():  # (an empty "$folder": not Shattered Lands, #832)
        raise CliError("--ravager was given an empty folder: give Wake of the Ravager's folder, or --ravager "
                       "alone to find it.")
    from . import bothgames, launch, ravager
    _engine_args(args)
    given = None if args.ravager is True else args.ravager
    folder = ravager.find_dir(launch.load_settings().get("game_dir"), given)
    if folder is None and given is None and bothgames.find(bothgames.WOTR, launch.sl_files_dir()) is None:
        if not bothgames.ask(bothgames.WOTR):  # (as _game_dir asks for Shattered Lands')
            raise CliError("No game folder chosen.")
        folder = ravager.find_dir()
    if folder is None:
        raise CliError(f"Wake of the Ravager (GOG 1.1, DSUN.EXE {ravager.WOTR_SIZE:,} bytes) isn't "
                       f"{'in ' + given if given else 'found'}: give its folder, --ravager FOLDER.")
    # (the window options, as Shattered Lands' _game_dir saves them; its game_dir as given beside --ravager, else left alone)
    shattered = getattr(args, "game_dir", None)
    if shattered and not launch.is_sl_dir(shattered):
        raise CliError(f"{launch.why_not_sl(shattered)}. With --ravager, --game-dir is Shattered Lands' folder.")
    _remember(args, **({"game_dir": os.path.abspath(shattered)} if shattered else {}))
    return folder


def cmd_launch(args) -> None:
    from . import launch
    ravager_dir = _ravager_dir(args)
    game_dir = ravager_dir or _game_dir(args)
    from . import bothgames, oldrecompiled
    if not (bothgames.go_on(game_dir) and oldrecompiled.go_on(game_dir)):
        return  # (0, as a choice not made: Dark Sun Recompiled takes another status for a Loader that can't run)
    from .viewer import run
    # (the window starts the game: making the game's files can take a minute, and Dark Sun Recompiled's
    # picker has closed by then, so with the game first the player saw nothing at all, not even why a start
    # failed. The lock is taken before it, as the picker tells of a game already running, loader_said_busy)
    launch.hold_game("the Loader's window")
    # (the DOSBox it starts, by its pid: another DOSBox running beside it doesn't stop the attach)
    run(Layout.load(args.layout), lambda: connect(args), game_dir=game_dir, connect_pid=lambda pid: connect(args, pid))


# (without tkinter, Windows' own box, or a desktop's)
BOX = """
import os, shutil, subprocess, sys
title, text = sys.argv[1:]
try:
    import tkinter
    from tkinter import messagebox
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    messagebox.showwarning(title, text, parent=root)
except Exception:
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, text, title, 0x40030)
    else:
        for how in (["zenity", "--warning", "--no-markup", "--title", title, "--text", text], ["kdialog", "--title", title, "--sorry", text],
                    ["notify-send", "-u", "critical", title, text], ["xmessage", "-center", text]):
            if shutil.which(how[0]) and not subprocess.run(how).returncode:
                break
"""
BOXES: dict = {}  # {a text: the process of its box (_box)}


def _box(title: str, text: str) -> None:
    """A message box in a process of its own, over the game: nothing here waits for its click. One that still says TEXT is
    enough."""
    import subprocess
    from .launch import say
    if text in BOXES and BOXES[text].poll() is None:
        return
    how = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    try:
        # (a folder's name may be no text, which the window can't show)
        BOXES[text] = subprocess.Popen([sys.executable, "-c", BOX, title, _shown(text)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, **how)
    except (OSError, ValueError):
        pass
    say(text)


def _shown(text: str) -> str:
    return text.encode("utf-8", "backslashreplace").decode("utf-8")


def cmd_play(args) -> Optional[int]:
    """Start the game with DSCLOG and the in-game additions, with no window of our own:
    the dice log runs in the background (for each turn's rolls and the spell slots) until
    DOSBox closes. Problems are shown in a message box and written to play.log. With --ravager,
    Wake of the Ravager's (its dice log the sequel's, ravlog.make, once its helper is loaded)."""
    import time
    import traceback
    from . import areatest, following, gamereports, launch
    from . import ravlog
    from .dicelog import error_key
    from .guestmem import GuestMemoryError
    from .process import ProcessError
    log_path = os.path.join(launch.HERE, "play.log")

    def note(text: str) -> None:
        try:
            with open(log_path, "a", encoding="utf-8", errors="backslashreplace") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + text + "\n")
        except OSError:  # (read-only, or held: the game goes on without its line, #1475)
            launch.say(text)

    def tell(text: str) -> None:
        note(text)
        try:
            import tkinter
            from tkinter import messagebox
            root = tkinter.Tk()
            root.withdraw()
            messagebox.showwarning(title, _shown(text))
            root.destroy()
        except Exception:
            launch.say(text)

    title = "Shattered Lands (no Loader window)"
    keeping = ExitStack()  # (locks_kept, from the start to the game's end)
    try:
        ravager_dir = _ravager_dir(args)
        if ravager_dir:
            title = "Wake of the Ravager (no Loader window)"
        game_dir = ravager_dir or _game_dir(args)
        from . import bothgames, oldrecompiled
        if not bothgames.go_on(game_dir):
            note(f"Not started: {bothgames.TITLE}, and one of them isn't found.")
            return
        if not oldrecompiled.go_on(game_dir):
            note("Not started: Dark Sun Recompiled is too old for this version of the mod.")
            return
        test = areatest.begin(args.area_test) if getattr(args, "area_test", None) else None
        started = time.time()  # (before the launch: the engine's output files of this run are newer, not older)
        dosbox, problem = launch.launch(game_dir, "Play " + title, **({"go_on": lambda: _saves_kept(test, game_dir)} if test else {}))
        def lost(line):
            _box(title, line)
            note(line)
        keeping.enter_context(launch.locks_kept(lost))
        if problem:
            tell(f"The in-game additions can't run with this copy of the game ({problem}). "
                 "The game starts without them.")
            return
        note(gamereports.started_line(game_dir))
        for line in list(launch.RECOVERED):  # (keep_locks takes one out once it is mended, while a box waits)
            if line in launch.RECOVERED:
                tell(line)
        if launch.left_out_line():
            tell(launch.left_out_line())
        settings = launch.LAST_SETTINGS  # (as launch() read them, strictly: the copies' switches)
        if settings is None:
            settings = launch.load_settings(strict=True, tries=40)
        guest = None
        while guest is None and dosbox.poll() is None:  # DOSBox takes a moment to start
            try:
                guest = connect(argparse.Namespace(pid=dosbox.pid, host_base=None))
            except (CliError, GuestMemoryError, ProcessError, OSError):
                time.sleep(1)
        # (guest None: closed before its memory could be read; the loop below is skipped and its end handled
        # as an attached game's: Build both goes on to the other game (#707), an error exit is told, a clean one quiet)
        def new_log():
            # (the game's own: Shattered Lands' or the sequel's, by the helper it has loaded, as the window's)
            made = ravlog.make(guest)
            following.prepare(made, settings)  # (as last set on the Loader's Options tab)
            made.area_test = test
            if test:  # (its saves aren't kept)
                made.quicksave.keys = made.quicksave.auto = False
            return made
        log = None
        said = collections.deque(maxlen=300)  # the dice log's and dialogue's last lines, for a crash report
        talk = collections.deque(maxlen=80)
        attached = False
        errors = set()  # (each kind of error written to play.log once)
        from . import freeze
        watch = freeze.Watch()  # (Dark Sun Recompiled stopping: a freeze report written by itself)
        saves = following.NamedSaves()
        sl_dir, wotr_dir = (None, game_dir) if ravager_dir else (game_dir, None)
        while dosbox.poll() is None:
            try:  # (its own try: a problem here never holds up the dice log)
                why = watch.look(guest.read, time.monotonic())
                if why:
                    try:
                        path = freeze.loader_report(guest.read, log if attached else None, "\n".join(said),
                                                    "\n".join(talk), started, f"Written by the Loader itself: {why}.")
                        line = f"{why}. A freeze report is saved in {path}."
                    except OSError as e:
                        line = f"{why}. The freeze report could not be saved: {e}"
                    note(line)
                    said.append(line)
            except ProcessError:  # (the game closing: the loop's test says so)
                pass
            except Exception as e:
                key = error_key(e)
                if key not in errors:
                    errors.add(key)
                    note("The freeze watch carries on after: " + traceback.format_exc())
            try:
                if not attached:
                    loaded = ravlog.running(guest)  # (True the sequel's helper, False Shattered Lands', None neither yet)
                    if loaded is None:
                        time.sleep(1)
                        continue
                    log = following.log_for(guest, log, new_log)
                    try:
                        attached, _ = following.try_attach(log)
                    except (GuestMemoryError, ProcessError, OSError):
                        pass
                    if not attached:
                        time.sleep(1)
                        continue
                    note("The dice log follows " + ("Wake of the Ravager" if loaded else "Shattered Lands") + ".")
                elif following.restarted(log):
                    attached = False
                    continue
                said.extend(log.lines())
                for entry in log.take_dialogue():
                    talk.extend(line for line in (textlog.shown(entry.text), *entry.replies, entry.chosen and "You chose: " + entry.chosen) if line)
                log.save_learned(launch.add_learned_speakers, launch.set_pickpocketed)  # (one refused: next pass)
                if not test:
                    log.follow_switches()  # (settings.json changed by hand: the quick save switches)
                    made, not_copied = saves.look(lambda: sl_dir, lambda: wotr_dir)
                    for name in made:
                        note(f"Save copied to Named saves: {name}")
                    if not_copied:
                        note(not_copied)
            except ProcessError:
                # (DOSBox closing, or gone: the loop's test says which; if it runs on, attached again)
                attached = False
                time.sleep(0.2)
                continue
            except Exception as e:  # (anything else: written once, and the dice log carries on, as the window's)
                key = error_key(e)  # (by where, not its text: one with an address would be new each pass)
                if key not in errors:
                    errors.add(key)
                    note("The dice log carries on after: " + traceback.format_exc())
            time.sleep(0.02)
        keeping.close()
        left = test and test.restore_saves()  # (before any message box, which waits for a click)
        if left:
            tell(left)
        if following.ending(dosbox.returncode, None) == following.BUILD_OTHER:  # (the other game built too, neither started)
            other = launch.other_game_dir(game_dir)
            if other is None:
                tell("The game is built. The other game's folder wasn't found, so it isn't built.")
                return
            second, _ = launch.launch(other, "Play " + title, build_only=True)
            with launch.locks_kept(lost):
                second.wait()
            if second.returncode != 0:
                tell(gamereports.closed_line(second.returncode))
                return
            note(launch.built_line(other))
            launch.release_game()
            from .viewer import run  # (Daaki: then the Loader's window, its Play buttons ready)
            run(Layout.load(DEFAULT_LAYOUT), lambda: connect(argparse.Namespace(pid=None, host_base=None)),
                connect_pid=lambda pid: connect(argparse.Namespace(pid=pid, host_base=None)))
            return
        crash = gamereports.game_end_note()
        if following.ending(dosbox.returncode, crash) == following.CRASHED:
            refused = list(guest.refused) if hasattr(guest, "refused") else []
            try:
                path = following.save_crash_report(dosbox.returncode, crash, settings, said, "\n".join(talk), refused,
                                                   game_dir, started)
                saved = f"A crash report is saved in {path}."
            except OSError as e:  # (crash-logs not writable: the reason still told)
                saved = f"The crash report could not be saved: {e}"
            tell(f"{gamereports.closed_line(dosbox.returncode)}\n\n{saved}")
        if log is not None and not test:  # (a save made just before the game closed: copied once it has settled)
            made, failed = following.last_look(sl_dir, wotr_dir, launch.release_game)
            for name in made:
                note(f"Save copied to Named saves: {name}")
            if failed:  # (the last look: nothing tries again)
                note(following.not_copied(failed))
    except (CliError, launch.LaunchError) as e:
        tell(str(e))
        return 1  # (told, and the process's status says so too: the game didn't start, #789)
    except launch.SettingsUnreadable as e:  # (as the window says it: held by a backup or a scan)
        tell(f"{e.strerror}. A backup or a virus scan may be using the file. Start the game again in a little while.")
        return 1
    except Exception:
        tell("Something went wrong; the details are in " + log_path)
        note(traceback.format_exc())
        return 1
    finally:
        keeping.close()
        left = areatest.CURRENT and areatest.CURRENT.restore_saves()
        if left:
            note(left)  # (the Loader's window and the next start say it too)
        launch.release_game()  # (the game closed: another Loader may have it now)


def _saves_kept(test, game_dir: str) -> bool:
    """An area test's saves kept as the game is about to start (launch's GO_ON), or no test."""
    from . import launch
    try:
        return test.keep_saves(game_dir)
    except (OSError, ValueError) as e:
        raise launch.LaunchError(f"The test isn't started: your saves couldn't be kept safe first ({e}).") from None


def cmd_transfer(args) -> int:
    """0 whether or not a party was taken across (a choice not made is no failure: Dark Sun Recompiled's
    picker tells the player of a Loader that ended otherwise, as one that couldn't start)."""
    from .viewer import take_party_alone  # tkinter is only needed here
    take_party_alone(args.game_dir, args.ravager)
    return 0


def cmd_view(args) -> None:
    from .viewer import run  # tkinter is only needed here
    run(Layout.load(args.layout), lambda: connect(args), connect_pid=lambda pid: connect(args, pid))


def main(argv=None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--pid", type=int, help="DOSBox process id (default: the only DOSBox running)")
    common.add_argument("--host-base", help="skip auto-detection: host address of guest RAM")

    p = argparse.ArgumentParser(prog="dsloader", description="Dark Sun Obsidian Edition Loader: starts Dark Sun: Shattered Lands and Wake of the Ravager with the mod; party, dice log and memory tools")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("view", parents=[common], help="open the Loader's window")
    s.add_argument("--layout", default=DEFAULT_LAYOUT, help="layout JSON file")
    s.set_defaults(func=cmd_view)

    s = sub.add_parser("launch", parents=[common], help="start the game with the dice log helper, then the Loader's window")
    s.add_argument("--game-dir", help="Shattered Lands' folder (remembered after the first time; with --ravager too)")
    s.add_argument("--ravager", nargs="?", const=True, metavar="FOLDER",
                   help="start Wake of the Ravager instead (its folder found, or FOLDER)")
    s.add_argument("--layout", default=DEFAULT_LAYOUT, help="layout JSON file")
    s.add_argument("--window-scale", type=int, choices=(1, 2, 3, 4),
                   help="DOSBox's window: 3 (the default) is three times the game's 320x200, 2 twice, 4 four times "
                        "(remembered)")
    s.add_argument("--fullscreen", dest="fullscreen", action="store_true", default=None,
                   help="start DOSBox full screen, as GOG does (remembered; --windowed undoes it)")
    s.add_argument("--windowed", dest="fullscreen", action="store_false")
    s.add_argument("--recompiled", metavar="PROGRAM",
                   help="start the game on Dark Sun Recompiled instead of DOSBox. PROGRAM is its dsun.exe, built with the mod. "
                        "The Loader remembers it until you use --dosbox. It finds one by itself in this folder, or in a "
                        "darksun-recompiled folder beside it")
    s.add_argument("--dosbox", action="store_true", help="back to starting the game in DOSBox")
    s.set_defaults(func=cmd_launch)

    s = sub.add_parser("play", help="start the game with the in-game rolls and stats, and without the Loader's "
                                    "window")
    s.add_argument("--game-dir", help="Shattered Lands' folder (remembered after the first time; with --ravager too)")
    s.add_argument("--window-scale", type=int, choices=(1, 2, 3, 4),
                   help="DOSBox's window: 3 (the default) is three times the game's 320x200, 2 twice, 4 four times "
                        "(remembered)")
    s.add_argument("--fullscreen", dest="fullscreen", action="store_true", default=None,
                   help="start DOSBox full screen, as GOG does (remembered; --windowed undoes it)")
    s.add_argument("--windowed", dest="fullscreen", action="store_false")
    s.add_argument("--recompiled", metavar="PROGRAM",
                   help="start the game on Dark Sun Recompiled instead of DOSBox. PROGRAM is its dsun.exe, built with the mod. "
                        "The Loader remembers it until you use --dosbox. It finds one by itself in this folder, or in a "
                        "darksun-recompiled folder beside it")
    s.add_argument("--dosbox", action="store_true", help="back to starting the game in DOSBox")
    s.add_argument("--ravager", nargs="?", const=True, metavar="FOLDER",
                   help="start Wake of the Ravager instead (its folder found, or FOLDER)")
    s.add_argument("--area-test", metavar="PLAN", help="the area editor's \"Test from here\": its test.json")
    s.set_defaults(func=cmd_play)

    s = sub.add_parser("transfer", help="take the party of a Shattered Lands save to Wake of the Ravager. The "
                                        "Options tab has a button for this; the command does it without the "
                                        "Loader's window")
    s.add_argument("--game-dir", help="Shattered Lands' folder (else the Loader's)")
    s.add_argument("--ravager", metavar="FOLDER", help="Wake of the Ravager's folder (else the one the Loader found)")
    s.set_defaults(func=cmd_transfer)

    s = sub.add_parser("dicelog", parents=[common], help="print the game's dice rolls as they happen")
    s.add_argument("--all", action="store_true", help="also show rolls the log can't label")
    s.add_argument("--raw", action="store_true", help="record every rand() call, not just rolls (noisy)")
    s.set_defaults(func=cmd_dicelog)

    s = sub.add_parser("checks", help="list the thief skill and ability checks in the game's scripts (spoilers)")
    s.add_argument("--game-dir", help="the game's install folder")
    s.set_defaults(func=cmd_checks)

    s = sub.add_parser("save", help="show the party stored in a save file (SAVEnn.SAV)")
    s.add_argument("file")
    s.add_argument("--layout", default=DEFAULT_LAYOUT, help="layout JSON file")
    s.set_defaults(func=cmd_save)

    s = sub.add_parser("processes", help="list DOSBox processes and where their guest RAM is")
    s.set_defaults(func=cmd_processes)

    s = sub.add_parser("find-text", parents=[common], help="find text (e.g. a character name) in guest RAM")
    s.add_argument("text")
    s.add_argument("--case-sensitive", action="store_true")
    s.add_argument("--context", type=count, default=64, help="bytes of context to show around each hit")
    s.add_argument("--limit", type=count, default=20)
    s.set_defaults(func=cmd_find_text)

    s = sub.add_parser("dump", parents=[common], help="hex dump guest memory")
    s.add_argument("address")
    s.add_argument("length", nargs="?", default="256")
    s.set_defaults(func=cmd_dump)

    s = sub.add_parser("search", parents=[common], help="start a value search (e.g. current HP)")
    s.add_argument("type", choices=list(values.FORMATS))
    s.add_argument("value")
    s.add_argument("--near", help="only search around this guest address (e.g. a name hit)")
    s.add_argument("--range", type=count, default=4096, help="bytes either side of --near")
    s.add_argument("--limit", type=count, default=30)
    s.set_defaults(func=cmd_search)

    s = sub.add_parser("next", parents=[common], help="narrow the search: a new value, or " + "/".join(OPS[1:]))
    s.add_argument("condition")
    s.add_argument("--limit", type=count, default=30)
    s.set_defaults(func=cmd_next)

    args = p.parse_args(argv)
    from . import unblock
    unblock.unblock()  # (Windows: the other .bat files then start without its security warning)
    try:
        status = args.func(args)  # (play's own failures are told in its message box, and returned: #789)
    except Exception as e:  # report cleanly instead of with a traceback
        if os.environ.get("DSLOADER_DEBUG"):
            raise
        print(f"error: {e}", file=sys.stderr)
        return 1
    return status if isinstance(status, int) else 0


if __name__ == "__main__":
    sys.exit(main())
