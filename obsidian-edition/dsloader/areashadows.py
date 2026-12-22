"""Static floor shadows. A mask has one bit per pixel of a 16 x 16 tile.

The layout stores choices, never pictures. Wake's helper already draws the
wall pass, so subtract its coverage when making new tiles for that game.
"""
from collections import ChainMap, Counter
from functools import lru_cache
import struct

from . import art, dataitems, icons, islesart, ravshine, wotrart
from .areas import COLS, ROWS, SQ, square

FULL = (1 << (SQ*SQ)) - 1
WEST = sum(((1 << (y+1)) - 1) << (y*SQ) for y in range(SQ))
NORTH = FULL ^ WEST
PAINT = {"full": FULL, "west": WEST, "north": NORTH, "erase": 0}


# Shattered Lands shades a colour to the palette's nearest to 60% of it plus 40% of a dark tint. The
# tints (0 to 63 a channel) are fitted to the game's own shaded tiles, by the source map whose palette it is.
# Other palettes have no shaded ground in the game to go by, and take an even darkening unless the layout
# gives a tint.
TINTS = {**dict.fromkeys((1, 2, 3, 4, 5), (14, 4, 1)),
         **dict.fromkeys((9, 10, 11, 18, 19, 20, 26, 36), (27, 14, 20)),
         14: (14, 23, 5), 28: (14, 13, 3), 29: (14, 13, 3), 30: (10, 9, 7),
         41: (17, 6, 5), 42: (18, 8, 1), 43: (12, 10, 4)}


@lru_cache(maxsize=16)
def darker(game, palette, tint=None):
    """The shade of every palette colour (0 to 63 a channel). Wake's is DSCLOG2 WS_BUILD's."""
    wake = game == "wotr"
    colours = [tuple(palette[i:i+3]) for i in range(0, 768, 3)]
    stable = range(32, 256) if wake else range(24, 240)
    keep = ravshine.CYCLED if wake else {p for run, _ in ravshine.SL_RUNS for p in run}
    gain = (189, 189, 189) if wake else (189, 185, 196)
    table = bytearray(range(256))
    for i, rgb in enumerate(colours):
        if i in keep or i == 0:
            continue
        if tint:
            r, g, b = (c*.6 + t*.4 for c, t in zip(rgb, tint))
        else:
            r, g, b = ((c*k) >> 8 for c, k in zip(rgb, gain))
        limit = sum(rgb)*9//10 if tint else sum(rgb)*7//8
        best = float("inf")
        for j in stable:
            u, v, w = colours[j]
            if u+v+w >= limit:
                continue
            x, y, z = u-r, v-g, w-b
            distance = x*x + y*y + z*z
            if not tint:
                distance += 4*((x-y)**2 + (y-z)**2)
            if distance < best:
                best, table[i] = distance, j
    return bytes(table)


# A Shattered Lands wall's foot is where its picture meets the ground, which isn't always the edge of
# its square. The tunnel's rock stands on a rim of dirt that fills part of the squares round it: tiles
# 63 to 76 count the corners it covers (1 top left, 2 top right, 4 bottom left, 8 bottom right).
RIM = islesart.DONORS["tunnel"], 62
# Floor of these sets blocked for something standing on it. No wall, so no wall's shade.
FLOOR = {30: {51, 52}, RIM[0]: {*range(21, 49), *range(77, 125)}}
REACH = {30: 24}  # The game's tunnels shade 24 pixels east. Everywhere else a wall shades 16.


def bits(inside):
    return sum(1 << (y*SQ+x) for y in range(SQ) for x in range(SQ) if inside(x, y))


@lru_cache(maxsize=None)
def rim(corners):
    """The part of a square inside a rim that covers these corners."""
    half = SQ//2
    held = [n for n in range(4) if corners >> n & 1]

    def near(n, reach):
        return bits(lambda x, y: (SQ-1-x if n & 1 else x) + (SQ-1-y if n & 2 else y) < reach)

    if len(held) == 3:
        gap, = {0, 1, 2, 3} - set(held)
        return FULL ^ near(gap, half-1)  # The slant carries on into the next square's lone corner.
    sides = {3: lambda x, y: y < half, 12: lambda x, y: y >= half,
             5: lambda x, y: x < half, 10: lambda x, y: x >= half}
    if corners in sides:
        return bits(sides[corners])
    return FULL if len(held) == 4 else sum(near(n, half) for n in held)


