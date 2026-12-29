"""Wake of the Ravager's item pictures made to match Shattered Lands' (Daaki's ask and approval, 2026-11-28).

A comparison of every picture of an item the sequel's party can carry with Shattered Lands' (428 of them:
reports/ravager-item-icons/, its icons.csv the verdict of each) found most already SL's art or fitting it,
and these to change:

- SWAPS (65): 62 of the sequel's own drawings where Shattered Lands has the item (and three pictures the game
  never had, ravobjects.PICTURELESS: the two metal daggers, and Darts +1, which is OWN, below), mostly armour
  and clothing (every body armour piece to SL's of the same place and material, the boots, bracers, belt,
  gloves), the plain bow, club and stone daggers, the obsidian long sword and axe, the pick, the javelins, the
  spell weapons, the One-use Scroll, the rope, hook and bags, and SL's own heirlooms that cross into a sequel
  object (El's Drinker, El's Shield, the Quicksilver Glove, the Silver Necklace and three rings). Each
  takes Shattered Lands' picture (Swap.source: a picture of SEGOBJEX.GFF, the Loader's own SL pictures,
  icons.new_chunks, among them), each colour the nearest of the sequel's stable ones as ravitems.picture,
  but for a magic item's colours that Shattered Lands cycles, each the colour at the same place along the
  item's run (ravshine.sequel_colour), so SL's shimmer stays (a plain item's are made still; SL's still greys 16-31, which the sequel cycles, take stable ones). The Twohand Sword
  (LONGER) is the sequel's own, its blade three steps longer, as Shattered Lands shows it
  (sequelicons.SHAPES, the user's ask, 2026-11-25). Darts +1 (OWN) is the sequel's own darts, the picture
  ravobjects.PICTURELESS gave it a copy of (its object 790's: the sequel has one drawing of darts, 791's the
  same with its flights in the green), with their points and their flights in the green (own()): the drawing
  Shattered Lands shows for its Darts +1 when the sequel is found (sequelicons.SEQUEL), the same pixels in the
  green. Till 2026-11-30 (the user's choice) it was the Loader's stand-in drawing (icons.darts_icon, 17 by 16),
  another shape than the darts a party brings from Shattered Lands. It needs no Shattered Lands.
- Magic items (Swap.run): a swapped picture of an item with a plus or a power that has fewer than
  SHINE_LEAST pixels in a cycled run is given a shine as ravshine's (every other pixel of its brightest
  SHINE_SHADES shades, more till SHINE_PIXELS shine, in the run): the run the sequel's own picture had
  (so the violet and green ones still tell apart), else as Shattered Lands' (icons.SHINE): weapons in
  the fire's, armour and worn things the water's; Shattered Lands' heirlooms and the spells' weapons in
  their Shattered Lands colour (the same item glows alike in both games: the user's, 2026-11-29).
- REDRAWN (12): pictures of things Shattered Lands has none of that clash with its style (Life Stealer,
  three pants, three hats, three sandals, the Stalker Cloak) or that the game has no picture of (the Net +1,
  its knots shimmering violet), redrawn for the mod (DRAWN_FILE: the mod's
  own art, in the sequel's palette numbers; Life Stealer's and the cloak's in cycled greens and blues, so
  they shine as before).

Each picture is shown by one object (the One-use Scroll's by its 39), so each is changed in place in the
Loader's copy of OBJEX.GFF (ravager.objects_fixed, step SKIP, after ravshine's: its four items here shine
as it has them): saved games show them too, and on the ground as in the inventory. The swaps need the
player's Shattered Lands (nothing from either game is in the repository); without it only the redraws and
Darts +1 (OWN).
"""

import os
import struct
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple, Union

from . import art, gff, icons, owncolors, ravshine, sprites
from .files import opened, without

