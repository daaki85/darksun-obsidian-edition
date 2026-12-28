"""weaponchoice.bow_ahead: a missile weapon put ahead of its ammunition in the item list."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, weaponchoice  # noqa: E402

ITEMS = 0x2000


class FakeGd:
    """Items 5, 6, 7 in that list order (the links at +4): the arrows (ammo slot), the bow
    (missile slot), a sword; in one list, or each in its own (LISTS)."""

    def __init__(self, slots, lists=None):
        """LISTS: each item's list (game.CREATURE_ITEM_LISTS), all the held one by default."""
        self.mem = bytearray(0x10000)
        self.ds = 0x100
        struct.pack_into("<HH", self.mem, self.ds * 16 + game.ITEMS_PTR, 0, ITEMS // 16)
        lists = lists or (game.CREATURE_ITEM_LISTS[1],) * 3
        self.orders = {f: [i for i, l in zip((5, 6, 7), lists) if l == f] for f in game.CREATURE_ITEM_LISTS}
        for field, order in self.orders.items():
            for n, index in enumerate(order):
                slot = slots[(5, 6, 7).index(index)]
                rec = bytearray(game.ITEM_SIZE)
                struct.pack_into("<H", rec, game.ITEM_NEXT, order[n + 1] if n + 1 < len(order) else game.NO_ITEM)
                rec[game.ITEM_SLOT], rec[0] = slot, index  # (+0: a mark of which item it was)
                self.mem[ITEMS + index * game.ITEM_SIZE:ITEMS + (index + 1) * game.ITEM_SIZE] = rec
        gd = self

        class Guest:
            def read(self, at, n):
                return bytes(gd.mem[at:at + n])

            def write(self, at, data):
                gd.mem[at:at + len(data)] = data

        self.guest = Guest()

    def rec(self, index):
        return bytes(self.mem[ITEMS + index * game.ITEM_SIZE:ITEMS + (index + 1) * game.ITEM_SIZE])

    def _worn(self, member, lists=game.CREATURE_ITEM_LISTS):
        for field in lists:
            index = self.orders[field][0] if self.orders[field] else game.NO_ITEM
            while index != game.NO_ITEM:
                rec = self.rec(index)
                yield index, rec, b""
                index = struct.unpack_from("<H", rec, game.ITEM_NEXT)[0]


class BowAheadTests(unittest.TestCase):
    def test_swapped(self):
        """The arrows first: the two records' contents swapped, each keeping its link."""
        gd = FakeGd((weaponchoice.AMMO_SLOT, weaponchoice.MISSILE_SLOT, 3))
        weaponchoice.bow_ahead(gd, 0)
        self.assertEqual([rec[game.ITEM_SLOT] for _, rec, _ in gd._worn(0)],
                         [weaponchoice.MISSILE_SLOT, weaponchoice.AMMO_SLOT, 3])
        self.assertEqual([rec[0] for _, rec, _ in gd._worn(0)], [6, 5, 7])

    def test_kept(self):
        """The bow first already, or no arrows: as it is."""
        for slots in ((weaponchoice.MISSILE_SLOT, weaponchoice.AMMO_SLOT, 3), (weaponchoice.MISSILE_SLOT, 3, 10)):
            gd = FakeGd(slots)
            before = bytes(gd.mem)
            weaponchoice.bow_ahead(gd, 0)
            self.assertEqual(bytes(gd.mem), before)

    def test_lists_apart(self):
        """The arrows in the worn list and the bow in the held one, as a party member keeps them
        (pickpocket.list_for): as it is. A swap put the bow in the worn list, where the game doesn't
        look for a missile weapon: it couldn't shoot until it was put on again."""
        worn, held, _ = game.CREATURE_ITEM_LISTS
        gd = FakeGd((weaponchoice.AMMO_SLOT, weaponchoice.MISSILE_SLOT, 3), (worn, held, held))
        before = bytes(gd.mem)
        weaponchoice.bow_ahead(gd, 0)
        self.assertEqual(bytes(gd.mem), before)

    def test_in_play(self):
        """bows_ahead: a saved bow behind its arrows is put ahead, not in a fight or with the inventory up."""
        for fight, screen, first in ((False, False, weaponchoice.MISSILE_SLOT), (True, False, weaponchoice.AMMO_SLOT),
                                     (False, True, weaponchoice.AMMO_SLOT)):
            gd = FakeGd((weaponchoice.AMMO_SLOT, weaponchoice.MISSILE_SLOT, 3))
            gd.in_combat = lambda fight=fight: fight
            gd.creature = lambda member: bytes(0 if member else game.CREATURE_SIZE)
            with mock.patch("dsloader.ring.held") as held:
                weaponchoice.bows_ahead(gd, lambda gd, screen=screen: screen)
            self.assertEqual(next(gd._worn(0))[1][game.ITEM_SLOT], first)
            self.assertEqual(held.called, not fight and not screen)


if __name__ == "__main__":
    unittest.main()
