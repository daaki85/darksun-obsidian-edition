"""The mod's saves in a folder of their own, when the program that starts the Loader asks for it.

Dark Sun Recompiled, started by RecompLauncher, keeps everything it writes in RecompLauncher's data
folder and leaves the game's folder as it was. When it starts the Loader it names the folder for saves
in SAVES_ENV, and each game has its own folder there (NAMES), which the program reads and writes in place
of the game folder's saves and roster. Without SAVES_ENV nothing changes: folder() is None.

Only the mod's saves are kept there. The unmodded games have other folders: once the Loader has made Wake
of the Ravager's character sheets bigger (ravager.widen_files), the unmodded game can't read them.
"""

import contextlib
import hashlib
import json
import os
import re
import stat
import struct
import time
import zlib
from typing import Dict, Iterable, Iterator, List, Optional, Tuple

from . import look
from .files import find_file

SAVES_ENV = "DS_LOADER_SAVES"
CLOUD_NOTE = "cloud-saves.json"  # (beside the saves: what bring_cloud copied there)
COPIED_NOTE = "copied-saves.json"  # (beside the saves: which file each was copied from, and its bytes: _copied_again)
CLOUD_SAVES = "cloud_saves"  # GOG's folder, which its own shortcut puts over the game's in DOSBox
SAVE_NAME = re.compile(r"SAVE\d\d\.SAV")  # (the unmodded game's ten)
NAMES = ("shatteredlands-obsidian", "wakeofravager-obsidian")
SETTLED = 2.0  # seconds a save must be the same, so the game has finished it
_SEEN: Dict[str, Tuple[Tuple[int, int], float]] = {}  # {save: (its bytes' hash and date, when they were first seen)}
LEFT_EMPTY = 5.0  # seconds an empty file must stay so to be nobody's (a game empties a save first)
_EMPTY: Dict[str, Tuple[int, float]] = {}  # {empty file: (its date, when it was first seen so)}
CHARACTERS = "CHARSAVE.GFF"  # (the roster, saved beside the saves)
NOT_BROUGHT: Dict[Tuple[str, str], List[str]] = {}  # {what to say of them, before and after: the saves bring left out}
CHANGING = "Another program was changing these saves, so they aren't in the game's list yet", "The next start tries again."
OLDER = ("There were two different saves for each of these slots. The newer ones are in the game's list, and these older ones "
         "were left out", "To play one, use Put a save in a slot on the Loader's Options tab.")
STILL = ("Another program is changing these saves. The game's list has them as they were at an earlier start", "The next start tries again.")
AGAIN = ("These saves have changed in the game's folder since they were copied, so they were copied again",
         "The older copies are beside them, with .BAK added to their names.")
BOTH = ("These saves have changed in the game's folder since they were copied, and so have the copies in the game's list. "
        "Those stay in the list, and these were left out", OLDER[1])
BROUGHT: List[str] = []  # the names of the saves that the last bring copied from the game's folder
CUT_OFF = ("These saves were cut off as they were written, so they aren't in the game's list",
           "Save them again in the game that made them, or delete them.")


def is_save(name: str) -> bool:
    """A save's or the roster's name, however it is spelt: on Linux too the game and the Loader find Save01.Sav."""
    return name.upper().endswith(".SAV") or name.upper() == CHARACTERS


def folder(game_dir: Optional[str], sure: bool = False) -> Optional[str]:
    """The folder of the saves of the game in GAME_DIR, or None when they are in the game's folder. SURE: an OSError
    where it can't be told which game that is, rather than the other game's folder. While a game runs there, by what
    that one was started with (folderlock.saves_base)."""
    from . import folderlock, ravager
    if not game_dir:
        return None
    base = folderlock.saves_base(game_dir)
    if base is None:
        base = os.environ.get(SAVES_ENV)
    if not base:
        return None
    return os.path.join(base, NAMES[ravager.is_wotr_dir(game_dir, sure)])


@contextlib.contextmanager
def _told_why(path: str) -> Iterator[None]:
    """What to do said where this account may not read PATH."""
    try:
        yield
    except PermissionError as e:
        raise PermissionError(e.errno, "it can't be read with this account. Give the account the right to read it, "
                              "or move it to a folder outside the game's, and try again", path) from None


def read(path: str) -> bytes:
    with _told_why(path), open(path, "rb") as f:
        return f.read()


