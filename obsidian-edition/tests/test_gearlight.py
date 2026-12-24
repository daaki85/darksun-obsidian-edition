"""Magic weapons and gear that give light (gearlight.py): those that burn a torch's in a hand, the Fire Ruby a lantern's
at the neck, the Light of Dawn a lantern's in blue-white on a finger, the Crystal Sword a torch's in a hand, none put
away; who sheds it, and what it does to hiding."""
import os
import struct
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, gearlight, nighttint, npclights, ravitems, stealth, worldgear, worldlights  # noqa: E402

HAND, OFF_HAND = game.WEAPON_HANDS
PACK = 255
WEAPON = bytes(12) + b"\x01\x08" + bytes(6)  # (a type with dice)
SHIELD = bytes(20)


def item(slot, kind=1, power=0, obj=100):
    rec = bytearray(game.ITEM_SIZE)
    struct.pack_into("<h", rec, 0, -obj)
    struct.pack_into("<H", rec, game.ITEM_TYPE, kind)
    rec[game.ITEM_POWER], rec[game.ITEM_SLOT] = power, slot
    return bytes(rec)


class KindTests(unittest.TestCase):
    def kind(self, rec, typ=WEAPON, sequel=False):
        found = gearlight.light(rec, typ, sequel)
        return found[0] if found else 0

    def test_weapons_that_burn_what_they_hit(self):
        for sequel, powers in ((False, (2, 117, 121)), (True, (2, 175, 181))):
            for power in powers:
                for slot, want in ((HAND, 1), (OFF_HAND, 1), (game.MISSILE_SLOT, 1), (PACK, 0), (gearlight.NECK, 0)):
                    with self.subTest(sequel=sequel, power=power, slot=slot):
                        self.assertEqual(self.kind(item(slot, power=power), sequel=sequel), want)
        self.assertEqual(self.kind(item(HAND, power=2), SHIELD), 0)  # (a wand or a scroll of it held)
        self.assertEqual(self.kind(item(HAND, power=46)), 0)  # (another power: Shocking Grasp)
        self.assertEqual(self.kind(item(HAND)), 0)

    def test_the_searing_blade(self):
        self.assertIn(worldgear.FOCUS_HEAT + 1, gearlight.SL_FIRE)

    def test_the_spells_blades(self):
        for sequel, kind, want in ((False, 29, 1), (False, 47, 0), (True, 47, 1), (True, 69, 1), (True, 29, 0)):
            with self.subTest(sequel=sequel, kind=kind):
                self.assertEqual(self.kind(item(HAND, kind), sequel=sequel), want)

    def test_the_fire_ruby(self):
        ruby = lambda slot: item(slot, obj=gearlight.FIRE_RUBY)
        self.assertEqual(self.kind(ruby(gearlight.NECK), sequel=True), 2)
        self.assertEqual(self.kind(ruby(PACK), sequel=True), 0)
        self.assertEqual(self.kind(ruby(gearlight.NECK)), 0)  # (Shattered Lands' 30001 is El's Drinker)

    def test_the_light_of_dawn(self):
        for sequel in (False, True):
            obj = ravitems.own_object(30008) if sequel else 30008
            for slot, want in ((game.FINGERS[0], 8), (game.FINGERS[-1], 8), (PACK, 0)):
                with self.subTest(sequel=sequel, slot=slot):
                    self.assertEqual(self.kind(item(slot, obj=obj), SHIELD, sequel), want)
            self.assertEqual(self.kind(item(game.FINGERS[0], obj=obj + 1), SHIELD, sequel), 0)
        # (one that a map of Shattered Lands renamed keeps its number there and has one of its own in the sequel, #1575)
        renamed = item(game.FINGERS[0], obj=ravitems.KNOWN[30008])
        self.assertEqual([self.kind(renamed, SHIELD, sequel) for sequel in (True, False)], [8, 0])

    def test_the_crystal_sword(self):
        for sequel, slot, want in ((True, HAND, 7), (True, OFF_HAND, 7), (True, PACK, 0), (False, HAND, 0)):
            with self.subTest(sequel=sequel, slot=slot):
                self.assertEqual(self.kind(item(slot, 35), sequel=sequel), want)


class ShedTests(unittest.TestCase):
    FIRE = (0, item(HAND, power=2), WEAPON)
    RUBY = (1, item(gearlight.NECK, obj=gearlight.FIRE_RUBY), SHIELD)

    def test_the_party(self):
        gd = Mock()
        gd.combatant_creature.side_effect = lambda thing: 0 if thing == 0 else None
        gd.creature.return_value = bytes(game.CREATURE_STATUS + 1)
        for worn, offset, want, name in (([self.FIRE], 0, 1, "fire weapon"),
                                         ([self.FIRE, self.RUBY], 20000, 2, "Fire Ruby"),
                                         ([], 0, 0, None), ([(0, item(PACK, power=2), WEAPON)], 0, 0, None)):
            with self.subTest(want=want, name=name), patch.object(stealth, "LIGHT_OFFSET", offset):
                gd._worn.return_value = worn
                self.assertEqual(nighttint.carriers(gd, offset), bytes((want, 0, 0, 0)))
                self.assertEqual(stealth.carried_light(gd, 0), name)

    def test_the_widest(self):
        """A lantern's over the Crystal Sword's; of two as wide, the blue-white one."""
        gd = Mock()
        gd.combatant_creature.side_effect = lambda thing: 0 if thing == 0 else None
        gd.creature.return_value = bytes(game.CREATURE_STATUS + 1)
        sword = (0, item(HAND, gearlight.CRYSTAL_SWORD), WEAPON)
        ring = (2, item(game.FINGERS[0], obj=ravitems.own_object(gearlight.LIGHT_OF_DAWN)), None)
        for worn, want in (([sword], 7), ([sword, self.FIRE], 7), ([sword, self.RUBY], 2), ([self.RUBY, ring], 8)):
            gd._worn.return_value = worn
            self.assertEqual(nighttint.carriers(gd, 20000), bytes((want, 0, 0, 0)))

    def test_a_foe(self):
        """A foe that wields one, not one that only carries it (in the sequel too)."""
        for sequel in (False, True):
            layout = npclights.RAV_THING if sequel else npclights.SL_THING
            rec, member, gd = bytearray(game.CREATURE_SIZE), bytearray(game.CREATURE_SIZE), Mock(ds=0)
            struct.pack_into("<h", rec, 0, 5)
            rec[game.CREATURE_STATUS], rec[game.CREATURE_SIDE], member[game.CREATURE_SIDE] = 1, 2, 1
            gd.creature.side_effect = lambda index: bytes(rec if index else member)
            gd.combatants.return_value = {0: 0, 9: 20}
            gd.guest.read.return_value = bytes([36])
            with patch.object(worldlights, "listed", lambda *_: {0, 9}):
                for slot, want in ((HAND, {9: (1, 24)}), (PACK, {})):
                    gd._worn.return_value = [(0, item(slot, power=2), WEAPON)]
                    with self.subTest(sequel=sequel, slot=slot):
                        self.assertEqual(nighttint.bearers(gd, sequel, 20000 if sequel else 0), want)


if __name__ == "__main__":
    unittest.main()