@lru_cache(maxsize=None)
def cast(foot, reach):
    """Where one square's foot throws its shade, by squares east and south of it."""
    result = {}
    for i in range(SQ*SQ):
        if not foot >> i & 1:
            continue
        y, x = divmod(i, SQ)
        for step in range(1, reach+1):
            down = max(0, step-reach+SQ)
            for south in (max(0, down-1), down):
                where = (x+step)//SQ, (y+south)//SQ
                bit = 1 << ((y+south)%SQ*SQ + (x+step)%SQ)
                result[where] = result.get(where, 0) | bit
    return tuple(result.items())


def feet(grid, sources):
    """The ground each square's wall stands on, as a mask."""
    result = {}
    for i, value in enumerate(grid):
        art, tile = sources.get(i, (None, None))
        if art == RIM[0] and RIM[1] < tile < RIM[1]+15:
            result[i] = rim(tile-RIM[1])
        elif value >= 192 and tile not in FLOOR.get(art, ()):
            result[i] = FULL
    return result


def walls(grid, wake=False, sources=None, reach=SQ):
    """Sweep southeast from the walls' feet. Match WALL_PASS on Wake's padded walls.

    The far end of a Shattered Lands wall is its height, not its foot, so
    that square casts nothing when the wall carries on below it.
    """
    foot = feet(grid, sources or {})
    result, slope = {}, {}
    for i, shape in foot.items():
        if not wake and shape == FULL and foot.get(i+COLS) == FULL and i-COLS not in foot:
            continue
        for (east, south), mask in cast(shape, reach):
            if wake and not east and not south:
                continue  # The helper never counts a wall's own square.
            j = i + south*COLS + east
            if i % COLS + east < COLS and j < len(grid):
                result[j] = result.get(j, 0) | mask
                if shape == FULL:
                    slope[j] = slope.get(j, 0) | mask
    if wake:
        return {i: mask for i, mask in result.items() if grid[i] < 192 or mask == FULL}
    # Rock shades its own rim as well as the ground past it.
    result = {i: mask & ~foot.get(i, 0) | slope.get(i, 0) for i, mask in result.items() if foot.get(i) != FULL}
    # Leave out slivers and close pinholes. Each pattern needs a tile number.
    return {i: FULL if mask.bit_count() > 247 else mask for i, mask in result.items() if mask.bit_count() > 19}


def pixels(chunk):
    """Read either game's first frame without the editor's Pillow dependency."""
    offset, = struct.unpack_from("<I", chunk, 6)
    tag = chunk[offset+4:offset+9]
    if tag == wotrart.PLNR:
        return [[p or None for p in row] for row in wotrart.decode_plnr(chunk)]
    if tag == art.PLANAR:
        return art.decode_packed(chunk)[2]
    return art.decode_frame(chunk)[2]