def finished(path: str) -> Optional[Tuple[bytes, int]]:
    """The save at PATH and its time in nanoseconds, or None while a game may still be writing it: changed as it
    was read, or since it was looked at SETTLED seconds ago (a part-written one can read as whole, and would be kept for
    good): so the first look at a save gives None. Its date says nothing of it: a shared drive's clock may be ahead or
    behind, and this computer's may just have been put right."""
    with _told_why(path), open(path, "rb") as f:
        before = os.fstat(f.fileno())
        data = f.read()
        after = os.fstat(f.fileno())
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or len(data) != after.st_size:
        return None
    now, seen = time.monotonic(), (hash(data), after.st_mtime_ns)
    if _SEEN.get(path, (None, 0))[0] != seen:
        _SEEN[path] = seen, now
    return (data, after.st_mtime_ns) if now - _SEEN[path][1] >= SETTLED else None


def settled(paths: Iterable[str]) -> Dict[str, Tuple[bytes, int]]:
    """finished for each of PATHS, given the moment it takes, one for them all; those still changing are left out. Each
    has its time from its own first look: on a slow drive that of the last ones is long after the first one's."""
    looked: Dict[str, Optional[float]] = dict.fromkeys(paths)  # {those left: when their first look was over}
    out: Dict[str, Tuple[bytes, int]] = {}
    while looked:
        for path, first in list(looked.items()):
            began = time.monotonic()
            there = finished(path)
            if there is not None:
                out[path] = there
            if there is not None or first is not None and began - first >= SETTLED + 1:
                del looked[path]
            elif first is None:
                looked[path] = time.monotonic()
        if looked:
            time.sleep(0.05)
    return out


def waited(path: str) -> Optional[Tuple[bytes, int]]:
    """settled, for PATH alone. None if it is still changing."""
    return settled([path]).get(path)


def copy_of(path: str, data: bytes, beside: Optional[str] = None) -> bool:
    """Whether PATH is a copy of DATA in a file of its own. One with a second name (a tool that looks for files alike
    may make one file of a slot and its copy) changes with that one, as the game writes in place. BESIDE: the save about to
    be changed, which may be a link to that very file (#1805)."""
    try:
        there = os.lstat(path)
        if not stat.S_ISREG(there.st_mode) or there.st_nlink > 1 or there.st_size != len(data):
            return False
        if beside is not None and look.real(beside) == look.real(path):
            return False
        with open(path, "rb") as f:
            return f.read() == data
    except OSError:
        return False


def _whole(data: bytes) -> bool:
    """Whether DATA is a whole save. If not, its writer was stopped or waits (#1750), for the game's files have their
    index last: a copy of it would hide the whole one for good, so it is left for a later start."""
    from .gff import GffError, read_gff
    try:
        return bool(read_gff(data))
    except (GffError, struct.error):
        return False


def _is_empty(path: str) -> bool:
    there = look.found(path)
    return there is not None and stat.S_ISREG(there.st_mode) and not there.st_size


def _left_empty(path: str) -> bool:
    """Whether PATH is an empty file nobody is writing: no save, and where a drive has no renaming that writes over
    nothing, what a Loader stopped as it brought one leaves (gff.put_new). One emptied a moment ago is a save that a
    game is writing: replaced, the game would write into a file with no name. So it must have been seen so LEFT_EMPTY
    seconds ago, by this computer's own count: its date may be another clock's."""
    if not _is_empty(path):
        _EMPTY.pop(path, None)
        return False
    date, now = os.stat(path).st_mtime_ns, time.monotonic()
    if _EMPTY.get(path, (None, 0))[0] != date:
        _EMPTY[path] = date, now
    return now - _EMPTY[path][1] >= LEFT_EMPTY


def _lacking(paths: Iterable[str], saves: str) -> Dict[str, Optional[str]]:
    """Those of PATHS whose name, however it is spelt (#1759), SAVES has no save for, each with the file left empty
    there in its place, or None. Where there is such a file, that is waited for, if there is a save to put there."""
    there = {path: find_file(saves, os.path.basename(path), sure=True) for path in paths}
    there = {path: old for path, old in there.items() if old is None or _is_empty(old) and _whole(read(path))}
    end = time.monotonic() + LEFT_EMPTY + 1
    while any([old and _is_empty(old) and not _left_empty(old) for old in there.values()]) and time.monotonic() < end:
        time.sleep(0.05)
    return {path: old for path, old in there.items() if old is None or _left_empty(old)}


def _left_out(why: Tuple[str, str], path: str) -> None:
    if is_save(os.path.basename(path)):  # (DARKRUN.GFF is the running game's: no save that a player can pick)
        NOT_BROUGHT.setdefault(why, []).append(path)


