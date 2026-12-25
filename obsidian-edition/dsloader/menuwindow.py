"""The game menu, bigger: every button with its name beside it, and five new ones.

The menu (Tab) is WIND 10500 in RESOURCE.GFF, alike in both games: a frame (BMP 10000, 210 by 116), 14
buttons (BUTN, their pictures ICON) and an area over each (APFM) that puts its name in the bar below while
the pointer is on it. The Loader's copy gets a wider and taller frame, made from the game's own by
repeating plain strips of it, with three columns painted on it: PARTY, WORLD and GAME. The game's buttons
move there, and the new ones (the Journal, the calendar, the combat log, the world map
and the keys) are the game's kind: a stone made from its buttons' own, with a picture on it (ART).

Clicking a name works as its button does: the menu's buttons are as wide as their names reach. With every
name in sight the areas are left out, and the bar holds the menu's own (TITLE): the program looks an area up
only as the pointer comes from between two buttons, and these stand close enough to be crossed straight from one
to the next, the last one's name staying in the bar (2026-12-25).
"""

import collections
import struct
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import art, gff, wotrart
from .art import FONT_INK, FONT_SHADOW, Font
from .weaponpages import WIND_BACKGROUND, WIND_WIDTH

SKIP = "big_menu"  # (the sequel's: ravager.resources_fixed's name for it, a SKIP's to leave it out)
WINDOW, FRAME = 10500, 10000
OUR_FRAME = 10020  # (the options window has the game's frame too)
WIND_COUNT, ITEMS_AT, ITEM_SIZE = 243, 0x105, 30  # (savepages.py's)
SIZE_AT = 0x28  # a button's width and height
STOCK_SIZE = (210, 116)
GROW = (94, 68)
WIDTH, HEIGHT = STOCK_SIZE[0] + GROW[0], STOCK_SIZE[1] + GROW[1]
CORNER = ((320 - WIDTH) // 2, (200 - HEIGHT) // 2)  # where the window opens (the game's own: 55, 42)
MAP_BUTTON = (10, 10)  # the map's own menu button, as wide and high as WIDE_BUTTON's picture
WIDE_BUTTON = 10113  # (Gather's)
COLUMN_CUTS = ((56, 84, GROW[0] // 2), (122, 150, GROW[0] - GROW[0] // 2))  # the strips repeated: first
ROW_CUTS = ((56, 68, GROW[1] // 3), (76, 90, GROW[1] - GROW[1] // 3))  # and last line, how many more
TOP = 20
ROW, ROWS_AT = 19, TOP + 13
NAME_GAP, NAME_DOWN = 4, 4
BAR, BAR_X, BAR_UP = 11270, 18, 14  # the bar: its area, which the program looks for, 14 lines above the frame's end
TITLE = "GAME MENU"
RETURN = 10308

JOURNAL, CALENDAR, LOG, WORLD_MAP, KEYS = range(10320, 10325)  # the new buttons (their pictures the same numbers)
NEW = {JOURNAL: "journal", CALENDAR: "calendar", LOG: "log", WORLD_MAP: "world", KEYS: "keys"}
CLICKED = {0x8001 + k: cid for k, cid in enumerate(NEW)}  # the number each one's click is told by (gamepatch.big_menu)
# Other screens (the inventory, the character) show some of the same buttons, so the menu has copies of its own of
# those, as wide as their names: its table of buttons names the copies (gamepatch.big_menu). 11306's is above the
# bar's own number, BAR: the search takes any number above that last one for a new button's.
COPIES = {10300: 10330, 11304: 10331, 11305: 10332, 11306: 11333, 10308: 10334}


class Entry(NamedTuple):
    button: int
    name: str


COLUMNS: Tuple[Tuple[int, int, str, Tuple[Entry, ...]], ...] = (  # (left, a button's width, heading, its buttons)
    (43, 70, "PARTY", (Entry(10300, "Character"), Entry(11304, "Inventory"), Entry(11305, "Spells"),
                       Entry(11306, "Effects"), Entry(10306, "Center"), Entry(10313, "Gather"))),
    (117, 72, "WORLD", (Entry(JOURNAL, "Journal"), Entry(CALENDAR, "Calendar"), Entry(LOG, "Log"),
                        Entry(10305, "Area map"), Entry(WORLD_MAP, "World map"), Entry(KEYS, "Keys"))),
    (195, 66, "GAME", (Entry(10302, "Saves"), Entry(10303, "Options"), Entry(10301, "Exit"),
                       Entry(10310, "Walk"), Entry(10311, "Look"), Entry(10312, "Attack"))),
)
RETURN_AT, RETURN_WIDTH = (195, TOP + 127), 66

Rows = List[List[Optional[int]]]


class Colours(NamedTuple):
    """A game's palette numbers for the menu's letters and new pictures: ones no region changes and the
    colour cycler leaves alone (wotrart.stable_colours, ravitems.stable_colours)."""
    ink: int
    heading: int
    shadow: int
    pictures: Dict[str, int]


SHATTERED = Colours(52, 185, 208, dict(
    k=208, b=133, B=157, p=171, P=169, i=132, r=32, R=221, y=66, w=217, g=213, G=215, d=209, t=249, u=161, s=49))
RAVAGER = Colours(233, 193, 238, dict(
    k=253, b=207, B=206, p=192, P=194, i=218, r=186, R=177, y=100, w=224, g=234, G=233, d=251, t=226, u=234, s=236))
ART = {  # 14 by 14, a letter a colour (Colours.pictures), a dot or nothing the stone
    "journal": (
        "..............", "..............",
        "..bbb....bbb..", "bbpppb..bpppbb",
        "bppppbbbbppppb", "bpiiipBBpiiipb",
        "bppppPkkPppppb", "bpiiipkkpiiipb",
        "bppppPkkPppppb", "bpiiipkkpiiipb",
        "bppppPkkPppppb", "bbbbppkkppbbbb",
        ".kkkbbkkbbkkk.", "..............",
    ),
    "calendar": (
        "..............", "..b..b..b..b..",
        "..k..k..k..k..", ".brrrrrrrrrrb.",
        ".brRrryyrrRrb.", ".brrrrrrrrrrb.",
        ".bppppppppppk.", ".bpipipiprrpk.",
        ".bppppppprrpk.", ".bpipipipippk.",
        ".bppppppppppk.", ".bpipipippPPk.",
        ".bbbbbbbbbkk..", "..............",
    ),
    "log": (
        "..............", "GGGGGGGGGGGGGk",
        "GyyyyGGGGsGsGk", "GggggggggggggK",
        "kddddddddddkgk", "kdywwwwwdddkgk",
        "kddddddddddkgk", "kdrRRRddddwkgk",
        "kddddddddddkGk", "kdtttttwwddkGk",
        "kddddddddddkgk", "kdwwwwuudddkgk",
        "kkkkkkkkkkkkkk", "..............",
    ),
    "world": (
        "..............", "bb..........bb",
        "bPpppppppppPPb", "bPppiipppppPpb",
        ".kpiiiippttpk.", ".kppppppptttk.",
        ".kprpppppppPk.", ".kppirpppppPk.",
        ".kpppprrpppPk.", ".kppppppprpPk.",
        ".kpuuppprprPk.", "bPpuuupppRppPb",
        "bPPpppppprpPPb", "bb..........bb",
    ),
    "keys": (
        "..............", "..GGGGGGGGGG..",
        "..GwwwwwwwwGk.", ".GwwwkkkkwwGGk",
        ".Gwwkkwwkkwggk", ".GwwwwwwkkwGgk",
        ".GwwwwwkkwwGgk", ".GwwwwkkwwwGgk",
        ".GwwwwwwwwwGgk", ".GwwwwkkwwwGgk",
        ".GggggggggggGk", ".ggGGGGGGGGggk",
        "..kkkkkkkkkkk.", "..............",
    ),
}
ART_AT = 1  # the drawing's corner on its button
STONE_FROM = (10100, 10101, 10102, 10103, 10105, 10106)  # the buttons whose common pixels make the new ones' stone
FACE = 2  # the stone's edge: inside it a pixel must be one of its commonest colours
FRAMES = 4  # as it is, the pointer over it, out of use, pressed


def _frame(chunk: bytes, frame: int) -> Rows:
    """FRAME of a picture chunk in whichever of the games' three forms it is."""
    for decode in (lambda: wotrart.decode_plnr(chunk, frame), lambda: art.decode_packed(chunk, frame)[2],
                   lambda: art.decode_frame(chunk, frame)[2]):
        try:
            return [[p or None for p in row] for row in decode()]
        except (ValueError, IndexError, struct.error):
            continue
    raise ValueError("a picture in no form the games have")


def _repeated(count: int, cuts: Sequence[Tuple[int, int, int]]) -> List[int]:
    """The lines 0 to COUNT, each cut's strip (first, last, how many more) gone over back and forth after it."""
    out = []
    for i in range(count):
        out.append(i)
        for first, last, more in cuts:
            if i == last:
                at, step = last, -1
                for _ in range(more):
                    at += step
                    if at in (first, last):
                        step = -step
                    out.append(at)
    return out


def _write(rows: Rows, font: Font, x: int, y: int, text: str, ink: int, shadow: int) -> None:
    colours = {FONT_INK: ink, FONT_SHADOW: shadow}
    for ch in text:
        width, data = font.glyph(ch)
        for gy in range(font.height):
            for gx in range(width):
                c = colours.get(data[gy * width + gx])
                if c is not None:
                    rows[y + gy][x + gx] = c
        x += width


def _text_width(font: Font, text: str) -> int:
    return sum(font.glyph(ch)[0] for ch in text)


def _corner_plates(rows: Rows, button: Rows, shadow: int) -> None:
    """A bare stone behind each of the frame's top corners, its edges and face BUTTON's. The map's menu button
    (MAP_BUTTON) stays lit under the menu, and showed between the points of the left one."""
    left, top = (MAP_BUTTON[k] - CORNER[k] for k in (0, 1))
    width, height = len(button[0]), len(button)
    face = [c or button[1][1] for c in button[1]]
    for y in range(-1, height + 1):
        for x in range(-1, width + 1):
            if not (0 <= x < width and 0 <= y < height):
                colour = shadow
            elif x in (0, width - 1) or y in (0, height - 1):
                colour = button[y][x]
            else:
                colour = face[1 + (x * 5 + y * 7) % (width - 2)]
            for at in (left + x, WIDTH - 1 - left - x):
                if rows[top + y][at] is None:
                    rows[top + y][at] = colour


def frame_picture(stock: Rows, button: Rows, font: Font, colours: Colours) -> Rows:
    """The menu's frame: STOCK stretched, the headings and the names on it. BUTTON: a wide button's picture."""
    if (len(stock[0]), len(stock)) != STOCK_SIZE:
        raise ValueError("not the game's own menu frame")
    across, down = _repeated(STOCK_SIZE[0], COLUMN_CUTS), _repeated(STOCK_SIZE[1], ROW_CUTS)
    rows = [[stock[y][x] for x in across] for y in down]
    _corner_plates(rows, button, colours.shadow)
    for left, width, heading, entries in COLUMNS:
        _write(rows, font, left + (width - _text_width(font, heading)) // 2, TOP + 1, heading, colours.heading, colours.shadow)
        for k, entry in enumerate(entries):
            _write(rows, font, left + _picture_width(entry.button) + NAME_GAP, ROWS_AT + k * ROW + NAME_DOWN, entry.name,
                   colours.ink, colours.shadow)
    _write(rows, font, (WIDTH - _text_width(font, TITLE)) // 2, HEIGHT - BAR_UP, TITLE, colours.heading, colours.shadow)
    _write(rows, font, RETURN_AT[0] + _picture_width(RETURN) + NAME_GAP, RETURN_AT[1] + NAME_DOWN, "Return", colours.ink, colours.shadow)
    return rows


def _picture_width(button: int) -> int:
    return 28 if button in (10313, RETURN) else 16


def stone(pictures: Sequence[Rows]) -> Rows:
    """The bare button PICTURES (one frame of each of STONE_FROM's) share: each pixel their commonest."""
    size = len(pictures[0])
    out = [[collections.Counter(p[y][x] for p in pictures).most_common(1)[0] for x in range(size)] for y in range(size)]
    inside = range(FACE, size - FACE)
    plain = [c for c, _ in collections.Counter(out[y][x][0] for y in (1, size - FACE) for x in inside).most_common(3)]
    for y in inside:
        for x in inside:
            colour, votes = out[y][x]
            if votes < len(pictures) // 2 or colour not in plain:  # (some button's own picture: plain stone there)
                out[y][x] = (plain[(x * 7 + y * 5) % len(plain) if (x * 3 + y * y) % 4 == 0 else 0], 0)
    return [[c for c, _ in row] for row in out]


def button_picture(name: str, stones: Sequence[Rows], colours: Colours,) -> List[Rows]:
    """The four frames of a new button: ART's NAME on each frame's stone."""
    out = []
    for bare in stones:
        rows = [list(r) for r in bare]
        for y, line in enumerate(ART[name]):
            for x, letter in enumerate(line):
                if letter in colours.pictures:
                    rows[ART_AT + y][ART_AT + x] = colours.pictures[letter]
        out.append(rows)
    return out


def _sized(chunk: bytes, width: int, height: int) -> bytes:
    out = bytearray(chunk)
    struct.pack_into("<HH", out, SIZE_AT, width, height)
    return bytes(out)


def _item(kind: bytes, cid: int, x: int, y: int) -> bytes:
    return bytes(4) + kind + struct.pack("<IHH", cid, x, y) + bytes(ITEM_SIZE - 16)


def _button(template: bytes, old_id: int, new_id: int, picture: Optional[int] = None) -> bytes:
    """The game's button OLD_ID as button NEW_ID, with PICTURE in place of its own when given."""
    out = template.replace(struct.pack("<I", old_id), struct.pack("<I", new_id))
    return out if picture is None else out.replace(struct.pack("<I", 10100), struct.pack("<I", picture))


def chunks(resource: gff.Chunks, colours: Colours = SHATTERED) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of RESOURCE.GFF: the menu's window, its frame and its buttons."""
    from .savepages import encode_frames
    font = Font(resource[("FONT", 100)])
    added: Dict[Tuple[str, int], bytes] = {}
    items = [_item(b"APFM", BAR, BAR_X, HEIGHT - BAR_UP)]

    def place(cid: int, x: int, y: int, width: int) -> None:
        if cid in NEW:
            told = next((n for n, new in CLICKED.items() if new == cid), cid)
            chunk = _button(resource[("BUTN", 10300)], 10300, told, cid)
        else:
            told = COPIES.get(cid, cid)
            chunk = _button(resource[("BUTN", cid)], cid, told)
        added[("BUTN", told)] = _sized(chunk, width, 16)
        items.append(_item(b"BUTN", told, x, y))

    place(RETURN, *RETURN_AT, RETURN_WIDTH)
    for left, width, _, entries in COLUMNS:
        for k, entry in enumerate(entries):
            place(entry.button, left, ROWS_AT + k * ROW, width)
    window = bytearray(resource[("WIND", WINDOW)][:ITEMS_AT]) + b"".join(items)
    struct.pack_into("<I", window, 4, len(window))
    struct.pack_into("<HH", window, WIND_WIDTH, WIDTH, HEIGHT)
    struct.pack_into("<I", window, WIND_BACKGROUND, OUR_FRAME)
    struct.pack_into("<H", window, WIND_COUNT, len(items))
    added[("WIND", WINDOW)] = bytes(window)
    stock, button = (_frame(resource[key], 0) for key in (("BMP ", FRAME), ("ICON", WIDE_BUTTON)))
    added[("BMP ", OUR_FRAME)] = encode_frames([frame_picture(stock, button, font, colours)])
    pictures = [resource[("ICON", i)] for i in STONE_FROM]
    stones = [stone([_frame(p, f) for p in pictures if f < struct.unpack_from("<H", p, 4)[0]]) for f in range(FRAMES)]
    for cid, name in NEW.items():
        added[("ICON", cid)] = encode_frames(button_picture(name, stones, colours))
    return added


def rav_chunks(resource: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """chunks for Wake of the Ravager's RESOURCE.GFF (its copy: ravager.resources_fixed, after ravui)."""
    return chunks(resource, RAVAGER)
