"""One of the game's own cliff kits, borrowed in a layout's own colours and over its own grounds.

Shattered Lands builds the coasts and crags of an area from one set of rock faces (tiles) and rims (wall
pictures). They hold that area's plain ground too: brown earth above the cliff in area 5, mauve silt below it.
A layout can borrow the set and have its own ground there instead:

  "recast": {"5": {"kit": "cliffs", "ramp": [96, 97, ...],
                   "land": [[33, 166], [33, 167], [33, 175], [33, 176]],
                   "low": [{"art": "grey-isles/druid", "tile": 103}, ...]}}

In Wake of the Ravager the key is "-5", as the kit is the other game's. Wake has no wall pictures, so its rims are
scenery, listed by square: "rims": [[column, row, picture], ...]. A fourth number names the area of another kit
than the cliffs: [40, 22, 3, 28].

"land" and "low" are the four tiles of a repeating ground, in reading order. "ramp" lists colours of the
layout's palette, dark to light, for the kit's rock. The kit (art/grey-isles/recast/NAME.json) holds no picture:
"rock" is the first and last of the source's rock colours, "low" the colours only its low ground has, and "land"
and "walls" are our own stencils, a bit for each pixel where the plain ground above the cliff shows. "edges" are wall
pictures we drew ourselves, by number from 101: a letter for each pixel, "a" the darkest rock, "." clear. 101 and 102
are the left and right half of a crown for the top of a cliff's end that stands in open ground.

Area 31's ruined brick walls are the kit "ruins". Its "rock" lists the brick's colours in steps from dark to light,
and its "shade" stencils show where the wall shades the ground: there "low" is the four tiles of shaded ground. Without "low" the
builder shades the land itself.

Area 28's dungeon is the kit "dungeon". Its floor is part of the set, lit and shaded, so it needs no "land" or "low":
a second ramp, "floor", colours it. areadungeon.py lays it.

Area 11's cut-away houses are the kit "houses". Its grounds are part of the set too, but walls and grounds share
colours, so "stone" tells them apart: the first and last column of each tile that show wall. The rest of the tile,
and every tile without an entry, is ground and takes "floor". With a "land" of its own the layout's ground shows
through the kit's stencils instead, and only paving and trodden earth take "floor" (areahouses.py lays it). A map made
from area 11 itself leaves "ramp" and "floor" out, and the brick keeps its colours.
"""
import json
import struct
from functools import lru_cache

from . import art, icons, isles

SIDE = 16
# A tile that shows this much ground is made for the square of the ground it stands on; the rest keep one.
# A layout short of tile numbers can ask for more in its own "open".
OPEN = 48


@lru_cache(maxsize=8)
def kit(name):
    path = isles.ROOT / "recast" / f"{name}.json"
    if "/" in name or "\\" in name or not path.is_file():
        raise ValueError(f"Unknown cliff kit {name}")
    data = json.loads(path.read_text(encoding="ascii"))
    return {**data, "land": {int(n): stencil(rows) for n, rows in data["land"].items()},
            "walls": {int(n): stencil(rows) for n, rows in data["walls"].items()},
            "shade": {int(n): stencil(rows) for n, rows in data.get("shade", {}).items()}}


def stencil(rows):
    """Four hex digits a row, the west pixel first."""
    return [[bool(int(rows[y:y+4], 16) >> (SIDE - 1 - x) & 1) for x in range(SIDE)] for y in range(0, len(rows), 4)]


