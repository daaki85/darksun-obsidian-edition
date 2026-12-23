"""Ground and things in another area's colours: still stays still, a ripple stays a ripple."""
import glob
import json
import os
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areas, art, ravshine

SL = os.environ.get("DSUN_SL")
SILT = ravshine.SL_RIPPLES[1]


def palette(silt, **still):
    """Black but for a silt ripple of the grey or colour SILT and a few still colours, {"c40": (r, g, b)}."""
    pal = bytearray(768)
    for n, i in enumerate(SILT):
        pal[3*i:3*i+3] = bytes(c + min(n, 8-n) for c in silt)
    for name, rgb in still.items():
        i = int(name[1:])
        pal[3*i:3*i+3] = bytes(rgb)
    return bytes(pal)


class Colours(unittest.TestCase):
    def test_a_still_colour_never_takes_a_moving_one(self):
        source = palette((10, 10, 40), c40=(41, 40, 40))
        target = palette((40, 40, 40), c50=(35, 35, 35))  # The ripple is nearer than the still grey.
        self.assertEqual(areaart.colours(source, target, True, same_game=True)[40], 50)
        self.assertEqual(areaart.colours(source, target, True)[40], 50)

    def test_a_ripple_of_like_ground_keeps_rippling(self):
        mapping = areaart.colours(palette((40, 38, 39)), palette((40, 40, 40), c50=(40, 38, 40)), True, same_game=True)
        self.assertEqual([mapping[i] for i in SILT], list(SILT))

    def test_a_ripple_of_other_ground_stands_still(self):
        mapping = areaart.colours(palette((40, 30, 36)), palette((10, 44, 46), c50=(41, 31, 37)), True, same_game=True)
        self.assertEqual({mapping[i] for i in SILT}, {50})


@unittest.skipUnless(SL, "set DSUN_SL to a Shattered Lands folder")
class OurMaps(unittest.TestCase):
    def pulsing(self, region, area):
        """The squares where one moving colour is most of what moves. The game's own ripples share theirs out."""
        squares, found = Counter(region["RMAP", area]), 0
        for (kind, n), chunk in region.items():
            if kind != "TILE" or not squares[n]:
                continue
            shown = Counter(p for row in art.decode_frame(chunk)[2] for p in row)
            for run in ravshine.SL_RIPPLES:
                counts = [shown[p] for p in run]
                if sum(counts) >= 8 and max(counts) > sum(counts) / 2:
                    found += squares[n]
        return found

    def test_no_ground_brightens_and_dims_at_once(self):
        stock = areas.Stock(SL, "sl", os.environ.get("DSUN_WOTR"))
        for area in (2, 5, 20, 33):
            with self.subTest(area=area):
                self.assertEqual(self.pulsing(stock.region(area), area), 0)
        for path in glob.glob(str(Path(__file__).resolve().parents[1] / "areas" / "sl" / "*.json")):
            layout = json.loads(Path(path).read_text(encoding="utf-8"))
            if "tiles" not in layout or areaart.needs_other(layout) and not os.environ.get("DSUN_WOTR"):
                continue
            region, _ = stock.build(layout, borrowed=areaart.Imports(stock))
            with self.subTest(Path(path).stem):
                self.assertEqual(self.pulsing(region, layout["area"]), 0)


if __name__ == "__main__":
    unittest.main()
