"""How a game the Loader started has ended, and what is told and kept of it: the log's lines for its start and its
close, what the game left of an error (GAMEEND.TXT, GAMEMSG.BIN), what DOSBox or Dark Sun Recompiled wrote, how far a
first-start build is, and the crash report. What was started is launch.py's (STARTED and its neighbours)."""

import glob
import json
import os
import struct
import time
from typing import Dict, List, Optional

from . import dosboxx, launch
from .files import find_file

# Windows' codes for a program that crashes (DOSBox itself, not the game in it)
CRASH_CODES = {0xC0000005: "an access violation", 0xC00000FD: "a stack overflow", 0xC0000409: "a stack buffer overrun"}
# ... and the code Windows gives a program it closes after it stopped responding (the player chose
# to close it, or Windows did): a freeze, not a crash (Daaki's game on Dark Sun Recompiled, 2026-12-05)
HUNG_CODE = 0xCFFFFFFF


def engine_name() -> str:
    """What launch() last started, as the log names it."""
    if launch.STARTED:
        return "Dark Sun Recompiled"
    return dosboxx.NAME if launch.STARTED_ENGINE == dosboxx.DOSBOX_X else "DOSBox"


def started_line(game_dir: str) -> str:
    """The log's line for the game started from GAME_DIR: in DOSBox, in DOSBox-X (which program),
    or as Dark Sun Recompiled (which program), so a player sees which one runs."""
    from . import ravager
    name = "Wake of the Ravager" if ravager.is_wotr_dir(game_dir) else "Shattered Lands"
    if launch.STARTED:
        return f"Starting {name} from {game_dir} as Dark Sun Recompiled ({launch.STARTED})."
    if launch.STARTED_ENGINE == dosboxx.DOSBOX_X:
        return f"Starting {name} from {game_dir} in DOSBox-X ({launch.STARTED_DOSBOX_X})."
    return f"Starting {name} from {game_dir} in DOSBox."


def closed_line(code: int) -> str:
    """The log's line for DOSBox (or DOSBox-X, or the recompiled program, if that was started)
    closing with exit code CODE."""
    name = engine_name()
    if code == 0:
        return f"{name} closed."
    if code < 0 and code & 0xFFFFFFFF not in CRASH_CODES and code & 0xFFFFFFFF != HUNG_CODE:  # (not Windows: ended by a signal)
        return f"{name} closed: it was ended by signal {-code}" + (
            " (killed)." if code in (-9, -15) else f". That is {name} itself failing, not the game stopping "
            "with an error.")
    if code & 0xFFFFFFFF == HUNG_CODE:
        return (f"{name} closed: it stopped responding and Windows closed it (code {HUNG_CODE:08X}h). "
                f"That is {name} itself freezing, not the game stopping with an error.")
    known = CRASH_CODES.get(code & 0xFFFFFFFF)
    if known:
        return (f"{name} closed: it crashed ({known}, code {code & 0xFFFFFFFF:08X}h). That is {name} "
                "itself failing, not the game stopping with an error.")
    return f"{name} closed with exit code {code}."


# GAMEEND.COM, run after the game, notes in GAMEEND.TXT (in DOS_DIR) how the game stopped with an
# error; the Loader's crash reports go in CRASH_DIR
GAME_END = os.path.join(launch.DOS_DIR, "GAMEEND.TXT")
# and in GAMEOK.TXT that it ended as usual: without either, DOSBox closed while the game still ran
GAME_OK = os.path.join(launch.DOS_DIR, "GAMEOK.TXT")
CUT_OFF = ("The game didn't end on its own: DOSBox closed while it was still running (closed with its "
           "window's button, or after the game froze, or DOSBox stopped with an error of its own).")
CRASH_DIR = os.path.join(launch.HERE, "crash-logs")
DOSBOX_OUTPUT = ("stdout.txt", "stderr.txt")  # DOSBox's own messages with -noconsole (its folder)


