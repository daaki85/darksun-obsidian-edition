"""Figures without a measured weapon margin use the same padding across poses."""
import unittest

from dsloader import partyweapons


class WeaponRoom(unittest.TestCase):
    def test_unmeasured_figure_keeps_walking_and_combat_margins(self):
        layer = 65535
        for frame in (0, 1, 8):
            with self.subTest(frame=frame):
                self.assertEqual(partyweapons.room(layer, False, frame), (6, 2))
                self.assertEqual(partyweapons.room(layer, True, frame), (10, 10))
