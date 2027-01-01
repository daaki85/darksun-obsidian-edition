"""A shine for the magic items that lie still in the games (the user's ask, 2026-12-29: "Add shine to the magic items
that don't have it").

Most magic items' icons have a few dots in colors the game cycles; these have fewer than LEAST: Shattered Lands' spell scrolls,
magic fruits, six psionic rings and Helms +1, Wake of the Ravager's one-use scrolls, fruits and a potion, and some of the
areas' own items (areaitems.prepare). Each gets a few cycled dots (icons.glint's share) of one color: its kind's or its own
(COLORS), else the one nearest its icon's (spritegear.glow_for). So they shine in DOSBox too, and shines.py makes the
livelier shine of Recompiled from them.

An item is told by its records: every one of its object's must be magic (a plus or a power), so the Loader's items that
borrow a plain thing's object are left to icons.which. Celgor's scrolls have an object each and no record in the file
(kalzith.scroll makes them when he sells), so they are named here (CELGORS). A picture a plain thing shows too (Shattered Lands' messages look as its
spell scrolls, a plain Helm as the Helm +1) stays still, and the magic ones get a copy of it (OWN)."""

import collections
import struct
from typing import Dict, List, Optional, Sequence, Set

from . import dataitems, gff, icons, kalzith, shines

LEAST = 3  # (dots: fewer is a glint too small to see, as ravicons.SHINE_LEAST)
FIRE, GREEN, VIOLET, BLUE = range(4)  # (spritegear.GLOWS' order)
# An area's item's "shine" in the layouts: the same four, none, and Recompiled's others (shines.MORE), whose pictures are in the nearest
SHINES = {"fire": FIRE, "green": GREEN, "violet": VIOLET, "blue": BLUE, **{name: near for name, (near, _) in shines.MORE.items()}, "none": None}
MOVES = ("glint", "color")  # (and its "moves": a running glint, or its color's movement)
SCROLLS = {False: 96, True: 77}  # (the item types)
SCROLL_ENDS = {False: frozenset((53, 57)), True: frozenset((157, 244))}  # (of its rods: teal and pale)
PSIONIC_RINGS = 99
CELGORS = tuple(first + k for first in (kalzith.SCROLL_OBJECT, kalzith.OLD_SCROLL_OBJECT)
                for k in range(len(kalzith.SCROLLS)))  # (Shattered Lands' alone)
# doors, walls and other scenery, whose "power" is a lock's or a trap's
LEFT = {False: frozenset((23, 103, 114, 9999)), True: frozenset((41, 50))}
MUNDANE = {False: frozenset(), True: frozenset((30042,))}  # (the Grappling hook: its power is only that it can be used)
# scrolls blue, as the caps of Wake's spell scrolls shine; psionics violet; the Helm as Wake's Helm +1
# has it; a fruit both games have alike in both (corn and starfruit, the rosy and the golden pear); the purple flask violet
COLORS = {False: {2643: FIRE, 2756: FIRE, 31017: GREEN, 31023: GREEN, 31021: VIOLET, 31030: FIRE},
          True: {31951: GREEN, 31942: GREEN, 31970: VIOLET, 31941: FIRE, 31935: VIOLET}}
OWN = {2256: 2970, 2380: 2971}  # (Shattered Lands' picture: the shining copy's number)
AREA_COLORS = {"braxat-shield": GREEN, "grey-scale": BLUE, "grey-scale-helm": BLUE, "founders-ring": BLUE,
               "ulars-collar": GREEN, "silk-robe": FIRE}  # (areaitems.ICONS: a beast's green, the rest their own)


def runs(sequel: bool):
    """The palette numbers of FIRE, GREEN, VIOLET and BLUE in each game."""
    from . import ravshine
    return (ravshine.FIRE, ravshine.GREEN, ravshine.VIOLET, ravshine.WATER) if sequel else \
        (icons.FIRE, icons.GREEN, icons.MIND, icons.WATER)