# DSCLOG's GAMEMSG.BIN (DOS_QUIT): the game's last text to the screen and its stack as it quit
# with an error code ("GMSG", the code, the load segment, SS, SP, MSG_STACK bytes, the text's
# length, the text)
GAME_MESSAGE = os.path.join(launch.DOS_DIR, "GAMEMSG.BIN")
MSG_STACK = 256
DGROUP_SEG = 0x4356  # (the game's code segments lie below its data, from its load segment)
EXE_HEADER = 0x5400


def game_message(data: bytes) -> Optional[str]:
    """GAMEMSG.BIN as lines for the crash report: what the game printed (its fatal error's text,
    which the game clears from the screen as it quits), and the far calls' ways back on its stack
    as places in DSUN.EXE (each a guess: any word pair that looks like one), or None."""
    head = 4 + 1 + 2 + 2 + 2
    if len(data) < head + MSG_STACK + 2 or data[:4] != b"GMSG":
        return None
    code, load, ss, sp = struct.unpack_from("<BHHH", data, 4)
    stack = data[head:head + MSG_STACK]
    size, = struct.unpack_from("<H", data, head + MSG_STACK)
    text = data[head + MSG_STACK + 2:head + MSG_STACK + 2 + size].decode("cp437", "replace")
    text = "\n".join(line.rstrip() for line in text.replace("\r", "").splitlines()).strip()
    lines = [f"The game quit with code {code}. What it last wrote to the screen:",
             text or "(nothing)"]
    places = []
    for at in range(0, MSG_STACK - 3, 2):
        ip, cs = struct.unpack_from("<HH", stack, at)
        if load <= cs < load + DGROUP_SEG and ip >= 5 and not any(f"{cs - load:04X}:{ip:04X})" in p for p in places):
            places.append(f"DSUN {(cs - load) * 16 + ip + EXE_HEADER:X}h (+{at:02X}: {cs - load:04X}:{ip:04X})")
    lines += ["", f"Its stack (SS:SP {ss:04X}:{sp:04X}, load segment {load:04X}), the ways back it seems to hold:"]
    lines += ["  " + p for p in places] or ["  (none)"]
    lines += ["  " + stack[i:i + 32].hex(" ") for i in range(0, MSG_STACK, 32)]
    return "\n".join(lines)


def game_end_note() -> Optional[str]:
    """What GAMEEND.COM saved of the game stopping with an error (its return code, video mode,
    and the screen's text), and DSCLOG's GAMEMSG.BIN (game_message); CUT_OFF if neither and
    GAMEEND.COM didn't note it ending as usual either (GAME_OK); None if it ended as usual."""
    notes = []
    try:
        with open(GAME_END, encoding="cp437", errors="replace") as f:
            notes.append(f.read().rstrip())
    except OSError:
        pass
    try:
        with open(GAME_MESSAGE, "rb") as f:
            message = game_message(f.read())
        if message:
            notes.append(message)
    except OSError:
        pass
    if not notes and launch.STARTED is None and not os.path.exists(GAME_OK):  # (DOSBox's GAMEEND.COM writes it;
        notes.append(CUT_OFF)                                           #   the recompiled program has none)
    return "\n\n".join(notes) or None


# Dark Sun Recompiled's log beside the program, and its lines that come by the thousand (each guest
# return, port and sound block): left out of a crash report, which keeps the rest's last lines
RECOMPILED_LOG = "dsun.log"
RECOMPILED_LOG_NOISE = ("[resume]", "[port]", "[sb]", "(more lines like the last")
RECOMPILED_LOG_LINES = 150


def recompiled_data(program: str) -> str:
    """The folder the recompiled PROGRAM keeps its log and its builds in: the data folder it was started with, which
    it passes on to the Loader (RecompLauncher's, or --data), else its own."""
    return os.environ.get("RECOMPLAUNCHER_DATA") or os.path.dirname(os.path.abspath(program))


