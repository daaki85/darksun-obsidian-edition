"""One Loader at a time on a game, whichever Obsidian Edition folder it runs from.

launch.GAME_LOCK is the mod folder's own: an old version's folder and a new one's side by side, as an update
leaves them, each had its own and could run one game together, changing the same saves and roster under each
other. This second lock, NAME, is in the folder the game's saves are in (the game's own, or the one Dark Sun
Recompiled was given for them: ownsaves), so every Loader that uses those saves meets it. Where a save is a link,
or the folder is, the one it really is in has the lock too (places): it may be another game's. cloud_saves has one of its own.

It is the operating system's lock on the file, as GAME_LOCK is, so it goes with the Loader that held it, however
that ended. The file says who holds it and which game runs, with the time each began: a number the system has
since given to another program is never taken for them. A file left behind is therefore no lock, and keeps nobody
from the game: it stays there, empty, once nobody has it. A game outlives its Loader's lock, so its file is marked
before the game's program runs (may_run) and names it right after (note): one still marked, or whose words aren't a
Loader's (_ours), may stand for a running game or be a save, and is refused and not touched. A folder where nothing can be
changed has none; one where the saves can be, and no lock made, is refused (launch.take_lock). Which folders need one
is asked as the start begins (hold) and once more just before the program runs (ready). A Loader from before
3.0.0 doesn't know this file, and nor does the game's own shortcut.
"""

import contextlib
import errno
import functools
import json
import os
import stat
import subprocess
import sys
import threading
import time
from typing import Callable, Dict, Iterable, List, Optional, Tuple

from . import look, ownsaves
from .files import find_file
from .process import process_running

NAME = "obsidian-edition.lock"
# {the lock file's path: {"fd", "what", "game": what note() was told, or None, "unsure": may_run's mark is on it}}
_HELD: Dict[str, dict] = {}
PLAYED: Dict[str, List[str]] = {}  # {the game's folder of the start that holds them: the folders of its saves}
_joined: Optional[Tuple[dict, str, str, str]] = None  # (the game follow found, its folder, what follows it, its launch.ENGINE_LINE)
# one change of the held locks at a time: launch.locks_kept looks at them from a thread of its own
BUSY = threading.RLock()
ROUNDS = 5  # (times the places are asked anew while locks are taken, where they keep changing)


def alone(do: Callable) -> Callable:
    """DO with the held locks to itself (BUSY)."""
    @functools.wraps(do)
    def call(*args, **kw):
        with BUSY:
            return do(*args, **kw)
    return call


def path_for(game_dir: str) -> str:
    return _lock_in(ownsaves.folder(game_dir) or game_dir)


def _lock_in(folder: str) -> str:
    return os.path.join(os.path.realpath(folder), NAME)


def _unseen(folder: str, e: OSError) -> Exception:
    from . import launch
    with contextlib.suppress(OSError):
        if e.errno in look.NOWHERE and e.filename and look.is_link(e.filename):  # (a cloud_saves whose drive is off)
            return launch.GameBusy(
                f"{e.filename} leads to {os.readlink(e.filename)}, which isn't there now. The game's saves may be there. If "
                "that is on another drive or a network, connect it. If nothing needs that link any more, take it "
                "away. Then start the game again.")
    return launch.GameBusy(
        f"The Loader can't see which saves are in {folder} ({e.strerror or e}), so it can't keep a second game "
        "from writing over them. Let this account open that folder, then start the game again.")


def _played(game_dir: str, game_folder_too: bool) -> List[str]:
    """ownsaves.played, or GameBusy where that can't be told."""
    try:
        return ownsaves.played(game_dir, game_folder_too)
    except OSError as e:
        raise _unseen(game_dir, e) from None


def _saves_in(folder: str, links: bool = False) -> List[str]:
    """The paths of the files in FOLDER that a game writes its saves and its party in (LINKS: those that are links)."""
    from . import ravager
    return [os.path.join(folder, name) for name in (look.links(folder) if links else look.names(folder) or ())
            if ownsaves.is_save(name) or name.upper() in ravager.SHEET_FILES]


def _led_to(path: str) -> Optional[str]:
    """The folder the save PATH is really in where it is a link; None where it isn't, or leads to no file and to no place
    for one that this account can go to."""
    if not look.is_link(path):
        return None
    there = look.found(path, denied=True)
    if there is not None and not stat.S_ISREG(there.st_mode):
        return None
    folder = os.path.dirname(look.real(path))
    there = look.found(folder, denied=True)
    return folder if there is not None and stat.S_ISDIR(there.st_mode) else None