def still(rows, sequel: bool, ripples: bool = True) -> bool:
    """Whether fewer than LEAST of ROWS' dots are in a cycled run. Without RIPPLES, Shattered Lands' runs for the ripple in an
    area's ground (ravshine.SL_RIPPLES) don't count: their colors are the area's, so an item with no others has no shine."""
    from . import ravshine
    cycled = ravshine.CYCLED if sequel else ravshine.SL_CYCLED if ripples else {p for run in runs(False) for p in run}
    return sum(p in cycled for row in rows for p in row if p is not None) < LEAST


def color_of(rows, palette, sequel: bool) -> int:
    """The color nearest an icon's own: the cycled dots it has, else its vivid ones'."""
    from . import spritegear
    of = runs(sequel)
    counts = [sum(p in run for row in rows for p in row if p is not None) for run in of]
    if any(counts):
        return counts.index(max(counts))
    if sequel:  # (glow_for would take the sequel's numbers for Shattered Lands' cycled ones)
        rows = [[p if p is None else p + 1000 for p in row] for row in rows]
        palette = [(0, 0, 0)] * 1000 + list(palette)
    return spritegear.glow_for(rows, palette)


def shone(rows, color: int, palette, sequel: bool, scroll: bool = False):
    """ROWS with a shine in COLOR on every other dot of their brightest shades; on a SCROLL the ends of its rods."""
    from . import ravicons
    run = runs(sequel)[color]
    if scroll:
        return icons.glow(rows, lambda p, x, y: p in SCROLL_ENDS[sequel], run)
    used = sorted({p for row in rows for p in row if p is not None and p not in run}, key=lambda p: -sum(palette[p]))
    bright: Set[int] = set()
    for p in used:
        if len(bright) >= ravicons.SHINE_SHADES and ravicons.lit(rows, bright) >= ravicons.SHINE_PIXELS:
            break
        bright.add(p)
    return icons.glow(rows, lambda p, x, y: p in bright and (x + y) % 2 == 0, run)


def magic_objects(objects: gff.Chunks, sequel: bool) -> Dict[int, int]:
    """Each object that is always a magic item in OBJECTS, and its item type."""
    from . import ravitems
    magic, at = (ravitems.sequel_magic, 0x0A) if sequel else (ravitems.sl_magic, ravitems.SL_ITEM_TYPE)
    out: Dict[int, int] = {}
    plain: Set[int] = set()
    for (kind, _), data in objects.items():
        if kind != "RDFF":
            continue
        try:
            records = dataitems.records(data)[0]
        except (gff.GffError, struct.error, IndexError, ValueError):
            continue
        for record in records or ():
            if record.kind != dataitems.ITEM or len(record.data) <= ravitems.SL_ITEM_TYPE + 10:
                continue
            obj, item = -struct.unpack_from("<h", record.data, 0)[0], struct.unpack_from("<H", record.data, at)[0]
            if magic(record.data) and item not in LEFT[sequel]:
                out[obj] = item
            else:
                plain.add(obj)
    if not sequel:
        out.update((obj, SCROLLS[False]) for obj in CELGORS if ("OJFF", obj) in objects)
    return {obj: item for obj, item in out.items() if obj not in plain | MUNDANE[sequel]}


