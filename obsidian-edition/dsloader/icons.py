"""Inventory icons for the Loader's items. Many adapt a plain item the way the game turns an
obsidian long sword into Bloodwrath, with fire cycling along its blade. The named weapons,
shields and the bracer tiers (AC 9, 8, 6, 5, 4 and 2) in namedicons.py are drawn pixel by pixel. Each shimmers along
its blade, knots, rim or fittings in the colour of its story.

- the Short Sword: the metal long sword's, its blade four steps shorter, centred;
- Inixhide (Legcrusher's Leather Chest Armor +1): the leather's brightest pixels in the green (an inix's hide);
- the Cloak of Protection +1: every other pixel of its lightest folds violet (35-37, VIOLET), with the
  water's shimmer (11-15, `shining`);
- the Rings of Protection +1: the gold band violet for Pehtucl's, in the water's for the
  arena's (the Tied-up Prisoner's), so the two can be told apart.

- the Bone Helm (bonescale.py): the leather Helm's, each shade of leather made the bone scale
  armour's of the same brightness (BONE).
- Kreenfang (arms.py, the arena's Gythka +1): the bone gythka's, its two blades in the green (the kreen's);
- Shadowseeker (arms.py, Kurzak's Short Sword +1): the Short Sword's, its blade night steel (dark
  blue-greys).

Violet is 35-37 of the palette, which no region changes (232-239, violet in RESOURCE.GFF's
palette, are each region's own: red in the slave pens). The game's colour cycler turns four runs
of the palette (its table set up by each region's load, DEVELOPMENT-CONTENT's "A shop's magic
items shine"): 1-5 a bright green (GREEN), 6-10 a vivid violet (MIND), 11-15 the water's blues and
lavenders (WATER) and 240-248 the fire (FIRE), alike in every region's palette but for the step
the cycle is at. An icon tinted in colours it doesn't cycle (violet 35-37, night steel, ice,
gold) has every other column of its tint in the water's (`shining`) to shine as a magic item
does. A magic item's glow is never fire by default (the user's ask, 2026-11-29: too many were): it follows
its story (alagorn.py; fire for a burning, drake or sun's thing, the water (WATER), the air (SKY: the
water's blues and white), the mind or the night (MIND), a beast, thorn, earth or the Green Age (GREEN)),
else the colour the sequel's own of that item or kind shines in (RAVAGER_SHINE; Blackmace the sequel's
Mace's green, Light of Dawn its Rod's blue), else one of the four spread among the kind's. The game's own
magic weapons shine in all four (only Bloodwrath in the fire). A glow lights at most 15 in a hundred of an
icon's pixels (glint): one that asks for more (a whole blade) lights sparks spread along it.

The game reads object pictures from SEGOBJEX.GFF. The game folder is never changed: the Loader
writes a copy of that file next to the patched game (the dos folder, D: in DOSBox) with an
object added for each of these icons, and DSCLOG has the game open the copy instead (its INT
21h hook, PROBE_DOS_OPEN).
An object (OJFF) is an item's picture number negated; its word +0Ch names its icon (a BMP chunk),
which is also how the item looks on the ground: a thing on the map of an item's object is drawn
with that icon (its map record's +0Fh), so each of these lies on the ground as its own icon.
"""

import os
import re
import struct
from typing import Callable, Dict, List, Optional, Set, Tuple

from . import gff, itemart, lightart, namedicons
from .files import find_file, opened, without

OBJECTS_FILE = "SEGOBJEX.GFF"
OJFF_ICON = 0x0C  # an object's word naming its icon (BMP chunk)
FIRE = tuple(range(240, 249))  # the colours the game cycles: the Bloodwrath's glow
VIOLET = (37, 36, 35, 36)  # a violet no region changes
NIGHT_STEEL = (18, 20, 22, 24, 22, 20)  # dark blue-greys no region changes (17-31)
# the water's blues and lavenders, which the game cycles (as it does the fire's) and no region
# changes but for the step the cycle is at: the shine of a magic item whose tint isn't fire's
WATER = tuple(range(11, 16))
# ... and the cycler's other two runs: a bright green (Greenbright's, of the Green Age) and a vivid
# violet (Mindshard's, a psionicist's mind in it)
GREEN = tuple(range(1, 6))
MIND = tuple(range(6, 11))
SKY = (46,)  # white, `shining` with the water's blues: the air's (Windlash, Galefang, Skycutter)
# The sequel's weapons' magic ones shine in the colour the sequel gives its own of that item (its
# cycled runs: 1-5 blue, the water's here; 6-10 violet; 11-15 green; 16-23 fire): its Lotulis +1,
# Double Spear +1 and magic Darts green, its Lotulis +2, Trikal +2 and Twohand Sword +3 blue, its
# Double Spear +3 fire; the Loader's ones it hasn't as their kind's (the Double Spear +2 the
# stronger's fire, the Trikal +1 and Great Sword +2 the water's). Shattered Lands' own magic weapons
# shine in all four too (only Bloodwrath in the fire's) (the user's ask, 2026-11-25)
RAVAGER_SHINE: Dict[str, Tuple[int, ...]] = {
    "Lotulis +1": GREEN, "Lotulis +2": WATER, "Double Spear +1": GREEN, "Double Spear +2": FIRE,
    # (the Trikals and the Great Swords +2 and +3 are drawn, itemart: in the same water)
    "Darts +1": GREEN, "Javelin +1": GREEN}

Rows = List[List[Optional[int]]]


def decode(chunk: bytes) -> Rows:
    from . import owncolors
    from .art import decode_frame
    return owncolors.restored(decode_frame(chunk)[2])


_ALIKE = re.compile(rb"(.)\1{2,127}", re.DOTALL)


def _pack(pixels) -> bytes:
    """A run's pixels as the game packs them: a byte n (pixels n >> 1 plus one), then for n odd one
    pixel repeated, for n even that many pixels as they are; up to 128 a piece. A repeat for three
    alike or more (the game's own pictures are packed so: a window's marble and flat faces half
    their size or less, the game's memory for them the less)."""
    data, out, done = bytes(pixels), bytearray(), 0
    for start, end in [run.span() for run in _ALIKE.finditer(data)] + [(len(data), 0)]:
        for k in range(done, start, 128):
            piece = data[k:min(k + 128, start)]
            out.append((len(piece) - 1) << 1)
            out += piece
        if end:
            out += bytes([((end - start - 1) << 1) | 1, data[start]])
        done = end
    return bytes(out)


RUN_MOST = 241


def encode(rows: Rows) -> bytes:
    """A one-frame picture chunk, as the game's own: for each row with pixels its y, then its runs
    (x, its flags, the count, the data's length, the data packed: _pack), then FFh. A run is RUN_MOST
    pixels at most, as the game's; the flags: 80h the row's last run, 1 a run from x 256 on."""
    from . import owncolors
    owncolors.note(rows)
    height, width = len(rows), max((len(r) for r in rows), default=0)
    body = bytearray(struct.pack("<HH", width, height))
    for y, row in enumerate(rows):
        runs, x = [], 0
        row = [*row, None]  # (list.index finds a run's end, many times quicker than a look at each pixel)
        for start, pixel in enumerate(row):
            if pixel is None or start < x:
                continue
            x = row.index(None, start)
            runs += [(at, row[at:min(at + RUN_MOST, x)]) for at in range(start, x, RUN_MOST)]
        if runs:
            body.append(y)
        for k, (start, pixels) in enumerate(runs):
            data = _pack(pixels)
            body += bytes([start & 0xFF, (0x80 if k == len(runs) - 1 else 0) | start >> 8, len(pixels), len(data)]) + data
    body += b"\xff"
    head_size = 4 + 2 + 4
    return struct.pack("<IHI", head_size + len(body), 1, head_size) + bytes(body)


def shorter_blade(rows: Rows, steps: int = 4) -> Rows:
    """A sword drawn from top left to bottom right, its first STEPS diagonal steps of blade gone,
    the rest centred where the whole was."""
    size = len(rows)
    drawn = [(x, y) for y, r in enumerate(rows) for x, p in enumerate(r) if p is not None]
    x0, y0 = min(x for x, _ in drawn), min(y for _, y in drawn)
    cut = [[None if (y < y0 + steps or x < x0 + steps) else p for x, p in enumerate(r)] for y, r in enumerate(rows)]
    points = [(x, y) for y, r in enumerate(cut) for x, p in enumerate(r) if p is not None]
    left, top = min(x for x, _ in points), min(y for _, y in points)
    right, bottom = max(x for x, _ in points), max(y for _, y in points)
    dx, dy = (size - (right - left + 1)) // 2 - left, (size - (bottom - top + 1)) // 2 - top
    out: Rows = [[None] * len(rows[0]) for _ in range(size)]
    for x, y in points:
        out[y + dy][x + dx] = cut[y][x]
    return out


# The item box (right-click an item) draws a picture 16 pixels or less in a frame, its text from 28
# down; a bigger one bare, its text from its height + 12 down (DSUN.EXE 8BBE4h): the Polearm's (36)
# ran its text out of the box, the gythka's (22) put a weapon's last row (DSCLOG's "Hit -1", a wand's
# charges) at the box's bottom edge. So the box alone is given a copy of each weapon picture taller
# than 16 drawn 16 at most (BOX_SMALL on: DSCLOG's BOX_PICS, the box's two loads of the picture,
# 8C344h and 8C384h, made to load the copy); the inventory and the ground keep the picture as it is
# (the ground draws a dropped item with its icon). The game's (SEGOBJEX.GFF: each weapon item's
# object's icon, 2026-11-09): the Bone Polearm's (2383) and Polearm +1's (2311), 36; the Parting
# Staff's (2157) 27; Balk's Staff's (2143) 24; the Gythkas' (2287, 2254: 23; 2384: 22); a Stone pick's
# (1494) 19; the Quarterstaffs' (2392, 2255), the Cahulaks' (2334) and the Striker's (1199) 18. The
# Loader's own made from them: the Cahulaks +1's shining copy (2653, SHINE's) and Kreenfang's (2447),
# the Metal Polearm's (2513), Linebreaker's (2571) and the old Spellthorn's (2573), the Metal Cahulaks' (2671),
# the Cahulaks +2's (2673), and Deepbiter's (2497) and the Metal Pick's (2511), made from the Stone
# pick's 19 (PICK_PICTURE_FROM), the Obsidian Cahulaks' (2675), Emberlash's (2677) and Ironwhirl's
# (2679), and Wake of the Ravager's two-handed sword (2681, 18), lotulis (2683, 22), double spear,
# trikal and javelin (2685, 2687, 2689, 18), and their Javelin +1 (2695), metal ones (2697, 2699, 2701)
# and magic ones (2703-2717), and the obsidian lotulis, the bone great sword and their +1s (2719,
# 2721, 2723, 2725), ICONS'; and those drawn as the sequel's (sequelicons.py, 2026-11-25): the darts'
# (2691, 2693: 17 wide), and the great axes' when the sequel's are put in (23): the game's Great Axe
# +3's own (2727: the game's 2084 is Soulcrusher's too, a hand axe) and the Loader's plain, metal, bone and obsidian ones' and Headsman's (2493, 2509,
# 2575, 2577, 2559). And since 2026-11-29 (Daaki: every item's picture small enough for the box's three
# rows) the game's other things one carries taller than 16 (an item of a type not scenery, its +08h
# without 20h: SCENERY_TYPES): type 60's 315, 319, 322 (17), 1186 (24), 1496 (20), 1614 (23), 2047
# (22) and 2139 (18), type 49's 637 (19), and 1172 (32), an item's of the Loader's.
BOX_PICTURE = 16
BOX_TALL = (2383, 2311, 2157, 2143, 2287, 2254, 2384, 1494, 2392, 2255, 2334, 1199,
            2653, 2447, 2513, 2571, 2573, 2671, 2673, 2497, 2511, 2675, 2677, 2679,
            2681, 2683, 2685, 2687, 2689, 2695, 2697, 2699, 2701, 2703, 2705, 2707, 2709, 2711,
            2713, 2715, 2717, 2719, 2721, 2723, 2725, 2691, 2693, 2727, 2493, 2509, 2575, 2577, 2559,
            315, 319, 322, 637, 1172, 1186, 1496, 1614, 2047, 2139,
            2763)  # (Spellthorn's double spear)
# The game's item types that are scenery (their +08h with 20h: doors, walls, haystacks; read from the
# running game's type table, 2026-11-29): never carried, so never in an item box.
SCENERY_TYPES = frozenset((23, 51, 53, 61, 67, 91, 92, 95, 100, 103, 108, 114))
BOX_SMALL = 2900  # (BOX_TALL[i]'s copy is BOX_SMALL + i: numbers no picture of the game's has)


def fit_box(rows: Rows, size: int = BOX_PICTURE) -> Rows:
    """A picture taller or wider than SIZE drawn smaller, each pixel moved to its scaled place
    (a long thin line stays unbroken); one that fits, as it is."""
    height, width = len(rows), max((len(r) for r in rows), default=0)
    if height <= size and width <= size:
        return rows
    scale = size / max(height, width)
    out: Rows = [[None] * max(1, round(width * scale)) for _ in range(max(1, round(height * scale)))]
    for y, r in enumerate(rows):
        for x, p in enumerate(r):
            if p is not None:
                out[min(int(y * scale), len(out) - 1)][min(int(x * scale), len(out[0]) - 1)] = p
    return out


CHILL = (162, 161, 220, 161)  # (ice blues and Magic Missile's cyan: bluer, the user's ask, 2026-11-30)
SHOCK = (45, 64, 46, 65)  # (the purse's coin golds, and white)


def arrow_head(p: int, x: int, y: int) -> bool:
    """The Arrows icon's arrowheads: every other pixel of its golds at the upper left (the user's ask,
    2026-11-30: a little less glow; the browns at the lower right are the
    quiver, which glowed till the user's ask, 2026-11-30: the arrows glow, not the quiver)."""
    return p in (58, 60, 64, 66) and x + y <= 13 and (x + y) % 2 == 0  # (every other one: the gold between)


# How much of an icon glows: the stock games' magic items (both games' every one, measured 2026-11-30)
# shine in 3 to 12 in a hundred of their pixels, never a whole blade; most of the Loader's glows were so
# too, but some had grown to a third of the icon or more (a whole blade or head: the Great Sword +3's, the
# Trikal +2's, the Searing Blade's). The user's ask (2026-11-30): those all glow brought down, the others
# left as they were. A glow keeps at most GLINT_SHARE of the icon's drawn pixels (GLINT_LEAST at least,
# the shimmer still seen: the user's 2026-11-29 floor), the rest of what it asked for as drawn: sparks
# spread evenly along it, so a blade still glows end to end.
GLINT_LEAST, GLINT_SHARE = 4, 0.15


