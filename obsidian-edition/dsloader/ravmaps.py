"""Wake of the Ravager's area maps (M) that never showed, made to fit their frame in the Loader's copy of
RESOURCE.GFF (RESOURC2.GFF: ravager.resources_fixed).

A region's map of view V is BMP 20100 + 25 x region + V. The game puts it in the middle of the stone frame's window
(FRAME), half of what is left over on each side; for a map larger than the window that is less than nothing, and the
halving (a shr at 89940h and 8994Ch of DSUN.EXE) makes a huge number of it: the map is drawn off the screen and the
window stays bare. So it was in the Cloud Tops, the forest's two largest views, the yuan-ti's tunnels, the lower mines
and others (the playtest's, 2026-12-27). Each such map is made smaller here, both ways by the same share. The party's
mark is placed by the picture's own size (89D3Eh), so it stays right. Shattered Lands draws its map another way.

The maps of the volcano's temple levels and of the Ringing Mountains (regions 61 and 62) are strewn with bright magenta
dots: they use colours 48 to 55, which those regions' palettes leave UNSET. The maps were drawn in the Volcano Core's
(region 63), the same but for these, dark reds there: each such dot gets the region's own colour nearest to that."""

import struct
from typing import Dict, List, Optional, Sequence, Tuple

from . import art, gff, sequelicons
from .files import find_file, opened

SKIP = "area_maps"
FRAME = (186, 139)  # the window's width and height
FIRST, VIEWS = 20100, 25
REGIONS = range(1, 0x60)
UNSET = (255, 0, 255)
CORE = 63
FIXED = range(32, 256)  # (the colours the game doesn't cycle)

Colours = Sequence[Tuple[int, int, int]]


def size(chunk: bytes) -> Tuple[int, int]:
    at, = struct.unpack_from("<I", chunk, 6)
    return struct.unpack_from("<HH", chunk, at)


def fitted(width: int, height: int) -> Tuple[int, int]:
    """The largest size of WIDTH x HEIGHT's shape in FRAME."""
    if width * FRAME[1] >= height * FRAME[0]:
        return FRAME[0], max(1, height * FRAME[0] // width)
    return max(1, width * FRAME[1] // height), FRAME[1]


def smaller(rows: List[List[Optional[int]]], wide: int, high: int, colours: Colours) -> List[List[Optional[int]]]:
    """ROWS at WIDE x HIGH: each dot the mean of what it covers, in the nearest of the picture's own colours
    (clear where most of what it covers is)."""
    height, width = len(rows), len(rows[0])
    own = sorted({p for row in rows for p in row if p})

    def spans(old: int, new: int) -> List[List[Tuple[int, int]]]:  # (each new dot's old ones, with their shares)
        return [[(o, min((o + 1) * new, (n + 1) * old) - max(o * new, n * old))
                 for o in range(n * old // new, -(-(n + 1) * old // new))] for n in range(new)]
    across, down = spans(width, wide), spans(height, high)
    near: Dict[Tuple[int, int, int], int] = {}

    def dot(cols, lines) -> Optional[int]:
        shares: Dict[Optional[int], int] = {}
        for y, tall in lines:
            for x, broad in cols:
                shares[rows[y][x]] = shares.get(rows[y][x], 0) + tall * broad
        clear = shares.pop(None, 0)
        weight = sum(shares.values())
        if clear > weight or not weight:
            return None
        if len(shares) == 1:
            return next(iter(shares))
        mean = tuple(sum(colours[p][c] * w for p, w in shares.items()) // weight for c in range(3))
        if mean not in near:
            near[mean] = min(own, key=lambda p: sum((a - b) ** 2 for a, b in zip(colours[p], mean)))
        return near[mean]
    return [[dot(cols, lines) for cols in across] for lines in down]


def recoloured(rows: List[List[Optional[int]]], colours: Colours, core: Colours) -> List[List[Optional[int]]]:
    """ROWS with the dots in colours UNSET in COLOURS, the region's, in those nearest to CORE's of the same number."""
    own = [i for i in FIXED if tuple(colours[i]) != UNSET]
    to = {p: min(own, key=lambda i: sum((a - b) ** 2 for a, b in zip(colours[i], core[p])))
          for p in {p for row in rows for p in row if p in FIXED and tuple(colours[p]) == UNSET}}
    return [[to.get(p, p) for p in row] for row in rows]


def chunks(resource: gff.Chunks, game_dir: Optional[str]) -> gff.Chunks:
    """The maps of RESOURCE.GFF's chunks (RESOURCE) too large for FRAME, fitted to it, or with dots in UNSET colours,
    in the colours of their regions' files in GAME_DIR."""
    out: gff.Chunks = {}
    core = _colours(game_dir, CORE)
    for (kind, number), chunk in resource.items():
        region, view = divmod(number - FIRST, VIEWS)
        if kind != "BMP " or region not in REGIONS:
            continue
        colours = _colours(game_dir, region)
        if not colours:
            continue
        drawn = rows = sequelicons.decode(chunk)
        width, height = size(chunk)
        if width > FRAME[0] or height > FRAME[1]:
            rows = smaller(rows, *fitted(width, height), colours)
        if core:
            rows = recoloured(rows, colours, core)
        if rows != drawn:
            out[(kind, number)] = art.plnr_frames([rows])
    return out


def _colours(game_dir: Optional[str], region: int) -> Optional[Colours]:
    source = game_dir and find_file(game_dir, f"RGN{region:03X}.GFF")
    if not source:
        return None
    with opened(source) as f:
        palettes = [data for (kind, _), data in gff.read_gff(f.read()).items() if kind == "PAL "]
    return art.palette_colours(palettes[0]) if palettes else None
