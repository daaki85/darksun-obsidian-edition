"""New characters' starting gear filled out (startgear.py)."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, kits, restrict, specialize, startgear, weaponchoice  # noqa: E402
from test_specialize import FinishNewTests, sheet  # noqa: E402

KIND = specialize.KINDS.index
SLOT = game.EQUIP_SLOTS.index
CHEST, ARM, LEGS, BELT, BOOTS, CLOAK = 6, 7, 8, 42, 68, 65  # (no belt or boots given)
CLUB, SLING, CHATKCHA = 18, 64, 48
DAGGER = weaponchoice.PLAIN[KIND("dagger")][0]
SHORT_SWORD = weaponchoice.PLAIN[KIND("short sword")][0]
OBSIDIAN_MACE = weaponchoice.OTHERS[KIND("mace")][0][0]


class FillTests(FinishNewTests):
    """startgear.fill on a party of one New character."""

    def setUp(self):
        super().setUp()
        rules = game.RULES_IN_FORCE
        game.RULES_IN_FORCE = game.RULES_ALWAYS
        self.addCleanup(setattr, game, "RULES_IN_FORCE", rules)
        self.type_at = lambda t: self.TYPES + t * game.ITEM_TYPE_SIZE
        for t in range(game.GAME_TYPES + 25):  # (every class may use every type, as far as the game's lists go)
            self.mem[self.type_at(t) + 0x10:self.type_at(t) + 0x12] = b"\xff\xff"
        for kind, plain in enumerate(weaponchoice.PLAIN):
            for weapon in (plain,) + weaponchoice.OTHERS.get(kind, ()):
                at = self.type_at(weapon[0])
                self.mem[at] = 0x02 if kind in weaponchoice.MISSILE_KINDS else 0x01
        for material, types in ((restrict.OBSIDIAN, (DAGGER, OBSIDIAN_MACE, CHATKCHA)),
                                (restrict.BONE, (weaponchoice.PLAIN[KIND("mace")][0], SHORT_SWORD)),
                                (restrict.LEATHER, (CHEST, ARM, LEGS))):
            for t in types:
                self.mem[self.type_at(t) + 8] = material
        for t, worn in ((CHEST, 1), (ARM, 3), (LEGS, 4)):  # (armour, worn on the chest, arms, legs)
            self.mem[self.type_at(t) + 0x0F] = restrict.ARMOUR
            self.mem[self.type_at(t) + 9] = worn
        self.given = []
        patch = mock.patch("dsloader.npcitems.add_to", self.add_to)
        patch.start()
        self.addCleanup(patch.stop)
        self.gd.item_name = lambda n: f"item {n:X}"

    def add_to(self, gd, creature, rec, slot=None):  # (the harness has no lists: the next record)
        self.given.append(struct.unpack_from("<H", rec, game.ITEM_TYPE)[0])
        at = self.ITEMS + self.items * game.ITEM_SIZE
        rec = bytearray(rec)
        rec[game.ITEM_SLOT] = 20 + self.items if slot is None else slot
        self.mem[at:at + game.ITEM_SIZE] = rec
        self.items += 1
        return True

    def character(self, classes, race=7):
        s = bytearray(sheet((), classes=classes))
        s[game.SHEET_RACE] = race
        s[game.SHEET_FLAGS:game.SHEET_FLAGS + 2] = b"\xff\xff"
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s

    def worn(self):
        return {self.item(n)[0]: self.item(n)[1] for n in range(self.items)}

    def test_a_thief_gets_a_weapon_in_hand_and_the_rest(self):
        """A thief/psionicist's long sword left behind: a short sword in hand; leather arm and leg
        armour to go with its chest armour; its sling kept; no dagger, belt, boots or cloak."""
        self.character((17, 12, 0))
        self.give(CHEST, 0x07, SLOT("chest"))
        self.give(SLING, 0x00, weaponchoice.MISSILE_SLOT)
        out = startgear.fill(self.gd)
        worn = self.worn()
        self.assertEqual(worn[SHORT_SWORD], game.WEAPON_HANDS[0])
        self.assertEqual((worn[ARM], worn[LEGS]), (SLOT("arm"), SLOT("legs")))
        self.assertNotIn(BELT, worn)
        self.assertNotIn(BOOTS, worn)
        self.assertNotIn(DAGGER, worn)  # (no dagger for the backpack any more)
        self.assertNotIn(CLOAK, worn)  # (a Stalker's, Assassin's or Shinobi's)
        self.assertEqual(self.given.count(SLING), 0)
        self.assertIn("starts with more gear", out[0])
        self.assertEqual(startgear.fill(self.gd), [])  # (once)

    def place(self, gd, member, item, slot):  # (pickpocket.place: the harness has no lists, the slot byte only)
        self.mem[self.ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = slot
        return True

    def test_the_shield_leaves_the_weapon_hand(self):
        """weapon_hand (2026-11-28: Wake of the Ravager's Terrannus started with his shield in the right hand, his
        long sword in the left): the two change hands; a shield alone in the right goes to the left; a weapon
        alone in the left to the right; a weapon in the right is left as it is."""
        SHIELD, SWORD = 4, weaponchoice.PLAIN[KIND("long sword")][0]
        self.mem[self.type_at(SHIELD)] = restrict.SHIELD
        right, left = game.WEAPON_HANDS
        with mock.patch("dsloader.pickpocket.place", self.place), \
                mock.patch("dsloader.pickpocket.free_cell", lambda *a: 30):
            for given, want in ((((SHIELD, right), (SWORD, left)), [(SHIELD, left), (SWORD, right)]),
                                (((SHIELD, right),), [(SHIELD, left)]),
                                (((SWORD, left),), [(SWORD, right)]),
                                (((SWORD, right), (SHIELD, left)), [(SWORD, right), (SHIELD, left)])):
                with self.subTest(given=given):
                    self.items = 0
                    self.character((9, 0, 0), race=game.HUMAN)
                    for t, slot in given:
                        self.give(t, 0x01, slot)
                    out = startgear.weapon_hand(self.gd, 0)
                    self.assertEqual([self.item(n) for n in range(self.items)], want)
                    self.assertEqual(bool(out), given[0][1] != right or given[0][0] == SHIELD)

    def test_a_cleric_takes_its_club_in_hand(self):
        self.character((2, 0, 0), race=game.HUMAN)
        self.give(CLUB, 0x11, 20)
        out = startgear.fill(self.gd)
        self.assertEqual(self.item(0), (CLUB, game.WEAPON_HANDS[0]))
        self.assertIn("from the backpack in hand", out[0])
        self.assertEqual(self.worn()[SLING], weaponchoice.MISSILE_SLOT)

    def test_a_fire_cleric_gets_an_obsidian_mace(self):
        """With the class restrictions: obsidian weapons only, so a mace in hand, a chatkcha in place
        of a sling, no dagger."""
        self.gd.rules = game.RULE_RESTRICT
        self.character((3, 0, 0), race=game.HUMAN)
        self.give(4, 0x05, game.WEAPON_HANDS[1])  # (its shield)
        startgear.fill(self.gd)
        worn = self.worn()
        self.assertEqual(worn[OBSIDIAN_MACE], game.WEAPON_HANDS[0])
        self.assertNotIn(SLING, worn)
        self.assertGreaterEqual(worn[CHATKCHA], startgear.BACKPACK)
        self.assertNotIn(DAGGER, worn)

    def test_a_multiclass_preserver_leaves_its_armour_out(self):
        """With the class restrictions, a fighter/preserver's armour is left out (no preserver
        spells in it), and none is given; the shield stays."""
        self.gd.rules = game.RULE_RESTRICT
        self.character((9, 11, 0))
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, game.WEAPON_HANDS[0])
        self.give(CHEST, 0x07, SLOT("chest"))
        self.give(4, 0x05, game.WEAPON_HANDS[1])
        gone = []
        with mock.patch("dsloader.ring.Items", lambda gd: None), \
                mock.patch("dsloader.ring.unlink", lambda gd, it, item, what, empty=False: gone.append(item) or True):
            out = startgear.fill(self.gd)
        self.assertEqual(gone, [1])
        self.assertEqual(self.item(2), (4, game.WEAPON_HANDS[1]))
        self.assertNotIn(ARM, self.given)
        self.assertNotIn(LEGS, self.given)
        self.assertIn("no preserver spells can be cast in armour", out[0])

    def test_an_air_cleric_gets_a_dagger_in_hand(self):
        """With the class restrictions: an air cleric's sphere allows daggers (and DSCLOG gives every
        dagger type its class bit), so an obsidian dagger in hand, a sling, no dagger more."""
        self.gd.rules = game.RULE_RESTRICT
        self.character((1, 0, 0), race=game.HUMAN)
        self.give(4, 0x05, game.WEAPON_HANDS[1])
        startgear.fill(self.gd)
        worn = self.worn()
        self.assertEqual(worn[DAGGER], game.WEAPON_HANDS[0])
        self.assertEqual(worn[SLING], weaponchoice.MISSILE_SLOT)
        self.assertEqual(self.given.count(DAGGER), 1)

    def test_a_cloak_for_the_kits_that_hide(self):
        """A Stalker, Assassin or Shinobi gets a cloak, with kits on; a ranger of another kit, or
        with kits off, none."""
        game.RULES_IN_FORCE = game.RULE_KITS
        for kit, cloak in ((kits.STALKER, True), (kits.ASSASSIN, True), (kits.SHINOBI, True),
                           (kits.RAVAGER, False), (None, False)):
            with self.subTest(kit=kit):
                self.items = 0
                self.character((13, 0, 0), race=game.HUMAN)
                self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, game.WEAPON_HANDS[0])
                with mock.patch("dsloader.kitpages.kit_ids", lambda sheet: [kit] if kit else []):
                    startgear.fill(self.gd)
                self.assertEqual(self.worn().get(CLOAK), SLOT("cloak") if cloak else None)
        game.RULES_IN_FORCE = game.RULES_ALWAYS
        self.items = 0
        self.character((17, 0, 0), race=game.HUMAN)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, game.WEAPON_HANDS[0])
        with mock.patch("dsloader.kitpages.kit_ids", lambda sheet: [kits.ASSASSIN]):
            startgear.fill(self.gd)
        self.assertNotIn(CLOAK, self.worn())  # (kits off)

    def test_a_thri_kreen_wears_none(self):
        """A thri-kreen ranger is given nothing: its claws, and no armour or cloak."""
        self.character((13, 0, 0), race=startgear.THRI_KREEN)
        self.give(CHATKCHA, 0x00, weaponchoice.MISSILE_SLOT)
        self.assertEqual(startgear.fill(self.gd), [])
        self.assertEqual(self.given, [])

    def test_an_okay_member_by_name(self):
        """fill_member gives an Okay character (the game's own party) the same; fill passes it by."""
        self.character((17, 12, 0))
        self.give(CHEST, 0x07, SLOT("chest"))
        rec = bytearray(self.gd.creature(0))
        self.gd.creature = lambda member, rec=bytes(rec[:game.CREATURE_STATUS]) + bytes((game.STATUS_NEW + 1,)) \
            + bytes(rec[game.CREATURE_STATUS + 1:]): rec
        self.assertEqual(startgear.fill(self.gd), [])
        self.assertIn("starts with more gear", startgear.fill_member(self.gd, 0)[0])
        self.assertEqual(self.worn()[SHORT_SWORD], game.WEAPON_HANDS[0])

    def test_no_gear_yet(self):
        """Before the game gives a character its gear: nothing."""
        self.character((9, 0, 0))
        self.assertEqual(startgear.fill(self.gd), [])
        self.assertEqual(self.given, [])


if __name__ == "__main__":
    unittest.main()
