"""The magic items' shine in Wake of the Ravager (icons.SHINE's, for the sequel's own items).

The sequel cycles colours 1-31 of its palette in five runs: 1-5 a bright blue (BLUE), 6-10 pink and
violet (VIOLET), 11-15 green (GREEN), 16-23 the fire (FIRE) and 24-31 the water's blue-greys (WATER).
Its magic items' icons have a few pixels in one of them, so they shine in the inventory, a shop and on
the ground; twelve have fewer than three (eight none, the Chatchka, the Amulet and the Ioun Stone two,
the scale armour one: a survey of its OBJEX.GFF's item records with a plus or a
power, 2026-11-26), so they lie still beside the others. The Loader gives them the shine (SHINE): every
other pixel of their blade, metal, gem or brightest shades in a cycled run, as icons.SHINE does for
Shattered Lands' twenty. Each is its object's own icon in the stock files (one another object shows too,
as modified files may have it, is left as it is, #1144), changed in place in
the Loader's copy of OBJEX.GFF (ravager.objects_fixed): so saved games shine too. Read from the player's
own OBJEX.GFF: nothing from the sequel is in the repository.
"""

import collections
import struct
from typing import Callable, FrozenSet, Optional, Tuple

from . import gff, icons

BLUE = tuple(range(1, 6))
VIOLET = tuple(range(6, 11))
GREEN = tuple(range(11, 16))
FIRE = tuple(range(16, 24))
WATER = tuple(range(24, 32))
CYCLED = frozenset(range(1, 32))
RUNS = (BLUE, VIOLET, GREEN, FIRE, WATER)
OJFF_ICON = icons.OJFF_ICON
# Shattered Lands cycles other numbers (icons': 1-5 green, 6-10 violet, 11-15 the water's blue, 240-248 fire; its
# 16-31 are still dark greys): each of its runs and the sequel's run of that colour (the water's blue the
# sequel's water, as SHINE has it). A Shattered Lands picture keeps its shine in the sequel through these.
SL_RUNS = ((icons.GREEN, GREEN), (icons.MIND, VIOLET), (icons.WATER, WATER), (icons.FIRE, FIRE))
# Two more runs Shattered Lands cycles, in colours of each area's own: the ripple in grass and silt, or lava (their
# first number, length and pace open the area's RDAT record in RESOURCE.GFF).
SL_RIPPLES = (tuple(range(224, 232)), tuple(range(232, 240)))
SL_CYCLED = frozenset(p for run in (*(sl for sl, _ in SL_RUNS), *SL_RIPPLES) for p in run)
# the colour each run shows: the sequel's two blues are one, as Shattered Lands' one blue (the game's
# palettes, 2026-11-29: SL's 11-15 lavender to light blue, the sequel's 1-5 pale to deep, 24-31 grey-blue)
COLOUR = {BLUE: "blue", WATER: "blue", VIOLET: "violet", GREEN: "green", FIRE: "fire"}


class Shine:
    """Item NAME's object, the palette numbers of its icon to shine (every other one, by x + y, unless
    ALL), and the cycled run they step along."""

    def __init__(self, name: str, obj: int, colours: FrozenSet[int], run: Tuple[int, ...], every_other: bool = True):
        self.name, self.obj, self.colours, self.run, self.every_other = name, obj, colours, run, every_other

    def which(self) -> Callable[[int, int, int], bool]:
        return lambda p, x, y: p in self.colours and (not self.every_other or (x + y) % 2 == 0)


# weapons in the fire, as Shattered Lands' magic weapons; armour, worn things and stones in the water's
# blue-greys; the Boots' green in their own colour's run; Dragonsbane and the Chatchka +1, which Shattered
# Lands has too, in its colour (the water's blue: the same item glows alike in both games, 2026-11-29)
SHINE: Tuple[Shine, ...] = (
    Shine("Dragonsbane +4", 675, frozenset((232, 241, 242, 244, 245, 246, 247)), WATER),  # (the blade's greys)
    Shine("Toothed Club +2", 30014, frozenset((201, 202, 203, 192)), GREEN),  # (the bone: a beast's, green)
    Shine("Chatchka +1", 733, frozenset((144, 145, 146, 147)), WATER),  # (its blue-violet blades)
    Shine("Gloves +3", 680, frozenset((234, 235, 236)), WATER),  # (the steel's blue-greys)
    Shine("Armor +1 (leather, 833)", 833, frozenset((198, 199, 180)), WATER),  # (its brightest browns, the red)
    Shine("Armor +3 (leather, 834)", 834, frozenset((198, 199, 180)), WATER),
    Shine("Armor +3 (scale, 853)", 853, frozenset((136, 137, 138, 140)), WATER),  # (the scales' cyans)
    Shine("Boots", 1603, frozenset((115, 116, 117)), GREEN),  # (the greens)
    Shine("Amulet", 30010, frozenset((99, 100, 101, 107)), FIRE),  # (the gold)
    Shine("Ioun Stone", 30012, frozenset((233, 234)), WATER),
    Shine("Necklace", 31209, frozenset((198, 199, 233, 247)), WATER),  # (the pendant)
    Shine("Rod", 31202, frozenset((213, 214, 215, 216)), WATER),  # (the wood's lighter browns)
)


