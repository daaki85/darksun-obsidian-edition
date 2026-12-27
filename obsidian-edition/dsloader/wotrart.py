"""Wake of the Ravager's spell icons in Shattered Lands, read from the player's own Wake of the
Ravager (its RESOURCE.GFF) when the Loader writes its copy of Shattered Lands' RESOURCE.GFF:
nothing from either game is in the repository.

Wake of the Ravager's icons (ICON 21000 + the spell, as Shattered Lands') are its own kind of
picture: the frame's header as Shattered Lands has it (16 by 16), then no rows but 0FFh, "PLNR",
the bits a pixel (4 or 5) and a colour map of that many bits' worth of palette numbers, then the
pixels as codes of those bits, the highest first. Code 0 is an escape: 0 then 0 is a pixel of
colour 0, 0 then k the last pixel k + 2 more times. (Worked out from the 101 spells both games
have: 38 come out the same as Shattered Lands' pixel for pixel, the rest within the colours its
fewer allow.) Its palette (RESOURCE.GFF's PAL 1000) isn't Shattered Lands', so each colour becomes
the nearest of Shattered Lands' that no region changes (the same in all its GPLDATA.GFF palettes).

ICONS: the 6th-level priest spells' icons, by name: its number in Wake of the Ravager (Whirlwind,
which it hasn't, takes its Sand Storm's, "a very large version of a dust devil"). Without Wake of
the Ravager (or for an icon it can't give), FALLBACKS: a Shattered Lands icon (its template's, or
the nearest in kind) tinted halfway toward the spell's colour, in the same stable colours. DRAWN:
the mod's own, for a spell Wake of the Ravager hasn't (Restore Youth's fountain)."""

import itertools
import os
import struct
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

from . import art, gff, icons
from .files import PICTURES, find_file, listed, opened, unread, without, worth

ICONS: Dict[str, int] = {
    "Blade Barrier": 21208, "Fire Seeds": 21209, "Heal": 21210, "Harm": 21211, "Heartseeker": 21212,
    "Sunstroke": 21213, "Wall of Thorns": 21214, "Water of Life": 21215, "Whirlwind": 21205,
}
# ... and without it: Shattered Lands' icon (ICON 21000 + its spell) and the tint, by name
FALLBACKS: Dict[str, Tuple[int, Tuple[int, int, int]]] = {
    "Heal": (21127, (255, 230, 140)), "Harm": (21128, (110, 0, 20)),  # Cure and Cause Critical Wounds'
    "Blade Barrier": (21137, (180, 190, 210)), "Wall of Thorns": (21073, (40, 110, 30)),  # Wall of Fire's, Entangle's
    "Sunstroke": (21131, (255, 210, 0)), "Fire Seeds": (21120, (255, 90, 0)),  # Flame Strike's, Produce Fire's
    "Heartseeker": (21136, (90, 140, 40)), "Water of Life": (21127, (40, 110, 255)),  # Slay Living's, Cure Critical's
    "Whirlwind": (21083, (215, 215, 230)),  # Dust Devil's
}
# ... and the mod's own, drawn: each letter a colour (DRAWN_COLOURS), made the nearest stable one.
# Restore Youth: a fountain of youth, its top bowl spilling water into a pool, on light blue water
# in a bevelled frame (a mid blue top and left, the darkest blue bottom and right)
DRAWN_COLOURS: Dict[str, Tuple[int, int, int]] = {
    "B": (16, 28, 137), "w": (97, 133, 214), "b": (157, 198, 255), "W": (250, 250, 255),
    "p": (52, 76, 178), "S": (215, 210, 195), "s": (150, 140, 125), "d": (90, 80, 70)}
DRAWN: Dict[str, Tuple[str, ...]] = {
    "Restore Youth": ("wwwwwwwwwwwwwwwB",
                      "wbbbbbbWWbbbbbbB",
                      "wbbbbWbWWbWbbbbB",
                      "wbbbWbbWWbbWbbbB",
                      "wbbWbsSSSSsbWbbB",
                      "wbbWbbdssdbbWbbB",
                      "wbWbbbbSsbbbbWbB",
                      "wbWbbbbSsbbbbWbB",
                      "wWbbbbbSsbbbbbWB",
                      "wWbbbbbSsbbbbbWB",
                      "wSpwpppWWpppwpSB",
                      "wsSSSSSSSSSSSSsB",
                      "wbsSSSSSSSSSSsbB",
                      "wbbssssssssssbbB",
                      "wbbbddddddddbbbB",
                      "BBBBBBBBBBBBBBBB"),
}


