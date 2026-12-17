"""Ravager kit armour should still be fitted after a refused move."""
import unittest
from unittest import mock

import test_ravkitstart as kits
from dsloader import ravkitstart


class ArmourRetryTests(unittest.TestCase):
    def test_packed_ring_armour_after_one_refusal(self):
        fixture = kits.KitGearTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        fixture.kit(kits.FIGHTER, 3)
        fixture.armour(kits.RING_CHEST, 20)
        with mock.patch("dsloader.pickpocket.place", return_value=False) as move:
            ravkitstart.kit_gear(fixture.gd)
            move.assert_called_once_with(fixture.gd, 0, 0, kits.CHEST)
        self.assertEqual(fixture.item(0)[1], 20)
        ravkitstart.kit_gear(fixture.gd)
        self.assertEqual(fixture.item(0), (kits.LEATHER_CHEST, kits.CHEST))
