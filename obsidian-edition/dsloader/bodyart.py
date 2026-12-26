"""The dead Tohr-kreen champion's picture (champions.BODY): a Tohr-kreen fallen on its side.

Made from the game's own pictures, in the palette they share: the Tohr-kreen's (its object 292's
picture), a frame of it turned on its side, squashed to lie on the ground as the game's Dead Body
does (object 1101: about half as tall as it is long) and darkened, over the pool of blood from
under the Dead Body's own figure.

And what Draj's golem leaves (champions.RUBBLE): a heap of broken obsidian, drawn here (RUBBLE_ROWS)
in the golem's own colours, which no area's palette changes.

And a dead braxat's (champions.BRAXAT_BODY): our own figure's last frame, fallen, in duller colours over a
pool of blood drawn here, its club out of the picture (it is in the body, to be taken).
"""

import struct
from typing import List, Optional, Tuple

from . import art, spritegear

Rows = List[List[Optional[int]]]
TOHR_KREEN, DEAD_BODY = 292, 1101  # (the objects whose pictures are used)
FRAME = 8  # the Tohr-kreen's frame laid down (one standing side on, its legs spread)
SQUASH = 0.75  # the height it keeps, lying
DARKEN = 0.7  # (a dead thing's colours)
OJFF_PICTURE = 0x0C

# (black, four greys up to the glints, the pale blue the golem's stone shines with)
RUBBLE_COLOURS = {".": None, "#": 254, "k": 208, "d": 209, "g": 210, "G": 211, "l": 212, "L": 213, "w": 215, "b": 162}
RUBBLE_ROWS = (
    ".................##...................",
    "...............##Ld#..................",
    "..............#dwdgd##................",
    "..............#Lgggdgd#..#............",
    ".............#dggggddd#.#k##..........",
    "..........##.#dggg###k#.#lkk#.........",
    "........##lk#dg###bwk###klgG#.........",
    ".......#klkdk#g#kbgggk#kkggkk##.......",
    ".......#ldLdkg##kggggkk#ggggk#LL#.....",
    ".......#ddddkk##kgggkkk#gggg#dGwd##...",
    ".....####ddd##kb#gggk###kkk#dGGGGk#...",
    "....#dLLg###kkwgk#g##dLL####dG##Gk#...",
    "....#Lgggdd#kbggkk##dLGwd#.###lk#d#...",
    "...#dggggkd#kgggdk##dGGGdd##kldd#d#.l.",
    "...#dggggd#kggggkk#dGGGGdk##kdGdk###dk",
    "dG..####gd#kggggk###dddGd##kdddk#..k#.",
    "#k#.....####kkkkk#..#######kkkdk#.....",
    "......G#k...######..gk#....#####..g#..",
)

CLUB = (25, 33)  # (the club lies from this row down and this column on)
# the figure's colours, each to a duller one of its own ramp (the shell's, the flesh's), all steady
BRAXAT_DULL = {172: 170, 171: 169, 170: 169, 169: 168, 168: 64, 64: 180, 201: 180, 181: 180, 180: 179, 179: 128, 128: 204,
               205: 207, 207: 207, 204: 129, 129: 129, 208: 208, 147: 144, 146: 130, 144: 196, 130: 132, 131: 134, 74: 195,
               196: 134, 133: 195, 134: 195}
BLOOD, WET, DRY = 163, 222, 202
# the pool under it: (row, first column, last) and the colour, the later over the earlier
BRAXAT_POOL = tuple((row, first, last, DRY) for row, first, last in (
    (19, 60, 61), (20, 58, 63), (21, 57, 65), (22, 11, 66), (23, 9, 66), (24, 12, 64), (25, 11, 60), (26, 17, 36), (26, 39, 58),
    (27, 21, 31), (27, 42, 53), (28, 45, 49), (21, 68, 69), (24, 67, 68), (28, 25, 26), (27, 14, 14))) + tuple(
    (row, first, last, BLOOD) for row, first, last in (
        (21, 59, 63), (22, 14, 64), (23, 12, 64), (24, 15, 61), (25, 18, 34), (25, 41, 57), (26, 23, 29), (26, 44, 52))) + (
    (24, 24, 28, WET), (25, 45, 49, WET), (22, 60, 62, WET))
# drawn over it: the jaw's lower edge, where the club was
BRAXAT_EDGE = tuple((25, x) for x in range(43, 57))


def _picture_of(chunks, obj: int) -> bytes:
    pid, = struct.unpack_from("<H", chunks[("OJFF", obj)], OJFF_PICTURE)
    return chunks[("BMP ", pid)]


def _palette(chunks) -> Optional[List[Tuple[int, int, int]]]:
    """The game's palette, as icons.write_objects has set it (spritegear's), else None (the
    picture undarkened, the Dead Body's whole figure under it)."""
    return list(spritegear._RGB) if len(spritegear._RGB) >= 256 else None