def drawn(name: str, stable) -> List[List[int]]:
    """DRAWN's NAME in the nearest of the STABLE colours (palette numbers)."""
    near = {k: min(stable, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], rgb)))[0]
            for k, rgb in DRAWN_COLOURS.items()}
    return [[near[ch] for ch in row] for row in DRAWN[name]]
HEAL_SPIN = (211, b"HEAL:")  # (how a RESOURCE.GFF is told for Wake of the Ravager's)
PALETTE = ("PAL ", 1000)
PLNR = b"\xffPLNR"
GOG_NAMES = ("Dark Sun 2", "Dark Sun Wake of the Ravager", "Dark Sun - Wake of the Ravager", "Wake of the Ravager")


def _codes(data: bytes, bits: int) -> Iterator[int]:
    acc = n = 0
    for byte in data:
        acc, n = (acc << 8) | byte, n + 8
        while n >= bits:
            n -= bits
            yield (acc >> n) & ((1 << bits) - 1)
        acc &= (1 << n) - 1  # (what is read is dropped, or the number grows with the picture and slows each step)


def decode_plnr(chunk: bytes, index: int = 0) -> List[List[int]]:
    """A PLNR picture's frame INDEX (an icon's only one) as rows of palette numbers (Wake of the Ravager's palette)."""
    offset, = struct.unpack_from("<I", chunk, 6 + 4 * index)
    width, height = art.checked_size(*struct.unpack_from("<HH", chunk, offset))
    at = offset + 4
    if chunk[at:at + 5] != PLNR:
        raise ValueError("not a PLNR picture")
    bits = chunk[at + 5]
    colours = chunk[at + 6:at + 6 + (1 << bits)]
    codes, pixels, last = _codes(chunk[at + 6 + (1 << bits):], bits), [], 0
    for code in codes:
        if len(pixels) >= width * height:
            break
        if code:
            pixels.append(code)
            last = code
            continue
        count = next(codes, 0)
        if count:
            pixels += [last] * (count + 2)
        else:
            pixels.append(0)
            last = 0
    pixels = (pixels + [0] * (width * height))[:width * height]
    return [[colours[p] for p in pixels[y * width:(y + 1) * width]] for y in range(height)]


def is_wotr_resources(path: str) -> bool:
    try:
        with opened(path) as f:
            spin = gff.read_gff(f.read()).get(("SPIN", HEAL_SPIN[0]), b"")
    except (OSError, gff.GffError, ValueError, struct.error):
        return False
    return spin.startswith(HEAL_SPIN[1])


# where GOG puts it, on any drive (as launch.GOG_SUBDIRS for Shattered Lands)
GOG_PARENTS = (r"GOG Games", r"Program Files (x86)\GOG Galaxy\Games", r"Program Files\GOG Galaxy\Games",
               r"GOG Galaxy\Games")
SETTING = "wotr_dir"  # (the Loader's settings: the folder the player chose, if any)


def _gog_folders() -> Iterator[str]:
    """GOG's usual places on each drive, then Steam's, a drive looked at only when needed (launch.drives)."""
    from . import launch  # (here, so the import stays one way)
    for drive in launch.drives():
        for parent in GOG_PARENTS:
            for name in GOG_NAMES:
                yield os.path.join(drive, parent, name)
        for folder in launch.steam_subdirs(launch.STEAM_WOTR):
            yield os.path.join(drive, folder)


