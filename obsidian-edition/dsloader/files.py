"""Finding a game's files by name, whatever their case: the GOG installs' names are upper case, but a
copy on Linux, or one moved by hand, may not be. One helper for every module that looks a file up."""

import os
import secrets
from typing import Optional, Set, Tuple


def find_file(folder: str, name: str) -> Optional[str]:
    """NAME inside FOLDER, ignoring case; None if it isn't there or FOLDER can't be read. Of several that differ by
    their case, a file with something in it, then an empty one, then a folder (#1707)."""
    try:
        found = [os.path.join(folder, entry) for entry in os.listdir(folder) if entry.lower() == name.lower()]
    except OSError:
        return None
    if len(found) < 2:
        return found[0] if found else None
    return min(found, key=lambda path: (not os.path.isfile(path), not size_of(path)))


def size_of(path: str) -> int:
    """PATH's size, 0 when it can't be told."""
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def names_in(folder: str) -> Set[str]:
    """The names in FOLDER in lower case, to see that a file isn't there before one is written in its place:
    unlike find_file, an OSError when FOLDER can't be read."""
    return {entry.lower() for entry in os.listdir(folder)}


def temporary_beside(path: str, suffix: str = ".tmp") -> Tuple[int, str]:
    """A new file of this write's own beside PATH, the owner's alone, to put in PATH's place once it is whole: its
    descriptor and its name. An OSError at once in a folder that can't be written: tempfile.mkstemp tries two
    billion names there on Windows, and the Loader hung without a word (2026-12-26)."""
    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOINHERIT", 0)
    while True:
        name = f"{path}.{secrets.token_hex(4)}{suffix}"
        try:
            return os.open(name, flags, 0o600), name
        except FileExistsError:
            continue
