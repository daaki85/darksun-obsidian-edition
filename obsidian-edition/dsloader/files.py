"""Finding a game's files by name, whatever their case: the GOG installs' names are upper case, but a
copy on Linux, or one moved by hand, may not be. One helper for every module that looks a file up."""

import os
from typing import Optional


def find_file(folder: str, name: str) -> Optional[str]:
    """NAME inside FOLDER, ignoring case; None if it isn't there or FOLDER can't be read."""
    try:
        for entry in os.listdir(folder):
            if entry.lower() == name.lower():
                return os.path.join(folder, entry)
    except OSError:
        pass
    return None
