"""Sky and clock for installed layouts. No campaign names or slot assignments here."""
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
        variant = "wotr" if getattr(gd, "sequel", False) else "sl"
        data = json.loads((Path(dos) / (variant + "-areas.json")).read_bytes())
        if not isinstance(data, dict):
            return
        sky, words, stalls = {}, set(), {}
        for key, row in data.items():
            if row is None:
                continue
            kind, word, *extra = row
            n = int(key)
            if extra and n in areas.SLOTS[variant]:
                stalls[n] = {p for p in extra[0] if type(p) is int and 12000 <= p < 20000}
            if variant != "sl" or n not in areas.FREE["sl"] or kind not in ("open", "roofed"):
                continue
            sky[n] = kind == "open"
            if type(word) is int and word in areastory.POOLS["sl"]:
                words.add(word)
        gd.timed_stalls = stalls
        if variant == "sl":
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


def shutters(log, clock):
    """Refresh only the loaded two-frame stalls selected in this installation."""
    from contextlib import nullcontext
    from . import npclights, worldlights
    gd = log.game
    area = gd.region()
    pictures = gd.timed_stalls.get(area)
    if not pictures:
        return
    rav = getattr(gd, "sequel", False)
    layout = npclights.RAV_THING if rav else npclights.SL_THING
    frame = layout.slot + 2
    wanted = int(stealth.night_hour(game.hour_of(clock)))
    base = gd.ds * 16 + layout.things
    records = gd.guest.read(base, worldlights.COUNT * layout.size)
    for thing in worldlights.listed(gd, rav):
        start = thing * layout.size
        at = base + start
        row = records[start:start + layout.size]
        if len(row) != layout.size or row[frame] != 1 - wanted:
            continue
        if struct.unpack_from("<H", row, layout.picture)[0] not in pictures:
            continue
        if struct.unpack_from("<H", row, layout.slot)[0] == 0xffff:
            continue
        if gd.region() != area or gd.guest.read(at, layout.size) != row:
            return
        with log._writable([(at + frame, 1)]) if rav else nullcontext():
            gd.guest.write(at + frame, bytes([wanted]))
