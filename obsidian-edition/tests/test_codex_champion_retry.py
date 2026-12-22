"""A champion's equipment stays in exactly one list across an interrupted move."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_champions
import test_ring
from dsloader import champions, game
from dsloader.guestmem import WriteRefused


class ChampionRetryTests(unittest.TestCase):
    def test_mul_gets_armour_after_retry(self):
        for offset in (None, game.ITEM_SLOT, game.ITEM_NEXT):
            with self.subTest(refused_offset=offset):
                case = test_champions.GearTests()
                case.setUp()
                self.addCleanup(case.doCleanups)
                case.make(champions.MUL, [champions.SCALE_CHEST, champions.SCALE_ARM])
                gear = champions.Gear()
                write = case.gd.guest.write
                refused = []

                def refuse_once(address, data):
                    if offset is not None and not refused and address == test_ring.ITEMS + 10 * game.ITEM_SIZE + offset:
                        refused.append(address)
                        raise WriteRefused("interrupted armour move")
                    write(address, data)

                with mock.patch.object(case.gd.guest, "write", side_effect=refuse_once):
                    case.log._step(lambda: gear.watch(case.gd))
                self.assertEqual(bool(refused), offset is not None)
                first = [kind for chain in case.lists() for kind, slot in chain]
                for _ in range(3):
                    case.log._step(lambda: gear.watch(case.gd))
                worn, held, pack = case.lists()
                self.assertCountEqual(first, [champions.SCALE_CHEST, champions.SCALE_ARM])
                self.assertCountEqual(worn, [(champions.SCALE_CHEST, champions.CHEST),
                                             (champions.SCALE_ARM, champions.ARM)])
                self.assertEqual((held, pack), ([], []))
