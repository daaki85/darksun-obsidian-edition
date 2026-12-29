"""The ADD list with a card of the character chosen (the roster's window: VIEW CHARACTER, a right-click on a
free place, ADD), in both games.

The game's window (WIND 3024 in RESOURCE.GFF, the sequel's 18501) is a list of names and nothing else, so two
characters of one name can't be told apart. Its names are made narrower here and its buttons put in a row
under them, and the room gained is a card: the chosen character's inventory painting (inventoryart.py), race
and sex, classes and levels, scores, hit points and PSP. The helpers draw what is on the card
(LIST_CARD in dos/shared_routines.inc); this makes, for the Loader's copy of RESOURCE.GFF:

- the window with the buttons moved, without the strip at the foot that said the chosen name again;
- its ten rows as buttons of their own (ROWS), with a narrower picture: the game's row buttons are the save
  window's too. The helper gives them the game's numbers back once the window is made, so the game's code finds
  them, and takes a window without them for the game's own (no card then);
- the window's background with the card's empty panels on it, and the card's part of it alone, to be put back
  before another character is drawn (BMP WINDOW_PICTURE and CARD_PICTURE: numbers no painting has, as no
  character has seven classes).

The painting's panel is the inventory's parchment, which the paintings are drawn to stand on (they are clear
round the figure), and the other two are the VIEW CHARACTER window's own stone.
"""

import struct
from typing import Dict, List, NamedTuple, Optional, Tuple

from . import gff, owncolors
from .art import FIGURE_FIRST, decode_frame, decode_packed, palette_colours
from .icons import _pack
from .inventoryart import FIGURES

SKIP = "add_list_card"
ROWS = 0x5A00  # the rows' buttons, ten; their picture too
ROW_COUNT = 10
WINDOW_PICTURE = 0x60FF
CARD_PICTURE = 0x60FE
WIND_COUNT, ITEMS_AT, ITEM_SIZE = 243, 0x105, 30  # (savepages.py's)
WINDOW_Y = 10  # where the window is on the screen

# On the screen (x, y, width, height)
INSIDE = (45, 37, 240, 139)  # the list, its strip and the buttons' side: made plain stone
PLAIN = (230, 79, 50, 22)  # ... from this piece of it
ROW_WIDTH = 86
PAINTING = (136, 40, 82, 110)
WHO = (220, 40, 64, 38)
SCORES = (220, 79, 64, 71)
CARD = (136, 40, 148, 110)  # the three

HEIGHT = 180  # the background's, past which the game's is clear

Rows = List[List[Optional[int]]]


class Look(NamedTuple):
    """A game's window: its number, its background's, and its items' (the first row, its picture, the strip)."""
    window: int
    background: int
    first_row: int
    strip: int
    moved: Dict[int, Tuple[int, int]]


def _moved(add: int, leave: int, delete: int) -> Dict[int, Tuple[int, int]]:
    return {add: (45, 147), 10314: (98, 149), 10315: (116, 145), leave: (136, 147), delete: (219, 147)}


SHATTERED = Look(3024, 3009, 0x80B, 4004, _moved(2057, 2058, 2097))
RAVAGER = Look(18501, 10005, 0x4780, 18401, _moved(18301, 18302, 18303))
ROW_PICTURE = 18100
VIEW_PICTURE = 11000
PARCHMENT = 13005  # the inventory's, under its painting: one in each game, in its own colours
PAPER = {192, 193, 194, 204}  # the plain of the sequel's, in the box its own paintings have round the figure
PALETTE = 1000


def _decode(chunk: bytes, index: int = 0) -> Rows:
    """A frame in whichever of the games' three forms it is."""
    from .wotrart import decode_plnr
    for read in (decode_plnr, lambda c, k: decode_packed(c, k)[2]):
        try:
            return [[c or None for c in row] for row in owncolors.restored(read(chunk, index))]
        except (ValueError, IndexError, struct.error):
            pass
    return owncolors.restored(decode_frame(chunk, index)[2])