def glint_budget(rows: Rows) -> int:
    """How many pixels of ROWS may glow: GLINT_SHARE of its drawn pixels, GLINT_LEAST at least."""
    drawn = sum(1 for r in rows for p in r if p is not None)
    return max(GLINT_LEAST, round(drawn * GLINT_SHARE))


def glint(rows: Rows, lit: Set[Tuple[int, int]], already: int = 0) -> Set[Tuple[int, int]]:
    """Which of LIT (the (x, y) a glow would light in ROWS, ALREADY more shining in its run) to keep: all
    if they are few enough (glint_budget), else that many spread evenly along them (by x + y, the way a
    blade runs and the glow steps), a spark every so often from one end to the other."""
    keep = glint_budget(rows) - already
    if len(lit) <= keep:
        return set(lit)
    if keep <= 0:
        return set()
    order = sorted(lit, key=lambda q: (q[0] + q[1], q[0]))
    step = len(order) / keep
    return {order[int(i * step + step / 2)] for i in range(keep)}


def glow(rows: Rows, which: Callable[[int, int, int], bool], colours: Tuple[int, ...]) -> Rows:
    """Pixels chosen by WHICH(colour, x, y) in colours the game cycles, stepping along them: no more than
    glint keeps, the rest as they were."""
    run = set(colours)
    lit = {(x, y) for y, r in enumerate(rows) for x, p in enumerate(r) if p is not None and which(p, x, y)}
    already = sum(1 for y, r in enumerate(rows) for x, p in enumerate(r) if p in run and (x, y) not in lit)
    keep = glint(rows, lit, already)
    return [[colours[(x + y) % len(colours)] if (x, y) in keep else p
             for x, p in enumerate(r)] for y, r in enumerate(rows)]


def shining(rows: Rows, which: Callable[[int, int, int], bool], colours: Tuple[int, ...],
            shine: Tuple[int, ...] = WATER) -> Rows:
    """Pixels chosen by WHICH in COLOURS (which the game doesn't cycle: violet, night steel, ice, gold),
    stepping along them, every other column of them (no more than glint keeps) in the SHINE colours the game
    cycles (the WATER's unless said: GREEN for a green tint), to shine as a magic item's does."""
    tinted = [[colours[(x + y) % len(colours)] if p is not None and which(p, x, y) else p
               for x, p in enumerate(r)] for y, r in enumerate(rows)]
    lit = {(x, y) for y, r in enumerate(rows) for x, p in enumerate(r)
           if p is not None and x % 2 == 0 and which(p, x, y)}
    already = sum(1 for r in rows for p in r if p in shine)
    keep = glint(rows, lit, already)
    return [[shine[(x + y) % len(shine)] if (x, y) in keep else p
             for x, p in enumerate(r)] for y, r in enumerate(tinted)]


# the leather Helm's shades -> the bone scale armour's (its icons' mauves) of the same brightness
BONE = {129: 207, 128: 205, 134: 58, 135: 194, 136: 206, 137: 59, 138: 60, 139: 61, 140: 61}


def recolour(rows: Rows, colours: Dict[int, int]) -> Rows:
    return [[colours.get(p, p) if p is not None else None for p in r] for r in rows]


GREAT_AXE_TYPE = 2
MAGIC_KINDS = {18: "Gutterknot", 112: "Deepbiter", 0: "Windlash"}  # (the game's types: none has a plus)
BLADE = range(0xD1, 0xDA)
BLADE_METAL = range(208, 217)  # (the metal and obsidian greys of a blade or a head)
# the Axe's metal head, shade for shade (by brightness), in the bone long sword's whites
AXE_BONE = {208: 129, 209: 132, 210: 132, 211: 200, 212: 146, 213: 146, 214: 148, 215: 152}
# ... and in the obsidian long sword's darker greys (it has 208-213, mostly 208-211)
AXE_OBSIDIAN = {210: 208, 211: 209, 212: 210, 213: 210, 214: 211, 215: 212}
MACE_OBSIDIAN = {210: 208, 211: 209, 212: 209, 213: 210, 214: 211, 215: 212, 217: 213}
OBSIDIAN_MACE_TYPE, MACE_NAME = 46, 0x13  # (the Mace's name: Blackmace has its own)  # a blade's greys, in the bone gythka's and the metal sword's icons

# metal, as the game's metal long sword: light greys (209-217) and its blade's blues (160, 161).
# Dark stone greys raised to them (the dagger's and pick's), light bone-white heads given the blues
# in their middle shades (the mace's, polearm's), the great axe's teal head too
STONE_TO_METAL = {208: 211, 209: 212, 210: 213, 211: 161, 212: 214, 213: 215, 214: 216, 215: 217}
# The picks' icons are drawn from the Hot Springs' stone pick (object 1381: a whole head, slate
# blue-grey, gold fittings), not from object 1210, the game's Broken Weapon (a near-black head in two pieces),
# which the Loader took for the pick's own
PICK_PICTURE_FROM = {"Deepbiter": 1381, "Metal Pick": 1381, "Stone Pick": 1381}
# The Loader's plain stone pick (weaponchoice.PLAIN): its object, and what it was up to 2.21.7, the Broken
# Weapon's, so that Kurzak's script and the transfer couldn't tell the two apart
PICK_TYPE, STONE_PICK, BROKEN_WEAPON = 112, 2746, 1210
PICK_HEAD = (48, 49, 50, 51, 24)
PICK_TO_METAL = {48: 211, 49: 212, 24: 213, 50: 214, 51: 216}
LIGHT_TO_METAL = {210: 209, 211: 210, 212: 160, 213: 161, 214: 213, 215: 215}
TEAL_TO_METAL = {70: 160, 71: 161, 72: 215}
TEAL_TO_BONE = {70: 206, 71: 61, 72: 152}
TEAL_TO_OBSIDIAN = {70: 208, 71: 210, 72: 212}
DAGGER_BONE = {208: 60, 209: 61, 210: 152, 211: 146, 213: 152, 215: 152}
GOLD = (64, 65, 45)


# plate (worldgear.py's Warden's Plate): the chain armour's greys polished, two steps lighter (the
# metal long sword's), a few of its brightest pixels in the fire colours (magic). The Helm's
# leather browns, by brightness, in the same greys
CHAIN_TO_PLATE = {208: 210, 209: 211, 210: 213, 211: 214, 212: 215, 213: 216, 214: 217, 215: 217, 216: 217}
LEATHER_TO_PLATE = {128: 210, 129: 211, 134: 212, 135: 213, 136: 214, 137: 215, 138: 216, 139: 217, 140: 217}


def plate_icon(colours: Dict[int, int], bright: Tuple[int, ...], stride: int = 3) -> Callable[[Rows], Rows]:
    return lambda r: recolour(glow(r, lambda p, x, y: p in bright and (x + y) % stride == 0, FIRE), colours)


# the Cloak and Boots of Elvenkind (worldgear.py): the Cloak's leather browns, by brightness, in a
# neutral grey cloth, a few of its lightest folds in a leaf green (no region changes 53-56); the
# Boots' browns in soft grey leather, their orange-browns in the greens
LEATHER_TO_GREY = {128: 208, 129: 209, 134: 210, 135: 211, 136: 212, 137: 213, 138: 214, 139: 215, 140: 216}
BOOTS_TO_ELVEN = {128: 209, 129: 210, 134: 211, 135: 212, 179: 53, 180: 54, 181: 55, 182: 56}
LEAF = (54, 55, 56, 55)
# the Boots of Speed (worldgear.py): the Boots' browns, by brightness, in reds no region changes,
# every other pixel of their lightest in the fire colours the game cycles (they run like a flame)
BOOTS_TO_SPEED = {129: 202, 128: 163, 134: 76, 135: 32, 179: 222, 180: 77, 181: 221, 182: 78}


# the robes (robes.py), drawn: a hooded robe to the feet, wide sleeves with trimmed cuffs, a
# trimmed panel down the front (as Baldur's Gate's robes): O outline, b B the cloth, k the hood's
# shadow, G the trim, p the panel
ROBE = (".....OOOO.....",
        "....ObbbbO....",
        "...ObBkkBbO...",
        "...ObkkkkbO...",
        "..OOOGkkGOOO..",
        ".ObbbGppGbbbO.",
        "ObBbbGppGbbBbO",
        "ObBbOGppGObBbO",
        "ObBbOGppGObBbO",
        "OGGGOGppGOGGGO",
        "...ObGppGbO...",
        "...ObGppGbO...",
        "...ObGppGbO...",
        "..ObbGppGbbO..",
        "..ObBGppGBbO..",
        ".OOOOGGGGOOOO.")


def robe_icon(cloth: Tuple[int, int, int], trim: Tuple[int, int, int], sparks: Tuple[int, ...]) -> Rows:
    """A robe (ROBE) in CLOTH (outline, cloth, its light) and TRIM (dark, mid, light), every few
    pixels of its panel in SPARKS (the magic)."""
    out: Rows = []
    for y, line in enumerate(ROBE):
        row: List[Optional[int]] = []
        for x, c in enumerate(line):
            colour = {".": None, "O": cloth[0], "k": cloth[0], "b": cloth[1], "B": cloth[2], "G": trim[0],
                      "p": trim[2] if (x + y) % 2 else trim[1]}[c]
            if c == "p" and (x * 3 + y) % 5 == 0:
                colour = sparks[(x + y) % len(sparks)]
            row.append(colour)
        out.append(row)
    return out


def ashen_robe_icon(_rows: Rows = None) -> Rows:
    """The Ashen Robe (robes.py): ash greys, its panel pale ash, embers in the fire colours."""
    return robe_icon((208, 210, 212), (213, 215, 216), FIRE)


def veiled_robe_icon(_rows: Rows = None) -> Rows:
    """The Veiled Robe (robes.py): night blue, its panel and trim gold, violet glints."""
    return robe_icon((17, 20, 23), (64, 65, 45), (11, 12, 13, 14))  # water-cycle blue-violet glints


def elven_cloak_icon(rows: Rows) -> Rows:
    return recolour(shining(rows, lambda p, x, y: p in (138, 139, 140) and (x + y) % 3 == 0, LEAF, GREEN), LEATHER_TO_GREY)


SILVER = (210, 212, 213, 214, 215, 216, 217)  # dark to light (the metal long sword's greys)


def circlet_icon(_rows: Rows = None) -> Rows:
    """Arrowbane: a thin silver band seen from a little above, a stone at its front in the fire
    colours."""
    out: Rows = [[None] * 18 for _ in range(12)]
    cx, cy, rx, ry = 8.5, 6.0, 7.5, 3.6
    import math
    for step in range(160):
        a = 2 * math.pi * step / 160
        x, y = int(round(cx + rx * math.cos(a))), int(round(cy + ry * math.sin(a)))
        front = math.sin(a) > 0  # (the near half: lit)
        shade = SILVER[min(len(SILVER) - 1, (4 if front else 1) + int(2 * math.cos(a - 0.8) + 0.5))]
        if 0 <= y < 12 and 0 <= x < 18 and (out[y][x] is None or front):
            out[y][x] = shade
    gem = int(round(cy + ry))
    out[gem][8], out[gem][9], out[gem - 1][8], out[gem - 1][9] = FIRE[2], FIRE[4], FIRE[6], FIRE[3]
    return out


# the Belt's leather -> red silk (the palette's own reds, darkest to brightest), flecked with gold
URNST_SILK = {128: 135, 129: 135, 134: 135, 135: 136, 136: 136, 137: 32, 138: 32}
URNST_GOLD = (183, 184)


def urnst_icon(rows: Rows) -> Rows:
    """The Golden Girdle of Urnst: the Belt in red silk, a fleck every fourth pixel, gold or the
    water's shine (`shining`) by turns."""
    rows = recolour(rows, URNST_SILK)
    return [[(URNST_GOLD[0] if x % 4 < 2 else WATER[(x + y) % len(WATER)]) if p is not None and (x + 2 * y) % 4 == 0
             else p for x, p in enumerate(r)] for y, r in enumerate(rows)]


def crown_icon(_rows: Rows = None) -> Rows:
    """The Sunking Crown: a gold band with five points, a jewel in the fire colours at its front."""
    out: Rows = [[None] * 18 for _ in range(14)]
    band_top, band_bottom = 8, 12
    for x in range(1, 17):
        for y in range(band_top, band_bottom + 1):
            out[y][x] = GOLD[0] if x in (1, 16) or y == band_bottom else GOLD[1] if y == band_top else GOLD[2]
    for peak in (2, 5, 8, 12, 15):  # the points, the middle one the tallest
        tall = 6 if peak == 8 else 4
        for k in range(1, tall + 1):
            out[band_top - k][peak] = GOLD[0] if k == tall else GOLD[2]
            if k < tall - 1:
                out[band_top - k][peak + 1] = GOLD[1]
        out[band_top - tall - 1][peak] = FIRE[5]
    out[10][8], out[10][9], out[11][8], out[11][9] = FIRE[2], FIRE[4], FIRE[6], FIRE[0]
    return out


# (name, the plain item's picture, the new object's number, its icon's number, the icon made from
# the plain one's)


# Wake of the Ravager's weapon kinds (worldgear.py's RAVAGER_NAMES), made from the game's own: the
# two-handed sword the obsidian long sword's, its blade longer; the lotulis the gythka's, its blades in
# the stone pick's blue-greys with a hook back from each; the double spear, the trikal and the javelin
# the quarterstaff's, a flint head on each end, three blades on its head, or thinned to a shaft with a
# head; the darts drawn
def longer_blade(rows: Rows, steps: int = 3, cut: int = 8) -> Rows:
    """A sword drawn from top left to bottom right, its blade STEPS diagonal steps longer: the
    pixels from row CUT down moved down and right STEPS, the row above CUT repeated down the gap."""
    width = max((len(r) for r in rows), default=0)
    if len(rows) < cut:
        return padded(rows)
    out: Rows = [[None] * (width + steps) for _ in range(len(rows) + steps)]
    for y, row in enumerate(rows):
        for x, p in enumerate(row):
            if p is not None:
                out[y if y < cut else y + steps][x if y < cut else x + steps] = p
    for i in range(1, steps + 1):
        for x, p in enumerate(rows[cut - 1]):
            if p is not None:
                out[cut - 1 + i][x + i] = p
    return out


GYTHKA_STONE = {161: 48, 210: 48, 211: 49, 212: 24, 213: 50, 214: 51, 215: 51, 216: 51, 217: 50}
LOTULIS_HOOKS = ((3, 0, 50), (4, 0, 49), (5, 1, 48), (18, 21, 50), (17, 21, 49), (16, 20, 48))


