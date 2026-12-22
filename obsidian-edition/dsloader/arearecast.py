"""One of the game's own cliff kits, borrowed in a layout's own colours and over its own grounds.

Shattered Lands builds the coasts and crags of an area from one set of rock faces (tiles) and rims (wall
pictures). They hold that area's plain ground too: brown earth above the cliff in area 5, mauve silt below it.
A layout can borrow the set and have its own ground there instead:

  "recast": {"5": {"kit": "cliffs", "ramp": [96, 97, ...],
                   "land": [[33, 166], [33, 167], [33, 175], [33, 176]],
                   "low": [{"art": "grey-isles/druid", "tile": 103}, ...]}}

In Wake of the Ravager the key is "-5", as the kit is the other game's. Wake has no wall pictures, so its rims are
scenery, listed by square: "rims": [[column, row, picture], ...].

"land" and "low" are the four tiles of a repeating ground, in reading order. "ramp" lists colours of the
layout's palette, dark to light, for the kit's rock. The kit (art/grey-isles/recast/NAME.json) holds no picture:
"rock" is the first and last of the source's rock colours, "low" the colours only its low ground has, and "land"
and "walls" are our own stencils, a bit for each pixel where the plain ground above the cliff shows.
"""
import json
import struct
from functools import lru_cache

from . import art, icons, isles

SIDE = 16
# A tile that shows this much ground is made for the square of the ground it stands on; the rest keep one.
OPEN = 48


@lru_cache(maxsize=8)
def kit(name):
    path = isles.ROOT / "recast" / f"{name}.json"
    if "/" in name or "\\" in name or not path.is_file():
        raise ValueError(f"Unknown cliff kit {name}")
    data = json.loads(path.read_text(encoding="ascii"))
    return {**data, "land": {int(n): stencil(rows) for n, rows in data["land"].items()},
            "walls": {int(n): stencil(rows) for n, rows in data["walls"].items()}}


def stencil(rows):
    """Four hex digits a row, the west pixel first."""
    return [[bool(int(rows[y:y+4], 16) >> (SIDE - 1 - x) & 1) for x in range(SIDE)] for y in range(0, len(rows), 4)]


class Recast:
    def __init__(self, stock, area, rule, palette, default):
        self.stock, self.area, self.kit = stock, area, kit(rule["kit"])
        if area != key(stock.game, rule["kit"]):
            raise ValueError(f"The {rule['kit']} kit isn't area {area}'s")
        self.owner = stock.other if area < 0 else stock
        ramp = rule["ramp"]
        if len(ramp) < 2 or not all(isinstance(c, int) and 0 < c < 256 for c in ramp):
            raise ValueError("A recast needs a ramp of the map's own colour numbers, dark to light")
        first, last = self.kit["rock"]
        self.colours = dict(default)
        for c in range(first, last + 1):
            self.colours[c] = ramp[(2 * (c - first) * (len(ramp) - 1) + last - first) // (2 * (last - first))]
        self.grounds = []
        for name in ("land", "low"):
            tiles = [stock.ground_tile(ref, palette) for ref in rule[name]]
            if len(tiles) != 4:
                raise ValueError(f"Give the four tiles of the {name} ground")
            self.grounds.append([art.decode_frame(chunk)[2] for chunk in tiles])
        self.low = set(self.kit["low"])
        self.source = {}

    def rows(self, tile):
        if tile not in self.source:
            self.source[tile] = art.decode_frame(self.owner.region(abs(self.area))["TILE", tile])[2]
        return self.source[tile]

    def ground(self, colour, on_land):
        """Which ground shows: 0 the land, 1 the low ground, None the rock."""
        return 1 if colour in self.low else 0 if on_land else None

    def phase(self, tile, x, y):
        land = self.kit["land"].get(tile)
        shown = sum(self.ground(c, land and land[r][k]) is not None
                    for r, row in enumerate(self.rows(tile)) for k, c in enumerate(row))
        return x % 2 + y % 2 * 2 if shown >= OPEN else 0

    def paint(self, rows, land, phase):
        out = []
        for y, row in enumerate(rows, -len(rows) % SIDE):  # a rim stands on the foot of its square
            line = []
            for x, colour in enumerate(row):
                show = None if colour is None else self.ground(colour, land and land[y - (-len(rows) % SIDE)][x])
                # A rim stands taller than a square: its ground runs on over the squares it covers.
                at = phase ^ (y // SIDE % 2 * 2)
                line.append(None if colour is None else self.colours[colour] if show is None
                            else self.grounds[show][at][y % SIDE][x])
            out.append(line)
        return icons.encode(out)

    def tile(self, tile, phase):
        return self.paint(self.rows(tile), self.kit["land"].get(tile), phase)

    def wall(self, picture, chunk):
        return self.paint(art.decode_frame(chunk)[2], self.kit["walls"].get(picture), 0)


def key(game, name):
    """The area a kit comes from, as this game's layouts number it: negative for the other game's."""
    return kit(name)["area"] * (1 if game == "sl" else -1)


def palette_of(stock, layout):
    """The map's own colours, a layout's changes to them included."""
    palette = bytearray(stock.palette(layout["source"]))
    for i, *rgb in layout.get("palette", []) if stock.game == "wotr" else []:
        palette[3*i:3*i+3] = bytes(rgb)
    return bytes(palette)


def nearest(stock, area, palette):
    """{a colour of the kit's area: the nearest in this palette}."""
    if area < 0:
        return stock.mapping(palette, -area)
    from .areas import regional_colours
    return regional_colours(stock.palette(area), palette)


def load(stock, layout):
    """The layout's borrowed kits, by the area they come from."""
    rules = layout.get("recast", {})
    if not rules:
        return {}
    palette = palette_of(stock, layout)
    return {int(area): Recast(stock, int(area), rule, palette, nearest(stock, int(area), palette))
            for area, rule in rules.items()}


# Wake's own rims have this flag. Feet are drawn over them.
FLAT = 32


def rims(stock, layout, recasts, imports):
    """A Wake layout's rims as rows of its object table, their pictures added to IMPORTS."""
    listed = layout.get("rims", [])
    if not listed:
        return []
    if stock.game != "wotr" or not recasts:
        raise ValueError("Rims are for a Wake of the Ravager map with a cliff kit")
    (area, recast), = recasts.items()
    rows = []
    for x, y, picture in listed:
        chunk = stock.other.scripts["WALL", -area*100 + picture - 1]
        height = art.decode_frame(chunk)[1]
        if picture not in imports.rims:
            obj = imports.rims[picture] = imports.allocate()
            imports.chunks["BMP ", obj] = recast.wall(picture, chunk)
            imports.chunks["OJFF", obj] = struct.pack("<Hhh6xHH", 16, SIDE//2, height, obj, 0)
        rows.append((x*SIDE + SIDE//2, (y+1)*SIDE, 0, FLAT, imports.rims[picture]))
    return rows