def places(folders: Iterable[str], unlisted: bool = False, seen: bool = False) -> List[str]:
    """The lock files that guard the saves in FOLDERS: each folder's, and that of the folder a linked save is
    really in (a slot kept in a synced folder, or led into another game's: #1726). GameBusy for a folder that can't be
    listed: which saves are links can't be told (#1752). UNLISTED: its own lock alone then, for one save the player asked
    to have written though the folder can't be looked into (#957). SEEN: those that can be told now, and no GameBusy."""
    from . import launch
    out: List[str] = []
    for folder in folders:
        try:
            out.append(look.real(folder))
            saves = _saves_in(folder, links=seen)
        except OSError as e:
            if seen or unlisted and out and isinstance(e, PermissionError):
                continue
            raise _unseen(folder, e) from None
        for path in saves:
            try:
                real = _led_to(path)
            except OSError as e:
                if seen:
                    continue
                raise launch.GameBusy(
                    f"The Loader can't see where the save {path} leads ({e.strerror or e}), so it can't keep a second game "
                    "from writing over it. If it is on another drive or a network, connect that, then start the game "
                    "again.") from None
            if real:
                out.append(real)
    return list(dict.fromkeys(_held_as(os.path.join(folder, NAME)) for folder in out))


def _held_as(path: str) -> str:
    """The lock file PATH, by the path this process holds it as: the same folder may be reached by two (a second mount), and
    asked for by the other this Loader was in its own way."""
    from . import launch
    if path in _HELD:
        return path
    return next((one for one, held in _HELD.items() if launch.still_there(held["fd"], path)), path)


def _led_writable(folders: Iterable[str], folder: str, seen: bool = False) -> bool:
    """Whether a linked save in FOLDERS is a file in FOLDER that can be written, whatever its name there. SEEN: as far as
    can be told now, and no OSError."""
    for one in folders:
        try:
            for path in _saves_in(one, links=seen):
                try:
                    if _led_to(path) == folder and look.found(path, denied=True) is not None and _writable(path):
                        return True
                except OSError:
                    if not seen:
                        raise
        except OSError:
            if not seen:
                raise
    return False


def _space() -> str:
    """The set of process numbers this program lives in (Linux: a container has its own), or ""."""
    try:
        return os.readlink("/proc/self/ns/pid") if sys.platform.startswith("linux") else ""
    except OSError:
        return ""


