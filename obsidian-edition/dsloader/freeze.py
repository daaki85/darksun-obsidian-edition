"""The freeze report: what the Loader can see of a game that has stopped while DOSBox runs on.

DSCLOG notes where the game was as its timer struck (PROBE_TICK: TICKS, in its tail at the header's
+356, a record of TICK_SIZE bytes for every 32 strikes, counted at +358). The report gives those places,
newest first, with what is at each now (the game's code, or DSCLOG's own), whether the timer and
the map's main loop still run, DSCLOG's header, the switches and the dice log's and dialogue's
last lines; and keeps all of the emulated PC's memory below 1 MB + 64 KB beside it, to read the
game's state from afterwards. Everything goes in one zip in crash-logs/.

Wake of the Ravager's helper, DSCLOG2, keeps TICKS the same way at the same header fields; its header's
signature (SEQUEL_SIG) tells the report the sequel's DS (ravager.DGROUP) and its program's header
(SEQUEL_EXE_HEADER), and its memory block is DSUNLOG2.

On Dark Sun Recompiled (the game translated to a native program) the helper's notes hold the place of
the game's last call, not the code running, so the report leaves them out and reads the program's own
status record instead (RECOMPILED_STATUS, written after every frame of its window): whether its window
and the game's code still move, the last functions the game entered, the wide map's passes and who
held the map while the window waited. With the end of its dsun.log. A Watch notices when the window or
the game's code stops for a while, so the Loader can write the report before Windows closes the game.

The zip is also what a tester sends to have the freeze played again (bundle_files, Daaki's ask of
2026-12-07): the Loader can't make a save while the game is stopped (only the game's own code writes
one), so it takes the newest ones there are: the game's running file DARKRUN.GFF (its working copy
of the game, which a save copies), DARKSAVE.GFF and the roster CHARSAVE.GFF, the newest save
files of every page (the quick saves and autosaves too), the Loader's settings, and the logs (Dark Sun
Recompiled's dsun.log and dsun-previous.log, DOSBox-X's, the headless Loader's play.log). Every text in
it has the player's name taken out of the paths it names (private).
"""

import contextlib
import functools
import json
import os
import re
import struct
import time
import zipfile
from collections import Counter
from typing import Callable, Dict, Iterable, List, NamedTuple, Optional, Tuple

from . import game
from .dicelog import HDR_SIG

TSR_HDR_OFF = 20  # DSCLOG's header: where it is in DSCLOG's segment
TSR_MAIN_TICKS = 260  # the map's main loop run (counted)
TSR_TICK_OFF, TSR_TICK_SEQ = 356, 358  # TICKS's offset (in the tail); records taken (counted)
TSR_TAIL_SEG = 1834  # the tail's segment (TAIL_SEG: TICKS's)
TICK_SLOTS, TICK_SIZE = 16, 16
HEADER_BYTES = 374  # DSCLOG's header, as it was, in the report (to UMB_NEED, +372: the overlay buffer's place at +368)
EXE_HEADER = 0x5400  # DSUN.EXE's header: a load-segment address + this is its place in the file
SEQUEL_SIG = b"DSCLOGR1"  # DSCLOG2's header (Wake of the Ravager)
SEQUEL_EXE_HEADER = 0x5200  # the sequel's DSUN.EXE's header
SEQUEL_DGROUP = 0x47E0  # the sequel's DS less its load segment (ravager.DGROUP)
CODE_BYTES = 24  # what is at each place now
WATCH_SECONDS = 1.0  # how long the report watches the counters for moving
BIOS_SEG = 0xF000

# Dark Sun Recompiled's status record (its runtime/bios.c, bios_status): F000:FF40, below its name
RECOMPILED_MARK_AT, RECOMPILED_MARK = 0xFFFC0, b"DARKSUN-RECOMPILED"
RECOMPILED_STATUS, STATUS_SIG, STATUS_SIZE, STATUS_LAST = 0xFFF40, b"DSRSTAT1", 0x80, 16


class Status(NamedTuple):
    clock_ms: int  # the window's clock, after its last frame
    entered: int  # functions of the game's code entered
    ticks: int  # timer strikes delivered to the game
    passes: int  # wide map passes run
    runaways: int  # ... and given up as runaways
    pass_ms: int  # how long the pass running now has taken (0: none)
    window_waited_ms: int  # how long the window has gone without the map (0: it has it)
    in_pass: bool
    in_irq: bool
    int_depth: int
    holder: str  # who held the map while the window waited
    last: List[int]  # the last functions entered (their addresses), oldest first
    calendar: bool = False  # paused by Recompiled, status byte 39


