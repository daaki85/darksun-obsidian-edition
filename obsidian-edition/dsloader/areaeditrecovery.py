"""The area editor's copy of an unsaved map, for the next start if this one is cut off (a crash, a power cut)."""
import json
import os
import time
from pathlib import Path

from . import gff, launch

FOLDER = Path(launch.HERE)
START, END = "area-recovery-", ".json"
WAIT = 1500  # milliseconds after a change, so that a run of strokes writes one


class Recovery:
    def __init__(self, root):
        self.root, self.due, self.old = root, None, None
        self.file = FOLDER / f"{START}{os.getpid()}-{time.time_ns()}{END}"
        root.bind("<Destroy>", lambda e: e.widget is root and self.forget(), add=True)

    def later(self, state):
        """Keep what STATE() gives in a moment: (path, layout, layout as saved)."""
        self.stop()
        self.due = self.root.after(WAIT, lambda: self.keep(*state()))

    def stop(self):
        if self.due:
            self.root.after_cancel(self.due)
        self.due = None

    def keep(self, path, layout, saved):
        self.due = None
        if layout == saved:
            return self.forget()
        try:
            gff.write_atomic(str(self.file), json.dumps(
                {"path": path and str(path), "layout": layout, "saved": saved}).encode())
        except OSError:
            return  # (a full disk or a read-only folder: the work itself goes on)
        self.drop_old()

    def adopt(self, file):
        """Take over the copy an editor left, as this one's. It is never without a file, even on a full disk."""
        self.forget()
        try:
            os.replace(file, self.file)
        except OSError:
            self.old = file  # (stays until there is one under this editor's own name)

    def drop_old(self):
        if self.old:
            try:
                self.old.unlink()
            except OSError:
                return
        self.old = None

    def forget(self):
        self.stop()
        self.drop_old()
        try:
            self.file.unlink()
        except OSError:
            pass


def left(game):
    """[(file, what it holds)] of editors that were cut off with a map of GAME open, the newest first."""
    found = []
    for file in FOLDER.glob(START + "*" + END):
        try:
            if launch.pid_alive(int(file.name[len(START):].split("-")[0])):
                continue
            held = json.loads(file.read_text(encoding="utf-8"))
            if held["layout"]["game"] == game:
                found.append((file.stat().st_mtime, file, held))
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return [(file, held) for _, file, held in sorted(found, key=lambda row: row[0], reverse=True)]
