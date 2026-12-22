"""The mod's saves in a folder of their own, when the program that starts the Loader asks for it.

Dark Sun Recompiled, started by RecompLauncher, keeps everything it writes in RecompLauncher's data
folder and leaves the game's folder as it was. When it starts the Loader it names the folder for saves
in SAVES_ENV, and each game has its own folder there (NAMES), which the program reads and writes in place
of the game folder's saves and roster. Without SAVES_ENV nothing changes: folder() is None.

Only the mod's saves are kept there. The unmodded games have other folders: once the Loader has made Wake
of the Ravager's character sheets bigger (ravager.widen_files), the unmodded game can't read them.
"""

import os
from typing import Optional

from .files import find_file

SAVES_ENV = "DS_LOADER_SAVES"
NAMES = ("shatteredlands-obsidian", "wakeofravager-obsidian")


def folder(game_dir: Optional[str]) -> Optional[str]:
    """The folder of the saves of the game in GAME_DIR, or None when they are in the game's folder."""
    from . import ravager
    base = os.environ.get(SAVES_ENV)
    if not base or not game_dir:
        return None
    return os.path.join(base, NAMES[ravager.is_wotr_dir(game_dir)])


def bring(game_dir: str) -> str:
    """Where the saves of the game in GAME_DIR are, with the game folder's saves and rosters copied there
    first if it is a folder of their own and lacks them: the Loader changes some of them before the game
    starts, and must not change the game folder's. GAME_DIR itself without such a folder."""
    from . import ravager
    from .gff import write_atomic
    own = folder(game_dir)
    if own is None:
        return game_dir
    os.makedirs(own, exist_ok=True)
    for path in ravager.sheet_files(game_dir):  # (both games name their saves and rosters alike)
        name = os.path.basename(path)
        if find_file(own, name) is None:
            with open(path, "rb") as f:
                data = f.read()
            to = os.path.join(own, name.upper())
            write_atomic(to, data)
            stamp = os.stat(path).st_mtime
            os.utime(to, (stamp, stamp))  # (the date it was saved: the oldest quick save is written over)
    return own