def padded(rows: Rows) -> Rows:
    """ROWS as a copy, each row as wide as the widest."""
    width = max((len(r) for r in rows), default=0)
    return [list(r) + [None] * (width - len(r)) for r in rows]


def put(rows: Rows, points) -> Rows:
    """ROWS with each of POINTS (x, y, colour) drawn, those outside the picture left out."""
    for x, y, p in points:
        if 0 <= y < len(rows) and 0 <= x < len(rows[y]):
            rows[y][x] = p
    return rows


def lotulis_icon(rows: Rows) -> Rows:
    return put(padded(recolour(rows, GYTHKA_STONE)), LOTULIS_HOOKS)


# the metal lotulis: the Gythka's own metal blades kept, the hooks in its greys
LOTULIS_METAL_HOOKS = tuple((x, y, {50: 213, 49: 212, 48: 161}[p]) for x, y, p in LOTULIS_HOOKS)
LOTULIS_METAL = (161, 210, 211, 212, 213, 214, 216, 217)  # (its blades' and hooks' greys)
SWORD_METAL = (160, 161) + tuple(range(209, 218))  # (the metal Long Sword's blade)


def metal_lotulis_icon(rows: Rows) -> Rows:
    return put(padded(rows), LOTULIS_METAL_HOOKS)


# the obsidian lotulis (the user's, 2026-11-25): the Gythka's metal blades in the obsidian greys (as
# AXE_OBSIDIAN darkens the axe's), the hooks in them too
GYTHKA_OBSIDIAN = {161: 208, 210: 208, 211: 209, 212: 210, 213: 210, 214: 211, 215: 211, 216: 212, 217: 212}
LOTULIS_OBSIDIAN_HOOKS = tuple((x, y, {50: 210, 49: 209, 48: 208}[p]) for x, y, p in LOTULIS_HOOKS)
LOTULIS_OBSIDIAN = tuple(range(208, 213))  # (its blades' and hooks' greys)
SWORD_BONE = (146, 148, 152, 156)  # (the bone Long Sword's blade)


def obsidian_lotulis_icon(rows: Rows) -> Rows:
    return put(padded(recolour(rows, GYTHKA_OBSIDIAN)), LOTULIS_OBSIDIAN_HOOKS)


# a flint head along the diagonal, its point at (0, 0): (x, y, colour)
FLINT_HEAD = ((0, 0, 214), (1, 0, 212), (0, 1, 212), (1, 1, 213), (2, 1, 210), (1, 2, 210), (2, 2, 211),
              (3, 2, 209), (2, 3, 209), (3, 3, 208))
# The double spear's, the trikal's and the darts' icons drawn as Wake of the Ravager draws them
# (sequelicons.py puts the sequel's own in their place where the player has it): the long staves
# the Polearm's length (36), the darts two long ones (the user's, 2026-11-25)
POLEARM_SIZE = 36
SHAFT_GRAIN = (139, 140, 141, 140, 139, 138)  # (the Quarterstaff's middle pixels, down its length)


def staff(rows: Rows, first: int, last: int) -> Rows:
    """A staff of the Quarterstaff's three pixels across down the diagonal of ROWS, from (FIRST,
    FIRST) to (LAST, LAST)."""
    for i, t in enumerate(range(first, last + 1)):
        put(rows, ((t, t, SHAFT_GRAIN[i % len(SHAFT_GRAIN)]), (t + 1, t, 135 if i % 2 else 136),
                   (t, t + 1, 136 if i % 2 else 135)))
    return rows


def spear_head(tip: int, step: int) -> Tuple[Tuple[int, int, int], ...]:
    """A leaf-shaped flint head down the diagonal from TIP (STEP 1 down and right, -1 up and left),
    a crossbar across its base: (x, y, colour)."""
    points = []
    for s, wide in enumerate((0, 0, 1, 1, 1, 1, 1, 0)):
        t = tip + step * s
        points.append((t, t, 214 if s < 3 else 213))
        if wide:
            points += [(t + 1, t, 211), (t, t + 1, 210)]
        if s in (3, 4):
            points += [(t + 2, t, 209 if step > 0 else 212), (t, t + 2, 208 if step > 0 else 211)]
    base = tip + step * 8
    return tuple(points) + tuple((base + k, base - k, 212 if abs(k) < 2 else 209) for k in range(-3, 4))


def double_spear_icon(_rows: Rows = None) -> Rows:
    """A staff the Polearm's length, a spear head at each end."""
    out = staff([[None] * POLEARM_SIZE for _ in range(POLEARM_SIZE)], 8, POLEARM_SIZE - 9)
    return put(out, spear_head(0, 1) + spear_head(POLEARM_SIZE - 1, -1))


