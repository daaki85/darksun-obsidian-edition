"""Both games are needed to play the mod, whichever is started (the user's rule, 2026-12-26).

Each game's copies take pictures from the other's files: Wake of the Ravager's druid turns into Shattered Lands'
wyvern and mastyrial, and its party wears figures and icons made from that game, while Shattered Lands' new
spells and weapons take theirs from the sequel. Any copy of the other game will do (GOG, Steam or the original
disc): only its files are read. A game missing is asked for before the start, and nothing is started without it."""
from __future__ import annotations

import os
from typing import Dict, Optional

from . import askwindow, launch, ravager, wotrart
from .files import find_file

SL, WOTR = "sl", "wotr"
NAMES = {SL: "Shattered Lands", WOTR: "Wake of the Ravager"}
SETTINGS = {SL: "game_dir", WOTR: wotrart.SETTING}  # (the Loader's settings: where each one's folder is remembered)
FILES = {SL: "DSUN.EXE and SEGOBJEX.GFF", WOTR: "DSUN.EXE and OBJEX.GFF"}  # (what tells the folder, for a wrong one)
OTHER_ENV = "DS_OTHER_GAME"  # (the other game's folder, told by Dark Sun Recompiled to the Loader and back)
TITLE = "Obsidian Edition needs both games"
TEXT = ("Obsidian Edition needs both Dark Sun games: Shattered Lands and Wake of the Ravager. "
        "It can't find {name} on this computer.\n\n"
        "Do you have {name} installed? Press Yes and choose its folder. A GOG, Steam or original disc copy will do.\n\n"
        "Not installed? GOG and Steam sell the two games together, so you may already own it. Press No, install it, "
        "then start the game again.\n\n"
        "Your saves are not changed.")


def folder_in(game: str, folder: Optional[str]) -> Optional[str]:
    """Where GAME's files are in FOLDER, one a player chose: FOLDER itself or a folder in it. None with none."""
    if not folder:
        return None
    if game == WOTR:
        found = wotrart.resources_in(folder)
        return os.path.dirname(found) if found else None
    try:
        inner = [os.path.join(folder, name) for name in sorted(os.listdir(folder))]
    except OSError:
        return None
    return next((place for place in [folder] + inner if _is_sl(place)), None)


def _is_sl(folder: str) -> bool:
    """FOLDER holds Shattered Lands, any copy of it: SEGOBJEX.GFF, its objects' pictures, is OBJEX.GFF in the sequel."""
    return bool(find_file(folder, "DSUN.EXE") and find_file(folder, "SEGOBJEX.GFF"))


def find(game: str, beside: Optional[str] = None) -> Optional[str]:
    """GAME's folder as the Loader finds it by itself: the one remembered, one next to the other game's (BESIDE),
    or GOG's and Steam's usual places. None when it isn't found."""
    if game == WOTR:
        found = wotrart.find_resources(beside)
        return os.path.dirname(found) if found else None
    known = launch.sl_files_dir()
    if known and _is_sl(known):
        return known
    return next((folder for folder in wotrart.folders_beside(beside) if _is_sl(folder)), None)


def missing(game_dir: str) -> Optional[str]:
    """The other game than the one in GAME_DIR (SL or WOTR) when it isn't found, else None. One found is
    remembered where the rest of the Loader looks for it."""
    game = SL if ravager.is_wotr_dir(game_dir) else WOTR
    folder = find(game, game_dir)
    if folder is None:  # (installed since the last look, perhaps: the answers kept for the run are dropped)
        launch.forget_searches()
        wotrart.forget_searches()
        folder = find(game, game_dir)
    given = None if folder else folder_in(game, os.environ.get(OTHER_ENV))
    if folder is None and given is None:
        return game
    if given or game == SL:  # (the sequel, found by itself, is looked for the same way everywhere)
        _remember(game, given or folder)
    return None


def _remember(game: str, folder: str) -> None:
    folder = os.path.abspath(folder)
    if launch.load_settings().get(SETTINGS[game]) != folder:
        launch.update_settings({SETTINGS[game]: folder})


def environment(game_dir: str) -> Dict[str, str]:
    """For Dark Sun Recompiled started on the game in GAME_DIR: the other game's folder, which its picker keeps."""
    folder = find(SL if ravager.is_wotr_dir(game_dir) else WOTR, game_dir)
    return {OTHER_ENV: folder} if folder else {}


def go_on(game_dir: str, parent=None) -> bool:
    """Before a start of the game in GAME_DIR: True when the other game is there too, found or chosen now.
    PARENT: the Loader's window, when it is up."""
    game = missing(game_dir)
    return game is None or ask(game, parent)


def ask(game: str, parent=None) -> bool:
    """Tell the player that GAME is missing and let them choose its folder, which is remembered. False, with
    nothing changed, when they don't, or when there is no window to ask in (the reason is printed)."""
    print(f"{TITLE}. It can't find {NAMES[game]}: install it, or choose its folder in the Loader.", flush=True)
    try:
        from tkinter import TclError, filedialog, messagebox
    except ImportError:
        return False
    try:
        with askwindow.asking(parent) as window:
            if not messagebox.askyesno(TITLE, TEXT.format(name=NAMES[game]), parent=window, icon=messagebox.INFO):
                return False
            while True:
                chosen = filedialog.askdirectory(parent=window, title=f"Where is Dark Sun: {NAMES[game]} installed?")
                if not chosen:
                    return False
                folder = folder_in(game, chosen)
                if folder:
                    break
                if not messagebox.askretrycancel(TITLE, wrong_folder(game, chosen), parent=window):
                    return False
            try:
                _remember(game, folder)
            except OSError as e:
                messagebox.showerror(TITLE, f"The Loader can't save its settings now ({e.strerror or e}). "
                                     "Start the game again in a little while.", parent=window)
                return False
    except TclError:
        return False
    return True


def wrong_folder(game: str, folder: str) -> str:
    """What to say of a FOLDER chosen for GAME that doesn't hold it."""
    other = WOTR if game == SL else SL
    if folder_in(other, folder):
        return f"{folder} holds {NAMES[other]}. Choose the folder of {NAMES[game]}."
    return f"{NAMES[game]} isn't in {folder}. Choose the folder that holds its {FILES[game]}."
