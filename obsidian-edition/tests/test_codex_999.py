"""Codex's issue #999: fuller starting gear said a weapon was taken from the backpack in hand when the move was
refused (the item list full at the reserve), and the weapon stayed in the backpack. Now the line is written only
when the move is made; a later pass that moves it says so then. The code is the same for both games
(startgear.fill)."""
import unittest
from unittest import mock

import test_startgear as sg
from dsloader import game, startgear


class RefusedMoveTests(unittest.TestCase):
    def test_no_line_for_a_refused_move_then_the_retry(self):
        fixture = sg.FillTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        self.character, self.give, self.item, self.gd = fixture.character, fixture.give, fixture.item, fixture.gd
        self.character((2, 0, 0), race=game.HUMAN)
        self.give(sg.CLUB, 0x11, 20)
        with mock.patch("dsloader.pickpocket.place", return_value=False):
            out = startgear.fill(self.gd)
        self.assertEqual(self.item(0), (sg.CLUB, 20))
        self.assertFalse([line for line in out if "from the backpack in hand" in line], out)
        out = startgear.fill(self.gd)
        self.assertEqual(self.item(0), (sg.CLUB, game.WEAPON_HANDS[0]))
        self.assertTrue([line for line in out if "from the backpack in hand" in line], out)


if __name__ == "__main__":
    unittest.main()