def trikal_icon(_rows: Rows = None) -> Rows:
    """A staff near the Polearm's length (the sequel's 31), its head a star of blades: one on along
    the staff, one up, one to the left and two across."""
    hub = 6
    out = staff([[None] * 33 for _ in range(33)], hub, 31)
    blades = [(hub - 1 - k, hub - 1 - k, 214 if k > 2 else 212) for k in range(6)]
    blades += [(hub - k, hub - 1 - k, 210) for k in range(6)]
    blades += [(hub + 1 - k // 3, hub - 2 - k, 213 if k > 2 else 211) for k in range(6)]
    blades += [(hub + 2 - k // 3, hub - 2 - k, 209) for k in range(6)]
    blades += [(hub - 2 - k, hub + 1 - k // 3, 213 if k > 2 else 211) for k in range(6)]
    blades += [(hub - 2 - k, hub + 2 - k // 3, 208) for k in range(6)]
    blades += [(hub + k, hub - k, 212 if k < 3 else 214) for k in range(1, 4)]
    blades += [(hub - k, hub + k, 210 if k < 3 else 213) for k in range(1, 4)]
    return put(out, tuple(blades) + ((hub, hub, 212), (hub - 1, hub, 211), (hub, hub - 1, 211)))


def javelin_icon(rows: Rows) -> Rows:
    """The staff thinned to a shaft (each row's middle pixel, in the row's brightest colour), a head on top."""
    rows = padded(rows)
    out: Rows = [[None] * len(r) for r in rows]
    for y, row in enumerate(rows):
        xs = [x for x, p in enumerate(row) if p is not None]
        if xs and xs[len(xs) // 2] + y >= 4:
            out[y][xs[len(xs) // 2]] = max(row[x] for x in xs)
    return put(out, FLINT_HEAD[:8] + ((3, 2, 208), (2, 3, 208)))


def metal_javelin_icon(rows: Rows) -> Rows:
    """The javelin's, its flint head in the metal long sword's greys."""
    return recolour(javelin_icon(rows), STONE_TO_METAL)


def burning(make: Callable[[Rows], Rows], colours, every_other: bool = True,
            shine: Tuple[int, ...] = FIRE) -> Callable[[Rows], Rows]:
    """MAKE's picture with its pixels of COLOURS in the cycled SHINE (the fire's unless said): every
    other one (a +1 or a +2 beside its kind's +3), or all (EVERY_OTHER false: the stronger)."""
    return lambda r: glow(make(r), lambda p, x, y: p in colours and (not every_other or (x + y) % 2 == 0), shine)


def drawn(pattern: Tuple[str, ...], colours: Dict[str, int], at: Tuple[Tuple[int, int], ...],
          size: Tuple[int, int]) -> Rows:
    """PATTERN (a letter a colour of COLOURS, "." none) drawn at each of AT on a SIZE (width, height) picture."""
    out: Rows = [[None] * size[0] for _ in range(size[1])]
    for left, top in at:
        draw_on(out, pattern, colours, left, top)
    return out


def draw_on(rows: Rows, pattern: Tuple[str, ...], colours: Dict[str, int], left: int, top: int) -> None:
    """Draw a letter pattern over an existing picture, keeping the stone under each dot."""
    for y, line in enumerate(pattern, top):
        for x, ch in enumerate(line, left):
            if ch != ".":
                rows[y][x] = colours[ch]


# a dart, as the sequel draws its darts (two, the length of a dagger): G its point, g the point's
# edge, S its shaft, R and r its flights
DART = ("G............",
        ".Gg..........",
        "..Gg.........",
        "...S.........",
        "....S........",
        ".....S.......",
        "......S......",
        ".......S.....",
        "........S....",
        ".........S...",
        "..........RR.",
        "..........rRR",
        "...........rR")
DART_POINT = (213, 211)  # (G, g: what a magic one's burns)


def darts_icon(_rows: Rows = None) -> Rows:
    return drawn(DART, {"G": 213, "g": 211, "S": 139, "R": 202, "r": 135}, ((0, 3), (4, 0)), (17, 16))


ICONS: Tuple[Tuple[str, int, int, int, Callable[[Rows], Rows]], ...] = (
    ("Short Sword", 0xFC0A, 2427, 2432, shorter_blade),
    ("Inixhide", 0xFC02, 2428, 2433,
     lambda r: glow(r, lambda p, x, y: p in (0x89, 0x8A), GREEN)),
    ("Cloak of Protection +1", 0xFBE3, 2429, 2434,
     lambda r: shining(r, lambda p, x, y: p in (0x8A, 0x8B, 0x8C) and (x + y) % 2 == 0, VIOLET)),
    ("Pehtucl's Ring of Protection +1", 0xFA1C, 2430, 2435, lambda r: shining(r, lambda p, x, y: p == 0x3A, VIOLET)),
    ("Ring of Protection +1", 0xFA1C, 2431, 2436, lambda r: glow(r, lambda p, x, y: p == 0x3A, WATER)),
    ("Bone Helm", 0xFC03, 2437, 2438, lambda r: recolour(r, BONE)),
    ("Kreenfang", 0xFC0D, 2446, 2447, lambda r: glow(r, lambda p, x, y: p in BLADE, GREEN)),
    ("Shadowseeker", 0xFC0A, 2448, 2449, itemart.drawing("shadowseeker")),
    ("Bone Short Sword", 0xFC0C, 2419, 2420, shorter_blade),
    ("Bone Axe", 0xFB61, 2421, 2422, lambda r: recolour(r, AXE_BONE)),
    ("Obsidian Short Sword", 0xFC0B, 2488, 2489, shorter_blade),
    ("Obsidian Axe", 0xFB61, 2490, 2491, lambda r: recolour(r, AXE_OBSIDIAN)),
    ("Torch", 0xFC05, lightart.TORCH, lightart.TORCH + 1, lambda _: lightart.drawing(lightart.TORCH)),
    ("Lantern", 0xFC01, lightart.LANTERN, lightart.LANTERN + 1, lambda _: lightart.drawing(lightart.LANTERN)),
    ("Lantern of Continual Light", 0xFC01, lightart.LIGHT_LANTERN, lightart.LIGHT_LANTERN + 1,
     lambda _: lightart.drawing(lightart.LIGHT_LANTERN)),
    ("Lantern of Continual Darkness", 0xFC01, lightart.DARK_LANTERN, lightart.DARK_LANTERN + 1,
     lambda _: lightart.drawing(lightart.DARK_LANTERN)),
    ("Eternal Light Coin necklace", 0x86DD, lightart.COIN, lightart.COIN + 1, lambda _: lightart.drawing(lightart.COIN)),
    # the game's only great axe is its Great Axe +3, its green gem (1, 2) the magic: a plain one's
    # has the handle's mauves there
    ("Great Axe", 0xFC06, 2492, 2493, lambda r: recolour(r, {1: 58, 2: 59})),
    # the game's obsidian maces are its Blackmace alone: a plain one, the Mace's head in obsidian
    ("Obsidian Mace", 0xFB5D, 2486, 2487, lambda r: recolour(r, MACE_OBSIDIAN)),
    # magic weapons of kinds the game has none of (worldgear.py): the game's magic look; Gutterknot's root
    # and Deepbiter's stone the green;
    # Windlash's cords the air's (a wind spirit's blessing), Greenbright's blade the green (the
    # Green Age's iron)
    ("Gutterknot", 0xFB5F, 2494, 2495, namedicons.sprite(namedicons.GUTTERKNOT, GREEN)),
    ("Deepbiter", 0xFB46, 2496, 2497, lambda r: glow(r, lambda p, x, y: p in PICK_HEAD and (x + y) % 2 == 0, GREEN)),
    ("Windlash", 0xFC08, 2498, 2499, lambda r: shining(r, lambda p, x, y: p in (59, 60, 61), SKY)),
    ("Greenbright", 0xFC0A, 2500, 2501, lambda r: glow(shorter_blade(r), lambda p, x, y: p in BLADE or p in (160, 161), GREEN)),
    # the bracers have no burning story (Alagorn's: steel cuffs that ward), so the sequel's own bracers'
    # colours: its Bracer +1 green, its Bracer +3 the water's; the two weaker tiers green, the two
    # stronger the water's (never fire by default, the user's ask, 2026-11-29)
    ("Bracers of Defense AC 8", 0xFC01, 2736, 2737, namedicons.bracers(8, GREEN)),  # (laced leather: the sequel's plain Bracer's)
    # the sequel's plain Bracer its people carry (ravicons' swap; the shops' are the AC 8 pair): plain hide bands
    ("Bracers of Defense AC 9", 0xFC01, 2738, 2739, namedicons.bracers(9, GREEN)),
    ("Bracers of Defense", 0xFC01, 2502, 2503, namedicons.bracers(6, GREEN)),
    ("Bracers of Defense AC 5", 0xFC01, 2730, 2731, namedicons.bracers(5, GREEN)),
    ("Bracers of Defense AC 4", 0xFC01, 2732, 2733, namedicons.bracers(4, WATER)),
    ("Bracers of Defense AC 2", 0xFC01, 2734, 2735, namedicons.bracers(2, WATER)),
    # metal versions of the plain weapons the game has none of in metal: their heads and blades
    # in the metal long sword's colours
    ("Metal Dagger", 0xFB5A, 2504, 2505, lambda r: recolour(r, STONE_TO_METAL)),
    ("Metal Mace", 0xFB5D, 2506, 2507, lambda r: recolour(r, LIGHT_TO_METAL)),
    ("Metal Great Axe", 0xFC06, 2508, 2509, lambda r: recolour(r, {1: 58, 2: 59, **TEAL_TO_METAL})),
    ("Stone Pick", 0x10000 - BROKEN_WEAPON, STONE_PICK, 1494, lambda r: r),  # (its picture the Hot Springs' pick's own, as it is)
    ("Metal Pick", 0xFB46, 2510, 2511, lambda r: recolour(r, PICK_TO_METAL)),
    ("Metal Polearm", 0xFB5E, 2512, 2513, lambda r: recolour(r, LIGHT_TO_METAL)),
    ("Metal Cahulaks", 0xFB5C, 2670, 2671, lambda r: recolour(r, LIGHT_TO_METAL)),  # (the champions' mul's)
    # an earth or fire cleric-warrior's start (weaponchoice.py): the blades in the obsidian axe's blacks
    ("Obsidian Cahulaks", 0xFB5C, 2674, 2675, lambda r: recolour(r, AXE_OBSIDIAN)),
    # the caravan's Cahulaks +2 (worldgear.cahulaks_chunks): its own picture, every pixel of its blades
    # in the water's colours, where Arant's Cahulaks +1 (the game's object) shines every other in
    # the fire's
    ("Cahulaks +2", 0xFB5C, 2672, 2673, lambda r: glow(r, lambda p, x, y: 210 <= p <= 213, WATER)),
    # the magic cahulaks (worldgear.py), drawn: Emberlash, black glass with embers inside; Ironwhirl, iron
    # hooks on a chain
    ("Emberlash", 0xFB5C, 2676, 2677, itemart.drawing("emberlash")),
    ("Ironwhirl", 0xFB5C, 2678, 2679, itemart.drawing("ironwhirl")),
    # the circlet and the crown (worldgear.py), drawn; on the map, the Ring's
    ("Arrowbane", 0xFA1C, 2514, 2515, circlet_icon),
    ("Sunking Crown", 0xFA1C, 2516, 2517, crown_icon),
    # the Warden's Plate (worldgear.py): the Chain armour's pieces and the Helm, in plate
    ("Warden's Chest", 0xFBF4, 2538, 2539, plate_icon(CHAIN_TO_PLATE, (213, 214))),
    ("Warden's Arms", 0xFBF3, 2540, 2541, plate_icon(CHAIN_TO_PLATE, (213, 214, 215))),
    ("Warden's Legs", 0xFBF2, 2542, 2543, plate_icon(CHAIN_TO_PLATE, (213, 215, 216))),
    ("Warden's Helm", 0xFC03, 2544, 2545, plate_icon(LEATHER_TO_PLATE, (138, 139, 140), stride=2)),
    # the Chitinward (worldgear.py): drawn shell plates, shared with the sequel
    ("Chitinward", 0xFBF7, 2740, 2741, namedicons.sprite(namedicons.CHITINWARD_CHEST, GREEN)),
    ("Chitinward Arms", 0xFBF6, 2742, 2743, namedicons.sprite(namedicons.CHITINWARD_ARMS, GREEN)),
    ("Chitinward Legs", 0xFBF5, 2744, 2745, namedicons.sprite(namedicons.CHITINWARD_LEGS, GREEN)),
    # the Cloak and Boots of Elvenkind (worldgear.py): the Cloak's and the Boots'
    ("Cloak of Elvenkind", 0xFBE3, 2546, 2547, elven_cloak_icon),
    ("Boots of Elvenkind", 0xFBE5, 2548, 2549,
     lambda r: shining(recolour(r, BOOTS_TO_ELVEN), lambda p, x, y: 53 <= p <= 56, LEAF, GREEN)),
    ("Boots of Speed", 0xFBE5, 2668, 2669,
     lambda r: glow(recolour(r, BOOTS_TO_SPEED), lambda p, x, y: p in (77, 221, 78) and (x + y) % 2 == 0, GREEN)),
    # the Searing Blade (worldgear.py): the obsidian short sword's, its whole blade in the fire colours
    ("Searing Blade", 0xFC0B, 2550, 2551,
     lambda r: glow(shorter_blade(r), lambda p, x, y: p in BLADE or p in (208, 209, 210), FIRE)),
    # the magic axes (worldgear.py): the bone and obsidian Axes and the metal Great Axe, every other
    # pixel of their heads shining: Drakejaw's the drake's fire, Glasshewer's violet (the sequel's magic
    # axe's), Headsman's fire (the user's)
    ("Drakejaw", 0xFB61, 2554, 2555, namedicons.sprite(namedicons.DRAKEJAW, FIRE)),
    ("Glasshewer", 0xFB61, 2556, 2557, namedicons.sprite(namedicons.GLASSHEWER, MIND)),
    ("Headsman", 0xFC06, 2558, 2559,
     lambda r: glow(recolour(r, {1: 58, 2: 59, **TEAL_TO_METAL}), lambda p, x, y: 208 <= p <= 215 and (x + y) % 2 == 0, FIRE)),
    # the weapons for those who had too few (worldgear.py): the metal Dagger, the obsidian and bone
    # Short Swords and the metal Polearm, every other pixel of their blades shining, as their stories
    # have it (Linebreaker the water's as the sequel's magic polearm, Spellthorn's thorns the green): Galefang's the air's (the air clerics' blade), Mindshard's the mind's
    # violet, Stillwater's the water's
    ("Galefang", 0xFB5A, 2564, 2565,
     lambda r: shining(recolour(r, STONE_TO_METAL), lambda p, x, y: p in STONE_TO_METAL.values() and (x + y) % 2 == 0, SKY)),
    ("Mindshard", 0xFC0B, 2566, 2567,
     lambda r: glow(shorter_blade(r), lambda p, x, y: (p in BLADE or p in (208, 209, 210)) and (x + y) % 2 == 0, MIND)),
    ("Stillwater", 0xFC0C, 2568, 2569,
     lambda r: glow(shorter_blade(r), lambda p, x, y: p in (0x92, 0x94, 0x98, 0x9C) and (x + y) % 2 == 0, WATER)),
    ("Linebreaker", 0xFB5E, 2570, 2571, itemart.drawing("linebreaker")),
    ("Spellthorn Polearm", 0xFB5E, 2572, 2573, namedicons.sprite(namedicons.SPELLTHORN_POLEARM, GREEN)),
    ("Spellthorn", 0xFC05, 2762, 2763, namedicons.sprite(namedicons.SPELLTHORN, GREEN)),
    # the bone and obsidian Great Axes (weaponchoice.py): the Great Axe +3's, without its green gem,
    # its teal head in the bone long sword's whites and the obsidian long sword's greys
    ("Bone Great Axe", 0xFC06, 2574, 2575, lambda r: recolour(r, {1: 58, 2: 59, **TEAL_TO_BONE})),
    ("Obsidian Great Axe", 0xFC06, 2576, 2577, lambda r: recolour(r, {1: 58, 2: 59, **TEAL_TO_OBSIDIAN})),
    # the bone Dagger (weaponchoice.py): the obsidian Dagger's, its blade in the bone weapons' whites
    ("Bone Dagger", 0xFB60, 2578, 2579, lambda r: recolour(r, DAGGER_BONE)),
    # the robes (robes.py), drawn
    ("Ashen Robe", 0xFBE3, 2580, 2581, ashen_robe_icon),
    ("Veiled Robe", 0xFBE3, 2582, 2583, veiled_robe_icon),
    # the girdles, the bow and the amulet (worldgear.py): the Belt's, its brightest leather glowing
    # violet; the Belt in red silk with gold flecks; the Bow, its string in the water's; the
    # Necklace, every other pixel of its cord violet
    ("Girdle of Back Defense", 0xFBE6, 2606, 2607,
     lambda r: shining(r, lambda p, x, y: p in (137, 138) and (x + y) % 2 == 0, VIOLET)),
    ("Golden Girdle of Urnst", 0xFBE6, 2608, 2609, urnst_icon),
    ("Amulet of Magic Resistance", 0x86DD, 2612, 2613,
     lambda r: shining(r, lambda p, x, y: 17 <= p <= 20 and (x + y) % 2 == 0, VIOLET)),
    # the Spellarcher's spell arrows (spellarrows.py): the game's Arrows, their heads in the spell's
    # colours: Burning Hands' fire, Chill Touch's icy white and blue, Shocking Grasp's gold and white,
    # Vampiric Touch's violet
    ("Burning Arrows", 0xFBD2, 2614, 2615, lambda r: glow(r, arrow_head, FIRE)),
    ("Chill Arrows", 0xFBD2, 2616, 2617, lambda r: shining(r, arrow_head, CHILL)),
    ("Shocking Arrows", 0xFBD2, 2618, 2619, lambda r: shining(r, arrow_head, SHOCK)),
    # (Vampiric Touch's shine the mind's violet the game cycles, in both games the violet run: the user's, 2026-11-30)
    ("Vampiric Arrows", 0xFBD2, 2620, 2621, lambda r: shining(r, arrow_head, VIOLET, MIND)),
    # the game's own Sling +1 (in a chest, object 1068) names a picture, object 2644, that its data
    # hasn't: blank in a shop or a pack. The Sling's, every other pixel of its strap in the green (the sequel's Sling's)
    ("Sling +1", 0xFC09, 2644, 2645, lambda r: glow(r, lambda p, x, y: 137 <= p <= 140 and (x + y) % 2 == 0, GREEN)),
    # the magic shields (worldgear.py), drawn (namedicons.py): Gutterward's sinew-bound planks, its fittings
    # the water's (the sewers'); Ironbulwark's forged boss and rim green, the Green Age's iron (Alagorn's
    # story; as Greenbright's)
    ("Gutterward", 0xFB5B, 2586, 2587, namedicons.sprite(namedicons.GUTTERWARD, WATER)),
    ("Ironbulwark", 0xFC04, 2588, 2589, namedicons.sprite(namedicons.IRONBULWARK, GREEN)),
    # the weapons for the kits with too few (worldgear.py): the bone and obsidian Daggers, every
    # other pixel of their blades shining (Nightsliver's the fire cooled into it; Hayneedle's the water's: a water cleric
    # prayed over it); the Bow, its string; the Chatkcha, its blades (the air's: the air clerics
    # blessed it)
    ("Hayneedle", 0xFB60, 2590, 2591, namedicons.sprite(namedicons.HAYNEEDLE, WATER)),
    ("Nightsliver", 0xFB60, 2592, 2593, namedicons.sprite(namedicons.NIGHTSLIVER, FIRE)),
    ("Dunesong", 0xFC07, 2594, 2595, itemart.drawing("dunesong")),
    # the Spellarcher's bow (spellarrows.FINE_BOW), drawn: no magic, so no glint
    ("Fine Bow", 0xFC07, itemart.FINE_BOW, itemart.FINE_BOW + 1, itemart.drawing("fine-bow")),
    ("Skycutter", 0xFC0E, 2596, 2597, lambda r: shining(r, lambda p, x, y: 158 <= p <= 162 and (x + y) % 2 == 0, SKY)),
    # Wake of the Ravager's weapon kinds (worldgear.py): on the map, the obsidian Long Sword, the Gythka,
    # the Quarterstaff and the Chatkcha
    ("Great Sword", 0xFC0B, 2680, 2681, longer_blade),
    ("Lotulis", 0xFC0D, 2682, 2683, lotulis_icon),
    ("Double Spear", 0xFC05, 2684, 2685, double_spear_icon),
    ("Trikal", 0xFC05, 2686, 2687, trikal_icon),
    ("Javelin", 0xFC05, 2688, 2689, javelin_icon),
    ("Darts", 0xFC0E, 2690, 2691, darts_icon),
    # the sequel's Darts +1 (worldgear.DARTS_1, the arena's defiler champion's): their points in the
    # green, as the sequel's magic darts shine (RAVAGER_SHINE)
    ("Darts +1", 0xFC0E, 2692, 2693, lambda r: glow(darts_icon(), lambda p, x, y: p in DART_POINT, GREEN)),
    # the Javelin +1 (worldgear.JAVELIN_1, on the slave pens' weapon rack): its head in the green, as
    # the sequel's Javelin +2's
    ("Javelin +1", 0xFC05, 2694, 2695, lambda r: glow(javelin_icon(r), lambda p, x, y: p in BLADE_METAL, GREEN)),
    # their metal two-handed sword (the metal Long Sword's, longer), lotulis (the Gythka's blades
    # kept) and javelin (its head in the metal greys) (the user's, 2026-11-25)
    ("Metal Great Sword", 0xFC0A, 2696, 2697, longer_blade),
    ("Metal Lotulis", 0xFC0D, 2698, 2699, metal_lotulis_icon),
    ("Metal Javelin", 0xFC05, 2700, 2701, metal_javelin_icon),
    # ... and their magic ones (worldgear.RAVAGER_MAGIC): the heads and blades shining, every other
    # pixel of a +1's or of a +2 beside a +3, every pixel of the stronger, in the colour the sequel's
    # own of that item shines in (RAVAGER_SHINE; one it hasn't, as its kind's)
    ("Double Spear +1", 0xFC05, 2702, 2703, burning(double_spear_icon, BLADE_METAL, shine=RAVAGER_SHINE["Double Spear +1"])),
    ("Double Spear +2", 0xFC05, 2704, 2705, burning(double_spear_icon, BLADE_METAL, False, RAVAGER_SHINE["Double Spear +2"])),
    ("Trikal +1", 0xFC05, 2706, 2707, itemart.drawing("trikal-plus1")),
    ("Trikal +2", 0xFC05, 2708, 2709, itemart.drawing("trikal-plus2")),
    ("Lotulis +1", 0xFC0D, 2710, 2711, burning(lotulis_icon, tuple(GYTHKA_STONE.values()), shine=RAVAGER_SHINE["Lotulis +1"])),
    ("Lotulis +2", 0xFC0D, 2712, 2713, burning(metal_lotulis_icon, LOTULIS_METAL, False, RAVAGER_SHINE["Lotulis +2"])),
    ("Great Sword +2", 0xFC0A, 2714, 2715, itemart.drawing("great-sword-plus2")),
    ("Great Sword +3", 0xFC0A, 2716, 2717, itemart.drawing("great-sword-plus3")),
    # the obsidian lotulis (fire clerics') and the bone great sword (water clerics': the bone Long
    # Sword's, longer: cut a row higher, above its guard) (the user's, 2026-11-25), and their +1s: the lotulis' blades burning, the
    # sword's blade in the water's colours (as Hayneedle's: a water cleric prayed over it)
    ("Obsidian Lotulis", 0xFC0D, 2718, 2719, obsidian_lotulis_icon),
    ("Bone Great Sword", 0xFC0C, 2720, 2721, lambda r: longer_blade(r, cut=7)),
    ("Obsidian Lotulis +1", 0xFC0D, 2722, 2723, burning(obsidian_lotulis_icon, LOTULIS_OBSIDIAN)),
    ("Bone Great Sword +1", 0xFC0C, 2724, 2725,
     lambda r: glow(longer_blade(r, cut=7), lambda p, x, y: p in SWORD_BONE and (x + y) % 2 == 0, WATER)),
)
PICTURES: Dict[str, int] = {name: 0x10000 - number for name, _, number, _, _ in ICONS}  # an item's +0

# the game's own magic items whose icons have nothing in the colours it cycles, so they don't shine
# as its others do: (name, its object, the icon made from its own, a picture number of its own or
# None). With None the object's icon is its alone and changes in place; with a number the icon is
# shared (the Cahulaks +1's with the plain Cahulaks, the two rings' with each other and the plain
# Ring), and the object is given a picture of its own, the shining one. Weapons shine as their story or
# the sequel's own of the kind has it (Terror Blade and Dag's Dagger the mind's violet, Hornblade and
# Blackmace the green, the Cahulaks +1 the fire as the sequel's cahulaks; fire is no default); the rest
# every other pixel in the
# water's (the leather helm's and the Drake Armor's in the fire's), tinted with their own colour
# where it is green and shining in the green the game cycles (`shining`, GREEN). Tanelyv's chest
# piece is object 2004 (its item names picture -2004; the Wyrm Temple's script 161 makes it with
# the arm and leg pieces, 1362 and 1363), its icon 2248 its own.
LEAF_GREEN = (53, 54, 55, 56, 55, 54)  # (the Silk Armor's and the Living Cloak's greens, which no region changes)
TANELYV_CHEST = 2004
SHINE: Tuple[Tuple[str, int, Callable[[Rows], Rows], Optional[int]], ...] = (
    ("Parting Staff", 30044, lambda r: glow(r, lambda p, x, y: 158 <= p <= 161, WATER), None),
    ("Chameleon Gloves", 30020, lambda r: glow(r, lambda p, x, y: 24 <= p <= 30 and (x + y) % 2 == 0, WATER), None),
    # weapons: every other pixel of the blade or head shining
    ("Hornblade", 2270, lambda r: glow(r, lambda p, x, y: (60 <= p <= 65 or p in (194, 195)) and (x + y) % 2 == 0, GREEN), None),
    ("Cahulaks +1", 30003, lambda r: glow(r, lambda p, x, y: 210 <= p <= 213 and (x + y) % 2 == 0, FIRE), 2653),
    ("Dag's Dagger", 30005, lambda r: glow(r, lambda p, x, y: p in BLADE_METAL and (x + y) % 2 == 0, MIND), None),
    ("Terror Blade", 2041, lambda r: glow(r, lambda p, x, y: 208 <= p <= 210 and (x + y) % 2 == 0, MIND), None),
    ("Blackmace", 30006, lambda r: glow(r, lambda p, x, y: p in BLADE_METAL and (x + y) % 2 == 0, GREEN), None),
    # armour and worn things: every other pixel of their brightest shades in the water's
    ("Shimmer Armor", 30014, lambda r: glow(r, lambda p, x, y: 134 <= p <= 138 and (x + y) % 2 == 0, WATER), None),
    ("Drake Armor", 30013, lambda r: glow(r, lambda p, x, y: 134 <= p <= 138 and (x + y) % 2 == 0, FIRE), None),
    ("Silk Armor", 2008, lambda r: shining(r, lambda p, x, y: 51 <= p <= 56 and (x + y) % 2 == 0, LEAF_GREEN, GREEN), None),
    ("Tanelyv's Chest Armor", TANELYV_CHEST, lambda r: glow(r, lambda p, x, y: 209 <= p <= 213 and (x + y) % 2 == 0, WATER), None),
    ("Tanelyv's Arm Armor", 1362, lambda r: glow(r, lambda p, x, y: 209 <= p <= 213 and (x + y) % 2 == 0, WATER), None),
    ("Tanelyv's Leg Armor", 1363, lambda r: glow(r, lambda p, x, y: 209 <= p <= 213 and (x + y) % 2 == 0, WATER), None),
    ("Grey's Scale Legs", 2531, lambda r: glow(r, lambda p, x, y: 209 <= p <= 213 and (x + y) % 2 == 0, WATER), None),
    ("Grey's Scale Arms", 2518, lambda r: glow(r, lambda p, x, y: 209 <= p <= 213 and (x + y) % 2 == 0, WATER), None),
    ("Living Cloak", 30022, lambda r: shining(r, lambda p, x, y: 69 <= p <= 73 and (x + y) % 2 == 0, LEAF_GREEN, GREEN), None),
    # jewellery and the orb: the gold or the gem
    ("Golden Torque", 30052, lambda r: glow(r, lambda p, x, y: 179 <= p <= 187 and (x + y) % 2 == 0, FIRE), None),
    ("Light of Dawn", 30008, lambda r: glow(r, lambda p, x, y: p in (58, 66, 200) and (x + y) % 2 == 0, WATER), 2654),
    ("El's Ring", 30012, lambda r: glow(r, lambda p, x, y: p in (58, 66, 200) and (x + y) % 2 == 0, WATER), 2655),
    ("Orb of Knowledge", 31014, lambda r: glow(r, lambda p, x, y: 208 <= p <= 211, WATER), None),
    # the Gythka +2 (worldgear.ELVEN_GYTHKA), drawn: it had the game's Gythka +1's picture
    ("Gythka +2", 2534, itemart.drawing("gythka-plus2"), None),
    # the game's magic items with only a pixel or two in a cycled run, a glint too small to see: every other
    # pixel of their brightest shades in that run as well (ravglow gives the sequel's the same rule, so an
    # item that crosses glows alike in both games: the user's, 2026-11-29)
    ("Helm of Might", 1519, lambda r: brighter(r, (136, 137, 138, 140), GREEN), None),
    ("Soulcrusher", 1607, lambda r: brighter(r, (61, 71, 72, 140, 213, 214, 215), GREEN), None),
    # (one picture: its bone head at the upper left, not its gold fletching, the user's ask, 2026-11-30)
    ("Arrows +1, +2, +3", 2273, lambda r: brighter(r, (146, 151, 152, 156), MIND), None),
    ("El's Drinker", 30001, lambda r: brighter(r, (161, 213, 214, 215, 216, 217), FIRE), None),
    ("Balk's Staff", 30004, lambda r: brighter(r, (173, 185, 187), FIRE), None),
    ("El's Shield", 30015, lambda r: brighter(r, (24, 56, 160), WATER), None),
    ("Helm of Contemplation", 30019, lambda r: brighter(r, (212, 213, 215), MIND), None),
    ("Quicksilver Glove", 30021, lambda r: brighter(r, (25, 26, 29, 30), GREEN), None),
    ("Wand of Missiles", 31007, lambda r: brighter(r, (167, 168, 232), FIRE), None),
    ("Wildwynd Wand", 31009, lambda r: brighter(r, (196, 200, 201), FIRE), None),
    ("Necklace", 31011, lambda r: brighter(r, (19, 20, 235), FIRE), None),
    ("Iron Necklace", 31012, lambda r: brighter(r, (23, 24, 233), FIRE), None),
)


def brighter(rows: Rows, colours: Tuple[int, ...], run: Tuple[int, ...]) -> Rows:
    """ROWS with every other pixel (by x + y) of COLOURS in RUN, the cycled colours a weak glint is in."""
    return glow(rows, lambda p, x, y: p in colours and (x + y) % 2 == 0, run)


def new_chunks(chunks: gff.Chunks) -> gff.Chunks:
    """The objects and pictures to add to the game's SEGOBJEX.GFF."""
    out: gff.Chunks = {}
    for _, plain, number, icon, make in ICONS:  # (_: the name)
        base = 0x10000 - plain
        record = bytearray(chunks[("OJFF", base)])
        old_icon, = struct.unpack_from("<H", record, OJFF_ICON)
        struct.pack_into("<H", record, OJFF_ICON, icon)
        out[("OJFF", number)] = bytes(record)
        if ("BMP ", base) in chunks:  # (the plain item's BMP of its own number, as the game's objects
            out[("BMP ", number)] = chunks[("BMP ", base)]  # have one; a necklace has none: kept so)
        source = PICK_PICTURE_FROM.get(_)
        if source is not None and ("OJFF", source) in chunks:
            old_icon, = struct.unpack_from("<H", chunks[("OJFF", source)], OJFF_ICON)
        rows = decode(chunks[("BMP ", old_icon)])
        out[("BMP ", icon)] = encode(make(rows))
    for _, obj, make, own in SHINE:
        if ("OJFF", obj) in chunks:
            icon, = struct.unpack_from("<H", chunks[("OJFF", obj)], OJFF_ICON)
            if ("BMP ", icon) in chunks:
                out[("BMP ", own or icon)] = encode(make(decode(chunks[("BMP ", icon)])))
                if own:  # (the object pointed at its own picture)
                    record = bytearray(chunks[("OJFF", obj)])
                    struct.pack_into("<H", record, OJFF_ICON, own)
                    out[("OJFF", obj)] = bytes(record)
    for i, icon in enumerate(BOX_TALL):  # (the item box's copies, from each picture as it ends up)
        picture = out.get(("BMP ", icon)) or chunks.get(("BMP ", icon))
        try:
            rows = decode(picture) if picture is not None else None
        except (ValueError, IndexError, struct.error):
            rows = None  # (not a picture: left without a copy)
        if rows:
            out[("BMP ", BOX_SMALL + i)] = encode(fit_box(rows))
    return out


def with_chunks(data: bytes, added: gff.Chunks, room: Optional[Dict[Tuple[str, int], int]] = None) -> bytes:
    """DATA (a GFF file, its table of contents last; types listing their ids as ranges have their
    offsets in GFFI index chunks, the others in the table itself) with ADDED appended: each added
    chunk (in place of one with its id, if there is one), the index chunks of their types grown
    by them (a type the file lacks added to the table, its ids listed one by one), and a new table of
    contents, the header pointing to it. Everything already in the
    file stays where it was. ROOM: bytes kept free after a chunk (not in its length: for it to be
    written bigger in place later)."""
    room = room or {}
    toc_offset, toc_length = struct.unpack_from("<II", data, 12)
    pos = toc_offset + 8
    count, = struct.unpack_from("<H", data, pos)
    pos += 2
    types = []  # [type, ranged, info]
    for _ in range(count):
        kind, n = struct.unpack_from("<4sI", data, pos)
        pos += 8
        if n & 0x80000000:
            total, index, runs = struct.unpack_from("<III", data, pos)
            pos += 12
            ranges = [list(struct.unpack_from("<II", data, pos + 8 * i)) for i in range(runs)]
            pos += 8 * runs
            types.append([kind, True, [total, index, ranges]])
        else:
            entries = [list(struct.unpack_from("<III", data, pos + 12 * i)) for i in range(n)]
            pos += 12 * n
            types.append([kind, False, entries])
    out = bytearray(data)
    gffi = next((info for kind, ranged, info in types if kind == b"GFFI" and not ranged), [])  # (none in a roster)
    known = {kind for kind, _, _ in types}
    for kind in sorted({k.encode("latin1") for k, _ in added} - known):  # (a type the file lacks: listed one by one,
        types.append([kind, False, []])  # after the file's own: the Loader's CERA in a roster, ravtransfer)
    for kind, ranged, info in types:
        ids = sorted(cid for (k, cid) in added if k.encode("latin1") == kind)
        if not ids:
            continue
        if not ranged:  # (listed one by one in the table of contents: each entry its place)
            for cid in ids:
                chunk = added[(kind.decode("latin1"), cid)]
                entry = next((e for e in info if e[0] == cid), None)
                if entry is None:
                    entry = [cid, 0, 0]
                    info.append(entry)
                    info.sort(key=lambda e: e[0])
                entry[1], entry[2] = len(out), len(chunk)
                out += chunk + bytes(room.get((kind.decode("latin1"), cid), 0))
            continue
        total, index, ranges = info
        entry = next(e for e in gffi if e[0] == index)
        table = data[entry[1]:entry[1] + entry[2]]
        listed, k = {}, 0  # id: (offset, length), in the order the runs give them
        for first, n in ranges:
            for cid in range(first, first + n):
                listed[cid] = struct.unpack_from("<II", table, 4 + 8 * k)
                k += 1
        for cid in ids:
            chunk = added[(kind.decode("latin1"), cid)]
            listed[cid] = (len(out), len(chunk))
            out += chunk + bytes(room.get((kind.decode("latin1"), cid), 0))
        # the game looks ids up in runs sorted by id (as the file's own are)
        ranges[:] = []
        new_table = bytearray(struct.pack("<I", len(listed)))
        for cid in sorted(listed):
            if ranges and ranges[-1][0] + ranges[-1][1] == cid:
                ranges[-1][1] += 1
            else:
                ranges.append([cid, 1])
            new_table += struct.pack("<II", *listed[cid])
        info[0] = len(listed)
        entry[1], entry[2] = len(out), len(new_table)
        out += new_table
    toc = bytearray(data[toc_offset:toc_offset + 4]) + bytes(4) + struct.pack("<H", len(types))
    for kind, ranged, info in types:
        if ranged:
            total, index, ranges = info
            toc += struct.pack("<4sIIII", kind, 0x80000000 | len(ranges), total, index, len(ranges))
            for first, n in ranges:
                toc += struct.pack("<II", first, n)
        else:
            toc += struct.pack("<4sI", kind, len(info))
            for cid, offset, length in info:
                toc += struct.pack("<III", cid, offset, length)
    # the game's own table ends with its free list, a word count where the table's second dword says,
    # then 8 bytes a hole: an empty one (count 0, the holes before not carried over). Without the count
    # that dword pointed at the last entry's length, and the game's next write of the file (the sequel's
    # roster: a character made) put its holes' count in that length's high word (101E1h: logs/
    # 2026-11-24-ravager-48h-sheet-play.md)
    toc += bytes(2)
    struct.pack_into("<I", toc, 4, len(toc) - 2)  # (as the game's own: the length less 2, the count)
    new_toc = len(out)
    out += toc
    struct.pack_into("<II", out, 12, new_toc, len(toc))
    return bytes(out)


# The new spells' icons (RESOURCE.GFF; game.NEW_SPELLS), ICON 21000 + the spell as the game's own,
# on the USE screen and the Effects screen. Cat's Grace: Strength's tile (ICON 21023: the spell Cat's
# Grace works as) in a tawny cat's golds, its glyph a cat's paw print in the game's dark line, with
# the light line below and right of it that its glyphs have. Erdlu Claw: Gaze Reflection's sandy
# tile, three claw scratches; Fogbolt: Armor's grey tile, its glyph taken off, a cloud with a bolt
# below; Reflected Image: Mirror Image's, one of its two figures left, the other hollow; Spook:
# Scare's purple tile, a ghost; Friends: Hold Person's warm tile, a heart.
RESOURCE_FILE = "RESOURCE.GFF"
STRENGTH_ICON, GAZE_ICON, CHARM_ICON, ARMOR_ICON = 21023, 21006, 21002, 21000
MIRROR_ICON, SCARE_ICON, HOLD_ICON = 21019, 21021, 21030
GRACE_ICON, CLAW_ICON, FOG_ICON, REFLECT_ICON, SPOOK_ICON, FRIENDS_ICON = range(21196, 21202)
GRACE_FILL = {163: 168, 76: 169, 77: 65, 75: 168, 78: 170, 134: 205}
GRACE_FRAME = {60: 170, 145: 169, 147: 170, 133: 205, 203: 207, 134: 205}
GLYPH, GLYPH_LIGHT = 204, 170
CAT_PAW = (  # (a paw print: four toes over the pad)
    ".....DD..DD.....",
    "....DDD..DDD....",
    "....DD....DD....",
    ".DD..........DD.",
    ".DDD........DDD.",
    "..DD..DDDD..DD..",
    ".....DDDDDD.....",
    "....DDDDDDDD....",
    "....DDDDDDDD....",
    ".....DDDDDD.....",
)
CAT_TOP = 3


def cat_icon(strength: Rows) -> Rows:
    """Cat's Grace's icon from Strength's."""
    n = len(strength)
    out = [list(r) for r in strength]
    for y in range(n):
        for x in range(n):
            p = out[y][x]
            if x in (0, n - 1) or y in (0, n - 1):
                out[y][x] = GRACE_FRAME.get(p, GRACE_FILL.get(p, 170))
            elif p in (204, 147):  # Strength's glyph and its light line: filled in from the left
                out[y][x] = out[y][x - 1] if x > 1 else 169
            else:
                out[y][x] = GRACE_FILL.get(p, 169)
    glyph = {(x, CAT_TOP + j) for j, line in enumerate(CAT_PAW) for x, ch in enumerate(line) if ch == "D"}
    for x, y in glyph:
        if (x + 1, y + 1) not in glyph and 0 < x + 1 < n - 1 and 0 < y + 1 < n - 1:
            out[y + 1][x + 1] = GLYPH_LIGHT
    for x, y in glyph:
        out[y][x] = GLYPH
    return out


CLAW_GLYPH = (  # (three claw scratches)
    ".....D....D....D",
    "....DD...DD...DD",
    "...DD...DD...DD.",
    "...DD...DD...DD.",
    "..DD...DD...DD..",
    "..DD...DD...DD..",
    ".DD...DD...DD...",
    ".DD...DD...DD...",
    ".D....D....D....",
)
FOG_GLYPH = (  # (a cloud with a bolt below)
    "......DDD.......",
    "...DDD...D......",
    "..D.......DDD...",
    ".D...........D..",
    ".DDDDDDDDDDDDD..",
    "......DD........",
    ".....DD.........",
    "....DDDDDD......",
    "........DD......",
    ".......DD.......",
    "......DD........",
    "......D.........",
)
CHARM_GLYPH = {174, 178, 74, 75}  # (Charm Person's and Scare's glyphs: their dark and light lines)
CHARM_FILL = (177, 176)  # (... filled in with its tile's own purples)
ARMOR_GLYPH, ARMOR_FILL = {208, 214}, (211, 212)  # (Armor's: its dome's lines, and its greys)
FOG_DARK, FOG_LIGHT = 208, 214
GHOST_GLYPH = (  # (a ghost: a hooded head, two eyes, a ragged hem)
    ".....DDDDDD.....",
    "....D......D....",
    "...D........D...",
    "...D..D..D..D...",
    "...D..D..D..D...",
    "...D........D...",
    "...D...DD...D...",
    "...D........D...",
    "...D........D...",
    "...D.D.DD.D.D...",
    "...DD.D..D.DD...",
)
HEART_GLYPH = (  # (a heart)
    "...DDD....DDD...",
    "..D...D..D...D..",
    ".D.....DD.....D.",
    ".D............D.",
    ".D............D.",
    "..D..........D..",
    "...D........D...",
    "....D......D....",
    ".....D....D.....",
    "......D..D......",
    ".......DD.......",
)
HOLD_GLYPH, HOLD_FILL = {134, 150}, (139, 140)  # (Hold Person's glyph lines, and its tile's tans)
HEART_DARK, HEART_LIGHT = 134, 150
MIRROR_GREEN = 42  # (Mirror Image's tile's green; its dark and pale teals below)
HAND_MIRROR = (  # (a hand mirror, a figure in its glass: D the frame, P the glass, F the figure)
    ".....DDDDDD.....",
    "....DPPPPPPD....",
    "...DPPPFFPPPD...",
    "...DPPPFFPPPD...",
    "...DPPFFFFPPD...",
    "...DPPPFFPPPD...",
    "...DPPPFFPPPD...",
    "...DPPFPPFPPD...",
    "....DPPPPPPD....",
    ".....DDDDDD.....",
    ".......DD.......",
    ".......DD.......",
    "......DDDD......",
)
HAND_MIRROR_COLOURS = {"D": 70, "P": 216, "F": 70}


def glyph_icon(base: Rows, old: Set[int], fill: int, glyph: Tuple[str, ...], top: int, dark: int,
               light: int) -> Rows:
    """BASE's tile with its glyph (colours OLD inside the frame) filled in with FILL and GLYPH drawn
    from row TOP in DARK, its light line LIGHT below and right of it."""
    n = len(base)
    out = [list(r) for r in base]
    for y in range(1, n - 1):
        for x in range(1, n - 1):
            if out[y][x] in old:
                out[y][x] = fill
    points = {(x, top + j) for j, line in enumerate(glyph) for x, ch in enumerate(line) if ch == "D"}
    for x, y in points:
        if (x + 1, y + 1) not in points and 0 < x + 1 < n - 1 and 0 < y + 1 < n - 1:
            out[y + 1][x + 1] = light
    for x, y in points:
        out[y][x] = dark
    return out


def claw_icon(gaze: Rows) -> Rows:
    """Erdlu Claw's icon from Gaze Reflection's."""
    return glyph_icon(gaze, {129, 60, 182, 183}, 180, CLAW_GLYPH, 3, 129, 183)


def untiled(base: Rows, old: Set[int], fills: Tuple[int, int]) -> Rows:
    """BASE's tile with its glyph (colours OLD inside the frame) taken off, each pixel of it one of
    FILLS, by turns."""
    n = len(base)
    out = [list(r) for r in base]
    for y in range(1, n - 1):
        for x in range(1, n - 1):
            if out[y][x] in old:
                out[y][x] = fills[(x + y) % 2]
    return out


# The mirrored eye and the glint off its upper rim.
GAZE_GLYPH = (
    "...........W....",
    "..........WWW...",
    ".....DDDD..W....",
    "...DDWWWWDD.....",
    "..DWWDBBBDWD....",
    ".DWWDBWDDDBWD...",
    ".DWWDBDDDBDWWD..",
    "..DWSDBBBDWSD...",
    "...DDSSSSSDD....",
    ".....DDDDD......",
)


def gaze_icon(gaze: Rows) -> Rows:
    """Gaze Reflection on its original Minor Spell Turning stone."""
    out = untiled(gaze, {129, 60}, (181, 182))
    ink = {"D": 129, "W": 46, "S": 31, "B": 40}
    draw_on(out, GAZE_GLYPH, ink, 0, 3)
    return out


def fog_icon(armor: Rows) -> Rows:
    """Fogbolt's icon from Armor's grey tile: its glyph taken off, then the cloud and bolt in its
    dark grey with its light line."""
    return glyph_icon(untiled(armor, ARMOR_GLYPH, ARMOR_FILL), set(), 0, FOG_GLYPH, 2, FOG_DARK, FOG_LIGHT)


def reflect_icon(mirror: Rows) -> Rows:
    """Reflected Image's icon from Mirror Image's tile: its two tall mirrors taken off (the tile's
    green within its border), and one hand mirror with one figure in its glass."""
    n = len(mirror)
    out = [list(r) for r in mirror]
    for y in range(1, n - 1):
        for x in range(1, n - 1):
            out[y][x] = MIRROR_GREEN
    for j, line in enumerate(HAND_MIRROR):
        for x, ch in enumerate(line):
            if ch in HAND_MIRROR_COLOURS:
                out[1 + j][x] = HAND_MIRROR_COLOURS[ch]
    return out


def spook_icon(scare: Rows) -> Rows:
    """Spook's icon from Scare's: its glyph taken off, a ghost in its dark line."""
    return glyph_icon(untiled(scare, CHARM_GLYPH, CHARM_FILL), set(), 0, GHOST_GLYPH, 3, 174, 178)


def friends_icon(hold: Rows) -> Rows:
    """Friends' icon from Hold Person's: its glyph taken off, a heart in its dark line."""
    return glyph_icon(untiled(hold, HOLD_GLYPH, HOLD_FILL), set(), 0, HEART_GLYPH, 3, HEART_DARK, HEART_LIGHT)


# A thief's Pick Pockets button (DSCLOG's PICK POCKETS: ICON 3048, where a priest's Turn Undead
# is, ICON 3044-3047 by element): Turn Undead's earth tile, its glyph taken off, a drawstring purse
# in its dark line with a gold coin in it.
TURN_EARTH_ICON, PICK_ICON = 3045, 3048
# The Spellarcher's arrows buttons (spellarrows.py; DSCLOG's PP_SHOW), ICON 3049-3052 after the
# purse's, one for each touch spell: its tile (ICON 21000 + the spell), the hand taken off, an arrow
# in the hand's dark line with its light line below and right: the touch spell, the hand's dark and
# light lines, and the tile's two fills.
ARROW_BUTTONS = {3049: (1, 202, 149, (164, 44)), 3050: (3, 49, 217, (73, 162)),
                 3051: (10, 254, 160, (159, 158)), 3052: (39, 254, 211, (209, 208))}
ARROW_GLYPH = (
    "..........DDDD..",
    "...........DDD..",
    "..........D.DD..",
    ".........D...D..",
    "........D.......",
    ".......D........",
    "......D.........",
    ".....D..........",
    "..D.D...........",
    "...D............",
    "..D.D...........",
)
TURN_GLYPH, TURN_FILL = {129, 141}, (136, 137)  # (the earth tile's glyph lines, and its browns)
PURSE_GLYPH = (  # (a purse: its tie and drawstring over the bag)
    "......D..D......",
    ".......DD.......",
    ".....DDDDDD.....",
    "......D..D......",
    ".....D....D.....",
    "....D......D....",
    "...D........D...",
    "..D..........D..",
    "..D..........D..",
    "..D..........D..",
    "...D........D...",
    "....DDDDDDDD....",
)
PURSE_COIN = {(7, 9): 45, (8, 9): 45, (7, 10): 64, (8, 10): 65, (6, 10): 65, (9, 10): 64, (7, 11): 65, (8, 11): 64}


def pick_icon(earth: Rows) -> Rows:
    """The Pick Pockets button's icon from Turn Undead's earth one."""
    out = glyph_icon(untiled(earth, TURN_GLYPH, TURN_FILL), set(), 0, PURSE_GLYPH, 2, 129, 141)
    for (x, y), colour in PURSE_COIN.items():
        out[y][x] = colour
    return out


# Wake of the Ravager's Pick Pockets button (DSCLOG2's PICK POCKETS: the same ICON 3048, in the Loader's
# RESOURC2.GFF), from the sequel's own earth Turn Undead (its ICON 3045, PLNR, its palette): its glyph's
# dark and light lines (223, 205) taken off for the tile's browns (198, 199), the purse drawn in them, the
# coin in the sequel's golds (100 to 102: (255, 206, 0), (230, 161, 0), (206, 121, 0)).
RAV_TURN_GLYPH, RAV_TURN_FILL, RAV_TURN_DARK, RAV_TURN_LIGHT = {223, 205}, (198, 199), 223, 205
RAV_PURSE_COIN = {(7, 9): 100, (8, 9): 100, (7, 10): 101, (8, 10): 102, (6, 10): 102, (9, 10): 101,
                  (7, 11): 102, (8, 11): 101}


def rav_pick_icon(earth: Rows) -> Rows:
    """The sequel's Pick Pockets button's icon from its earth Turn Undead's (wotrart.decode_plnr's rows)."""
    out = glyph_icon(untiled(earth, RAV_TURN_GLYPH, RAV_TURN_FILL), set(), 0, PURSE_GLYPH, 2,
                     RAV_TURN_DARK, RAV_TURN_LIGHT)
    for (x, y), colour in RAV_PURSE_COIN.items():
        out[y][x] = colour
    return out


# The pick pointer (DSCLOG's PP_POINTER, DSCLOG2's): while a pick is armed, the pointer over a person is the
# game's boxed face (ICON 6007; the sequel's 19107, Shattered Lands' own there unless its interface is off)
# with a purse in the face's window, ICON 6011 (the sequel's 19123), the number after each game's last pointer.
# The colours are ones every region's palette has as the interface's does: Shattered Lands' as they are, the
# sequel's the nearest of its stable ones (ravitems.stable_colours: 2026-12-01).
LOOK_POINTER, PICK_POINTER, RAV_LOOK_POINTER, RAV_PICK_POINTER = 6007, 6011, 19107, 19123
POINTER_WINDOW = (2, 3)  # (the face's window's top left in the frame: 10 by 10)
PURSE_POINTER = (  # (on the window's grey: the tie, the bag, a gold coin)
    "..........",
    "...D..D...",
    "....DD....",
    "...DBBD...",
    "..DBHBBD..",
    ".DBHBCCBD.",
    ".DBBBccBD.",
    ".DBBBBBBD.",
    "..DBBBBD..",
    "...DDDD...",
)
PURSE_POINTER_COLOURS = {".": 0xD6, "D": 0x81, "B": 0x8A, "H": 0x8C, "C": 0x2D, "c": 0x41}
RAV_PURSE_POINTER_COLOURS = {".": 0xF5, "D": 0xDF, "B": 0xC6, "H": 0xC4, "C": 0x64, "c": 0xCD}


def pick_pointer(look: Rows, colours: Dict[str, int]) -> Rows:
    """The pick pointer from the boxed face's rows (LOOK_POINTER's): its window the purse's (COLOURS)."""
    out = [list(row) for row in look]
    left, top = POINTER_WINDOW
    for y, line in enumerate(PURSE_POINTER):
        for x, key in enumerate(line):
            out[top + y][left + x] = colours[key]
    return out


def arrow_spell_icon(touch: Rows, dark: int, light: int, fills: Tuple[int, int]) -> Rows:
    """An arrows button's icon from its touch spell's: the hand (DARK, LIGHT) off, the arrow on."""
    return glyph_icon(untiled(touch, {dark, light}, fills), set(), 0, ARROW_GLYPH, 2, dark, light)


# Fogbolt's bolt (SEGOBJEX.GFF): a spell's record names its flight by a number (+10h, FFh none),
# a place in the game's table of 16 flights before the records (3 bytes each: the object flying,
# a byte); Magic Missile's, 4, is object 8109, BMP 2227 its picture (36 frames, one a direction)
# in a white core, cyan and a blue edge. Fogbolt's own: object 8118, Magic Missile's with picture
# 2584, the same frames in the greys 208-217 (alike in every region's palette), in place 15 of the
# table, which no spell's record names (DSCLOG's NS_SETUP).
MISSILE_OBJECT, MISSILE_PICTURE = 8109, 2227
FOG_BOLT_OBJECT, FOG_BOLT_PICTURE = 8118, 2584
FOG_BOLT_GREYS = {46: 214, 220: 211, 161: 209}  # white, cyan, blue: mid, dark and darkest grey


def recolour_frames(chunk: bytes, colours: Dict[int, int]) -> bytes:
    """A picture chunk with each frame's pixels changed by COLOURS (the runs' bytes in place)."""
    out = bytearray(chunk)
    count, = struct.unpack_from("<H", out, 4)
    for frame in range(count):
        pos = struct.unpack_from("<I", out, 6 + 4 * frame)[0] + 4
        while out[pos] != 0xFF:
            pos += 1
            while True:
                flags, length = out[pos + 1], out[pos + 3]
                pos += 4
                end = pos + length
                while pos < end:
                    c = out[pos]
                    n = 1 if c & 1 else (c >> 1) + 1
                    for at in range(pos + 1, pos + 1 + n):
                        out[at] = colours.get(out[at], out[at])
                    pos += 1 + n
                if flags & 0x80:
                    break
    return bytes(out)


def bolt_chunks(chunks: gff.Chunks) -> gff.Chunks:
    """Fogbolt's flight: its object (Magic Missile's, naming the grey picture) and picture."""
    record = bytearray(chunks[("OJFF", MISSILE_OBJECT)])
    struct.pack_into("<H", record, OJFF_ICON, FOG_BOLT_PICTURE)
    return {("OJFF", FOG_BOLT_OBJECT): bytes(record),
            ("BMP ", FOG_BOLT_PICTURE): recolour_frames(chunks[("BMP ", MISSILE_PICTURE)], FOG_BOLT_GREYS)}


def objects_beside(path: str) -> Optional[gff.Chunks]:
    """The game's SEGOBJEX.GFF in PATH's folder, with the Loader's own items' objects and
    icons (new_chunks, and the sequel's where the player has it: sequel_chunks), for their
    pictures (None if it can't be read)."""
    folder = os.path.dirname(path) or "."
    found = find_file(folder, OBJECTS_FILE)
    if found is None:
        return None
    try:
        with opened(found) as f:
            chunks = gff.read_gff(f.read())
        added = new_chunks(chunks)
        added.update(sequel_chunks(folder, chunks, added))
        return {**chunks, **added}
    except (OSError, StopIteration, gff.GffError, KeyError, ValueError, IndexError, struct.error) as e:
        without(e)
        return None


def sequel_chunks(folder: str, chunks: gff.Chunks, added: gff.Chunks) -> gff.Chunks:
    """Wake of the Ravager's icons for its weapons and the great axes (sequelicons.py), for the
    game in FOLDER (CHUNKS its SEGOBJEX.GFF's, ADDED new_chunks'): {} without the sequel or the
    game's palette."""
    from . import sequelicons, wotrart
    gpldata = find_file(os.path.abspath(folder), "GPLDATA.GFF")
    if not gpldata:
        return {}
    return sequelicons.chunks(wotrart.find_resources(os.path.abspath(folder)), chunks, added, gpldata)


def write_resources(source: str, dest: str) -> bool:
    """The game's RESOURCE.GFF (SOURCE, only read) with the new spells' icons, the Pick Pockets
    button's, the descriptions of both and of the spell arrows (spelltexts.py), the save/load
    window's PAGE 1 to PAGE 4 and QUICK buttons, the pick pointer (pick_pointer) (savepages.py), the mod's sounds (sounds.py), the creation
    screen's STORE and RECALL (rollstore.py) and the ADD list's card (addlist.py), to DEST; the descriptions of the spells the manual's way
    (spelltexts.MANUAL_TEXTS), and Hold and Charm Person's saying they don't take on a large target
    (spelltexts.SIZE_TEXTS): their switches went after 2.18, always on. Return whether the written
    inventory contains the lantern square and its empty frame."""
    with opened(source) as f:
        data = f.read()
    chunks = gff.read_gff(data)
    added = {("ICON", GRACE_ICON): encode(cat_icon(decode(chunks[("ICON", STRENGTH_ICON)]))),
             ("ICON", GAZE_ICON): encode(gaze_icon(decode(chunks[("ICON", GAZE_ICON)]))),
             ("ICON", CLAW_ICON): encode(claw_icon(decode(chunks[("ICON", GAZE_ICON)]))),
             ("ICON", FOG_ICON): encode(fog_icon(decode(chunks[("ICON", ARMOR_ICON)]))),
             ("ICON", REFLECT_ICON): encode(reflect_icon(decode(chunks[("ICON", MIRROR_ICON)]))),
             ("ICON", SPOOK_ICON): encode(spook_icon(decode(chunks[("ICON", SCARE_ICON)]))),
             ("ICON", FRIENDS_ICON): encode(friends_icon(decode(chunks[("ICON", HOLD_ICON)]))),
             ("ICON", PICK_ICON): encode(pick_icon(decode(chunks[("ICON", TURN_EARTH_ICON)]))),
             ("ICON", PICK_POINTER): encode(pick_pointer(decode(chunks[("ICON", LOOK_POINTER)]), PURSE_POINTER_COLOURS)),
             **{("ICON", icon): encode(arrow_spell_icon(decode(chunks[("ICON", 21000 + touch)]), *how))
                for icon, (touch, *how) in ARROW_BUTTONS.items()}}
    from . import druidicons, inventoryart
    added.update(druidicons.buttons(decode(chunks[("ICON", TURN_EARTH_ICON)]), druidicons.SHATTERED_LANDS))
    added.update(inventoryart.chunks(chunks))
    from . import spelltexts
    added.update(spelltexts.chunks())
    from . import sounds  # the hiding's and the picked pocket's sounds (BVOC chunks past the game's)
    added.update(sounds.chunks())
    from . import game, wotrart  # the 6th-level priest spells' (Wake of the Ravager's, else tinted ones)
    folder = os.path.dirname(os.path.abspath(source))
    gpldata = find_file(folder, "GPLDATA.GFF")
    if gpldata:
        numbers = {name: 21000 + spell for spell, name in game.PRIEST6_SPELLS.items()}
        added.update(wotrart.chunks(wotrart.find_resources(folder), gpldata, numbers, chunks))
    from . import lightslot, savepages
    slot_chunks = {}
    try:
        slot_chunks = lightslot.chunks(chunks)
        added.update(slot_chunks)
    except (KeyError, ValueError, IndexError, struct.error):
        pass  # Keep the original inventory window on incompatible resource files.
    try:
        added.update(savepages.chunks(chunks))
    except (KeyError, ValueError, IndexError, struct.error):
        pass  # (no buttons: PgUp and PgDn still change the page)
    from . import weaponpages
    try:
        added.update(weaponpages.chunks(chunks, objects_beside(source)))
    except (KeyError, ValueError, IndexError, StopIteration, struct.error):
        pass  # (no weapon pages: the panel as the game has it, the choice through the Loader)
    from . import specieswindow
    try:
        added.update(specieswindow.chunks(chunks))
    except (KeyError, ValueError, IndexError, StopIteration, struct.error):
        pass  # (a RESOURCE.GFF with no psionicists' window to make it from)
    from . import kitpages
    try:
        added.update(kitpages.chunks(chunks))
    except (KeyError, ValueError, IndexError, StopIteration, struct.error):
        pass  # (no kit pages: no kits to choose)
    from . import spellgrid
    try:
        added.update(spellgrid.chunks(chunks))
    except (KeyError, ValueError, IndexError, struct.error):
        pass  # (CHOOSE A SPELL's icons where the game has them)
    from . import rollstore
    try:
        added.update(rollstore.chunks(chunks))
    except (KeyError, ValueError, IndexError, struct.error):
        pass  # (no STORE and RECALL: the creation screen as the game has it)
    from . import menuwindow
    try:
        added.update(menuwindow.chunks(chunks))
    except (KeyError, ValueError, IndexError, struct.error):
        pass  # (the game menu as the game has it)
    from . import addlist
    try:
        added.update(addlist.chunks(chunks))
    except (KeyError, ValueError, IndexError, struct.error):
        pass  # (no card: DSCLOG shows the ADD list as the game has it)
    out = with_chunks(data, added)
    gff.write_atomic(dest, out)  # (no .tmp left by a failed write)
    return bool(slot_chunks)


def _palette(source: str) -> None:
    """The game's palette (GPLDATA.GFF, beside SOURCE) for the party's pictures (spritegear: the
    half-elf man's colours are picked by their brightness). Without it, a half-elf is the human
    figure in the half-elf's colours (halfelf.py)."""
    from . import art, spritegear as sg
    sg.set_palette([])  # (none from an earlier start kept: another game folder's, perhaps)
    gpl = find_file(os.path.dirname(os.path.abspath(source)), "GPLDATA.GFF")
    if not gpl:
        return
    try:
        with opened(gpl) as f:
            sg.set_palette(art.palette_colours(gff.read_gff(f.read())[("PAL ", art.PORTRAIT_PALETTE)]))
    except (OSError, gff.GffError, KeyError, ValueError, struct.error) as e:
        without(e)


def mended_names(chunks: gff.Chunks) -> gff.Chunks:
    """Names the look box and the creature guide give as the talks and the clue book do. Old One-Eye's is GPL 93's.
    The five guards of the Wagon Train left to kill the prisoners (clue book p. 87, location 2) are Kharn's magera
    (GPL 207), not the 71s to the north."""
    from . import game, monsters
    at, out = monsters.RDFF_CREATURE + game.CREATURE_NAME, {}
    for obj, was, now in ((11, b"Old One Eye\0", b"Old One-Eye\0"), (94, b"Wagon Guard\0", b"Magera Guard\0")):
        old = chunks.get(("RDFF", obj), b"")
        if old.startswith(was, at):
            out["RDFF", obj] = old[:at] + now + old[at + len(now):]
    return out


def write_objects(source: str, dest: str, on: Optional[Dict[str, bool]] = None,
                  commander: Optional[bytes] = None) -> Tuple[bool, Tuple[int, ...], bool]:
    """The game's SEGOBJEX.GFF (SOURCE, only read) with the Loader's icons, and its new items
    in their people's and chests' objects (the content switched ON: dataitems.py), to DEST.
    Returns: that the copy was written (True; a failure raises); the objects added for items
    (the regions' copies and scripts naming them mustn't be written without them); and whether
    Kalzith's object is in it (his scripts name it: without it they mustn't be written, though
    the copy is kept for the rest)."""
    with opened(source) as f:
        data = f.read()
    from . import sprites
    chunks = gff.read_gff(data)
    added = new_chunks(chunks)
    added.update(sequel_chunks(os.path.dirname(os.path.abspath(source)), chunks, added))
    room: Dict[Tuple[str, int], int] = {}
    _palette(source)
    breath = bool(on and on.get("idle"))  # (idle.SKIP: the party breathes too)
    try:  # (the party's own sprites, for what they wear: room after each to be dressed in place)
        pictures = sprites.new_chunks(chunks, breath)  # (elves' ears, half-elves' figures)
        room = sprites.new_room(chunks, pictures, breath)
        added.update(pictures)
    except (KeyError, ValueError, IndexError, struct.error):
        pass
    from . import kalzith
    try:
        his = kalzith.object_chunks(chunks)  # (the slave pens' defiler)
    except KeyError:  # (a number of his taken in this copy of the game: no Kalzith, the rest kept)
        his = {}
    added.update(his)
    from . import celgor  # (Celgor's own figure, once he wins the arena's opening show)
    added.update(celgor.figure_chunks({**chunks, **added}))
    try:
        added.update(bolt_chunks(chunks))
    except (KeyError, ValueError, IndexError, struct.error):
        pass  # (a game without Magic Missile's bolt: none to copy)
    from . import acidbreath  # (the braxat's, green)
    added.update(acidbreath.chunks(chunks))
    from . import wotrart  # (Blade Barrier's and Wall of Thorns' walls: Wake of the Ravager's, else tinted)
    folder = os.path.dirname(os.path.abspath(source))
    gpldata = find_file(folder, "GPLDATA.GFF")
    if gpldata:
        added.update(wotrart.area_chunks(wotrart.find_resources(folder), chunks, gpldata))
        from . import whirlart  # (Whirlwind's funnel of dust)
        try:
            with opened(gpldata) as f:
                added.update(whirlart.chunks(chunks, wotrart.stable_colours(f.read())))
        except (OSError, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
            without(e)
    from . import worldgear
    items = worldgear.data_chunks(chunks, on or {})
    added.update(items)
    from . import elvenevenings  # (the Elven Caravan's fire, dancers and gambler by night)
    evening = elvenevenings.object_chunks({**chunks, **added})
    items.update(evening)
    added.update(evening)
    from . import arenafoes  # (the Isles' creatures in the arena)
    arena = arenafoes.object_chunks({**chunks, **added})
    items.update(arena)
    added.update(arena)
    from . import storyitems
    added.update(storyitems.object_chunks({**chunks, **added}))
    from . import festivals  # (the arena's festival prizes, each an object of its own)
    added.update(festivals.object_chunks({**chunks, **added}))
    from . import defaultparty
    added.update(defaultparty.figure_chunks(chunks, {**chunks, **added}))  # (Cilla, an elf, drawn as one)
    from . import monsters  # (the Styr, the Djinn and the Tari as the manual describes them, the wyvern's movement)
    added.update(monsters.object_chunks({**chunks, **added}))
    added.update(mended_names({**chunks, **added}))
    if commander is not None:
        from . import kraxis
        added["RDFF", kraxis.OBJECT] = commander
    from . import npcgear
    added.update(npcgear.object_chunks({**chunks, **added}))
    from . import beastforms  # (the jaguar a druid turns into)
    added.update(beastforms.sl_chunks({**chunks, **added}))
    from . import shapeanim
    turning = shapeanim.chunks({**chunks, **added})
    added.update(turning)
    room.update(shapeanim.room(turning))
    from . import messengers  # (the messengers past the first, and their scrolls: the first's figure, sword and all)
    riders = messengers.object_chunks({**chunks, **added})
    items.update(riders)
    added.update(riders)
    from . import npckits  # (people's classes, weapon specs and kits: last of what changes a person's record)
    people = npckits.object_chunks({**chunks, **added})
    items.update(people)
    added.update(people)
    from . import idle  # (figures that move while they stand: with the program that moves them alone)
    added.update(idle.chunks({**chunks, **added}, False, not breath))
    if breath:
        added.update(shapeanim.onward({**chunks, **added}, False))
    from . import arenabox  # (the arena's Announcer, painted into his box)
    added.update(arenabox.object_chunks({**chunks, **added}))
    from . import stillshine  # (the scrolls, fruits, rings and helms that lay still)
    added.update(stillshine.chunks({**chunks, **added}, sprites.sg._RGB, False))
    from . import picturelimit
    added = picturelimit.within(chunks, added, False)  # (none too large to be drawn)
    out = with_chunks(data, added, room)
    gff.write_atomic(dest, out)  # (no .tmp left by a failed write)
    return True, tuple(sorted(n for (k, n) in items if k == "RDFF" and ("RDFF", n) not in chunks)), \
        ("OJFF", kalzith.OBJECT) in his


# The Loader's items, and the plain pictures they keep in a game that hasn't the copy
TSR_OBJECTS_ON = 218  # in DSCLOG's header: 1 once the game has opened the copy
PICTURE_CACHE = 0x0C  # an item's cache of the picture loaded for it (cleared to load anew)
LEATHER_CHEST_TYPE = 6
PLAIN: Dict[str, int] = {name: plain for name, plain, _, _, _ in ICONS}


def ready(gd, tsr_hdr) -> bool:
    """The game has opened the copy with the icons (DSCLOG says so)."""
    if tsr_hdr is None:
        return False
    return struct.unpack("<H", gd.guest.read(tsr_hdr + TSR_OBJECTS_ON, 2))[0] == 1


def _metal_types() -> Dict[int, str]:
    from . import game
    return {game.METAL_DAGGER_TYPE: "Metal Dagger", game.METAL_MACE_TYPE: "Metal Mace",
            game.METAL_GREAT_AXE_TYPE: "Metal Great Axe", game.METAL_PICK_TYPE: "Metal Pick",
            game.METAL_POLEARM_TYPE: "Metal Polearm", game.METAL_CAHULAKS_TYPE: "Metal Cahulaks",
            game.OBSIDIAN_CAHULAKS_TYPE: "Obsidian Cahulaks"}


METAL_TYPES = _metal_types()


def _plate_types() -> Dict[int, str]:
    from . import game
    return {game.PLATE_CHEST_TYPE: "Warden's Chest", game.PLATE_ARMS_TYPE: "Warden's Arms",
            game.PLATE_LEGS_TYPE: "Warden's Legs"}


PLATE_TYPES = _plate_types()


def _kreen_types() -> Dict[int, str]:
    from . import game
    return dict(zip(game.KREEN_TYPES, ("Chitinward", "Chitinward Arms", "Chitinward Legs")))


KREEN_TYPES = _kreen_types()


def _ravager_kinds() -> Dict[int, str]:
    from . import game
    return {game.TWOHAND_SWORD_TYPE: "Great Sword", game.LOTULIS_TYPE: "Lotulis",
            game.DOUBLE_SPEAR_TYPE: "Double Spear", game.TRIKAL_TYPE: "Trikal", game.JAVELIN_TYPE: "Javelin",
            game.DARTS_TYPE: "Darts", game.METAL_TWOHAND_SWORD_TYPE: "Metal Great Sword",
            game.METAL_LOTULIS_TYPE: "Metal Lotulis", game.METAL_JAVELIN_TYPE: "Metal Javelin",
            game.OBSIDIAN_LOTULIS_TYPE: "Obsidian Lotulis", game.BONE_GREAT_SWORD_TYPE: "Bone Great Sword"}


RAVAGER_KINDS = _ravager_kinds()  # (any plus but RAVAGER_MAGIC's: one picture each kind)


def _ravager_magic() -> Dict[Tuple[int, int], str]:
    from . import game
    return {(game.DOUBLE_SPEAR_TYPE, 1): "Double Spear +1", (game.DOUBLE_SPEAR_TYPE, 2): "Double Spear +2",
            (game.TRIKAL_TYPE, 1): "Trikal +1", (game.TRIKAL_TYPE, 2): "Trikal +2",
            (game.LOTULIS_TYPE, 1): "Lotulis +1", (game.METAL_LOTULIS_TYPE, 2): "Lotulis +2",
            (game.METAL_TWOHAND_SWORD_TYPE, 2): "Great Sword +2",
            (game.METAL_TWOHAND_SWORD_TYPE, 3): "Great Sword +3",
            (game.OBSIDIAN_LOTULIS_TYPE, 1): "Obsidian Lotulis +1", (game.BONE_GREAT_SWORD_TYPE, 1): "Bone Great Sword +1"}


RAVAGER_MAGIC = _ravager_magic()  # (worldgear.RAVAGER_MAGIC's: by type and plus)
OBSIDIAN_LONG_SWORD, SEARING_BLADE_NAME = 45, 0x156  # (the Searing Blade, worldgear.py: its name; an obsidian
# long sword, the Flame Blade, up to 2.18.0, which a saved game's keeps until worldgear.mend_items)
METAL_HELM_TYPE, WARDENS_HELM = 89, 0x153  # (the game's metal helm, the Helm of Contemplation's; its name)
WOODEN_SHIELD_TYPE, GUTTERWARD = 16, 0x163  # (the game's wooden Shield; Gutterward's name: worldgear.py)
SPELLTHORN = 0x160  # (Spellthorn's name, worldgear.SPELLTHORN: a double spear +1; in a saved game it may be the bone polearm +1 it was)


def bracers_name(ac: int) -> str:
    # The arena pair and legacy/unplaced AC values use the original picture slot.
    return f"Bracers of Defense AC {ac}" if ac in (9, 8, 5, 4, 2) else "Bracers of Defense"


def is_loader_pick(rec: bytes) -> bool:
    """Whether Shattered Lands' item record REC is the Loader's plain stone pick, as it is now or with the Broken
    Weapon's object (a saved game's); not the game's own picks. By that game's own offsets: the party transfer
    asks with the sequel's layout attached too."""
    from . import greyscale
    return len(rec) >= greyscale.SL_ITEM_SIZE \
        and struct.unpack_from("<H", rec, greyscale.SL_ITEM_TYPE)[0] == PICK_TYPE \
        and rec[greyscale.SL_ITEM_PLUS] == 0 and -struct.unpack_from("<h", rec, 0)[0] in (STONE_PICK, BROKEN_WEAPON)


def which(rec: bytes) -> Optional[str]:
    """Which of the Loader's items an item record is, if one: the Short Sword (Shadowseeker once
    magic: Elliam makes it +2, leftovers.py) and the Cloak by their types, the rings by their names and plus, Inixhide (Leather Chest Armor +1) by its type and plus,
    and Kreenfang by its type, plus and name entry (arms.GYTHKA_NAME: the Elven Leader carries a plain-named Gythka
    +1, made +2 only with world magic on)."""
    from . import areaitems, arms, game, npcitems, ring
    if len(rec) < game.ITEM_SIZE:
        return None
    if areaitems.OBJECT_FIRST <= -struct.unpack_from("<h", rec, 0)[0] < areaitems.OBJECT_FIRST + 300:
        return None  # (a layout's own item keeps its own picture: Draj's Cloak of Protection +2, its Jaguar Helm)
    kind, = struct.unpack_from("<H", rec, game.ITEM_TYPE)
    if kind == game.BONE_HELM_TYPE:
        return "Bone Helm"
    from . import spellarrows
    if kind == spellarrows.ARROWS_TYPE and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] in spellarrows.NAMES:
        return spellarrows.NAMES[struct.unpack_from("<H", rec, game.ITEM_NAME)[0]].decode()
    plus = struct.unpack("b", rec[game.ITEM_PLUS:game.ITEM_PLUS + 1])[0]
    if kind == game.BONE_SHORT_SWORD_TYPE:
        return "Stillwater" if plus == 1 else "Bone Short Sword"
    if kind == game.BONE_AXE_TYPE:
        return "Drakejaw" if plus == 1 else "Bone Axe"
    if kind in (game.OBSIDIAN_SHORT_SWORD_TYPE, OBSIDIAN_LONG_SWORD) \
            and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == SEARING_BLADE_NAME:
        return "Searing Blade"
    if kind == game.OBSIDIAN_SHORT_SWORD_TYPE:
        return "Mindshard" if plus == 1 else "Obsidian Short Sword"
    if kind == game.AIR_DAGGER_TYPE:
        return "Galefang"
    if kind == game.OBSIDIAN_AXE_TYPE:
        return "Glasshewer" if plus == 2 else "Obsidian Axe"
    if kind == GREAT_AXE_TYPE and plus == 0:
        return "Great Axe"
    if kind == game.BONE_DAGGER_TYPE:
        return "Hayneedle" if plus == 1 else "Bone Dagger" if plus == 0 else None
    if kind == 17 and plus == 2:
        return "Nightsliver"
    if kind == 1 and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == game.FINE_BOW_NAME:
        return "Fine Bow"
    if kind == 1 and plus == 1:
        return "Dunesong"
    if kind == game.BACK_GIRDLE_TYPE:
        return "Girdle of Back Defense"
    if kind == game.URNST_GIRDLE_TYPE:
        return "Golden Girdle of Urnst"
    if kind == game.MR_AMULET_TYPE:
        return "Amulet of Magic Resistance"
    if kind == 48 and plus == 2:
        return "Skycutter"
    if kind == game.BONE_GREAT_AXE_TYPE and plus == 0:
        return "Bone Great Axe"
    if kind == game.OBSIDIAN_GREAT_AXE_TYPE and plus == 0:
        return "Obsidian Great Axe"
    if kind == OBSIDIAN_MACE_TYPE and plus == 0 and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == MACE_NAME:
        return "Obsidian Mace"
    if kind == game.SHORT_SWORD_TYPE:
        return "Shadowseeker" if plus >= 1 else "Short Sword"
    if kind == game.METAL_SHORT_SWORD_TYPE:
        return "Greenbright" if plus == 2 else "Short Sword" if plus == 0 else None
    if kind == game.BRACERS_TYPE:
        return bracers_name(10 - plus)
    if kind == game.ROBE_TYPE:
        return "Veiled Robe" if plus >= 2 else "Ashen Robe"
    if kind == game.METAL_SHIELD_TYPE:
        return "Ironbulwark"
    if kind == WOODEN_SHIELD_TYPE and plus == 1 and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == GUTTERWARD:
        return "Gutterward"
    if kind == game.CIRCLET_TYPE:
        return "Arrowbane"
    if kind == game.CROWN_TYPE:
        return "Sunking Crown"
    if kind == game.ELVEN_CLOAK_TYPE:
        return "Cloak of Elvenkind"
    if kind == game.ELVEN_BOOTS_TYPE:
        return "Boots of Elvenkind"
    if kind == game.SPEED_BOOTS_TYPE:
        return "Boots of Speed"
    if kind in PLATE_TYPES:
        return PLATE_TYPES[kind]
    if kind in KREEN_TYPES:
        return KREEN_TYPES[kind]
    if kind == METAL_HELM_TYPE and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == WARDENS_HELM:
        return "Warden's Helm"
    if kind == game.METAL_GREAT_AXE_TYPE and plus == 2:
        return "Headsman"
    if kind == game.METAL_POLEARM_TYPE and plus == 2:
        return "Linebreaker"
    if kind in (19, game.DOUBLE_SPEAR_TYPE) and plus == 1 and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == SPELLTHORN:
        return "Spellthorn" if kind == game.DOUBLE_SPEAR_TYPE else "Spellthorn Polearm"
    if kind == game.OBSIDIAN_CAHULAKS_TYPE and plus == 1:
        return "Emberlash"
    if kind == game.METAL_CAHULAKS_TYPE and plus == 2:
        return "Ironwhirl"
    if is_loader_pick(rec):
        return "Stone Pick"
    if kind in METAL_TYPES and plus == 0:
        return METAL_TYPES[kind]
    if kind == game.DARTS_TYPE and plus == 1:
        return "Darts +1"
    if kind == game.JAVELIN_TYPE and plus == 1:
        return "Javelin +1"
    if (kind, plus) in RAVAGER_MAGIC:
        return RAVAGER_MAGIC[kind, plus]
    if kind in RAVAGER_KINDS:
        return RAVAGER_KINDS[kind]
    if plus == 1 and kind in MAGIC_KINDS:
        return MAGIC_KINDS[kind]
    if kind == game.GYTHKA_TYPE and plus == 1 and struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == arms.GYTHKA_NAME:
        return "Kreenfang"  # (by its name too: the Elven Leader's Gythka +1, +2 only with world magic, isn't)
    if kind == game.CLOAK_TYPE:
        return "Cloak of Protection +1"
    if ring.is_ring(rec) and plus == 1:
        name, = struct.unpack_from("<H", rec, game.ITEM_NAME)
        if name == ring.NAME_ENTRY:
            return "Ring of Protection +1"
        if name == npcitems.RING:
            return "Pehtucl's Ring of Protection +1"
    if kind == LEATHER_CHEST_TYPE and plus == 1:
        return "Inixhide"
    return None


def picture(name: str, on: bool) -> int:
    return PICTURES[name] if on else PLAIN[name]


# whether the running game has the Loader's copy of the objects open (ready), as the dice log last
# saw it (each pass; not on a new attach): an item the Loader makes takes its own icon at once (fit)
COPY_OPEN = False


def fit(gd, item: int) -> None:
    """An item the Loader has just made (npcitems.add_to, pickpocket.give: the arena's Ring +1, a
    Kalzith scroll, a new character's weapon) given its own icon as it is made, as repaint does a
    pass later: the inventory, opened in between, drew the plain one and kept it until the item was
    clicked. The plain one while the game hasn't the copy (COPY_OPEN), whose objects these are."""
    from . import game, ring
    at = ring.Items(gd).items + item * game.ITEM_SIZE
    rec = gd.guest.read(at, game.ITEM_SIZE)
    name = which(rec)
    if name is not None and struct.unpack_from("<H", rec, 0)[0] != picture(name, COPY_OPEN):
        gd.guest.write(at, struct.pack("<H", picture(name, COPY_OPEN)))
        gd.guest.write(at + PICTURE_CACHE, bytes(2))


def repaint(gd, on: bool) -> int:
    """The Loader's items anywhere in the region (carried, in a container, on the ground) with
    their own icons (ON: the game has the copy), or back to the plain ones (so a game without the
    copy never looks for a picture it hasn't). How many changed."""
    from . import game, ring
    it = ring.Items(gd)
    done = set()
    for thing in range(ring.THING_COUNT):
        for item, rec in it.chain(thing):
            name = which(rec)
            if name is None or item in done:
                continue
            want = picture(name, on)
            if struct.unpack_from("<H", rec, 0)[0] != want:
                at = it.items + item * game.ITEM_SIZE
                gd.guest.write(at, struct.pack("<H", want))
                gd.guest.write(at + PICTURE_CACHE, bytes(2))  # (a word: +0Eh and +0Fh are its spell)
                done.add(item)
    return len(done)
