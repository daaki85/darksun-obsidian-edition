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
changed has none; one where the saves can be, and no lock made, is refused (launch.take_lock). A Loader from before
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
from typing import Callable, Dict, Iterable, List, Optional, TypeVar

from . import ownsaves
from .process import process_running

NAME = "obsidian-edition.lock"
T = TypeVar("T")
# {the lock file's path: {"fd", "what", "game": what note() was told, or None, "unsure": may_run's mark is on it,
#  "unwritten": note() couldn't put its game there}}
_HELD: Dict[str, dict] = {}
PLAYED: Dict[str, List[str]] = {}  # {the game's folder of the start that holds them: the folders of its saves}


def path_for(game_dir: str) -> str:
    return _lock_in(ownsaves.folder(game_dir) or game_dir)


def _lock_in(folder: str) -> str:
    return os.path.join(os.path.realpath(folder), NAME)


def _sure(look: Callable[[], T], strict: Callable[[], object]) -> T:
    """What LOOK finds, with STRICT between two looks: Python's path functions, and find_file, take a look that fails for
    "not there", and a save's folder went without its lock for it. An OSError where one failed."""
    found = look()
    with contextlib.suppress(FileNotFoundError, NotADirectoryError):
        strict()
    if look() != found:
        raise OSError(errno.EIO, "it can't be read")
    return found


def _unseen(folder: str, e: OSError) -> Exception:
    from . import launch
    return launch.GameBusy(
        f"The Loader can't see which saves are in {folder} ({e.strerror or e}), so it can't keep a second game "
        "from writing over them. Let this account open that folder, then start the game again.")


def _played(game_dir: str, game_folder_too: bool) -> List[str]:
    """ownsaves.played, or GameBusy where it can't be told."""
    def strict():
        for name in os.listdir(game_dir):
            if name.lower() in (ownsaves.CLOUD_SAVES, "dsun.exe"):
                os.stat(os.path.join(game_dir, name))
    try:
        return _sure(lambda: ownsaves.played(game_dir, game_folder_too), strict)
    except OSError as e:
        raise _unseen(game_dir, e) from None


def _led_to(path: str) -> Optional[str]:
    """The folder the save PATH is really in where it is a link, None where it isn't or leads nowhere this account can
    go. An OSError where that can't be told."""
    try:
        if not stat.S_ISLNK(os.lstat(path).st_mode):
            return None
        real = _sure(lambda: os.path.dirname(os.path.realpath(path)), lambda: os.stat(path))
        return real if stat.S_ISDIR(os.stat(real).st_mode) else None
    except (FileNotFoundError, NotADirectoryError, PermissionError):
        return None


def places(folders: Iterable[str], unlisted: bool = False) -> List[str]:
    """The lock files that guard the saves in FOLDERS: each folder's, and that of the folder a linked save is
    really in (a slot kept in a synced folder, or led into another game's: #1726). GameBusy for a folder that can't be
    listed: which saves are links can't be told (#1752). UNLISTED: its own lock alone then, for one save the player asked
    to have written though the folder can't be looked into (#957)."""
    from . import launch, ravager
    out: List[str] = []
    for folder in folders:
        names: List[str] = []

        def listed(folder=folder, names=names):
            try:
                names[:] = os.listdir(folder)  # (none there: a folder of the saves' own, not made yet)
            except PermissionError:
                if not unlisted:
                    raise
        try:
            out.append(_sure(lambda: os.path.realpath(folder), listed))
        except OSError as e:
            raise _unseen(folder, e) from None
        for name in names:
            if not ownsaves.is_save(name) and name.upper() not in ravager.SHEET_FILES:
                continue
            path = os.path.join(folder, name)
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


def _began(pid: int) -> str:
    """When process PID began, as this system counts it ("" if it can't be told)."""
    from . import launch
    try:
        if os.name == "nt":
            return launch.process_began(pid)
        if not sys.platform.startswith("linux"):  # (macOS: no /proc)
            return subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, timeout=5).stdout.strip()
        with open(f"/proc/{pid}/stat", encoding="ascii", errors="replace") as f:
            return f.read().rpartition(")")[2].split()[19]
    except (OSError, IndexError, subprocess.SubprocessError):
        return ""