def began(pid: int) -> str:
    """When process PID began, as this system counts it ("" if it can't be told), and on Linux its _space."""
    from . import launch
    try:
        if os.name == "nt":
            return launch.process_began(pid)
        if not sys.platform.startswith("linux"):  # (macOS: no /proc. One time zone and language: the words are compared)
            return "_".join(subprocess.run(
                ["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, timeout=5,
                env={**os.environ, "TZ": "UTC0", "LC_ALL": "C"}).stdout.split())
        with open(f"/proc/{pid}/stat", encoding="ascii", errors="replace") as f:
            return f"{f.read().rpartition(')')[2].split()[19]} {_space()}".strip()
    except (OSError, IndexError, subprocess.SubprocessError):
        return ""


UNKNOWN = "?"  # (written where it couldn't be told when a game began: it runs as long as its number does)


def game_began(pid: int, before: str = "") -> str:
    """When the game PID, just started, began: asked more than once, then BEFORE (known since an earlier look), and UNKNOWN
    rather than nothing. With nothing a game that a script started was known by its name, another one, and
    counted as ended."""
    for _ in range(3):
        now = began(pid)
        if now:
            return now
        time.sleep(0.01)
    return before or UNKNOWN


def elsewhere(then: str) -> bool:
    """Whether a process that began THEN has its number in another container: nothing here can say if it still runs."""
    theirs, here = then.partition(" ")[2], _space()
    return bool(theirs and here) and theirs != here


def same_process(pid: int, then: str, program: str = "") -> bool:
    """Whether process PID still is the one that began THEN: in doubt, yes. Where that wasn't written down (an older
    Loader's), whether it runs PROGRAM."""
    from . import launch
    if elsewhere(then):
        return True
    if not 0 < pid < 1 << 31 or not process_running(pid):
        return False
    if not then:
        return launch.game_alive(pid, program)
    if then == UNKNOWN:
        return True
    now = began(pid)
    return now.partition(" ")[0] == then.partition(" ")[0] if now else process_running(pid)


def _runs(who: Optional[dict]) -> bool:
    """Whether WHO, a process as the file has it, is still that process."""
    return isinstance(who, dict) and isinstance(who.get("pid"), int) \
        and same_process(who["pid"], str(who.get("began") or ""), str(who.get("program") or ""))


def _said(text: str) -> dict:
    """The words of a lock file, or none."""
    try:
        said = json.loads(text)
    except (ValueError, RecursionError):
        return {}
    return said if isinstance(said, dict) else {}


def _process(said: object, *words: str) -> bool:
    return isinstance(said, dict) and set(said) >= {"pid", "began", *words} and type(said["pid"]) is int \
        and all(isinstance(said[word], str) for word in ("began", *words))


def _ours(text: str) -> bool:
    """Whether TEXT is what _write writes, word for word of its kind: a file that only looks like it is the player's
    (#1767). A later version's may have more words."""
    said = _said(text)
    return set(said) >= {"loader", "what", "folder", "game"} and (said["loader"] is None or _process(said["loader"])) \
        and isinstance(said["what"], str) and isinstance(said["folder"], str) \
        and (said["game"] is None or _process(said["game"], "program"))


def _read(path: str) -> dict:
    """What the lock file PATH says, for a message or a first look: nothing where it can't be read. Whether a game runs
    is asked of launch.lock_text, once it is held."""
    for _ in range(5):
        try:
            with open(path, encoding="utf-8") as f:
                said = json.load(f)
            return said if isinstance(said, dict) else {}
        except OSError:
            break
        except (ValueError, RecursionError):  # (being written, perhaps)
            time.sleep(0.02)
    return {}


def _write(held: dict, holder: bool = True) -> None:
    """The file of HELD says who holds it (HOLDER: this Loader, or nobody any more) and its game. OSError if it can't be
    written."""
    from . import launch
    held["said"] = None
    held["said"] = launch.write_lock(held["fd"], json.dumps({
        "loader": {"pid": os.getpid(), "began": began(os.getpid())} if holder else None, "what": held["what"],
        "folder": launch.HERE, "game": held["game"]}), bool(held["game"]))


def _busy(path: str, locked: bool = True) -> Exception:
    """The refusal when another Loader holds PATH (LOCKED: the system says so, not only its words)."""
    from . import launch
    said = _read(path)
    loader = said.get("loader") if isinstance(said.get("loader"), dict) else {}
    who = f"{said.get('what') or 'another Loader'} (process {loader.get('pid', '?')})"
    where = f" of the Obsidian Edition folder {said['folder']}" if said.get("folder") else ""
    return launch.GameBusy(
        f"The game in {os.path.dirname(path)} is already started or followed by {who}{where}. Two at once would "
        "write over each other's saves: close that Loader and its game first."
        + ("" if locked else launch.doubt_line(path, str(loader.get("began") or ""))))


def _running(path: str, game: dict) -> Exception:
    from . import launch
    return launch.GameBusy(
        f"The game in {os.path.dirname(path)}, started by another Obsidian Edition folder's Loader that has closed "
        f"since, is still running (process {game['pid']}). Close that game first: two at once would write over each "
        "other's saves." + launch.doubt_line(path, str(game.get("began") or "")))


def _others(text: str, locked: bool) -> bool:
    """Whether the words TEXT name another Loader that still runs (launch.take_lock's HOLDER_RUNS)."""
    loader = _said(text).get("loader")
    if not isinstance(loader, dict) or loader.get("pid") == os.getpid() and not elsewhere(str(loader.get("began") or "")):
        return False
    return _runs(loader) and not (locked and (not loader.get("began") or elsewhere(loader["began"])))


def _others_there(held: dict, path: str, words: str) -> Optional[Exception]:
    """The refusal where WORDS, what the file of HELD at PATH says, name another Loader that runs, or another game than
    this one's."""
    game = _said(words).get("game")
    if _others(words, False):
        return _busy(path, False)
    return _running(path, game) if _runs(game) and game["pid"] != (held["game"] or {}).get("pid") else None


def _take(path: str, what: str, game: Optional[dict] = None) -> Optional[dict]:
    """PATH held by this process as WHAT, with the game its file says still runs, or None where there can be no
    lock. Raises GameBusy if another process holds it, or the file can't be the lock or be written. GAME: this
    Loader's own that writes there already. Then GameBusy where the file names another that runs, and one that can't
    be written is held all the same: keep writes it as soon as it can."""
    from . import launch
    fd = launch.take_lock(path, lambda locked: _busy(path, locked), _others, _ours)
    if fd is None:
        return None
    theirs = _said(launch.lock_text(fd, path)).get("game")
    theirs = theirs if _runs(theirs) else None
    if game and theirs and theirs["pid"] != game["pid"]:
        launch.close_lock(fd)
        raise _running(path, theirs)
    _HELD[path] = {"fd": fd, "what": what, "game": game or theirs, "unsure": False, "said": None}
    try:
        _write(_HELD[path])
        first = launch.still_first(fd, _HELD[path]["said"])
    except OSError as e:
        if game:
            return _HELD[path]
        _drop(path)
        raise launch.GameBusy(launch.unwritten_lock_line(path, e)) from None
    if not first:
        launch.close_lock(_HELD.pop(path)["fd"])
        raise _busy(path)
    return _HELD[path]


def _drop(path: str) -> None:
    """PATH let go."""
    _let_go(_HELD.pop(path))


def _let_go(held: dict) -> None:
    """HELD's file let go. Its words stay while the game runs, or may; they name no holder then (and the game, where it
    couldn't be written down before: the disk may have room now)."""
    from . import launch
    if launch.anothers(held, _ours):
        launch.close_lock(held["fd"])
        return
    runs = _runs(held["game"])
    if runs:
        with contextlib.suppress(OSError):
            _write(held, holder=False)
    launch.drop_lock(held["fd"], held["unsure"] or runs)


def _have(path: str) -> bool:
    """Whether this process holds PATH. Not if its folder was moved and another is there now: that one is anybody's."""
    from . import launch
    return path in _HELD and launch.still_there(_HELD[path]["fd"], path)


def _get(path: str, what: str, game: Optional[dict] = None) -> Optional[dict]:
    """PATH held, if it isn't yet (_take). Where its folder or the file was replaced since, the lock on what was there is
    let go and the new one's taken, with the game of this Loader's that still runs: it writes there now. While it runs the
    old one is let go last, and stays held where the new one can't be had: keep then tries again. GAME: as _take's."""
    from . import launch
    if _have(path):
        return _HELD[path]
    old = _HELD.pop(path, None)
    if old and _runs(old["game"]):
        game = old["game"]
    elif old:
        _let_go(old)
        old = None
    held = None
    try:
        held = _take(path, what, game)
    finally:
        if old and held:
            _let_go(old)
        elif old:
            _HELD[path] = old
    return held


def _virtual(folder: str) -> Optional[str]:
    """Where Windows puts what an old program such as GOG's DOSBox writes in FOLDER, one of its own folders that this
    account can't change: the game's saves are there then."""
    base = os.environ.get("LOCALAPPDATA")
    if os.name != "nt" or not base:
        return None
    for name in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "SystemRoot", "ProgramData"):
        root = os.path.normcase(os.environ.get(name) or "")
        if root and os.path.normcase(folder).startswith(root + os.sep):
            return os.path.join(base, "VirtualStore", os.path.splitdrive(folder)[1].lstrip("\\/"))
    return None


