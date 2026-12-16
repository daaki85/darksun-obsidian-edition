"""Codex's #916: the Quests view's filter finds an open quest by its progress line as drawn
("Done so far: 2 of 3"); a finished one, or one with no progress line, isn't found by it."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import quests
from test_quests import state


class ProgressFilterTests(unittest.TestCase):
    def test_progress_found(self):
        s = state(616, 596)
        for wanted in ("2 of 3", "DONE SO FAR", "done so far: 2"):
            with self.subTest(wanted=wanted):
                made, open_, finished = quests.rows(s, wanted=wanted)
                self.assertEqual((open_, finished), (1, 0))
                self.assertIn("  Done so far: 2 of 3", [line for _k, line in made])
        self.assertEqual(quests.rows(s, wanted="TYNAN")[1:], (1, 0))
        self.assertEqual(quests.rows(s, wanted="1 of 3")[1:], (0, 0))  # (not the line drawn now)
        self.assertEqual(quests.rows(s, wanted="made whole")[1:], (0, 0))  # (its ending isn't searched while open)

    def test_finished_not_by_progress(self):
        self.assertEqual(quests.rows(state(616, 595, 596, 597), wanted="done so far")[1:], (0, 0))


if __name__ == "__main__":
    unittest.main()
