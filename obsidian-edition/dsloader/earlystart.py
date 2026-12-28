"""Dark Sun Recompiled started before the game's files are all made, so that its build question comes at once.

The first start, and the first after an update, make copies of the game's files, for seconds to minutes. A build reads
none of them but the patched program and the helper, so once those are written the program is started (`Start.begin`): it
asks its question and builds while the Loader makes the rest. It starts no game before the Loader says that the files are
ready, in one byte of a file that VARIABLE names (Dark Sun Recompiled's runtime/loader_files.c). To the locks and the saves
no game runs before then: launch._run lets it go on (`Start.go`) where it would have started it.

Between the two the Loader changes the player's own files for the mod: their saves copied, Wake of the Ravager's sheets
widened, the roster's volumes. It does so only once the program has answered that the game will be played (`Start.wanted`), so
Not now leaves all of them as they were. For that answer the program is started before those changes at every start.
"""
import atexit
import contextlib
import mmap
import os
import subprocess
import tempfile
import time
from typing import Callable, List, Optional, Tuple

from . import gff

VARIABLE = "DS_LOADER_START"
MAKING, READY, FAILED = b"?", b"R", b"F"
ANSWER = "-answer"  # (after the file's name: the program's own file)
PLAYS, PLAYS_NOT = b"G", b"N"
asking = False  # (the program's answer is waited for: its question may be up)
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


def _put(path: str, word: bytes) -> None:
    """WORD in the file at PATH, in its place: the one byte is there whole or not at all. One taken away meanwhile, or made
    read-only (a program that tidies the temporary folder), is made again."""
    try:
        with open(path, "r+b") as f:
            f.write(word)
    except OSError:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with contextlib.suppress(OSError):
            os.chmod(path, 0o600)
        gff.write_atomic(path, word)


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
            _remove(path + ANSWER)
            _left.remove((proc, path))


class Alone:
    """A start whose program runs last, once everything is made: DOSBox's, or files made for no game."""

    def begin(self) -> None:
        pass

    def wanted(self) -> bool:
        return True


class Start(Alone):
    """One start of PROGRAM, which RUN(environment's additions) runs. GOING is called over and over as an answer is waited for,
    and may raise. AT_ONCE: `begin` starts the program, else `wanted` does. Used as `with`: left without `go`, the program is
    told that no files are coming."""

    def __init__(self, program: str, run: Callable[[dict], subprocess.Popen], going: Callable[[], None], at_once: bool = True):
        self.program, self.run, self.going, self.at_once = program, run, going, at_once
        self.proc: Optional[subprocess.Popen] = None
        self.declined = False
        self._path: Optional[str] = None

    def begin(self) -> None:
        """The program started now, what a build reads being written and slow work next; nothing the second time."""
        if self.at_once:
            self._begin()

    def _begin(self) -> None:
        """Nothing for a program that doesn't wait. One that can't be run is left to the start proper, which says so."""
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

    def wanted(self) -> bool:
        """Whether the player goes on to the game, waited for: asked before anything of theirs is changed for it, as Not now
        must leave their saves as they were. True for a program that can't tell."""
        global asking
        self._begin()
        if self.proc is None:
            return True
        asking = True
        try:
            while not self.declined:
                ended = self.proc.poll() is not None  # (before the look: its last word is written by then)
                word = self._answer()
                if word == PLAYS:
                    return True
                self.declined = ended or word == PLAYS_NOT
                self.going()
                time.sleep(.01)
            return False
        finally:
            asking = False

    def _answer(self) -> bytes:
        try:
            with open(self._path + ANSWER, "rb") as f:
                return f.read(1)
        except OSError:
            return b""

    def go(self) -> None:
        """The files are ready: the program may start the game (it may be building yet, long after this Loader has closed)."""
        self._say(READY)
        self._path = None

    def _say(self, word: bytes) -> None:
        for wait in (.05, .1, .2, .4, .8, 0):  # (Windows: a virus scanner may hold a new file for a moment)
            try:
                _put(self._path, word)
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
            if self.declined:  # (it starts no game: Not now, or a build alone)
                _left.append((self.proc, self._path))
            else:
                self._give_up()
        _tidy()

    def _give_up(self) -> None:
        try:
            self._say(FAILED)
        except OSError:  # (it would wait for a word for as long as this Loader is open)
            self.proc.terminate()
            _left.append((self.proc, self._path))
        with contextlib.suppress(subprocess.TimeoutExpired):  # (a build that runs is let finish: the next start has it)
            self.proc.wait(GOES)