def _get_all(folders: List[str], what: str) -> None:
    """Every lock that the saves in FOLDERS need (places), held. Asked anew once they are: a slot may have been made a link
    meanwhile, or a look have failed."""
    from . import launch
    none: List[str] = []  # (no lock to be had, and nothing to guard)
    for _ in range(ROUNDS):
        wanted = [path for path in places(folders) if path not in none and not _have(path)]
        if not wanted:
            return
        for path in wanted:
            if _held_as(path) == path and _get(path, what) is None:
                if _led_writable(folders, os.path.dirname(path)):
                    raise launch.GameBusy(launch.no_lock_line(path))
                none.append(path)
                virtual = _virtual(os.path.dirname(path))
                if virtual:
                    with contextlib.suppress(OSError):
                        os.makedirs(virtual, exist_ok=True)
                    _get(os.path.join(virtual, NAME), what)
    raise launch.GameBusy(launch.moved_line(wanted[0]))


@alone
def hold(game_dir: str, what: str, game_folder_too: bool = False) -> None:
    """The locks of the game in GAME_DIR's saves taken for WHAT, before a start: the folder of their own, or the
    game's, or both (GAME_FOLDER_TOO). GameBusy if another Loader has one, or the game one started still runs. Then each
    save there is a file of its own (_part_saves)."""
    from . import launch
    folders = _played(game_dir, game_folder_too)
    release(but=places(folders))
    if ownsaves.SAVES_ENV in os.environ:
        try:  # (the folder of the saves' own: with none there yet there would be no lock, and the start makes it)
            os.makedirs(folders[0], exist_ok=True)
        except OSError as e:
            raise launch.LaunchError(f"The folder for the saves, {folders[0]}, couldn't be made ({e.strerror or e}). "
                                     "Let this account write there, then start the game again.") from None
    PLAYED[game_dir] = folders
    _get_all(folders, what)
    for path, held in list(_HELD.items()):
        if _runs(held["game"]):
            _drop(path)
            raise _running(path, held["game"])
    _part_saves(folders)


