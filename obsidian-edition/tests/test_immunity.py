"""immunity.py: why a spell does nothing to its target (the games' immunity tests, before any saving
throw), as the dice log says it. Played 2026-12-08 (playtest/logs/2026-12-08-spell-immunity-lines.md)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import game, immunity  # noqa: E402

# spell: (flags +11h, effect +19h, kinds +1Ah, level), as Shattered Lands' records have them
SPELLS = {30: (0x4204, 34, 0, 3), 31: (0x4200, 34, 0, 3), 40: (0x4204, 10, 0, 4), 3: (0xC040, 0, 0x304, 1),
          1: (0xFF49, 0, 0x202, 1), 21: (0x410A, 17, 0, 2), 37: (0x744A, 47, 0, 3), 139: (0x7148, 0, 0x8200, 0),
          155: (0xFF4B, 49, 0, 0), 119: (0x4000, 35, 0xA01, 4), 202: (0x0004, 0, 0, 6)}


class Gd:
    """A game: combatant N is creature N, RACES and SCORES (STR..CHA) by creature, CLASSES ((class, level), ...),
    EFFECTS (owner, id, amount)."""
    def __init__(self, races, scores=None, classes=None, effects=()):
        self.races, self._effects = races, effects
        self.scores = scores or [[12] * 6 for _ in races]
        self.classes = classes or [() for _ in races]

    def combatant_creature(self, combatant):
        return combatant if 0 <= combatant < len(self.races) else None

    def sheet(self, creature):
        return bytes(game.SHEET_RACE) + bytes([self.races[creature]]) + bytes(game.SHEET_SIZE)

    def creature(self, creature):
        return bytes(game.CREATURE_ABILITIES) + bytes(self.scores[creature]) + bytes(0x20)

    def class_level(self, creature, cls):
        return next((level for c, level in self.classes[creature] if c == cls), 0)

    def effects(self):
        return [game.Effect(owner, owner, effect) for owner, effect, _ in self._effects]

    def effect_amount(self, owner, effect):
        return next((amount for o, e, amount in self._effects if o == owner and e == effect), None)

    def spell_record(self, spell):
        flags, effect, kinds, _ = SPELLS.get(spell, (0, 0, 0, 1))
        rec = bytearray(game.SPELL_SIZE)
        rec[0x11:0x13] = flags.to_bytes(2, "little")
        rec[0x19] = effect
        rec[0x1A:0x1C] = kinds.to_bytes(2, "little")
        return bytes(rec)

    def spell_level(self, spell):
        return SPELLS.get(spell, (0, 0, 0, 1))[3]

    def spell_name(self, spell):
        return {40: "Charm Monster", 202: "Heal"}.get(spell, f"spell {spell}")


class ImmunityTests(unittest.TestCase):
    def setUp(self):
        immunity.RULES = immunity.SL

    def tearDown(self):
        immunity.RULES = immunity.SL

    def test_nothing(self):
        gd = Gd([1, 9])
        self.assertIsNone(immunity.reason(gd, 30, 0))
        self.assertIsNone(immunity.reason(gd, 31, 1))  # (Hold Undead on the undead: their save, or the level rule's)
        self.assertIsNone(immunity.reason(gd, 30, 5))  # (no creature)

    def test_hold_undead_living(self):
        self.assertEqual(immunity.reason(Gd([1]), 31, 0), "is not undead")

    def test_free_action(self):
        """Free Action and Protection from Paralysis keep Paralyzed and Slowed off (played: Hold Person, no save)."""
        gd = Gd([1, 1], effects=((0, 21, 0), (1, 29, 0)))
        self.assertEqual(immunity.reason(gd, 30, 0), "has Free Action: can't be Paralyzed")
        self.assertEqual(immunity.reason(gd, 37, 1), "has Prot Paralysis: can't be Slowed")
        self.assertIsNone(immunity.reason(gd, 40, 0))  # (a charm isn't a hold)

    def test_high_wis_int(self):
        """WIS 19+ shrugs off mind-affecting spells up to WIS - 18 (played: WIS 20 and Hold Person 2nd, WIS 21
        and the 3rd), INT the illusions."""
        gd = Gd([1, 1, 1], scores=[[12, 12, 12, 12, 21, 12], [12, 12, 12, 12, 20, 12], [12, 12, 12, 20, 12, 12]])
        self.assertEqual(immunity.reason(gd, 30, 0),
                         "has WIS 21: immune to mind-affecting spells of the 3rd level or lower")
        self.assertIsNone(immunity.reason(gd, 30, 1))  # (3rd level, WIS 20: only up to the 2nd)
        self.assertEqual(immunity.reason(gd, 21, 2), "has INT 20: immune to illusions of the 2nd level or lower")

    def test_globe(self):
        gd = Gd([1], effects=((0, 26, 0),))
        self.assertIn("Minor Globe", immunity.reason(gd, 30, 0))
        self.assertIn("Minor Globe", immunity.reason(gd, 139, 0))  # (Disintegrate)
        self.assertIsNone(immunity.reason(gd, 40, 0))  # (4th level)

    def test_undead(self):
        gd = Gd([9])
        self.assertEqual(immunity.reason(gd, 40, 0), "is undead: immune to Charm Monster")
        self.assertEqual(immunity.reason(gd, 3, 0), "is undead: immune to draining")
        self.assertEqual(immunity.reason(gd, 119, 0), "is undead: immune to poison")
        self.assertEqual(immunity.reason(gd, 202, 0), "is undead: immune to Heal")  # (Heal's record: bit 4 of 26h)

    def test_fire_cleric(self):
        """A fire cleric (class 3) of the 5th level takes nothing from fire (played: Burning Hands on one)."""
        gd = Gd([1, 1], classes=[((3, 5),), ((3, 4),)])
        self.assertIn("fire cleric", immunity.reason(gd, 1, 0))
        self.assertIsNone(immunity.reason(gd, 1, 1))

    def test_graft(self):
        self.assertEqual(immunity.reason(Gd([1], effects=((0, 49, 0),)), 155, 0), "has a grafted weapon already")

    def test_sequel(self):
        """The sequel's numbers: Free Action 41, Immune to Paralysis 48 (Paralyzed 69), Spell Invulnerability 55
        by its amount, Absorbing Spells 92; no Minor Globe (26) or fire clerics."""
        immunity.RULES = immunity.RAV
        global SPELLS
        saved = dict(SPELLS)
        try:
            SPELLS[30] = (0x4204, 69, 0, 3)
            gd = Gd([1, 1, 1, 1], effects=((0, 41, 0), (1, 55, 4), (2, 92, 0), (3, 26, 0)))
            self.assertTrue(immunity.reason(gd, 30, 0).startswith("has "))
            self.assertIn("(spells under the 4th level)", immunity.reason(gd, 30, 1))
            self.assertIsNotNone(immunity.reason(gd, 30, 2))
            self.assertIsNone(immunity.reason(gd, 30, 3))
            self.assertEqual(immunity.reason(Gd([9]), 202, 0), "is undead: immune to Heal")
        finally:
            SPELLS.clear()
            SPELLS.update(saved)

    def test_sequel_only_the_undead(self):
        """The sequel's Control Undead and Return to the Earth, marked 400h, leave the living alone. 40h is a spell that
        can be dodged, such as Fireball."""
        immunity.RULES = immunity.RAV
        SPELLS[82] = (0x4600, 68, 0, 7)
        SPELLS[27] = (0x4040, 255, 8, 3)
        try:
            self.assertEqual(immunity.reason(Gd([1]), 82, 0), "is not undead")
            self.assertIsNone(immunity.reason(Gd([9]), 82, 0))
            self.assertIsNone(immunity.reason(Gd([1]), 27, 0))
        finally:
            del SPELLS[82], SPELLS[27]

    def test_sequel_spells_past_255(self):
        """Codex #702: the sequel's Id Insinuation (261) is Paralyzed (69): a Free Action target says so."""
        immunity.RULES = immunity.RAV
        SPELLS[261] = (0x4204, 69, 0, 0)
        try:
            gd = Gd([1, 1], effects=((0, 41, 0),))
            self.assertTrue(immunity.reason(gd, 261, 0).startswith("has "))  # (Free Action, by the sequel's names)
            self.assertIsNone(immunity.reason(gd, 261, 1))
            self.assertIsNone(immunity.reason(gd, -1, 0))
        finally:
            del SPELLS[261]


if __name__ == "__main__":
    unittest.main()
