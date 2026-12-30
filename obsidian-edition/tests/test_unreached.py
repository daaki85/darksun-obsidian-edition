"""unreached.py: a spell that did nothing to anyone in a fight, or left somebody out, as the dice log says it."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import game, rings, targeting, unreached  # noqa: E402

BURNING_HANDS, COLOR_SPRAY, FIREBALL = 1, 4, 42
RECORDS = {BURNING_HANDS: (6, 0xFF), COLOR_SPRAY: (6, 34), FIREBALL: (1, 0xFF), unreached.BLESS: (1, 7), unreached.AID: (3, 7)}
NAMES = {BURNING_HANDS: "Burning Hands", COLOR_SPRAY: "Color Spray", unreached.BLESS: "Bless", unreached.AID: "Aid"}


class Gd:
    """A fight: things 0 to 2 are the party, 9 an enemy; FEET where each stands, turn 0's."""
    def __init__(self):
        self.feet = {0: (0, 0), 1: (100, 0), 2: (200, 0), 9: (116, 0)}
        self.turn, self.active, self.fighting = 0, [], True

    def in_combat(self):
        return self.fighting

    def whose_turn(self):
        return self.turn

    def combatants(self):
        return {thing: thing for thing in self.feet}

    def in_party(self, who):
        return who < 3

    def combatant_name(self, who):
        return {0: "Kai", 1: "Jenna", 2: "Lisk", 9: "Slig"}[who]

    def effects(self):
        return [game.Effect(who, 0, effect) for who, effect in self.active]

    def spell_record(self, spell):
        rec = bytearray(game.SPELL_SIZE)
        rec[unreached.KIND_AT], rec[unreached.EFFECT_AT] = RECORDS[spell]
        return bytes(rec)

    def spell_damage(self, spell):
        return game.SpellDamage(1 if spell in (BURNING_HANDS, FIREBALL) else 0, 0, 0, 1, 0, 3)

    def spell_name(self, spell):
        return NAMES[spell]


class UnreachedTests(unittest.TestCase):
    def setUp(self):
        self.gd, self.log = Gd(), unreached.Unreached()
        for patch in (mock.patch.object(targeting, "feet", lambda gd, thing: gd.feet[thing]),
                      mock.patch.object(rings, "enemies", lambda gd: [9])):
            patch.start()
            self.addCleanup(patch.stop)

    def after(self, seconds):
        return self.log.update(self.gd, 100.0 + seconds)

    def test_a_cone_that_reaches_nobody(self):
        self.assertEqual(self.log.cast(self.gd, 0, BURNING_HANDS, 9, 100.0), [])
        self.assertEqual(self.after(1), [])
        self.gd.turn = 9
        self.assertEqual(self.after(0.1), [])  # (too soon to know)
        self.assertEqual(self.after(0.4), ["    Burning Hands hurts nobody"])
        self.assertEqual(self.after(9), [])

    def test_a_cone_that_reaches_somebody(self):
        self.log.cast(self.gd, 0, BURNING_HANDS, 9, 100.0)
        self.log.rolled(BURNING_HANDS)
        self.assertEqual(self.after(9), [])

    def test_a_cone_of_an_effect(self):
        """Color Spray thrown too far took the spell and the turn with no line at all (2026-12-28)."""
        self.log.cast(self.gd, 0, COLOR_SPRAY, 9, 100.0)
        self.assertEqual(self.after(9), ["    Color Spray affects nobody"])
        self.log.cast(self.gd, 0, COLOR_SPRAY, 9, 100.0)
        self.gd.active.append((9, 34))  # (taken with no saving throw: a foe of the caster's level or lower)
        self.assertEqual(self.after(9), [])
        self.gd.active.clear()
        self.log.cast(self.gd, 0, COLOR_SPRAY, 9, 100.0)
        self.log.rolled(COLOR_SPRAY)  # (a saving throw)
        self.assertEqual(self.after(9), [])

    def test_a_cone_that_ends_the_fight(self):
        """Nobody near: the fight ended at the cast, and Color Spray's slot went with no line (Codex, 2026-12-30)."""
        for spell, line in ((COLOR_SPRAY, "    Color Spray affects nobody"), (BURNING_HANDS, "    Burning Hands hurts nobody")):
            self.gd.fighting = True
            self.log.cast(self.gd, 0, spell, 9, 100.0)
            self.gd.fighting = False
            self.assertEqual(self.after(0.1), [])
            self.assertEqual(self.after(0.4), [line])
            self.assertEqual(self.after(0.5), [])

    def test_the_last_foe_taken_as_the_fight_ends(self):
        self.log.cast(self.gd, 0, COLOR_SPRAY, 9, 100.0)
        self.gd.active.append((9, 34))
        self.assertEqual(self.after(0.1), [])
        self.gd.active.clear()  # (a fight's end takes the effects off)
        self.gd.fighting = False
        self.assertEqual(self.after(0.4), [])

    def test_only_a_cone(self):
        self.log.cast(self.gd, 0, FIREBALL, 9, 100.0)
        self.assertEqual(self.after(9), [])

    def test_aid_beside_an_enemy(self):
        self.log.cast(self.gd, 0, unreached.AID, 1, 100.0)
        self.assertTrue(self.log.holds(unreached.AID, ["    Aid lasts 11 rounds"]))
        self.assertEqual(self.after(9), ["    Aid does nothing for Jenna: an enemy is too close"])

    def test_aid_that_takes(self):
        self.log.cast(self.gd, 0, unreached.AID, 2, 100.0)
        self.assertTrue(self.log.holds(unreached.AID, ["    Aid lasts 11 rounds"]))
        self.gd.active.append((2, 7))
        self.assertEqual(self.after(0), ["    Aid lasts 11 rounds"])

    def test_aid_with_no_reason_known(self):
        self.log.cast(self.gd, 0, unreached.AID, 2, 100.0)
        self.log.holds(unreached.AID, ["    Aid lasts 11 rounds"])
        self.assertEqual(self.after(9), ["    Aid lasts 11 rounds"])

    def test_bless_leaves_out_those_beside_an_enemy(self):
        self.gd.feet[2] = (120, 0)
        self.log.cast(self.gd, 0, unreached.BLESS, 0, 100.0)
        self.assertFalse(self.log.holds(unreached.BLESS, ["    Bless lasts 6 rounds"]))
        self.gd.active.append((0, 7))
        self.assertEqual(self.after(9), ["    Bless leaves out Jenna and Lisk: an enemy is too close"])

    def test_the_next_cast_settles_the_one_before(self):
        self.log.cast(self.gd, 0, unreached.AID, 1, 100.0)
        self.assertEqual(self.log.cast(self.gd, 0, FIREBALL, 9, 100.5), ["    Aid does nothing for Jenna: an enemy is too close"])


if __name__ == "__main__":
    unittest.main()