def _the_players(paths: Iterable[str]) -> List[str]:
    """Those of PATHS that are the player's own. An area test's, of any copy of the mod, are left out and told
    (NOT_BROUGHT): brought, they would stay as the player's for good."""
    from . import areatest
    out = []
    for path in paths:
        try:
            areatest.players(path)
            out.append(path)
        except areatest.Waiting as e:
            why = f"{e}. " if str(e) else "Your saves from before an area test aren't back yet. "
            _left_out((why + "So the game's list lacks these for now", ""), path)
    return out


def _bring(path: str, to: str, data: bytes, when: int, there: Optional[str], was: bytes = b"") -> bool:
    """DATA, the save at PATH, written as the save TO, or in place of THERE, a file left empty (or WAS, a copy to be made
    again), unless there is another by now (a game was started meanwhile), however it is spelt: then that one stays."""
    from .gff import Changed, write_save

    def still():
        if there and not was and not _left_empty(there):
            raise Changed(f"{there} is being changed by another program")
        players = [path, there] if there and was else [path]
        if len(_the_players(players)) < len(players):  # (a test began since)
            raise Changed(path)
        if read(path) != data:  # (or began and ended: a save of it may be what was read)
            _left_out(CHANGING, path)
            raise Changed(path)
    if not _whole(data):
        _left_out(CUT_OFF, path)
        return False
    try:
        write_save(there or to, data, was if there else None, still, when)
    except (Changed, FileExistsError):
        return False
    _note_copied(os.path.dirname(to), os.path.basename(to).upper(), path, data)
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
        for name in sorted(name for name in look.names(game_dir) or () if name.lower() == CLOUD_SAVES):
            path = os.path.join(game_dir, name)
            if look.found(path) is None:
                raise look.away(path)
            if look.is_folder(path):
                out.append(path)
    return out


def gone(path: str, own: str) -> bool:
    """Whether the player deleted the game folder's save PATH in the game: Dark Sun Recompiled leaves the file there and
    writes a note in OWN, the saves' own folder: the copy's size, its time and, since 0.3.0, its CRC-32 (own_saves.h).
    With one the time isn't asked for: a copy of the folder has another. A note that can't be read, or is none, says
    nothing: a save brought back is no loss."""
    note = find_file(own, os.path.basename(path) + ".deleted")
    if note is None:
        return False
    try:
        with open(note, encoding="ascii") as f:
            size, when, *checksum = f.read().split()
        found = os.stat(path)
        if int(size) != found.st_size or len(checksum) > 1:
            return False
        if not checksum:
            return int(when) == int(found.st_mtime)
        with open(path, "rb") as f:
            return zlib.crc32(f.read()) == int(checksum[0], 16)
    except (OSError, ValueError):
        return False


def roster(game_dir: str) -> str:
    """The roster the next start of the game in GAME_DIR would have, for a reader: nothing is copied for it (bring),
    as another Loader may be playing with those saves (#1753)."""
    own = folder(game_dir)
    return own and find_file(own, CHARACTERS) or find_file(game_dir, CHARACTERS) or os.path.join(game_dir, CHARACTERS)


def _to_bring(paths: Iterable[str], saves: str) -> Tuple[Dict[str, Tuple[bytes, int]], Dict[str, Optional[str]]]:
    """(settled for those of PATHS that SAVES lacks and that are the player's, _lacking's of them). What is left out is
    noted for the player (NOT_BROUGHT)."""
    lacking = _lacking(paths, saves)
    wanted = _the_players(lacking)
    out = settled(wanted)
    for path in wanted:
        if path not in out:
            _left_out(CHANGING, path)
    return out, lacking


def not_brought() -> Optional[str]:
    """What to tell the player of the saves that a start couldn't copy, or None."""
    return " ".join(f"{before}: {', '.join(paths)}. {after}".rstrip() for (before, after), paths in NOT_BROUGHT.items()) or None


