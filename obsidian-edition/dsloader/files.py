"""Finding a game's files by name, whatever their case: the GOG installs' names are upper case, but a
copy on Linux, or one moved by hand, may not be. One helper for every module that looks a file up."""

import os
import secrets
from typing import Optional, Set, Tuple

from . import look


def find_file(folder: str, name: str, sure: bool = False) -> Optional[str]:
    """NAME inside FOLDER, ignoring case; None if it isn't there or FOLDER can't be read. Of several that differ by
    their case, the one worth most (worth): not a folder, an empty file or a broken archive that is listed before a
    good one (#1707, #1730). SURE: an OSError where FOLDER is there and can't be read, for a caller that acts on None."""
    try:
        entries = look.names(folder) or () if sure else os.listdir(folder)
    except OSError:
        if sure:
            raise
        return None
    found = [os.path.join(folder, entry) for entry in entries if entry.lower() == name.lower()]
    if len(found) < 2:
        return found[0] if found else None
    return max(found, key=worth)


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


def names_in(folder: str) -> Set[str]:
    """The names in FOLDER in lower case, to see that a file isn't there before one is written in its place:
    unlike find_file, an OSError when FOLDER can't be read."""
    return {entry.lower() for entry in os.listdir(folder)}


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
