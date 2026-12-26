"""Geometry is identical in both games, including the opposite sides of a seam."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import terrain


class Terrain(unittest.TestCase):
    def test_all_edges_join_and_reverse(self):
        for game in ("sl", "wotr"):
            for bank, pairs in terrain.PAIRS.items():
                choices = list(terrain.brushes(bank))[2:]
                for i in range(len(pairs)):
                    with self.subTest(game=game, bank=bank, pair=i):
                        start = 20 + 14*i
                        edits = {}
                        terrain.edges(game, bank, choices[i*2], [(2, 2)], edits)
                        self.assertEqual(len(edits), 9)
                        for pos, mask in [((1, 1), 8), ((2, 1), 12), ((3, 1), 4),
                                          ((1, 2), 10), ((3, 2), 5),
                                          ((1, 3), 2), ((2, 3), 3), ((3, 3), 1)]:
                            self.assertEqual(edits[pos][2]["tile"], start + mask)
                        full = edits[2, 2][2]["tile"]
                        terrain.edges(game, bank, choices[i*2], [(3, 2)], edits)
                        self.assertEqual(edits[3, 2][2]["tile"], full)
                        terrain.edges(game, bank, choices[i*2+1], [(2, 2), (3, 2)], edits)
                        self.assertEqual({r[2]["tile"] for r in edits.values()}, {full+1})

    def test_rectangle_generator_overwrites_only_inside(self):
        for game, tile in [("sl", 67), ("wotr", 63)]:
            layout = dict(game=game, tiles=[[4, 5, 2, 1], [5, 5, 2, 1]])
            cells = ((x, 5) for x in (5, 6))
            terrain.paint(layout, "tiles", cells, None, "shore", "Rose sand on Silt")
            rows = {(x, y): value for x, y, *value in layout["tiles"]}
            self.assertEqual(rows[4, 5], [2, 1])
            for x in (5, 6):
                self.assertEqual(rows[x, 5], [{"art": "grey-isles/shore", "tile": tile}])

    def test_sl_shore_keeps_rim_numbers(self):
        from dsloader import islesart
        numbers = islesart.tile_numbers("sl", islesart.DONORS["shore"])
        for offset, brush in enumerate(list(terrain.brushes("shore"))[2:]):
            edits = {}
            terrain.edges("sl", "shore", brush, [(4, 5)], edits)
            n = edits[4, 5][2]["tile"]
            self.assertEqual(n, 67 + offset)
            self.assertIn(n, numbers)

    def test_no_wrap_or_damage_to_other_edits(self):
        edits = {(1, 0): [1, 0, 2, 44], (0, 1): [0, 1, {"game": "sl", "area": 2, "tile": 3}]}
        terrain.edges("sl", "shore", "Rose sand on Silt", [(0, 0)], edits)
        self.assertEqual(edits[1, 0], [1, 0, 2, 44])
        self.assertEqual(edits[0, 1][2]["game"], "sl")
        self.assertEqual(set(edits), {(0, 0), (0, 1), (1, 0), (1, 1)})
        with self.assertRaises(ValueError):
            terrain.paint({}, "tiles", [(127, 97)], [], "market", terrain.STAMP)
