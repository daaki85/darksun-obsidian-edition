"""The game's dungeon walls, laid again from their rock."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areadungeon, arearecast, areas, art
from dsloader.areadungeon import BLOCKED, FACES, LIT, RIMS, SHADED, SLOPE, SOLID, TOPS, Dungeon

RULE = {"kit": "dungeon", "ramp": list(range(96, 111)), "floor": [83, 84, 85, 86]}


class Lay(unittest.TestCase):
    def setUp(self):
        self.dungeon = Dungeon()
        self.dungeon.dig(10, 10, 21, 19)

    def column(self, x, first, last):
        return [self.dungeon.tile[y][x] for y in range(first, last + 1)]

    def test_a_room_has_a_face_two_sides_and_a_floor_under_the_next_wall(self):
        self.dungeon.lay()
        self.assertIn(tuple(self.column(15, 10, 12)), FACES)
        self.assertEqual(self.column(10, 10, 13), [3, 10, 17, 23])
        self.assertEqual(self.column(21, 10, 13), [8, 15, 21, 25])
        self.assertEqual(self.column(15, 13, 15), [SHADED, SHADED, LIT])
        self.assertIn(self.dungeon.wall[20][15], RIMS)
        self.assertLess(self.dungeon.grid[20][15], BLOCKED)  # the row under the top of the south wall is floor
        self.assertIn(self.dungeon.tile[21][15], TOPS)
        for x, y in ((15, 21), (15, 11), (10, 15)):
            self.assertEqual(self.dungeon.grid[y][x], SOLID)
        self.assertEqual(self.dungeon.grid[15][15], 0)

    def test_a_doorway_slopes_and_shuts_a_column_each_side(self):
        self.dungeon.dig(13, 20, 18, 20)
        self.dungeon.dig(10, 21, 21, 29)
        self.dungeon.lay()
        self.assertEqual((self.dungeon.tile[23][13], self.dungeon.tile[23][18]), (SLOPE, 34))
        self.assertEqual((self.dungeon.wall[22][13], self.dungeon.wall[22][18]), (10, 9))
        self.assertEqual(self.dungeon.grid[22][13], BLOCKED + 10)
        self.assertEqual([self.dungeon.grid[y][15] for y in range(19, 24)], [0] * 5)

    def test_shade_runs_on_past_a_step_in_a_wall(self):
        """A wall running down that steps a square east has no lit notch under the step, as in the game's area 28."""
        dungeon = Dungeon()
        dungeon.dig(20, 10, 35, 19)
        dungeon.dig(21, 20, 35, 34)
        dungeon.lay()
        self.assertEqual([dungeon.tile[y][22] for y in range(19, 25)], [24] * 6)
        self.assertEqual([dungeon.tile[y][23] for y in range(21, 26)], [26, 26, 26, 33, 24])

    def test_walls_one_or_two_rows_apart_are_faults(self):
        self.assertEqual(self.dungeon.faults(), [])
        for rows, sound in ((1, False), (2, False), (3, True)):
            other = Dungeon()
            other.dig(10, 10, 15, 19)
            other.dig(16, 10 - rows, 21, 19)
            self.assertEqual(other.faults() == [], sound)
        self.dungeon.dig(30, 30, 40, 32)  # nothing but face
        self.assertTrue(self.dungeon.faults())

    def test_the_kit_holds_numbers_only(self):
        kit = arearecast.kit("dungeon")
        self.assertEqual(set(kit), {"about", "area", "rock", "floor", "low", "land", "walls", "shade"})
        self.assertFalse(kit["land"] or kit["walls"] or kit["shade"])
        colours = [c for part in ("rock", "floor") for step in kit[part] for c in step]
        self.assertEqual(len(colours), len(set(colours)))


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
class Game(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(os.environ["DSUN_SL"], "sl")

    def test_area_28_comes_out_as_the_game_has_it(self):
        region = self.stock.region(28)
        tiles, grid = region["RMAP", 28], region["GMAP", 28]
        # A room at the north edge has its wall off the map, so its first rows can't be known from the rock.
        square = [(x, y) for y in range(5, areas.ROWS) for x in range(areas.COLS)]
        dungeon = Dungeon()
        for x, y in ((x, y) for y in range(areas.ROWS) for x in range(areas.COLS)):
            at = y * areas.COLS + x
            dungeon.rock[y][x] = tiles[at] in TOPS or tiles[at] == 1 or grid[at] % 32 in RIMS
        dungeon.lay()
        # pieces the game picks from at will, windows with the faces, and three dark floors that look alike
        alike = [{*TOPS, 1}, {37, 7, 39, 4, 5, 6}, {38, 14, 42, 11, 12, 13}, {19, 20, 18}, {SHADED, 31, 36}]
        kind = {tile: min(group) for group in alike for tile in group}

        def seen(tile, wall):
            return kind.get(tile, tile), 1 if wall in RIMS else wall

        same = sum(seen(tiles[y*areas.COLS+x], grid[y*areas.COLS+x] % 32) ==
                   seen(dungeon.tile[y][x], dungeon.wall[y][x])
                   for x, y in square)
        self.assertGreater(same / len(square), .995)

    def test_the_kit_takes_two_ramps_and_no_ground(self):
        layout = {"version": 1, "game": "sl", "source": 6, "area": 21, "fill": 1, "grid": [], "objects": [],
                  "tiles": [[4, 4, 28, 37], [5, 4, 28, LIT], [6, 5, 28, LIT], [7, 4, 28, SHADED]],
                  "recast": {"28": RULE}, "walls": [[1, 28, 1]]}
        region, chunks = self.stock.build(layout)[:2]

        def built(x, y):
            tile = region["TILE", region["RMAP", 21][y * areas.COLS + x]]
            return {c for row in art.decode_frame(tile)[2] for c in row}

        self.assertLessEqual(built(4, 4), set(RULE["ramp"]))
        self.assertLessEqual(built(5, 4) | built(7, 4), set(RULE["floor"]))
        self.assertLess(max(built(7, 4)), max(built(5, 4)))
        self.assertEqual(region["RMAP", 21][4 * areas.COLS + 5], region["RMAP", 21][5 * areas.COLS + 6])
        self.assertIn(("WALL", 2100), chunks)
        for wrong in ({"kit": "dungeon", "ramp": RULE["ramp"]}, {**RULE, "floor": [83]}):
            with self.assertRaises(ValueError):
                self.stock.build(dict(layout, recast={"28": wrong}))


if __name__ == "__main__":
    unittest.main()
