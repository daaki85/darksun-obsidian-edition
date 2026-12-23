"""Undo and Redo for the area editor: the map's own (editor), the Scripts window's (areaeditstory) and the boxes there."""
import pickle
import tkinter as tk
import zlib

MOST = 500  # steps kept; a big map's takes 80 KB


def pack(state):
    return zlib.compress(pickle.dumps(state, pickle.HIGHEST_PROTOCOL), 1)


def unpack(packed):
    return pickle.loads(zlib.decompress(packed))


class Steps:
    """What a layout was before each change, whole, and what Undo took back. A step can carry a WHERE of its own: what
    was on the screen."""

    def __init__(self):
        self.clear()

    def clear(self):
        self.past, self.future, self.held = [], [], []

    def mark(self, state, where=None):
        """STATE is about to change."""
        self.past.append((pack(state), where))
        del self.past[:-MOST]
        self.held, self.future = self.future, []

    def drop(self):
        """The change just marked came to nothing: the state before it. What could be redone still can."""
        self.future = self.held
        return unpack(self.past.pop()[0])

    def same(self, state):
        """Nothing has changed since the last mark."""
        return bool(self.past) and unpack(self.past[-1][0]) == state

    def back(self, state, where=None):
        """The step before STATE and its WHERE, or None at the first."""
        return self.move(self.past, self.future, state, where)

    def on(self, state, where=None):
        """The step after STATE and its WHERE, or None at the last."""
        return self.move(self.future, self.past, state, where)

    @staticmethod
    def move(source, target, state, where):
        if not source:
            return None
        packed, there = source.pop()
        target.append((pack(state), where))
        return unpack(packed), there


def keys(widget, undo, redo):
    """Ctrl+Z, and Ctrl+Y or Ctrl+Shift+Z, with Caps Lock on or off."""
    def z(event):
        (redo if event.state & 1 else undo)()
        return "break"

    def y(event):
        redo()
        return "break"
    for letter, action in ("z", z), ("Z", z), ("y", y), ("Y", y):
        widget.bind(f"<Control-{letter}>", action)


def writes(text, undo, redo, refresh=lambda: None):
    """The keys take back what was typed in the box TEXT, a word at a time, and after that call UNDO and REDO."""
    text.configure(undo=True, maxundo=-1)
    text.edit_reset()
    for key in "<KeyRelease-space>", "<KeyRelease-Return>":
        text.bind(key, lambda e: text.edit_separator(), add=True)

    def first(own, then):
        def act():
            try:
                own()
            except tk.TclError:  # (nothing left in the box)
                then()
            else:
                refresh()
        return act
    keys(text, first(text.edit_undo, undo), first(text.edit_redo, redo))
