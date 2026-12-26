"""Rooms, passages and ruined brick walls drawn on a layout, in both games, and the editor's Walls window."""
import copy
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dsloader import areaart, areacheck, areacoast, arearuins, areas, areawalls
from dsloader.areadungeon import Dungeon
from dsloader.arearuins import ACROSS, DOWN, Wall
from dsloader.areas import COLS, ROWS, square
from test_areacoast import silt

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


def field(stock):
    """A map of open ground alone."""
    layout, use = silt(stock)
    layout["tiles"] = [[x, y, *use.land[x % 2 + y % 2 * 2]] for y in range(ROWS) for x in range(COLS)]
    layout["grid"] = [[x, y, 0] for y in range(ROWS) for x in range(COLS)]
    return layout


class Brick(unittest.TestCase):
    def test_walls_run_on_to_those_they_nearly_meet(self):
        walls = arearuins.add([], ((5, 10), (30, 10)), 0)
        walls = arearuins.add(walls, ((29, 12), (29, 30)), 0)
        self.assertEqual(walls, [Wall(ACROSS, 10, 5, 29), Wall(DOWN, 29, 10, 30)])
        walls = arearuins.add(walls, ((31, 28), (50, 28)), 0)
        self.assertEqual(walls[1:], [Wall(DOWN, 29, 10, 27), Wall(ACROSS, 28, 29, 50)])
        self.assertEqual(len(arearuins.add(walls, ((3, 11), (12, 11)), 0)), 3)  # on with the first one
        with self.assertRaisesRegex(ValueError, "Too short"):
            arearuins.add([], ((5, 5), (6, 5)), 0)

    def test_corners_and_crossings_take_the_games_pieces(self):
        walls = []
        for line in arearuins.house((5, 5, 20, 20)):
            walls = arearuins.add(walls, line, 0)
        laid = arearuins.lay(walls)
        self.assertEqual((laid[4, 5], laid[5, 5][0], laid[6, 5][0]), ((0, 19), 53, 67))
        self.assertEqual([laid[19, y][0] for y in (5, 6, 7)], [92, 101, 111])
        self.assertEqual([laid[4, 20][0], laid[5, 20][0], laid[20, 20][0], laid[21, 20][0]], [129, 96, 96, 97])
        self.assertEqual(laid[10, 4], (0, 22))
        self.assertEqual(laid[10, 7], (95, 0))
        cross = arearuins.lay([Wall(ACROSS, 10, 2, 20), Wall(DOWN, 10, 2, 20)])
        self.assertEqual([cross[x, 10][0] for x in (9, 10, 11)], [92, 53, 67])
        self.assertEqual([cross[x, 9][0] for x in (9, 10, 11)], [53, 53, 53])

    def test_a_breach_can_be_walked_through(self):
        for wall, box, way in ((Wall(ACROSS, 10, 2, 30), (15, 9, 15, 9), [(x, y) for x in (16, 17) for y in (9, 10, 11, 12)]),
                               (Wall(DOWN, 10, 2, 30), (10, 15, 10, 15), [(x, y) for x in range(8, 13) for y in (15, 16)])):
            left = arearuins.breach([wall], box)
            self.assertEqual(len(left), 2)
            laid = arearuins.lay(left)
            self.assertTrue(all(laid.get(at, (0, 0))[0] in {0, *arearuins.OPEN} for at in way), left)

    def test_a_breach_opens_whatever_it_covers(self):
        """Any solid square of any wall, the foot of a wall down the map too, whether it stands free or meets others."""
        shapes = {"down": [((40, 20), (40, 40))], "across": [((20, 20), (40, 20))],
                  "house": arearuins.house((20, 20, 34, 32)),
                  "cross": [((20, 30), (60, 30)), ((40, 15), (40, 45))],
                  "foot on a wall": [((20, 40), (60, 40)), ((40, 20), (40, 39))]}
        for name, lines in shapes.items():
            for worn in arearuins.FALLEN:
                walls = []
                for line in lines:
                    walls = arearuins.add(walls, line, worn)
                for (x, y), (tile, _) in arearuins.lay(walls).items():
                    if not tile or tile in arearuins.OPEN:
                        continue
                    with self.subTest(shape=name, worn=worn, at=(x, y)):
                        left = arearuins.breach(walls, (x, y, x, y))
                        self.assertNotEqual(left, walls)
                        self.assertIn(arearuins.lay(left).get((x, y), (0, 0))[0], {0, *arearuins.OPEN})

    def test_ruined_walls_fall_the_same_way_each_time(self):
        wall = Wall(ACROSS, 10, 2, 60, 2)
        laid = arearuins.lay([wall])
        self.assertEqual(laid, arearuins.lay([wall]))
        fallen = [x for x in range(4, 58) if (x, 10) in laid and not laid[x, 10][0]]
        self.assertGreater(len(fallen), 5)
        whole = arearuins.lay([wall._replace(worn=0)])
        self.assertFalse([x for x in range(4, 58) if not whole[x, 10][0]])


