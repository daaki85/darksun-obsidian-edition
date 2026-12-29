"""Small things on the floor taken by their rings: a click (or the look) on the ground inside the ring Alt draws round a
body, bones, a bag or an item, or between its picture's dots, is one on that thing.

The game's finder of what is under the pointer (hover.py) takes a thing only where its picture has a dot: scattered
bones and thin bracelets took many tries. The helper still asks that finder first, and only where it finds nothing
goes through the list this writes (HIT_NEAR, dos/shared_routines.inc, right after the names' CLICK byte): what the
game finds today it still finds, and a click clear of every ring still walks. Only with the walk arrow or the look:
with the sword up, or a thing on the pointer to put down, the game goes by its own finder. The list: for each
of the small things nearest the pointer, its number, its picture's left on the map (the helper passes over a thing
no longer drawn there), its ring's middle, and its picture's box from that. Doors and people aren't in it, nor what
is scenery to a click (usable.item_kind); in a fight it is empty. AT, where the list is, is right after the labels'
CLICK byte in Shattered Lands' helper and in the bytes past RING_TAB's things in Wake of the Ravager's
(ravlog._click_near_at).

With a thing on the pointer the game's finder takes the first figure whose whole box is under it, clear corners and all:
the party gathered at a door hid it from its key (Oberhan's east door took it only high up, over their boxes). So the
list then holds the doors and what the scripts use the held thing on (takes_held), of any size, by number alone (FAR: no
click is near them). A plain chest isn't one: a thing put on it takes its place and lifts it. Where the finder, asked
again for a picture's dot, answers with one of the list, that takes the thing (HIT_HELD, the helper's). Everything else,
a party member too, is found as the game finds it. (covered.py does the same for small things, by a label over them.)"""

import struct
from typing import List, Optional, Set, Tuple

from . import covered, hover, labels, targeting, usable

AT = labels.CLICK + 1  # (from the labels' slots)
MOST, ENTRY = 16, "<HhhhbbBB"  # (CLICK_NEAR_MOST, CLICK_NEAR_SIZE)
SIZE = 2 + MOST * struct.calcsize(ENTRY)
KINDS = (usable.BODY, usable.CONTAINER, usable.ITEM, usable.USED)
HELD = 3  # the pointer's mode with a thing on it
FAR = -0x4000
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


def held_entry(mark: usable.Mark) -> Entry:
    return mark.thing, 0, FAR, FAR, 0, 0, 0, 0


def takes_held(gd, mark: usable.Mark, used_on: Set[int]) -> bool:
    """A thing on the pointer may be meant for MARK: a door, or what the scripts use that thing on, USED_ON's ids."""
    if mark.kind == usable.DOOR:
        return True
    obj, = struct.unpack("<h", gd.guest.read(gd.ds * 16 + targeting.MAP_THINGS + mark.thing * targeting.MAP_THING_SIZE
                                             + usable.MAP_OBJECT, 2))
    return -abs(obj) in used_on


def packed(entries: List[Entry]) -> bytes:
    return struct.pack("<H", len(entries)) + b"".join(struct.pack(ENTRY, *e) for e in entries)


class ClickNear:
    def __init__(self):
        self._next = 0.0
        self._count: Optional[int] = None
        self._entries: List[Tuple[int, int, Entry]] = []  # (each with where the thing is)
        self._held = False
        self._written: Optional[bytes] = None

    def look(self, gd, now: float, held: bool = False) -> List[Tuple[int, int, Entry]]:
        """The small things on the whole map (HELD: what a thing on the pointer goes to), each with its place: every AGAIN
        seconds, or once the game's draw list has more or fewer or HELD changes."""
        guest, ds = gd.guest, gd.ds * 16
        count, = struct.unpack("<H", guest.read(ds + usable.DRAW_COUNT, 2))
        if now >= self._next or count != self._count or held != self._held:
            out = []
            ident = covered.held_id(gd) if held else None
            used_on = usable.used_with(gd, ident) if ident is not None else set()
            for m in usable.marks(gd, None if held else small):
                if held and takes_held(gd, m, used_on):
                    out.append((m.x, m.y, held_entry(m)))
                elif not held and m.kind in KINDS:
                    rec = guest.read(ds + targeting.MAP_THINGS + m.thing * targeting.MAP_THING_SIZE,
                                     targeting.MAP_THING_SIZE)
                    if small(rec):
                        e = entry(m, rec)
                        out.append((e[2], e[3], e))
            self._entries, self._count, self._next, self._held = out, count, now + AGAIN, held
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
            held = guest.read(gd.ds * 16 + hover.MODE, 1)[0] == HELD  # (its low byte: HIT_HELD's 103h too)
            found = sorted(self.look(gd, now, held), key=lambda f: (abs(f[0] - across) + abs(f[1] - down), f[2][0]))
            near = sorted(e for _, _, e in found[:MOST])  # (in one order, so that a pointer moving among the same things has nothing written)
        else:
            self._count = None
        data = packed(near)
        if data != self._written:
            guest.write(at, bytes(2))  # (empty while it is written)
            guest.write(at + 2, data[2:])
            guest.write(at, data[:2])
            self._written = data
