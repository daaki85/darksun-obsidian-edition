"""The "looks like the game" check: quiet on the games' own maps, and each warning on a map made to earn it."""
import json
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areacheck, arealook, areas  # noqa: E402
from tests.test_areahooks import GAMES  # noqa: E402


def map_of(ground, tiles=1):
    grid = bytearray([192]) * (areas.COLS * areas.ROWS)
    for x, y in ground:
        grid[y*areas.COLS + x] = 0
    return arealook.Map(bytes(grid), bytes([tiles]) * len(grid), [], {0}, {0})


class Shapes(unittest.TestCase):
    def test_mirror(self):
        dice = random.Random(3)
        half = {(x, y) for y in range(10, 60) for x in range(40 + dice.randrange(23), 64)}
        whole = half | {(127-x, y) for x, y in half}
        self.assertEqual(arealook.mirrored(whole)[1], "left and right")
        self.assertGreater(arealook.mirrored(whole)[0], .99)
        self.assertLess(arealook.mirrored(half)[0], .6)
        self.assertLess(arealook.mirrored({(x, y) for x in range(128) for y in range(98)})[0], .01)
        self.assertEqual(arealook.mirrored(set())[0], 0)

    def test_repeated_rooms(self):
        room = {(x, y) for x in range(9) for y in range(9) if y > 2 or 2 < x < 6 or y == 2 and x > 6}
        three = {(x + 20*i, y + 30) for x, y in room for i in range(1, 4)}
        share, at = arealook.repeated(map_of(three), three)
        self.assertGreater(share, .9)
        self.assertTrue(at)
        two = {pos for pos in three if pos[0] < 60}
        self.assertEqual(arealook.repeated(map_of(two), two)[0], 0)

    def test_borders(self):
        ground = {(x, y) for x in range(30, 128) for y in range(98)}
        self.assertEqual(arealook.empty_borders(map_of(ground), ground),
                         {"north": 0, "south": 0, "west": 30, "east": 0})
        # The black past an indoor map's walls is no empty ground.
        self.assertEqual(arealook.empty_borders(map_of(ground, 0), ground)["west"], 0)


    def test_even_rows(self):
        pen = [(100 + 32*i, 200 + 48*j) for i in range(4) for j in range(3)]
        self.assertEqual(arealook.even_rows(pen), [sorted(pen)])
        self.assertEqual(arealook.even_rows(pen[1:9:3] + [(900, 900)]), [])
        dice = random.Random(5)
        loose = [(x + dice.randrange(-14, 15), y + dice.randrange(-14, 15)) for x, y in pen]
        self.assertEqual(arealook.even_rows(loose), [])
        away = {"actors": [{"at": [1, 2, 3], "group": "Spawn"}, {"at": [4, 5, 6], "group": "Guards"}],
                "triggers": [{"rect": [0, 0, 1, 1], "actions": [{"when": {"actions": [{"ambush": "Spawn"}]}}]}]}
        self.assertEqual(arealook.called(away), {(1, 2)})


class OwnMaps(unittest.TestCase):
    def test_the_games_own_maps_pass(self):
        """All but two or three: small places in a corner of an unused map, and one line of people in each game."""
        for game, folder in GAMES.items():
            if not folder:
                continue
            with self.subTest(game):
                stock = areas.Stock(folder, game)
                ways = arealook.customs(stock)
                odd = {}
                for n in arealook.own_maps(stock):
                    found = arealook.look(arealook.stock_map(stock, n), ways.off_walls)
                    self.assertLessEqual(len(arealook.unlike(arealook.stock_map(stock, n), ways)), 1, n)
                    odd[n] = [name for name, over in (
                        ("rows", arealook.even_rows(arealook.stock_map(stock, n).people)),
                        ("border", max(found.borders.values()) > arealook.BORDER),
                        ("mirror", found.mirror[0] > arealook.MIRROR), ("repeats", found.repeats[0] > arealook.REPEATS),
                        ("even", found.even and found.even > arealook.EVEN[game]),
                        ("hiding", len(found.covering) > arealook.HIDING * found.loose + 1)) if over]
                self.assertLessEqual({n for n, names in odd.items() if names}, {"sl": {15, 42, 44}, "wotr": {58, 59}}[game])

    @unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
    def test_warnings_reach_the_check(self):
        stock = areas.Stock(GAMES["sl"], "sl")
        plant = min(arealook.customs(stock).off_walls)
        # A square hall in the middle of nothing, its plants in rows and one against the wall.
        layout = {"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "fill": 1,
                  "grid": [[x, y, 0] for x in range(40, 88) for y in range(30, 70)],
                  "objects": [[None, [x*16+8, y*16+8, 0, 0, -plant]] for x in range(43, 88, 6) for y in range(34, 70, 6)] +
                             [[None, [60*16, 30*16+2, 0, 0, -plant]]]}
        # A new map starts without the source's own things.
        layout["objects"] += [[i, None] for i in range(len(stock.region(2)["ETAB", 2]) // areas.OBJECT.size)]
        found = [f.text for f in areacheck.check(stock, layout, stock.build(layout)[0])]
        for words in ("Empty border", "nearly the same", "spread evenly"):
            self.assertTrue([text for text in found if words in text], (words, found))
        del layout["fill"]
        self.assertFalse([f for f in areacheck.check(stock, layout, stock.build(layout)[0]) if "Empty border" in f.text])

    @unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
    def test_a_shadow_goes_with_what_throws_it(self):
        stock = areas.Stock(GAMES["sl"], "sl")
        halves = arealook.customs(stock).halves
        self.assertEqual(set(halves[9009]), {9010, 9013, 9021, 9039})  # four cacti of the orange sands, one shadow
        self.assertEqual(halves[10195], {10196: (-1, 1)})  # a pillar and its foot
        layout = {"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "fill": 1,
                  "grid": [[x, y, 0] for x in range(20, 100) for y in range(20, 80)],
                  "objects": [[None, [640, 640, 0, 8, -9021]], [None, [634, 641, 0, 8, -9009]],
                              [None, [800, 640, 0, 8, -9021]], [None, [960, 640, 0, 8, -9009]],
                              [None, [640, 800, 0, 0x88, -9014]]]}
        layout["objects"] += [[i, None] for i in range(len(stock.region(2)["ETAB", 2]) // areas.OBJECT.size)]
        found = dict((at, text) for text, at in arealook.warnings(stock, layout) if at)
        self.assertIn("(object 9021) is half of a pair", found[50, 40])
        self.assertIn("always sets object 9009 with it, 6 pixels to its left, 1 below", found[50, 40])
        self.assertIn("(object 9009) is half of a pair", found[60, 40])
        self.assertIn("always sets one of these: object 9010 with it, ", found[60, 40])  # (any of them does, #1506)
        for other in (9013, 9021, 9039):
            self.assertIn(f"; or object {other} with it, ", found[60, 40])
        self.assertNotIn("one of these", found[50, 40])
        self.assertIn("is mirrored", found[40, 50])
        self.assertNotIn((40, 40), found)

    @unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
    def test_our_own_maps_keep_to_it(self):
        stock = areas.Stock(GAMES["sl"], "sl", GAMES["wotr"])
        for path in sorted((Path(areas.__file__).resolve().parents[1] / "areas" / "sl").glob("*.json")):
            layout = json.loads(path.read_text(encoding="utf-8"))
            if "objects" in layout:
                with self.subTest(path.stem):
                    self.assertEqual(arealook.unlike(arealook.layout_map(stock, layout), arealook.customs(stock)), [])


if __name__ == "__main__":
    unittest.main()
