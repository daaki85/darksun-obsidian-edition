"""A map's ground pictures kept to the 240 the game has room for."""
import glob
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areas, areatiles, icons
from dsloader.areas import SQ

SL = os.environ.get("DSUN_SL")
PALETTE = bytes(v for i in range(256) for v in (i // 4,) * 3)  # Greys, black to white.


def flat(shade, *dots):
    rows = [[shade] * SQ for _ in range(SQ)]
    for x, y, p in dots:
        rows[y][x] = p
    return icons.encode(rows)


class Fold(unittest.TestCase):
    def region(self, pictures, squares):
        region = {("TILE", n): chunk for n, chunk in pictures.items()}
        region["RMAP", 1] = bytes(squares)
        return region

    def test_a_map_with_room_is_left_alone(self):
        region = self.region({1: flat(8), 2: flat(8)}, [1, 2, 0])
        self.assertEqual(areatiles.fold(region, ("RMAP", 1), PALETTE, 2), {})
        self.assertEqual(region["RMAP", 1], bytes([1, 2, 0]))

    def test_the_likest_pictures_share_one(self):
        pictures = {1: flat(8), 2: flat(200), 3: flat(200, (3, 3, 180)), 4: flat(90)}
        region = self.region(pictures, [1, 1, 2, 2, 2, 3, 4, 0])
        self.assertEqual(areatiles.fold(region, ("RMAP", 1), PALETTE, 3), {3: 2})
        self.assertEqual(region["RMAP", 1], bytes([1, 1, 2, 2, 2, 2, 4, 0]))

    def test_the_picture_on_fewer_squares_goes(self):
        region = self.region({1: flat(100), 2: flat(110), 3: flat(8)}, [1, 2, 2, 2, 3])
        self.assertEqual(areatiles.fold(region, ("RMAP", 1), PALETTE, 2), {1: 2})

    def test_a_picture_stands_for_all_it_took_in(self):
        """Told again and again: 1 goes to 2 and 2 to 3, so 1 is shown as 3."""
        pictures = {1: flat(100), 2: flat(104), 3: flat(112), 4: flat(250)}
        region = self.region(pictures, [1] + [2] * 2 + [3] * 40 + [4] * 40)
        shown = areatiles.fold(region, ("RMAP", 1), PALETTE, 2)
        self.assertEqual(shown, {1: 3, 2: 3})
        self.assertEqual(set(region["RMAP", 1]), {3, 4})


@unittest.skipUnless(SL, "set DSUN_SL to a Shattered Lands folder")
class WithoutPillow(unittest.TestCase):
    """Pillow is the area editor's: the Loader builds maps on a Python without it (Dark Sun Recompiled's Windows
    start stopped at `from PIL import`, 2026-12-23)."""

    def pictures(self):
        import random
        rand = random.Random(7)
        return {n: icons.encode([[rand.choice((8, 9, 10, 200)) for _ in range(SQ)] for _ in range(SQ)]) for n in range(1, 9)}

    def test_the_loader_loads_without_pillow(self):
        import subprocess
        code = ("import sys; sys.modules['PIL'] = None; sys.path.insert(0, sys.argv[1]); "
                "from dsloader import areas, arealimits, areatiles; print('ok')")
        done = subprocess.run([sys.executable, "-c", code, str(Path(__file__).resolve().parents[1])],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(done.stdout.strip(), "ok", done.stderr)

    def test_the_sums_are_pillows(self):
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest("no Pillow to compare with")
        pictures = self.pictures()
        region = {("TILE", n): chunk for n, chunk in pictures.items()}
        numbers = sorted(pictures)
        self.assertEqual(areatiles._plain_differences(region, numbers, PALETTE),
                         areatiles.differences(region, numbers, PALETTE))


@unittest.skipUnless(SL, "needs Shattered Lands' files (DSUN_SL)")
class OurMaps(unittest.TestCase):
    def test_every_map_fits_the_page(self):
        stock = areas.Stock(SL, "sl", os.environ.get("DSUN_WOTR"))
        folded = {}
        for path in glob.glob(str(Path(__file__).resolve().parents[1] / "areas" / "sl" / "*.json")):
            layout = json.loads(Path(path).read_text(encoding="utf-8"))
            if areaart.needs_other(layout) and not os.environ.get("DSUN_WOTR"):
                continue
            borrowed = areaart.Imports(stock)
            region, _ = stock.build(layout, borrowed=borrowed)
            shown = set(region["RMAP", layout["area"]]) - {0}
            with self.subTest(Path(path).stem):
                self.assertLessEqual(len(shown), areatiles.ROOM)
            folded[Path(path).stem] = len(borrowed.folded)
        self.assertGreater(folded["merchants-isle"], 0)


if __name__ == "__main__":
    unittest.main()