def is_recompiled(read: Callable[[int, int], bytes]) -> bool:
    return read(RECOMPILED_MARK_AT, len(RECOMPILED_MARK)) == RECOMPILED_MARK


def recompiled_status(read: Callable[[int, int], bytes]) -> Optional[Status]:
    """Dark Sun Recompiled's status record, None if there is none (DOSBox, or a program before it)."""
    raw = read(RECOMPILED_STATUS, STATUS_SIZE)
    if len(raw) < STATUS_SIZE or raw[:8] != STATUS_SIG:
        return None
    nums = struct.unpack_from("<7I", raw, 8)
    return Status(*nums, bool(raw[36]), bool(raw[37]), raw[38],
                  raw[40:64].split(b"\0")[0].decode("ascii", "replace"),
                  [a for a in struct.unpack_from(f"<{STATUS_LAST}I", raw, 64)], bool(raw[39]))


def recompiled_lines(first: Optional[Status], second: Optional[Status], seconds: float) -> List[str]:
    """What Dark Sun Recompiled's status record says, read twice SECONDS apart."""
    if second is None:
        return ["This is Dark Sun Recompiled, but its status record wasn't found (a program from before "
                "the freeze report read it)."]
    lines = []
    if first is not None:
        moved = {k: (getattr(second, k) - getattr(first, k)) & 0xFFFFFFFF
                 for k in ("clock_ms", "entered", "ticks", "passes")}
        lines.append("Its window " + ("has stopped: its clock didn't move" if not moved["clock_ms"] else
                                      f"still runs (its clock moved {moved['clock_ms']} ms)")
                     + f" in {seconds:g} s.")
        lines.append("The game's code " + (f"ran: {moved['entered']:,} functions entered" if moved["entered"] else
                                           "has stopped: no function entered")
                     + f", the timer struck {moved['ticks']} times, {moved['passes']} wide map passes.")
    if second.in_pass:
        lines.append(f"A wide map pass is running, for {second.pass_ms} ms so far.")
    if second.window_waited_ms:
        lines.append(f"The window has gone {second.window_waited_ms / 1000:.1f} s without the map "
                     f"(held by {second.holder or 'the game, where unknown'}).")
    if second.runaways:
        lines.append(f"Wide map passes given up as runaways: {second.runaways} of {second.passes}.")
    lines.append(f"In an interrupt: {'yes' if second.in_irq else 'no'}; interrupts nested: {second.int_depth}.")
    last = [f"fn_{a:05X}" if a else "?" for a in second.last]
    lines += ["", "The last functions the game entered, newest first (dsun.log names them the same):"]
    lines += ["  " + " ".join(reversed(last[k:k + 8])) for k in range(len(last) - 8, -1, -8)]
    return lines


class Tick(NamedTuple):
    ip: int
    cs: int
    flags: int
    ss: int
    sp: int
    bp: int
    ds: int
    es: int


def ticks(read: Callable[[int, int], bytes], hdr: int) -> List[Tick]:
    """DSCLOG's records of where the game was, oldest first (at most TICK_SLOTS)."""
    base = struct.unpack("<H", read(hdr + TSR_TAIL_SEG, 2))[0] * 16
    off, seq = struct.unpack("<HH", read(hdr + TSR_TICK_OFF, 4))
    raw = read(base + off, TICK_SLOTS * TICK_SIZE)
    taken = min(seq, TICK_SLOTS)
    if taken < TICK_SLOTS and any(raw[taken * TICK_SIZE:]):  # (the count wrapped past 65535: every slot's
        taken = TICK_SLOTS                                    #   been written, the newest at seq - 1)
    return [Tick(*struct.unpack_from("<8H", raw, ((seq - taken + k) % TICK_SLOTS) * TICK_SIZE))
            for k in range(taken)]


def place(cs: int, ip: int, tsr_seg: Optional[int], load_seg: Optional[int], sequel: bool = False,
          tail_seg: Optional[int] = None) -> str:
    """Whose code CS:IP is: DSCLOG's (DSCLOG2's in the SEQUEL), in its own segment or its tail's, the BIOS's,
    or the game's (its place in DSUN.EXE, which an overlay's code doesn't have)."""
    if tsr_seg is not None and cs == tsr_seg:
        return f"{helper_name(sequel)} +{ip:04X}"
    if tail_seg and cs == tail_seg:
        return f"{helper_name(sequel)}'s tail +{ip:04X}"
    if cs >= BIOS_SEG:
        return "the BIOS"
    if load_seg is not None and cs >= load_seg:
        header = SEQUEL_EXE_HEADER if sequel else EXE_HEADER
        return f"game {cs - load_seg:04X}:{ip:04X} (DSUN.EXE {(cs - load_seg) * 16 + ip + header:X}h, unless an overlay)"
    return "below the game (DOS or a driver)"


