"""Sky and clock for installed layouts. No campaign names or slot assignments here."""
import json
import struct
from pathlib import Path

from . import daynight, game, quests, stealth


def settings(layout):
    if not {"sky", "night flag", "starlight flag"} & layout.keys():
        return None
    from . import areas
    sky = layout.get("sky")
    if layout["area"] not in areas.FREE[layout["game"]] or sky not in ("open", "roofed"):
        raise ValueError("Choose open or roofed sky, on an added area only")
    words = []
    for clock in ("night flag", "starlight flag"):
        flag = layout.get(clock)
        word = None
        if flag is not None:
            word = layout.get("flags", {}).get(flag)
            if type(word) is not int or word >= quests.NUMBER_COUNT or flag not in layout.get("external", []):
                raise ValueError("Choose a whole external flag for the night clock")
        words.append(word)
    night, stars = words
    if night is not None and night == stars:
        # mark() writes both clocks, so one word would end up holding starlight alone.
        raise ValueError("Choose different flags for the night and starlight clocks")
    return [sky, night] if stars is None else [sky, night, [], stars]


def attach(gd, dos):
    """Only the successful install's marker can opt in. Old markers are lists."""
    from . import areacasts, arealights, areas, areastory, wallshade
    try:
        variant = "wotr" if getattr(gd, "sequel", False) else "sl"
        data = json.loads((Path(dos) / (variant + "-areas.json")).read_bytes())
        if variant == "wotr":
            gd.edited_walls = wallshade.edited(dos, map(int, data))
        if not isinstance(data, dict):
            return
        sky, words, stars, stalls, lights, casts = {}, set(), set(), {}, {}, {}
        for key, row in data.items():
            if row is None:
                continue
            kind, word, *extra = row
            n = int(key)
            if extra and n in areas.SLOTS[variant]:
                lights[n] = arealights.read(row)
                casts.update(areacasts.read(row))
                stalls[n] = {p for p in extra[0] if type(p) is int and 12000 <= p < 20000}
            if n not in areas.FREE[variant] or kind not in ("open", "roofed"):
                continue
            sky[n] = kind == "open"
            if type(word) is int and word in areastory.POOLS[variant]:
                words.add(word)
            if len(extra) > 1 and type(extra[1]) is int and extra[1] in areastory.POOLS[variant]:
                stars.add(extra[1])
        gd.timed_stalls = stalls
        gd.area_lights = lights
        gd.own_casts = casts
        gd.area_sky = sky
        gd.night_words = words
        gd.star_words = stars
    except (OSError, TypeError, ValueError):
        return


def mark(gd, clock):
    # Refresh before entering a new map too. Numbers may move during load.
    numbers = game.numbers_pointer(gd)
    if numbers:
        hour = game.hour_of(clock)
        # Starlight is midnight to 03:00, the darkest part of the night tint (daynight.py).
        now = [(word, int(stealth.night_hour(hour))) for word in gd.night_words]
        now += [(word, int(daynight.STARLIGHT_FROM <= hour < daynight.STARLIGHT_UNTIL)) for word in getattr(gd, "star_words", ())]
        for word, on in now:
            night = struct.pack("<H", on)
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