def _runs(who: Optional[dict]) -> bool:
    """Whether WHO, a process as the file has it, is still that process."""
    from . import launch
    if not isinstance(who, dict) or not isinstance(who.get("pid"), int) or not 0 < who["pid"] < 1 << 31 \
            or not process_running(who["pid"]):
        return False
    now = _began(who["pid"])
    if now and who.get("began"):
        return now == who["began"]
    return launch.game_alive(who["pid"], str(who.get("program") or ""))


def _said(text: str) -> dict:
    """The words of a lock file, or none."""
    try:
        said = json.loads(text)
    except ValueError:
        return {}
    return said if isinstance(said, dict) else {}


def _process(said: object, *words: str) -> bool:
    return isinstance(said, dict) and set(said) == {"pid", "began", *words} and isinstance(said["pid"], int) \
        and all(isinstance(said[word], str) for word in ("began", *words))


def _ours(text: str) -> bool:
    """Whether TEXT is what _write writes, word for word of its kind: a file that only looks like it is the player's
    (#1767)."""
    said = _said(text)
    return set(said) == {"loader", "what", "folder", "game"} and _process(said["loader"]) \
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
        except ValueError:  # (being written, perhaps)
            time.sleep(0.02)
    return {}


def _write(path: str) -> None:
    """The held file PATH says who holds it and its game. OSError if it can't be written."""
    from . import launch
    held = _HELD[path]
    launch.write_lock(held["fd"], json.dumps({
        "loader": {"pid": os.getpid(), "began": _began(os.getpid())}, "what": held["what"], "folder": launch.HERE,
        "game": held["game"]}))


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
        "other's saves.")


def _take(path: str, what: str) -> Optional[dict]:
    """PATH held by this process as WHAT, with the game its file says still runs, or None where there can be no
    lock. Raises GameBusy if another process holds it, or the file can't be the lock or be written."""
    from . import launch
    fd = launch.take_lock(path, lambda: _busy(path), lambda text: _runs(_said(text).get("loader")), _ours)
    if fd is None:
        return None
    game = _said(launch.lock_text(fd, path)).get("game")
    _HELD[path] = {"fd": fd, "what": what, "game": game if _runs(game) else None, "unsure": False,
                   "unwritten": False}
    try:
        _write(path)
    except OSError as e:
        _drop(path)
        raise launch.GameBusy(launch.unwritten_lock_line(path, e)) from None
    return _HELD[path]


def _drop(path: str) -> None:
    from . import launch
    if _HELD[path]["unwritten"] and _runs(_HELD[path]["game"]):  # (once more: the disk may have room now)
        with contextlib.suppress(OSError):
            _write(path)
    held = _HELD.pop(path)
    launch.drop_lock(held["fd"], held["unsure"] or _runs(held["game"]))  # (its game still runs, or may: for the next)


def _have(path: str) -> bool:
    """Whether this process holds PATH. Not if its folder was moved and another is there now: that one is anybody's, and
    the lock on the one that was there is let go."""
    from . import launch
    if path not in _HELD:
        return False
    if launch.still_there(_HELD[path]["fd"], path):
        return True
    _drop(path)
    return False


def hold(game_dir: str, what: str, game_folder_too: bool = False) -> None:
    """The locks of the game in GAME_DIR's saves taken for WHAT, before a start: the folder of their own, or the
    game's, or both (GAME_FOLDER_TOO). GameBusy if another Loader has one, or the game one started still runs. Then each
    save there is a file of its own (_part_saves)."""
    folders = _played(game_dir, game_folder_too)
    paths = places(folders)
    release(but=paths)
    PLAYED[game_dir] = folders
    for path in paths:
        if not _have(path):
            with contextlib.suppress(OSError):  # (a folder of the saves' own is made by the start anyway)
                os.makedirs(os.path.dirname(path), exist_ok=True)
            _take(path, what)
        game = _HELD[path]["game"] if path in _HELD else None
        if _runs(game):
            _drop(path)
            raise _running(path, game)
    _part_saves(folders)