def recompiled_log_tail(program: str, since: float) -> Optional[str]:
    """The last lines of PROGRAM's dsun.log, if it was written since SINCE (the run that just
    ended: the next start renames it dsun-previous.log, and two more starts lose it), without its
    noise; None if there is none."""
    path = os.path.join(recompiled_data(program), RECOMPILED_LOG)
    try:
        if os.path.getmtime(path) < since - 1:
            return None
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            start = max(0, f.tell() - 4_000_000)  # (its end is enough: it can grow to tens of MB)
            f.seek(max(0, start - 1))
            before = f.read(1) if start else b""
            data = f.read()
        if before not in (b"", b"\n"):  # (cut inside a line: from its first whole line, so a path's front isn't
            data = data[data.find(b"\n") + 1:] if b"\n" in data else b""  # lost and its rest kept unredacted, #873)
        text = data.decode("utf-8", errors="replace")
    except OSError:
        return None
    kept = [line for line in text.splitlines() if not any(word in line for word in RECOMPILED_LOG_NOISE)]
    return "\n".join(kept[-RECOMPILED_LOG_LINES:]).rstrip() or None


def _text_end(text: str, most: int = 20000) -> str:
    """TEXT's last MOST characters, from its first whole line when that cuts one: a home folder's path cut at its
    front would keep the rest of it where the freeze report's redaction no longer knows it (#873)."""
    if len(text) > most:
        cut = text[-most:]
        text = cut if text[-most - 1] == "\n" else cut[cut.find("\n") + 1:] if "\n" in cut else ""
    return text.rstrip()


# how long a build's progress.json may go unwritten and still be taken as a build running (the builder
# writes it every two seconds; a builder that was closed leaves "running" in it)
BUILD_PROGRESS_FRESH = 20.0


def recompiled_build_line(program: Optional[str], since: float = 0.0, now: Optional[float] = None) -> Optional[str]:
    """What Dark Sun Recompiled's first-start build is doing, for the Loader's status line while the
    game can't be connected to yet (Daaki 2026-12-15: a red "can't find DOSBox guest RAM" all through a
    build looked like a fault); None when no build is running. The builder (darksun-recompiled's
    tools/build_game.py) writes build/<tag>/progress.json in the program's data folder every two seconds."""
    if not program:
        return None
    now = time.time() if now is None else now
    # (the folder escaped: only the tag is a pattern; "Dark Sun [GOG]" is a folder, not a character class)
    root = glob.escape(os.path.join(recompiled_data(program), "build"))
    newest = None
    for path in (os.path.join(root, "*", "progress.json"), os.path.join(root, "previous", "*", "progress.json")):
        for name in glob.glob(path):
            try:
                with open(name, encoding="utf-8") as f:
                    info = json.load(f)
                updated = float(info.get("updated", 0))
            except (OSError, ValueError, TypeError, AttributeError):
                continue  # (being written just then: the next look reads it)
            if updated >= since - 1 and (newest is None or updated > newest[0]):
                newest = (updated, info)
    if newest is None:
        return None
    updated, info = newest
    game = str(info.get("game") or "the game")
    state = info.get("state")
    if state == "failed":
        if now - updated > 600:
            return None
        return f"Dark Sun Recompiled's build of {game} stopped: its window says why."
    if state == "done":
        return f"Dark Sun Recompiled has built {game}; the game is starting." if now - updated < 60 else None
    if now - updated > BUILD_PROGRESS_FRESH:
        return None

    def clock(seconds) -> str:
        seconds = int(max(0, seconds or 0))
        return f"{seconds // 3600}:{seconds // 60 % 60:02}:{seconds % 60:02}" if seconds >= 3600 else f"{seconds // 60}:{seconds % 60:02}"
    bits = [f"{int(info.get('percent', 0))}%"]
    if info.get("step") and info.get("steps"):
        bits.append(f"step {info['step']} of {info['steps']}" + (f" ({info['step_name']})" if info.get("step_name") else ""))
    if info.get("detail"):
        bits.append(str(info["detail"]))
    bits.append(f"{clock(info.get('elapsed'))} so far")
    left = info.get("left")
    if isinstance(left, (int, float)):
        bits.append("under a minute left" if left < 50 else f"about {max(1, round(left / 60))} min left")
    return f"Building {game} for Dark Sun Recompiled (first start only): " + ", ".join(bits) + "."


