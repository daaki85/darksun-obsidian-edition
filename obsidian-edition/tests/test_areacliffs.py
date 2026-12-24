"""Cliffs laid by the game's rules, and recast over a layout's own ground."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areacliffs, arearecast, areas, art
from dsloader.areacliffs import FACE, LAND, TOP

RULE = {"kit": "cliffs", "ramp": list(range(96, 111)),
        "land": [[33, 166], [33, 167], [33, 175], [33, 176]], "low": [[33, 151], [33, 152], [33, 173], [33, 159]]}


def words(line):
    return "".join(step for step, _ in line)


class Cliffs(unittest.TestCase):
    def test_a_line_climbs_one_row_a_pair_and_fits_its_ends(self):
        face = areacliffs.steps([(10, 20), (20, 24), (30, 20)], "L", "R", "FUD")
        self.assertEqual(len(face), 10)
        self.assertEqual((words(face)[:2], words(face)[-2:]), ("LD", "UR"))
        rim = areacliffs.steps([(10, 20), (20, 15), (30, 20)], "l", "r", "fud")
        self.assertEqual((words(rim)[:2], words(rim)[-2:]), ("lu", "dr"))
        for line in (face, rim):
            self.assertTrue(all(abs(a[1] - b[1]) <= 1 for a, b in zip(line, line[1:])))
        self.assertEqual(words(areacliffs.steps([(0, 8), (8, 8)], "", "", "FUD")), "FFFF")
        with self.assertRaises(ValueError):
            areacliffs.steps([(0, 8), (4, 20)], "", "", "FUD")

    def test_a_slab_has_a_rim_ground_and_a_face(self):
        land = areacliffs.Terrain()
        land.slab([(10, 20), (18, 16), (24, 16), (32, 20)], [(10, 21), (18, 25), (24, 25), (32, 21)])
        self.assertEqual([y for y in range(98) if land.kind[y][20] == FACE], list(range(25, 31)))
        self.assertIn(land.wall[16][20], range(5, 9))
        self.assertTrue(land.shut[17][20])  # the square a rim leans over
        self.assertFalse(land.shut[20][20])
        self.assertEqual({land.kind[y][20] for y in range(17, 25)}, {LAND})
        with self.assertRaises(ValueError):
            land.slab([(10, 20), (20, 16)], [(10, 21), (22, 26)])

    def test_a_later_slab_covers_the_face_behind_it(self):
        land = areacliffs.Terrain()
        land.slab([(0, 10), (40, 10)], [(0, 20), (40, 20)], ends="--")
        land.slab([(10, 23), (20, 19), (30, 23)], [(10, 24), (20, 30), (30, 24)])
        self.assertEqual(land.kind[21][4], FACE)
        self.assertEqual(land.kind[21][20], LAND)
        self.assertEqual(land.wall[19][20], 0)  # no rim where it meets the ground of the one behind
        self.assertTrue(land.wall[23][10])      # and one where it stands before the rock face

    def test_a_crag_stands_in_rubble_with_a_top_nobody_reaches(self):
        land = areacliffs.Terrain()
        land.slab([(0, 4), (60, 4)], [(0, 60), (60, 60)], ends="--")
        land.slab([(20, 20), (28, 16), (32, 16), (40, 20)], [(20, 21), (28, 25), (32, 25), (40, 21)], crag=True)
        self.assertEqual(land.kind[20][30], TOP)
        self.assertTrue(land.shut[20][30])
        self.assertTrue(land.wall[16][30])  # a crag's rim shows over the ground behind it
        feet = {tile for step in land.kit["foot"].values() for tile in step[-1]}
        lowest = max(y for y in range(17, 40) if land.kind[y][30] == FACE)
        self.assertIn(land.rock[lowest][30], feet)

    def test_the_kit_holds_stencils_and_numbers_only(self):
        kit = arearecast.kit("cliffs")
        self.assertEqual(set(kit), {"about", "area", "rock", "low", "corner", "rim", "face", "foot", "land", "walls",
                                    "shade", "edges"})
        first, last = kit["rock"]
        for number, picture in kit["edges"].items():  # our own drawings, in letters: no picture of the game's
            self.assertGreater(int(number), 31)
            self.assertEqual(len(picture), 256)
            self.assertLessEqual(set(picture) - {"."}, {chr(ord("a") + n) for n in range(last - first + 1)})
        self.assertEqual(set(kit["walls"]), set(range(1, 13)))
        self.assertTrue(all(len(row) == 16 for rows in kit["land"].values() for row in rows))
        self.assertEqual({len(rows) for rows in kit["land"].values()}, {16})
        for wrong in ("ridge", "../tiles/sl/druid"):
            with self.assertRaises(ValueError):
                arearecast.kit(wrong)

    def test_the_ruins_kit_too(self):
        kit = arearecast.kit("ruins")
        self.assertEqual(set(kit), {"about", "area", "rock", "low", "land", "shade", "walls"})
        colours = [c for step in kit["rock"] for c in step]
        self.assertEqual(len(colours), len(set(colours)))
        for group in ("land", "shade"):
            self.assertTrue(all(len(rows) == 16 and all(len(row) == 16 for row in rows) for rows in kit[group].values()))
        for tile in set(kit["land"]) & set(kit["shade"]):  # no pixel is both lit and shaded
            self.assertFalse(any(a and b for lit, dark in zip(kit["land"][tile], kit["shade"][tile])
                                 for a, b in zip(lit, dark)))


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
class Recast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(os.environ["DSUN_SL"], "sl")
        cls.layout = {"version": 1, "game": "sl", "source": 35, "area": 25, "fill": 1, "grid": [], "objects": [],
                      "recast": {"5": RULE}, "walls": [[n, 5, n] for n in range(1, 13)]}

    def test_our_own_crown_takes_the_ramp_and_a_wrong_number_is_refused(self):
        region, chunks = self.stock.build(dict(self.layout, walls=[[13, 5, 101], [14, 5, 102]]))
        art_of = {n: v for (kind, n), v in chunks.items() if kind == "WALL"}
        crown = art.decode_frame(art_of[25*100 + 12])[2]
        colours = {c for row in crown for c in row if c is not None}
        self.assertTrue(colours)
        self.assertLessEqual(colours, set(RULE["ramp"]))
        self.assertIn(None, {c for row in crown for c in row})
        for area, number in ((5, 100), (6, 101)):
            with self.assertRaises(ValueError):
                arearecast.wall_picture(self.stock, area, number)

    def test_rock_takes_the_ramp_and_ground_the_layouts_own(self):
        spots = {(4, 4): 20, (5, 4): 20, (4, 5): 20, (6, 6): 20, (8, 8): 28, (9, 9): 28}
        region, chunks = self.stock.build(dict(self.layout, tiles=[[x, y, 5, n] for (x, y), n in spots.items()]))
        number = {at: region["RMAP", 25][at[1] * areas.COLS + at[0]] for at in spots}
        palette = self.stock.scripts["PAL ", 35]
        stencil = arearecast.kit("cliffs")["land"][20]
        for at, corner in (((4, 4), 0), ((5, 4), 1), ((4, 5), 2)):
            built = art.decode_frame(region["TILE", number[at]])[2]
            plain = art.decode_frame(self.stock.tile(33, RULE["land"][corner][1], palette, True))[2]
            for y in range(16):
                for x in range(16):
                    if stencil[y][x]:
                        self.assertEqual(built[y][x], plain[y][x])
                    else:
                        self.assertIn(built[y][x], RULE["ramp"])
        self.assertEqual(number[6, 6], number[4, 4])  # the same corner of the ground: the same number
        self.assertEqual(number[8, 8], number[9, 9])  # bare rock takes one number wherever it stands
        rim = art.decode_frame(chunks["WALL", 2504])[2]
        self.assertEqual(len(rim), art.decode_frame(self.stock.scripts["WALL", 504])[1])

    def test_a_map_short_of_numbers_keeps_more_rock_to_one(self):
        spots = [(4, 4), (5, 4), (4, 5), (5, 5)]
        for rule, numbers in ((RULE, 4), (dict(RULE, open=256), 1)):
            region, _ = self.stock.build(dict(self.layout, recast={"5": rule}, tiles=[[x, y, 5, 20] for x, y in spots]))
            self.assertEqual(len({region["RMAP", 25][y * areas.COLS + x] for x, y in spots}), numbers)

    def test_a_ruined_wall_stands_on_the_layouts_ground_and_shades_it(self):
        lit, dark = [33, 166], [33, 151]
        ruins = {"kit": "ruins", "ramp": list(range(96, 111)), "land": [lit]*4, "low": [dark]*4}
        layout = {**self.layout, "recast": {"31": ruins}, "walls": [[22, 31, 22]]}
        spots = {(4, 4): 60, (5, 5): 60, (8, 8): 67}
        region, chunks = self.stock.build(dict(layout, tiles=[[x, y, 31, n] for (x, y), n in spots.items()]))
        number = {at: region["RMAP", 25][at[1] * areas.COLS + at[0]] for at in spots}
        self.assertEqual(number[4, 4], number[5, 5])  # one plain ground: one number on every square
        palette = self.stock.scripts["PAL ", 35]
        built = art.decode_frame(region["TILE", number[4, 4]])[2]
        for tile, columns in ((lit, range(8, 16)), (dark, range(8))):  # 60 is shade beside the wall, then light
            plain = art.decode_frame(self.stock.tile(*tile, palette, True))[2]
            self.assertEqual([[row[x] for x in columns] for row in built], [[row[x] for x in columns] for row in plain])
        brick = art.decode_frame(region["TILE", number[8, 8]])[2]
        self.assertLessEqual({c for row in brick for c in row}, set(ruins["ramp"]))
        self.assertIn(("WALL", 2521), chunks)

    def test_a_wrong_rule_is_refused(self):
        for wrong in ({"5": dict(RULE, land=RULE["land"][:3])}, {"5": dict(RULE, ramp=[96])}, {"4": RULE},
                      {"5": dict(RULE, kit="ridge")}, {"5": dict(RULE, open=47)}, {"5": dict(RULE, open="80")}):
            with self.assertRaises(ValueError):
                self.stock.build(dict(self.layout, tiles=[], recast=wrong))
