"""The double spear's twirl and the lotulis' parry as the Loader has them (twoheads.py): its tables' place in the helpers,
who is in them, the attack's line and the chance to hit. The helpers' side: test_cahulaks, test_ravtraits."""

import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

import test_hitchance as th
from dsloader import dicelog, game, hitchance, kits, proficiencies, specialize, twoheads
from test_nighttint import tail_labels
from test_dsclog_drawing import build

DOS = os.path.join(os.path.dirname(HERE), "dos")


class TwoHeadsTests(unittest.TestCase):
    def test_place(self):
        """Each helper's table is where the Loader looks for it."""
        for asm, at in (("dsclog.asm", tail_labels()), ("dsclog2.asm", build(os.path.join(DOS, "dsclog2.asm"))[1])):
            with self.subTest(asm):
                self.assertEqual(at["hd_dull"], at["prof_next"] + proficiencies.WHOLE + len(twoheads.MARK))
                self.assertEqual(at["hd_parry"], at["hd_dull"] + twoheads.PARRY)
                self.assertEqual(at["hd_seen"], at["hd_dull"] + twoheads.SEEN)

    def test_dull(self):
        gd = mock.Mock()
        gd.creature.return_value = bytes([12] * game.CREATURE_SIZE)
        for name, want in (("Kank", True), ("Silt Horror", True), ("Gladiator", False), ("Shadow King", False), ("White Horror", True)):
            gd.creature_name.return_value = name
            self.assertEqual(twoheads.dull(gd, 9), want, name)
            self.assertFalse(twoheads.dull(gd, 2))
        gd.creature_name.return_value = "Guard"
        gd.creature.return_value = bytes([3] * game.CREATURE_SIZE)
        self.assertTrue(twoheads.dull(gd, 9))

    def test_parries(self):
        gd = mock.Mock()
        gd.sheet.return_value = bytes(game.SHEET_SIZE)
        gd.kit_ids.return_value = []
        item = bytearray(game.ITEM_SIZE)
        item[game.ITEM_TYPE:game.ITEM_TYPE + 2] = game.LOTULIS_TYPE.to_bytes(2, "little")
        gd.worn_in.side_effect = lambda creature, slot: [bytes(item)] if slot == game.WEAPON_HANDS[0] else []
        for skill, want in ((specialize.EXPERT, False), (specialize.SPECIAL, True), (specialize.GRAND, True)):
            with mock.patch.object(specialize, "kind_skill", lambda sheet, kind: skill):
                self.assertEqual(twoheads.parries(gd, 9), "lotulis" if want else "")
        item[game.ITEM_TYPE:game.ITEM_TYPE + 2] = game.DOUBLE_SPEAR_TYPE.to_bytes(2, "little")
        with mock.patch.object(specialize, "kind_skill", lambda sheet, kind: specialize.SPECIAL):
            self.assertFalse(twoheads.parries(gd, 9))

    def test_a_swashbucklers_dagger(self):
        """The weapon of choice, held in either hand; never another's dagger, and not with weapon specs switched off."""
        gd, item = mock.Mock(), bytearray(game.ITEM_SIZE)
        item[game.ITEM_TYPE] = game.BONE_DAGGER_TYPE
        for hands in (game.WEAPON_HANDS[:1], game.WEAPON_HANDS[1:2], game.WEAPON_HANDS, ()):
            gd.worn_in.side_effect = lambda creature, slot: [bytes(item)] if slot in hands else []
            for kit, chosen in ((kits.SWASHBUCKLER, "dagger"), (kits.SWASHBUCKLER, "short sword"), (kits.ASSASSIN, "dagger")):
                sheet = bytearray(game.SHEET_SIZE)
                sheet[game.SPEC_SLOTS:game.SPEC_SLOTS + game.SPEC_COUNT] = game.packed_specs([specialize.KINDS.index(chosen) + 1])
                gd.sheet.return_value, gd.kit_ids.return_value = bytes(sheet), [kit]
                want = "dagger" if hands and (kit, chosen) == (kits.SWASHBUCKLER, "dagger") else ""
                self.assertEqual(twoheads.parries(gd, 0), want, (hands, kit, chosen))
                with mock.patch.object(game, "RULES_IN_FORCE", game.RULES_IN_FORCE & ~game.RULE_SPECIALIZE):
                    self.assertEqual(twoheads.parries(gd, 0), "")

    def test_chance(self):
        """The chance to hit counts the parry in melee alone, and the twirl on the attacker."""
        log = th.fight()
        it = log.game.combatant_creature(th.FOE)
        plain = hitchance.predict(log.game, 0, th.FOE)
        heads = log.game.two_heads = twoheads.TwoHeads()
        heads._parry = {it: "lotulis"}
        parried = hitchance.predict(log.game, 0, th.FOE)
        self.assertTrue(plain)
        self.assertEqual([s.need + (not s.missile) for s in plain], [s.need for s in parried])
        self.assertEqual(heads.parry_text(it, "Guard", 3), "AC 4, 1 better as Guard parries with the lotulis = 3")
        heads._parry = {}
        log.game.proficient = proficiencies.Proficiencies()
        log.game.proficient.number = 2
        heads.confused_in = {log.game.combatant_creature(0): 1}
        self.assertEqual([s.need + 1 for s in plain], [s.need for s in hitchance.predict(log.game, 0, th.FOE)])


if __name__ == "__main__":
    unittest.main()