def _frame(rows: Rows) -> bytes:
    """One frame, run-length, of any width: runs of 128 pixels at most, one past column 255 marked so."""
    body = bytearray(struct.pack("<HH", len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        runs, x = [], 0
        while x < len(row):
            if row[x] is None:
                x += 1
                continue
            start = x
            while x < len(row) and row[x] is not None and x - start < 128 and (x == start or x != 256):
                x += 1
            runs.append((start, row[start:x]))
        if runs:
            body.append(y)
        for k, (start, pixels) in enumerate(runs):
            data = _pack(pixels)
            body += bytes([start & 0xFF, (0x80 if k == len(runs) - 1 else 0) | start >> 8, len(pixels), len(data)]) + data
    return bytes(body + b"\xff")


def _picture(frames: List[Rows]) -> bytes:
    data = [_frame(f) for f in frames]
    at, offsets = 6 + 4 * len(data), []
    for d in data:
        offsets.append(at)
        at += len(d)
    return struct.pack(f"<IH{len(data)}I", at, len(data), *offsets) + b"".join(data)


def _nearest(colours, rgb) -> int:
    return min(range(1, 255), key=lambda i: sum((a - b) ** 2 for a, b in zip(colours[i], rgb)))


def _slab(out: Rows, stone: Rows, box, at: Tuple[int, int], dark: int, light: int
          ) -> None:
    """A sunk panel at BOX (on the screen) of STONE's from AT on."""
    x0, y0, w, h = box
    for j in range(h):
        for i in range(w):
            c = stone[at[1] + j][at[0] + i]
            if i == 0 or j == 0:
                c = dark
            if i == w - 1 or j == h - 1:
                c = light
            out[y0 - WINDOW_Y + j][x0 + i] = c


def _parchment(out: Rows, sheet: Rows, box) -> None:
    """The inventory's parchment at BOX (on the screen), its torn edges whole: what is too much of it is left out
    of its plain middle."""
    x0, y0, w, h = box
    spare_x, spare_y = len(sheet[0]) - w, len(sheet) - h
    for j in range(h):
        row = sheet[j if j < h // 2 else j + spare_y]
        for i in range(w):
            c = row[i if i < w // 2 else i + spare_x]
            if c is not None:
                out[y0 - WINDOW_Y + j][x0 + i] = c


def background(resource: gff.Chunks, look: Look) -> Rows:
    """The window's background with the card's empty panels."""
    out = [list(r) for r in _decode(resource[("BMP ", look.background)])]
    stone = _decode(resource[("BMP ", VIEW_PICTURE)])
    px, py, pw, ph = PLAIN
    plain = [out[py - WINDOW_Y + j][px:px + pw] for j in range(ph)]
    x0, y0, w, h = INSIDE
    for j in range(h):
        for i in range(w):
            a, b = i % (2 * pw), j % (2 * ph)
            out[y0 - WINDOW_Y + j][x0 + i] = plain[min(b, 2 * ph - 1 - b)][min(a, 2 * pw - 1 - a)]
    colours = palette_colours(resource[("PAL ", PALETTE)])
    dark, light = _nearest(colours, (24, 24, 41)), _nearest(colours, (125, 125, 150))
    _parchment(out, _decode(resource[("BMP ", PARCHMENT)]), PAINTING)
    _slab(out, stone, WHO, (205, 44), dark, light)
    _slab(out, stone, SCORES, (66, 62), dark, light)
    return out[:HEIGHT]


def row_pictures(icon: bytes) -> bytes:
    """The rows' picture ROW_WIDTH wide: its middle taken out, its two ends kept."""
    count, = struct.unpack_from("<H", icon, 4)
    return _picture([[r[:ROW_WIDTH - 6] + r[-6:] for r in _decode(icon, k)] for k in range(count)])


def _row_button(button: bytes, row: int) -> bytes:
    out = bytearray(button)
    struct.pack_into("<I", out, 8, ROWS + row)
    if struct.unpack_from("<I", out, 100)[0] != ROW_PICTURE:
        raise ValueError("not the list's button")
    struct.pack_into("<H", out, 40, ROW_WIDTH - 2)
    struct.pack_into("<I", out, 100, ROWS)
    return bytes(out)


def window(wind: bytes, look: Look) -> bytes:
    """The window with its rows the narrower ones, its buttons moved and its strip gone."""
    count, = struct.unpack_from("<H", wind, WIND_COUNT)
    items = []
    for k in range(count):
        item = bytearray(wind[ITEMS_AT + k * ITEM_SIZE:ITEMS_AT + (k + 1) * ITEM_SIZE])
        number, = struct.unpack_from("<I", item, 8)
        if number == look.strip and item[4:8] == b"EBOX":
            continue
        if look.first_row <= number < look.first_row + ROW_COUNT:
            struct.pack_into("<I", item, 8, ROWS + number - look.first_row)
        elif number in look.moved:
            struct.pack_into("<HH", item, 12, *look.moved[number])
        items.append(bytes(item))
    if len(items) != count - 1:
        raise ValueError("not the ADD list's window")
    out = bytearray(wind[:ITEMS_AT] + b"".join(items) + wind[ITEMS_AT + count * ITEM_SIZE:])
    struct.pack_into("<I", out, 4, len(out))
    struct.pack_into("<H", out, WIND_COUNT, len(items))
    return bytes(out)


def chunks(resource: gff.Chunks, look: Look = SHATTERED) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of RESOURCE.GFF: the window, its rows and the two pictures."""
    whole = background(resource, look)
    x, y, w, h = CARD
    card = [r[x:x + w] for r in whole[y - WINDOW_Y:y - WINDOW_Y + h]]
    out = {("WIND", look.window): window(resource[("WIND", look.window)], look),
           ("ICON", ROWS): row_pictures(resource[("ICON", ROW_PICTURE)]),
           ("BMP ", WINDOW_PICTURE): _picture([whole]), ("BMP ", CARD_PICTURE): _picture([card])}
    for k in range(ROW_COUNT):
        out[("BUTN", ROWS + k)] = _row_button(resource[("BUTN", look.first_row + k)], k)
    return out


def cut_out(rows: Rows) -> Rows:
    """ROWS without the paper round the figure: PAPER's colours joined to the picture's edges made clear."""
    rows = [list(r) for r in rows]
    w, h = len(rows[0]), len(rows)
    todo = [(x, y) for y in range(h) for x in range(w) if x in (0, w - 1) or y in (0, h - 1)]
    seen = set(todo)
    while todo:
        x, y = todo.pop()
        if rows[y][x] is not None and rows[y][x] not in PAPER:
            continue
        rows[y][x] = None
        for at in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= at[0] < w and 0 <= at[1] < h and at not in seen:
                seen.add(at)
                todo.append(at)
    return rows


def rav_chunks(resource: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """chunks for Wake of the Ravager's RESOURCE.GFF (its copy: ravager.resources_fixed), and the game's own
    paintings cut out. Most have a box of the parchment painted in, which would cover the smaller card's torn edges;
    on the inventory's sheet they look the same without it."""
    out = chunks(resource, RAVAGER)
    for number in range(FIGURE_FIRST, FIGURE_FIRST + len(FIGURES)):
        if ("BMP ", number) in resource:
            out[("BMP ", number)] = _picture([cut_out(_decode(resource[("BMP ", number)]))])
    return out