def helper_name(sequel: bool) -> str:
    return "DSCLOG2" if sequel else "DSCLOG"


def is_sequel(read: Callable[[int, int], bytes], hdr: int) -> bool:
    """HDR is DSCLOG2's header (Wake of the Ravager's helper)."""
    return read(hdr, len(SEQUEL_SIG)) == SEQUEL_SIG


def summary(found: List[Tick], tsr_seg: Optional[int], load_seg: Optional[int], sequel: bool = False,
            tail_seg: Optional[int] = None) -> List[str]:
    """A line or two on where the game spent its last strikes."""
    if not found:
        return [f"{helper_name(sequel)} has noted nothing yet (the game's timer hasn't struck since it started)."]
    last = found[-8:]
    where = Counter((t.cs, t.ip) for t in last)
    (cs, ip), n = where.most_common(1)[0]
    segs = Counter(t.cs for t in last)
    lines = []
    if n == len(last) and len(last) > 1:
        lines.append(f"The last {n} notes are all at {cs:04X}:{ip:04X}: {place(cs, ip, tsr_seg, load_seg, sequel, tail_seg)}.")
    elif len(segs) == 1:
        span = (min(t.ip for t in last), max(t.ip for t in last))
        lines.append(f"The last {len(last)} notes are all in segment {cs:04X}, {span[0]:04X} to {span[1]:04X}: "
                     f"{place(cs, span[0], tsr_seg, load_seg, sequel, tail_seg)}.")
    else:
        lines.append("The last notes are spread over " + ", ".join(f"{s:04X}" for s in segs) + ".")
    return lines


def _watch(read: Callable[[int, int], bytes], hdr: int, seconds: float) -> Dict[str, int]:
    """How much the timer's strikes noted and the map's main loop moved in SECONDS."""
    def now():
        seq, = struct.unpack("<H", read(hdr + TSR_TICK_SEQ, 2))
        main, = struct.unpack("<H", read(hdr + TSR_MAIN_TICKS, 2))
        return seq, main
    first = now()
    time.sleep(seconds)
    second = now()
    return {"tick": (second[0] - first[0]) & 0xFFFF, "main": (second[1] - first[1]) & 0xFFFF}