def reach(stock, layout, start):
    """The squares the party can walk to from START, slantwise steps too."""
    grid = stock.build(layout)[0]["GMAP", layout["area"]]
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for at in ((u, v) for u in (x-1, x, x+1) for v in (y-1, y, y+1)):
            if at not in seen and areacheck.walkable(grid, *at):
                seen.add(at)
                todo.append(at)
    return seen


class Strokes(unittest.TestCase):
    def test_route(self):
        self.assertEqual(areawalls.route([(5, 5), (12, 6), (20, 5)]), [((5, 5), (20, 5))])
        self.assertEqual(areawalls.route([(5, 5), (5, 20)]), [((5, 5), (5, 20))])
        self.assertEqual(areawalls.route([(5, 5), (19, 6), (20, 20)]), [((5, 5), (20, 5)), ((20, 5), (20, 20))])
        self.assertEqual(areawalls.route([(5, 5), (6, 19), (20, 20)]), [((5, 5), (5, 20)), ((5, 20), (20, 20))])

    def test_a_wall_that_nearly_meets_another_moves_to_it(self):
        dungeon = Dungeon()
        dungeon.dig(10, 10, 20, 20)
        joined = areawalls.carve(dungeon, [(20, 11, 30, 19)], False)
        self.assertFalse(areawalls.faults(joined))
        self.assertFalse(joined.rock[15][25])
        with self.assertRaisesRegex(ValueError, "Too small"):
            areawalls.boxes_of("room", [(5, 5), (6, 6)])


