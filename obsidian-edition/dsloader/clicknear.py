"""Small things on the floor taken by their rings: a click (or the look) on the ground inside the ring Alt draws round a
body, bones, a bag or an item, or between its picture's dots, is one on that thing.

The game's finder of what is under the pointer (hover.py) takes a thing only where its picture has a dot: scattered
bones and thin bracelets took many tries. The helper still asks that finder first, and only where it finds nothing
goes through the list this writes (HIT_NEAR, dos/shared_routines.inc, right after the names' CLICK byte): what the
game finds today it still finds, and a click clear of every ring still walks. Only with the walk arrow or the look:
with the sword up, or a thing on the pointer to put down, the game goes by its own finder alone. The list: for each
of the small things nearest the pointer, its number, its picture's left on the map (the helper passes over a thing
no longer drawn there), its ring's middle, and its picture's box from that. Doors and people aren't in it, nor what
is scenery to a click (usable.item_kind); in a fight it is empty. AT, where the list is, is right after the labels'
CLICK byte in Shattered Lands' helper and in the bytes past RING_TAB's things in Wake of the Ravager's
(ravlog._click_near_at)."""

import struct
from typing import List, Optional, Tuple

from . import hover, labels, targeting, usable

AT = labels.CLICK + 1  # (from the labels' slots)
MOST, ENTRY = 16, "<HhhhbbBB"  # (CLICK_NEAR_MOST, CLICK_NEAR_SIZE)
SIZE = 2 + MOST * struct.calcsize(ENTRY)
KINDS = (usable.BODY, usable.CONTAINER, usable.ITEM, usable.USED)
WIDE_MOST, HIGH_MOST = 48, 32  # the largest picture that is small
LIFT = 4  # (a ring round a lying thing's picture: its middle this far above the foot, RING_MIDDLE)
AGAIN = 0.5  # seconds between looks at the whole map, unless what it draws has changed

Entry = Tuple[int, int, int, int, int, int, int, int]


def small(record: bytes) -> bool:
    """A map thing whose picture is on the map and small."""
    b = hover.box(record, (0, 0))
    return b is not None and 0 < b[2] - b[0] <= WIDE_MOST and 0 < b[3] - b[1] <= HIGH_MOST


def entry(mark: usable.Mark, record: bytes) -> Entry:
    """MARK's place in the list: its ring where Alt draws it (RINGS: round a lying thing's picture, else at its point)."""
    left, top, right, bottom = hover.box(record, (0, 0))
    wide, high = right - left, bottom - top
    x, y = (left + wide // 2, bottom - LIFT) if mark.aside else (mark.x, mark.y)
    return mark.thing, struct.unpack_from("<h", record, hover.MAP_LEFT)[0], x, y, left - x, top - y, wide, high


def packed(entries: List[Entry]) -> bytes:
    return struct.pack("<H", len(entries)) + b"".join(struct.pack(ENTRY, *e) for e in entries)


class ClickNear:
    def __init__(self):
        self._next = 0.0
        self._count: Optional[int] = None
        self._entries: List[Entry] = []
        self._written: Optional[bytes] = None

    def look(self, gd, now: float) -> List[Entry]:
        """The small things on the whole map: every AGAIN seconds, or once the game's draw list has more or fewer."""
        guest, ds = gd.guest, gd.ds * 16
        count, = struct.unpack("<H", guest.read(ds + usable.DRAW_COUNT, 2))
        if now >= self._next or count != self._count:
            out = []
            for m in usable.marks(gd, small):
                if m.kind in KINDS:
                    rec = guest.read(ds + targeting.MAP_THINGS + m.thing * targeting.MAP_THING_SIZE,
                                     targeting.MAP_THING_SIZE)
                    if small(rec):
                        out.append(entry(m, rec))
            self._entries, self._count, self._next = out, count, now + AGAIN
        return self._entries

    def update(self, gd, at: Optional[int], now: float) -> None:
        """The list at AT written, when it isn't as last written: the things nearest the pointer, MOST of them."""
        if at is None:
            return
        guest, near = gd.guest, []
        if not gd.in_combat():
            camera, view = usable._camera(gd), usable.seen_view(guest)
            across, down = usable.hand(gd, view)
            across, down = camera[0] + across, camera[1] + down
            near = sorted(self.look(gd, now), key=lambda e: (abs(e[2] - across) + abs(e[3] - down), e[0]))[:MOST]
            near.sort()  # (in one order, so that a pointer moving among the same things has nothing written)
        else:
            self._count = None
        data = packed(near)
        if data != self._written:
            guest.write(at, bytes(2))  # (empty while it is written)
            guest.write(at + 2, data[2:])
            guest.write(at, data[:2])
            self._written = data
