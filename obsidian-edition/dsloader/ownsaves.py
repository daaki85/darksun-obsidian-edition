"""The mod's saves in a folder of their own, when the program that starts the Loader asks for it.

Dark Sun Recompiled, started by RecompLauncher, keeps everything it writes in RecompLauncher's data
folder and leaves the game's folder as it was. When it starts the Loader it names the folder for saves
in SAVES_ENV, and each game has its own folder there (NAMES), which the program reads and writes in place
of the game folder's saves and roster. Without SAVES_ENV nothing changes: folder() is None.

Only the mod's saves are kept there. The unmodded games have other folders: once the Loader has made Wake
of the Ravager's character sheets bigger (ravager.widen_files), the unmodded game can't read them.
"""

import contextlib
import json
import os
import re
import stat
import struct
import time
from typing import Dict, List, Optional, Set, Tuple

from .files import find_file, names_in

SAVES_ENV = "DS_LOADER_SAVES"
CLOUD_NOTE = "cloud-saves.json"  # (beside the saves: what bring_cloud copied there)
CLOUD_SAVES = "cloud_saves"  # GOG's folder, which its own shortcut puts over the game's in DOSBox
SAVE_NAME = re.compile(r"SAVE\d\d\.SAV")  # (the unmodded game's ten)
NAMES = ("shatteredlands-obsidian", "wakeofravager-obsidian")
SETTLED = 2.0  # seconds a save must be the same, so the game has finished it
SURELY_OLD = 3600.0  # seconds after which a save's date is believed (finished)
_SEEN: Dict[str, Tuple[Tuple[int, int], float]] = {}  # {save: (its bytes' hash and date, when they were first seen)}
LEFT_EMPTY = 5.0  # seconds after which an empty file is nobody's (a game empties a save first; some drives count by twos)
CHARACTERS = "CHARSAVE.GFF"  # (the roster, saved beside the saves)


def is_save(name: str) -> bool:
    """A save's or the roster's name, however it is spelt: on Linux too the game and the Loader find Save01.Sav."""
    return name.upper().endswith(".SAV") or name.upper() == CHARACTERS


def folder(game_dir: Optional[str], sure: bool = False) -> Optional[str]:
    """The folder of the saves of the game in GAME_DIR, or None when they are in the game's folder. SURE: an OSError
    where it can't be told which game that is, rather than the other game's folder."""
    from . import ravager
    base = os.environ.get(SAVES_ENV)
    if not base or not game_dir:
        return None
    return os.path.join(base, NAMES[ravager.is_wotr_dir(game_dir, sure)])


def finished(path: str) -> Optional[Tuple[bytes, int]]:
    """The save at PATH and its time in nanoseconds, or None while a game may still be writing it: changed as it
    was read, or since it was looked at SETTLED seconds ago (a part-written one can read as whole, and would be kept for
    good): so the first look at a save made lately gives None. Its date alone doesn't say that it is finished, for a
    shared drive's clock may be ahead or behind; one more than SURELY_OLD does."""
    with open(path, "rb") as f:
        before = os.fstat(f.fileno())
        data = f.read()
        after = os.fstat(f.fileno())
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or len(data) != after.st_size:
        return None
    if not time.time() - after.st_mtime > SURELY_OLD:
        now, seen = time.monotonic(), (hash(data), after.st_mtime_ns)
        if _SEEN.get(path, (None, 0))[0] != seen:
            _SEEN[path] = seen, now
        if now - _SEEN[path][1] < SETTLED:
            return None
    return data, after.st_mtime_ns


def waited(path: str) -> Optional[Tuple[bytes, int]]:
    """finished, given the moment it takes. None if it is still changing."""
    end = time.monotonic() + SETTLED + 1
    while (read := finished(path)) is None and time.monotonic() < end:
        time.sleep(0.05)
    return read


def _waited(path: str) -> Optional[Tuple[bytes, int]]:
    """waited, for a start's one look at a save just made. None too if it isn't whole: its writer was stopped or waits
    (#1750), for the game's files have their index last. A copy of it would hide the whole one for good, so it is left
    for a later start."""
    from .gff import GffError, read_gff
    read = waited(path)
    try:
        return read if read and read_gff(read[0]) else None
    except (GffError, struct.error):
        return None


def _taken(saves: str) -> Set[str]:
    """The names in SAVES in small letters, those of files left empty out."""
    return {name for name in names_in(saves) if not _left_empty(find_file(saves, name))}


def _left_empty(path: Optional[str]) -> bool:
    """Whether PATH is an empty file nobody is writing: no save, and where a drive has no renaming that writes over
    nothing, what a Loader stopped as it brought one leaves (gff.put_new). One emptied a moment ago is a save that a
    game is writing: replaced, the game would write into a file with no name."""
    try:
        found = path and os.stat(path)
    except OSError:
        return False
    return bool(found) and stat.S_ISREG(found.st_mode) and not found.st_size \
        and not 0 <= time.time() - found.st_mtime < LEFT_EMPTY


def _bring(to: str, data: bytes, when: int) -> bool:
    """DATA written as the save TO, unless there is one by now (a game was started meanwhile), however it is spelt
    (#1759): then that one stays."""
    from .gff import Changed, write_save
    there = find_file(os.path.dirname(to), os.path.basename(to))

    def still():
        if not _left_empty(there):
            raise Changed(f"{there} is being changed by another program")
    try:
        if _left_empty(there):
            write_save(there, data, b"", still, when)
        else:
            write_save(to, data, None, when=when)
    except (Changed, FileExistsError):
        return False
    return True


