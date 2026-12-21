"""The staged art can be walked without enlisting any encounters."""
import json
import os
import sys
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))
from dsloader import areaart, areacheck, arealimits, areas, areastory, art, isles, islesart

SL = os.environ.get("DSUN_SL")
LIVE = MOD / "areas/sl"
STAGE = MOD / "grey-isles/areas/sl"


class Pictures(unittest.TestCase):
    def test_alternate_frames(self):
        pairs = [("glyph-door", "glyph-open"), ("crawl-seal", "crawl-open")]
        pairs.extend((f"{kind}-stall", f"{kind}-stall-shut") for kind in ("spice", "silk", "relic"))
        for name, alternate in pairs:
            def frame(key, index):
                path = isles.ROOT / "scenery/sl" / (key + ".chunk")
                return art.decode_frame(path.read_bytes(), index)
            first = frame(name, 0)
            second = frame(name, 1)
            self.assertEqual(first[:2], second[:2])
            self.assertNotEqual(first, second)
            self.assertEqual(second, frame(alternate, 0))

    def test_sl_poses_have_their_own_feet(self):
        for name in ("patriarch", "matriarch", "daughter", "guard", "agent", "dirssa",
                     "chief", "warrior", "female", "druid", "doppelganger", "ruler"):
            # The historical banks sometimes anchor below the last
            # opaque row. Preserve those exact Wake registration points.
            original = json.loads((isles.ROOT / "anchors.json").read_bytes())[name]
            self.assertEqual(isles.bank(name, True), original)
            for part, anchors in isles.bank(name).items():
                chunk = isles.picture(name, part, False)
                for i, (x, y) in enumerate(anchors):
                    w, h, _ = art.decode_frame(chunk, i)
                    self.assertTrue(0 <= x < w and 0 <= y < h, (name, part, i))