def report_text(read: Callable[[int, int], bytes], hdr: Optional[int], ds: Optional[int], stamp: str,
                version: str, switches: Dict[str, object], dice: str, dialogue: str,
                moved: Optional[Dict[str, int]], status: Optional[tuple] = None,
                program_log: Optional[str] = None) -> str:
    """The report's text (READ the guest's memory; HDR DSCLOG's header's address, DS the game's
    data segment, either None when not found). On Dark Sun Recompiled STATUS is its status record
    read before and after the watch, and PROGRAM_LOG the end of its dsun.log."""
    lines = [f"Obsidian Edition freeze report, {stamp}", f"Loader {version}", ""]
    sequel = hdr is not None and is_sequel(read, hdr)
    if sequel:
        lines[-1:] = ["Wake of the Ravager", ""]
    recompiled = is_recompiled(read)
    if recompiled:
        lines[-1:] = ["Dark Sun Recompiled"] + recompiled_lines(*(status or (None, None)), WATCH_SECONDS) + [""]
    load_seg = (ds - (SEQUEL_DGROUP if sequel else game.DGROUP) if ds is not None
                else load_from_block(read(0, 0xA0000)))
    if hdr is None:
        lines.append("DSCLOG wasn't found in memory, so where the game was isn't known.")
    else:
        name = helper_name(sequel)
        tsr_seg = (hdr - struct.unpack("<H", read(hdr + TSR_HDR_OFF, 2))[0]) // 16
        tail_seg, = struct.unpack("<H", read(hdr + TSR_TAIL_SEG, 2))
        lines.append(f"{name}'s segment {tsr_seg:04X}; the game's load segment "
                     + (f"{load_seg:04X}, DS {ds:04X}" if ds is not None else
                        f"{load_seg:04X} (from its memory block: its DS not found)" if load_seg is not None else "not found"))
        if moved is not None:
            lines.append(f"In {WATCH_SECONDS:g} s the timer was noted {moved['tick']} times "
                         f"(0: the game's timer isn't striking) and the map's main loop ran {moved['main']} times.")
        found = [] if recompiled else ticks(read, hdr)  # (Recompiled's: the last call's place, not the code running)
        if recompiled:
            lines += ["", f"(Where {name} noted the timer struck is left out: on Dark Sun Recompiled it is the "
                      "last call's place. The functions entered above stand for it.)"]
        else:
            lines += [""] + summary(found, tsr_seg, load_seg, sequel, tail_seg)
            lines += ["", "Where the game was as its timer struck, newest first (every 32nd strike):",
                      "  CS:IP      flags SS:SP      BP   DS   ES    whose"]
            for t in reversed(found):
                lines.append(f"  {t.cs:04X}:{t.ip:04X}  {t.flags:04X}  {t.ss:04X}:{t.sp:04X}  {t.bp:04X} {t.ds:04X} "
                             f"{t.es:04X}  {place(t.cs, t.ip, tsr_seg, load_seg, sequel, tail_seg)}")
            lines += ["", "The code at each place now:"]
            for cs, ip in dict.fromkeys((t.cs, t.ip) for t in reversed(found)):
                lines.append(f"  {cs:04X}:{ip:04X}  {read(cs * 16 + ip, CODE_BYTES).hex(' ')}")
            if found:
                t = found[-1]
                lines += ["", f"The newest stack (SS:SP {t.ss:04X}:{t.sp:04X}), 64 words:"]
                words = struct.unpack("<64H", read(t.ss * 16 + t.sp, 128))
                for k in range(0, 64, 16):
                    lines.append("  " + " ".join(f"{w:04X}" for w in words[k:k + 16]))
        lines += ["", f"{name}'s header ({HEADER_BYTES} bytes):"]
        head = read(hdr, HEADER_BYTES)
        for k in range(0, HEADER_BYTES, 24):
            lines.append(f"  +{k:<3d} {head[k:k + 24].hex(' ')}")
    lines += ["", "Switches (as set on the Options tab, else the default):"]
    lines += [f"  {key}: {value!r}" for key, value in sorted(switches.items())]
    lines += ["", "The dice log's last lines:", _last_lines(dice, 300),
              "", "The dialogue's last lines:", _last_lines(dialogue, 80), ""]
    if recompiled:
        lines += ["Dark Sun Recompiled's log (dsun.log), its last lines:", program_log or "(not found)", ""]
    return "\n".join(lines)


def _last_lines(text: str, count: int) -> str:
    return "\n".join(text.rstrip().splitlines()[-count:]) or "(empty)"


KEEP_REPORTS = 20  # the freeze reports kept in crash-logs (about 1 MB each): the newest, the rest removed


SAVES_KEPT = 5  # the newest save files in the zip (of every page: the quick saves and autosaves too)
GAME_FILES = ("DARKRUN.GFF", "DARKSAVE.GFF", "CHARSAVE.GFF")  # the running save, its start, the roster
# (the save window's slots, both games: SAVE, SAVB, SAVC, SAVD and the quick saves' SAVQ, 01 to 10, as
# savepages and ravager.sheet_files; a file named like one the game can't load never takes a place, #931)
SAVE_FILE = re.compile(r"^SAV[EBCDQ](0[1-9]|10)\.SAV$", re.IGNORECASE)
LOG_BYTES = 2_000_000  # a log's end kept (dsun.log can grow to tens of MB; the end is the freeze)
# The player's name in a path runs to the next folder, a double quote (no Windows name has one, and it
# closes a string of settings.json) or the line's end. An apostrophe is one of its letters, whatever
# follows it (O'Brien, D' Angelo: left as <you>'Brien and <you>' Angelo), but for a path that itself
# opens with an apostrophe ('C:\Users\Pat' is not a folder): there the next one closes the path, unless it
# has a letter on each side (_INNER) or the path goes on after it (_GOES_ON: 'C:/Users/D' Angelo/Games/x',
# a folder straight after the name's rest, and the apostrophe that closes the path later in the line;
# a drive's colon, a blank before the slash or another apostrophe first, and the path ended at the name).
# What no rule can tell apart is left as the path's end: 'C:/Users/D' Angelo' loses "D" alone, unless the
# name is the player's own, which needs no rule (_own).
_INNER = r"(?<=\w)'(?=\w|\\u[0-9a-f]{4})"


def _goes_on(sep: str) -> str:
    rest = r"[^" + sep + r"\r\n\"':]"
    return r"'(?=(?:" + rest + r"*" + rest[:-1] + r"\s])?[" + sep + r"][^\r\n\"']*')"


