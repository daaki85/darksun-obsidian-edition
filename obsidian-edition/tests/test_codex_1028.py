"""Codex's issue #1028: a new thri-kreen's first missile pick (the sling) made its chatkcha +1 the sling +1 when
the chatkcha couldn't go into the backpack (no free cell, or no backpack list past the game's reserve): the
chatkcha was lost, and a later pass found the sling +1 already there. Now nothing changes then, and a later pass
moves the chatkcha and gives the sling, as the shield's case (#855). Wake of the Ravager only (ravfirstweapon:
Shattered Lands' first weapon is weaponchoice.finish_new's, which makes no missile weapon over another)."""
import unittest
from unittest import mock

import test_ravfirstweapon as t
from dsloader import game, ravfirstweapon as W, weaponchoice


class RefusedMissileMoveTests(unittest.TestCase):
    def setUp(self):
        self.f = t.FillTests()
        self.addCleanup(self.f.doCleanups)
        self.f.setUp()

    def kreen(self):
        f = self.f
        f.character((t.FIGHTER, 0, 0), ["sling"], race=8)
        right, _ = game.WEAPON_HANDS
        f.put(f.the("gythka").record, right)
        f.put(f.the("chatkcha").record, weaponchoice.MISSILE_SLOT)
        return right

    def test_a_refused_move_keeps_the_chatkcha_then_the_retry(self):
        f, right = self.f, self.kreen()
        refused = []
        with mock.patch("dsloader.pickpocket.place", lambda gd, m, item, slot: refused.append(slot) and False):
            self.assertEqual(W.fill(f.gd), [])
        self.assertEqual(refused, [30])
        self.assertEqual((f.item(0), f.item(1)), ((t.GYTHKA, right), (25, weaponchoice.MISSILE_SLOT)))  # (the chatkcha)
        out = W.fill(f.gd)
        self.assertEqual((f.item(0), f.item(1), f.item(2)),
                         ((t.GYTHKA, right), (25, 30), (93, weaponchoice.MISSILE_SLOT)))
        self.assertIn("sling +1", out[0])

    def test_no_free_cell_keeps_the_chatkcha(self):
        f, right = self.f, self.kreen()
        with mock.patch("dsloader.pickpocket.free_cell", lambda *a: None):
            self.assertEqual(W.fill(f.gd), [])
        self.assertEqual(f.item(1), (25, weaponchoice.MISSILE_SLOT))


if __name__ == "__main__":
    unittest.main()