def bring(game_dir: str) -> str:
    """Where the saves of the game in GAME_DIR are, with the game folder's saves and rosters copied there
    first if it is a folder of their own and lacks them: the Loader changes some of them before the game
    starts, and must not change the game folder's. GAME_DIR itself without such a folder. Shattered Lands in DOSBox has
    its saves in cloud_saves where GOG made one, and Dark Sun Recompiled had them beside it: of a slot in both the newer is
    copied, and the player is told of the other."""
    from . import quicksave, ravager
    NOT_BROUGHT.clear()
    del BROUGHT[:]
    own = folder(game_dir, sure=True)
    if own is None:
        return game_dir
    os.makedirs(own, exist_ok=True)
    # (both games name their saves and rosters alike)
    paths = [path for path in ravager.sheet_files(game_dir) if not gone(path, own)]
    cloud = None if ravager.is_wotr_dir(game_dir, True) else find_file(game_dir, CLOUD_SAVES, sure=True)
    _copied_again(own, game_dir, cloud)
    note = {}
    if cloud is not None and look.is_folder(cloud):
        note = _read_note(own, CLOUD_NOTE)
        paths += _uncopied(cloud, note)
    found, lacking = _to_bring(paths, own)
    slots: Dict[str, List[str]] = {}
    for path in lacking:
        slots.setdefault(os.path.basename(path).upper(), []).append(path)
    # (a slot with a save that can't be taken yet waits for it: it may be the newer)
    slots = {name: sorted(both, key=lambda path: found[path][1], reverse=True)
             for name, both in slots.items() if all(path in found for path in both)}
    for place in dict.fromkeys(os.path.dirname(newer) for newer, *_ in slots.values()):
        quicksave.brought(place, own, {name: found[newer] for name, (newer, *_) in slots.items()
                                      if os.path.dirname(newer) == place})
    for name, both in slots.items():
        taken = next((path for path in both if _bring(path, os.path.join(own, name), *found[path], lacking[path])), None)
        if taken is None:
            continue
        BROUGHT.append(name)
        for path in both:
            if both.index(path) > both.index(taken) and found[path][0] != found[taken][0]:
                _left_out(OLDER, path)
            if os.path.dirname(path) == cloud:  # (the one left out too: taken out of here, the slot stays empty)
                _note_cloud(own, note, name, found[path])
    return own


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _note_copied(saves: str, name: str, path: str, data: bytes) -> None:
    """The save NAME in SAVES noted as a copy of the file PATH, which was DATA."""
    note = _copies(saves)
    note[name] = [os.path.join(look.real(os.path.dirname(path)), os.path.basename(path)), _sha(data), _sha(data)]
    _write_note(saves, COPIED_NOTE, note)


def rewritten(path: str, before: bytes, after: bytes) -> None:
    """Before the Loader itself writes the save or roster PATH as AFTER where it was BEFORE (wider sheets, a roster's
    volume): still the copy that it was, if it was one."""
    saves, name = os.path.dirname(path), os.path.basename(path).upper()
    note = _copies(saves)
    if _sha(before) in note.get(name, ())[2:]:
        note[name].append(_sha(after))
        _write_note(saves, COPIED_NOTE, note)


def _spelt_alike(folder: str) -> str:
    """FOLDER, for comparing: a cloud_saves in small letters, however it is spelt."""
    parent, name = os.path.split(folder)
    return os.path.join(parent, CLOUD_SAVES) if name.lower() == CLOUD_SAVES else folder


def _copied_again(saves: str, *places: Optional[str]) -> None:
    """The saves in SAVES copied from one of the folders PLACES at an earlier start, copied again where that file is another
    by now: it may have been caught half written, for a program that syncs can stop longer than any wait in the middle of
    one (#1814). Only a copy that is still byte for byte what the Loader wrote, and it is kept beside the new one. Where
    the player has saved over it, that stays, and the player is told once of the other."""
    from . import quicksave, ravtransfer
    changed: Dict[str, Tuple[str, str, List[str]]] = {}
    try:
        copies = _copies(saves)
    except OSError:
        return  # (which of them the player saved over can't be told: a later start's)
    there = {_spelt_alike(look.real(place)): look.real(place) for place in places if place and look.is_folder(place)}
    for name, (path, was, *ours) in copies.items():
        folder = there.get(_spelt_alike(os.path.dirname(path)))
        mine = find_file(saves, name, sure=True) if folder else None
        try:
            if mine and not look.found(path):  # (a program that syncs may bring it back as save01.sav: #1818)
                path = find_file(folder, name, sure=True)
            if mine and path and _sha(read(path)) != was:
                changed[path] = name, mine, ours
        except OSError:
            continue  # (what can't be read now is a later start's)
    wanted = _the_players(changed)
    found = settled(wanted)
    olds = {path: read(changed[path][1]) for path in wanted}
    # (a slot that the game saved anew in DOSBox comes after what was saved before that: not in the place of its older save)
    newer = {path: found[path] for path in found if _whole(found[path][0]) and _sha(olds[path]) in changed[path][2]}
    for place in dict.fromkeys(map(os.path.dirname, newer)):
        quicksave.brought(place, saves, {changed[path][0]: save for path, save in newer.items() if os.path.dirname(path) == place})
    for path in wanted:
        name, mine, ours = changed[path]
        old, (data, when) = olds[path], found.get(path, (b"", 0))
        if not _whole(data):
            if _sha(old) in ours:
                _left_out(STILL, path)
        elif _sha(old) in ours:
            ravtransfer.kept_backup(mine, old)
            quicksave.rewritten(saves, name, old, data)
            if _bring(path, mine, data, when, mine, old):
                _left_out(AGAIN, mine)
                BROUGHT.append(name)
                if os.path.basename(os.path.dirname(path)).lower() == CLOUD_SAVES:
                    _note_cloud(saves, _read_note(saves, CLOUD_NOTE), name, (data, when))
        else:
            if name != CHARACTERS and old != data:  # (a roster changes with every game)
                _left_out(BOTH, path)
            _write_note(saves, COPIED_NOTE, {other: copy for other, copy in _copies(saves).items() if other != name})


