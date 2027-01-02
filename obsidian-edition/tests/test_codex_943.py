"""Codex's #943: Spellthorn's shipment with a write refused part way. The free list's head had moved on
before Spellthorn's record and the rack's link were written, so a refusal left item 60 in no list, one
spare record fewer, and (with 21 spare, ring's reserve) no shipment ever after. Now a refused write puts
back everything written before it, and the next pass ships Spellthorn."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, ring, semyon
from dsloader.guestmem import WriteRefused
import test_ring
import test_semyon


class RefusedShipmentTests(unittest.TestCase):
    def setUp(self):
        self.ship = test_semyon.ShipmentTests()
        self.ship.setUp()
        self.gd, self.m = self.ship.gd, self.ship.m
        self.gd.set_flag(semyon.TOLD)
        # the free list ended at 358: 60, 61, 340..358, 21 records (ring's reserve and one)
        struct.pack_into("<h", self.m, test_ring.ITEMS + 358 * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)

    def free(self):
        it = ring.Items(self.gd)
        out, item = [], it.word(ring.FREE_ITEMS)
        while 0 <= item < ring.ITEM_RECORDS and len(out) <= ring.ITEM_RECORDS:
            out.append(item)
            item, = struct.unpack_from("<h", it.item(item), game.ITEM_NEXT)
        return out

    def refused_at(self, at):
        guest = self.gd.guest
        write = guest.write
        refused = []

        def refuse(addr, data):
            if addr == at and not refused:
                refused.append(addr)
                raise WriteRefused("refused")
            write(addr, data)

        with mock.patch.object(guest, "write", side_effect=refuse):
            with self.assertRaises(WriteRefused):
                semyon.ship(self.gd)
        self.assertEqual(refused, [at])

    def test_refused_then_shipped(self):
        cases = {"Spellthorn's record": test_ring.ITEMS + 60 * game.ITEM_SIZE,
                 "the rack's contents head": test_ring.THINGS + 301 * 3}
        for name, at in cases.items():
            with self.subTest(refused=name):
                self.setUp()
                free, record = self.free(), bytes(ring.Items(self.gd).item(60))
                self.assertEqual(len(free), 21)
                self.refused_at(at)
                self.assertEqual(self.free(), free)  # (60 still first in the free list)
                self.assertEqual(bytes(ring.Items(self.gd).item(60)), record)
                self.assertEqual(self.ship.rack_items(), [11])
                self.assertFalse(self.gd.flag(semyon.SHIPPED))
                self.assertTrue(semyon.ship(self.gd))  # (the next pass, writes working)
                self.assertEqual(self.ship.rack_items(), [60, 11])
                self.assertEqual(self.free(), free[1:])
                self.assertTrue(self.gd.flag(semyon.SHIPPED))

    def test_control(self):
        self.assertTrue(semyon.ship(self.gd))
        self.assertEqual(self.ship.rack_items(), [60, 11])


if __name__ == "__main__":
    unittest.main()