@unittest.skipUnless(SL and WOTR, "needs both games")
class Games(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = areas.Stock(SL, "sl", WOTR), areas.Stock(WOTR, "wotr", SL)

    def built(self, stock, layout):
        return stock.build(layout)[0]["GMAP", layout["area"]]

    def test_rooms_and_passages(self):
        for stock in self.stocks:
            layout = field(stock)
            for shape, points in (("room", [(10, 12), (20, 20)]), ("room", [(40, 12), (50, 20)]),
                                  ("passage", [(18, 16), (42, 16)])):
                before = copy.deepcopy(layout)
                drawn = areawalls.draw(stock, layout, shape, points)
                self.assertEqual(layout, before)
                layout = drawn.layout
            grid = self.built(stock, layout)
            for x in range(10, 51):  # from one room to the other
                self.assertLess(grid[square(x, 17)], 64, (stock.game, x))
            self.assertGreaterEqual(grid[square(30, 11)], 64)
            self.assertEqual(grid[square(70, 70)], 0)
            self.assertGreater(drawn.left, 150)
            # What was drawn reads back, so nothing changes when it is laid again.
            dungeon, _ = areawalls.read(stock, layout)
            self.assertFalse(dungeon.rock[17][30])
            self.assertTrue(dungeon.rock[30][30])
            self.assertFalse(areawalls.rooms(stock, layout, "room", [(12, 14), (18, 18)]))
            shut = areawalls.draw(stock, layout, "rock", [(28, 5), (33, 30)]).layout
            self.assertGreaterEqual(self.built(stock, shut)[square(30, 17)], 64)

    def test_a_carpet_stays(self):
        stock = self.stocks[0]
        layout = areawalls.draw(stock, field(stock), "room", [(10, 12), (24, 24)]).layout
        carpet = [[x, y, 33, 166] for x in (15, 16) for y in (18, 19)]
        layout["tiles"] = [r for r in layout["tiles"] if (r[0], r[1]) not in {(c[0], c[1]) for c in carpet}] + carpet
        layout = areawalls.draw(stock, layout, "room", [(22, 16), (34, 24)]).layout
        for row in carpet:
            self.assertIn(row, layout["tiles"])

    def test_brick_walls_and_a_breach(self):
        for stock in self.stocks:
            layout = areawalls.draw(stock, field(stock), "house", [(10, 10), (30, 30)], worn=0).layout
            grid = self.built(stock, layout)
            self.assertEqual(len(layout["ruins"]), 4)
            self.assertTrue(all(grid[square(x, 30)] >= 64 for x in range(10, 31)))
            self.assertEqual(grid[square(20, 20)], 0)
            layout = areawalls.draw(stock, layout, "breach", [(18, 28), (24, 32)]).layout
            grid = self.built(stock, layout)
            self.assertTrue(all(grid[square(21, y)] < 64 for y in range(20, 40)), stock.game)
            with self.assertRaisesRegex(ValueError, "No brick wall"):
                areawalls.draw(stock, layout, "breach", [(60, 60), (70, 70)])

    def test_kits_share_a_map(self):
        for stock in self.stocks:
            layout, use = silt(stock)
            layout = areacoast.draw(stock, layout, "ground", [(x, y) for x in range(4, 60) for y in range(6, 50)], use).layout
            layout = areawalls.draw(stock, layout, "house", [(20, 20), (40, 32)]).layout
            layout = areacoast.draw(stock, layout, "ground", [(x, y) for x in range(70, 110) for y in range(6, 50)], use).layout
            if stock.game == "wotr":
                self.assertEqual({len(r) for r in layout["rims"]}, {3, 4})
                imports = areaart.Imports(stock)
                stock.build(layout, borrowed=imports)
                self.assertEqual({area for area, _ in imports.rims}, {-5, -31})
            else:
                self.assertEqual({area for _, area, _ in layout["walls"]}, {5, 31})

    def test_no_way_out_through_a_wall_on_open_ground(self):
        for stock in self.stocks:
            room = areawalls.draw(stock, field(stock), "room", [(20, 20), (32, 28)]).layout
            both = areawalls.draw(stock, areawalls.draw(stock, room, "room", [(50, 20), (60, 30)]).layout,
                                  "passage", [(30, 25), (52, 25)]).layout
            house = areawalls.draw(stock, field(stock), "house", [(20, 20), (36, 34)], worn=0).layout
            for layout, start, east in ((room, (26, 25), 34), (both, (26, 25), 62), (house, (28, 28), 38)):
                seen = reach(stock, layout, start)
                self.assertTrue(all(18 <= x <= east and 17 <= y <= 36 for x, y in seen), (stock.game, start))
            self.assertIn((55, 25), reach(stock, both, (26, 25)))

    def test_window(self):
        try:
            import tkinter as tk
            root = tk.Tk()
        except (ImportError, RuntimeError) as error:
            self.skipTest(f"No Tk: {error}")
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        from dsloader.editor import Editor

        def at(col, row):
            return SimpleNamespace(x=col*16+8, y=row*16+8, state=0)
        for stock in self.stocks:
            editor = Editor(root) if stock.game == "sl" else editor
            editor.start(stock, field(stock))
            window = editor.draw_with(editor.walls)
            for _, shape, _ in reversed(editor.walls.SHAPES):
                window.pick(shape)
            window.start()
            self.assertIn("Room", editor.status.get())
            before = copy.deepcopy(editor.layout)
            editor.press(at(10, 10))
            editor.drag(at(20, 18))
            editor.release(at(20, 18))
            self.assertIn("Room drawn", editor.status.get())
            self.assertIn("recast", editor.layout)
            editor.undo()
            self.assertEqual(editor.layout, before)
            window = editor.draw_with(editor.walls)
            window.pick("wall")
            window.start()
            editor.walls.picking = "ground"
            editor.press(at(40, 30))
            editor.root.winfo_children()[-1].start()
            editor.press(at(10, 10))
            for col in range(11, 30):
                editor.drag(at(col, 10))
            editor.release(at(29, 10))
            self.assertEqual(len(editor.layout["ruins"]), 1)
            editor.escape()
            self.assertIsNone(editor.drawing)


if __name__ == "__main__":
    unittest.main()
