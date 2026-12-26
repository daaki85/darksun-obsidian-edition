"""seamless.py: a picture made bigger out of its own pieces."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import calendarboard, seamless


class SeamlessTests(unittest.TestCase):
    def setUp(self):
        rng = random.Random(1)
        self.picture = [[(rng.randrange(256), y, x) for x in range(60)] for y in range(20)]

    def test_size_and_kept_ends(self):
        for width in (60, 61, 100, 230):
            out = seamless.widen(self.picture, width, 9, 7)
            self.assertEqual({len(row) for row in out}, {width})
            for row, was in zip(out, self.picture):
                self.assertEqual((row[:9], row[-7:]), (was[:9], was[-7:]))
                self.assertLessEqual(set(row), set(was))  # (its own pixels, in their own rows)
        self.assertEqual(seamless.deepen(self.picture, 20), self.picture)

    def test_a_repeating_pattern_shows_no_join(self):
        rows = [[((x + y) % 6 * 40, 0, 0) for x in range(60)] for y in range(20)]
        for out, wide in ((seamless.widen(rows, 96), 96), (seamless.widen(rows, 150), 150)):
            self.assertEqual(out, [[((x + y) % 6 * 40, 0, 0) for x in range(wide)] for y in range(20)])

    def test_the_parchment_has_a_burnt_edge_and_no_stone(self):
        light, dark, stone = (255, 203, 166), (105, 34, 15), (60, 60, 90)
        paper = [[light] * 40 for _ in range(40)]
        paper[0][0] = stone
        paper[5][0] = dark
        sheet = calendarboard._burn(calendarboard._paper(paper))
        self.assertNotIn(stone, sum(sheet, []))
        for y, row in enumerate(sheet):
            for x, pixel in enumerate(row):
                beside = [sheet[v][u] if 0 <= u < 40 and 0 <= v < 40 else None
                          for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
                if pixel and None in beside:
                    self.assertEqual(pixel, dark)


if __name__ == "__main__":
    unittest.main()
