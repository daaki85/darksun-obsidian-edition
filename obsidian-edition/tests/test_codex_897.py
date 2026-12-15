"""Codex's #897: a free item list that loops back on itself counted as 21 free records, so the
Ring +1 was handed a record that stayed on the free list (both games: ring.Items is the sequel's too)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, ring
from test_ring import DS, ITEMS, arena


def link(m, item, nxt):
    struct.pack_into("<H", m, ITEMS + item * game.ITEM_SIZE + game.ITEM_NEXT, nxt)


def chain(m, items, end):
    for a, b in zip(items, items[1:] + [end]):
        link(m, a, b)
    struct.pack_into("<H", m, DS * 16 + ring.FREE_ITEMS, items[0])


class LoopedFreeListTests(unittest.TestCase):
    def assertNoRing(self, log):
        m = log.guest.mem
        head = struct.unpack_from("<H", m, DS * 16 + ring.FREE_ITEMS)[0]
        backpack = struct.unpack_from("<h", m, backpack_list())[0]
        self.assertIsNone(ring.give_ring(log.game))
        self.assertEqual(struct.unpack_from("<H", m, DS * 16 + ring.FREE_ITEMS)[0], head)
        self.assertEqual(struct.unpack_from("<h", m, backpack_list())[0], backpack)

    def test_self_link(self):
        log = arena()
        chain(log.guest.mem, [60], 60)
        self.assertFalse(ring.Items(log.game).spare_items())
        self.assertNoRing(log)

    def test_two_loop(self):
        log = arena()
        chain(log.guest.mem, [60, 61], 60)
        self.assertFalse(ring.Items(log.game).spare_items())
        self.assertNoRing(log)

    def test_long_loop_back_to_the_head(self):
        for n in (20, 21, 30):
            with self.subTest(n=n):
                log = arena()
                chain(log.guest.mem, list(range(300, 300 + n)), 300)
                self.assertFalse(ring.Items(log.game).spare_items())
                self.assertNoRing(log)

    def test_loop_further_down(self):
        log = arena()
        chain(log.guest.mem, list(range(300, 330)), 310)
        self.assertFalse(ring.Items(log.game).spare_items())

    def test_ended_lists(self):
        for n, spare in ((20, False), (21, True)):
            with self.subTest(n=n):
                log = arena()
                chain(log.guest.mem, list(range(300, 300 + n)), game.NO_ITEM)
                self.assertEqual(ring.Items(log.game).spare_items(), spare)
        log = arena()
        chain(log.guest.mem, list(range(300, 330)), game.NO_ITEM)
        self.assertFalse(ring.Items(log.game).spare_items(10))
        self.assertTrue(ring.Items(log.game).spare_items(9))

    def test_ended_list_gives_the_ring(self):
        log = arena()
        self.assertIsNotNone(ring.give_ring(log.game))
        self.assertEqual(struct.unpack_from("<H", log.guest.mem, DS * 16 + ring.FREE_ITEMS)[0], 61)


def backpack_list():
    from test_ring import CREATURES
    return CREATURES + 8  # (Dag's backpack list)


if __name__ == "__main__":
    unittest.main()
