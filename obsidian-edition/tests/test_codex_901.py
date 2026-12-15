"""Codex's #901: Styr and Tari left part way between the game's numbers and the manual's after a
refused write; a pass then switched the other way also mends them, and other numbers stay alone."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import monsters
from dsloader.guestmem import WriteRefused
from test_monster_retry import MonsterRetryTests


class PartWayTests(MonsterRetryTests):
    test_retry_in_both_directions = None
    test_unrelated_custom_thac0_is_preserved = None

    def refused_at(self, field, manual):
        write = self.log.guest.write

        def refuse(at, data):
            if at == field:
                raise WriteRefused("temporarily unavailable")
            write(at, data)

        with mock.patch.object(self.log.guest, "write", side_effect=refuse):
            self.log._step(lambda: monsters.mend(self.gd, manual), quiet=True)

    def test_switched_back_part_way(self):
        for manual in (True, False):
            for field in self.fields[1:]:
                with self.subTest(manual=manual, refused=field):
                    self.install(self.stock if manual else self.manual)
                    self.refused_at(field, manual)
                    self.assertNotIn(self.values(), (self.stock, self.manual))
                    monsters.mend(self.gd, not manual)
                    self.assertEqual(self.values(), self.stock if manual else self.manual)

    def test_refused_again_on_the_way_back(self):
        """Codex's review of #904: stopped going one way, then stopped again switched back, and then
        a pass with every write let through: the last asked-for numbers, whichever fields the two
        refusals hit (and a third pass the other way after that)."""
        import itertools
        for manual, first, second in itertools.product((True, False), self.fields, self.fields):
            with self.subTest(manual=manual, first=first, second=second):
                self.install(self.stock if manual else self.manual)
                self.refused_at(first, manual)
                self.refused_at(second, not manual)
                monsters.mend(self.gd, not manual)
                self.assertEqual(self.values(), self.stock if manual else self.manual)
                self.refused_at(first, manual)
                monsters.mend(self.gd, manual)
                self.assertEqual(self.values(), self.manual if manual else self.stock)

    def test_not_in_write_order_left_alone(self):
        # (the manual's AC but the game's THAC0, HD and bite: no pass of mend's leaves that)
        for values in ((0, 18, 2, 6, 2), (40, 18, 3, 10, 3), (0, 17, 2, 10, 3)):
            with self.subTest(values=values):
                self.install(values)
                self.assertEqual(monsters.mend(self.gd, True), [])
                self.assertEqual(monsters.mend(self.gd, False), [])
                self.assertEqual(self.values(), values)


del MonsterRetryTests

if __name__ == "__main__":
    unittest.main()