SKIP = "item_icons"
DRAWN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ravager-item-icons.txt")
LONGER = "longer"  # (Swap.source: the sequel's own picture, its blade longer: sequelicons.SHAPES' great sword)
OWN = "own"  # (Swap.source: the sequel's own picture as it stands, its head and what it cycles in the run: own())
BAGS = (816, 3785, 3786)  # (SWAPS' bags: two pictures each, open and shut in the sequel, shut and open in SL)
OPEN = "open "  # (sources(): a bag's second picture, by OPEN + its number)
SHINE_LEAST, SHINE_SHADES, SHINE_PIXELS = 3, 3, 4
FIRE, WATER, GREEN, VIOLET, BLUE = ravshine.FIRE, ravshine.WATER, ravshine.GREEN, ravshine.VIOLET, ravshine.BLUE

Source = Union[int, str]  # (a picture of SL's SEGOBJEX.GFF; "mod:NAME", the Loader's icons.ICONS NAME; LONGER; OWN)


class Swap(NamedTuple):
    """The sequel's picture PICTURE (OBJEX.GFF's BMP), its item NAME, shown as SOURCE; RUN the cycled run a
    magic item's shine takes (None: a plain item, its picture still)."""
    picture: int
    name: str
    source: Source
    run: Optional[Tuple[int, ...]] = None


SWAPS: Tuple[Swap, ...] = (
    # weapons (the magic ones the run their own picture has: the sequel's own colour; never the fire by default)
    Swap(2031, "Dagger +1 (stone)", 780, FIRE),
    Swap(2032, "Dagger +2 (stone)", 780, VIOLET),
    Swap(2034, "Long Sword +2 (obsidian)", 2394, GREEN),
    Swap(2081, "Long Sword (obsidian)", 2394),
    Swap(2242, "Axe (obsidian)", "mod:Obsidian Axe"),
    Swap(2296, "Club", 2158),
    Swap(2307, "Bow", 2121),
    Swap(919, "Pick", 1494),  # (the Hot Springs' whole pick: 2396, once here, is the game's Broken Weapon, in two pieces)
    Swap(2033, "El's Drinker", 2134, FIRE),
    Swap(2041, "Flameblade (the spell's)", 2370, FIRE),  # (both burning whole, as Shattered Lands')
    Swap(2244, "Shillelagh (the spell's)", 2371, FIRE),
    Swap(2308, "Javelin", "mod:Javelin"),
    Swap(2312, "Javelin +2", "mod:Javelin +1", GREEN),
    Swap(2036, "Javelin of lightning", "mod:Javelin +1", FIRE),
    # the magic items the game gave no picture (ravobjects.PICTURELESS: pictures the Loader adds)
    Swap(3990, "Metal Dagger +1", "mod:Metal Dagger", FIRE),
    Swap(3991, "Metal Dagger +2", "mod:Metal Dagger", VIOLET),
    Swap(3992, "Darts +1", OWN, GREEN),  # (the sequel's own darts, as Shattered Lands' Darts +1 shows them)
    Swap(3531, "Twohand Sword", LONGER),
    Swap(2323, "Twohand Sword +3", LONGER, BLUE),
    # body armour: SL's piece of the same place and material (worn things shine in the water's)
    Swap(2328, "Armor (leather chest)", 2382),
    Swap(2157, "Armor +3 (leather chest; ravshine's 853)", 2382, WATER),
    Swap(2330, "Armor (leather arms)", 2391),
    Swap(2329, "Armor (leather legs)", 2389),
    Swap(2608, "Brigandine Armor (chest)", 2301),
    Swap(2606, "Brigandine Armor (arms)", 2308),
    Swap(2607, "Brigandine Armor (legs)", 2307),
    Swap(2332, "Chain Armor (chest)", 2272),
    Swap(2338, "Chain Armor (arms)", 2271),
    Swap(2335, "Chain Armor (legs)", 2270),
    Swap(1039, "Chain Armor +3 (legs)", 2270, GREEN),
    Swap(2331, "Ring Armor (chest)", 2309),
    Swap(2337, "Ring Armor (arms)", 2306),
    Swap(2334, "Ring Armor (legs)", 2310),
    Swap(2336, "Ring Armor (object 823: its type scale legs, the game named it Ring Armor)", 2310),
    Swap(2333, "Scale Armor (chest)", 2302),
    Swap(2162, "Scale Armor +1 (chest)", 2302, GREEN),
    Swap(2339, "Scale Armor (arms)", 2304),
    Swap(3953, "Scale Armor +1 (arms)", 2304, GREEN),
    Swap(3952, "Scale Armor +1 (legs)", 2303, GREEN),
    # shields, helms, bracers
    Swap(2159, "Shield +1", 2378, FIRE),
    Swap(2163, "Shield +3", 2378, BLUE),
    Swap(3950, "El's Shield", 2087, BLUE),
    Swap(2158, "Helm +1 (SL's Helm of Might's picture)", 2173, FIRE),
    Swap(3946, "Helm +3", 2380, FIRE),
    # (the sequel's bracers are the mod's Bracers of Defense: ravager.bracers_objects, the plain AC 9, the +1 AC 4,
    # the +3 AC 2, each its tier's picture and colour)
    Swap(2241, "Bracer (AC 9)", "mod:Bracers of Defense AC 9", GREEN),
    Swap(2343, "Bracer +3 (AC 2)", "mod:Bracers of Defense AC 2", WATER),
    Swap(2344, "Bracer +1 (AC 4)", "mod:Bracers of Defense AC 4", WATER),
    # clothing
    Swap(2103, "Belt", 2390),
    Swap(638, "Boots (ravshine's 1603)", 2388, GREEN),
    Swap(639, "Boots", 2388),
    Swap(2102, "Boots", 2388),
    Swap(2303, "Boots (violet)", 2388),
    Swap(2304, "Boots (green)", 2388),
    Swap(3932, "Gloves (the Quicksilver Glove)", 2150, GREEN),
    Swap(1275, "Gloves +3 (ravshine's 680)", 2150, WATER),
    # other things
    Swap(1596, "One-use Scroll", 2256),
    Swap(2559, "Rope", 1308),
    Swap(1037, "Grappling hook", 32),
    Swap(816, "Bag", 530),
    Swap(3785, "Bag", 599),
    Swap(3786, "Bag", 599),
    # SL's heirlooms that cross into a sequel object (ITEMS.BIN), as SL shows them, in its colour
    Swap(3935, "Necklace (SL's Silver Necklace, ravshine's 31209)", 2107, WATER),
    Swap(3939, "Ring (SL's Ring of Insight)", 2145, FIRE),
    Swap(3938, "Ring (SL's Wind Ring)", 2116, FIRE),
    Swap(3940, "Ring (SL's El's Ring)", 769, WATER),
)


