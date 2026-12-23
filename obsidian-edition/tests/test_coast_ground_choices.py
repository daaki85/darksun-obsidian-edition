"""Cliff ground selection before the editor saves a recast rule."""
import unittest
from unittest.mock import Mock, patch

from dsloader import areacoast as coast


class CoastGroundChoices(unittest.TestCase):
    def choose(self, game, values):
        stock = Mock(game=game)
        layout = {"game": game, "area": 17, "source": 9, "fill": 1}
        grid = bytearray([1]) * (coast.COLS * coast.ROWS)  # walls except the samples
        layout["tiles"] = []
        for row, value in enumerate(values):
            for dy in range(2):
                for x in range(2):
                    y = row * 2 + dy
                    grid[coast.areas.square(x, y)] = value
                    layout["tiles"].append([x, y, 9, 10 * (row + 1) + dy * 2 + x])
        stock.build.return_value = ({("GMAP", 17): grid}, {})
        with patch.object(coast, "rock_ramp", return_value=[2, 3]):
            return coast.grounds(stock, layout)

    def test_walls_do_not_outvote_open_and_blocked_samples(self):
        for game in ("sl", "wotr"):
            with self.subTest(game=game):
                use = self.choose(game, [0, coast.BLOCKED])
                self.assertEqual(use.land, [[9, t] for t in range(10, 14)])
                self.assertEqual(use.low, [[9, t] for t in range(20, 24)])

    def test_a_single_complete_sample_supplies_both_grounds(self):
        for value in (0, coast.BLOCKED):
            with self.subTest(value=value):
                use = self.choose("sl", [value])
                self.assertEqual(use.land, [[9, t] for t in range(10, 14)])
                self.assertEqual(use.low, use.land)

    def test_all_walls_require_explicit_selection(self):
        with self.assertRaisesRegex(ValueError, "Choose the high ground"):
            self.choose("wotr", [])

    def test_outside_stroke_is_rejected_before_build(self):
        with self.assertRaisesRegex(ValueError, "on the map"):
            coast.draw(None, {}, "back", [(-1, 0), (coast.COLS, 1)])
