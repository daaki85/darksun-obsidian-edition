"""A stand-in for one of the player's game folders in a test: with the real one, what a test writes (the transferred
items' RAVITEMS.GFF, the Loader's lock) would stay in it, and change the tests that come after."""
import os
import shutil


def link(path, to):
    """The game's file PATH at TO as well: a hard link, which leads nowhere else as a symbolic one does (the Loader locks
    the folder that one leads to), or a copy where there are none or a game writes in the file."""
    if not str(path).upper().endswith(("SAVE.GFF", "RUN.GFF", ".SAV")):
        try:
            return os.link(os.path.realpath(path), to)
        except OSError:
            pass
    shutil.copy2(path, to)


def stand_in(real, folder, but=()):
    """The game's files at the top of REAL, each under its name in the new FOLDER, but for the names in BUT and what the
    Loader or a test left in REAL. FOLDER's name."""
    from dsloader import folderlock
    os.makedirs(folder)
    but = {name.upper() for name in but} | {folderlock.NAME.upper()}
    for name in os.listdir(real):
        path = os.path.join(real, name)
        if os.path.isfile(path) and name.upper() not in but and not name.upper().startswith("RAVITEMS.GFF"):
            link(path, os.path.join(folder, name))
    return str(folder)
