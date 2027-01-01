"""The dice call and the kit's own die use consecutive records in the same spell frame."""
import struct
import unittest

from test_dicelog import FakeGuest, entry, make_game, raw_for, words
from dsloader import dicelog, game, kits, ravlog


class CureTests(unittest.TestCase):
    wake = False
    line = "Cure Light Wounds: 1d8 = [2] + 1d8 Lifebinder"

    def setUp(self):
        if self.wake:
            self.addCleanup(ravlog.restore_layout)
            self.log = ravlog.RavDiceLog(FakeGuest())
            self.log.game = ravlog.RavGameData(self.log.guest, 0x4000, 0)
        else:
            self.log = make_game()
        g = self.log.game
        g.combatant_creature = lambda c: c
        g.outdoors = lambda c: False
        g.kit_ids = lambda c: [kits.LIFEBINDER] if c in (0, 1) else []
        g.spell_name = lambda s: "Cure Light Wounds" if s == kits.CURE_LIGHT else "Blood Flow"

    def pair(self, caster=0, face=5, seq=10, blood=False):
        frame = words(0, 0, 2, caster, 0, 0, kits.BLOOD_FLOW if blood else kits.CURE_LIGHT)
        code = dicelog.SPELL_HANDLER_RETURNS[0 if self.wake else 3][0]
        n, sides = (2, 6) if blood else (1, 8)
        base = entry(raw_for(2, sides), dicelog.DICE_SITE, words(0, 0, n, sides), frame, parent_code=code)
        extra = entry(face, kind=16, frame=frame, bp=base.parent_bp)
        base.seq, extra.seq = seq, (seq + 1) & 0xffff
        return base, extra

    def test_two_healers_and_an_ordinary_cure(self):
        events = (*self.pair(seq=65535), *self.pair(1, 7, 1), self.pair(2, seq=3)[0])
        self.assertEqual([line for e in events for line in self.log.describe(e)], [
            self.line + " = [5]", self.line + " = [7]", "Cure Light Wounds: 1d8 = [2] = 2"])

    def test_serious_wounds_keeps_the_spells_plus_one(self):
        frame = words(0, 0, 2, 0, 0, 0, kits.CURE_SERIOUS)
        code = dicelog.SPELL_HANDLER_RETURNS[1 if self.wake else 0][0]
        rolls = [entry(raw_for(i, 8), dicelog.DICE_SITE, words(0, 0, 2, 8), frame, parent_code=code)
                 for i in (3, 6)]
        self.log.game.spell_name = lambda s: "Cure Serious Wounds"
        rolls[0].seq, rolls[1].seq = 1, 2
        extra = entry(4, kind=16, frame=frame, bp=rolls[1].parent_bp)
        extra.seq = 3
        line = "Cure Serious Wounds: 2d8 = [3 + 6] +1"
        self.assertEqual([s for e in rolls for s in self.log.describe(e)], [])
        self.assertEqual(self.log.flush(0.1), [])
        self.assertEqual(self.log.describe(extra, now=0.2), [line + " + 1d8 Lifebinder = [4]"])
        self.log.game.kit_ids = lambda c: [kits.HEALER]
        self.assertEqual([s for e in rolls for s in self.log.describe(e)], [line + " +2 Healer = 12"])

    def test_missing_or_wrong_die(self):
        base, die = self.pair()
        old = [self.line + " (the kit's die)"]
        self.assertEqual(self.log.describe(base) + self.log.flush(2), old)
        self.assertEqual(self.log.describe(die, True), [])
        wrong_frame = self.pair()[1]
        wrong_frame.bp += 2
        for bad in (self.pair(1)[1], self.pair(seq=11)[1], wrong_frame, self.pair(blood=True)[1],
                    self.pair(face=0)[1], self.pair(face=9)[1]):
            self.assertEqual(self.log.describe(base) + self.log.describe(bad), old)
        self.assertEqual(self.log.describe(base) + self.log.describe(base) + self.log.describe(die),
                         old + [self.line + " = [5]"])

    def test_blood_flow(self):
        first = self.pair(seq=9, blood=True)[0]
        for face, ending in ((6, " = [6]"), (7, " (the kit's die)")):
            events = (first, *self.pair(face=face, blood=True))
            self.assertEqual([line for e in events for line in self.log.describe(e)],
                             ["Blood Flow: 2d6 = [2 + 2] + 1d6 Lifebinder" + ending])

    def test_one_hp_short(self):
        log = self.log
        mem = bytearray(game.CREATURE_SIZE)
        mem[game.CREATURE_NAME:game.CREATURE_NAME + 3] = b"Dag"
        sheet = bytearray(game.SHEET_SIZE)
        struct.pack_into("<h", sheet, game.SHEET_MAX_HP, 20)
        log.game.combatants = lambda: {2: 2}
        log.game.creature = lambda index: bytes(mem)
        log.game.sheet = lambda index: bytes(sheet)
        struct.pack_into("<h", mem, 0, 19)
        log.hp_changes(0.5)
        base, die = self.pair()
        lines = log.describe(base, now=1)
        struct.pack_into("<h", mem, 0, 20)
        lines += log.describe(die, now=1.1)
        self.assertEqual(lines, [self.line + " = [5]"])
        self.assertTrue(any("regains 1 " in s for s in log.hp_changes(1.2)))

    def test_regeneration_after_the_cure(self):
        """The cure's points are its dice's, the kit's die among them: the last point missing, a moment later, is the
        CON's (issue 2025)."""
        log, mem, sheet = self.log, bytearray(game.CREATURE_SIZE), bytearray(game.SHEET_SIZE)
        mem[game.CREATURE_NAME:game.CREATURE_NAME + 3] = b"Dag"
        mem[game.CREATURE_ABILITIES + 2] = 22
        struct.pack_into("<h", sheet, game.SHEET_MAX_HP, 60)
        log.game.combatants = lambda: {2: 2}
        log.game.creature = lambda index: bytes(mem)
        log.game.sheet = lambda index: bytes(sheet)

        def now_at(hp, now):
            struct.pack_into("<h", mem, 0, hp)
            return log.hp_changes(now)
        now_at(54, 0.5)
        for e in self.pair(face=3):
            log.describe(e, now=1)
        self.assertIn("regains 5 HP from Cure Light Wounds", now_at(59, 1.1)[0])
        self.assertIn("regenerates 1 HP (CON 22)", now_at(60, 1.5)[0])


class WakeCureTests(CureTests):
    wake = True
