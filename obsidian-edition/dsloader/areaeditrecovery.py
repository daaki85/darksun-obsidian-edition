"""The area editor's copy of an unsaved map, for the next start if this one is cut off (a crash, a power cut)."""
import contextlib
import json
import os
import time
from pathlib import Path

from . import gff, launch, ownfiles

FOLDER = Path(launch.HERE)
START, END = "area-recovery-", ".json"
HELD, UNHELD = "area-editor-", ".lock"  # beside the copy: locked for as long as its editor runs
WAIT = 1500  # milliseconds after a change, so that a run of strokes writes one
LOOKS, BETWEEN = 5, 0.02  # at a lock another editor may be about to take or let go, and the seconds between them
MOST = 10000  # and after the first change that no copy has: a long run of strokes writes one on the way


def hold_file(file):
    """The lock file that goes with the copy FILE."""
    return file.with_name(HELD + file.name[len(START):-len(END)] + UNHELD)


class Recovery:
    def __init__(self, root, tell=lambda text: None):
        """TELL: says to the player that no copy could be written."""
        self.root, self.tell, self.due, self.latest, self.old = root, tell, None, None, None
        self.state = self.held = None
        self.file = FOLDER / f"{START}{os.getpid()}-{time.time_ns()}{END}"
        root.bind("<Destroy>", lambda e: e.widget is root and self.done(), add=True)

    def later(self, state):
        """Keep what STATE() gives in a moment: (path, layout, layout as saved)."""
        self.state = state
        if self.due:
            self.root.after_cancel(self.due)
        self.due = self.root.after(WAIT, self.now)
        if not self.latest:
            self.latest = self.root.after(MOST, self.now)

    def now(self):
        self.keep(*self.state())

    def stop(self):
        for job in self.due, self.latest:
            if job:
                self.root.after_cancel(job)
        self.due = self.latest = None

    def hold(self):
        """This editor runs, said by a lock that ends with it: its process number can be another program's later. A lock
        file is there only while it is locked: without one the process number has to do (runs), until the next copy."""
        if self.held is not None:
            return
        try:
            fd = os.open(hold_file(self.file), os.O_RDWR | os.O_CREAT, 0o644)
        except OSError:
            return
        try:
            for _ in range(LOOKS):  # (another editor's look can have it for a moment)
                taken = launch._locked(fd)
                if taken:
                    self.held = fd
                if taken is not False:
                    break
                time.sleep(BETWEEN)
        finally:
            if self.held is None:
                os.close(fd)
                unhold(self.file)

    def keep(self, path, layout, saved):
        self.stop()
        if layout == saved:
            return self.forget()
        self.hold()
        try:
            gff.write_atomic(str(self.file), json.dumps(
                {"path": path and str(path), "layout": layout, "saved": saved}).encode())
        except OSError as e:  # (a full disk or a read-only folder: the work itself goes on)
            self.tell(f"No copy of your unsaved work could be kept ({e.strerror or e}). Save the map.")
            if self.state:
                self.latest = self.root.after(MOST, self.now)
            return
        self.drop_old()

    def adopt(self, file):
        """Take over the copy an editor left, as this one's. It is never without a file, even on a full disk."""
        self.forget()
        self.hold()
        try:
            os.replace(file, self.file)
        except OSError:
            self.old = file  # (stays until there is one under this editor's own name)
        else:
            unhold(file)

    def drop_old(self):
        if self.old:
            try:
                discard(self.old)
            except OSError:
                return
        self.old = None

    def forget(self):
        self.stop()
        self.drop_old()
        with contextlib.suppress(OSError):
            ownfiles.remove(self.file)

    def done(self):
        """The editor closes."""
        self.forget()
        if self.held is not None:
            os.close(self.held)
            self.held = None
            unhold(self.file)


def unhold(file):
    with contextlib.suppress(OSError):
        os.unlink(hold_file(file))


def discard(file):
    """The copy FILE isn't wanted. OSError where it stays."""
    ownfiles.remove(file)
    unhold(file)


def runs(file):
    """The editor that wrote the copy FILE is still running."""
    pid = int(file.name[len(START):].split("-")[0])
    if ownfiles.gone(hold_file(file)):  # (an older Loader's copy, or no lock could be made)
        return pid != os.getpid() and launch.pid_alive(pid)
    fd = os.open(hold_file(file), os.O_RDWR)
    try:
        alive = pid != os.getpid() and launch.pid_alive(pid)
        for _ in range(LOOKS if alive else 1):  # (an editor about to lock it gets the time to)
            taken = launch._lock_file(fd)
            if not taken:
                return taken is False or launch.pid_alive(pid)
            launch._unlock_file(fd)
            if alive:
                time.sleep(3 * BETWEEN)
        return False
    finally:
        os.close(fd)


def left(game, tell=lambda text: None):
    """[(file, what it holds)] of editors that were cut off with a map of GAME open, the newest first. TELL: says that
    a copy can't be read now."""
    found = []

    def look(file):
        if runs(file):
            return
        held = json.loads(ownfiles.read(file))
        if held["layout"]["game"] == game:
            found.append((file.stat().st_mtime, file, {key: held[key] for key in ("path", "layout", "saved")}))
    try:
        names = ownfiles.names(FOLDER)
    except OSError as e:
        tell(f"The Loader's folder can't be looked in for maps you hadn't saved ({e.strerror or e}). Open the editor again.")
        return []
    for name in names:
        if name.startswith(START) and name.endswith(END):
            try:
                ownfiles.tried(lambda name=name: look(FOLDER / name))
            except OSError as e:
                tell(f"{name}, the copy of a map you hadn't saved, can't be read now ({e.strerror or e}). It is still there: "
                     "open the editor again.")
            except (ValueError, KeyError, TypeError):  # (cut short, or no copy of ours)
                continue
    return [(file, held) for _, file, held in sorted(found, key=lambda row: row[0], reverse=True)]