def project(masks, entry, files):
    """Lay a static silhouette away from the light, starting at its feet."""
    x, y, lift, flags, obj = entry
    obj = abs(obj)
    rd = files.get(("RDFF", obj))
    if rd and dataitems.HEADER.unpack_from(rd)[2] in (1, 2, 5):  # (5: 58 of Wake's people)
        raise ValueError("Choose fixed scenery. Items and creatures can move.")
    left, top, bmp = struct.unpack_from("<hh6xH", files["OJFF", obj], 2)
    frame = pixels(files["BMP ", bmp])
    for row, line in enumerate(frame):
        height = max(0, top + lift - row)
        v = y + height//3
        if v >= ROWS*SQ:
            continue
        start = x - left + height//2
        for col, pixel in enumerate(reversed(line) if flags & 128 else line):
            u = start + col
            if pixel is not None and 0 <= u < COLS*SQ:
                i = (v//SQ)*COLS + u//SQ
                masks[i] = masks.get(i, 0) | (1 << (v%SQ*SQ + u%SQ))


def coverage(settings, grid, entries, imports, sources=None, reach=SQ):
    if not isinstance(settings, dict) or settings.keys() - {"walls", "scenery", "paint", "tint"}:
        raise ValueError("Expected walls, scenery or paint in shadows")
    wake = imports.stock.game == "wotr"
    if type(settings.get("walls", False)) is not bool:
        raise ValueError("The walls setting must be true or false")
    masks = walls(grid, sources=sources, reach=reach) if settings.get("walls") and not wake else {}
    if settings.get("scenery"):
        files = ChainMap(imports.chunks, imports.objects or imports.stock.objects)
        placed = {(x, y, abs(n)): (x, y, h, f, n) for x, y, h, f, n in entries}
        for x, y, obj in settings["scenery"]:
            entry = placed.get((x, y, imports.fountains.get(obj, obj)))
            if not entry:
                raise ValueError(f"No scenery for the shadow at pixel {x}, {y}")
            project(masks, entry, files)
    for x, y, kind in settings.get("paint", []):
        if kind not in PAINT:
            raise ValueError(f"Unknown shadow brush {kind}")
        masks[square(x, y)] = PAINT[kind]
    if wake:
        for i, native in walls(grid, wake=True).items():
            if i in masks:
                masks[i] &= ~native
    return masks


def fit_variations(ground, masks, primary):
    """Reuse a design's first picture only where it has the same shading."""
    if not primary:
        return ground
    surfaces = {(tile, masks.get(i, 0)) for i, tile in enumerate(ground) if tile}
    excess = len(surfaces) - 255
    if excess <= 0:
        return ground
    # Retire the shaded alternates first. Never substitute another design
    # or drop a shadow to save space.
    shared = [(tile, mask) for tile, mask in surfaces
              if tile in primary and (primary[tile], mask) in surfaces]
    retire = set(sorted(shared, reverse=True, key=lambda pair: (bool(pair[1]), pair))[:excess])
    return bytes(primary[t] if (t, masks.get(i, 0)) in retire else t
                 for i, t in enumerate(ground))


def fit_masks(ground, masks):
    """On a full map, give the least noticed pattern its tile's nearest one.

    Never drop a shadow, or move its edge by more than a quarter of a square.
    """
    count = Counter((tile, masks.get(i, 0)) for i, tile in enumerate(ground) if tile)
    kinds = {}
    for tile, mask in count:
        kinds.setdefault(tile, set()).add(mask)
    drawn = {pair: [pair[1]] for pair in count}  # The masks each one stands for so far.
    while len(count) > 255:
        costs = [((mask ^ other).bit_count()*count[tile, mask], tile, mask, other)
                 for tile, mask in count if mask for other in kinds[tile] if other and other != mask
                 and all((first ^ other).bit_count() <= SQ*SQ//4 for first in drawn[tile, mask])]
        if not costs:
            break
        _, tile, mask, other = min(costs)
        count[tile, other] += count.pop((tile, mask))
        kinds[tile].remove(mask)
        drawn[tile, other] += drawn.pop((tile, mask))
    moved = {(tile, first): mask for (tile, mask), firsts in drawn.items() for first in firsts}
    return {i: moved.get((ground[i], mask), mask) for i, mask in masks.items()}


def table(stock, settings, src, palette):
    """What each palette colour turns into in a map's shade, by the layout's "shadows"."""
    tint = settings.get("tint", None if stock.game == "wotr" else TINTS.get(src))
    if tint and (stock.game == "wotr" or len(tint) != 3 or any(type(v) is not int or not 0 <= v <= 63 for v in tint)):
        raise ValueError("A shadow tint is three numbers from 0 to 63, for Shattered Lands")
    return darker(stock.game, bytes(palette), tint and tuple(tint))


def apply(settings, region, src, palette, entries, imports, primary=None, sources=None):
    masks = coverage(settings, region["GMAP", src], entries, imports, sources, REACH.get(src, SQ))
    stock = imports.stock
    key = stock.ground, src
    original = fit_variations(region[key], masks, primary)
    imports.lit_ground = original
    masks = fit_masks(original, masks)
    ground = bytearray(original)
    dark = table(stock, settings, src, palette)
    # If a surface is entirely in shadow its original number can be reused.
    # Keep the lit sources for later masks, sampling and the preview toggle.
    imports.lit_tiles = {k: v for k, v in region.items() if k[0] == "TILE"}
    used = {n for i, n in enumerate(ground) if not masks.get(i)}
    available = iter(i for i in range(1, 256) if i not in used)
    variants = {}
    numbers = {}
    for i, mask in sorted(masks.items()):
        tile = original[i]
        if not mask or not tile:
            continue
        pair = tile, mask
        if pair not in variants:
            rows = pixels(imports.lit_tiles["TILE", tile])
            if len(rows) != SQ or any(len(row) != SQ for row in rows):
                raise ValueError(f"Cannot shade tile {tile}. Expected 16 by 16 pixels.")
            shaded = [[dark[p] if p is not None and mask >> (y*SQ+x) & 1 else p
                       for x, p in enumerate(row)] for y, row in enumerate(rows)]
            chunk = icons.encode(shaded)
            if chunk not in numbers:
                n = next(available, None)
                if n is None:
                    raise ValueError("No tile numbers left for shadows. Shade fewer surfaces or use fewer ground tiles.")
                numbers[chunk] = n
                region["TILE", n] = chunk
            variants[pair] = numbers[chunk]
        ground[i] = variants[pair]
    region[key] = bytes(ground)
    imports.shadow_tiles = len(numbers)
