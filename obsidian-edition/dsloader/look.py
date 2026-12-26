"""Looks at the player's files that tell "not there" from "couldn't look".

os.path's exists, islink, isdir and realpath, and files.find_file, answer "no" where a look fails (a disk or a drive
that fails for a moment, a folder this account can't open). Where a save or its lock hangs on the answer, that took
its guard away. These say "not there" only where the system said so twice; any other failure is an OSError.
"""

import errno
import os
import stat
from typing import Callable, List, Optional, TypeVar

T = TypeVar("T")
# nothing is there, and no program can open or make anything by that name (a link in a circle, a name too long)
NOWHERE = (errno.ENOENT, errno.ENOTDIR, errno.ELOOP, errno.ENAMETOOLONG)
DENIED = (errno.EACCES, errno.EPERM)


def _twice(ask: Callable[[str], T], path: str, no: tuple) -> Optional[T]:
    for last in (False, True):
        try:
            return ask(path)
        except OSError as e:
            if e.errno not in no or last and e.errno not in NOWHERE + DENIED:
                raise
    return None


def itself(path: str) -> Optional[os.stat_result]:
    """What is at PATH, a link itself; None where nothing is."""
    return _twice(os.lstat, path, NOWHERE)


def found(path: str, denied: bool = False) -> Optional[os.stat_result]:
    """What PATH leads to; None where nothing is (DENIED: or where this account can't go)."""
    return _twice(os.stat, path, NOWHERE + (DENIED if denied else ()))


def names(folder: str) -> Optional[List[str]]:
    """The names in FOLDER; None where there is no such folder."""
    listed = _twice(os.listdir, folder, NOWHERE)
    if listed is None and is_folder(folder):
        raise OSError(errno.EIO, "it is there, and can't be listed", folder)
    return listed


def links(folder: str) -> List[str]:
    """The names in FOLDER that are links, by its listing alone: nothing asked of each file, for a look every two seconds."""
    with os.scandir(folder) as there:
        return [entry.name for entry in there if entry.is_symlink()]


def is_link(path: str) -> bool:
    there = itself(path)
    return there is not None and stat.S_ISLNK(there.st_mode)


def is_folder(path: str) -> bool:
    there = found(path)
    return there is not None and stat.S_ISDIR(there.st_mode)


def real(path: str) -> str:
    """Where PATH really is. os.path.realpath takes a link it can't read for a plain name: so asked twice, and each
    step of the answer looked at."""
    where = os.path.realpath(path)
    step = where
    while os.path.dirname(step) != step:
        there = _twice(os.lstat, step, NOWHERE + DENIED)
        if there is not None and stat.S_ISLNK(there.st_mode) and found(path, denied=True) is not None:
            raise OSError(errno.EIO, "a link there can't be read", path)
        step = os.path.dirname(step)
    if os.path.realpath(path) != where:
        raise OSError(errno.EIO, "where it leads can't be told", path)
    return where


def away(link: str) -> OSError:
    """The error for a LINK to a place that isn't there."""
    return FileNotFoundError(errno.ENOENT, "it leads to a place that isn't there now, on a drive that is off perhaps. Bring "
                             "it back and try again. If it is gone for good, delete the link", link)
