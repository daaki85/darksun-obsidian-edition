"""Codex's #909 in the sequel: a birthday passed while a write is refused part way (the second member's
age, after the first's; both born on 1 Dominary here): no one a year older, and the next look passes it
for both, once."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import aging, game, tyrcalendar
from dsloader.guestmem import WriteRefused
import test_ravlog


class SequelYearTests(unittest.TestCase):
    def setUp(self):
        self.case = test_ravlog.AgingTests()
        self.addCleanup(self.case.tearDown)

    def test_refused_then_whole(self):
        S = test_ravlog.AgingTests.SHEETS
        self.enterContext(mock.patch.object(tyrcalendar, "birthday", return_value=1))
        B = tyrcalendar.birthday_clock(1, True)
        for member in (0, 1):
            with self.subTest(refused_at=member):
                g, log = self.case.make()  # (the sequel's layout from here: its SHEET_AGE)
                target = S + member * game.SHEET_SIZE + game.SHEET_AGE
                log._aging_pass(), log._aging_pass()
                ages = [g.mem[S + m * game.SHEET_SIZE + game.SHEET_AGE] for m in (0, 1)]
                log.game.clock = B - 10
                log._aging_pass()
                log.game.clock = B + 10
                guest = log.game.guest
                write, refused = guest.write, []

                def refuse(addr, data):
                    if addr == target and not refused:
                        refused.append(addr)
                        raise WriteRefused("refused")
                    write(addr, data)

                with mock.patch.object(guest, "write", side_effect=refuse):
                    with self.assertRaises(WriteRefused):
                        log._aging_pass()
                self.assertEqual(refused, [target])
                self.assertEqual([g.mem[S + m * game.SHEET_SIZE + game.SHEET_AGE] for m in (0, 1)], ages)
                log.game.clock = B + 20
                lines = log._aging_pass()
                self.assertEqual(sum(line.startswith("1 Dominary is") for line in lines), 2, lines)
                self.assertEqual([g.mem[S + m * game.SHEET_SIZE + game.SHEET_AGE] for m in (0, 1)],
                                 [a + 1 for a in ages])
                log.game.clock = B + 30
                self.assertEqual(log._aging_pass(), [])


if __name__ == "__main__":
    unittest.main()
