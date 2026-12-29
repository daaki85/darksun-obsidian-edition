"""PAGE 1 to PAGE 4 and QUICK buttons in the save/load window (DSCLOG's PROBE_SAVE_PAGE, DSCLOG2's PAGE_KEY).

The game's save/load window (WIND 3009 in RESOURCE.GFF) shows ten saves. DSCLOG shows them on
five pages (the game's own SAVE01.SAV to SAVE10.SAV, then SAVB, SAVC and SAVD01.SAV to 10.SAV,
and SAVQ01.SAV to 10.SAV, the quick saves and autosaves: quicksave.py), for PgUp and PgDn or a
click on PAGE 1 to PAGE 4 or QUICK.
The buttons are the game's kind: a button (BUTN) placed in the window, under EXIT, and its four
pictures (ICON: as it is, the pointer over it, out of use, pressed) made from EXIT's, its letters
taken away and the page's put in, in the game's text font (FONT 100: the buttons' own carved
letters have no P, G or digits) and in EXIT's letters' colours. They go in the Loader's copy of
RESOURCE.GFF (icons.write_resources); the page shown is out of use (DSCLOG).

Wake of the Ravager's window is the same (WIND 18500, its EXIT button 18302 and picture 18109, drawn
alike pixel for pixel in its own colours, and in its packed form: art.decode_packed): RAVAGER, its own
ids, the same buttons in the Loader's copy of its RESOURCE.GFF (ravager.resources_fixed, after
ravui, so they are made from the EXIT the copy shows: Shattered Lands' once ravui has put it in);
DSCLOG2's PAGE_KEY takes their clicks.
"""

import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

from . import gff, owncolors
from .art import FONT_INK, FONT_SHADOW, Font, decode_frame, decode_packed, packed_frames

SKIP = "save_pages"  # (the sequel's: ravager.resources_fixed's name for it, a SKIP's to leave it out)
TEXTS = ("PAGE 1", "PAGE 2", "PAGE 3", "PAGE 4", "QUICK")
PAGE_Y = (70, 90, 110, 130, 150)  # under EXIT (y 50), 20 apart as LOAD/SAVE (30) and EXIT are
BUTTON_X = 231
FONT_ID = 100
WIND_COUNT = 243  # the window's word: how many items it has
ITEMS_AT = 0x105  # the window's first item
ITEM_SIZE = 30  # an item, from 105h: room for its chunk's address (the game's), its type, id, x,
                # y, then nothing
TEXT_TOP = 2  # the font's top row (its letters a row lower, as EXIT's: rows 3 to 10)
# each picture's stone inside the frame (rows, columns: first and last) and how far its letters are
# moved down (pressed: up a row, as EXIT's) ...
FRAMES = (((2, 12), (2, 41), 0), ((2, 12), (2, 41), 0), ((2, 12), (2, 41), 0), ((2, 11), (2, 40), -1))
# ... and where on EXIT's picture its colours are read (row, column: the stone, a letter's ink and its
# shadow): Shattered Lands' 24, 28, 20 as it is; 27, 31, 24 under the pointer; 24, 27, 22 out of use;
# 24, 28, 20 pressed; the sequel's EXIT is the same drawing
SAMPLES = (((2, 2), (4, 7), (3, 13)), ((2, 2), (3, 7), (3, 13)), ((2, 2), (4, 7), (3, 13)),
           ((2, 2), (3, 7), (2, 13)))

Rows = List[List[Optional[int]]]


class Look(NamedTuple):
    """A game's save/load window: its id, EXIT's button and picture, the page buttons' ids (their
    pictures the same numbers)."""
    window: int
    exit_button: int
    exit_icon: int
    pages: Tuple[int, ...]


SHATTERED = Look(3009, 0x80A, 0x80A, (0x815, 0x816, 0x817, 0x818, 0x819))
RAVAGER = Look(18500, 18302, 18109, (0x478A, 0x478B, 0x478C, 0x478D, 0x478E))  # (past its rows, 4780h-4789h:
                                                                               # DSCLOG2's PAGE1_ID on)
WINDOW, EXIT = SHATTERED.window, SHATTERED.exit_button
PAGES = tuple(zip(SHATTERED.pages, TEXTS, PAGE_Y))  # (id, text, y)


def encode_frames(frames: List[Rows]) -> bytes:
    """A picture chunk of several frames, as the game's own: its size, how many, each one's
    offset, then each (as icons.encode)."""
    from .icons import encode
    bodies = [encode(rows)[10:] for rows in frames]  # (each without the one-frame head)
    head = 4 + 2 + 4 * len(bodies)
    offsets, at = [], head
    for body in bodies:
        offsets.append(at)
        at += len(body)
    return struct.pack(f"<IH{len(bodies)}I", at, len(bodies), *offsets) + b"".join(bodies)