def folders_beside(game_dir: Optional[str]) -> List[str]:
    """The folders beside a game's (GAME_DIR), to look for the other game in: Steam's two places when the game
    is in one of them, then those with Ravager, Wake or Dark Sun in their names (GOG Galaxy names the two "Dark
    Sun" and "Dark Sun 2"), then the rest."""
    if not game_dir:
        return []
    from . import launch
    own = os.path.abspath(game_dir)
    series = os.path.dirname(os.path.dirname(os.path.dirname(own)))
    steam = [os.path.join(series, *place.split("\\")) for place in (launch.STEAM_SL, launch.STEAM_WOTR)]
    parent = os.path.dirname(own)
    try:
        folders = [os.path.join(parent, d) for d in sorted(os.listdir(parent))
                   if os.path.join(parent, d) != own]
    except OSError:
        folders = []
    others = [place for place in steam if os.path.normcase(place) != os.path.normcase(own)]
    if len(others) < len(steam):
        folders = others + folders
    likely = [f for f in folders if _named(f)]
    return likely + [f for f in folders if f not in likely]


def _named(path: str) -> bool:
    """PATH's name says that the game may be in it."""
    return any(w in os.path.basename(path).lower() for w in ("ravager", "wake", "dark sun"))


def _chosen() -> Optional[str]:
    from . import launch  # (its settings: here, so the import stays one way)
    try:
        return launch.load_settings().get(SETTING) or None
    except (OSError, ValueError):
        return None


def find_resources(sl_dir: Optional[str], given: Optional[str] = None) -> Optional[str]:
    """Wake of the Ravager's RESOURCE.GFF: in GIVEN (a folder; else the one chosen on the Loader's
    Options tab), else in a folder beside Shattered Lands' SL_DIR (whatever its name: GOG Galaxy's
    is "Dark Sun 2"), else in GOG's usual places; in each, or in a folder inside it. None if none is
    found. A search's answer is kept for the run (_FOUND), while the file is still there: the
    Options tab asks each time it is built, and the folders beside the game's can be many."""
    first = given or _chosen()
    own = resources_in(first)  # (the chosen folder first, uncached: one that comes back, as a drive
    if own:                    # plugged in again, wins over another installation's file kept, #811)
        return own
    key = (sl_dir, first)
    if key in _FOUND and (_FOUND[key] is None or os.path.isfile(_FOUND[key])):
        return _FOUND[key]
    with unread(told=False) as shut:  # (the many places it may be in: one that can't be looked in is no loss)
        found = _search(sl_dir, first)
    for path, error in shut.items() if found is None else ():
        if _named(path) or _named(os.path.dirname(path)):  # (unless it looks like the game's: found again perhaps)
            without(OSError(error.errno, error.strerror, path))
            return None
    _FOUND[key] = found
    return found


_FOUND: Dict[Tuple[Optional[str], Optional[str]], Optional[str]] = {}


def forget_searches() -> None:
    """Look everywhere again the next time: the game may have been installed since."""
    _FOUND.clear()


def places(sl_dir: Optional[str], first: Optional[str] = None) -> Iterator[str]:
    """Where the sequel is looked for, in order: FIRST (else the folder chosen on the Options tab), beside Shattered
    Lands' SL_DIR, then GOG's and Steam's usual places."""
    first = first or _chosen()
    return itertools.chain([first] if first else [], folders_beside(sl_dir), _gog_folders())


def _search(sl_dir: Optional[str], first: Optional[str]) -> Optional[str]:
    for folder in places(sl_dir, first):
        path = resources_in(folder)
        if path:
            return path
    return None


def resources_in(folder: Optional[str]) -> Optional[str]:
    """Wake of the Ravager's RESOURCE.GFF in FOLDER or a folder inside it, and nowhere else (for a
    folder the player chose: find_resources also looks beside the game and in GOG's places, so an
    empty folder would pass on another installation's file, #808). None if it has none."""
    if not folder or not os.path.isdir(folder):
        return None
    inner = [os.path.join(folder, d) for d in listed(folder) if os.path.isdir(os.path.join(folder, d))]
    for place in [folder] + inner:
        path = find_file(place, "RESOURCE.GFF")
        if path and (is_wotr_resources(path) or (find_file(place, OBJECTS_FILE) and worth(path) == PICTURES)):
            return path  # (told by the file beside it too: its text may be translated)
    return None