def _home(letter: str, posix: str) -> str:
    """A home folder's path with the name after it: settings.json's way (doubled backslashes, a letter
    outside ASCII \\uXXXX), plain text's, and /home or /Users (where a backslash is a letter: POSIX)."""
    return (r"\b([a-z]:(?:\\\\|/)+(?:users|documents and settings)(?:\\\\|/)+)(?:\\u[0-9a-f]{4}|" + letter + r")+"
            r"|\b([a-z]:[\\/]+(?:users|documents and settings)[\\/]+)" + letter + r"+"
            r"|(/(?:home|Users)/)" + posix + r"+")


_HOME = re.compile(r"(?i)(?<=')(?:" + _home(r"(?:[^\\/\r\n\"']|" + _INNER + r"|" + _goes_on(r"\\/") + r")",
                                             r"(?:[^/\r\n\"']|" + _INNER + r"|" + _goes_on(r"/") + r")")
                   + r")|(?<!')(?:" + _home(r"[^\\/\r\n\"]", r"[^/\r\n\"]") + r")")


def _letter(c: str) -> str:
    """One letter of the player's own home folder as a text can have it: itself; as settings.json
    writes it (the JSON encoder's own word for it: a backslash doubled, a double quote \\", a control
    character \\t or \\u0007, a letter outside ASCII \\uXXXX, two of them for a letter past FFFFh); an
    apostrophe with a backslash before it too (Python's repr)."""
    forms = {c, json.dumps(c)[1:-1]}
    if c == "'":
        forms.add("\\'")
    return "(?:" + "|".join(map(re.escape, sorted(forms, key=len, reverse=True))) + ")"


@functools.lru_cache(maxsize=4)
def _own(home: str) -> Optional["re.Pattern[str]"]:
    """HOME, the player's own home folder (C:\\Users\\NAME, /home/NAME, or wherever the machine keeps it),
    as a text can name it: one slash or more of either kind between its folders (Windows; a JSON file
    doubles the backslash), capitals or not, each letter as _letter has it. The name ends at a folder's
    slash, a double quote, the line's end, or an apostrophe with no letter after it. None for a home
    with no name in it (/root, C:\\) or one that is no whole path."""
    windows = re.match(r"[A-Za-z]:[\\/]|\\\\", home) is not None
    if not windows and not home.startswith("/"):
        return None
    parts = [part for part in re.split(r"[\\/]+" if windows else r"/+", home) if part]
    if len(parts) < 2:
        return None
    sep = r"[\\/]+" if windows else r"/+"
    lead = sep if home[0] in "\\/" else r"\b"  # (a drive's letter starts a word; a root is its slash)
    folders = sep.join("".join(map(_letter, part)) for part in parts[:-1])
    return re.compile("(?i)(" + lead + folders + sep + ")" + "".join(map(_letter, parts[-1]))
                      + r"""(?=[\\/"\r\n]|$|'(?!\w))""")


def private(text: str) -> str:
    """TEXT with the player's name taken out of the paths it names (C:\\Users\\NAME\\..., /home/NAME/...:
    NAME made <you>; a JSON file's doubled backslashes too, where a letter outside ASCII is \\uXXXX,
    _home's first form: after one backslash it is a folder's name). The player's own home folder goes
    first, by its name as this machine has it (_own): no rule has to find where that name ends, and it
    need not be under Users or /home. Then every other home folder a path names, by the rules above."""
    own = _own(os.path.expanduser("~"))
    if own is not None:
        text = own.sub(lambda m: m.group(1) + "<you>", text)
    return _HOME.sub(lambda m: m.group(m.lastindex) + "<you>", text)


def _stamp(when: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(when))


def _read(path: str, limit: Optional[int] = None) -> Optional[Tuple[bytes, bytes]]:
    """PATH's bytes (its last LIMIT) and the byte before them (b"" when they start the file: asked of
    the read itself, not of the file's size after it, since a log is written on meanwhile); None if it
    can't be read."""
    try:
        with open(path, "rb") as f:
            start = 0 if limit is None else max(0, f.seek(0, os.SEEK_END) - limit)
            f.seek(max(0, start - 1))
            data = f.read()
            return (data[1:], data[:1]) if start else (data, b"")
    except OSError:
        return None


