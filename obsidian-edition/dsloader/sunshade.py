"""What Dark Sun Recompiled needs to let shadows follow the clock (its runtime/wide_sun.h): SUNSHADE.DAT (the
sequel's SUNSHAD2.DAT), written anew at each start beside the Loader's copies, and the hour, in a record the program reads (record).

For each map under the open sky the file says which squares the sky is over, which ground the walls stand on and how
tall they are, and which of the map's colors are the shade its artists painted beside them, and of which color; for all
maps, which pictures cast a shadow. The program takes the painted shade off and casts the hour's. DOSBox reads none of this."""
import json
import os
import struct
from collections import Counter
from typing import Dict, FrozenSet, Iterable, Optional, Tuple

from . import files, game, gff, stealth

FILES = {"sl": "SUNSHADE.DAT", "wotr": "SUNSHAD2.DAT"}
MAGIC = b"SUNSHD1\0"
COLS, ROWS, SQ = stealth.MAP_WIDTH, stealth.MAP_HEIGHT, 16
STANDS, BULKY, PALES = 1, 2, 3  # a thing on one foot (a tree, a pillar), one as deep as it is wide (a tent, a boulder), a fence up the screen
FACE, SIDE = 1, 2  # a wall seen from the front, or one that runs up the screen
ANYWHERE, WITHIN, SQUARE = 1, 2, 3  # where a color is shade: wherever it is, only where the walls shade the ground at 15:00, or there and in squares full of it


def span(*parts) -> FrozenSet[int]:
    """The numbers named one by one, or as (first, last)."""
    return frozenset(n for part in parts for n in (range(part[0], part[1] + 1) if isinstance(part, tuple) else (part,)))


# The pictures (BMP) that cast a shadow, by game. Left out: what lies flat (rugs, pools, corpses), what hangs on a wall, cliffs, the wagons
# and Shattered Lands' own shadows (SHADES).
SL_STANDS = span(12, 15, 23, 42, 116, 205, 238, (241, 245), (248, 254), 332, 336, (340, 342), 353, 356, 451, 466, (468, 470), 496, 497, 915,
                 933, 937, 959, (963, 968), 979, 983, 990, 1001, 1025, 1061, 1076, 1414, 1441, 1442, 1452, 1463, 1500, 1514, (1516, 1518), 1520,
                 1529, 1533, 1535, 1833, (1872, 1876))
SL_BULKY = span(13, 25, 26, 36, 45, 50, 52, 117, 174, 215, 219, 224, 235, 236, 256, 257, 262, 264, 278, 333, 334, 367, 373, 386, 396, 455,
                457, 607, 618, 625, 626, 629, 634, 647, 672, 674, 1074, 1416, 1418, 1419, 1422, 1444, 1446, 1450, 1454, 1457, 1458, (1465, 1467),
                1382, 1389, 1390, 1393, 1534, 1864, (1878, 1880), 1895, 1897, 1902, 2418)
SL_PALES = span(1865, 1869, 1871)
WOTR_STANDS = span(149, 150, (219, 227), 234, 235, 450, 612, 614, 616, (2372, 2374), 2745, 2746, 2750, 2751, 2753, 2754, 2757, 2898)
WOTR_BULKY = span(455, 532, 533, 563, 564, 623, 916, (2348, 2350), 2353, (2355, 2358), (2363, 2367), 2609, (2935, 2937), (2939, 2947), (2949, 2959),
                  (3193, 3202), (3554, 3559))
# Pictures the Loader's items took the numbers of, and where its copy of the games' files has them now (kalzith.MOVED_ICONS, tome.BOOKS).
MOVED = {1441: 2441, 1442: 2442, 1444: 2444, 1445: 2445, 1446: 2552, 1447: 2766}
CASTS = {"sl": {**dict.fromkeys(SL_STANDS, STANDS), **dict.fromkeys(SL_BULKY, BULKY), **dict.fromkeys(SL_PALES, PALES)},
         "wotr": {**dict.fromkeys(WOTR_STANDS, STANDS), **dict.fromkeys(WOTR_BULKY, BULKY)}}
CASTS["sl"] = {MOVED.get(picture, picture): how for picture, how in CASTS["sl"].items()}

