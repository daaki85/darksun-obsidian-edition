"""The game's cut-away houses (area 11), borrowed in another map's colours or drawn by the editor, and Draj's staged maps
built with them."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areahouses, areapiece, arearecast, areas, areawalls, art
from dsloader.areahouses import EARTH, LAND, PAVED, Town

DRAJ = Path(__file__).resolve().parents[1] / "areas" / "sl"
WALL, BARE, SIDE_WALL = 7, 45, 14  # tiles of area 11: a wall's face, trodden earth, sand with a wall down its east half
RULE = {"kit": "houses", "ramp": list(range(130, 142)), "floor": list(range(100, 112))}


class Kit(unittest.TestCase):
    def test_it_holds_numbers_only(self):
        kit = arearecast.kit("houses")
        self.assertEqual(set(kit), {"about", "area", "rock", "floor", "low", "land", "walls", "shade", "stone"})
        self.assertFalse(kit["low"] or kit["walls"])
        for tile in set(kit["land"]) & set(kit["shade"]):  # no pixel is both lit and shaded
            self.assertFalse(any(a and b for lit, dark in zip(kit["land"][tile], kit["shade"][tile])
                                 for a, b in zip(lit, dark)), tile)
        for part in ("rock", "floor"):
            colours = [c for step in kit[part] for c in step]
            self.assertEqual(len(colours), len(set(colours)))
        for first, last in kit["stone"].values():
            self.assertTrue(0 <= first <= last < arearecast.SIDE)


# Meant to be shut: the jaguars' cages behind their bone bars (west, north, east and south squares).
CAGES = {46: [(91, 83, 95, 87)],  # the market's bone pen, until its pegs are drawn
         48: [(39, 7, 105, 21), *((left, 51, left + 5, 60) for left in (97, 104, 118))]}  # past the king's bars


HOUSE = ["house", PAVED, 10, 10, 24, 24]


class Laid(unittest.TestCase):
    def test_a_house_takes_the_games_pieces(self):
        laid = Town([HOUSE]).lay()
        self.assertEqual(laid[12, 10], (None, areahouses.OVER, 0))  # open, for whoever stands behind
        self.assertEqual((laid[11, 11][0], laid[23, 11][0]), (7, 12))  # a face between the two walls beside it
        self.assertEqual([laid[x, 18][0] for x in (9, 11, 12, 23)], [155, 73, 80, 82])  # sand outside, paving inside
        self.assertEqual([laid[9, y][1] for y in (11, 12)], [areahouses.WEST_TIP, 0])
        self.assertEqual({laid[x, y][2] for x in range(11, 24) for y in (25, 26)}, {areahouses.SOLID})
        self.assertEqual(laid[14, 14][0], areahouses.STONES[1])  # the ring of red stones, and plain ones in it
        self.assertEqual(laid[17, 18][0], areahouses.STONES[0])

    def test_doorways(self):
        south = Town([HOUSE, ["door", LAND, 15, 25, 15, 26]])  # drawn on the wall's face
        self.assertEqual({x for x in range(10, 25) if (x, 24) not in south.walls}, {15, 16, 17})
        laid = south.lay()
        for y in range(24, 27):
            self.assertEqual(laid[16, y][2], 0)
            self.assertIn(laid[16, y][0], (*areahouses.STONES, 71))  # the paving runs out through it
        self.assertEqual((laid[15, 25][1], laid[17, 25][1]), (areahouses.EAST_END, areahouses.WEST_END))
        east = Town([HOUSE, ["door", LAND, 24, 17, 24, 19]])
        self.assertEqual([y for y in range(10, 25) if (24, y) not in east.walls], [15, 16, 17, 18, 19])
        laid = east.lay()
        self.assertEqual({laid.get((24, y), (0, 0, 0))[2] for y in (17, 18, 19)}, {0})
        self.assertEqual({laid[24, y][2] for y in (15, 16)}, {areahouses.SOLID})  # the foot of the wall north of it

    def test_a_doorway_drawn_on_a_foot_or_a_side(self):
        """The box may lie on the two rows of face where a wall down the map stops, or beside its top."""
        inner = [HOUSE, ["wall", LAND, 17, 10, 17, 17]]
        for box, gone in (((16, 18, 18, 19), [16, 17]), ((17, 19, 17, 19), [17]), ((18, 13, 18, 14), [11, 12, 13, 14, 15])):
            town = Town([*inner, ["door", LAND, *box]])
            with self.subTest(box=box):
                self.assertEqual([y for y in range(10, 18) if (17, y) not in town.walls], gone)
                self.assertNotEqual(town.lay().get((box[0], box[3]), (0, 0, 0))[2], areahouses.SOLID)
                self.assertEqual(Town(inner).walls - town.walls, {(17, y) for y in gone})
        nowhere = Town([*inner, ["door", LAND, 13, 14, 14, 16]])
        self.assertEqual(nowhere.walls, Town(inner).walls)

    def test_walls_keep_their_distance_and_run_on(self):
        strokes = areahouses.fitted([HOUSE], "wall", LAND, (12, 17, 22, 17))
        self.assertEqual(strokes[-1], ["wall", LAND, 10, 17, 24, 17])
        self.assertFalse(Town(strokes).faults())
        near = areahouses.fitted([HOUSE], "house", LAND, (26, 10, 36, 24))
        self.assertEqual(near[-1][2], 24)  # they share the wall between them
        apart = areahouses.fitted([HOUSE], "house", LAND, (27, 10, 37, 24))
        self.assertEqual(apart[-1][2], 28)
        for name, place, words in (("house", (5, 5, 8, 8), "Too small"), ("wall", (5, 5, 6, 5), "Too short")):
            with self.assertRaisesRegex(ValueError, words):
                areahouses.fitted([], name, LAND, place)

    def test_a_short_wall_across_another_stays(self):
        """#1547: both its ends are near the one wall."""
        for wall, cross in (((20, 10, 20, 30), lambda n: (20 - n, 20, 20 + n, 20)),
                            ((10, 20, 30, 20), lambda n: (20, 20 - n, 20, 20 + n))):
            walls = areahouses.fitted([], "wall", LAND, wall)
            for n in range(1, areahouses.NEAR + 1):
                with self.subTest(wall=wall, squares=2 * n + 1):
                    self.assertEqual(areahouses.fitted(walls, "wall", LAND, cross(n))[-1][2:], [*cross(n)])
        walls = areahouses.fitted([], "wall", LAND, (20, 10, 20, 30))
        self.assertEqual(areahouses.fitted(walls, "wall", LAND, (18, 20, 28, 20))[-1][2:], [20, 20, 28, 20])  # cut back

    def test_a_wall_is_never_lost(self):
        last = areahouses.COLS - 1
        for wall, near in ((3, 1), (last - 3, last - 1)):
            walls = areahouses.fitted([], "wall", LAND, (wall, 10, wall, 24))
            with self.assertRaisesRegex(ValueError, "Too close"):
                areahouses.fitted(walls, "wall", LAND, (near, 10, near, 24))
        walls = areahouses.fitted([], "wall", LAND, (3, 10, 3, 24))
        self.assertEqual(areahouses.fitted(walls, "wall", LAND, (5, 10, 5, 24))[-1][2:], [7, 10, 7, 24])  # not on to it
        self.assertEqual(areahouses.fitted(walls, "wall", LAND, (3, 10, 3, 24))[-1][2:], [3, 10, 3, 24])  # drawn over
        house = areahouses.fitted(walls, "house", LAND, (1, 10, 12, 27))[-1]
        self.assertEqual(house[2], 3)  # a house shares the wall, and keeps its west side on the map

    def test_a_street_has_ragged_sides(self):
        laid = Town([["path", EARTH, *([x, 10] for x in range(5, 20))]]).lay()
        self.assertEqual([laid[10, y][0] for y in (9, 11)], [areahouses.PATH[1], areahouses.PATH[2]])
        self.assertEqual(laid[4, 9][0], areahouses.PATH[5])
        self.assertIn(laid[10, 10][0], (44, 45, 46))


