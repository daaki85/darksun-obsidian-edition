"""Codex's #1035: a free object list that comes back to an object it passed (an object naming
itself, or one before it, as the next) still counted as spare, so its first object was handed out
again and again: two creatures given the same item list, and FREE_THINGS left on an item. Refused now
(ring.Items.spare_things), on both ways a list is made (npcitems' backpack list, pickpocket's worn
one), in both games' layouts (the sequel's words rebound, ravlog.rav_items)."""

import contextlib
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, npcitems, pickpocket, ravlog, ring
from test_ring import CREATURES, DS, THINGS, arena

NPCS = (5, 6)
LAYOUTS = {"Shattered Lands": {},
           "Wake of the Ravager": {"FREE_THINGS": ravlog.RAV_FREE_THINGS, "THINGS_USED": ravlog.RAV_THINGS_USED}}


def free_list(m, objects, end):
    """OBJECTS made the free list, the last naming END as its next; 22 left free by the count."""
    for a, b in zip(objects, objects[1:] + [end]):
        struct.pack_into("<Bh", m, THINGS + a * 3, 0, b)
    struct.pack_into("<H", m, DS * 16 + ring.FREE_THINGS, objects[0])
    struct.pack_into("<H", m, DS * 16 + ring.THINGS_USED, ring.DYNAMIC_THINGS - 22)


def no_lists(m, creature):
    for offset in game.CREATURE_ITEM_LISTS:
        struct.pack_into("<h", m, CREATURES + creature * game.CREATURE_SIZE + offset, game.NO_ITEM)


class Layouts(unittest.TestCase):
    def each(self):
        for name, words in LAYOUTS.items():
            with self.subTest(game=name), (mock.patch.multiple(ring, **words) if words else contextlib.nullcontext()):
                log = arena()
                for creature in NPCS:
                    no_lists(log.guest.mem, creature)
                yield log


DAMAGED = {"self-link": ([505], 505), "two-object loop": ([505, 504], 505),
           "22-object loop": (list(range(505, 483, -1)), 505), "loop further down": (list(range(505, 483, -1)), 500)}


class CyclicFreeObjectsTests(Layouts):
    def test_spare_things_refuses_a_loop(self):
        for label, (objects, end) in DAMAGED.items():
            for log in self.each():
                with self.subTest(label=label):
                    free_list(log.guest.mem, objects, end)
                    self.assertFalse(ring.Items(log.game).spare_things())

    def test_no_backpack_list_from_a_loop(self):
        for label, (objects, end) in DAMAGED.items():
            for log in self.each():
                with self.subTest(label=label):
                    m = log.guest.mem
                    free_list(m, objects, end)
                    head = struct.unpack_from("<H", m, DS * 16 + ring.FREE_THINGS)[0]
                    for creature in NPCS:
                        self.assertFalse(npcitems.add_to(log.game, creature, bytes(game.ITEM_SIZE)))
                    self.assertEqual(struct.unpack_from("<H", m, DS * 16 + ring.FREE_THINGS)[0], head)

    def test_no_worn_list_from_a_loop(self):
        for label, (objects, end) in DAMAGED.items():
            for log in self.each():
                with self.subTest(label=label):
                    free_list(log.guest.mem, objects, end)
                    for creature in NPCS:
                        self.assertIsNone(pickpocket.list_at(log.game, ring.Items(log.game), creature,
                                                             game.CREATURE_ITEM_LISTS[0]))


class EndedFreeObjectsTests(Layouts):
    def test_two_creatures_two_lists(self):
        for log in self.each():
            m = log.guest.mem
            free_list(m, list(range(505, 483, -1)), game.NO_ITEM)
            self.assertTrue(ring.Items(log.game).spare_things())
            for creature in NPCS:
                self.assertTrue(npcitems.add_to(log.game, creature, bytes(game.ITEM_SIZE)))
            lists = [struct.unpack_from("<h", m, CREATURES + c * game.CREATURE_SIZE + o)[0]
                     for c in NPCS for o in game.CREATURE_ITEM_LISTS]
            made = [t for t in lists if t != game.NO_ITEM]
            self.assertEqual(made, [505, 504])
            self.assertEqual(struct.unpack_from("<H", m, DS * 16 + ring.FREE_THINGS)[0], 503)

    def test_worn_lists_differ(self):
        for log in self.each():
            free_list(log.guest.mem, list(range(505, 483, -1)), game.NO_ITEM)
            made = [pickpocket.list_at(log.game, ring.Items(log.game), c, game.CREATURE_ITEM_LISTS[0]) for c in NPCS]
            self.assertEqual(made, [505, 504])

    def test_reserve_still_kept(self):
        for log in self.each():
            free_list(log.guest.mem, list(range(505, 485, -1)), game.NO_ITEM)
            struct.pack_into("<H", log.guest.mem, DS * 16 + ring.THINGS_USED, ring.DYNAMIC_THINGS - 20)
            self.assertFalse(ring.Items(log.game).spare_things())


if __name__ == "__main__":
    unittest.main()