def drawn(path: str = DRAWN_FILE) -> Dict[int, icons.Rows]:
    """The redrawn pictures (DRAWN_FILE): each sequel picture number, its rows (palette numbers, None clear)."""
    out: Dict[int, icons.Rows] = {}
    rows: Optional[List[List[Optional[int]]]] = None
    with open(path, encoding="ascii") as f:
        for line in f:
            line = line.strip()
            if line.startswith("picture "):
                rows = out.setdefault(int(line.split()[1]), [])
            elif line and not line.startswith("#") and rows is not None:
                rows.append([None if p == ".." else int(p, 16) for p in line.split()])
    return out


def in_sequel(rows: icons.Rows, sl_palette, stable, run: Optional[Tuple[int, ...]] = None) -> icons.Rows:
    """Shattered Lands' ROWS in the sequel's colours: those Shattered Lands cycles at the same place along
    RUN (a magic item's; ravshine.sequel_colour), the rest (all, with no RUN: a plain item lies still) the
    nearest of STABLE's (ravitems.stable_colours) by SL_PALETTE's colour. (Shattered Lands' 16-31 are
    still greys, which the sequel cycles: kept as they were, El's Shield, the bracers, gloves and the
    necklace flickered fire and water all over till 2026-11-29.)"""
    cache: Dict[int, int] = {}

    def nearest(p):
        if p is None or p == 0:
            return p
        if p not in cache:
            rgb, cycled = sl_palette[p], ravshine.sequel_colour(p, run) if run else None
            cache[p] = cycled if cycled is not None else \
                owncolors.Own(min(stable, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], rgb)))[0], p)
        return cache[p]
    return [[nearest(p) for p in r] for r in rows]