def bundle_files(game_dir: Optional[str], wotr: bool, overlay: bool, logs: Iterable[str] = ()
                 ) -> Tuple[List[Tuple[str, bytes]], List[str]]:
    """What a freeze report carries besides itself, to play the freeze again: the game's DARKRUN.GFF,
    DARKSAVE.GFF and CHARSAVE.GFF and its SAVES_KEPT newest save files (GAME_DIR's, where the game
    sees them: namedsaves.visible_save; WOTR Wake of the Ravager's, OVERLAY GOG's cloud_saves over
    the folder), as saves/NAME; and LOGS (paths: those there, their last LOG_BYTES, private), as
    logs/NAME. Returns them and a line on each for the report."""
    from . import namedsaves
    files: List[Tuple[str, bytes]] = []
    lines: List[str] = []
    if game_dir and os.path.isdir(game_dir):
        found: Dict[str, str] = {}
        for folder in dict.fromkeys((namedsaves.saves_dir(game_dir, wotr, overlay), game_dir)):
            try:
                names = os.listdir(folder)
            except OSError:
                continue
            for name in names:
                slot = name.upper()
                if SAVE_FILE.match(name) and slot not in found:
                    # (the file the game sees for that slot, whatever order the folder lists its spellings
                    # in: SAVE01.SAV over save01.sav beside it, #929)
                    path = namedsaves.visible_save(game_dir, slot, wotr, overlay)
                    if path:
                        found[slot] = path
        def when(path: str) -> float:
            try:
                return os.path.getmtime(path)
            except OSError:
                return 0.0
        newest = sorted(found.values(), key=when, reverse=True)[:SAVES_KEPT]
        wanted = [namedsaves.visible_save(game_dir, name, wotr, overlay) for name in GAME_FILES]
        for path in [p for p in wanted if p] + newest:
            got = _read(path)
            name = os.path.basename(path).upper()
            if got is None:  # (there, as it was just found, and held by another program, say)
                lines.append(f"  (saves/{name} is there but could not be read, so it is not in this zip.)")
                continue
            data = got[0]
            files.append((f"saves/{name}", data))
            typed = namedsaves.save_name(data, wotr) if SAVE_FILE.match(name) else None
            lines.append(f"  saves/{name}, written {_stamp(when(path))}" + (f": \"{typed}\"" if typed else ""))
        if not wanted[0]:
            lines.append(f"  ({GAME_FILES[0]} wasn't found: no game started from this folder yet, or the "
                         "game runs from another folder.)")
    else:
        lines.append("  (The game's folder isn't known, so no saves are in it.)")
    for path in logs:
        got = _read(path, LOG_BYTES)
        if got is None:
            continue
        data, before = got
        name = os.path.basename(path)
        if before not in (b"", b"\n"):  # (cut inside a line: from its first whole line)
            data = data[data.find(b"\n") + 1:]
        files.append((f"logs/{name}", private(data.decode("utf-8", errors="replace")).encode("utf-8")))
        lines.append(f"  logs/{name}" + (" (its end)" if before else ""))
    return files, lines


def write_report(folder: str, now: float, text: str, memory: bytes,
                 files: Iterable[Tuple[str, bytes]] = ()) -> str:
    """Save the report, the memory and FILES (name in the zip, bytes: bundle_files') as
    crash-logs/freeze-YYYY-MM-DD-HHMMSS.zip (a number after it if there is one already), the older
    ones past KEEP_REPORTS removed (prune); returns its path."""
    os.makedirs(folder, exist_ok=True)
    stem = os.path.join(folder, time.strftime("freeze-%Y-%m-%d-%H%M%S", time.localtime(now)))
    path, n = stem + ".zip", 1
    while os.path.exists(path):
        n += 1
        path = f"{stem}-{n}.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("freeze-report.txt", text)
        z.writestr("memory.bin", memory)
        for name, data in files:
            z.writestr(name, data)
    prune(folder, path)
    return path


REPORT_NAME = re.compile(r"freeze-\d{4}-\d\d-\d\d-\d{6}(-\d+)?\.zip")  # (write_report's names alone: Codex #703)


def prune(folder: str, kept: str, keep: int = KEEP_REPORTS) -> None:
    """The freeze reports in FOLDER past the newest KEEP removed (by time written, then name; KEPT,
    the one just written, never). Those with a later date than KEPT's, made while the computer's clock was ahead or
    KEPT while it is behind, are left and don't count: which of them are old can't be told. Only the Loader's own freeze-*.zip: the crash reports' text, a
    few KB each, a player's own freeze-before-upgrade.zip and anything else there left alone. One that can't be removed
    (held open) or whose date can't be read: left."""
    found = []
    try:
        now = os.path.getmtime(kept)
    except OSError:
        now = time.time()
    for name in os.listdir(folder):
        if REPORT_NAME.fullmatch(name) and os.path.join(folder, name) != kept:
            with contextlib.suppress(OSError):
                written = os.path.getmtime(os.path.join(folder, name))
                if written <= now:
                    found.append((written, name))
    for _, name in sorted(found, reverse=True)[max(0, keep - 1):]:
        try:
            os.remove(os.path.join(folder, name))
        except OSError:
            pass


