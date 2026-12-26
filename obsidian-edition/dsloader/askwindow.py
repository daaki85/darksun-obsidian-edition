"""The window a message box belongs to when a game is started: the Loader's own, or a hidden one."""
from __future__ import annotations

import contextlib


@contextlib.contextmanager
def asking(parent=None):
    """The window for a question before a start: PARENT, else a hidden one of its own while the question is up,
    kept on top (the picker that started the Loader has just closed, so nothing else brings it forward).
    Raises ImportError with no tkinter and tkinter.TclError with no display."""
    if parent is not None:
        yield parent
        return
    import tkinter
    root = tkinter.Tk()
    try:
        root.withdraw()
        root.attributes("-topmost", True)
        yield root
    finally:
        root.destroy()
