"""Codex's #927 and #928, Wake of the Ravager.

#927: a party loaded at day 370 with an earlier Loader's day-365 birthday in its age, watched to day 375 (a
natural year), then moved on three days at once (a jump past NATURAL_JUMP), lost the old year's credit: the
watch began again at day 378, where the old and new years agree, so natural_years fell from 2 to 1 and Restore
Youth took a lived year back as magic's. The same party moving on keeps the credit; another party does not.

#928: Mystic Shield kept Minor Globe's 1d1 duration die, a round more than its "1 round per level"."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import aging, dicelog, game, ravhigh, ravlog, ravspells  # noqa: E402
import test_ravlog  # noqa: E402

DAY = 86400


class OldYearCreditTests(unittest.TestCase):
    def setUp(self):
        self.base = test_ravlog.AgingTests("test_aging_ported")
        self.addCleanup(ravlog.restore_layout)

    def _watch(self, log, days):
        for day in days:
            log.game.clock = day * DAY
            log._aging_pass()

    def _cast_restore_youth(self, log):
        record = bytearray(dicelog.Entry.SIZE)
        struct.pack_into("<H", record, 6, ravspells.RESTORE_YOUTH)
        struct.pack_into("<HHH", record, 20, 0, 0, ravspells.RESTORE_YOUTH)
        struct.pack_into("<H", record, 184, dicelog.KIND_CAST)
        return log.describe(dicelog.Entry.parse(bytes(record)))

    def _loaded_at_370(self):
        g, log = self.base.make()
        log.game.clock = 370 * DAY  # (an old save: the first look begins the watch here)
        log._aging_pass(), log._aging_pass()
        self.assertEqual(aging.natural_years(log.game), 1)  # (day 365's, on the old year)
        self._watch(log, range(371, 376))  # (day 375: the new year's first)
        self.assertEqual(aging.natural_years(log.game), 2)
        return g, log

    def test_three_day_jump_keeps_the_credit(self):
        g, log = self._loaded_at_370()
        age = g.mem[self.base.SHEETS + game.SHEET_AGE]
        self._watch(log, (378, 378))  # (a jump: an unsteady look, then a steady one)
        self.assertEqual(aging.natural_years(log.game), 2)
        lines = self._cast_restore_youth(log)
        self.assertFalse(any("grows younger" in line for line in lines), lines)
        self.assertEqual(g.mem[self.base.SHEETS + game.SHEET_AGE], age)

    def test_day_740_four_day_jump(self):
        g, log = self.base.make()
        log.game.clock = 740 * DAY
        log._aging_pass(), log._aging_pass()
        self.assertEqual(aging.natural_years(log.game), 2)
        self._watch(log, range(741, 751))
        self.assertEqual(aging.natural_years(log.game), 3)
        self._watch(log, (754, 754))
        self.assertEqual(aging.natural_years(log.game), 3)

    def test_another_party_starts_again(self):
        g, log = self._loaded_at_370()
        c = self.base.CREATURES
        g.mem[c + game.CREATURE_NAME:c + game.CREATURE_NAME + 7] = b"Someone"  # (another save's party)
        self._watch(log, (378, 378))
        self.assertEqual(aging.natural_years(log.game), 1)  # (its own clock's year alone)

    def test_clock_back_starts_again(self):
        g, log = self._loaded_at_370()
        self._watch(log, (372, 372))  # (an earlier save of theirs)
        self.assertEqual(log.game.old_year_clock, 372 * DAY)

    def test_new_party_control(self):
        g, log = self.base.make()
        log.game.clock = 360 * DAY
        log._aging_pass(), log._aging_pass()
        self._watch(log, range(361, 376))
        self._watch(log, (378, 378))
        self.assertEqual(aging.natural_years(log.game), 1)


class MysticShieldTimeTests(unittest.TestCase):
    def test_one_round_a_level(self):
        def rec(n):
            return bytes((n + i) & 0xFF for i in range(32)) + b"X".ljust(41, b"\0")
        chunks = {("DATA", n): rec(n) for n in range(320)}
        shield = ravhigh.record(chunks, ravhigh.MYSTIC_SHIELD)
        iron = ravhigh.record(chunks, ravhigh.IRON_BODY)
        self.assertEqual(shield[4:9], bytes((0x10, 1, 0, 60, 0)))  # (no dice: 1 round a level, as Iron Body's)
        self.assertEqual(shield[4:9], iron[4:9])
        self.assertEqual(shield[0x0C], ravhigh.TOUCH)


if __name__ == "__main__":
    unittest.main()