@unittest.skipUnless(SL, "needs Shattered Lands")
class Staging(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl")

    def test_existing_tunnel_objects_and_drawing_order(self):
        layout = json.loads((LIVE / "collapsed-tunnel.json").read_bytes())

        def build(source):
            imports = areaart.Imports(self.stock)
            region, extra = self.stock.build(source, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.apply_art(scripts, source, extra)
            areas.doorway(scripts, source)
            edits = areastory.compile_story(imports, region, scripts)
            return list(areas.OBJECT.iter_unpack(region["ETAB", 22])), imports, edits

        old, _, _ = build(dict(layout, objects=layout["objects"][:-4]))
        new, imports, edits = build(layout)
        self.assertEqual(new, sorted(new, key=lambda row: row[1]))
        fittings = {n for n, ref in imports.refs.items() if islesart.scenery(ref) in islesart.RETROFITS}
        self.assertEqual([row for row in new if -row[-1] not in fittings], old)
        additions = [row for row in new if -row[-1] in fittings]
        self.assertCountEqual([islesart.scenery(imports.refs[-row[-1]]) for row in additions],
                              [*islesart.LAMP_SWITCHES, "crawl-seal"])
        switches = {(x // 16, y // 16): -n for x, y, _, flags, n in new
                    if ("RDFF", -n) in imports.chunks or ("RDFF", -n) in edits}
        lamps = [switches[pos] for pos in [(52, 16), (57, 20), (59, 52), (89, 68), (95, 59)]]
        self.assertEqual(len(set(lamps)), 5)
        self.assertTrue(all(row[3] & 8 for row in additions))
        self.assertIn((1736, 383), [row[:2] for row in additions])

    def test_open_glyph_copy(self):
        layout = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        closed, _ = self.stock.build(layout)
        door, = [row for _, row in layout["objects"]
                 if row and islesart.scenery(row[-1]) == "glyph-door"]
        self.assertEqual(door[:2], [1016, 1320])
        self.assertTrue(door[3] & 8)

        # Test the open state in memory, leaving the staged map locked.
        door[-1]["art"] = "grey-isles/glyph-open"
        layout["grid"].append([63, 81, 0])
        imports = areaart.Imports(self.stock)
        opened, _ = self.stock.build(layout, borrowed=imports)
        self.assertEqual(closed["ETAB", 24], opened["ETAB", 24])
        gate, = [row for row in areas.OBJECT.iter_unpack(opened["ETAB", 24])
                 if row[:2] == (1016, 1320)]
        self.assertEqual(islesart.scenery(imports.refs[-gate[-1]]), "glyph-open")
        expected = bytearray(closed["GMAP", 24])
        self.assertEqual(expected[areas.square(63, 81)], 64)
        expected[areas.square(63, 81)] = 0
        self.assertEqual(opened["GMAP", 24], expected)
        self.assertIn((63, 85), areacheck.flood(opened["GMAP", 24], [(63, 76)], set()))

    def test_scenery_and_routes(self):
        for slug, num, sky, points in (
            ("merchants-isle", 36, "open", [(30, 35), (59, 39), (41, 66), (51, 83), (69, 83),
                                              (63, 30), (88, 41), (126, 57), (72, 44), (121, 57)]),
            ("tribe-village", 16, "open", [(23, 57), (64, 41), (83, 45), (82, 48), (43, 25),
                                            (60, 52), (69, 55), (12, 59), (40, 60), (59, 65), (75, 66)]),
            ("tsalaxa-outpost", 24, "roofed", [(63, 64), (63, 26), (63, 34), (54, 14), (74, 14),
                                               (81, 17), (32, 35), (30, 55), (92, 33), (97, 17), (97, 53),
                                               (33, 67), (95, 66)]),
        ):
            path = STAGE / (slug + ".json")
            self.assertFalse((LIVE / path.name).exists())
            layout = json.loads(path.read_bytes())
            self.assertEqual((layout["area"], layout["sky"]), (num, sky))
            self.assertFalse(set(layout) & {"door", "actors", "questions", "triggers", "items", "rest"})
            region, extra = self.stock.build(layout)
            self.assertEqual(self.stock.scripts["PAL ", num], extra["PAL ", num])
            self.assertEqual(areacheck.check(self.stock, layout, region), [])
            for u in arealimits.preview(self.stock, layout):
                self.assertLessEqual(u.used, u.limit, u.name)
            g = bytearray(region["GMAP", num])
            route = areacheck.flood(g, layout["arrivals"][:1], set())
            self.assertFalse(set(points) - route)
            for _, row in layout["objects"]:
                if row and isinstance(row[-1], dict):
                    self.assertIsNotNone(islesart.scenery(row[-1]))
            if num == 24:
                # A party must be able to change wings without tripping either
                # exterior exit. The third arrival lets Check area see inside the cells.
                exits = areacheck.squares([61, 65, 5, 1]) | areacheck.squares([86, 76, 5, 1])
                hall, warehouse, inside = (63, 61), (88, 74), (63, 85)
                self.assertEqual(layout["arrivals"], [list(hall), list(warehouse), list(inside)])
                places = {(x, y) for x in (44, 51, 58, 68, 75, 82) for y in (86, 91)}
                closed = areacheck.flood(g, [hall], exits)
                self.assertIn(warehouse, closed)
                # The steps lead straight down to the glyph without changing maps.
                self.assertTrue({(63, y) for y in range(77, 81)} <= closed)
                self.assertTrue({(40, 65), (40, 75), (81, 76), (81, 60)} <= closed)
                self.assertTrue(exits | set(points) <= closed)
                self.assertFalse((places | {inside}) & route)
                self.assertTrue(places <= areacheck.flood(g, [inside], set()))
                g[areas.square(63, 81)] = 0
                opened = areacheck.flood(g, [warehouse], exits)
                self.assertTrue(closed | places | {inside} <= opened)
                self.assertEqual(opened, {(x, y) for x in range(areas.COLS)
                                          for y in range(areas.ROWS) if areacheck.walkable(g, x, y)})
            else:
                lane = [107, 55, 21, 5] if num == 36 else [0, 55, 17, 5]
                self.assertTrue(areacheck.squares(lane) <= route)
                if num == 36:
                    self.assertTrue({(63, y) for y in range(32, 54)} <= route)
                    # Every stall needs a customer square, including the relic trader.
                    stalls = {(row[0] // 16, row[1] // 16 + 1) for _, row in layout["objects"]
                              if row and isinstance(row[-1], dict) and row[-1]["art"].endswith("-stall")}
                    self.assertEqual(len(stalls), 7)
                    self.assertTrue(stalls <= route)
                    for rect in ([29, 35, 3, 1], [62, 30, 3, 1], [87, 41, 3, 1]):
                        self.assertTrue(areacheck.squares(rect) <= route)
                    # One continuous roof connects the hall and southeast loading bay.
                    roof = (areacheck.squares([47, 14, 30, 15])
                            | areacheck.squares([77, 21, 7, 8])
                            | areacheck.squares([80, 28, 18, 13]))
                    self.assertTrue(all(not areacheck.walkable(g, *p) for p in roof))
                    self.assertFalse(any((row[0] // 16, row[1] // 16) in roof
                                         and (isinstance(row[-1], int)
                                              or islesart.scenery(row[-1]) == "tent")
                                         for _, row in layout["objects"] if row))
                    # Level ground separates the eaves from the cliff, including
                    # the back of the hall and the salt cargo side of the bay.
                    apron = (areacheck.squares([45, 12, 34, 1])
                             | areacheck.squares([45, 13, 1, 17])
                             | areacheck.squares([99, 27, 1, 18]))
                    self.assertTrue(apron <= route, apron - route)
