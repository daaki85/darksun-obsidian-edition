"""The magic items' livelier shine, for Dark Sun Recompiled.

The games let a few dots of a magic item step through a handful of colors about twice a second, which is all 256 colors allow.
Recompiled can color each dot by itself, so FILES, beside the Loader's copies, tells it which dots of an item's picture shine and
how (runtime/shines.c); neither the game nor DOSBox sees any of this. Three ways, by the item (way_of):

- small things (rings, amulets, gems, potions, papers: SMALL) keep the game's own shine and aren't in the file;
- a glint runs along the other magic weapons, armor, shields, staves and wands;
- in an item with a story of its own (STORY) its color moves its own way: fire flickers toward the tip, blue ripples, violet
  swells and fades, green wakes in sparks.

The color is the one the item shines in already, or for a few gold, red or silver (COLORED). An item in a figure's hand, or worn,
shines as its icon does.

A FILE: MAGIC, eight runs (a count and eight palette numbers), then for each frame (owncolors' head: the CRC-32 of its size and
numbers) its shining dots: HEAD, then a DOT each. A figure dressed anew while the game runs is added at the end (Added)."""

import math
import os
import struct
from typing import Callable, Dict, Iterable, List, NamedTuple, Optional, Sequence, Tuple

from . import files, gff, owncolors, spriteskin

FILES = {False: "SHINES.DAT", True: "SHINES2.DAT"}  # (Shattered Lands', Wake of the Ravager's)
MAGIC = b"SHINES1\0"
START = len(MAGIC) + 8 * 9
MOST = 1 << 25  # (what the program reads)
HEAD, DOT = struct.Struct("<IHHHBBBB"), struct.Struct("<H5B")
GLINT, FIRE, WATER, VIOLET, SPARKS = range(5)
STEP = 0.75  # (the program's step along an item, in dots)
OWN_WAYS = (FIRE, SPARKS, VIOLET, WATER, WATER, SPARKS, VIOLET, WATER)  # (each of the runs' own movement, MORE's too)
# The colors each game cycles, in spritegear.GLOWS' order: fire, green, violet, blue (and Wake's other blue)
RUNS = {False: (tuple(range(240, 249)), tuple(range(1, 6)), tuple(range(6, 11)), tuple(range(11, 16))),
        True: (tuple(range(16, 24)), tuple(range(11, 16)), tuple(range(6, 11)), tuple(range(24, 32)), tuple(range(1, 6)))}

# More colors, for COLORED and for an item a map's maker made (areaitems' "shine"), on Recompiled alone: each the run of the games' nearest to it, which
# its picture has and DOSBox shows, and its numbers in each game's palette from dark to light, the same in every area
# (paints._steady). In the file's three last runs.
MORE = {"gold": (0, ((64, 65, 167, 66, 67, 68), (205, 100, 96))),
        "red": (0, ((202, 222, 32, 221), (190, 188, 186, 185, 184))),
        "silver": (3, ((211, 213, 214, 215, 216, 217), (250, 247, 245, 243, 241, 240)))}
MORE_FIRST = 5

# The items with a story of their own, by their objects in Shattered Lands (the Loader's and the areas' too) ...
STORY = {
    1362: "Tanelyv's Armor", 1363: "Tanelyv's Armor", 1519: "Helm of Might", 1576: "Bloodwrath", 1607: "Soulcrusher",
    2008: "Silk Armor", 2041: "Terror Blade", 2270: "Hornblade", 2518: "Grey's Scale", 2531: "Grey's Scale",
    2605: "Dragonsbane", 2641: "Swiftbite", 30000: "Dark Flame", 30001: "El's Drinker", 30002: "Draketooth",
    30004: "Balk's Staff", 30005: "Dag's Dagger", 30006: "Blackmace", 30007: "Phrain's Bow", 30013: "Drake Armor",
    30014: "Shimmer Armor", 30015: "El's Shield", 30016: "Drake Shield", 30017: "Belt of Might",
    30019: "Helm of Contemplation", 30020: "Chameleon Gloves", 30021: "Quicksilver Glove", 30022: "Living Cloak",
    30044: "Parting Staff", 31006: "Dagolar's Wand", 31008: "Derth's Wand", 31009: "Wildwynd Wand", 31013: "Serpent Boots",
    4668: "Grey's Scale", 4669: "Grey's Scale", 4677: "Braxat Shield", 4685: "Last Word", 4687: "Smoking Mirror",
    4691: "Stoneheart", 4692: "Moonlight", 4693: "Moonscale Chest", 4694: "Moonscale Arms", 4695: "Moonscale Legs",
    4696: "Jaguar Helm", 4706: "Ular's Collar", 4708: "Wyrm Silk Robe"}