def _read_note(saves: str, file: str) -> Dict[str, list]:
    """What FILE beside SAVES says of each save, by its name. Not there or damaged: nothing, so with CLOUD_NOTE the saves
    are copied as they were the first time ([size, time] of the cloud_saves file each was copied from)."""
    try:
        with open(os.path.join(saves, file), encoding="utf-8") as f:
            note = json.load(f)
    except (FileNotFoundError, ValueError):
        return {}
    return note if isinstance(note, dict) else {}


def _copies(saves: str) -> Dict[str, List[str]]:
    """COPIED_NOTE beside SAVES: {save's name: [the file it was copied from, that one's SHA-256, its own, and its own after
    each change of the Loader's]}."""
    return {name: copy for name, copy in _read_note(saves, COPIED_NOTE).items()
            if isinstance(copy, list) and len(copy) > 2 and all(isinstance(word, str) for word in copy)}


def copied_from(saves: str, place: str) -> Dict[str, List[str]]:
    """{save's name: COPIED_NOTE's SHA-256s} of those in SAVES that were copied from the folder PLACE. A note that can't be
    read says of none."""
    try:
        copies = _copies(saves)
    except OSError:
        return {}
    folder = _spelt_alike(look.real(place))
    return {name: copy for name, (path, *copy) in copies.items() if _spelt_alike(os.path.dirname(path)) == folder}


def _uncopied(cloud: str, note: Dict[str, List[int]]) -> List[str]:
    """The saves in CLOUD that aren't as NOTE says they were when they were copied."""
    from . import ravager
    return [path for path in ravager.sheet_files(cloud) for there in [os.stat(path)]
            if note.get(os.path.basename(path).upper()) != [there.st_size, there.st_mtime_ns // 10 ** 9]]


def _note_cloud(saves: str, note: Dict[str, List[int]], name: str, copied: Tuple[bytes, int]) -> None:
    data, when = copied
    note[name] = [len(data), when // 10 ** 9]  # (of what was copied: GOG's game may have saved since)
    _write_note(saves, CLOUD_NOTE, note)  # (after the save, never before it)


def _write_note(saves: str, file: str, note: Dict[str, list]) -> None:
    from .gff import write_atomic
    write_atomic(os.path.join(saves, file), json.dumps(note).encode())


def bring_cloud(game_dir: str, saves: str) -> List[str]:
    """Wake of the Ravager's saves made from GOG's own shortcut, copied to SAVES, the folder the Loader's game
    reads. GOG's shortcut keeps them in the game folder's cloud_saves, which no engine the Loader starts mounts
    for this game, so they didn't show in its load window. Only a slot SAVES has nothing in is filled: with a
    save in both, the player's own choice is needed. cloud_saves is left as it is. One copied before whose slot is
    empty now was taken out by the player: it isn't copied again (#1516) unless GOG's game has saved that slot
    since. The names copied."""
    from . import ravager
    cloud = find_file(game_dir, CLOUD_SAVES, sure=True)
    copied: List[str] = []
    if cloud is None or not look.is_folder(cloud):
        return copied
    _copied_again(saves, cloud)
    try:
        note = _read_note(saves, CLOUD_NOTE)
    except OSError:
        return copied  # (which ones the player took out can't be told: a later start's)
    # (one of the game folder's own that bring couldn't take yet comes before GOG's)
    own = {os.path.basename(path).upper() for path in ravager.sheet_files(game_dir) if saves != game_dir and not gone(path, saves)}
    # (the roster and the running game's files belong with the saves already there)
    wanted = [path for path in _uncopied(cloud, note) for name in [os.path.basename(path).upper()]
              if SAVE_NAME.fullmatch(name) and name not in own]
    found, lacking = _to_bring(wanted, saves)
    for path, (data, when) in found.items():
        name = os.path.basename(path).upper()
        if not _bring(path, os.path.join(saves, name), data, when, lacking[path]):
            continue
        copied.append(name)
        _note_cloud(saves, note, name, (data, when))
    return copied