def shine(rows: icons.Rows, run: Tuple[int, ...], palette) -> icons.Rows:
    """ROWS shining in RUN, unless they already have SHINE_LEAST pixels in a cycled run: every other pixel
    (by x + y, as ravshine's) of their SHINE_SHADES brightest colours, more till SHINE_PIXELS shine (PALETTE:
    the sequel's)."""
    if sum(1 for r in rows for p in r if p in ravshine.CYCLED) >= SHINE_LEAST:
        return rows
    used = sorted({p for r in rows for p in r if p is not None and p not in ravshine.CYCLED},
                  key=lambda p: -sum(palette[p]))
    bright: set = set()
    for p in used:  # (the brightest SHINE_SHADES, and more till SHINE_PIXELS shine: a dagger's blade is a few)
        if len(bright) >= SHINE_SHADES and lit(rows, bright) >= SHINE_PIXELS:
            break
        bright.add(p)
    return icons.glow(rows, lambda p, x, y: p in bright and (x + y) % 2 == 0, run)


def own(rows: icons.Rows, run: Tuple[int, ...], palette) -> icons.Rows:
    """The sequel's own ROWS shining in RUN alone: their head, the colours sequelicons calls gold or steel in
    PALETTE (the sequel's: a dart's points), and what they have cycling (the darts' flights, which flicker in
    the fire's on the sequel's picture), every pixel stepping along RUN. It is what sequelicons.look makes of the
    same drawing for Shattered Lands (SEQUEL's Darts +1), so the item is one drawing and one glow in both games. The
    head shines in no more of it than icons.glint keeps."""
    from . import sequelicons
    head = {p for r in rows for p in r if p is not None and p not in ravshine.CYCLED
            and sequelicons.kind_of(palette[p]) in ("gold", "steel")}
    cycling = {(x, y) for y, r in enumerate(rows) for x, p in enumerate(r) if p in ravshine.CYCLED}
    keep = cycling | icons.glint(rows, {(x, y) for y, r in enumerate(rows) for x, p in enumerate(r)
                                        if p in head})  # (icons.glint: no more than 15 in a hundred)
    return [[run[(x + y) % len(run)] if (x, y) in keep else p for x, p in enumerate(r)] for y, r in enumerate(rows)]


def lit(rows: icons.Rows, colours) -> int:
    """How many of ROWS' pixels in COLOURS a shine takes (every other one, by x + y)."""
    return sum(1 for y, r in enumerate(rows) for x, p in enumerate(r) if p in colours and (x + y) % 2 == 0)


def sources(sl_objects: gff.Chunks) -> Dict[Source, icons.Rows]:
    """SWAPS' Shattered Lands pictures (SL_OBJECTS: SEGOBJEX.GFF's chunks with icons.new_chunks'), a missing one
    left out."""
    mod = {e[0]: e[3] for e in icons.ICONS}
    out: Dict[Source, icons.Rows] = {}
    for s in SWAPS:
        if s.source in (LONGER, OWN) or s.source in out:
            continue
        number = mod.get(s.source[4:]) if isinstance(s.source, str) else s.source
        if ("BMP ", number) in sl_objects:
            out[s.source] = icons.decode(sl_objects[("BMP ", number)])
            if s.picture in BAGS:
                out[f"{OPEN}{number}"] = art.decode_frame(sl_objects[("BMP ", number)], 1)[2]
    return out


def bag(objects: gff.Chunks, picture: int, frames: Sequence[icons.Rows]) -> gff.Chunks:
    """The sequel's bag PICTURE as Shattered Lands' FRAMES (shut, open), and its script to go with them: the
    sequel's names its own open one 0 and its shut one, which lies on the ground, 1. Each stands where the
    game's stood. Nothing if OBJECTS has another script or picture there."""
    from . import sequelicons
    chunk, script = objects[("BMP ", picture)], bytearray(objects.get(("SCMD", picture), b""))
    if struct.unpack_from("<H", chunk, 4)[0] != 2 or len(script) != 88 or (script[72], script[80]) != (1, 0):
        return {}
    for at in (72, 80):
        old, new = sequelicons.decode(chunk, script[at]), frames[1 - script[at]]
        script[at] = 1 - script[at]
        script[at + 5] += (len(new[0]) - len(old[0])) // 2
        script[at + 6] += len(new) - len(old)
    return {("BMP ", picture): sprites.encode_frames(frames), ("SCMD", picture): bytes(script)}


