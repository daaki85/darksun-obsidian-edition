"""Static and runtime floor shadows meet only once."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areashadows as shade, areas, icons


class Shadows(unittest.TestCase):
    def test_shades_as_the_game_does(self):
        # Lit colours from the game's palettes with the shade its own maps give them, and a greyer
        # and a redder one beside it that a wrong tint would take.
        cases = {3: ((39, 24, 12), (30, 16, 6), (28, 18, 10), (33, 19, 9)),
                 11: ((53, 44, 44), (43, 35, 35), (38, 33, 33), (45, 33, 30)),
                 30: ((36, 28, 20), (28, 21, 14), (24, 21, 18), (31, 19, 10))}
        for source, colours in cases.items():
            pal = bytearray(768)
            pal[120:132] = bytes(v for c in colours for v in c)
            self.assertEqual(shade.darker("sl", bytes(pal), source)[40], 41, source)

    def test_far_end_of_a_wall_casts_nothing(self):
        grid = bytearray(128*98)
        for y in (1, 2, 3):
            grid[y*128 + 5] = 192
        masks = shade.walls(grid)
        self.assertNotIn(1*128 + 6, masks)
        self.assertEqual(masks[2*128 + 6], shade.WEST)
        self.assertEqual(masks[3*128 + 6], shade.FULL)
        self.assertEqual(shade.walls(grid, wake=True)[1*128 + 6], shade.WEST)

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
