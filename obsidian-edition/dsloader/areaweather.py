"""Sky and clock for installed SL layouts. No campaign names or slot assignments here."""
import json
import struct
from pathlib import Path

from . import game, stealth


def settings(layout):
    if "sky" not in layout and "night flag" not in layout:
        return None
    from . import areas
    sky = layout.get("sky")
    if layout["game"] != "sl" or layout["area"] not in areas.FREE["sl"] or sky not in ("open", "roofed"):
        raise ValueError("Choose open or roofed sky for an SL area")
    flag = layout.get("night flag")
    word = None
    if flag is not None:
        word = layout.get("flags", {}).get(flag)
        if type(word) is not int or flag not in layout.get("external", []):
            raise ValueError("Choose a whole external flag for the night clock")
    return [sky, word]


def attach(gd, dos):
    """Only the successful install's marker can opt in. Old markers are lists."""
    from . import areas, areastory
    try:
        data = json.loads((Path(dos) / "sl-areas.json").read_bytes())
        if not isinstance(data, dict):
            return
        sky, words = {}, set()
        for key, row in data.items():
            if row is None:
                continue
            kind, word = row
            n = int(key)
            if n not in areas.FREE["sl"] or kind not in ("open", "roofed"):
                continue
            sky[n] = kind == "open"
            if type(word) is int and word in areastory.POOLS["sl"]:
                words.add(word)
        gd.area_sky = sky
        gd.night_words = words
    except (OSError, TypeError, ValueError):
        return


def mark(gd, clock):
    # Refresh before entering a new map too. Numbers may move during load.
    numbers = game.numbers_pointer(gd)
    if numbers:
        night = struct.pack("<H", int(stealth.night_hour(game.hour_of(clock))))
        for word in gd.night_words:
            if game.numbers_pointer(gd) != numbers:
                break
            at = numbers + 2 * word
            if gd.guest.read(at, 2) != night and game.numbers_pointer(gd) == numbers:
                gd.guest.write(at, night)