def _part_saves(folders: Iterable[str]) -> None:
    """Each save in FOLDERS that has a second name (a hard link: a copy of the game made that way, a tool that joins
    files with the same bytes) made a file of its own, with its bytes and its date; what else had the name keeps it. The
    game writes in a save where it is, so under the other name, in a folder whose lock nobody asked for, another game's
    save or a kept copy changed with it (#1765). LaunchError where that can't be done. One this account can't write in
    is left: nor can the game."""
    from . import gff, launch, ravager
    for folder in folders:
        try:
            names = os.listdir(folder)
        except FileNotFoundError:
            continue
        except OSError as e:
            raise _unseen(folder, e) from None
        for path in (os.path.join(folder, name) for name in names
                     if ownsaves.is_save(name) or name.upper() in ravager.SHEET_FILES):
            try:
                try:
                    found = os.stat(path)
                except PermissionError:  # (a link into a folder this account can't go in)
                    continue
                if found.st_nlink < 2 or not stat.S_ISREG(found.st_mode) \
                        or not os.access(path, os.W_OK, effective_ids=os.access in os.supports_effective_ids):
                    continue
                end = time.monotonic() + ownsaves.SETTLED + 1
                while not (read := ownsaves.finished(path)):
                    if time.monotonic() > end:
                        raise OSError(errno.EBUSY, "another program is writing it")
                    time.sleep(0.05)
                gff.write_save(path, read[0], read[0], when=read[1])
                if os.stat(path).st_nlink > 1:
                    raise OSError(errno.EMLINK, "it still has another name")
            except (FileNotFoundError, NotADirectoryError):  # (a link that leads nowhere; one deleted since)
                continue
            except OSError as e:
                raise launch.LaunchError(
                    f"The save {path} is the same file as another one, under a second name (a hard link), so the game would "
                    f"write over both. The Loader couldn't make it a file of its own ({e.strerror or e}). Copy it to another "
                    "place, delete it here and put the copy back, then start the game again.") from None


def may_run() -> None:
    """The held files marked: the game's program runs next (launch._may_run). LaunchError where one can't be, where one is
    no longer its folder's, or where a save got a second name since hold."""
    from . import launch
    for path in list(_HELD):
        if not _have(path):
            raise launch.LaunchError(launch.moved_line(path))
    _part_saves(folder for folders in list(PLAYED.values()) for folder in folders)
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
        held["game"] = {"pid": pid, "began": _began(pid), "program": os.path.basename(os.path.realpath(program)) if program else ""}
        held["unsure"] = False  # (this Loader knows the game now, whatever the file says)
        held["unwritten"] = not launch.record(path, lambda: _write(path))


def follow(pid: int, game_dirs: Iterable[Optional[str]], what: str) -> None:
    """Before a Loader follows the running game PID, which one from another folder may have started in one of
    GAME_DIRS: that game's locks taken over if its Loader has closed, GameBusy if it still follows the game."""
    folders = [folder for folder in game_dirs if folder]
    if any(_have(path_for(folder)) for folder in folders):  # (this Loader's own game)
        return
    for folder in folders:
        theirs = False
        for path in places(_played(folder, True)):
            try:
                os.lstat(path)
            except (FileNotFoundError, NotADirectoryError):
                continue
            except OSError:
                pass  # (_take says what is wrong)
            said = _read(path)
            if _runs(said.get("game")):
                if said["game"]["pid"] == pid:
                    _take(path, what)
                    theirs = True
            elif (not said or _runs(said.get("loader"))) and _take(path, what):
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
    mine: List[str] = []
    try:
        for path in places(folders, unlisted=own_game):
            if not _have(path):
                if not _take(path, what):
                    raise PermissionError(errno.EACCES, "Nothing can be changed there", os.path.dirname(path))
                mine.append(path)
            if _runs(_HELD[path]["game"]) and not (own_game and path not in mine):
                raise _running(path, _HELD[path]["game"])
        yield
    finally:
        for path in mine:
            if path in _HELD:  # (else let go already: _have)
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


def release(but: Iterable[str] = ()) -> None:
    PLAYED.clear()
    for path in [p for p in _HELD if p not in but]:
        _drop(path)
