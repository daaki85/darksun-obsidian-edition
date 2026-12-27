"""Both games are needed to play the mod, whichever is started (the user's rule, 2026-12-26).

Each game's copies take pictures from the other's files: Wake of the Ravager's druid turns into Shattered Lands'
wyvern and mastyrial, and its party wears figures and icons made from that game, while Shattered Lands' new
spells and weapons take theirs from the sequel. Any copy of the other game will do (GOG, Steam or the original
disc): only its files are read. A game missing is asked for before the start, and nothing is started without it."""
from __future__ import annotations

import itertools
import os
from typing import Dict, Optional

from . import askwindow, launch, ravager, wotrart
from .files import FILE, PICTURES, find_file, worth

SL, WOTR = "sl", "wotr"
NAMES = {SL: "Shattered Lands", WOTR: "Wake of the Ravager"}
SETTINGS = {SL: "game_dir", WOTR: wotrart.SETTING}  # (the Loader's settings: where each one's folder is remembered)
# What a copy whole enough to take pictures from has: its program, its resources and its objects' pictures (whose file
# has another name in each game). A program left behind when the rest was moved isn't the game (darksun-recompiled #387).
FILES = {SL: ("DSUN.EXE", "RESOURCE.GFF", "SEGOBJEX.GFF"), WOTR: ("DSUN.EXE", "RESOURCE.GFF", "OBJEX.GFF")}
STEAM = {SL: launch.STEAM_SL, WOTR: launch.STEAM_WOTR}
OTHER_ENV = "DS_OTHER_GAME"  # (the other game's folder, told by Dark Sun Recompiled to the Loader and back)
TITLE = "Obsidian Edition needs both games"
TEXT = ("Obsidian Edition needs both Dark Sun games: Shattered Lands and Wake of the Ravager. "
        "It can't find {name} on this computer.\n\n"
        "Do you have {name} installed? Press Yes and choose its folder. A GOG, Steam or original disc copy will do.\n\n"
        "Not installed? GOG and Steam sell the two games together, so you may already own it. Press No, install it, "
        "then start the game again.\n\n"
        "Your saves are not changed.")


def folder_in(game: str, folder: Optional[str]) -> Optional[str]:
    """Where GAME's files are in FOLDER, one a player chose: FOLDER itself, where Steam has them when FOLDER is one of
    those above (its "Browse local files" opens the product's, four up), or a folder in it, the one with
    Steam's name first. That one is taken by its name on the disk: Windows finds it in any case, and Steam's letters
    would be remembered for the player's. None with none. Dark Sun Recompiled looks in the same order (copy_in in its
    runtime/game_files.c)."""
    if not folder:
        return None
    steam = ["steamapps", "common", *launch.STEAM_SERIES.split("\\"), *STEAM[game].split("\\")]
    try:
        inner = sorted(os.listdir(folder), key=lambda name: (name.lower() != steam[-1].lower(), name))
    except OSError:
        return None
    above = (os.path.join(folder, *steam[start:]) for start in range(len(steam) - 1))
    places = [folder, *above, *(os.path.join(folder, name) for name in inner)]
    return next((place for place in places if whole(game, place)), None)


def whole(game: str, folder: str) -> bool:
    """FOLDER holds GAME, any copy of it: every file of FILES, its name in any case, the one the mod then reads
    (find_file). Dark Sun Recompiled has the same rule (holds_copy in its runtime/game_files.c), tested on the same
    cases (tests/whole_copies.py). When in doubt a copy counts: one wrongly refused keeps a player who has both games
    out for good. Nothing is read from the other game's program, so one that can't be read rules nothing out."""
    program, *archives = (find_file(folder, name) for name in FILES[game])
    return bool(program and worth(program) >= FILE and all(path and worth(path) == PICTURES for path in archives))


def find(game: str, beside: Optional[str] = None) -> Optional[str]:
    """GAME's folder as the Loader finds it by itself: the one remembered, one next to the other game's (BESIDE),
    or GOG's and Steam's usual places. None when it isn't found."""
    if game == WOTR:
        places = wotrart.places(beside)
    else:
        remembered = launch.load_settings().get(SETTINGS[SL])
        places = itertools.chain([remembered] if remembered else [], wotrart.folders_beside(beside), launch.candidate_dirs())
    return next(filter(None, (folder_in(game, place) for place in places)), None)


def missing(game_dir: str) -> Optional[str]:
    """The other game than the one in GAME_DIR (SL or WOTR) when it isn't found, else None. One found is
    remembered where the rest of the Loader looks for it."""
    game = SL if ravager.is_wotr_dir(game_dir) else WOTR
    folder = find(game, game_dir) or folder_in(game, os.environ.get(OTHER_ENV))
    if folder is None:
        return game
    if game == WOTR:
        wotrart.forget_searches()  # (it may have been installed since the rest of the Loader looked)
        if os.path.dirname(wotrart.find_resources(game_dir) or "") == folder:
            return None  # (found by itself: nothing to remember)
    try:
        _remember(game, folder)
    except OSError:
        pass  # (found all the same: what can't be written is said by the start itself)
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
    *names, last = FILES[game]
    return f"{NAMES[game]} isn't in {folder}. Choose the folder that holds its {', '.join(names)} and {last}."