def dosbox_output(game_dir: str, since: float) -> Dict[str, str]:
    """DOSBox's stdout.txt and stderr.txt (in its folder; only read) written since SINCE; for a
    game in DOSBox-X, what it printed (DBX_LOG, which the Loader keeps); for Dark Sun Recompiled,
    the end of its dsun.log."""
    out: Dict[str, str] = {}
    if launch.STARTED:
        tail = recompiled_log_tail(launch.STARTED, since)
        if tail:
            out[f"log ({RECOMPILED_LOG}), its last lines"] = tail
        return out
    if launch.STARTED_ENGINE == dosboxx.DOSBOX_X and not launch.STARTED:
        try:
            if os.path.getmtime(launch.DBX_LOG) >= since - 1:
                with open(launch.DBX_LOG, encoding="utf-8", errors="replace") as f:
                    out["output (dosbox-x.log)"] = _text_end(f.read())
        except OSError:
            pass
        return out
    folder = find_file(game_dir, "DOSBOX") if game_dir else None
    for name in DOSBOX_OUTPUT if folder else ():
        path = find_file(folder, name)
        try:
            if path and os.path.getmtime(path) >= since:
                with open(path, encoding="utf-8", errors="replace") as f:
                    out[name] = _text_end(f.read())
        except OSError:
            pass
    return out


def crash_report(code: int, note: Optional[str], settings: dict, dice: str, dialogue: str,
                 refused: List[str], output: Dict[str, str], started: float, now: float) -> str:
    """The text of a crash report: how DOSBox closed, what the game left on screen, the switches,
    and the end of the dice log and the dialogue."""
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
    lines = [f"Obsidian Edition crash report, {stamp}", "", closed_line(code)]
    if started:
        lines.append(f"The game ran for {round((now - started) / 60)} minutes.")
    if note == CUT_OFF:
        lines += ["", note]
    elif note:
        lines += ["", "The game stopped with an error. On the screen:", note]
    from . import heapcheck
    memory = heapcheck.WATCH.lines()
    if memory:
        lines += [""] + memory
    lines += ["", "Switches (as set on the Options tab, else the default):"]
    lines += [f"  {key}: {value!r}" for key, value in sorted(launch.effective_switches(settings).items())]
    if refused:
        lines += ["", "Writes the Loader refused (a pointer read while the game had it empty):"]
        lines += ["  " + r for r in refused[-50:]]
    for name, text in output.items():
        lines += ["", f"{engine_name()}'s {name}:", text]
    lines += ["", "The dice log's last lines:", _last_lines(dice, 300),
              "", "The dialogue's last lines:", _last_lines(dialogue, 80), ""]
    return "\n".join(lines)


def _last_lines(text: str, count: int) -> str:
    return "\n".join(text.rstrip().splitlines()[-count:]) or "(empty)"


def write_crash_report(text: str, now: float, folder: str = CRASH_DIR, kind: str = "crash") -> str:
    """Save a report as crash-logs/crash-YYYY-MM-DD-HHMMSS.txt (a number after it if there is one
    already; KIND names it: "item" for a lost item's, itemwatch.py); returns its path."""
    os.makedirs(folder, exist_ok=True)
    stem = os.path.join(folder, time.strftime(f"{kind}-%Y-%m-%d-%H%M%S", time.localtime(now)))
    path, n = stem + ".txt", 1
    while os.path.exists(path):  # (two in the same second)
        n += 1
        path = f"{stem}-{n}.txt"
    with open(path, "w", encoding="utf-8", errors="backslashreplace") as f:  # (a folder's name may be no text)
        f.write(text)
    return path


def clear_end_files() -> None:
    """The last game's end files taken away (GAME_END, GAME_MESSAGE, GAME_OK) before a start, either game,
    either engine."""
    for old in (GAME_END, GAME_MESSAGE, GAME_OK):
        try:
            os.remove(old)
        except OSError:
            pass