@alone
def ready(game_dir: str, game_folder_too: bool) -> None:
    """Just before the program runs on GAME_DIR's saves (GAME_FOLDER_TOO, by the engine it runs in): the game's files took
    seconds or more to make, and a folder may have been moved, a slot made a link, a lock let go. LaunchError unless
    everything hold saw to is still so."""
    from . import launch
    folders = _played(game_dir, game_folder_too)
    _part_saves(folders)  # (first: it may wait for a save to be finished)
    for path in places(folders):
        folder = os.path.dirname(path)
        if not _have(path) and (path in _HELD or launch._can_change(folder) or _led_writable(folders, folder)):
            raise launch.LaunchError(launch.moved_line(path))
        if path in _HELD:
            launch.still_ours(path, _HELD[path], _write)


def _writable(path: str) -> bool:
    """Whether this account can write in the save PATH where it is, as the game does. In doubt, yes."""
    try:
        os.close(os.open(path, os.O_WRONLY | getattr(os, "O_NONBLOCK", 0)))
    except OSError as e:
        return e.errno not in look.DENIED + (errno.EROFS,) or getattr(e, "winerror", None) in (32, 33)  # (in use)
    return True


def _part_saves(folders: Iterable[str]) -> None:
    """Each save in FOLDERS that has a second name (a hard link: a copy of the game made that way, a tool that joins
    files with the same bytes) made a file of its own, with its bytes and its date; what else had the name keeps it. The
    game writes in a save where it is, so under the other name, in a folder whose lock nobody asked for, another game's
    save or a kept copy changed with it (#1765). LaunchError where that can't be done. One this account can't write in
    is left: nor can the game."""
    folders = list(folders)
    for _ in range(ROUNDS):  # (one may have got its second name while another was waited for)
        parted = [folder for folder in folders if _part_once(folder)]
        if not parted:
            return
    from . import launch
    raise launch.LaunchError(
        f"Another program keeps joining the saves in {parted[0]} with other files (hard links), so the game would write "
        "over both. Close that program, then start the game again.")


def _part_once(folder: str) -> bool:
    """_part_saves' work in FOLDER, each save looked at once. Whether there was one to part."""
    from . import launch
    try:
        saves, parted = _saves_in(folder), False
    except OSError as e:
        raise _unseen(folder, e) from None
    for part in (ownsaves.finished, _part):  # (all looked at first: one made lately is looked at twice, seconds apart)
        for path in saves:
            try:
                there = look.found(path, denied=True)
                if there is not None and there.st_nlink > 1 and stat.S_ISREG(there.st_mode) and _writable(path):
                    part(path)
                    parted = True
            except OSError as e:
                raise launch.LaunchError(
                    f"The save {path} is the same file as another one, under a second name (a hard link), so the game would "
                    f"write over both. The Loader couldn't separate the two ({e.strerror or e}). Copy the save to another "
                    "folder and check that the copy is there. Then delete the save here, put the copy in its place and "
                    "start the game again.") from None
    return parted


