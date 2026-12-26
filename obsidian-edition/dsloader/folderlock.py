"""One Loader at a time on a game, whichever Obsidian Edition folder it runs from.

launch.GAME_LOCK is the mod folder's own: an old version's folder and a new one's side by side, as an update
leaves them, each had its own and could run one game together, changing the same saves and roster under each
other. This second lock, NAME, is in the folder the game's saves are in (the game's own, or the one Dark Sun
Recompiled was given for them: ownsaves), so every Loader that uses those saves meets it.

It is the operating system's lock on the file, as GAME_LOCK is, so it goes with the Loader that held it, however
that ended. The file says who holds it and which game runs, with the time each began: a number the system has
since given to another program is never taken for them. A file left behind is therefore no lock, a folder that
can't be written has none, and neither keeps the player from the game. A Loader from before 2.22.0 doesn't know
this file, and nor does the game's own shortcut.
"""

import contextlib
import json
import os
import subprocess
import time
from typing import Dict, Iterable, List, Optional

from . import ownsaves
from .process import process_running

NAME = "obsidian-edition.lock"
_HELD: Dict[str, dict] = {}  # {the lock file's path: {"fd", "what", "game": what note() was told, or None}}


def path_for(game_dir: str) -> str:
    return _lock_in(ownsaves.folder(game_dir) or game_dir)


def _lock_in(folder: str) -> str:
    return os.path.join(os.path.realpath(folder), NAME)


def _began(pid: int) -> str:
    """When process PID began, as this system counts it ("" if it can't be told)."""
    from . import launch
    try:
        if os.name == "nt":
            return launch.process_began(pid)
        if not os.path.isdir("/proc/self"):  # (macOS)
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


def _read(path: str) -> dict:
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
    from . import launch
    held = _HELD[path]
    said = {"loader": {"pid": os.getpid(), "began": _began(os.getpid())}, "what": held["what"],
            "folder": launch.HERE, "game": held["game"]}
    try:
        os.lseek(held["fd"], 0, os.SEEK_SET)
        os.ftruncate(held["fd"], 0)
        os.write(held["fd"], json.dumps(said).encode())
    except OSError:
        pass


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
    lock. Raises GameBusy if another process holds it."""
    from . import launch
    fd = launch.take_lock(path, lambda: _busy(path), lambda: _runs(_read(path).get("loader")))
    if fd is None:
        return None
    game = _read(path).get("game")
    _HELD[path] = {"fd": fd, "what": what, "game": game if _runs(game) else None}
    _write(path)
    return _HELD[path]


def _drop(path: str) -> None:
    from . import launch
    held = _HELD.pop(path)
    launch.drop_lock(held["fd"], path, _runs(held["game"]))  # (the game still runs: its line stays for the next)


def hold(game_dir: str, what: str, game_folder_too: bool = False) -> None:
    """The lock of the game in GAME_DIR taken for WHAT, before a start, and its own folder's besides
    (GAME_FOLDER_TOO). GameBusy if another Loader has one, or the game one started still runs."""
    paths = [path_for(game_dir)]
    if game_folder_too and _lock_in(game_dir) not in paths:
        paths.append(_lock_in(game_dir))
    release(but=paths)
    for path in paths:
        if path not in _HELD:
            with contextlib.suppress(OSError):  # (a folder of the saves' own is made by the start anyway)
                os.makedirs(os.path.dirname(path), exist_ok=True)
            _take(path, what)
        game = _HELD[path]["game"] if path in _HELD else None
        if _runs(game):
            _drop(path)
            raise _running(path, game)


def note(pid: int, program: str) -> None:
    """The game just started, kept in the held lock's file: another folder's Loader leaves it alone even once this
    one has closed."""
    for path, held in _HELD.items():
        held["game"] = {"pid": pid, "began": _began(pid), "program": os.path.basename(os.path.realpath(program)) if program else ""}
        _write(path)


def follow(pid: int, game_dirs: Iterable[Optional[str]], what: str) -> None:
    """Before a Loader follows the running game PID, which one from another folder may have started in one of
    GAME_DIRS: that folder's lock taken over if its Loader has closed, GameBusy if it still follows the game."""
    paths = [path_for(folder) for folder in game_dirs if folder]
    if any(path in _HELD for path in paths):  # (this Loader's own game)
        return
    for path in paths:
        if not os.path.lexists(path):
            continue
        said = _read(path)
        if _runs(said.get("game")):
            if said["game"]["pid"] == pid:
                _take(path, what)
                return
        elif (not said or _runs(said.get("loader"))) and _take(path, what):
            _drop(path)  # (it can't be read, or names no game yet: held by nobody, or GameBusy)


@contextlib.contextmanager
def held(folders: Iterable[str], what: str):
    """The locks in FOLDERS, those of the saves themselves, for as long as these are being changed, with no game
    running on them. GameBusy otherwise. Those this process holds already stay held. (Never path_for's: where this
    start's saves go says nothing of who is playing from FOLDERS now, #1694.)"""
    mine: List[str] = []
    try:
        for path in dict.fromkeys(map(_lock_in, folders)):
            if path not in _HELD and _take(path, what):
                mine.append(path)
            if path in _HELD and _runs(_HELD[path]["game"]):
                raise _running(path, _HELD[path]["game"])
        yield
    finally:
        for path in mine:
            _drop(path)


def release(but: Iterable[str] = ()) -> None:
    for path in [p for p in _HELD if p not in but]:
        _drop(path)
