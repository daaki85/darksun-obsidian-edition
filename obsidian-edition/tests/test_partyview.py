"""The character cards' text, from the layout's displayed values."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game

try:
    from dsloader import partyview
except ImportError:  # no tkinter in this Python
    partyview = None


@unittest.skipIf(partyview is None, "needs tkinter")
class CardTextTests(unittest.TestCase):
    def test_plain_and_number(self):
        self.assertEqual(partyview.plain("Half-giant (5)"), "Half-giant")
        self.assertEqual(partyview.number("Half-giant (5)"), 5)
        self.assertEqual(partyview.number("12"), 12)
        self.assertIsNone(partyview.number(""))

    def test_classes(self):
        fields = {"Class 1": "Fighter (9)", "Level 1": "2", "Class 2": "Druid (7)", "Level 2": "2",
                  "Class 3": "0", "Level 3": "0"}
        self.assertEqual(partyview.classes_text(fields), "Fighter 2 / Druid 2")

    def test_kit_label(self):
        """"Features:" for the game's own party's features alone, "Kit:" when a kit is there."""
        self.assertEqual(partyview.kit_label("Wild Fighting"), "Features")
        self.assertEqual(partyview.kit_label("Open sky spells and psionics"), "Features")
        self.assertEqual(partyview.kit_label("Arcanist"), "Kit")
        self.assertEqual(partyview.kit_label("Wild Fury; Wild Fighting"), "Kit")

    def test_attacks_keep_a_plain_weapon_beside_a_bow(self):
        """No specialization: a sword at the sheet's 3/2 kept beside a bow's 1 a round (#1167); equal
        rates still the short line."""
        sword = game.WeaponHit(3, 0, "Sword", 9, [])
        bow = game.WeaponHit(4, 2, "Bow", 18, [], halves=2)
        self.assertEqual(partyview.attacks_text("3/2", [sword, bow]),
                         "Attacks: 3/2 a round with Sword, 1 with Bow")
        self.assertEqual(partyview.attacks_text("1", [sword, bow]), "Attacks: 1 a round")
        unarmed = game.WeaponHit(-1, -1, "unarmed", 20, [])
        self.assertEqual(partyview.attacks_text("3/2", [unarmed]), "Attacks: 3/2 a round")

    def test_status_names(self):
        self.assertEqual(game.STATUS_NAMES[0], "New")
        self.assertEqual(game.STATUS_NAMES[1], "Okay")
        self.assertEqual(game.STATUS_NAMES[5], "Dead")


if __name__ == "__main__":
    unittest.main()
