"""The game's own townsfolk as onlookers: people who only stand and watch (areastory's `onlooker`), as pictures.

A creature on the map takes a sheet, of which a map has few, and joins a fight beside it. An onlooker is scenery that
`show` and `hide` bring in and send home. Its picture is made from the player's own files as the area is built: the
creature standing as its own animation script has it, with the shade its outline throws on the ground there (the
Loader's shadows, shadows.py, are for living creatures only). None of it is in the mod's files.
"""
import struct
from collections import ChainMap

from . import areas, areashadows, art, npcgear, sprites

SLOTS = {"north": 0, "east": 8, "south": 16, "west": 24}  # a creature's script (SCMD): eight slots a facing
STAND, STRIKE = 0, 4  # ... the first stands, the fifth strikes, which starts with an arm up
LAST, MIRROR, FIGHTING = 1 | 2, 4, 32  # a step's flags: the last (over again, or held), turned about, the combat picture
FEET = 6  # the rows of a figure that are its feet
LEAN, ROWS = 1.05, 64  # a shade as DSCLOG's SHADOW_OF lays it: every other row, and this far right for each row up
WAITS = (31, 38, 45, 52)  # how long one stands before an arm goes up: people side by side don't keep time
UP, DOWN = 9, 4  # how long it stays up, twice, and is down between


def check(actor):
    """The facing and whether an ONLOOKER cheers, from its place in the layout."""
    look = actor["onlooker"]
    if not isinstance(look, dict) or look.keys() - {"facing", "cheers"} or look.get("facing") not in SLOTS or \
            type(look.get("cheers", False)) is not bool:
        raise ValueError("An onlooker needs a facing (north, east, south or west), and may have cheers")
    return look["facing"], look.get("cheers", False)


def steps(script, slot):
    """[(frame, flags, x, y)] of one of SCRIPT's slots, up to the step that ends it."""
    out, at = [], 72 + 8 * struct.unpack_from("<H", script, slot * 2)[0]
    while at + 8 <= len(script):
        frame, _, flags, _, _, x, y, _ = struct.unpack_from("<BBBbbbbB", script, at)
        out.append((frame, flags, x, y))
        if flags & LAST:
            return out
        at += 8
    raise ValueError("The onlooker's animation has no end")


def figure(objects, picture, step):
    """{(across, down from where it stands): colour} for one STEP of a creature's PICTURE."""
    frame, flags, x, y = step
    width, _, rows = art.decode_frame(objects["BMP ", picture + bool(flags & FIGHTING)], frame)
    if flags & MIRROR:  # (the game turns the anchor about with the picture)
        rows, x = [row[::-1] for row in rows], width - x
    return {(i - x, j - y): colour for j, row in enumerate(rows) for i, colour in enumerate(row) if colour is not None}


def planted(pixels, stand):
    """A pose's PIXELS moved to have their feet where those of STAND are. The townsfolk share one script, and its places
    for a blow don't fit every picture."""
    def feet(figure):
        low = max(y for _, y in figure)
        across = [x for x, y in figure if y > low - FEET]
        return (min(across) + max(across)) // 2, low
    dx, dy = (a - b for a, b in zip(feet(stand), feet(pixels)))
    return {(x + dx, y + dy): colour for (x, y), colour in pixels.items()}


def shade(pixels, at, ground):
    """The shade of a figure's PIXELS standing AT a pixel of the map, laid toward the lower right. GROUND(x, y) is the
    darker colour of the floor there, or None where nothing falls (a fence)."""
    feet, out = max(y for _, y in pixels), {}
    for x, y in pixels:
        up = feet - y
        if up % 2 == 0 and up <= ROWS:
            spot = x + int(up * LEAN), feet + up // 2
            colour = ground(at[0] + spot[0], at[1] + spot[1])
            if colour is not None:
                out[spot] = colour
    return out


def floor(region, stock, area, source, palette):
    """GROUND for shade: this map's tiles, darkened as its walls' shade is."""
    dark = areashadows.table(stock, {}, source, palette)
    tiles, squares, shut = {}, region[stock.ground, area], region["GMAP", area]

    def ground(x, y):
        if not (0 <= x < areas.COLS * areas.SQ and 0 <= y < areas.ROWS * areas.SQ):
            return None
        at = areas.square(x // areas.SQ, y // areas.SQ)
        if shut[at] & 0x40:
            return None
        tile = squares[at]
        if tile not in tiles:
            tiles[tile] = areashadows.pixels(region["TILE", tile])
        return dark[tiles[tile][y % areas.SQ][x % areas.SQ]]
    return ground


def empty_handed(objects, original):
    """(objects, picture, script) of the creature ORIGINAL as the game draws it, not as the Loader arms it (npcgear.py),
    and without the blade the game itself draws in a few hands."""
    picture, script = struct.unpack_from("<HH", npcgear.stock_figure(original, objects["OJFF", original]), 12)
    copy = npcgear.unarmed(objects, picture, lambda: 0)
    return (ChainMap(copy[0], objects), copy[1], copy[1]) if copy else (objects, picture, script)


def build(objects, original, facing, cheers, at, ground):
    """(BMP, SCMD, anchor) for the creature ORIGINAL standing AT a pixel of the map. The game sets a thing down in the
    middle of a square, so the anchor holds what AT is off it."""
    objects, picture, script = empty_handed(objects, original)
    script, slot = objects["SCMD", script], SLOTS[facing]
    poses = steps(script, slot + STAND)[-1:]
    if cheers:
        poses += [step for step in steps(script, slot + STRIKE) if step[1] & FIGHTING][:1]
    figures = [figure(objects, picture, step) for step in poses]
    figures = figures[:1] + [planted(pixels, figures[0]) for pixels in figures[1:]]
    figures = [{**shade(pixels, at, ground), **pixels} for pixels in figures]
    left, top = (min(p[i] for pixels in figures for p in pixels) for i in (0, 1))
    right, bottom = (max(p[i] for pixels in figures for p in pixels) for i in (0, 1))
    frames = [[[pixels.get((x, y)) for x in range(left, right + 1)] for y in range(top, bottom + 1)] for pixels in figures]
    anchor = -left - (at[0] % areas.SQ - areas.SQ // 2), -top - (at[1] % areas.SQ - areas.SQ // 2)
    stand = WAITS[(at[0] * 7 + at[1] * 3) % len(WAITS)]
    round_ = [(0, stand, 0), *([(1, UP, 0), (0, DOWN, 0), (1, UP, 0)] if len(frames) > 1 else []), (0, 0, 1)]
    return (sprites.encode_frames(frames),
            struct.pack("<36H", *[0] * 36) + b"".join(struct.pack("<BBBbbbbB", *step, 0, 0, *anchor, 0) for step in round_),
            anchor)
