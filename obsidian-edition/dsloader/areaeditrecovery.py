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
        """This editor runs, said by a lock that ends with it: its process number can be another program's later."""
        if self.held is not None:
            return
        try:
            self.held = os.open(hold_file(self.file), os.O_RDWR | os.O_CREAT, 0o644)
            launch._lock_file(self.held)
        except OSError:
            pass  # (the process number has to do)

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
    try:
        fd = os.open(hold_file(file), os.O_RDWR)
    except FileNotFoundError:  # (an older Loader's copy, or no lock could be made)
        pid = int(file.name[len(START):].split("-")[0])
        return pid != os.getpid() and launch.pid_alive(pid)
    try:
        taken = launch._lock_file(fd)
        if taken:
            launch._unlock_file(fd)
            return False
        return taken is False or launch.pid_alive(int(file.name[len(START):].split("-")[0]))
    finally:
        os.close(fd)


def left(game):
    """[(file, what it holds)] of editors that were cut off with a map of GAME open, the newest first."""
    found = []
    for name in ownfiles.names(FOLDER):
        if not (name.startswith(START) and name.endswith(END)):
            continue
        file = FOLDER / name
        try:
            if runs(file):
                continue
            held = json.loads(ownfiles.read(file))
            if held["layout"]["game"] == game:
                found.append((file.stat().st_mtime, file, {key: held[key] for key in ("path", "layout", "saved")}))
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return [(file, held) for _, file, held in sorted(found, key=lambda row: row[0], reverse=True)]