# ... in Wake of the Ravager (with those it has from Shattered Lands: story) ...
SEQUEL_STORY = {
    675: "Dragonsbane", 680: "Drakeclaw Glove", 681: "El's Drinker", 682: "Life Stealer", 683: "Jasmine", 685: "Agafari Sage",
    688: "Sandstrider", 801: "El's Shield", 802: "Promere's Armor", 803: "Promere's Armor", 804: "Promere's Armor", 805: "Cloud Helm",
    836: "Belt of Might", 837: "Helm of Contemplation", 844: "Helm of Might", 6978: "Bramble staff", 6979: "Magma blade", 6981: "Rainbow", 6982: "Heartseeker",
    19907: "Chitinward", 19908: "Chitinward Arms", 19909: "Chitinward Legs", 19956: "Dusk Robe",
    30000: "Promere's hammer", 30003: "Lyre of the Winds", 30011: "Stalker Cloak", 30015: "Crystal sword", 30016: "Beast club",
    30021: "Helm of domination", 30037: "Bloodletter"}
# ... and the Loader's named ones (icons.ICONS)
NAMED = frozenset((
    "Shadowseeker", "Kreenfang", "Gutterknot", "Deepbiter", "Windlash", "Greenbright", "Arrowbane", "Sunking Crown", "Inixhide",
    "Warden's Chest", "Warden's Arms", "Warden's Legs", "Warden's Helm", "Searing Blade", "Drakejaw", "Glasshewer", "Headsman",
    "Galefang", "Mindshard", "Stillwater", "Linebreaker", "Spellthorn", "Spellthorn Polearm", "Ashen Robe", "Veiled Robe", "Gutterward", "Ironbulwark",
    "Hayneedle", "Nightsliver", "Dunesong", "Skycutter", "Emberlash", "Ironwhirl", "Chitinward", "Chitinward Arms",
    "Chitinward Legs"))
# The items that shine in one of MORE on Recompiled (Daaki's pick, 2027-01-01), by their objects in Shattered Lands; their pictures keep
# the games' color, which DOSBox shows. The two necklaces have one picture, so one color.
COLORED = {
    2516: "gold", 2608: "gold", 30017: "gold", 30004: "gold",  # Sunking Crown, Golden Girdle of Urnst, Belt of Might, Balk's Staff
    1576: "red", 30001: "red", 2558: "red",  # Bloodwrath, El's Drinker, Headsman
    4692: "silver", 4693: "silver", 4694: "silver", 4695: "silver", 2514: "silver",  # Moonlight, the Moonscale armor, Arrowbane
    30018: "silver", 4697: "silver", 30021: "silver",  # Silver Necklace, Kalkin's Necklace, Quicksilver Glove
    2588: "silver", 2678: "silver", 2538: "silver", 2540: "silver", 2542: "silver", 2544: "silver"}  # Ironbulwark, Ironwhirl, Warden's Plate
# ... and in Wake of the Ravager, beside those
SEQUEL_COLORED = {
    836: "gold", 30003: "gold", 30010: "gold",  # Belt of Might, Lyre of the Winds, Scarab of Protection
    30037: "red", 681: "red", 6982: "red",  # Bloodletter, El's Drinker, Heartseeker
    31211: "silver", 31209: "silver"}  # Quicksilver Glove, Silver Necklace
# Small things and papers, by their item types; the sequel's rods share the scrolls' type
SMALL = {False: frozenset((36, 52, 60, 74, 75, 76, 77, 78, 86, 96, 99, 102, 144, 9999)),
         True: frozenset((9, 45, 46, 53, 54, 70, 77, 78))}
RODS = frozenset((690, 31201, 31202, 31203, 31204))
# (lights glow, but not by magic a warrior would look for; they aren't told apart from a plain torch)
LIGHTS = ("Torch", "Lantern", "Lantern of Continual Light", "Lantern of Continual Darkness", "Eternal Light Coin necklace")