def played(game_dir: str, game_folder_too: bool) -> List[str]:
    """The folders the game in GAME_DIR has its saves in: the one of the saves' own alone, unless there is none or
    the engine doesn't use it (GAME_FOLDER_TOO); then the game's folder and its cloud_saves. OSError where it can't be
    told which game that is or whether it has a cloud_saves, or that leads to a place that isn't there now (its drive
    may be back in a moment): those saves would be neither locked nor kept. Of two that differ by their case, both."""
    own = folder(game_dir, sure=True)
    out = [own] if own else []
    if game_folder_too or not own:
        out.append(game_dir)
        names: List[str] = []
        with contextlib.suppress(FileNotFoundError):  # (no such game folder)
            names = sorted(name for name in os.listdir(game_dir) if name.lower() == CLOUD_SAVES)
        out += [path for name in names if stat.S_ISDIR(os.stat(path := os.path.join(game_dir, name)).st_mode)]
    return out


def gone(path: str, own: str) -> bool:
    """Whether the player deleted the game folder's save PATH in the game: Dark Sun Recompiled leaves the file
    there and writes a note in OWN, the saves' own folder, with the size and time of the copy it is about."""
    note = find_file(own, os.path.basename(path) + ".deleted")
    if note is None:
        return False
    try:
        with open(note, encoding="ascii") as f:
            size, when = map(int, f.read().split())
        found = os.stat(path)
    except (OSError, ValueError):
        return False
    return (size, when) == (found.st_size, int(found.st_mtime))


def roster(game_dir: str) -> str:
    """The roster the next start of the game in GAME_DIR would have, for a reader: nothing is copied for it (bring),
    as another Loader may be playing with those saves (#1753)."""
    own = folder(game_dir)
    return own and find_file(own, CHARACTERS) or find_file(game_dir, CHARACTERS) or os.path.join(game_dir, CHARACTERS)


def bring(game_dir: str) -> str:
    """Where the saves of the game in GAME_DIR are, with the game folder's saves and rosters copied there
    first if it is a folder of their own and lacks them: the Loader changes some of them before the game
    starts, and must not change the game folder's. GAME_DIR itself without such a folder."""
    from . import ravager
    own = folder(game_dir, sure=True)
    if own is None:
        return game_dir
    os.makedirs(own, exist_ok=True)
    there = _taken(own)  # (one that can't be listed stops here: every save in it looked missing, #1476)
    lacking = [path for path in ravager.sheet_files(game_dir)  # (both games name their saves and rosters alike)
               if os.path.basename(path).lower() not in there and not gone(path, own)]
    for path in lacking:
        with contextlib.suppress(OSError):
            finished(path)  # (all looked at once first, so that the wait is one for all)
    for path in lacking:
        read = _waited(path)  # (another Loader's game may be saving there)
        if read is not None:  # (else a later start's)
            _bring(os.path.join(own, os.path.basename(path).upper()), *read)  # (its date too: the oldest quick save is written over)
    return own


def _cloud_note(saves: str) -> Dict[str, List[int]]:
    """{save's name: [size, time] of the cloud_saves file it was copied from}. Not there or damaged: none, so
    the saves are copied as they were the first time."""
    try:
        with open(os.path.join(saves, CLOUD_NOTE), encoding="utf-8") as f:
            note = json.load(f)
    except (FileNotFoundError, ValueError):
        return {}
    return note if isinstance(note, dict) else {}


def bring_cloud(game_dir: str, saves: str) -> List[str]:
    """Wake of the Ravager's saves made from GOG's own shortcut, copied to SAVES, the folder the Loader's game
    reads. GOG's shortcut keeps them in the game folder's cloud_saves, which no engine the Loader starts mounts
    for this game, so they didn't show in its load window. Only a slot SAVES has nothing in is filled: with a
    save in both, the player's own choice is needed. cloud_saves is left as it is. One copied before whose slot is
    empty now was taken out by the player: it isn't copied again (#1516) unless GOG's game has saved that slot
    since. The names copied."""
    from . import ravager
    from .gff import write_atomic
    cloud = find_file(game_dir, CLOUD_SAVES)
    copied: List[str] = []
    if cloud is None or not os.path.isdir(cloud):
        return copied
    try:
        there, note = _taken(saves), _cloud_note(saves)
    except OSError:
        return copied  # (which ones the player took out can't be told: a later start's)
    for path in ravager.sheet_files(cloud):
        name = os.path.basename(path).upper()
        if not SAVE_NAME.fullmatch(name) or name.lower() in there:
            continue  # (the roster and the running game's files belong with the saves already there)
        found = os.stat(path)
        if note.get(name) == [found.st_size, found.st_mtime_ns // 10 ** 9]:
            continue
        read = _waited(path)
        if read is None:
            continue
        if not _bring(os.path.join(saves, name), *read):
            continue
        copied.append(name)
        note[name] = [len(read[0]), read[1] // 10 ** 9]  # (of what was copied: GOG's game may have saved since)
        write_atomic(os.path.join(saves, CLOUD_NOTE), json.dumps(note).encode())  # (after the save, never before it)
    return copied