@unittest.skipUnless(os.environ.get("DSUN_SL") and os.environ.get("DSUN_WOTR"), "needs both games")
class Drawn(unittest.TestCase):
    def test_both_games_and_area_11_itself(self):
        folders = os.environ["DSUN_SL"], os.environ["DSUN_WOTR"]
        sl, wotr = areas.Stock(folders[0], "sl", folders[1]), areas.Stock(folders[1], "wotr", folders[0])
        for stock, source, area, tile in ((sl, 2, 17, 2), (sl, 11, 17, 13), (wotr, 65, 53, 3)):
            with self.subTest(game=stock.game, source=source):
                plain = [[x, y, 0] for y in range(areas.ROWS) for x in range(areas.COLS)]
                layout = {"version": 1, "game": stock.game, "source": source, "area": area, "fill": tile, "grid": plain,
                          "tiles": [], "objects": []}
                for shape, points in (("home", [(10, 10), (24, 24)]), ("door", [(15, 25), (17, 26)]),
                                      ("inner", [(12, 17), (22, 18)]), ("door", [(18, 17), (20, 18)]),
                                      ("path", [(16, 30), (30, 34)]), ("paving", [(40, 40), (50, 50)])):
                    layout = areawalls.draw(stock, layout, shape, points).layout
                self.assertEqual(len(layout["town"]), 6)
                region = stock.build(layout)[0]
                grid = region["GMAP", area]
                free = lambda x, y: grid[areas.square(x, y)] < 64
                self.assertTrue(all(free(16, y) for y in range(20, 30)))  # in by the door
                self.assertTrue(all(free(19, y) for y in range(13, 24)))  # and on to the north room
                self.assertFalse(any(free(12, y) for y in (25, 26)) or free(10, 16))
                self.assertLess(len(areapiece.designs(stock, layout)), 200)
                rule = layout["recast"][str(arearecast.key(stock.game, "houses"))]
                self.assertEqual("ramp" in rule, source != 11)
                # The ground beside a wall is the map's own.
                show = lambda x, y: art.decode_frame(region["TILE", region[stock.ground, area][areas.square(x, y)]])[2]
                self.assertEqual([row[:8] for row in show(9, 18)], [row[:8] for row in show(2, 2)])
                with self.assertRaisesRegex(ValueError, "No house wall there"):
                    areawalls.draw(stock, layout, "door", [(60, 60), (62, 62)])
                layout = areawalls.draw(stock, layout, "inner", [(70, 40), (70, 60)]).layout
                crossed = areawalls.draw(stock, layout, "inner", [(67, 50), (73, 50)]).layout
                before, after = (stock.build(one)[0]["GMAP", area] for one in (layout, crossed))
                # (a wall across blocks the way with its face, below its top)
                shut = lambda grid: [grid[areas.square(x, 51)] >= 64 for x in range(67, 74)]
                self.assertNotEqual(shut(before), shut(after))
                self.assertTrue(all(shut(after)))


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
class Game(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(os.environ["DSUN_SL"], "sl", os.environ.get("DSUN_WOTR"))

    def test_walls_and_grounds_take_ramps_of_their_own(self):
        layout = {"version": 1, "game": "sl", "source": 42, "area": 17, "fill": 1, "grid": [], "objects": [],
                  "tiles": [[4, 4, 11, WALL], [5, 4, 11, BARE], [6, 4, 11, SIDE_WALL]],
                  "recast": {"11": RULE}, "walls": [[1, 11, 1]]}
        region, chunks = self.stock.build(layout)[:2]
        own = {t: art.decode_frame(self.stock.region(11)["TILE", t])[2] for t in (WALL, BARE, SIDE_WALL)}

        def built(x, first=0, last=16):
            rows = art.decode_frame(region["TILE", region["RMAP", 17][4 * areas.COLS + x]])[2]
            return {c for row in rows for c in row[first:last]}

        named = {part: {c for step in arearecast.kit("houses")[part] for c in step} for part in ("rock", "floor")}
        self.assertTrue(built(4) & set(RULE["ramp"]))
        self.assertFalse(built(4) & named["rock"] - set(RULE["ramp"]))
        self.assertTrue(built(5) & set(RULE["floor"]))
        self.assertLessEqual(built(6, 0, 8), set(RULE["floor"]))
        self.assertLessEqual(built(6, 8), set(RULE["ramp"]))
        self.assertTrue({c for row in own[SIDE_WALL] for c in row[:8]} & {c for row in own[WALL] for c in row})
        self.assertIn(("WALL", 1700), chunks)

    def test_draj_builds_and_every_floor_can_be_walked_to(self):
        found = {}
        for path in sorted(DRAJ.glob("draj-*.json")):
            layout = json.loads(path.read_bytes())
            if "tiles" not in layout:
                continue  # (people or a way out added to one of the game's own maps: test_draj_way_in)
            with self.subTest(path.name):
                region, _ = self.stock.build(layout)
                grid = region["GMAP", layout["area"]][-areas.COLS * areas.ROWS:]
                free = {i for i, value in enumerate(grid) if value < 64}
                todo = [areas.square(*at) for at in layout["arrivals"]]
                self.assertLessEqual(set(todo), free)
                seen = set(todo)
                while todo:
                    at = todo.pop()
                    x = at % areas.COLS
                    for step in (-1, 1, -areas.COLS, areas.COLS):
                        to = at + step
                        if to in free and to not in seen and abs(to % areas.COLS - x) < 2:
                            seen.add(to)
                            todo.append(to)
                shut = {i for i in free - seen for left, top, right, bottom in CAGES.get(layout["area"], ())
                        if left <= i % areas.COLS <= right and top <= i // areas.COLS <= bottom}
                self.assertEqual(bool(shut), layout["area"] in CAGES)
                self.assertLess(len(free - seen - shut), 10)
            found[layout["area"]] = path.name
        self.assertEqual(found, {46: "draj-market.json", 47: "draj-villa.json", 48: "draj-pyramid.json",
                                 50: "draj-hemp.json"})

    def test_every_player_gets_draj(self):
        live = {path.name for path, _ in areas.saved_layouts("sl", staged=False)}
        self.assertLess({"draj-market.json", "draj-villa.json", "draj-pyramid.json"}, live)


if __name__ == "__main__":
    unittest.main()