def along(p: int, run: Tuple[int, ...], to: Tuple[int, ...]) -> int:
    """Palette number P of RUN, the number at the same place along TO (a run of another length)."""
    at = run.index(p)
    return to[round(at * (len(to) - 1) / max(len(run) - 1, 1))]


def sequel_colour(p: Optional[int], run: Optional[Tuple[int, ...]] = None) -> Optional[int]:
    """Shattered Lands' palette number P, if one of its cycled colours: the sequel's at the same place along
    the run of that colour (SL_RUNS), or along RUN; None if P isn't cycled in Shattered Lands."""
    for sl, sequel in SL_RUNS:
        if p in sl:
            return along(p, sl, run or sequel)
    return None


def original_colour(p: int) -> Optional[int]:
    """Reverse the port's runs. Shattered Lands has only one cycling blue."""
    for sl, sequel in SL_RUNS + ((icons.WATER, BLUE),):
        if p in sequel:
            return along(p, sequel, sl)
    return None


def _most(rows, runs) -> Optional[Tuple[int, ...]]:
    count = collections.Counter(to for r in rows for p in r for run, to in runs if p in run)
    return count.most_common(1)[0][0] if count else None


def sl_run(rows) -> Optional[Tuple[int, ...]]:
    """The sequel's run of the colour most of a Shattered Lands picture's cycled pixels are in (ROWS: its
    palette numbers), None if it has none."""
    return _most(rows, SL_RUNS)


def run_of(rows) -> Optional[Tuple[int, ...]]:
    """The sequel's run most of a sequel picture's cycled pixels are in, None if it has none."""
    return _most(rows, [(r, r) for r in RUNS])


def cycled(rows) -> int:
    """How many of a sequel picture's pixels are in a cycled run."""
    return sum(1 for r in rows for p in r if p in CYCLED)


def rerun(rows, run: Tuple[int, ...]):
    """A sequel picture's cycled pixels each moved to RUN, at the same place along it."""
    def to(p):
        for r in RUNS:
            if p in r:
                return along(p, r, run)
        return p
    return [[to(p) for p in r] for r in rows]


def icon_of(chunks: gff.Chunks, obj: int):
    """Object OBJ's icon number, None if the object (a whole record) or its picture isn't there: the one
    reader of an object's icon word in the sequel's files (ravglow, ravdress use it too)."""
    rec = chunks.get(("OJFF", obj))
    if rec is None or len(rec) < OJFF_ICON + 2:
        return None
    icon, = struct.unpack_from("<H", rec, OJFF_ICON)
    return icon if ("BMP ", icon) in chunks else None


def shone(rows, shine: Shine):
    """ROWS (the sequel's palette numbers, None none) with SHINE's pixels in its run."""
    return icons.glow(rows, shine.which(), shine.run)


def chunks(objects: gff.Chunks) -> gff.Chunks:
    """The icons of SHINE's objects, shining, for the copy of OBJEX.GFF; one without SHINE's colours
    (another release's picture), or not there, is left as it is."""
    from . import sequelicons
    out: gff.Chunks = {}
    users = collections.Counter(icon_of(objects, obj) for kind, obj in objects if kind == "OJFF")
    for s in SHINE:
        icon = icon_of(objects, s.obj)
        if icon is None or users[icon] > 1:  # (an icon another object shows too, in modified files: left, #1144)
            continue
        rows = sequelicons.decode(objects[("BMP ", icon)])
        if not any(p in s.colours for r in rows for p in r):
            continue
        out[("BMP ", icon)] = icons.encode(shone(rows, s))
    return out