# Shade its artists drew into Shattered Lands' pictures, or as a picture of its own, by the numbers of the ground it has: (pictures, numbers).
# The program takes these dots out and shows the ground. The sequel's pictures have none. (The pale tree's, 1452, stays: its crown has the same.)
SHADES = (
    (span(11, 115), span((88, 97))),
    (span((241, 245), (248, 254)), span((88, 97))),
    (span(332, 333, 334, 336, (340, 342)), span((97, 101))),
    (span(337, 451, 455, 457, (466, 470), 960, 991), span((96, 108))),
    (span(915, 933, 937, 1382, 1389, 1390, 1393, 1414, 1416, 1418, 1422), span((80, 84))),
    (span(916, 934, 1405, 1415), span((80, 85), 207)),
    (span((962, 969), 979, (982, 985), 1001, 1025, 1061, 1076), span((88, 106), 194, 233)),
    (span(959), span((97, 107))),
    (span(452, 1439, 1441, 1442, (1444, 1447), 1450, 1454, 1455, 1457, 1458), span((96, 108))),
    (span(1463, (1465, 1467)), span((102, 108))),
    (span((1514, 1520), 1533, 1535), span((80, 92), 138)),
    (span(1861, 1864, 1865, 1869, (1871, 1874), 1876, (1878, 1880), 1895, 1897, 1900, 1902), span((103, 107), 130, 131)),
    (span(1875), span((103, 107), 130, 131, 144)),
)

# The sequel's walls are pictures: the objects of its maps under the sky (playtest/wallshade.py works its helper's shade out from them).
WALL_FACES = {0x01: span((9161, 9164), 9189, (9194, 9197), 9199, (9202, 9207)),
              0x32: span(1088, 1908, (2485, 2486), 2951, 2954, 2973, (9223, 9230), (9232, 9236), 9256, (9283, 9285), 9290, (9300, 9302),
                         (9312, 9315), (9325, 9329), (9334, 9335), (9338, 9339), (9343, 9344), 9346, 9364, 9377, 9401, (9413, 9414),
                         (9418, 9419), (9430, 9431), 9443, (9448, 9449))}
WALL_SIDES = {0x01: span(9153, 9155, 9158, 9167, 9179, 9187, 9193, 9201),
              0x32: span((9220, 9222), 9231, (9237, 9241), 9248, 9249, 9257, 9258, 9261, 9262, 9264, 9265, 9267, 9269, 9275, 9277, 9278,
                         9294, 9298, 9303, 9304, 9311, 9317, 9318, 9322, 9330, 9337, 9355, 9359, 9361, (9365, 9368), 9374, 9383, 9392, 9405,
                         9408, (9415, 9417), 9420, 9423, 9425, (9427, 9429), 9432, 9434, 9436, 9438, 9439, (9445, 9447))}

# Shattered Lands' maps under the sky with walls that shade the ground: {a color of the shade: (the ground's own color, where)}. The other
# maps' solid squares are things, wagons or cliffs, and 0Fh's rock has no shade to go by.
LIFTS: Dict[int, Dict[int, Tuple[int, int]]] = {
    0x03: {92: (95, WITHIN), 93: (96, WITHIN), 94: (97, WITHIN), 95: (98, WITHIN), 128: (93, WITHIN), 58: (118, WITHIN), 206: (121, WITHIN)},
    0x0B: {89: (105, WITHIN), 90: (106, WITHIN), 91: (107, WITHIN), 105: (108, WITHIN), 92: (109, WITHIN), 93: (111, WITHIN),
           86: (196, WITHIN), 58: (131, WITHIN), 130: (145, WITHIN)},
    0x0D: {168: (170, WITHIN), 169: (171, WITHIN), 49: (50, WITHIN), 55: (56, WITHIN)},
    0x1D: {96: (97, WITHIN), 97: (98, WITHIN), 207: (99, WITHIN), 99: (101, WITHIN), 100: (101, WITHIN), 205: (102, WITHIN),
           101: (104, WITHIN), 102: (105, WITHIN)},
    0x1F: {209: (58, WITHIN), 58: (59, WITHIN), 194: (60, WITHIN), 206: (61, WITHIN)},
    0x29: {97: (101, WITHIN), 98: (102, WITHIN), 99: (103, WITHIN), 100: (105, WITHIN)},
    0x2A: {130: (106, SQUARE), 103: (107, SQUARE), 104: (108, SQUARE), 105: (109, SQUARE), 88: (91, WITHIN), 81: (83, WITHIN)},
}
# Squares its map of ways shuts that no wall stands on: the edge of the void, by its ground pictures.
NO_WALL = {0x0D: {1, 3, 5, 7, 12, 15, 17, 32, 141, 142, 143}}
# Maps where a shut square of plain, lit floor has a thing on it (a rock, the arena's bones, furniture) and no wall; but for these squares, a wall's picture.
THINGS_SHUT = {0x0B: (), 0x1F: (), 0x29: tuple(y * COLS + x for y in range(50, 54) for x in (6, 7)), 0x2A: ()}
# Squares more of the same, whose floor is shaded: the ends of the arena's bone fences, beside its gallery.
THINGS_ALSO = {0x2A: tuple(11 * COLS + x for x in (20, 40, 41))}
# Squares a wall stands on that the map of ways has as something to be shot over: the foot of the arena's gallery, on both sides of its gate.
WALL_ALSO = {0x2A: tuple(10 * COLS + x for x in (*range(20, 29), *range(32, 41)))}
NO_MAP = 0xFF  # (a store of pictures in both games, not a place)

