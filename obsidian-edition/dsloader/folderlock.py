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
2.22.0 doesn't know this file, and nor does the game's own shortcut.
"""

import contextlib
import errno
import json
import os
import stat
import subprocess
import sys
import time
from typing import Callable, Dict, Iterable, List, Optional

from . import look, ownsaves
from .process import process_running

NAME = "obsidian-edition.lock"
# {the lock file's path: {"fd", "what", "game": what note() was told, or None, "unsure": may_run's mark is on it}}
_HELD: Dict[str, dict] = {}
PLAYED: Dict[str, List[str]] = {}  # {the game's folder of the start that holds them: the folders of its saves}
ROUNDS = 5  # (times the places are asked anew while locks are taken, where they keep changing)


def path_for(game_dir: str) -> str:
    return _lock_in(ownsaves.folder(game_dir) or game_dir)


def _lock_in(folder: str) -> str:
    return os.path.join(os.path.realpath(folder), NAME)


def _unseen(folder: str, e: OSError) -> Exception:
    from . import launch
    return launch.GameBusy(
        f"The Loader can't see which saves are in {folder} ({e.strerror or e}), so it can't keep a second game "
        "from writing over them. Let this account open that folder, then start the game again.")


def _played(game_dir: str, game_folder_too: bool) -> List[str]:
    """ownsaves.played, or GameBusy where that can't be told. Asked twice: an answer "not there" may be a failure of a
    moment's."""
    try:
        folders = ownsaves.played(game_dir, game_folder_too)
        if ownsaves.played(game_dir, game_folder_too) != folders:
            raise OSError(errno.EIO, "it is changing, or can't be read")
        return folders
    except OSError as e:
        raise _unseen(game_dir, e) from None


