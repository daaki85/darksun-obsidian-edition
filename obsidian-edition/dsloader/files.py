"""Finding a game's files by name, whatever their case: the GOG installs' names are upper case, but a
copy on Linux, or one moved by hand, may not be. One helper for every module that looks a file up."""

import contextlib
import errno
import io
import os
import secrets
import threading
from typing import Dict, Iterator, List, Optional, Tuple

from . import look


def find_file(folder: str, name: str, sure: bool = False) -> Optional[str]:
    """NAME inside FOLDER, ignoring case; None if it isn't there or FOLDER can't be read. Of several that differ by
    their case, the one worth most (worth): not a folder, an empty file or a broken archive that is listed before a
    good one (#1707, #1730). SURE: an OSError where FOLDER is there and can't be read, for a caller that acts on None."""
    try:
        entries = look.names(folder) or () if sure else os.listdir(folder)
    except OSError as e:
        if sure:
            raise
        _missed(folder, e)
        return None
    found = [os.path.join(folder, entry) for entry in entries if entry.lower() == name.lower()]
    if len(found) < 2:
        return found[0] if found else None
    return max(found, key=worth)


class _Reading(threading.local):
    """The open `unread`s of a thread, the innermost last."""
    def __init__(self):
        self.lists: List[Dict[str, OSError]] = []


_READING = _Reading()


def _missed(path, error: OSError) -> None:
    if _READING.lists and not isinstance(error, (FileNotFoundError, NotADirectoryError)):
        _READING.lists[-1][os.fspath(path)] = error


def without(error: BaseException) -> None:
    """A maker of the start's copies goes on without what ERROR kept from it: `unread` hears of it, where it is a file
    that is there and couldn't be read, one of the mod's own too."""
    if isinstance(error, OSError):
        _missed(error.filename or "a file", error)


@contextlib.contextmanager
def unread(told: bool = True) -> Iterator[Dict[str, OSError]]:
    """The files that are there and that `opened` or find_file couldn't read meanwhile, each with why. The makers of the
    start's copies do without a file they can't read (the other game's pictures, most often), and a copy made so must
    be said and not be kept for the next starts. TOLD: an `unread` round this one hears of them too."""
    missed: Dict[str, OSError] = {}
    _READING.lists.append(missed)
    try:
        yield missed
    finally:
        _READING.lists.pop()
        if told and _READING.lists:
            _READING.lists[-1].update(missed)


def listed(folder: str) -> List[str]:
    """FOLDER's names, sorted; none where it can't be read, which `unread` hears of."""
    from .ownfiles import names
    try:
        return names(folder)
    except OSError as e:
        _missed(folder, e)
        return []


def opened(path) -> io.BytesIO:
    """The game's file PATH, all of it, to read as open(PATH, "rb") gives it: tried again for a moment while another
    program (an antivirus, a backup) has it, and heard of by `unread` where it stays shut."""
    from .ownfiles import tried  # (here: gff takes temporary_beside from this module)

    def once() -> Optional[bytes]:
        try:
            with open(path, "rb") as f:
                return f.read()
        except FileNotFoundError:  # (no use waiting for one that isn't there)
            return None
    try:
        data = tried(once)
    except OSError as e:
        _missed(path, e)
        raise
    if data is None:
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), path)
    return io.BytesIO(data)


NOTHING, EMPTY, BROKEN, FILE, PICTURES = range(5)


def worth(path: str) -> int:
    """What PATH is: NOTHING (a folder too), an EMPTY file, an archive that is BROKEN, a FILE with something in it, an
    archive with PICTURES the mod can read. A file that isn't an archive isn't opened."""
    from .gff import pictures_in  # (here: gff takes temporary_beside from this module)
    if not os.path.isfile(path):
        return NOTHING
    try:
        if not os.path.getsize(path):
            return EMPTY
    except OSError:
        return NOTHING
    if not path.lower().endswith(".gff"):
        return FILE
    return {None: BROKEN, False: FILE, True: PICTURES}[pictures_in(path)]


NAME_MOST = 255  # bytes a file's name can have


def temporary_beside(path: str, suffix: str = ".tmp") -> Tuple[int, str]:
    """A new file of this write's own beside PATH, the owner's alone, to put in PATH's place once it is whole: its
    descriptor and its name. An OSError at once in a folder that can't be written: tempfile.mkstemp tries two
    billion names there on Windows, and the Loader hung without a word (2026-12-26). A long name is cut, so that the
    new one is no longer than a name may be."""
    folder, base = os.path.split(path)
    while len(os.fsencode(base)) > NAME_MOST - 9 - len(suffix):
        base = base[:-1]
    path = os.path.join(folder, base)
    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOINHERIT", 0)
    while True:
        name = f"{path}.{secrets.token_hex(4)}{suffix}"
        try:
            return os.open(name, flags, 0o600), name
        except FileExistsError:
            continue
