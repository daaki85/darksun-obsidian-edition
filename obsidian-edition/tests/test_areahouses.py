"""The game's cut-away houses (area 11), borrowed in another map's colours, and Draj's staged maps built with them."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import arearecast, areas, areastory, art

DRAJ = Path(__file__).resolve().parents[1] / "draj" / "areas" / "sl"
WALL, BARE, SIDE_WALL = 7, 45, 14  # tiles of area 11: a wall's face, trodden earth, sand with a wall down its east half
RULE = {"kit": "houses", "ramp": list(range(130, 142)), "floor": list(range(100, 112))}


class Kit(unittest.TestCase):
    def test_it_holds_numbers_only(self):
        kit = arearecast.kit("houses")
        self.assertEqual(set(kit), {"about", "area", "rock", "floor", "low", "land", "walls", "shade", "stone"})
        self.assertFalse(kit["low"] or kit["land"] or kit["walls"] or kit["shade"])
        for part in ("rock", "floor"):
            colours = [c for step in kit[part] for c in step]
            self.assertEqual(len(colours), len(set(colours)))
        for first, last in kit["stone"].values():
            self.assertTrue(0 <= first <= last < arearecast.SIDE)


# Meant to be shut: the jaguars' cages behind their bone bars (west, north, east and south squares).
CAGES = {17: [(91, 83, 95, 87)],  # the market's bone pen, until its pegs are drawn
         32: [(39, 7, 105, 21), *((left, 51, left + 5, 60) for left in (97, 104, 118))]}  # past the king's bars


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
        for path in sorted(DRAJ.glob("*.json")):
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
        self.assertEqual(found, {17: "draj-market.json", 23: "draj-villa.json", 32: "draj-pyramid.json"})

    def test_draj_is_staged_and_no_player_gets_it(self):
        self.assertIn(DRAJ.parent, areastory.STAGED)
        staged = {path.name for path, _ in areas.saved_layouts("sl")}
        live = {path.name for path, _ in areas.saved_layouts("sl", staged=False)}
        self.assertLess({"draj-market.json", "draj-villa.json", "draj-pyramid.json"}, staged)
        self.assertFalse([name for name in live if name.startswith("draj")])


if __name__ == "__main__":
    unittest.main()
