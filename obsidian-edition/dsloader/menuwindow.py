"""The game menu, bigger: every button with its name beside it, and five new ones.

The menu (Esc) is WIND 10500 in RESOURCE.GFF, alike in both games: a frame (BMP 10000, 210 by 116), 14
buttons (BUTN, their pictures ICON) and an area over each (APFM) that puts its name in the bar below while
the pointer is on it. The Loader's copy gets a wider and taller frame, made of joined pieces of the game's
own (seamless.py), with three columns painted on it: PARTY, WORLD and GAME. The game's buttons move there,
and the new ones (the Journal, the calendar, the combat log, the world map and the keys) are the game's
kind: a stone made from its buttons' own, with a picture on it (ART).

Clicking a name works as its button does: the menu's buttons are as wide as their names reach. With every
name in sight the areas are left out, and the bar holds the menu's own (TITLE): the program looks an area up
only as the pointer comes from between two buttons, and these stand close enough to be crossed straight from one
to the next, the last one's name staying in the bar (2026-12-25).
"""

import collections
import struct
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import art, gff, owncolors, seamless, wotrart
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
INSIDE = (43, 21, 125, 73)  # the stone the buttons stand on: left, top, width, height in the game's own frame
ARMS, SPIKE = 38, 14  # (kept as drawn in the rim: its corners, and half of the point in the middle of its top)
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
            return [[p or None for p in row] for row in owncolors.restored(decode())]
        except (ValueError, IndexError, struct.error):
            continue
    raise ValueError("a picture in no form the games have")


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


def _bigger(stock: Rows, palette: Sequence[Sequence[int]]) -> Rows:
    """STOCK with GROW more columns and rows of its own: whole pieces of it, joined where they match best. The two
    sides of the rim, the two halves of its top and foot, and the stone inside are each made bigger on their own."""
    pixels = [[None if c is None else (*palette[c], c) for c in row] for row in stock]
    left, top, width, height = INSIDE
    inside = [row[left:left + width] for row in pixels[top:top + height]]
    inside = seamless.widen(seamless.deepen(inside, height + GROW[1], 3, 3), width + GROW[0], 3, 3)
    half, tall = STOCK_SIZE[0] // 2, STOCK_SIZE[1] + GROW[1]
    sides = [seamless.deepen([row[part] for row in pixels], tall, ARMS, ARMS) for part in (slice(left), slice(left + width, None))]
    ends = []
    for rows in (pixels[:top], pixels[top + height:]):
        ends.append([a + b for a, b in zip(
            seamless.widen([row[:half] for row in rows], half + GROW[0] // 2, ARMS, SPIKE),
            seamless.widen([row[half:] for row in rows], half + GROW[0] - GROW[0] // 2, SPIKE, ARMS))])
    middle = [a + b + c for a, b, c in zip(sides[0][top:], inside, sides[1][top:])]
    return [[pixel and pixel[3] for pixel in row] for row in ends[0] + middle + ends[1]]


def frame_picture(stock: Rows, font: Font, colours: Colours, palette: Sequence[Sequence[int]]) -> Rows:
    """The menu's frame: STOCK made bigger, the headings and the names on it."""
    if (len(stock[0]), len(stock)) != STOCK_SIZE:
        raise ValueError("not the game's own menu frame")
    rows = _bigger(stock, palette)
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
    font, palette = Font(resource[("FONT", 100)]), art.palette_colours(resource[("PAL ", 1000)])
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
    added[("BMP ", OUR_FRAME)] = encode_frames([frame_picture(_frame(resource[("BMP ", FRAME)], 0), font, colours, palette)])
    pictures = [resource[("ICON", i)] for i in STONE_FROM]
    stones = [stone([_frame(p, f) for p in pictures if f < struct.unpack_from("<H", p, 4)[0]]) for f in range(FRAMES)]
    for cid, name in NEW.items():
        added[("ICON", cid)] = encode_frames(button_picture(name, stones, colours))
    return added


def made(copy: str) -> bool:
    """Whether COPY, the Loader's RESOURCE.GFF, holds the bigger menu's frame."""
    try:
        with open(copy, "rb") as f:
            return ("BMP ", OUR_FRAME) in gff.read_gff(f.read())
    except (OSError, gff.GffError, struct.error):
        return False


def rav_chunks(resource: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """chunks for Wake of the Ravager's RESOURCE.GFF (its copy: ravager.resources_fixed, after ravui)."""
    return chunks(resource, RAVAGER)