def stable_colours(gpl_data: bytes) -> List[Tuple[int, Tuple[int, int, int]]]:
    """Shattered Lands' palette numbers no region changes (alike in every GPLDATA.GFF palette) and
    the game's colour cycler doesn't turn (ghost.CYCLED: 1-15 and 240-248; colour 5, a green
    alike in every palette, pulsed in pictures drawn with it)."""
    from .ghost import CYCLED
    palettes = [art.palette_colours(v) for k, v in sorted(gff.read_gff(gpl_data).items())
                if k[0] == "PAL " and len(v) >= 768]
    return [(i, palettes[0][i]) for i in range(256)
            if all(p[i] == palettes[0][i] for p in palettes) and not any(i in r for r in CYCLED)]


def to_shattered_lands(rows: Sequence[Sequence[int]], wotr_palette, stable) -> List[List[int]]:
    """ROWS (Wake of the Ravager's palette) in the nearest of Shattered Lands' STABLE colours."""
    cache: Dict[int, int] = {}

    def nearest(p: int) -> int:
        if p not in cache:
            rgb = wotr_palette[p]
            cache[p] = min(stable, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], rgb)))[0]
        return cache[p]
    return [[nearest(p) for p in row] for row in rows]


def spell_icons(wotr_resources: str, sl_gpldata: str) -> Dict[str, List[List[int]]]:
    """Each of ICONS as rows of Shattered Lands' palette numbers: {} if the files or the palette
    can't be read, and without an icon that is missing or can't be decoded (its fallback is used for
    it alone, the others kept: issue #988)."""
    errors = (OSError, KeyError, ValueError, IndexError, struct.error, gff.GffError)
    try:
        with opened(wotr_resources) as f:
            chunks = gff.read_gff(f.read())
        with opened(sl_gpldata) as f:
            stable = stable_colours(f.read())
        palette = art.palette_colours(chunks[PALETTE])
    except errors:
        return {}
    out: Dict[str, List[List[int]]] = {}
    for name, number in ICONS.items():
        try:
            out[name] = to_shattered_lands(decode_plnr(chunks[("ICON", number)]), palette, stable)
        except errors:
            pass
    return out


# Its pictures on the ground for two of them (OBJEX.GFF, beside its RESOURCE.GFF): its table of a
# spell's area picture gives Blade Barrier object 8432 (circling blades) and Wall of Thorns 8425
# (a tangle of thorns), neither in Shattered Lands. AREA_OBJECTS: each, by name, its object and
# picture (BMP) numbers in the Loader's copy of SEGOBJEX.GFF (the same objects; free pictures),
# made from Shattered Lands' fire wall's object (8419: its +2 and +4 the picture's anchor, from
# Wake of the Ravager's) and recoloured in the stable colours (DSCLOG's NS_SETUP puts them in the
# walls' own entries, AREA_NEW). Without Wake of the Ravager, AREA_FALLBACKS: the fire wall's own
# picture in a colour of the spell's, as bright as each pixel.
OBJECTS_FILE = "OBJEX.GFF"
FIRE_WALL_OBJECT = 8419
AREA_OBJECTS: Dict[str, Tuple[int, int]] = {"Blade Barrier": (8432, 2650), "Wall of Thorns": (8425, 2651)}
AREA_FALLBACKS: Dict[str, Tuple[int, int, int]] = {"Blade Barrier": (200, 210, 235), "Wall of Thorns": (120, 80, 35)}
OJFF_ANCHOR = 2  # (two words: x and y)


def _nearest_map(colours: Sequence[Tuple[int, int, int]], stable) -> Dict[int, int]:
    return {p: min(stable, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], rgb)))[0]
            for p, rgb in enumerate(colours)}


