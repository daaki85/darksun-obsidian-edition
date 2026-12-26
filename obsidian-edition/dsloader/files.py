"""Finding a game's files by name, whatever their case: the GOG installs' names are upper case, but a
copy on Linux, or one moved by hand, may not be. One helper for every module that looks a file up."""

import os
import secrets
from typing import Optional, Set, Tuple


def find_file(folder: str, name: str) -> Optional[str]:
    """NAME inside FOLDER, ignoring case; None if it isn't there or FOLDER can't be read."""
    try:
        for entry in os.listdir(folder):
            if entry.lower() == name.lower():
                return os.path.join(folder, entry)
    except OSError:
        pass
    return None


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
