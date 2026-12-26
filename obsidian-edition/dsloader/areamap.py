"""The overhead map's picture for a built Shattered Lands area.

M draws picture 20120 + the area number from RESOURCE.GFF. Only the 32
shipped areas have one, so in a free slot the window stays empty and the
pointer an hourglass. This draws one from the built region the way the
stock maps look: a flat ground colour, a flat colour for blocked squares,
a dark edge where the two meet, and the darkest colour where no tile is.
"""
import collections
from typing import Dict, List, Optional, Tuple

from . import art

FIRST = 20120  # BMP FIRST + area: the overhead map (RESOURCE.GFF)
WIDTH, HEIGHT = 186, 139  # every stock map's size
COLUMNS, ROWS = 128, 98  # the area's squares (RMAP and GMAP)
BLOCKED = 0x40  # GMAP: a square nobody walks into


def picture_number(area: int) -> int:
    return FIRST + area


def _tiles(region) -> Dict[int, Optional[List[List[Optional[int]]]]]:
    return {i: art.decode_frame(data, 0)[2] for (kind, i), data in region.items() if kind == "TILE" and i}


def rows(region, area: int, palette: bytes) -> List[List[int]]:
    """The map's pixels as palette numbers."""
    ground, grid = region["RMAP", area], region["GMAP", area]
    tiles = _tiles(region)
    kinds = [[0] * COLUMNS for _ in range(ROWS)]
    laid: Dict[int, collections.Counter] = {1: collections.Counter(), 2: collections.Counter()}  # squares of each tile
    for y in range(ROWS):
        for x in range(COLUMNS):
            tile = tiles.get(ground[y * COLUMNS + x])
            if tile is None:
                continue
            kind = 2 if grid[y * COLUMNS + x] & BLOCKED else 1
            kinds[y][x] = kind
            laid[kind][ground[y * COLUMNS + x]] += 1
    votes: Dict[int, collections.Counter] = {1: collections.Counter(), 2: collections.Counter()}
    for kind, counts in laid.items():
        for i, squares in counts.items():
            for colour, pixels in collections.Counter(p for row in tiles[i] for p in row if p).items():
                votes[kind][colour] += squares * pixels
    colours = art.palette_colours(palette)
    dark = min(range(1, 256), key=lambda i: sum(colours[i]))
    paint = {0: dark}
    for kind in (1, 2):
        paint[kind] = votes[kind].most_common(1)[0][0] if votes[kind] else dark
    cells = [[kinds[y * ROWS // HEIGHT][x * COLUMNS // WIDTH] for x in range(WIDTH)] for y in range(HEIGHT)]
    out = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            kind = cells[y][x]
            edge = kind != 1 and any(0 <= y + dy < HEIGHT and 0 <= x + dx < WIDTH and cells[y + dy][x + dx] == 1
                                     for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)))
            row.append(dark if edge else paint[kind])
        out.append(row)
    return out


def overview(region, area: int, palette: bytes) -> bytes:
    """The picture chunk (BMP picture_number(area)) for REGION's area AREA."""
    from .sprites import encode_frames
    return encode_frames([rows(region, area, palette)])


def needed(resources, area: int) -> bool:
    """True when the game has no overhead map for AREA."""
    return ("BMP ", picture_number(area)) not in resources