def _part(path: str) -> None:
    """The save PATH in a file of its own: its owner and the rest that is kept with it too, where this
    account may."""
    from . import gff
    there, read = os.stat(path), ownsaves.waited(path)
    if read is None:
        raise OSError(errno.EBUSY, "another program is writing it")
    beside = {}
    if hasattr(os, "listxattr"):
        with contextlib.suppress(OSError):
            beside = {name: os.getxattr(path, name) for name in os.listxattr(path)}
    gff.write_save(path, read[0], read[0], when=read[1])
    now = os.stat(path)
    if now.st_nlink > 1:
        raise OSError(errno.EMLINK, "it still has another name")
    if hasattr(os, "chown") and (now.st_uid, now.st_gid) != (there.st_uid, there.st_gid):
        for owner in ((there.st_uid, there.st_gid), (-1, there.st_gid)):
            with contextlib.suppress(OSError):
                os.chown(path, *owner)
                os.chmod(path, there.st_mode & 0o7777)
                break
    for name, value in beside.items():
        with contextlib.suppress(OSError):
            os.setxattr(path, name, value)


@alone
def may_run() -> None:
    """The held files marked: the game's program runs next (launch._may_run). LaunchError where one can't be."""
    from . import launch
    for path, held in _HELD.items():
        held["unsure"], held["said"] = True, None
        try:
            launch.unsure_lock(held["fd"])
        except OSError as e:
            raise launch.LaunchError(launch.unwritten_lock_line(path, e)) from None


@alone
def not_run() -> None:
    """may_run's marks taken off again: nothing was started."""
    for held in _HELD.values():
        if held["unsure"]:
            held["unsure"] = False
            with contextlib.suppress(OSError):  # (left marked: let go, it is emptied)
                _write(held)


@alone
def note(pid: int, program: str) -> None:
    """The game just started, kept in the held lock's file: another folder's Loader leaves it alone even once this
    one has closed. Where it can't be written may_run's mark stays, which does the same, and the player is told. Never
    without may_run before the program runs: a disk that takes nothing more would then leave the game unrecorded."""
    from . import launch
    for path, held in _HELD.items():
        before = held["game"] or {}
        when = game_began(pid, before.get("began", "") if before.get("pid") == pid else "")
        held["game"] = {"pid": pid, "began": when, "program": os.path.basename(os.path.realpath(program)) if program else ""}
        held["unsure"] = False  # (this Loader knows the game now, whatever the file says)
        launch.record(path, lambda: _write(held))


@alone
def keep() -> List[str]:
    """While this Loader's game runs: the lock of a folder that was replaced, or a file taken away (a program that syncs
    or tidies up), taken anew, and that of a folder a slot was led to since. What to tell the player of each that couldn't
    be: it is tried again at the next look."""
    from . import launch
    lost: List[str] = []
    what = next((held["what"] for held in _HELD.values()), _joined[2] if _joined else "")
    wanted: Dict[str, Optional[dict]] = {path: None for path in _HELD}  # {a lock file: the game that writes there}
    played: List[str] = []
    for start, folders in PLAYED.items():
        found = places(folders, seen=True)  # (what can't be looked into now is looked at again)
        game = next((_HELD[path]["game"] for path in found if path in _HELD and _runs(_HELD[path]["game"])),
                    _joined[0] if _joined and start == joined()[0] else None)
        if game:
            played += folders
            for path in found:
                wanted.setdefault(path, game)
    for path, game in wanted.items():
        old = _HELD.get(path)
        try:
            # (a folder away for now, a drive or a network, is looked at again; so is a file that can't be: it may be ours yet)
            there = old and launch.still_there(old["fd"], path, doubt=True)
            if not there and not look.is_folder(os.path.dirname(path)):
                continue
            held = old if there else _get(path, what, game)
            if held:
                lost += launch.still_said(path, held, _write, _ours, _others_there, _runs(held["game"]))
            elif old or _led_writable(played, os.path.dirname(path), seen=True):
                lost.append(launch.lost_line(path))
        except launch.LaunchError as e:
            if not (old and launch.still_there(old["fd"], path)):  # (else only the look had failed)
                lost.append(str(e))
        except OSError:
            pass
    return lost


