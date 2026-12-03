"""The inventory light square and the worn positions that illuminate a carrier."""

from collections import Counter
import struct

from . import art, game, icons, lightart, sequelicons
from .weaponpages import ITEM_AT, ITEM_SIZE, WIND_COUNT

WINDOW = 13500
WAIST_FORM = 11221
FORM = 11216 + game.LIGHT_SLOT  # 11271, the first free APFM above the pack in both stock files.
POSITION = (57, 141)

# Destination first, then the positions supported for items worn in older saves.
SLOTS = {
    lightart.TORCH: tuple(game.WEAPON_HANDS),
    lightart.LANTERN: (game.LIGHT_SLOT, game.EQUIP_SLOTS.index("waist")),
    lightart.COIN: (game.EQUIP_SLOTS.index("neck"),),
}


def chunks(resource):
    """Add the light hit area to the existing window, preserving all stock controls."""
    window = resource.get(("WIND", WINDOW))
    if window is None:
        return {}
    count, = struct.unpack_from("<H", window, WIND_COUNT)
    end = ITEM_AT + count * ITEM_SIZE
    if end > len(window):
        raise ValueError("truncated inventory window")
    for at in range(ITEM_AT, end, ITEM_SIZE):
        if window[at + 4:at + 8] == b"APFM" and struct.unpack_from("<I", window, at + 8)[0] == FORM:
            return {}
    if ("APFM", FORM) in resource:
        raise ValueError("inventory light form ID is occupied")
    form = bytearray(resource["APFM", WAIST_FORM])
    struct.pack_into("<I", form, 8, FORM)
    record = bytearray(ITEM_SIZE)
    struct.pack_into("<4sIHH", record, 4, b"APFM", FORM, *POSITION)
    out = bytearray(window[:end] + record + window[end:])
    struct.pack_into("<I", out, 4, len(out))
    struct.pack_into("<H", out, WIND_COUNT, count + 1)
    background = resource["BMP ", 13001]
    squares = resource["BMP ", 13007]
    square = sequelicons.decode(squares, 2)  # The stock empty pack recess.
    hand = sequelicons.decode(squares, 12)
    # Borrow the silhouette colour from an empty worn square in this palette.
    inks = Counter(colour for a, b in zip(hand[3:15], square[3:15])
                   for colour, plain in zip(a[3:15], b[3:15]) if colour is not None and colour != plain)
    if not inks:
        raise ValueError("empty worn square has no silhouette colour")
    ink = inks.most_common(1)[0][0]
    for dy, line in enumerate(lightart.drawing(lightart.LANTERN)):
        for dx, colour in enumerate(line):
            if colour is not None:
                square[3 + dy][4 + dx] = ink
    x, y = POSITION
    offset, = struct.unpack_from("<I", background, 6)
    if background[offset + 4:offset + 9] == b"\xffPLNR":
        rows = sequelicons.decode(background)
        for dy, line in enumerate(square):
            for dx, colour in enumerate(line):
                if colour is not None:
                    rows[y + dy][x + dx] = colour
        picture = art.plnr_frames([rows])
    else:
        # Append the square's spans to the single-frame SL picture. Preserve
        # the stock encoding of its 320-wide rows (including their right edge).
        spans = bytearray(icons.encode(square)[14:-1])
        at = 0
        while at < len(spans):
            spans[at] += y
            at += 1
            while True:
                spans[at] += x
                flags, size = spans[at + 1], spans[at + 3]
                at += 4 + size
                if flags & 0x80:
                    break
        picture = bytearray(background[:-1] + spans + b"\xff")
        struct.pack_into("<I", picture, 0, len(picture))
        picture = bytes(picture)
    # Frame 23 is selected by the native repaint when an item leaves square 59.
    frames, = struct.unpack_from("<H", squares, 4)
    if frames != 23:
        raise ValueError("unexpected inventory square frame count")
    offsets = struct.unpack_from("<23I", squares, 6)
    start = offsets[0]
    if start != 98 or any(not start <= off < len(squares) for off in offsets):
        raise ValueError("invalid inventory square frame directory")
    frame = (art.plnr_frame(square) if squares[start + 4:start + 9] == b"\xffPLNR"
             else icons.encode(square)[10:])
    table = struct.pack("<IH24I", len(squares) + 4 + len(frame), 24,
                        *(off + 4 for off in offsets), len(squares) + 4)
    return {("BMP ", 13007): table + squares[start:] + frame, ("WIND", WINDOW): bytes(out), ("APFM", FORM): bytes(form), ("BMP ", 13001): picture}