def chunks(objects: gff.Chunks, palette: Sequence, sequel: bool) -> gff.Chunks:
    """The pictures (and the objects given one of their own) to change in OBJECTS, the Loader's copy as it is so far."""
    from . import ravshine, sequelicons
    if not palette:
        return {}
    decode = sequelicons.decode if sequel else icons.decode
    magic = magic_objects(objects, sequel)
    users: Dict[int, List[int]] = collections.defaultdict(list)
    for kind, obj in objects:
        if kind == "OJFF":
            icon = ravshine.icon_of(objects, obj)
            if icon is not None:
                users[icon].append(obj)
    out: gff.Chunks = {}
    for icon, showing in sorted(users.items()):
        items = sorted(set(showing) & set(magic))
        if not items:
            continue
        own: Optional[int] = icon if len(items) == len(showing) else None if sequel else OWN.get(icon)
        if own is None or own != icon and ("BMP ", own) in objects:
            continue
        try:
            rows = decode(objects["BMP ", icon])
        except (KeyError, ValueError, IndexError, StopIteration, struct.error):
            continue
        if not still(rows, sequel):
            continue
        kind = magic[items[0]]
        # (the sequel's one-use wands are of the scrolls' type)
        scroll = kind == SCROLLS[sequel] and any(p in SCROLL_ENDS[sequel] for row in rows for p in row)
        color = BLUE if scroll else VIOLET if kind == PSIONIC_RINGS and not sequel else \
            COLORS[sequel].get(items[0], color_of(rows, palette, sequel))
        out["BMP ", own] = icons.encode(shone(rows, color, palette, sequel, scroll))
        if own != icon:
            for obj in items:
                record = bytearray(objects["OJFF", obj])
                struct.pack_into("<H", record, icons.OJFF_ICON, own)
                out["OJFF", obj] = bytes(record)
    return out


def steadied(rows, palette, sequel: bool):
    """ROWS with no shine: each cycled dot in the nearest of the picture's steady colors."""
    from . import ravshine
    cycled = ravshine.CYCLED if sequel else ravshine.SL_CYCLED
    steady = sorted({p for row in rows for p in row if p is not None and p not in cycled}) or \
        range(32, 224)  # (all of it shines: any color both games keep still)
    nearest = {p: min(steady, key=lambda s: sum((a - b) ** 2 for a, b in zip(palette[s], palette[p]))) for p in cycled}
    return [[nearest.get(p, p) for p in row] for row in rows]


def recolored(rows, color: int, palette, sequel: bool):
    """ROWS shining in COLOR alone: the dots that shine already, or if it lies still those shone picks."""
    from . import ravshine
    of = runs(sequel)
    if still(rows, sequel, ripples=False):
        return shone(steadied(rows, palette, sequel), color, palette, sequel)
    groups = (*of, ravshine.BLUE) if sequel else of
    moved = {p: of[color][i * len(of[color]) // len(run)] for run in groups if run != of[color] for i, p in enumerate(run)}
    return [[moved.get(p, p) for p in row] for row in rows]


def area_icon(picture: bytes, name, palette, sequel: bool, chosen: Optional[str] = None,
              moves: Optional[str] = None) -> bytes:
    """An area's magic item's PICTURE, drawn as NAME (areaitems.ICONS), with a shine if it lies still; or in the CHOSEN
    one of SHINES. Each choice of it and of MOVES (shines.icon) has a picture of its own."""
    from . import ravshine, sequelicons
    try:
        rows = (sequelicons.decode if sequel else icons.decode)(picture)
    except (ValueError, IndexError, StopIteration, struct.error):
        return picture
    if not palette:
        return picture
    if chosen == "none":
        return icons.encode(steadied(rows, palette, sequel))
    if chosen:
        rows = recolored(rows, SHINES[chosen], palette, sequel)
    elif still(rows, sequel, ripples=False):
        color = AREA_COLORS.get(name) if isinstance(name, str) else None
        rows = shone(rows, color_of(rows, palette, sequel) if color is None else color, palette, sequel)
    elif not moves:
        return picture
    if chosen or moves:
        rows = [list(row) for row in rows]
        of = (*runs(sequel), ravshine.BLUE) if sequel else runs(sequel)
        run = max(of, key=lambda run: sum(p in run for row in rows for p in row))
        choice = [None, *SHINES].index(chosen) * 3 + [None, *MOVES].index(moves)
        shines.apart(rows, [(x, y) for y, row in enumerate(rows) for x in range(len(row))], run, choice)
    return icons.encode(rows)