def _reader(icon: bytes) -> Tuple[Callable, Callable]:
    """How ICON's frames are read and how the new ones are written: the packed form (the sequel's own
    buttons) or run-length (Shattered Lands', and ravui's in the sequel)."""
    try:
        decode_packed(icon, 0)
    except ValueError:
        def decode(chunk: bytes, frame: int):
            width, height, rows = decode_frame(chunk, frame)
            return width, height, owncolors.restored(rows)
        return decode, encode_frames
    return decode_packed, packed_frames


def button_pictures(exit_icon: bytes, font: Font, text: str) -> List[Rows]:
    """EXIT's four pictures with TEXT for its letters, in EXIT's own colours (SAMPLES)."""
    decode, _ = _reader(exit_icon)
    count = struct.unpack_from("<H", exit_icon, 4)[0]
    width = sum(font.glyph(ch)[0] for ch in text)
    out = []
    for f in range(min(count, len(FRAMES))):
        _, _, rows = decode(exit_icon, f)
        rows = [list(r) for r in rows]
        stone, ink, shadow = (rows[y][x] for y, x in SAMPLES[f])
        (top, bottom), (left, right), push = FRAMES[f]
        for y in range(top, bottom + 1):
            for x in range(left, right + 1):
                rows[y][x] = stone
        x0 = left + (right - left + 1 - width) // 2
        colours = {FONT_INK: ink, FONT_SHADOW: shadow}
        for ch in text:
            gw, data = font.glyph(ch)
            for gy in range(font.height):
                y = TEXT_TOP + push + gy
                for gx in range(gw):
                    c = colours.get(data[gy * gw + gx])
                    if c is not None and top <= y <= bottom and left <= x0 + gx <= right:
                        rows[y][x0 + gx] = c
            x0 += gw
        out.append(rows)
    return out


def _button(exit_button: bytes, new_id: int, look: Look = SHATTERED) -> bytes:
    """EXIT's button chunk for button NEW_ID (its id, and its picture's, changed)."""
    out = exit_button.replace(struct.pack("<I", look.exit_button), struct.pack("<I", new_id))
    return out.replace(struct.pack("<I", look.exit_icon), struct.pack("<I", new_id))


def window_with_buttons(window: bytes, look: Look = SHATTERED) -> bytes:
    """The window with the page buttons put in after its items: each one its items lack (a window an
    older Loader gave four, without QUICK: QUICK alone, #1133; unchanged with all of them there)."""
    count = struct.unpack_from("<H", window, WIND_COUNT)[0]
    there = set()
    for k in range(count):
        item = window[ITEMS_AT + k * ITEM_SIZE:ITEMS_AT + (k + 1) * ITEM_SIZE]
        if len(item) == ITEM_SIZE and item[4:8] == b"BUTN":
            there.add(struct.unpack_from("<I", item, 8)[0])
    missing = [(cid, y) for cid, y in zip(look.pages, PAGE_Y) if cid not in there]
    if not missing:
        return window
    items = b"".join(bytes(4) + b"BUTN" + struct.pack("<IHH", cid, BUTTON_X, y) + bytes(ITEM_SIZE - 16)
                     for cid, y in missing)
    out = bytearray(window + items)
    struct.pack_into("<I", out, 4, len(out))
    struct.pack_into("<H", out, WIND_COUNT, count + len(missing))
    return bytes(out)


def chunks(resource: gff.Chunks, look: Look = SHATTERED) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of RESOURCE.GFF: the window with the buttons, and theirs (LOOK: whose
    game: SHATTERED, RAVAGER)."""
    font = Font(resource[("FONT", FONT_ID)])
    exit_icon, exit_button = resource[("ICON", look.exit_icon)], resource[("BUTN", look.exit_button)]
    _, encode = _reader(exit_icon)
    added = {("WIND", look.window): window_with_buttons(resource[("WIND", look.window)], look)}
    for cid, text in zip(look.pages, TEXTS):
        added[("ICON", cid)] = encode(button_pictures(exit_icon, font, text))
        added[("BUTN", cid)] = _button(exit_button, cid, look)
    return added


def rav_chunks(resource: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """chunks for Wake of the Ravager's RESOURCE.GFF (its copy: ravager.resources_fixed)."""
    return chunks(resource, RAVAGER)
