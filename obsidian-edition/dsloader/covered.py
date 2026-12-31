"""A held thing used on what stands behind somebody: with the terror blossom extract on the pointer, a click on
Balkazar's mixing bowl gave it to the member in front of the bowl (GETS ITEM), and the leader has to stand by the
bowl to reach it, so a tall one always covered it.

The games' finder gives the figure drawn last under the pointer. While a thing is held on the map, out of a fight,
and one of the game's use-with triggers (usable.py's table) pairs it with a small item in view, a label with nothing
in it goes over that item's picture, in one of labels.py's slots: nothing to see, but a click there is a click on the
item (DSCLOG's NAME_HIT, the way a click on a name Alt shows is). The rest of whoever stands in front still takes the
thing, and nothing shows which of the things in view it works on.

Only an item whose picture is at most MOST wide and high: more than that of a door or a statue shows beside a figure,
and a label is 11 rows high. Not while Alt is held: its names do the same.
"""

import struct
from typing import List, NamedTuple, Optional, Tuple

from . import game, hover, labels, targeting, usable

HELD, HELD_THING = 0x17A0, 0x179E  # DS: the pointer's item (-1: none); the thing it is, whose item it holds
MOST = 32
LEAST = 3  # pixels each side of its feet a picture must reach for a label, centred there, to be worth it
AGAIN = 0.2  # seconds between looks while a thing is held and the view stands still


class Cover(NamedTuple):
    thing: int
    width: int
    height: int
    up: int  # rows from its feet to the label's bottom


def held_item(gd) -> Optional[int]:
    """The number of the item on the pointer in the game's items, or None (HELD says only whether there is one)."""
    guest, ds = gd.guest, gd.ds * 16
    if struct.unpack("<h", guest.read(ds + HELD, 2))[0] < 0:
        return None
    return _item_of(gd, struct.unpack("<H", guest.read(ds + HELD_THING, 2))[0])


def held_id(gd) -> Optional[int]:
    """The id (its record's first word, as the triggers have it) of the item on the pointer, or None."""
    guest, index = gd.guest, held_item(gd)
    if index is None:
        return None
    return struct.unpack("<h", guest.read(game.far_pointer(guest, gd.ds, game.ITEMS_PTR) + index * game.ITEM_SIZE, 2))[0]


def _item_of(gd, thing: int) -> Optional[int]:
    """The item map thing THING is, by its place in the game's items; None: a creature, or nothing."""
    if thing == hover.NONE:
        return None
    kind, index = struct.unpack("<Bh", gd.guest.read(
        (gd.load_seg + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF + thing * 3, 3))
    return index if kind == game.THING_ITEM and 0 <= index < game.NO_ITEM else None


def cover(record: bytes, thing: int, camera: Tuple[int, int]) -> Optional[Cover]:
    """The label over THING's picture (RECORD), or None: too large, not over its feet, or where a label can't go."""
    box = hover.box(record, camera)
    if box is None:
        return None
    left, top, right, bottom = box
    x, y = (at - corner for at, corner in zip(struct.unpack_from("<hh", record, targeting.MAP_FEET), camera))
    half = min(x - left, right - x)
    if right - left > MOST or bottom - top > MOST or half < LEAST:
        return None
    height = min(min(bottom, y) - top, labels.HEIGHT_MOST)
    if height < LEAST:
        return None
    first = top + (min(bottom, y) - top - height) // 2
    up = y - first - height
    # (DSCLOG moves a label that would leave the screen or go above labels.TOP: then it wouldn't be over the thing)
    if labels.place((x, y), (2 * half, height), up) != (x - half, first):
        return None
    return Cover(thing, 2 * half, height, up)


class Covered:
    def __init__(self):
        self._seen: Optional[tuple] = None  # (the held item's id, the camera) of the last look
        self._at = 0.0

    def update(self, gd, tsr_hdr: Optional[int], names: labels.Labels, now: float, alt: bool) -> None:
        """Every pass: the labels put over what the held thing works on, or taken off. ALT: its names are up."""
        if tsr_hdr is None:
            return
        held = None if alt or gd.in_combat() or not hover.look(gd).on_map else held_id(gd)
        if held is None:
            if self._seen is not None:
                self._seen = None
                names.covers(gd.guest, tsr_hdr, [], now)
            return
        camera = struct.unpack("<hh", gd.guest.read(gd.ds * 16 + targeting.CAMERA, 4))
        if self._seen == (held, camera) and 0 <= now - self._at < AGAIN:
            return
        self._seen, self._at = (held, camera), now
        names.covers(gd.guest, tsr_hdr, self.found(gd, held, camera), now)

    @staticmethod
    def found(gd, held: int, camera: Tuple[int, int]) -> List[Cover]:
        others = usable.used_with(gd, held)
        out: List[Cover] = []
        if not others:
            return out
        guest, items = gd.guest, game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
        for thing in dict.fromkeys(t for t, _, _ in usable.draw_list(gd)):
            index = _item_of(gd, thing)
            if index is None or struct.unpack("<h", guest.read(items + index * game.ITEM_SIZE, 2))[0] not in others:
                continue
            made = cover(guest.read(gd.ds * 16 + targeting.MAP_THINGS + thing * targeting.MAP_THING_SIZE,
                                    targeting.MAP_THING_SIZE), thing, camera)
            if made:
                out.append(made)
        return out[:labels.SLOTS]
