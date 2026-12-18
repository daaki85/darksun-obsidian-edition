"""Codex's #1039: with kits and Fuller starting gear on, a Battle Dancer's bow was given with one free item record
past the game's reserve, its arrows then refused (the reserve reached), and every later pass found a missile weapon
and gave nothing: a bow with nothing to shoot, even once room came back. Now the bow is given only with room for
both, and taken back if the arrows are refused all the same (a list the game had no object for), so a later pass
gives the two together. The code is the same for both games (startgear.fill)."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_startgear as sg
from dsloader import game, kits, ring, specialize, startgear, weaponchoice

BOW_SLOT, AMMO_SLOT = weaponchoice.MISSILE_SLOT, weaponchoice.AMMO_SLOT
ARROWS = weaponchoice.ARROWS[1]
KIND = specialize.KINDS.index


class Spare:
    def __init__(self, test):
        self.test = test

    def spare_items(self, more=0):
        return self.test.free > ring.RESERVE + more


class DancerBowTests(unittest.TestCase):
    def setUp(self):
        fixture = self.fixture = sg.FillTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        game.RULES_IN_FORCE = game.RULE_KITS | game.RULES_ALWAYS
        fixture.character((2, 4, 0), race=game.ELF)  # (a cleric/fighter)
        fixture.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, game.WEAPON_HANDS[0])  # (a sword in hand)
        self.refuse_arrows = False
        self.taken_back = []
        add_to = fixture.add_to

        def allocator(gd, creature, rec, slot=None):  # (npcitems.add_to's own check: ring.RESERVE kept)
            typ = int.from_bytes(rec[game.ITEM_TYPE:game.ITEM_TYPE + 2], "little")
            if self.free <= ring.RESERVE or (typ == ARROWS and self.refuse_arrows):
                return False
            self.free -= 1
            return add_to(gd, creature, rec, slot)

        def unlink(gd, it, item, what, empty=False):
            self.assertEqual(item, fixture.items - 1)  # (the bow just given, last)
            self.taken_back.append(fixture.item(item))
            fixture.items -= 1
            self.free += 1
            return True
        for patch in (mock.patch("dsloader.npcitems.add_to", allocator),
                      mock.patch("dsloader.ring.held", lambda gd: Spare(self)),
                      mock.patch("dsloader.ring.unlink", unlink),
                      mock.patch("dsloader.kitpages.kit_ids", lambda sheet: [kits.BATTLE_DANCER]),
                      mock.patch("dsloader.weaponchoice.bow_ahead", lambda gd, member: None)):  # (the harness: one list)
            patch.start()
            self.addCleanup(patch.stop)

    def missiles(self):
        return sorted((t, s) for t, s in (self.fixture.item(n) for n in range(self.fixture.items))
                      if s in (BOW_SLOT, AMMO_SLOT))

    def test_no_bow_without_room_for_its_arrows_then_both(self):
        self.free = ring.RESERVE + 1
        startgear.fill_member(self.fixture.gd, 0)
        self.assertEqual(self.missiles(), [])
        self.free += 15  # (room back)
        for _ in range(2):
            startgear.fill_member(self.fixture.gd, 0)
        got = self.missiles()
        self.assertEqual([s for _, s in got].count(BOW_SLOT), 1)
        self.assertEqual([s for _, s in got].count(AMMO_SLOT), 1)
        self.assertIn(ARROWS, [t for t, _ in got])

    def test_bow_taken_back_when_its_arrows_are_refused(self):
        self.free = 40
        self.refuse_arrows = True
        startgear.fill_member(self.fixture.gd, 0)
        self.assertEqual(self.missiles(), [])
        self.assertEqual(len(self.taken_back), 1)
        self.refuse_arrows = False
        startgear.fill_member(self.fixture.gd, 0)
        self.assertEqual(sorted(s for _, s in self.missiles()), sorted([BOW_SLOT, AMMO_SLOT]))

    def test_room_for_both_gives_both_once(self):
        self.free = ring.RESERVE + 2
        for _ in range(3):
            startgear.fill_member(self.fixture.gd, 0)
        self.assertEqual(sorted(s for _, s in self.missiles()), sorted([BOW_SLOT, AMMO_SLOT]))


if __name__ == "__main__":
    unittest.main()