RECORD_AT, RECORD_SIZE, RECORD_MARK = 0xFFFE8, 8, b"SUN1"


def record(seconds: Optional[int]) -> bytes:
    """What the program is told of the hour, SECONDS on the game's clock (None: the light follows no clock): the mark, 1 + the
    minute of the day or 0, and the sum of it all."""
    out = RECORD_MARK + struct.pack("<Hx", 0 if seconds is None else 1 + (seconds + game.CLOCK_START) % game.DAY // 60)
    return out + bytes([sum(out) & 255])


def sky(region: int, tiles: bytes, outdoors: Iterable[int], indoor_tiles: Dict[int, FrozenSet[int]], buildings) -> Optional[bytearray]:
    """A byte a square of REGION, 1 under the open sky; None for a map with none."""
    if region in outdoors:
        out = bytearray(b"\1") * (COLS * ROWS)
    elif region in indoor_tiles:
        out = bytearray(t not in indoor_tiles[region] for t in tiles[:COLS * ROWS])
    else:
        return None
    for x0, y0, x1, y1 in buildings.get(region, ()):
        for y in range(y0, y1 + 1):
            out[y * COLS + x0:y * COLS + x1 + 1] = bytes(x1 - x0 + 1)
    return out


def _things(region: int, chunks) -> FrozenSet[int]:
    """The squares THINGS_SHUT speaks of: their tile lies on open ground more than twice as often, and is not shaded."""
    if region not in THINGS_SHUT:
        return frozenset()
    from . import areashadows
    ways, tiles = chunks["GMAP", region], chunks["RMAP", region]
    is_open, shut = (Counter(tile for way, tile in zip(ways, tiles) if (way < 192) == want) for want in (True, False))
    plain = {tile for tile in shut if is_open[tile] > 2 * shut[tile] and ("TILE", tile) in chunks
             and sum(dot in LIFTS[region] for row in areashadows.pixels(chunks["TILE", tile]) for dot in row) < .3 * SQ * SQ}
    also = THINGS_ALSO.get(region, ())
    return frozenset(i for i, (way, tile) in enumerate(zip(ways, tiles)) if way >= 192 and (tile in plain or i in also)) - {*THINGS_SHUT[region]}


def _shades() -> bytes:
    """SHADES as the end of the file has it, but for where it begins."""
    sets = [sum(1 << n for n in numbers).to_bytes(32, "little") for _, numbers in SHADES]
    pictures = sorted((MOVED.get(picture, picture), i) for i, (of, _) in enumerate(SHADES) for picture in of)
    return struct.pack("<H", len(sets)) + b"".join(sets) + struct.pack("<H", len(pictures)) + b"".join(struct.pack("<HB", *p) for p in pictures)


def _area(region: int, chunks, open_sky: bytearray) -> bytes:
    bits = bytes(sum(open_sky[i + k] << k for k in range(8)) for i in range(0, COLS * ROWS, 8))
    to, where, feet = bytearray(256), bytearray(256), b""
    if region in LIFTS:
        from . import areashadows
        for dark, (lit, how) in LIFTS[region].items():
            to[dark], where[dark] = lit, how
        height = 4 * SQ if region in areashadows.TALL else 2 * SQ
        shut = NO_WALL.get(region, ())
        things = _things(region, chunks)
        ways = [0 if tile in shut or i in things else way for i, (way, tile) in enumerate(zip(chunks["GMAP", region], chunks["RMAP", region]))]
        for i in WALL_ALSO.get(region, ()):
            ways[i] = 192
        feet = b"".join(struct.pack("<HBx", i, height) + mask.to_bytes(32, "little")
                        for i, mask in areashadows.feet(ways, {}, region)[0].items())
        feet += b"".join(struct.pack("<HBx", i, 0) + bytes(32) for i in sorted(things))  # (no foot: else the program has the square for a wall's top, out of all shade)
    return bits + to + where + struct.pack("<H", len(feet) // 36) + feet


def _ours(kind: str, folder: str) -> Dict[int, bool]:
    """The maps the Loader made in FOLDER (areas.install's list): {number: under the open sky}."""
    try:
        with open(os.path.join(folder, kind + "-areas.json"), "rb") as f:
            made = json.load(f)
        return {int(n): row[0] == "open" for n, row in made.items() if row and row[0]} if isinstance(made, dict) else {}
    except (OSError, ValueError, TypeError, IndexError):
        return {}


def table(kind: str, regions: Dict[int, dict], outdoors, indoor_tiles, buildings, ours: Iterable[int] = ()) -> bytes:
    """The file for the game KIND ("sl", "wotr") with its maps REGIONS ({number: its file's chunks}) and OURS, the Loader's
    under the open sky: on those the things cast, and what the layout shades stays."""
    ground = "RMAP" if kind == "sl" else "MAP "
    areas = dict.fromkeys(ours, _area(NO_MAP, {}, bytearray(b"\1") * (COLS * ROWS)))
    for region, chunks in sorted(regions.items()):
        open_sky = sky(region, chunks[ground, region], outdoors, indoor_tiles, buildings)
        if open_sky and len(open_sky) == COLS * ROWS:
            areas[region] = _area(region, chunks, open_sky)
    walls = {} if kind == "sl" else {n: how for table_, how in ((WALL_FACES, FACE), (WALL_SIDES, SIDE)) for of in table_.values() for n in of}
    out = MAGIC + struct.pack("<3H", len(CASTS[kind]), len(walls), len(areas))
    out += b"".join(struct.pack("<HB", *pair) for pair in (*sorted(CASTS[kind].items()), *sorted(walls.items())))
    at = len(out) + 8 * len(areas)
    for region, part in sorted(areas.items()):
        out += struct.pack("<HxxI", region, at)
        at += len(part)
    out += b"".join(areas[region] for region in sorted(areas))
    return out + _shades() + b"BARE" + struct.pack("<I", len(out)) if kind == "sl" else out


def write(kind: str, game_dir: str, folder: str) -> None:
    """FILES' file written anew in FOLDER from the maps of the game in GAME_DIR. Without it the shadows are as they always were."""
    if kind == "sl":
        from . import nighttint
        outdoors, indoor, buildings, name = stealth.OUTDOORS | nighttint.OPEN_SKY, stealth.INDOOR_TILES, {}, "RGN%02X.GFF"
    else:
        from . import ravlog
        outdoors, indoor, buildings, name = ravlog.RAV_NIGHT_OUTDOORS, ravlog.RAV_NIGHT_INDOOR, ravlog.TYR_BUILDINGS, "RGN%03X.GFF"
    dest = os.path.join(folder, FILES[kind])
    ours, regions = _ours(kind, folder), {}
    try:
        for region in sorted({*outdoors, *indoor} - {NO_MAP, *ours}):
            path = files.find_file(game_dir, name % region)
            if path:
                with files.opened(path) as f:
                    regions[region] = gff.read_gff(f.read())
        gff.write_atomic(dest, table(kind, regions, outdoors, indoor, buildings, [n for n, is_open in ours.items() if is_open]))
    except (OSError, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
        files.without(e)
        try:
            os.remove(dest)
        except OSError:
            pass
