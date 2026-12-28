"""Reverse Winds (the sequel's priest 8th, 231) in the dice log (dsloader.ravlog): DSCLOG2's marks (RW_NOW and
RW_LAST, a bit a combatant, in its tail at the header's RW_OFF) read by RavDiceLog.in_winds; the THAC0 line's
"-5 Reverse Winds" on a missile from or at a marked combatant (_after_setup, as DSCLOG2's RW_SWING), and the Tab
line's chance to hit made as much worse (_predict, with Symbol of Pain's In Pain on every swing). Played
2026-12-17 (playtest/logs/2026-12-17-ravager-dk-slots.md): a sling shot into the swirl "needs 17+" on Tab and in
the swing's line, 12+ without it."""
import os
import struct
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, hitchance, ravlog, ravspells  # noqa: E402

HDR, TAIL_SEG, RW_AT = 0x20000, 0x3000, 0x100


class FakeGuest:
    def __init__(self, size=0x110000):
        self.mem = bytearray(size)

    def read(self, addr, size):
        return bytes(self.mem[addr:addr + size])

    def write(self, addr, data):
        self.mem[addr:addr + len(data)] = data


class WindsTests(unittest.TestCase):
    def setUp(self):
        self.guest = FakeGuest()
        self.log = ravlog.RavDiceLog(self.guest)
        self.addCleanup(ravlog.restore_layout)
        self.log.tsr_hdr = HDR
        struct.pack_into("<H", self.guest.mem, HDR + ravlog.HDR_LEN, ravlog.RW_HDR_END)
        struct.pack_into("<H", self.guest.mem, HDR + dicelog.TSR_TAIL_SEG, TAIL_SEG)
        struct.pack_into("<H", self.guest.mem, HDR + ravlog.RAV_RW_OFF, RW_AT)
        self.effects = {}
        self.records = {}
        self.fighting = True
        self.log.game = types.SimpleNamespace(fight_on=lambda: self.fighting,
                                              _effect_ids=lambda c: self.effects.get(c, set()),
                                              _first_effect=lambda c, eid: self.records.get((c, eid)),
                                              combatant_creature=lambda c: c, dual_level=lambda c, cls: 10, rules=0)

    def mark(self, combatant, last=False):
        at = TAIL_SEG * 16 + RW_AT + (ravlog.RW_BITS if last else 0) + (combatant >> 3)
        self.guest.mem[at] |= 1 << (combatant & 7)

    def test_marks_this_round_and_last(self):
        self.mark(21)
        self.mark(9, last=True)
        self.assertTrue(self.log.in_winds(21))
        self.assertTrue(self.log.in_winds(9))
        self.assertFalse(self.log.in_winds(0))
        self.assertFalse(self.log.in_winds(None))

    def test_none_out_of_a_fight(self):
        """The shot that starts a fight comes before its first round: the last fight's marks don't count."""
        self.mark(21)
        self.mark(9, last=True)
        self.fighting = False
        self.assertFalse(self.log.in_winds(21))
        self.assertFalse(self.log.in_winds(9))

    def test_older_helper_has_no_marks(self):
        """A helper whose header ends before RW_OFF: nobody is in the winds (its words there aren't RW_OFF)."""
        self.mark(21)
        struct.pack_into("<H", self.guest.mem, HDR + ravlog.HDR_LEN, ravlog.RW_HDR_END - 2)
        self.assertFalse(self.log.in_winds(21))

    def test_missile_into_the_winds(self):
        """Into, out of or within: a missile (the swing's mode, [BP+16h], above 1) from or at a marked one; a
        blow in hand (mode 1) is untouched."""
        self.mark(21)
        missile = types.SimpleNamespace(arg=lambda off: 2)
        blow = types.SimpleNamespace(arg=lambda off: 1)
        self.assertIn(("Reverse Winds", -5), self.log._after_setup(0, 21, missile))
        self.assertIn(("Reverse Winds", -5), self.log._after_setup(21, 0, missile))
        self.assertNotIn(("Reverse Winds", -5), self.log._after_setup(0, 21, blow))
        self.assertNotIn(("Reverse Winds", -5), self.log._after_setup(0, 3, missile))

    def test_missile_into_a_storm(self):
        """A Storm of Vengeance's winds: no missile from or at a creature in them hits, a blow in hand does, and Tab's
        chance leaves the sling out; nothing on a helper without STORM_OFF, whose word there is another's."""
        self.guest.mem[TAIL_SEG * 16 + 0x700 + (21 >> 3)] |= 1 << (21 & 7)
        struct.pack_into("<H", self.guest.mem, HDR + ravlog.RAV_STORM_OFF, 0x700)
        self.assertIsNone(self.log._spoiled(0, 21, 2))
        struct.pack_into("<H", self.guest.mem, HDR + ravlog.HDR_LEN, ravlog.STORM_HDR_END)
        self.assertEqual(self.log._spoiled(0, 21, 2), "Storm of Vengeance")
        self.assertEqual(self.log._spoiled(21, 0, 2), "Storm of Vengeance")
        self.assertIsNone(self.log._spoiled(0, 21, 1))
        self.assertIsNone(self.log._spoiled(0, 3, 2))
        swings = [hitchance.Swing("Shadowseeker", False, 12, thac0=13, ac=1),
                  hitchance.Swing("Leather Sling", True, 12, thac0=13, ac=1)]
        with mock.patch.object(dicelog.DiceLog, "_predict", lambda self, a, t: list(swings)):
            self.assertEqual([s.weapon for s in self.log._predict(0, 21)], ["Shadowseeker"])

    def test_tab_chance(self):
        """Tab's line: the sling 5 worse at a marked target, the blade not; In Pain 4 worse on both."""
        swings = [hitchance.Swing("Shadowseeker", False, 12, thac0=13, ac=1),
                  hitchance.Swing("Leather Sling", True, 12, thac0=13, ac=1)]
        with mock.patch.object(dicelog.DiceLog, "_predict", lambda self, a, t: list(swings)):
            self.assertEqual([s.need for s in self.log._predict(0, 21)], [12, 12])
            self.mark(21)
            self.assertEqual([s.need for s in self.log._predict(0, 21)], [12, 17])
            self.effects[0] = {ravspells.PAIN_EFFECT}
            got = self.log._predict(0, 21)
            self.assertEqual([s.need for s in got], [16, 21])
            self.assertEqual([s.thac0 for s in got], [17, 22])

    def test_tab_chance_with_what_the_routine_works_out(self):
        """Tab's line counts what the sequel's to-hit routine (8599Eh) works out from an effect, as the
        attack's own line does: the target's Life Drained, 2 worse a level; a Berserk's 6 better at 10th
        level; a Soothe's Extra Hit Points 2 worse in melee alone."""
        swings = [hitchance.Swing("Shadowseeker", False, 12, thac0=13, ac=1),
                  hitchance.Swing("Leather Sling", True, 12, thac0=13, ac=1)]
        needs = lambda: [s.need for s in self.log._predict(0, 21)]
        with mock.patch.object(dicelog.DiceLog, "_predict", lambda self, a, t: list(swings)):
            self.records[(21, ravlog.LIFE_DRAINED)] = bytes(8) + bytes((2, 0))
            self.assertEqual(needs(), [16, 16])
            self.records.clear()
            self.effects[0] = {ravlog.BERSERK}
            self.assertEqual(needs(), [6, 6])
            self.effects[0] = {ravlog.EXTRA_HP}
            self.records[(0, ravlog.EXTRA_HP)] = struct.pack("<hhHBBBB", 0, 0, ravlog.SOOTHE, ravlog.EXTRA_HP, 0, 0, 0)
            self.assertEqual(needs(), [14, 12])
        self.assertEqual({(e, n) for e, n, _ in ravlog.HIT_EFFECTS_RAV} - set(ravlog.layout()["HIT_EFFECTS"]), set())  # (and THAC0 the rest)


if __name__ == "__main__":
    unittest.main()
