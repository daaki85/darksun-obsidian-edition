"""Shattered Lands' Isles art on Wake of the Ravager's maps."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dsloader import areaart, areas, art, isles, islesart, ravdress, ravshine
from dsloader.areas import COLS, ROWS, square

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")

# Leaves and scales keep to Wake's own two green ramps. The nearest colours by number are teal.
GREEN = {53: 116, 54: 115, 55: 114, 56: 113, 188: 126, 189: 125, 190: 123, 191: 121, 192: 120, 193: 120,
         249: 122, 250: 124, 43: 113}


class Banks(unittest.TestCase):
    def test_every_piece_is_offered_in_both_games(self):
        for donor in islesart.DONORS.values():
            self.assertEqual(islesart.tile_numbers("sl", donor), islesart.tile_numbers("wotr", donor))
        for name in islesart.PIECES:
            for game in ("sl", "wotr"):
                chunks = {}
                islesart.place(chunks, game, name, 1, 1, 7)
                width, height = art.decode_frame(chunks["BMP ", 1])[:2]
                self.assertTrue(width and height, name)

    def test_wake_keeps_its_own_first_designs(self):
        for donor in islesart.DONORS.values():
            own = islesart.tiles("wotr", donor)
            for number, pixels in enumerate(own["tiles"], 1):
                if pixels:
                    self.assertIs(islesart.bank("wotr", donor, number), own)


@unittest.skipUnless(SL and WOTR, "DSUN_SL and DSUN_WOTR not set")
class Games(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sl = areas.Stock(SL, "sl")
        cls.wake = areas.Stock(WOTR, "wotr", SL)

    def test_the_colours_are_the_nearest_no_map_changes(self):
        palettes = [art.palette_colours(self.wake.palette(n)) for n in areas.SLOTS["wotr"] if n not in areas.FREE["wotr"]]
        stable = [(i, c) for i, c in enumerate(palettes[0])
                  if i and i not in ravshine.CYCLED and all(p[i] == c for p in palettes)]
        table = json.loads((isles.ROOT / "wr" / "colours.json").read_text(encoding="ascii"))
        for area, colours in table.items():
            near = ravdress.Colours(art.palette_colours(self.sl.palette(int(area))), stable)
            self.assertEqual(colours, [GREEN.get(i, near(i)) for i in range(256)], area)

    def test_ground_shows_through_a_set_on_a_map_of_wakes(self):
        donor = islesart.DONORS["druid"]
        number = next(n for n in islesart.tile_numbers("wotr", donor) if islesart.clear_colours("wotr", donor, n))
        layout = {"game": "wotr", "version": 1, "source": 1, "area": 53, "fill": 1, "grid": [], "objects": [],
                  "tiles": [[x, y, {"art": "grey-isles/druid", "tile": number}] for x in (4, 5) for y in (4, 5)],
                  "grounds": {"druid": [[1, 1, 2, 3, 4], [1, 5, 6, 7, 8]]}}
        region = self.wake.build(layout, borrowed=areaart.Imports(self.wake))[0]
        ground = region[self.wake.ground, 53]
        drawn = [ground[square(x, y)] for y in (4, 5) for x in (4, 5)]
        still = number in islesart.tiles("sl", donor)["still"]
        self.assertEqual(len(set(drawn)), 1 if still else 4)
        self.assertEqual(len(ground), COLS * ROWS)
        first = islesart.clear_colours("wotr", donor, number)[0]
        under = art.decode_frame(self.wake.region(1)["TILE", (1, 5)[first]])[2]
        over = art.decode_frame(region["TILE", drawn[0]])[2]
        clear = islesart.tiles("sl", donor)["clear"][first]
        pixels = bytes.fromhex(islesart.tiles("sl", donor)["tiles"][number-1])
        for i, p in enumerate(pixels):
            if p == clear:
                self.assertEqual(over[i // 16][i % 16], under[i // 16][i % 16])


if __name__ == "__main__":
    unittest.main()
