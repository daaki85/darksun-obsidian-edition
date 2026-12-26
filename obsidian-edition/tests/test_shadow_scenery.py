"""Check projected scenery against hand-counted pixels at map and tile edges."""
import struct
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areashadows as shade, areas, art, dataitems, icons


class SceneryShadows(unittest.TestCase):
    def setUp(self):
        self.grid = bytes(areas.COLS * areas.ROWS)
        self.files = {("OJFF", 7): struct.pack("<2xhh6xH", 1, 2, 9)}
        self.imports = SimpleNamespace(stock=SimpleNamespace(game="sl", objects={}), chunks=self.files,
                                       objects={}, fountains={})

    def test_mirror_lift_and_clipping(self):
        # Lift 1 puts the first row one pixel southeast. The second
        # projects on the anchor row, which is the last row of the map.
        bottom = areas.ROWS * 16 - 1
        last = (areas.ROWS - 1) * areas.COLS
        frame = [[41, 41, 41], [42, None, None]]
        for encode in (art.plnr_frames, art.packed_frames):
            self.files["BMP ", 9] = encode([frame])
            for flags, tile, bit in ((0, last, 15), (128, last + 1, 1)):
                with self.subTest(codec=encode.__name__, flags=flags):
                    masks = shade.coverage({"scenery": [[15, bottom, 7]]}, self.grid,
                                           [(15, bottom, 1, flags, -7)], self.imports)
                    self.assertEqual(masks, {tile: 1 << (15 * 16 + bit)})

    def test_reject_mobile_or_missing_anchors(self):
        settings = {"scenery": [[10, 20, 7]]}
        with self.assertRaisesRegex(ValueError, "No scenery"):
            shade.coverage(settings, self.grid, [(11, 20, 0, 0, 7)], self.imports)
        for kind in (1, 2):
            self.files["RDFF", 7] = dataitems.HEADER.pack(0, 0, kind, 7, 0, 0)
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "fixed scenery"):
                shade.coverage(settings, self.grid, [(10, 20, 0, 0, 7)], self.imports)

    def test_invalid_settings(self):
        for settings in ({"wall": True}, {"walls": 1}, {"paint": [[0, 0, "east"]]}):
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                shade.coverage(settings, self.grid, [], self.imports)

    def test_reject_wrong_tile_dimensions(self):
        self.imports.stock.ground = "RMAP"
        for width, height in ((15, 16), (16, 15)):
            region = {("GMAP", 1): self.grid, ("RMAP", 1): b"\x01" + self.grid[1:],
                      ("TILE", 1): icons.encode([[42] * width] * height)}
            with self.subTest(size=(width, height)), self.assertRaisesRegex(ValueError, "16 by 16"):
                shade.apply({"paint": [[0, 0, "full"]]}, region, 1, bytes(768), [], self.imports)