def _nearest(colour, palette) -> int:
    """The closest colour that stays the same wherever a thri-kreen dies."""
    r, g, b = colour
    best, at = None, 0
    for i in spritegear.STEADY:
        pr, pg, pb = palette[i]
        d = (pr - r) ** 2 + (pg - g) ** 2 + (pb - b) ** 2
        if best is None or d < best:
            best, at = d, i
    return at


def _lying(rows: Rows) -> Rows:
    """ROWS turned a quarter (the head to the left) and squashed to SQUASH of their height."""
    h, w = len(rows), len(rows[0]) if rows else 0
    turned = [[rows[h - 1 - y][x] for y in range(h)] for x in range(w)]  # (w rows of h)
    tall = len(turned)
    keep = max(1, int(round(tall * SQUASH)))
    return [turned[min(tall - 1, int(y / SQUASH))] for y in range(keep)]


def _trim(rows: Rows) -> Rows:
    used = [y for y, r in enumerate(rows) if any(v is not None for v in r)]
    if not used:
        return rows
    rows = rows[used[0]:used[-1] + 1]
    cols = [x for x in range(len(rows[0])) if any(r[x] is not None for r in rows)]
    return [r[cols[0]:cols[-1] + 1] for r in rows]


def _is_blade(colour) -> bool:
    """The gythka's bone blades and haft (pale, greyish: a carapace is brown, its eyes green): left
    out, as the weapon is in the body to be taken."""
    r, g, b = colour
    return max(r, g, b) - min(r, g, b) < 40 and max(r, g, b) > 90


def _is_blood(colour) -> bool:
    r, g, b = colour
    return r > 110 and g < 70 and b < 70 and r > 3 * g


def rows(chunks, palette=None) -> Rows:
    """The picture's pixels (palette indexes, None clear)."""
    palette = palette or _palette(chunks)
    kreen_picture = _picture_of(chunks, TOHR_KREEN)
    frames, = struct.unpack_from("<H", kreen_picture, 4)
    _, _, kreen = art.decode_frame(kreen_picture, FRAME if FRAME < frames else 0)
    _, _, body = art.decode_frame(_picture_of(chunks, DEAD_BODY), 0)
    if palette:
        kreen = [[None if v is not None and _is_blade(palette[v]) else v for v in r] for r in kreen]
    lying = _trim(_lying(kreen))
    if palette:
        dark = {}
        for r in lying:
            for x, v in enumerate(r):
                if v is not None and v not in dark:
                    cr, cg, cb = palette[v]
                    dark[v] = _nearest((int(cr * DARKEN), int(cg * DARKEN), int(cb * DARKEN)), palette)
        lying = [[dark.get(v) if v is not None else None for v in r] for r in lying]
    h = max(len(lying), len(body))
    w = max(len(lying[0]), len(body[0]))
    out: Rows = [[None] * w for _ in range(h)]
    # the blood first, centred under it; the body over it
    by, bx = h - len(body), (w - len(body[0])) // 2
    for y, r in enumerate(body):
        for x, v in enumerate(r):
            if v is not None and (palette is None or _is_blood(palette[v])):
                out[by + y][bx + x] = v
    ly, lx = h - len(lying), (w - len(lying[0])) // 2
    for y, r in enumerate(lying):
        for x, v in enumerate(r):
            if v is not None:
                out[ly + y][lx + x] = v
    return out


def picture(chunks) -> bytes:
    """The picture's chunk (one frame, as the game's pictures are)."""
    from . import sprites
    return sprites.encode_frames([rows(chunks)])


def rubble_picture() -> bytes:
    """The golem's rubble, one frame."""
    from . import sprites
    return sprites.encode_frames([[[RUBBLE_COLOURS[c] for c in row] for row in RUBBLE_ROWS]])


def braxat_rows() -> Rows:
    """The dead braxat over its blood: the figure's own rows and columns, so that braxat_spot is its place."""
    from . import isles
    data = isles.chunk("*/braxat/combat.chunk", False)
    _, _, figure = art.decode_frame(data, struct.unpack_from("<H", data, 4)[0] - 1)
    out: Rows = [[None] * (1 + max(last for _, _, last, _ in BRAXAT_POOL)) for _ in range(1 + max(row for row, *_ in BRAXAT_POOL))]
    for row, first, last, colour in BRAXAT_POOL:
        out[row][first:last + 1] = [colour] * (last + 1 - first)
    for y, r in enumerate(figure[:len(out)]):
        for x, v in enumerate(r):
            if v is not None and not (y >= CLUB[0] and x >= CLUB[1]):
                out[y][x] = BRAXAT_DULL[v]
    for y, x in BRAXAT_EDGE:
        out[y][x] = BRAXAT_DULL[208]
    return out


def braxat_spot() -> Tuple[int, int]:
    """Where in the picture the braxat stood: where the fight's last step hangs the fallen figure."""
    from . import isles
    return isles.bank("braxat", False)["combat"][-1]


def braxat_picture() -> bytes:
    """The dead braxat's body, one frame."""
    from . import sprites
    return sprites.encode_frames([braxat_rows()])
