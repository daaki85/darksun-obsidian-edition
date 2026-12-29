"""Small things on the floor taken by their rings (clicknear.py): which are listed, and where the list goes."""

import struct
import unittest
from unittest import mock

from dsloader import clicknear, game, hover, labels, targeting, usable
from test_usable import BODY, CHEST, DOOR, DS, FOUNTAIN, HAY, KURZAK, POT, SLOTS_OFF, TAIL, world

LIST = TAIL * 16 + SLOTS_OFF + clicknear.AT


class ClickNearTests(unittest.TestCase):
    def setUp(self):
        self.near = clicknear.ClickNear()

    def game(self, sizes=((BODY, 40, 20), (POT, 10, 9), (CHEST, 24, 18), (HAY, 60, 40), (DOOR, 20, 30), (KURZAK, 20, 30),
                          (FOUNTAIN, 30, 30)), fight=False):
        """test_usable's map, its things' pictures loaded: {thing: width, height}, each hung from its point."""
        gd = world(fight)
        for thing, w, h in sizes:
            at = DS * 16 + targeting.MAP_THINGS + thing * targeting.MAP_THING_SIZE
            x, y = struct.unpack("<hh", gd.guest.read(at + targeting.MAP_FEET, 4))
            rec = bytearray(gd.guest.read(at, targeting.MAP_THING_SIZE))
            rec[hover.MAP_FLAGS] = hover.MAP_SHOWN
            struct.pack_into("<hh", rec, hover.MAP_LEFT, x, y)
            struct.pack_into("<HBBB", rec, hover.MAP_PICTURE, 3, 0, 0, w)
            rec[hover.MAP_RISE], rec[hover.MAP_WIDTH], rec[hover.MAP_HEIGHT] = 0, w, h
            gd.guest.mem[at:at + len(rec)] = rec
        gd.guest.write(LIST, bytes(clicknear.SIZE))
        return gd

    def listed(self, gd):
        raw = gd.guest.read(LIST, clicknear.SIZE)
        entries = [struct.unpack_from(clicknear.ENTRY, raw, 2 + n * struct.calcsize(clicknear.ENTRY))
                   for n in range(struct.unpack_from("<H", raw)[0])]
        return {thing: tuple(rest) for thing, *rest in entries}

    def test_the_small_things_in_view(self):
        """A body, a pot and a chest; not a haystack (large), a door, a person, nor a thing with no picture loaded."""
        gd = self.game()
        self.near.update(gd, LIST, 10.0)
        found = self.listed(gd)
        self.assertEqual(set(found), {BODY, POT, CHEST, FOUNTAIN})
        self.assertEqual(found[BODY], (1220, 1240, 576, -20, -16, 40, 20))  # (its ring at its picture's foot, as Alt's)

    def test_a_fight_empties_it(self):
        gd = self.game()
        self.near.update(gd, LIST, 10.0)
        struct.pack_into("<H", gd.guest.mem, DS * 16 + game.IN_COMBAT, 1)
        struct.pack_into("<H", gd.guest.mem, (DS - game.FIGHT_STATE_FROM_DS) * 16 + game.FIGHT_STATE_ON, 1)
        self.near.update(gd, LIST, 10.1)
        self.assertEqual(self.listed(gd), {})

    def test_written_only_when_changed(self):
        gd = self.game()
        self.near.update(gd, LIST, 10.0)
        gd.guest.writes.clear()
        self.near.update(gd, LIST, 10.2)
        self.near.update(gd, LIST, 12.0)
        self.assertEqual(gd.guest.writes, [])

    def test_a_thing_on_the_pointer(self):
        """Then the doors and what the scripts use the held thing on, of any size, where no click can be near; a chest, a
        haystack with a use of its own, a person and a body no more."""
        gd = self.game()
        self.near.update(gd, LIST, 10.0)
        struct.pack_into("<H", gd.guest.mem, DS * 16 + hover.MODE, clicknear.HELD)
        self.near.update(gd, LIST, 10.1)
        self.assertEqual(set(self.listed(gd)), {DOOR})  # (nothing known of what is held)
        self.near._next = 0.0
        with mock.patch.object(clicknear.covered, "held_id", return_value=-30119):  # (the pot on the fountain)
            self.near.update(gd, LIST, 10.15)
        found = self.listed(gd)
        self.assertEqual(set(found), {DOOR, FOUNTAIN})
        self.assertEqual({e[1:3] for e in found.values()}, {(clicknear.FAR, clicknear.FAR)})
        struct.pack_into("<H", gd.guest.mem, DS * 16 + hover.MODE, 1)
        self.near.update(gd, LIST, 10.2)
        self.assertEqual(set(self.listed(gd)), {BODY, POT, CHEST, FOUNTAIN})

    def test_the_nearest_the_pointer(self):
        with mock.patch.object(clicknear, "MOST", 1):
            gd = self.game()
            for at, thing in (((280, 80), CHEST), ((180, 45), POT)):
                struct.pack_into("<hh", gd.guest.mem, DS * 16 + targeting.POINTER, *at)
                self.near.update(gd, LIST, 10.0)
                self.assertEqual(set(self.listed(gd)), {thing})


if __name__ == "__main__":
    unittest.main()