def follow(pid: int, what: str) -> str:
    """Before a Loader follows the running game PID: the locks of the folder it plays in (_playing) held, as a start holds
    them, and looked after from then on (keep). GameBusy if another Loader has them. What to tell the player, where no lock
    could be had."""
    from . import launch
    from .process import arguments, parents
    global _joined
    pids, said = [pid, *parents(pid)], arguments(pid)  # (asked first: it may take a while)
    with BUSY:
        own = [path for path, held in _HELD.items() if held["game"] is None or _names(held["game"], pids)]
        if own:  # (this Loader's own game, or the one it is starting)
            for path in own:
                _get(path, what)
            return ""
        before, joined_before = set(_HELD), _joined
        try:
            game, folder, plays = _playing(pids, said)
            if not game or not folder:
                _joined = (game, "", what, plays) if game else joined_before  # (its engine is known all the same: launch.saves_overlay)
                return launch.unguarded_line()
            lost = _join(folder, game, what, plays)
        except BaseException:
            _joined = joined_before
            for path in [path for path in _HELD if path not in before]:
                _drop(path)
            raise
        launch.look_anew()
        return lost


def played_from(pid: int) -> Optional[Tuple[str, str]]:
    """(the folder, the engine: launch.DOSBOX or RECOMPILED) that the running game PID plays from and in, whichever mod
    folder's Loader started it. None where nothing says, or it can't be told now: never a guess (the folder on the Options
    tab may be another copy, whose saves aren't this game's). Where its saves are, namedsaves.saves_dir says by these once
    this Loader follows the game."""
    from . import launch
    from .process import arguments, parents
    pids, said = [pid, *parents(pid)], arguments(pid)
    with BUSY:
        try:
            if _joined and _names(_joined[0], pids):
                _, folder, _, plays = _joined
            else:
                _, folder, plays = _playing(pids, said)
        except launch.LaunchError:
            return None
        engine, saves = _told(plays)
        return (folder, engine) if folder and saves is not None else None


def _playing(pids: List[int], said: List[str]) -> Tuple[Optional[dict], str, str]:
    """The game of the process PIDS[0] with the command line SAID, in a lock file's words, the folder it plays in and its
    launch.ENGINE_LINE, "" for each that nothing says, or (None, "", ""). Every game a Loader starts has its mod folder on its command line, and that one's lock file says both
    (launch.game_started; it may name the script or the container that started the process, one of PIDS after it).
    Else a game folder on the command line itself: which engine it is, and whether its saves have a folder of their own,
    nothing says."""
    from . import launch
    given = next((arg for arg in said if os.path.isabs(arg) and find_file(arg, "DSUN.EXE")), "")
    game, folder, plays = launch.game_started(pids, said, given)
    if game or not given:
        return game, folder, plays
    return {"pid": pids[0], "began": game_began(pids[0]), "program": os.path.basename(said[0])}, given, ""


def _played_now(folder: str, game_folder_too: bool) -> List[str]:
    """The folders of the game in FOLDER's saves (ownsaves.played), those that can't be told now or aren't there now too:
    keep looks at them again."""
    from . import launch
    try:
        return _played(folder, game_folder_too)
    except launch.GameBusy:
        out = [ownsaves.folder(folder), folder]
        with contextlib.suppress(OSError):
            out += [os.path.join(folder, name) for name in look.names(folder) or () if name.lower() == ownsaves.CLOUD_SAVES]
        return [one for one in out if one]


def _join(folder: str, game: dict, what: str, plays: str) -> str:
    """The locks of the running GAME (PLAYS: its launch.ENGINE_LINE) in FOLDER held. What to tell the player of one that couldn't be."""
    from . import launch
    global _joined
    _joined = (game, folder, what, plays)  # (from here on ownsaves.folder answers for it)
    played, lost, away = _played_now(folder, not plays.startswith(launch.RECOMPILED)), "", True
    for path in places(played, seen=True):
        if not look.is_folder(os.path.dirname(path)):
            continue
        away = False
        held = _get(path, what, game)
        if held is None:
            if _led_writable(played, os.path.dirname(path), seen=True):
                lost = launch.lost_line(path)
        elif not _runs(held["game"]):  # (this Loader had it for a game that has ended)
            held["game"] = game
            launch.record(path, lambda held=held: _write(held))
        elif held["game"]["pid"] != game["pid"]:
            raise _running(path, held["game"])
    release(idle=True)  # (an ended game's: another Loader may start there now)
    for start in [start for start, folders in PLAYED.items() if not any(_lock_in(one) in _HELD for one in folders)]:
        del PLAYED[start]
    PLAYED[folder] = played
    return launch.lost_line(os.path.join(folder, NAME)) if away else lost  # (keep takes it once the folder is back)