def area_chunks(wotr_resources: Optional[str], sl_chunks: gff.Chunks, sl_gpldata: str) -> gff.Chunks:
    """AREA_OBJECTS' objects and pictures for the Loader's SEGOBJEX.GFF (SL_CHUNKS the game's):
    Wake of the Ravager's (beside WOTR_RESOURCES), else AREA_FALLBACKS' ({} if neither can be made)."""
    try:
        with opened(sl_gpldata) as f:
            gpl = f.read()
        stable = stable_colours(gpl)
        sl_palette = next(art.palette_colours(v) for k, v in sorted(gff.read_gff(gpl).items())
                          if k[0] == "PAL " and len(v) >= 768)
        wall = sl_chunks[("OJFF", FIRE_WALL_OBJECT)]
        wall_picture = sl_chunks[("BMP ", struct.unpack_from("<H", wall, icons.OJFF_ICON)[0])]
    except (OSError, StopIteration, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
        without(e)
        return {}
    theirs: gff.Chunks = {}
    folder = os.path.dirname(wotr_resources) if wotr_resources else None
    objex = find_file(folder, OBJECTS_FILE) if folder else None
    try:
        if objex:
            with opened(objex) as f:
                theirs = gff.read_gff(f.read())
            with opened(wotr_resources) as f:
                wotr_map = _nearest_map(art.palette_colours(gff.read_gff(f.read())[PALETTE]), stable)
    except (OSError, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
        without(e)
        theirs = {}
    out: gff.Chunks = {}
    for name, (number, picture) in AREA_OBJECTS.items():
        record = bytearray(wall)
        struct.pack_into("<H", record, icons.OJFF_ICON, picture)
        try:
            own = theirs[("OJFF", number)]
            frames = icons.recolour_frames(theirs[("BMP ", struct.unpack_from("<H", own, icons.OJFF_ICON)[0])], wotr_map)
            record[OJFF_ANCHOR:OJFF_ANCHOR + 4] = own[OJFF_ANCHOR:OJFF_ANCHOR + 4]
        except (KeyError, ValueError, IndexError, struct.error):
            tint = AREA_FALLBACKS[name]
            shades = [tuple(c * (r * 3 + g * 6 + b) // 2550 for c in tint) for r, g, b in sl_palette]
            frames = icons.recolour_frames(wall_picture, _nearest_map(shades, stable))
        out[("OJFF", number)] = bytes(record)
        out[("BMP ", picture)] = frames
    return out


def tinted(rows: Sequence[Sequence[Optional[int]]], palette, stable, tint: Tuple[int, int, int]) -> List[List[Optional[int]]]:
    """ROWS (Shattered Lands' palette numbers) each halfway toward TINT, in the nearest STABLE colour."""
    cache: Dict[int, int] = {}

    def shade(p: int) -> int:
        if p not in cache:
            rgb = tuple((a + b) // 2 for a, b in zip(palette[p], tint))
            cache[p] = min(stable, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], rgb)))[0]
        return cache[p]
    return [[shade(p) if p is not None else None for p in row] for row in rows]


def chunks(wotr_resources: Optional[str], sl_gpldata: str, numbers: Dict[str, int],
           sl_chunks: Optional[Dict[Tuple[str, int], bytes]] = None) -> Dict[Tuple[str, int], bytes]:
    """ICON chunks for Shattered Lands, NUMBERS each spell's icon number there: Wake of the
    Ravager's (WOTR_RESOURCES, if found), else FALLBACKS' from SL_CHUNKS (its RESOURCE.GFF's)."""
    found = spell_icons(wotr_resources, sl_gpldata) if wotr_resources else {}
    out = {("ICON", numbers[name]): icons.encode(rows) for name, rows in found.items() if name in numbers}
    if sl_chunks is None:
        return out
    try:
        with opened(sl_gpldata) as f:
            gpl = f.read()
        stable = stable_colours(gpl)
        palette = next(art.palette_colours(v) for k, v in sorted(gff.read_gff(gpl).items())
                       if k[0] == "PAL " and len(v) >= 768)
    except (OSError, StopIteration, ValueError, IndexError, struct.error, gff.GffError) as e:
        without(e)
        return out
    for name, number in numbers.items():
        if name in DRAWN and ("ICON", number) not in out:
            try:
                out[("ICON", number)] = icons.encode(drawn(name, stable))
            except ValueError:
                pass  # (no stable colours: the game draws none)
        if ("ICON", number) in out or name not in FALLBACKS:
            continue
        icon, tint = FALLBACKS[name]
        try:
            out[("ICON", number)] = icons.encode(tinted(icons.decode(sl_chunks[("ICON", icon)]), palette, stable, tint))
        except (KeyError, ValueError, IndexError, struct.error):
            pass  # (no icon: the game draws none)
    return out
