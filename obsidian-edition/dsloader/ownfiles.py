"""The player's own files that aren't saves: their maps, the settings, the Journal. look.py's looks and a read or a
delete, tried again for a moment (an antivirus, a backup), so that a file that can't be read for now is never "none"."""
import os
import time
from typing import Callable, List, Optional, TypeVar

from . import look

T = TypeVar("T")
TRIES, WAIT = 5, 0.05


def tried(do: Callable[[], T]) -> T:
    """What DO gives, tried again for a moment while the system refuses it."""
    for attempt in range(TRIES):
        try:
            return do()
        except OSError:
            if attempt == TRIES - 1:
                raise
        time.sleep(WAIT)
    raise AssertionError


def gone(path: str) -> bool:
    """Nothing is at PATH. A link to nowhere is something: its drive may be off."""
    return look.itself(path) is None


def read(path) -> Optional[bytes]:
    """What PATH holds, or None where there is no such file. OSError where it can't be read or told."""
    path = os.fspath(path)

    def once():
        try:
            with open(path, "rb") as f:
                return f.read()
        except FileNotFoundError:
            if gone(path):
                return None
            raise
    return tried(once)


def names(folder) -> List[str]:
    """What FOLDER holds, by name; nothing where there is no such folder. OSError where it can't be told, which Path.glob
    says nothing of."""
    return sorted(tried(lambda: look.names(os.fspath(folder))) or [])


def remove(path) -> None:
    """PATH deleted, if it is there. OSError where it stays."""
    path = os.fspath(path)

    def once():
        try:
            os.unlink(path)
        except FileNotFoundError:
            if not gone(path):
                raise
    tried(once)