def _saves_in(folder: str) -> List[str]:
    """The paths of the files in FOLDER that a game writes its saves and its party in."""
    from . import ravager
    return [os.path.join(folder, name) for name in look.names(folder) or ()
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


def places(folders: Iterable[str], unlisted: bool = False) -> List[str]:
    """The lock files that guard the saves in FOLDERS: each folder's, and that of the folder a linked save is
    really in (a slot kept in a synced folder, or led into another game's: #1726). GameBusy for a folder that can't be
    listed: which saves are links can't be told (#1752). UNLISTED: its own lock alone then, for one save the player asked
    to have written though the folder can't be looked into (#957)."""
    from . import launch
    out: List[str] = []
    for folder in folders:
        try:
            out.append(look.real(folder))
            saves = _saves_in(folder)
        except PermissionError as e:
            if unlisted and out:
                continue
            raise _unseen(folder, e) from None
        except OSError as e:
            raise _unseen(folder, e) from None
        for path in saves:
            try:
                real = _led_to(path)
            except OSError as e:
                raise launch.GameBusy(
                    f"The Loader can't see where the save {path} leads ({e.strerror or e}), so it can't keep a second game "
                    "from writing over it. If it is on another drive or a network, connect that, then start the game "
                    "again.") from None
            if real:
                out.append(real)
    return [os.path.join(folder, NAME) for folder in dict.fromkeys(out)]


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
    return isinstance(said, dict) and set(said) == {"pid", "began", *words} and type(said["pid"]) is int \
        and all(isinstance(said[word], str) for word in ("began", *words))


def _ours(text: str) -> bool:
    """Whether TEXT is what _write writes, word for word of its kind: a file that only looks like it is the player's
    (#1767)."""
    said = _said(text)
    return set(said) == {"loader", "what", "folder", "game"} and (said["loader"] is None or _process(said["loader"])) \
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


def _write(path: str, holder: bool = True) -> None:
    """The held file PATH says who holds it (HOLDER: this Loader, or nobody any more) and its game. OSError if it can't be
    written."""
    from . import launch
    held = _HELD[path]
    launch.write_lock(held["fd"], json.dumps({
        "loader": {"pid": os.getpid(), "began": began(os.getpid())} if holder else None, "what": held["what"],
        "folder": launch.HERE, "game": held["game"]}), bool(held["game"]))


def _busy(path: str) -> Exception:
    """The refusal when another Loader holds PATH."""
    from . import launch
    said = _read(path)
    loader = said.get("loader") if isinstance(said.get("loader"), dict) else {}
    who = f"{said.get('what') or 'another Loader'} (process {loader.get('pid', '?')})"
    where = f" of the Obsidian Edition folder {said['folder']}" if said.get("folder") else ""
    return launch.GameBusy(
        f"The game in {os.path.dirname(path)} is already started or followed by {who}{where}. Two at once would "
        "write over each other's saves: close that Loader and its game first.")


def _running(path: str, game: dict) -> Exception:
    from . import launch
    return launch.GameBusy(
        f"The game in {os.path.dirname(path)}, started by another Obsidian Edition folder's Loader that has closed "
        f"since, is still running (process {game['pid']}). Close that game first: two at once would write over each "
        "other's saves." + (launch.elsewhere_line(path) if elsewhere(str(game.get("began") or "")) else ""))


def _others(text: str, locked: bool) -> bool:
    """Whether the words TEXT name another Loader that still runs (launch.take_lock's HOLDER_RUNS)."""
    loader = _said(text).get("loader")
    if not isinstance(loader, dict) or loader.get("pid") == os.getpid() and not elsewhere(str(loader.get("began") or "")):
        return False
    return _runs(loader) and not (locked and (not loader.get("began") or elsewhere(loader["began"])))


def _take(path: str, what: str) -> Optional[dict]:
    """PATH held by this process as WHAT, with the game its file says still runs, or None where there can be no
    lock. Raises GameBusy if another process holds it, or the file can't be the lock or be written."""
    from . import launch
    fd = launch.take_lock(path, lambda: _busy(path), _others, _ours)
    if fd is None:
        return None
    game = _said(launch.lock_text(fd, path)).get("game")
    _HELD[path] = {"fd": fd, "what": what, "game": game if _runs(game) else None, "unsure": False}
    try:
        _write(path)
        first = launch.still_first(fd)
    except OSError as e:
        _drop(path)
        raise launch.GameBusy(launch.unwritten_lock_line(path, e)) from None
    if not first:
        launch.close_lock(_HELD.pop(path)["fd"])
        raise _busy(path)
    return _HELD[path]


def _drop(path: str) -> None:
    """PATH let go. Its words stay while the game runs, or may; they name no holder then (and the game, where it couldn't
    be written down before: the disk may have room now)."""
    from . import launch
    held = _HELD[path]
    runs = _runs(held["game"])
    if runs:
        with contextlib.suppress(OSError):
            _write(path, holder=False)
    launch.drop_lock(_HELD.pop(path)["fd"], held["unsure"] or runs)


def _have(path: str) -> bool:
    """Whether this process holds PATH. Not if its folder was moved and another is there now: that one is anybody's."""
    from . import launch
    return path in _HELD and launch.still_there(_HELD[path]["fd"], path)


def _get(path: str, what: str) -> Optional[dict]:
    """PATH held, if it isn't yet (_take). Where its folder or the file was replaced since, the lock on what was there is
    let go and the new one's taken, with the game of this Loader's that still runs: it writes there now."""
    from . import launch
    if _have(path):
        return _HELD[path]
    game = None
    if path in _HELD:
        game = _HELD[path]["game"] if _runs(_HELD[path]["game"]) else None
        _drop(path)
    held = _take(path, what)
    if held and game and not held["game"]:
        held["game"] = game
        launch.record(path, lambda: _write(path))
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
            if _get(path, what) is None:
                none.append(path)
                virtual = _virtual(os.path.dirname(path))
                if virtual:
                    with contextlib.suppress(OSError):
                        os.makedirs(virtual, exist_ok=True)
                    _get(os.path.join(virtual, NAME), what)
    raise launch.GameBusy(launch.moved_line(wanted[0]))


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


def ready(game_dir: str, game_folder_too: bool) -> None:
    """Just before the program runs on GAME_DIR's saves (GAME_FOLDER_TOO, by the engine it runs in): the game's files took
    seconds or more to make, and a folder may have been moved, a slot made a link, a lock let go. LaunchError unless
    everything hold saw to is still so."""
    from . import launch
    folders = _played(game_dir, game_folder_too)
    if not set(folders) <= set(PLAYED.get(game_dir, ())):
        raise launch.LaunchError(launch.moved_line(os.path.join(folders[-1], NAME)))
    _part_saves(folders)  # (first: it may wait for a save to be finished)
    for path in places(folders):
        if not _have(path) and (path in _HELD or launch._can_change(os.path.dirname(path))):
            raise launch.LaunchError(launch.moved_line(path))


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
    from . import launch
    for folder in folders:
        try:
            saves = _saves_in(folder)
        except OSError as e:
            raise _unseen(folder, e) from None
        for part in (ownsaves.finished, _part):  # (all looked at first: one made lately is looked at twice, seconds apart)
            for path in saves:
                try:
                    there = look.found(path, denied=True)
                    if there is not None and there.st_nlink > 1 and stat.S_ISREG(there.st_mode) and _writable(path):
                        part(path)
                except OSError as e:
                    raise launch.LaunchError(
                        f"The save {path} is the same file as another one, under a second name (a hard link), so the game would "
                        f"write over both. The Loader couldn't make it a file of its own ({e.strerror or e}). Copy it to another "
                        "place, delete it here and put the copy back, then start the game again.") from None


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


def may_run() -> None:
    """The held files marked: the game's program runs next (launch._may_run). LaunchError where one can't be."""
    from . import launch
    for path, held in _HELD.items():
        held["unsure"] = True
        try:
            launch.unsure_lock(held["fd"])
        except OSError as e:
            raise launch.LaunchError(launch.unwritten_lock_line(path, e)) from None


def not_run() -> None:
    """may_run's marks taken off again: nothing was started."""
    for path, held in _HELD.items():
        if held["unsure"]:
            held["unsure"] = False
            with contextlib.suppress(OSError):  # (left marked: let go, it is emptied)
                _write(path)


def note(pid: int, program: str) -> None:
    """The game just started, kept in the held lock's file: another folder's Loader leaves it alone even once this
    one has closed. Where it can't be written may_run's mark stays, which does the same, and the player is told. Never
    without may_run before the program runs: a disk that takes nothing more would then leave the game unrecorded."""
    from . import launch
    for path, held in _HELD.items():
        held["game"] = {"pid": pid, "began": began(pid), "program": os.path.basename(os.path.realpath(program)) if program else ""}
        held["unsure"] = False  # (this Loader knows the game now, whatever the file says)
        launch.record(path, lambda: _write(path))


def keep() -> None:
    """While this Loader's game runs: the lock of a folder that was replaced, or a file taken away (a program that syncs
    or tidies up), taken anew. GameBusy if another Loader has it by now."""
    from . import launch
    for path in list(_HELD):
        # (a folder away for now, a drive or a network, is looked at again; so is a file that can't be: it may be ours yet)
        if not launch.still_there(_HELD[path]["fd"], path, doubt=True) and look.is_folder(os.path.dirname(path)):
            _get(path, _HELD[path]["what"])


def follow(pid: int, game_dirs: Iterable[Optional[str]], what: str) -> None:
    """Before a Loader follows the running game PID, which one from another folder may have started in one of
    GAME_DIRS: that game's locks taken over if its Loader has closed, GameBusy if it still follows the game."""
    folders = [folder for folder in game_dirs if folder]
    own = [path for path in map(path_for, folders) if path in _HELD]
    if own:  # (this Loader's own game)
        for path in own:
            _get(path, what)
        return
    for folder in folders:
        theirs = False
        for path in places(_played(folder, True)):
            try:
                if look.itself(path) is None:
                    continue
            except OSError:
                pass  # (_take says what is wrong)
            said = _read(path)
            if _runs(said.get("game")):
                if said["game"]["pid"] == pid:
                    _get(path, what)
                    theirs = True
            elif (not said or _runs(said.get("loader"))) and _get(path, what):
                # (it couldn't be read, or named no game yet: held by nobody, or GameBusy)
                if (_HELD[path]["game"] or {}).get("pid") == pid:
                    theirs = True
                else:
                    _drop(path)
        if theirs:
            return


@contextlib.contextmanager
def held(folders: Iterable[str], what: str, own_game: bool = False):
    """The locks of the saves in FOLDERS (places) for as long as these are being changed. GameBusy if another
    Loader has one, or a game runs on them (OWN_GAME: but for this Loader's own, whose player asked for the
    change), PermissionError where none can be had. Those this process holds already stay held. (Never path_for's:
    where this start's saves go says nothing of who is playing from FOLDERS now, #1694.)"""
    from . import launch
    folders, before, mine = list(folders), set(_HELD), []
    try:
        for _ in range(ROUNDS):
            wanted = [path for path in places(folders, unlisted=own_game) if path not in mine]
            if not wanted:
                break
            for path in wanted:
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


def release(but: Iterable[str] = (), idle: bool = False) -> None:
    """The locks let go, BUT those paths' (IDLE: and those whose game runs)."""
    if not idle:
        PLAYED.clear()
    for path in [p for p in _HELD if p not in but and not (idle and _runs(_HELD[p]["game"]))]:
        _drop(path)
