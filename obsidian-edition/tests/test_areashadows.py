"""Static and runtime floor shadows meet only once."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areashadows as shade, areas, icons


class Shadows(unittest.TestCase):
    def test_pale_ground_takes_a_plain_shade(self):
        # Orange sand keeps the game's own warm shade. Pale floors must not turn red.
        greys = [(i, i, i) for i in range(256)]
        greys[40:46] = [(200, 176, 136), (148, 128, 104), (148, 100, 108), (220, 140, 70), (166, 95, 51), (148, 92, 60)]
        table = shade.darker("sl", bytes(v for c in greys for v in c))
        self.assertEqual(table[40], 41)
        self.assertGreater(greys[table[43]][0], greys[table[43]][2] + 80)

    def test_walls_and_clipping(self):
        grid = bytearray(128*98)
        grid[0] = grid[127] = grid[-1] = 192
        self.assertEqual(shade.walls(grid), {1: shade.WEST, 128: shade.NORTH,
                                             129: shade.FULL, 255: shade.NORTH})
        grid[129] = 255
        self.assertNotIn(129, shade.walls(grid))
        self.assertEqual(shade.walls(grid, True)[129], shade.FULL)
        self.assertEqual(shade.WEST | shade.NORTH, shade.FULL)
        self.assertEqual(shade.WEST & shade.NORTH, 0)

    def test_no_double_shade(self):
        grid = bytearray(128*98)
        grid[0] = 192
        imports = SimpleNamespace(stock=SimpleNamespace(game="wotr"))
        marks = {"paint": [[1, 0, "full"], [1, 1, "full"]]}
        self.assertEqual(shade.coverage(marks, grid, [], imports), {1: shade.NORTH, 129: 0})
        imports.stock.game = "sl"
        masks = shade.coverage({"walls": True, "paint": [[1, 0, "erase"]]}, grid, [], imports)
        self.assertEqual(masks[1], 0)
        self.assertEqual(masks[129], shade.FULL)

    def test_optional_variations_yield_to_shadows_only_when_full(self):
        ground = bytes(range(1, 256)) + bytes([1, 254, 255])
        primary = {254: 1, 255: 2}
        self.assertEqual(shade.fit_variations(ground, {}, primary), ground)
        masks = {255: shade.FULL, 256: shade.FULL}
        fitted = shade.fit_variations(ground, masks, primary)
        self.assertEqual(fitted[255:], bytes([1, 1, 2]))
        self.assertEqual(fitted[:254], ground[:254])
        self.assertEqual(len({(v, masks.get(i, 0)) for i, v in enumerate(fitted)}), 255)

    def test_exhaustion_and_reuse(self):
        imports = SimpleNamespace(stock=SimpleNamespace(game="sl", ground="RMAP"))
        region = {("TILE", 1): icons.encode([[88]*16]*16),
                  ("GMAP", 1): bytes(128*98), ("RMAP", 1): bytes(range(1, 256)) + b'\x01'}
        marks = {"paint": [[0, 0, "full"]]}
        pal = bytes(i//4 for i in range(256) for _ in range(3))
        with self.assertRaisesRegex(ValueError, "No tile numbers"):
            shade.apply(marks, region, 1, pal, [], imports)
        marks["paint"].append([127, 1, "full"])
        shade.apply(marks, region, 1, pal, [], imports)
        self.assertEqual(imports.shadow_tiles, 1)
        self.assertNotEqual(region["TILE", 1], imports.lit_tiles["TILE", 1])
