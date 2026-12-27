"""Dark Sun Recompiled started before the game's files are all made, so that its build question comes at once.

The first start, and the first after an update, make copies of the game's files, for seconds to minutes. A build reads
none of them but the patched program and the helper, so once those are written the program is started (`Start.begin`): it
asks its question and builds while the Loader makes the rest. It starts no game before the Loader says that the files are
ready, in one byte of a file that VARIABLE names (Dark Sun Recompiled's runtime/loader_files.c). To the locks and the saves
no game runs before then: launch._run lets it go on (`Start.go`) where it would have started it.
"""
import atexit
import contextlib
import mmap
import os
import subprocess
import tempfile
import time
from typing import Callable, List, Optional, Tuple

VARIABLE = "DS_LOADER_FILES"
MAKING, READY, FAILED = b"?", b"R", b"F"
GOES = 1.0  # seconds a program with no game to start is given to end by itself


def waits(program: str) -> bool:
    """Whether the recompiled PROGRAM waits for the files: one from before 0.3.1 would start the game without them."""
    try:
        with open(program, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as whole:
            return whole.find(VARIABLE.encode()) >= 0
    except (OSError, ValueError):
        return False


def _file() -> Optional[str]:
    """A new file that says MAKING, or None: no room, or a name that Dark Sun Recompiled couldn't open."""
    path = None
    try:
        fd, path = tempfile.mkstemp(prefix="darksun-files-")
        with os.fdopen(fd, "wb") as f:
            f.write(MAKING)
        if os.name == "nt" and path.encode("mbcs", "replace").decode("mbcs") != path:  # (it reads names in Windows' code page)
            raise OSError(path)
        return path
    except (OSError, UnicodeError):
        if path:
            _remove(path)
        return None


def _remove(path: str) -> None:
    with contextlib.suppress(OSError):
        os.remove(path)


_left: List[Tuple[subprocess.Popen, str]] = []  # (the programs told, each with its file, which it takes away as it reads it)


@atexit.register
def _tidy() -> None:
    """The files of programs that ended without reading them (Not now, Build both) taken away."""
    for proc, path in _left[:]:
        if proc.poll() is not None:
            _remove(path)
            _left.remove((proc, path))


class Start:
    """One start of PROGRAM, which RUN(environment's additions) runs. Used as `with`: left without `go`, the program is told
    that no files are coming."""

    def __init__(self, program: str, run: Callable[[dict], subprocess.Popen]):
        self.program, self.run = program, run
        self.proc: Optional[subprocess.Popen] = None
        self._path: Optional[str] = None

    def begin(self) -> None:
        """The program started now, what a build reads being written and slow work next; nothing the second time, nor for a
        program that doesn't wait. One that can't be run is left to the start proper, which says so."""
        if self.proc is not None or not waits(self.program):
            return
        self._path = _file()
        if self._path is None:
            return
        try:
            self.proc = self.run({VARIABLE: f"{os.getpid()}:{self._path}"})
        except OSError:
            _remove(self._path)
            return
        if os.name == "nt":  # (this window has the front, and answers nothing until the files are made)
            import ctypes
            with contextlib.suppress(OSError, AttributeError):
                ctypes.windll.user32.AllowSetForegroundWindow(self.proc.pid)

    def go(self) -> None:
        """The files are ready: the program may start the game (it may be building yet, long after this Loader has closed)."""
        self._say(READY)
        self._path = None

    def _say(self, word: bytes) -> None:
        for wait in (.05, .1, .2, .4, .8, 0):  # (Windows: a virus scanner may hold a new file for a moment)
            try:
                with open(self._path, "r+b") as f:  # (in its place: the one byte is there whole or not at all)
                    f.write(word)
                break
            except OSError:
                if not wait:
                    raise
                time.sleep(wait)
        _left.append((self.proc, self._path))

    def __enter__(self) -> "Start":
        return self

    def __exit__(self, *_) -> None:
        if self.proc is not None and self._path is not None:
            with contextlib.suppress(OSError):
                self._say(FAILED)
            with contextlib.suppress(subprocess.TimeoutExpired):  # (a build that runs is let finish: the next start has it)
                self.proc.wait(GOES)
        _tidy()