def freeze_report(read: Callable[[int, int], bytes], hdr: Optional[int], ds: Optional[int], version: str,
                  switches: Dict[str, object], dice: str, dialogue: str, folder: str,
                  program_log: Callable[[], Optional[str]] = lambda: None, heading: str = "",
                  bundle: Callable[[Optional[bool]], Tuple[List[Tuple[str, bytes]], List[str]]] =
                  lambda sequel: ([], [])) -> str:
    """Watch the counters a moment, write the report and the memory; returns the zip's path.
    PROGRAM_LOG gives the end of Dark Sun Recompiled's dsun.log (read after the watch); HEADING, a
    line put first (why the report was written, when the Loader wrote it by itself); BUNDLE, the
    saves and logs to put in the zip as well (bundle_files'), told whether the game is the sequel
    (None: not known, its helper not found)."""
    now = time.time()
    memory = read(0, game.CONVENTIONAL_AND_UPPER)
    if hdr is None:  # (the dice log no longer attached: the game's memory overwritten, say, its DS lost)
        hdr = find_header(memory)
    first = recompiled_status(read)
    if hdr is not None:
        moved = _watch(read, hdr, WATCH_SECONDS)
    else:
        moved = None
        time.sleep(WATCH_SECONDS if first is not None else 0)
    status = (first, recompiled_status(read))
    text = report_text(read, hdr, ds, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now)), version,
                       switches, dice, dialogue, moved, status, program_log())
    files, listed = bundle(None if hdr is None else is_sequel(read, hdr))
    text += "\n".join(["", "This zip also has the files you need to play up to the freeze again. The Loader can't "
                           "save a stopped game, so these are the newest saves it had. memory.bin is the game's "
                           "memory as it stopped:"] + listed) + "\n"
    if heading:
        text = heading + "\n\n" + text
    return write_report(folder, now, private(text), memory, files)


def loader_report(read: Callable[[int, int], bytes], log, dice: str, dialogue: str, started: float,
                  heading: str = "") -> str:
    """freeze_report as the Loader writes it, from its window or headless: LOG the dice log (its
    header and data segment while attached, else found again), the switches as they are, the
    Loader's crash folder and Dark Sun Recompiled's dsun.log since STARTED (_program_log); with the
    saves and logs of loader_bundle."""
    from . import __version__, gamereports, launch  # (launch imports much: only when a report is written)
    attached = log is not None and log.attached
    hdr = log.tsr_hdr if attached else None
    ds = log.game.ds if attached and log.game is not None else None
    settings = launch.load_settings()
    return freeze_report(read, hdr, ds, __version__, launch.effective_switches(settings),
                         dice, dialogue, gamereports.CRASH_DIR,
                         lambda: _program_log(_program(settings, is_recompiled(read)), started),
                         heading, lambda sequel: loader_bundle(settings, sequel, is_recompiled(read)))


def _program(settings: dict, recompiled: bool) -> Optional[str]:
    """Dark Sun Recompiled's program whose dsun.log the report's text shows and its zip carries: the
    one launch() started; else, for a game the Loader attached to (RECOMPILED: its memory says it is
    that program's), the one the Loader would start. One answer for both, so they can't differ."""
    from . import launch
    return launch.STARTED or (launch.recompiled_program(settings) if recompiled else None)


def _program_log(program: Optional[str], since: float) -> Optional[str]:
    """What the report's text says of PROGRAM's dsun.log (None: no program known): its last lines if
    it was written since SINCE (gamereports.recompiled_log_tail: an older run's log is not shown as this
    run's). With no line to show, why, so the text and the zip (loader_bundle, which carries any log
    that can be read) agree: one that can't be read; an older one, when it was written; this run's,
    that it is empty or its end is all the lines the tail leaves out. None if there is no log."""
    from . import gamereports
    if not program:
        return None
    tail = gamereports.recompiled_log_tail(program, since)
    if tail is not None:
        return tail
    path = os.path.join(gamereports.recompiled_data(program), gamereports.RECOMPILED_LOG)
    try:
        written = os.path.getmtime(path)
    except OSError:
        return None
    if _read(path, 1) is None:
        return f"(there, last written {_stamp(written)}, but it could not be read: not in the zip either)"
    if written < since - 1:
        return f"(last written {_stamp(written)}: taken for an older run's, not shown)"
    left_out = ", ".join(word for word in gamereports.RECOMPILED_LOG_NOISE if word.startswith("["))
    return (f"(nothing to show: it is empty, or its end holds only lines left out here ({left_out} and their "
            f"repeats); the zip has it as logs/{gamereports.RECOMPILED_LOG})")


