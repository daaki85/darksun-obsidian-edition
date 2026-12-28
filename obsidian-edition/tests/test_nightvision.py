"""Night Vision (nightvision.py): who has it, the other thieves' and the rangers' roll at the start of a fight in the dark, and what
the dice log and the chance to hit make of it. The helpers' side: test_unseen_helpers and test_continual_lanterns."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import daynight, dicelog, game, kits, nightvision, ravlog, worldlights  # noqa: E402
from test_dicelog import make_game  # noqa: E402

DARK = daynight.DN_NIGHT | daynight.DN_DARK
HUMAN, ELF = game.HUMAN, 3
FIGHTER, DRUID, RANGER = 9, 5, 13


class Party:
    """Four members: (race, classes, kits, WIS, status) each, or None."""

    def __init__(self, *members):
        self.members = list(members) + [None] * (game.PARTY_SIZE - len(members))
        self.fight = False

    def in_combat(self):
        return self.fight

    def class_awake(self, member, classes):
        return self.members[member] is not None and any(c in classes for c in self.members[member][1])

    def sheet(self, member):
        if self.members[member] is None:
            return b""
        out = bytearray(game.SHEET_SIZE)
        out[game.SHEET_RACE] = self.members[member][0]
        return bytes(out)

    def kit_ids(self, member):
        return self.members[member][2]

    def creature(self, member):
        out = bytearray(0x3A)
        out[game.CREATURE_ABILITIES + nightvision.WIS] = self.members[member][3]
        out[game.CREATURE_STATUS] = self.members[member][4]
        return bytes(out)

    def creature_name(self, member):
        return "Abcd"[member]


def thief(race=HUMAN, kit=(), wis=14, status=0, classes=(game.THIEF,)):
    return race, classes, list(kit), wis, status


class NightVisionTests(unittest.TestCase):
    def look(self, party, bits=DARK, d20=12, vision=None, now=0.0):
        vision = vision or nightvision.NightVision()
        rolls = []
        said = vision.update(party, bits, now, lambda: rolls.append(d20) or d20)
        return vision, said, len(rolls)

    def test_kits_always_see(self):
        """A Shinobi, an Assassin, a Shadowblade and a Stalker, multiclass too, in a fight or not, without a roll; by day nobody is marked."""
        for kit in (kits.SHINOBI, kits.ASSASSIN, kits.SHADOWBLADE, kits.STALKER):
            for classes in ((game.THIEF,), (FIGHTER, game.THIEF), (RANGER,)):
                for fight in (False, True):
                    party = Party(thief(kit=(kit,), classes=classes, wis=3))
                    party.fight = fight
                    vision, said, rolls = self.look(party, d20=20)
                    self.assertEqual((vision.eyes, said, rolls), ({0}, [], 0))
                    self.assertEqual(self.look(party, daynight.DN_NIGHT)[0].eyes, set())
                    self.assertEqual(self.look(Party(thief(race=ELF, kit=(kit,), classes=classes)))[0].eyes, {0})

    def test_the_roll(self):
        """Any other thief and any other ranger: d20 at or under WIS - 2, a 20 never; once a fight, and not before one."""
        for wis, d20, made in ((14, 12, True), (14, 13, False), (14, 1, True), (25, 19, True), (25, 20, False), (3, 1, True), (3, 2, False)):
            for member in (thief(wis=wis), thief(wis=wis, kit=(kits.SWASHBUCKLER,)), thief(wis=wis, classes=(FIGHTER, game.THIEF)),
                           thief(wis=wis, classes=(RANGER,)), thief(wis=wis, classes=(16, 1), kit=(kits.SEEKER,))):
                with self.subTest(wis=wis, d20=d20, member=member):
                    party = Party(member)
                    vision, said, rolls = self.look(party, d20=d20)
                    self.assertEqual((vision.eyes, said, rolls), (set(), [], 0))
                    party.fight = True
                    vision, said, rolls = self.look(party, d20=d20, vision=vision, now=0.1)
                    self.assertEqual((vision.eyes, rolls, len(said)), ({0} if made else set(), 1, 1))
                    vision, said, rolls = self.look(party, d20=1, vision=vision, now=9.0)
                    self.assertEqual((vision.eyes, said, rolls), ({0} if made else set(), [], 0))

    def test_who_does_not_roll(self):
        party = Party(thief(race=ELF), thief(classes=(DRUID, FIGHTER)), thief(status=4))
        party.fight = True
        vision, said, rolls = self.look(party)
        self.assertEqual((vision.eyes, said, rolls), (set(), [], 0))
        party.members[2] = thief(status=0)  # (up again: now)
        self.assertEqual(self.look(party, vision=vision, now=1.0)[0].eyes, {2})

    def test_when(self):
        """Night falling on a fight; a new fight; a flag down for a moment only; a game loading."""
        party = Party(thief())
        party.fight = True
        vision, said, rolls = self.look(party, bits=0)
        self.assertEqual(rolls, 0)
        self.assertEqual(self.look(party, vision=vision, now=1.0)[2], 1)
        party.fight = False
        self.look(party, vision=vision, now=2.0)
        party.fight = True  # (within FIGHT_OVER)
        self.assertEqual(self.look(party, vision=vision, now=2.5)[2], 0)
        party.fight = False
        self.look(party, vision=vision, now=3.0)
        self.look(party, vision=vision, now=5.1)
        party.fight = True
        self.assertEqual(self.look(party, vision=vision, now=5.2, d20=19)[2], 1)
        self.assertEqual(vision.eyes, set())
        vision.loading(True)
        self.assertEqual(self.look(party, vision=vision, now=6.0)[2], 0)
        vision.loading(False)
        self.assertEqual(self.look(party, vision=vision, now=7.0)[2], 1)

    def test_the_line(self):
        party = Party(thief())
        party.fight = True
        self.assertEqual(self.look(party, d20=9)[1],
                         ["A uses Night Vision: d20 = 9, needs 12 or less (WIS 14 - 2) -> sees in the dark this fight"])
        self.assertEqual(self.look(party, d20=13)[1],
                         ["A uses Night Vision: d20 = 13, needs 12 or less (WIS 14 - 2) -> can't see in the dark this fight"])

    def test_to_hit(self):
        """The dice log's working and the chance to hit leave the penalty out for one who sees, and only for it."""
        sheet = bytes(game.SHEET_RACE) + bytes((HUMAN,))
        for bits in (DARK, DARK | daynight.DN_STARLIGHT):
            self.assertIsNone(daynight.night_to_hit(sheet, bits, False, True))
            self.assertIsNotNone(daynight.night_to_hit(sheet, bits))
        log = make_game()
        log.day_night = DARK
        self.assertEqual(log._night_hit(0, 0, 5), ("moonlight", -1))
        log.night_vision.eyes = {0}
        self.assertIsNone(log._night_hit(0, 0, 5))

    def test_in_both_passes(self):
        for log in (dicelog.DiceLog, ravlog.RavDiceLog):
            names = [s.name for s in log.PASS]
            self.assertLess(names.index("kit_tick"), names.index("night_vision"))
            self.assertIn("night_vision_load", names)

    def test_the_mark(self):
        """The helpers' bit is the Loader's, clear of the lights' kinds and of the other marks."""
        with open(os.path.join(os.path.dirname(dicelog.__file__), "..", "dos", "light_sizes.inc"), encoding="utf-8") as f:
            equs = {k: int(v, 16) for k, v in re.findall(r"^(\w+)\s+equ\s+(0x\w+)", f.read(), re.M)}
        self.assertEqual((equs["NIGHT_EYES"], equs["LIT_BITS"]), (worldlights.NIGHT_EYES, worldlights.MARKS))
        marked = worldlights.with_lit(worldlights.EMPTY, {0}, (), {0, 2})
        self.assertEqual((marked[0], marked[4]), (0xA0, 0x20))
        self.assertGreater(worldlights.NIGHT_EYES, max(worldlights.reach()))


if __name__ == "__main__":
    unittest.main()