def joined() -> Tuple[str, str]:
    """(the folder, the launch.ENGINE_LINE) of the running game this Loader follows, and didn't start; ("", "") if there is
    none."""
    return (_joined[1], _joined[3]) if _joined and _runs(_joined[0]) else ("", "")


def _told(plays: str) -> Tuple[str, Optional[str]]:
    """(the engine, the folder) of the launch.ENGINE_LINE PLAYS; the folder None where nothing says it (an older Loader's game
    in DOSBox, and a later one's words)."""
    from . import launch
    engine, _, folder = plays.partition(" ")
    if not folder:
        return engine, "" if engine == launch.RECOMPILED else None
    try:
        said = json.loads(folder)
    except ValueError:
        return engine, None
    return engine, said if isinstance(said, str) else None


def saves_base(game_dir: str) -> Optional[str]:
    """The base of the saves' own folders (ownsaves.folder) that the running game in GAME_DIR was started with, "" where it
    plays from the game's folder; None where no game runs there, or nothing says. This Loader's own setting is for its next
    start: the running game may be from RecompLauncher, and this window opened by hand."""
    from . import launch
    engine, folder = _started_with(game_dir)
    return folder if engine == launch.RECOMPILED else "" if engine else None


def cloud_mounted(game_dir: str) -> Optional[str]:
    """The cloud_saves mounted over the folder of the running game in GAME_DIR, "" where none is, whatever is on the disk by
    now (launch.cloud_to_mount); None where no game runs there in DOSBox, or nothing says."""
    from . import launch
    engine, folder = _started_with(game_dir)
    return folder if engine == launch.DOSBOX else None


def _started_with(game_dir: str) -> Tuple[str, Optional[str]]:
    """_told of the running game in GAME_DIR; ("", None) where none runs there."""
    from . import launch
    folder, plays = joined()
    if not plays:
        _, folder, plays = launch.game_there(launch.GAME_LOCK)
    if not plays or os.path.normcase(os.path.realpath(folder)) != os.path.normcase(os.path.realpath(game_dir)):
        return "", None
    return _told(plays)


def _names(game: Optional[dict], pids: List[int]) -> bool:
    """Whether the GAME of a lock file is one of the processes PIDS that runs."""
    return _runs(game) and game["pid"] in pids


@contextlib.contextmanager
def held(folders: Iterable[str], what: str, own_game: bool = False):
    """The locks of the saves in FOLDERS (places) for as long as these are being changed. GameBusy if another
    Loader has one, or a game runs on them (OWN_GAME: but for this Loader's own, whose player asked for the
    change), PermissionError where none can be had. Those this process holds already stay held. (Never path_for's:
    where this start's saves go says nothing of who is playing from FOLDERS now, #1694.)"""
    from . import launch
    folders, mine = list(folders), []
    BUSY.acquire()
    before = set(_HELD)
    try:
        for _ in range(ROUNDS):
            wanted = [path for path in places(folders, unlisted=own_game) if path not in mine]
            if not wanted:
                break
            for path in map(_held_as, wanted):
                if not _get(path, what):
                    raise PermissionError(errno.EACCES, "Nothing can be changed there", os.path.dirname(path))
                mine.append(path)
                if _runs(_HELD[path]["game"]) and not (own_game and path in before):
                    raise _running(path, _HELD[path]["game"])
        else:
            raise launch.GameBusy(launch.moved_line(wanted[0]))
        yield
    finally:
        for path in mine:
            if path in _HELD and path not in before:  # (else let go already, or this start's)
                _drop(path)
        BUSY.release()


@contextlib.contextmanager
def asked(folder: str, what: str):
    """held for a change of the saves in FOLDER the player asked for, this Loader's own game running or not. An
    OSError, as from the change itself, where another has them."""
    from . import launch
    try:
        with held([folder], what, own_game=True):
            yield
    except launch.GameBusy as e:
        raise OSError(str(e)) from None


@alone
def release(but: Iterable[str] = (), idle: bool = False) -> None:
    """The locks let go, BUT those paths' (IDLE: and those whose game runs)."""
    global _joined
    if not idle:
        PLAYED.clear()
        _joined = None
    for path in [p for p in _HELD if p not in but and not (idle and _runs(_HELD[p]["game"]))]:
        _drop(path)