class Glow(tuple):
    """The palette numbers a worn item shines in (spritegear.GLOWS), which RUN they are, and whether it has a STORY."""
    run: int
    story: bool

    def __new__(cls, numbers: Iterable[int], run: int, story: bool = False):
        made = super().__new__(cls, numbers)
        made.run, made.story = run, story
        return made


class Item(NamedTuple):
    """How an item shines in one frame: its way, its run, its moment (0 to 255, so that two don't move as one), its length."""
    way: int
    run: int
    moment: int
    length: int


class Lit(owncolors.Own):
    """A frame's palette number at a dot that shines: HOW, as its ITEM does, and the number UNDER it, without the shine."""
    item: Item
    how: Tuple[int, int, int]
    under: int

    def __new__(cls, number: int, item: Item, how: Tuple[int, int, int], under: int):
        made = super().__new__(cls, number, getattr(number, "own", 0))
        made.item, made.how, made.under = item, how, under
        return made

    def through(self, change: Callable[[int], int]) -> "Lit":
        """The dot with its numbers through CHANGE."""
        return Lit(change(int(self)), self.item, self.how, change(self.under))


def story(sequel: bool) -> Dict[int, str]:
    """The objects of the items with a story, and their names."""
    from . import icons
    ours = {**STORY, **{obj: name for name, _, obj, _, _ in icons.ICONS if name in NAMED}}
    return {**_in_sequel(ours), **SEQUEL_STORY} if sequel else ours


def _in_sequel(ours: Dict[int, str]) -> Dict[int, str]:
    """OURS by their objects in Wake of the Ravager."""
    from . import ravitems
    moved = {ravitems.own_object(obj): name for obj, name in ours.items()}
    moved.update((obj, name) for obj, name in ours.items() if 4600 <= obj < 4900)  # (the areas' have one number in both)
    moved.pop(None, None)
    return moved


_colored: Dict[bool, Dict[int, str]] = {}


def color_of(obj: int, sequel: bool, chosen: Optional[str] = None) -> Optional[str]:
    """The color OBJ shines in on Recompiled: what the map's maker CHOSE for it, else COLORED's; None: its picture's."""
    if sequel not in _colored:
        _colored[sequel] = {**_in_sequel(COLORED), **SEQUEL_COLORED} if sequel else COLORED
    return chosen or _colored[sequel].get(obj)


_stories: Dict[bool, Dict[int, str]] = {}


def has_story(obj: int, sequel: bool) -> bool:
    if sequel not in _stories:
        _stories[sequel] = story(sequel)
    return obj in _stories[sequel]


def way_of(obj: int, kind: int, run: int, sequel: bool, moves: Optional[str] = None) -> Optional[int]:
    """How the item of object OBJ and type KIND shines in RUN; None: as the game has it. MOVES: what the map's maker
    chose for it (stillshine.MOVES)."""
    if moves == "glint":
        return GLINT
    if moves or has_story(obj, sequel):
        return OWN_WAYS[run]
    return None if kind in SMALL[sequel] and not (sequel and obj in RODS) else GLINT


def _scatter(x: int, y: int) -> int:
    h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    h = (h ^ h >> 13) * 1274126177 & 0xFFFFFFFF
    return (h ^ h >> 16) & 0xFFFF


def _axis(cells: Sequence[Tuple[int, int]], hand=None) -> Tuple[float, float]:
    """The way along CELLS, away from HAND if there is one, else upward; slantwise up to the left on something as wide as long."""
    n = len(cells)
    mx, my = sum(x for x, _ in cells) / n, sum(y for _, y in cells) / n
    xx = sum((x - mx) ** 2 for x, _ in cells)
    yy = sum((y - my) ** 2 for _, y in cells)
    xy = sum((x - mx) * (y - my) for x, y in cells)
    middle, apart = (xx + yy) / 2, math.hypot((xx - yy) / 2, xy)
    if n < 4 or middle + apart < 2 * (middle - apart):
        return -0.6, -0.8
    turn = math.atan2(2 * xy, xx - yy) / 2
    ax, ay = math.cos(turn), math.sin(turn)
    toward = (mx - hand[0]) * ax + (my - hand[1]) * ay if hand else 0
    if toward < -1 or abs(toward) <= 1 and (ay > 0.05 or abs(ay) <= 0.05 and ax < 0):
        ax, ay = -ax, -ay
    return ax, ay


