"""A Dark Sun Recompiled older than this mod, told before a game starts on it.

Each release of the program carries entry lists for the mod's helpers of its day, and carries them over to
a newer mod's. Before 0.3.0 the lists' addresses in the game's overlays went wrong on a helper of another
size (darksun-recompiled #371): with this mod on 0.2.7, Shattered Lands ends with "Stack overflow!" after a
save loads, and Wake of the Ravager's build never ends. Nothing told the player why. A program from 0.3.0 on
holds those addresses by overlay, so a mod newer than it is no reason for a warning."""
from __future__ import annotations

import os
import webbrowser
from typing import Optional

from . import launch, ravager

NEEDS = "0.3.0"
PAGE = "https://github.com/daaki85/darksun-recompiled/releases/latest"
TITLE = "Dark Sun Recompiled is too old"
TEXT = (f"This version of the Obsidian Edition needs Dark Sun Recompiled {NEEDS} or newer. On the one you have, a game "
        "can stop after a save loads, or its first build may never end.\n\n"
        f"The newest version: {PAGE}\n\n"
        "Start the game anyway? No opens the download page.")


def too_old(program: str) -> bool:
    """Whether PROGRAM is a release from before 0.3.0, by the builder beside it, which makes the game's
    code on the player's PC: its carrying of the lists (tools/entries_carry.py; none in the first releases)
    doesn't know an address by its overlay, "@mod<N>+Xh". False with no builder (a developer's build)."""
    tools = os.path.join(os.path.dirname(os.path.abspath(program)), "builder", "tools")
    if not os.path.isfile(os.path.join(tools, "build_game.py")):
        return False
    try:
        with open(os.path.join(tools, "entries_carry.py"), encoding="utf-8", errors="replace") as f:
            return "@mod" not in f.read()
    except FileNotFoundError:
        return True
    except OSError:  # (not readable: nothing known, so nothing said)
        return False


def program_for(game_dir: str) -> Optional[str]:
    """The recompiled program the next start of the game in GAME_DIR runs, as launch() picks it; None for DOSBox."""
    program = launch.recompiled_now(launch.load_settings())
    if program and ravager.is_wotr_dir(game_dir) and not launch.recompiled_has_sequel(program):
        return None
    return program


def go_on(game_dir: str, parent=None) -> bool:
    """Before a start of the game in GAME_DIR: with too old a program, ask whether to start it all the same.
    True to start: nothing to say, Yes, or no window to ask in. No opens the download page. PARENT: the
    Loader's window, when it is up."""
    program = program_for(game_dir)
    if program is None or not too_old(program):
        return True
    print(f"{TITLE} ({program}): this version of the Obsidian Edition needs {NEEDS} or newer. {PAGE}", flush=True)
    try:
        import tkinter
        from tkinter import messagebox
        root = None
        if parent is None:
            parent = root = tkinter.Tk()
            root.withdraw()
            root.attributes("-topmost", True)  # (the picker that started the Loader has just closed: not behind another window)
        try:
            yes = messagebox.askyesno(TITLE, TEXT, parent=parent, icon=messagebox.WARNING, default=messagebox.NO)
        finally:
            if root is not None:
                root.destroy()
    except Exception:  # (no tkinter, or no display: a warning never stops a start)
        return True
    if not yes:
        try:
            webbrowser.open(PAGE)
        except webbrowser.Error:
            pass  # (its address was in the message)
    return yes
