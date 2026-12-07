"""The play kit's regionmap.py (playtest/, beside the mod; skipped where it isn't): its frame decoding on
made-up frames, and a whole region of each game drawn from the games' files (DSUN_SL, DSUN_WOTR).
Its pictures matched John Glassmyer's region-tool, which it is ported from, pixel for pixel on all 52
regions of both games (2026-12-07)."""

import importlib.util
import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(HERE, "..", "playtest", "regionmap.py")
HAVE = os.path.exists(TOOL) and all(importlib.util.find_spec(m) for m in ("numpy", "PIL"))
SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


def load():
    spec = importlib.util.spec_from_file_location("regionmap", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@unittest.skipUnless(HAVE, "needs playtest/regionmap.py, numpy and Pillow")
class FrameTests(unittest.TestCase):
    def setUp(self):
        self.rm = load()

    def test_rows_of_runs(self):
        # 300 wide, 2 high: row 0 three plain pixels at x 0; row 1 a colour four times at x 256 + 2.
        frame = struct.pack("<HH", 300, 2)
        frame += bytes((0, 0, 0x80, 3, 4, 0x04, 7, 8, 9))        # y 0, x 0, last run, 3 pixels
        frame += bytes((1, 2, 0x81, 4, 2, 0x07, 5))               # y 1: x 2 + 256, repeat 5 x4
        frame += b"\xff"
        f = self.rm.decode_frame(frame, 0)
        self.assertEqual((f.w, f.h), (300, 2))
        self.assertEqual(list(f.pix[0, :4]), [7, 8, 9, 0])
        self.assertEqual(list(f.mask[0, :4]), [True, True, True, False])
        self.assertEqual(list(f.pix[1, 258:262]), [5, 5, 5, 5])
        self.assertEqual(int(f.mask[1].sum()), 4)

    def test_plnr(self):
        # 5 x 1, 2-bit codes, colours [0, 10, 20, 30]: code 2, then 0 1 (the last code three times
        # more), then 0 0 (clear: it also makes the last code 0, as DSUN.EXE).
        codes = [2, 0, 1, 0, 0]
        bits = "".join(format(c, "02b") for c in codes).ljust(16, "0")
        frame = struct.pack("<HH", 5, 1) + b"\xffPLNR" + bytes((2, 0, 10, 20, 30))
        frame += int(bits, 2).to_bytes(2, "big")
        f = self.rm.decode_frame(frame, 0)
        self.assertEqual(list(f.pix[0]), [20, 20, 20, 20, 0])
        self.assertEqual(list(f.mask[0]), [True, True, True, True, False])


@unittest.skipUnless(HAVE, "needs playtest/regionmap.py, numpy and Pillow")
class GameRegionTests(unittest.TestCase):
    def draw(self, game, region, rav):
        rm = load()
        names, others, _ = rm.region_files(game, rav)
        img = rm.render(rm.Files([os.path.join(game, names[region])] + others))
        self.assertEqual(img.size, (2048, 1568))
        # Ground everywhere, in the region's colours (black only where the art is: caves' surrounds).
        black = sum(1 for p in img.getdata() if p == (0, 0, 0))
        self.assertLess(black, 2048 * 1568 // 4)
        self.assertGreater(len(img.getcolors(1 << 16) or ()), 64)

    @unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
    def test_shattered_lands_region_02(self):
        self.draw(SL, "RGN02.GFF", False)

    @unittest.skipUnless(WOTR, "needs DSUN_WOTR (Wake of the Ravager's folder)")
    def test_ravager_first_region(self):
        self.draw(WOTR, "RGN001.GFF", True)


if __name__ == "__main__":
    unittest.main()