def chunks(objects: gff.Chunks, sl_pictures: Optional[Dict[Source, icons.Rows]] = None, sl_palette=None,
           stable: Sequence = (), palette=None) -> gff.Chunks:
    """The BMP chunks for the copy of OBJEX.GFF (OBJECTS, the sequel's): REDRAWN's always, SWAPS' OWN ones with
    PALETTE (the sequel's own), the others with SL_PICTURES (sources()), SL_PALETTE (Shattered Lands' colours),
    STABLE (the sequel's stable ones) and PALETTE (for the shine). A picture the sequel lacks (another release)
    is left out."""
    from . import sequelicons
    out: gff.Chunks = {}
    for number, rows in drawn().items():
        if ("BMP ", number) in objects:
            out[("BMP ", number)] = icons.encode(rows)
    for s in SWAPS:
        if ("BMP ", s.picture) not in objects:
            continue
        if s.source == OWN:
            if palette is not None and s.run is not None:
                out[("BMP ", s.picture)] = icons.encode(own(sequelicons.decode(objects[("BMP ", s.picture)]),
                                                            s.run, palette))
            continue
        if sl_pictures is None:
            continue
        if s.source == LONGER:
            rows = sequelicons.SHAPES["great sword"](sequelicons.decode(objects[("BMP ", s.picture)]))
        elif s.picture in BAGS and f"{OPEN}{s.source}" in sl_pictures:
            out.update(bag(objects, s.picture, [in_sequel(sl_pictures[key], sl_palette, stable)
                                                for key in (s.source, f"{OPEN}{s.source}")]))
            continue
        elif s.source in sl_pictures:
            rows = in_sequel(sl_pictures[s.source], sl_palette, stable, s.run)
        else:
            continue
        if s.run is not None:
            rows = shine(rows, s.run, palette)
        out[("BMP ", s.picture)] = icons.encode(rows)
    return out


def from_files(objects: gff.Chunks, sl_dir: Optional[str], sequel_dir: str, added: Optional[gff.Chunks] = None) -> gff.Chunks:
    """chunks() from the Shattered Lands in SL_DIR (None: the redraws and the OWN ones only) and the sequel in
    SEQUEL_DIR (its RESOURCE.GFF and region palettes, as ravgear's); the colors of ADDED's pictures noted (ravitems.note_colors)."""
    from . import ravager, ravitems
    from .ravtransfer import game_file as _gf  # (each file's name in any case, as ravgear's: Codex's #886)

    def read(path):
        with opened(path) as f:
            return gff.read_gff(f.read())
    if not sl_dir:
        return chunks(objects, palette=own_palette(sequel_dir))
    sl_objects = read(_gf(sl_dir, icons.OBJECTS_FILE))
    sl_objects.update(icons.new_chunks(sl_objects))
    gpl = read(_gf(sl_dir, "GPLDATA.GFF"))
    sl_palette = next(art.palette_colours(v) for k, v in sorted(gpl.items()) if k[0] == "PAL " and len(v) >= 768)
    resources = read(_gf(sequel_dir, ravager.RESOURCE_FILE))
    stable = ravitems.stable_colours(resources, ravitems.region_palettes(sequel_dir))
    ravitems.note_colors(added or {}, sl_objects, sl_palette, stable)
    return chunks(objects, sources(sl_objects), sl_palette, stable, art.palette_colours(resources[("PAL ", 1000)]))


def own_palette(sequel_dir: str):
    """The sequel's own colours (SEQUEL_DIR's RESOURCE.GFF, PAL 1000) for chunks()' OWN pictures; None if they
    can't be read."""
    from . import ravager
    from .files import find_file
    try:
        with opened(find_file(sequel_dir, ravager.RESOURCE_FILE) or "") as f:
            return art.palette_colours(gff.read_gff(f.read())[("PAL ", 1000)])
    except (OSError, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
        without(e)
        return None
