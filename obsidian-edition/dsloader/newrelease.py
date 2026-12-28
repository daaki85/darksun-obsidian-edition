"""A line over the Loader's window when a newer version is out, with a button to its page (Daaki, 2026-12-27).

Nothing is downloaded or changed. The version is asked for once a window, on a thread of its own that only leaves
its answer behind; the window looks for it now and then. So neither a start nor the window's closing ever waits
for it, and no answer (no internet, a slow or a strange one) is no line.

One of the two projects is asked about, the one whose download this player needs: Dark Sun Recompiled, which has the
mod in it, for a player whose games run on it, else the mod. Its picker has the same line: when that was seen, or was
switched off, it says so in DS_NEW_RELEASE and this window has none."""
from __future__ import annotations

import os
import threading
import webbrowser
from tkinter import ttk
from typing import List, NamedTuple, Optional

from . import __version__, launch, releasecheck

SETTING = "new_release"  # (settings.json, the Options tab's switch: on unless false)
SAID = "DS_NEW_RELEASE"  # (Dark Sun Recompiled's, runtime/new_release.c: its picker had the line, or has it switched off)
LOOK_AGAIN, LOOKS = 500, 60  # ms, and how often: half a minute, longer than the question can take
NAMES = {releasecheck.MOD: "Obsidian Edition", releasecheck.RECOMPILED: "Dark Sun Recompiled"}


class Mine(NamedTuple):
    project: str
    version: str


def program_version(program: str) -> Optional[str]:
    """The version of the Dark Sun Recompiled whose PROGRAM this is, from the builder that every release has beside
    it: builder/version.txt since 0.3.1, so one without it is 0.3.0 at the newest. None for a developer's build."""
    builder = os.path.join(os.path.dirname(os.path.abspath(program)), "builder")
    try:
        with open(os.path.join(builder, "version.txt"), encoding="ascii", newline="") as f:
            text = f.read(40)
            version = text[:-2] if text.endswith("\r\n") else text[:-1] if text.endswith("\n") else text
            return version if releasecheck.numbers(version) else None
    except FileNotFoundError:
        return "0.3.0" if os.path.isfile(os.path.join(builder, "tools", "build_game.py")) else None
    except (OSError, ValueError):
        return None


def mine(settings: dict) -> Optional[Mine]:
    """The project whose download this player needs, and the version they have; None when there is nothing to ask:
    switched off, told in the picker, or started by RecompLauncher, which brings updates itself."""
    if settings.get(SETTING, True) is False or os.environ.get(SAID) or os.environ.get("RECOMPLAUNCHER_DATA"):
        return None
    program = launch.recompiled_now(settings)
    if program is None:
        return Mine(releasecheck.MOD, __version__)
    version = program_version(program)
    return Mine(releasecheck.RECOMPILED, version) if version else None


def line(have: Mine, newer: str) -> str:
    with_mod = ", with the mod in it" if have.project == releasecheck.RECOMPILED else ""
    return f"A new version is out: {NAMES[have.project]} {newer}{with_mod}. You have {have.version}."


class Notice:
    """The question and, once there is a newer version, the line over ROW, the window's first row of buttons.
    STOP: called by its Stop telling me; SAY: shows a sentence in the status line."""

    def __init__(self, row, stop, say):
        self.row, self.stop, self.say = row, stop, say
        self._enabled = False
        self.have: Optional[Mine] = None
        self.bar: Optional[ttk.Frame] = None
        self._answer: List[Optional[str]] = []  # (the thread's: one item once it is there)

    def ask(self, settings: dict) -> None:
        """Ask, unless there is nothing to ask; asked already, the line again when it was put away."""
        self._enabled = True
        if self.have is not None:
            self._look(0)  # reuse an answer, leaving any pending poll to run once
            return
        self.have = mine(settings)
        if self.have is None:
            return
        project, version = self.have
        threading.Thread(target=lambda: self._answer.append(releasecheck.newer(project, version)),
                         name="new release", daemon=True).start()
        self.row.after(LOOK_AGAIN, self._look, LOOKS)

    def _look(self, left: int) -> None:
        if not self._answer:
            if left > 1:
                self.row.after(LOOK_AGAIN, self._look, left - 1)
        elif self._enabled and self.bar is None and self._answer[0] and self.have:
            self._show(self.have, self._answer[0])

    def _show(self, have: Mine, newer: str) -> None:
        self.bar = bar = ttk.Frame(self.row.master, padding=(6, 6, 6, 0))
        # (the buttons first: in a narrow window, or with large text, it is the words that give way and wrap)
        ttk.Button(bar, text="Stop telling me", command=self._stop).pack(side="right", padx=(4, 0))
        ttk.Button(bar, text="Open its page", command=self._open).pack(side="right", padx=(8, 0))
        words = ttk.Label(bar, text=line(have, newer), justify="left")
        words.pack(side="left", fill="x", expand=True)
        words.bind("<Configure>", lambda e: words.configure(wraplength=max(200, e.width - 4)), add="+")
        bar.pack(fill="x", before=self.row)

    def hide(self) -> None:
        self._enabled = False
        if self.bar is not None:
            self.bar.destroy()
            self.bar = None

    def _open(self) -> None:
        if self.have is None:
            return
        address = releasecheck.page(self.have.project)
        try:
            opened = webbrowser.open(address)
        except webbrowser.Error:
            opened = False
        if not opened:
            self.say(f"No browser opened. The page is {address}")

    def _stop(self) -> None:
        self.hide()
        self.stop()