def loader_bundle(settings: dict, sequel: Optional[bool], recompiled: bool
                  ) -> Tuple[List[Tuple[str, bytes]], List[str]]:
    """bundle_files for the game this Loader runs: the folder launch() started (else the one the
    Options tab names; the sequel's found from it, SEQUEL telling which game when the helper was
    found), the Loader's settings.json, Dark Sun Recompiled's logs (the program started, else the one
    the Loader would start: _program), DOSBox-X's log and the headless Loader's play.log."""
    from . import gamereports, launch, ravager
    game_dir = launch.STARTED_DIR
    if game_dir is None or (sequel is not None and sequel != ravager.is_wotr_dir(game_dir)):
        chosen = settings.get("game_dir")
        game_dir = ravager.find_dir(chosen) if sequel else chosen
    wotr = bool(game_dir) and ravager.is_wotr_dir(game_dir)
    logs = [launch.SETTINGS]
    program = _program(settings, recompiled)
    if program:
        here = gamereports.recompiled_data(program)
        logs += [os.path.join(here, gamereports.RECOMPILED_LOG), os.path.join(here, "dsun-previous.log")]
    logs += [launch.DBX_LOG, os.path.join(launch.HERE, "play.log")]
    # (the saves where the running game has them: a game seen in memory (SEQUEL known) by the engine its
    # memory shows, Dark Sun Recompiled's C: the game folder alone, DOSBox's and DOSBox-X's cloud_saves over
    # it; not the Options tab's engine for the next start, which a Loader attached by Reconnect may differ
    # from, #934. No game seen: saves_overlay, the lock file's game or that choice)
    overlay = not recompiled if sequel is not None else launch.saves_overlay(settings)
    return bundle_files(game_dir, wotr, overlay, logs)


class Watch:
    """Notices Dark Sun Recompiled stopping: its window's clock still for WINDOW_STILL seconds (Windows
    calls a window that doesn't answer for 5 s not responding, and may close it), or the game's code
    entering no function for CODE_STILL. look() says why, once for each stop; it looks again once
    things move. Nothing on DOSBox (no status record)."""
    WINDOW_STILL, CODE_STILL, EVERY = 8.0, 15.0, 1.0

    def __init__(self) -> None:
        self.last: Optional[Status] = None
        self.since = {"window": 0.0, "code": 0.0}  # when each was last seen moving
        self.told = False
        self.next = 0.0

    def look(self, read: Callable[[int, int], bytes], now: float) -> Optional[str]:
        if now < self.next:
            return None
        self.next = now + self.EVERY
        status = recompiled_status(read)
        if status is None:
            self.last = None
            return None
        last, self.last = self.last, status
        if last is None:
            self.since = {"window": now, "code": now}
            return None
        if status.clock_ms != last.clock_ms:
            self.since["window"] = now
        if status.calendar or status.entered != last.entered:
            self.since["code"] = now
        window, code = now - self.since["window"], now - self.since["code"]
        if window < self.WINDOW_STILL and code < self.CODE_STILL:
            self.told = False
            return None
        if self.told:
            return None
        self.told = True
        if window >= self.WINDOW_STILL:
            return f"Dark Sun Recompiled's window has stopped answering ({window:.0f} s)"
        return f"The game's code has stopped running in Dark Sun Recompiled ({code:.0f} s)"


def load_from_block(memory: bytes) -> Optional[int]:
    """The game's load segment from its DOS memory block (named DSUNLOG, the sequel's DSUNLOG2: the PSP's
    256 bytes, then the program), for when its DS can't be found (overwritten)."""
    found = next((m.start() for m in re.finditer(rb"DSUNLOG(\0|2)", memory) if m.start() % 16 == 8), None)
    return None if found is None else (found - 8) // 16 + 1 + 0x10


def find_header(memory: bytes) -> Optional[int]:
    """DSCLOG's header in MEMORY (conventional and upper), by its signature on a paragraph (DSCLOG2's,
    SEQUEL_SIG, for the sequel)."""
    sigs = re.escape(HDR_SIG) + b"|" + re.escape(SEQUEL_SIG)
    return next((m.start() for m in re.finditer(sigs, memory) if m.start() % 16 == 0), None)