def dots(rows, cells: Sequence[Tuple[int, int]], run: Sequence[int], way: int, hand=None) -> Dict[Tuple[int, int], tuple]:
    """How each of CELLS of ROWS shines ({cell: (A, B, C, the number under)}, runtime/shines.c), and the item's length."""
    steady = [c for c in cells if rows[c[1]][c[0]] not in run]
    lit = [c for c in cells if rows[c[1]][c[0]] in run]
    ax, ay = _axis(cells, hand)
    low = min(x * ax + y * ay for x, y in cells)
    along = {c: round(((c[0] * ax + c[1] * ay) - low) / STEP) for c in cells}

    def nearest(cell, among):
        x, y = cell
        return min(among, key=lambda c: ((c[0] - x) ** 2 + (c[1] - y) ** 2, c))
    under = {c: int(rows[c[1]][c[0]]) for c in steady}
    for c in lit:  # (all of it shines: it stays in the game's color between)
        beside = nearest(c, steady) if steady else c
        under[c] = rows[beside[1]][beside[0]]
    out = {}
    if way == SPARKS:
        sparks = [c for c in cells if _scatter(*c) < 0x4CCC or c in lit]
        moments = {c: _scatter(c[1], c[0]) & 0xF8 for c in sparks}
        lit_too = set(lit)
        for c in cells:
            beside = [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
            if c in moments:
                out[c] = moments[c], 255, int(c in lit_too), under[c]
            else:
                near = [moments[b] for b in beside if b in moments]
                if near:
                    out[c] = near[0], 115, 0, under[c]
        return out
    for c in cells:
        if way == GLINT:
            out[c] = min(along[c], 255), int(c in under and rows[c[1]][c[0]] in run), 0, under[c]
            continue
        beside = nearest(c, lit) if lit else c
        near = math.exp(-math.dist(c, beside) / 2.2)
        near = 255 if c == beside and lit else 15 * round(near * 17)
        if way in (FIRE, VIOLET) and near < 30:
            continue  # (too far from its bright spots to change)
        out[c] = min(along[c], 255), near, (c[0] % 2 + 2 * (c[1] % 3) if way == FIRE else 0), under[c]
    return out


def apart(rows, cells: Iterable[Tuple[int, int]], run: Sequence[int], code: int) -> None:
    """ROWS made unlike the same picture with another CODE, which would have the same record (Recompiled knows a picture by its
    numbers): CODE's digits are steps along the RUN for the first of CELLS in it. The game cycles them, so it looks the same."""
    for x, y in sorted(c for c in cells if rows[c[1]][c[0]] in run):
        if not code:
            return
        code, step = divmod(code, len(run))
        rows[y][x] = run[(run.index(rows[y][x]) + step) % len(run)]


def _length(marks) -> int:
    return max((m[0] for m in marks.values()), default=0)


def mark(rows, cells: Iterable[Tuple[int, int]], glow, hand=None) -> None:
    """CELLS of ROWS, an item drawn on a figure and shining in GLOW (a Glow; anything else: nothing), made Lit."""
    if not isinstance(glow, Glow):
        return
    cells = [(x, y) for x, y in cells if 0 <= y < len(rows) and 0 <= x < len(rows[y]) and rows[y][x] is not None
             and not isinstance(rows[y][x], spriteskin.Skin)]  # (bare skin between its plates)
    if not any(rows[y][x] in glow for x, y in cells):
        return
    way = OWN_WAYS[glow.run] if glow.story else GLINT
    for x, y in cells:  # (drawn over another item's: this one's now)
        if type(rows[y][x]) is Lit:
            rows[y][x] = int(rows[y][x])
    apart(rows, cells, glow, 2 * max(0, glow.run - MORE_FIRST + 1) + glow.story)
    marks = dots(rows, cells, glow, way, hand)
    if way == SPARKS:
        left, top = min(x for x, _ in cells), min(y for _, y in cells)
        moved = dots([[*row[left:]] for row in rows[top:]], [(x - left, y - top) for x, y in cells], glow, way, None)
        marks = {(x + left, y + top): m for (x, y), m in moved.items()}  # (the same sparks wherever it is in the frame)
    item = Item(way, glow.run, 64 * glow.run & 255, min(255, _length(marks)) if way != SPARKS else 0)
    for (x, y), (a, b, c, under) in marks.items():
        rows[y][x] = Lit(rows[y][x], item, (a, b, c), under)


# --- the file --------------------------------------------------------------------------------------------

_frames: Optional[Dict[bytes, None]] = None  # (the records of the frames encoded since Added was made)


def _records(head: bytes, width: int, items: Dict[Item, List[tuple]]) -> bytes:
    crc, w, h = struct.unpack("<IHH", head)
    out = b""
    for item, cells in items.items():
        out += HEAD.pack(crc, w, h, len(cells), item.way, item.run, item.moment, item.length)
        out += b"".join(DOT.pack(y * width + x, a, b, c, under, own) for x, y, a, b, c, under, own in cells)
    return out


def note(rows) -> None:
    """The frame ROWS kept, if any of its dots is Lit."""
    if _frames is None:
        return
    items: Dict[Item, List[tuple]] = {}
    for y, row in enumerate(rows):
        for x, p in enumerate(row):
            if type(p) is Lit:
                items.setdefault(p.item, []).append((x, y, *p.how, int(p.under or 0), getattr(p.under, "own", 0)))
    if items:
        head, width = owncolors._head(rows)
        _frames[_records(head, width, items)] = None


class Added:
    """Adds the frames encoded from here on to FOLDER's file, while the game runs."""

    def __init__(self, folder: str, sequel: bool):
        global _frames
        self.path, self.count = os.path.join(folder, FILES[sequel]), 0
        _frames = {}

    def add(self) -> None:
        """Every record kept since, at the file's end. The program looks for more a few times a second. Nothing without a file."""
        if not _frames or self.count == len(_frames):
            return
        try:
            more = b"".join(list(_frames)[self.count:])
            with open(self.path, "r+b") as f:
                if f.read(len(MAGIC)) != MAGIC:
                    return
                f.seek(0, os.SEEK_END)
                if f.tell() + len(more) > MOST:
                    return
                f.write(more)
            self.count = len(_frames)
        except OSError:
            pass


def start(sequel: bool) -> bytes:
    """What a file begins with: the runs."""
    runs = [*RUNS[sequel], *[()] * (MORE_FIRST - len(RUNS[sequel])), *(numbers[sequel] for _, numbers in MORE.values())]
    return MAGIC + b"".join(bytes((min(8, len(r)), *_evenly(r))).ljust(9, b"\0") for r in runs)


def _evenly(run: Sequence[int]) -> Sequence[int]:
    """RUN, or eight of its numbers if it has more (Shattered Lands' fire has nine)."""
    return run if len(run) <= 8 else [run[round(i * (len(run) - 1) / 7)] for i in range(8)]


def more_run(shine: Optional[str], run: int) -> int:
    """The file's run for the color SHINE, if it is one of MORE; else RUN."""
    return MORE_FIRST + list(MORE).index(shine) if shine in MORE else run


def surface(rows, palette, run: Sequence[int]) -> List[Tuple[int, int]]:
    """The dots of an icon's ROWS its shine plays on: what the game cycles, and what is bright beside it: a blade's steel, bone
    or gems, not its leather and wood; all but the darkest of a thing that has too little of those."""
    shown = [(x, y, p) for y, row in enumerate(rows) for x, p in enumerate(row) if p is not None]
    lit = {(x, y) for x, y, p in shown if p in run}
    by_lit = {(x + i, y + j) for x, y in lit for i in (-1, 0, 1) for j in (-1, 0, 1)}
    out, any_bright = [], []
    for x, y, p in shown:
        r, g, b = palette[p]
        light = .3 * r + .59 * g + .11 * b
        if (x, y) in lit:
            out.append((x, y))
            continue
        if light > 40:
            any_bright.append((x, y))
        plain = max(r, g, b) >= 45 and max(r, g, b) - min(r, g, b) < 60 and light > 38 or b > r + 25 and light > 40
        brown = r > b + 45 and r < 190
        if plain or (x, y) in by_lit and light > 45 and not brown:
            out.append((x, y))
    return out if len(out) - len(lit) >= max(12, len(shown) // 6) else sorted(lit.union(any_bright))


def icon(rows, obj: int, kind: int, palette, sequel: bool, moves: Optional[str] = None, shine: Optional[str] = None) -> bytes:
    """The record of the icon ROWS of an item (object OBJ, type KIND), b"" if it keeps the game's shine or has none. MOVES and
    SHINE: what the map's maker chose for it."""
    shine = color_of(obj, sequel, shine)
    runs = RUNS[sequel]
    counts = [sum(p in run for row in rows for p in row if p is not None) for run in runs]
    run = max(range(len(runs)), key=counts.__getitem__)
    color = more_run(shine, run)
    way = way_of(obj, kind, color, sequel, moves)
    if way is None and color != run:  # (a ring or a gem, which the game alone would leave in its run's color)
        way = GLINT
    if way is None or not counts[run]:
        return b""
    cells = surface(rows, palette, runs[run])
    marks = dots(rows, cells, runs[run], way)
    item = Item(way, color, obj * 97 & 255, min(255, _length(marks)) if way != SPARKS else 0)
    head, width = owncolors._head(rows)
    return _records(head, width, {item: [(x, y, *m, 0) for (x, y), m in sorted(marks.items())]})


def magic_items(chunks: gff.Chunks, sequel: bool) -> Dict[int, int]:
    """The objects of every magic item in CHUNKS (a copy of the objects), each with its item type."""
    from . import dataitems, icons, ravitems
    is_magic, at = (ravitems.sequel_magic, 0x0A) if sequel else (ravitems.sl_magic, ravitems.SL_ITEM_TYPE)
    out: Dict[int, int] = {}
    for (chunk, _), data in chunks.items():
        if chunk != "RDFF":
            continue
        try:
            records = dataitems.records(data)[0]
        except (gff.GffError, struct.error, IndexError, ValueError):
            continue
        for record in records or ():
            if record.kind == dataitems.ITEM and len(record.data) > ravitems.SL_ITEM_TYPE + 10 and is_magic(record.data):
                obj = -struct.unpack_from("<h", record.data, 0)[0]
                out.setdefault(obj, struct.unpack_from("<H", record.data, at)[0])
    for name, _, obj, _, _ in icons.ICONS:  # (those the Loader gives itself have no record there)
        if sequel:
            obj = ravitems.own_object(obj)
        if name in LIGHTS:
            out.pop(obj, None)
        elif name in NAMED or "+" in name or " Arrows" in name or "Bracers" in name or "Girdle" in name or "Elvenkind" in name \
                or name == "Boots of Speed":
            out.setdefault(obj, 52 if "Ring" in name and not sequel else 45 if "Ring" in name else 0)
    return out


def write(folder: str, copy: str, game_dir: str, sequel: bool) -> int:
    """FOLDER's file written anew for the icons in COPY, the Loader's copy of the objects of the game in GAME_DIR; how many. A
    game file that can't be read: none, the icons as the game has them."""
    from . import areaitems, icons, ravshine, sequelicons
    out: Dict[int, bytes] = {}
    pictures = set()
    decode = sequelicons.decode if sequel else icons.decode
    try:
        palette = _palette(game_dir, sequel)
        with files.opened(copy) as f:
            chunks = gff.read_gff(f.read())
        made = areaitems.active(copy, "wotr" if sequel else "sl")
        items = magic_items(chunks, sequel)
        for obj in sorted(items, key=lambda obj: color_of(obj, sequel) is None):  # (COLORED first: a copy of one has its picture)
            kind, number = items[obj], ravshine.icon_of(chunks, obj)
            if number is None or number in out:
                continue
            try:
                record = icon(decode(chunks["BMP ", number]), obj, kind, palette, sequel,
                              made.get(str(obj), {}).get("moves"), made.get(str(obj), {}).get("shine"))
            except (ValueError, IndexError, struct.error):
                continue
            if record and record[:8] not in pictures:  # (two items with the same picture: one record, or both would play on it)
                pictures.add(record[:8])
                out[number] = record
    except (OSError, TypeError, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
        files.without(e)
    try:
        gff.write_atomic(os.path.join(folder, FILES[sequel]), start(sequel) + b"".join(out.values()))
    except OSError as e:  # (a full disk: the items shine as the games have them)
        files.without(e)
    return len(out)


def _palette(game_dir: str, sequel: bool):
    from . import art
    with files.opened(files.find_file(game_dir, "RESOURCE.GFF" if sequel else "GPLDATA.GFF")) as f:
        return art.palette_colours(gff.read_gff(f.read())["PAL ", 1000 if sequel else art.PORTRAIT_PALETTE])