class Recast:
    def __init__(self, stock, layout, area, palette, default):
        rule = layout["recast"][str(area)]
        self.stock, self.area, self.kit = stock, area, kit(rule["kit"])
        if area != key(stock.game, rule["kit"]):
            raise ValueError(f"The {rule['kit']} kit isn't area {area}'s")
        self.owner = stock.other if area < 0 else stock
        self.colours = dict(default)
        own = area == layout["source"]
        if not own or "ramp" in rule:
            self.ramp(self.colours, self.kit["rock"], rule["ramp"])
        self.stone = self.kit.get("stone")
        self.bare = dict(default) if self.stone else self.colours
        if "floor" in self.kit and (not own or "floor" in rule):
            self.ramp(self.bare, self.kit["floor"], rule.get("floor", []))
        self.grounds, self.plain = [], True
        self.stencils = "land" in rule or "floor" not in self.kit
        for name in ("land", "low") if self.stencils else ():
            if name == "low" and name not in rule and self.kit["shade"]:
                from . import areashadows
                dark = areashadows.table(stock, layout.get("shadows", {}), layout["source"], palette)
                self.grounds.append([[[dark[c] for c in row] for row in rows] for rows in self.grounds[0]])
                continue
            tiles = [stock.ground_tile(ref, palette) for ref in rule[name]]
            if len(tiles) != 4:
                raise ValueError(f"Give the four tiles of the {name} ground")
            self.grounds.append([art.decode_frame(chunk)[2] for chunk in tiles])
            self.plain &= len(set(tiles)) == 1
        self.low = set(self.kit["low"])
        self.open = rule.get("open", OPEN)
        if type(self.open) is not int or not OPEN <= self.open <= SIDE * SIDE:
            raise ValueError(f"A recast's \"open\" is a number of pixels, {OPEN} to {SIDE * SIDE}")
        self.source = {}

    @staticmethod
    def ramp(colours, steps, ramp):
        """In COLOURS, the kit's colours, given dark to light, take the layout's."""
        if len(ramp) < 2 or not all(isinstance(c, int) and 0 < c < 256 for c in ramp):
            raise ValueError("A recast needs a ramp of the map's own colour numbers, dark to light")
        if not isinstance(steps[0], list):
            steps = [[c] for c in range(steps[0], steps[1] + 1)]
        last = len(steps) - 1
        for i, step in enumerate(steps):
            colours.update(dict.fromkeys(step, ramp[(2 * i * (len(ramp) - 1) + last) // (2 * last)]))

    def redrawn(self):
        """The kit's tiles that show a ground of the layout's, on a map made from the kit's own area."""
        rock = {t for part in ("face", "foot") for rows in self.kit.get(part, {}).values() for pair in rows for t in pair}
        low = {t for t in rock if any(c in self.low for row in self.rows(t) for c in row)}
        return self.kit["land"].keys() | self.kit["shade"].keys() | low

    def rows(self, tile):
        if tile not in self.source:
            self.source[tile] = art.decode_frame(self.owner.region(abs(self.area))["TILE", tile])[2]
        return self.source[tile]

    def ground(self, colour, on_land, shaded):
        """Which ground shows: 0 the land, 1 the low or shaded ground, None the rock."""
        return 1 if shaded or colour in self.low else 0 if on_land else None

    def phase(self, tile, x, y):
        if self.plain or not self.stencils:  # one tile over and over: the same picture on every square
            return 0
        land, shade = self.kit["land"].get(tile), self.kit["shade"].get(tile)
        shown = sum(self.ground(c, land and land[r][k], shade and shade[r][k]) is not None
                    for r, row in enumerate(self.rows(tile)) for k, c in enumerate(row))
        return x % 2 + y % 2 * 2 if shown >= self.open else 0

    def paint(self, rows, land, phase, shade=None, stone=(0, SIDE)):
        out = []
        for y, row in enumerate(rows, -len(rows) % SIDE):  # a rim stands on the foot of its square
            line = []
            for x, colour in enumerate(row):
                r = y - (-len(rows) % SIDE)
                show = None if colour is None else self.ground(colour, land and land[r][x], shade and shade[r][x])
                # A rim stands taller than a square: its ground runs on over the squares it covers.
                at = phase ^ (y // SIDE % 2 * 2)
                line.append(None if colour is None else self.surface(x, stone)[colour] if show is None
                            else self.grounds[show][at][y % SIDE][x])
            out.append(line)
        return icons.encode(out)

    def surface(self, x, stone):
        """The colours for a column of a tile: the wall's, or the floor's beside it."""
        return self.colours if stone[0] <= x <= stone[1] else self.bare

    def tile(self, tile, phase):
        stone = self.stone.get(str(tile), (SIDE, SIDE)) if self.stone else (0, SIDE)
        land, shade = (self.kit["land"].get(tile), self.kit["shade"].get(tile)) if self.stencils else (None, None)
        return self.paint(self.rows(tile), land, phase, shade, stone)

    def wall(self, picture, chunk):
        return self.paint(art.decode_frame(chunk)[2], self.kit["walls"].get(picture), 0)


def wall_picture(stock, area, number):
    """An area's wall picture: 1 to 31 the game's own, from 101 on the crowns we drew for the cliff kit."""
    if number > 31:
        return edge(area, number)
    chunk = stock.scripts.get(("WALL", area*100 + number - 1)) if number > 0 else None
    if chunk is None:
        raise ValueError(f"Area {area} has no wall picture {number}")
    return chunk


def edge(area, number):
    """One of our own edges, in the colours of the kit's area. The game only ever ends this rock against a rim, so
    it has no picture for an end that stands in open ground: these cover the straight cut there."""
    cliffs = kit("cliffs")
    steps = cliffs["edges"].get(str(number)) if area == cliffs["area"] else None
    if not steps:
        raise ValueError(f"Area {area} has no wall picture {number}")
    first = cliffs["rock"][0]
    colours = [None if c == "." else first + ord(c) - ord("a") for c in steps]
    return icons.encode([colours[i:i+SIDE] for i in range(0, len(colours), SIDE)])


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
    return {int(area): Recast(stock, layout, int(area), palette, nearest(stock, int(area), palette))
            for area in rules}


# Wake's own rims have this flag. Feet are drawn over them. The tops of walls go without it, and hide whoever is behind.
FLAT = 32


def rims(stock, layout, recasts, imports):
    """A Wake layout's rims as rows of its object table, their pictures added to IMPORTS."""
    listed = layout.get("rims", [])
    if not listed:
        return []
    from .areas import number, square
    rows, cliffs = [], kit("cliffs")["area"]
    for x, y, picture, *owner in listed:
        square(x, y)
        area = -owner[0] if owner else -cliffs
        if stock.game != "wotr" or area not in recasts:
            raise ValueError('Rims are for a Wake of the Ravager map with their kit under "recast"')
        name = area, picture
        chunk = wall_picture(stock.other, -area, number(picture, 1, 255))
        height = art.decode_frame(chunk)[1]
        if name not in imports.rims:
            obj = imports.rims[name] = imports.allocate(f"rim {area} {picture}")
            imports.chunks["BMP ", obj] = recasts[area].wall(picture, chunk)
            imports.chunks["OJFF", obj] = struct.pack("<Hhh6xHH", 16, SIDE//2, height, obj, 0)
        rows.append((x*SIDE + SIDE//2, (y+1)*SIDE, 0, 0 if owner else FLAT, imports.rims[name]))
    return rows
