"""Static and runtime floor shadows meet only once."""
from pathlib import Path
from types import SimpleNamespace
import random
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
            self.assertEqual(shade.darker("sl", bytes(pal), shade.TINTS[source])[40], 41, source)

    def test_far_end_of_a_wall_casts_nothing(self):
        grid = bytearray(128*98)
        for y in (1, 2, 3):
            grid[y*128 + 5] = 192
        masks = shade.walls(grid)
        self.assertNotIn(1*128 + 6, masks)
        self.assertEqual(masks[2*128 + 6], shade.WEST)
        self.assertEqual(masks[3*128 + 6], shade.FULL)
        self.assertEqual(shade.walls(grid, wake=True)[1*128 + 6], shade.WEST)

    def test_shade_starts_at_the_rim_of_the_rock(self):
        tunnel, base = shade.RIM
        def square(x, y): return y*128 + x
        def lit(masks, x, y): return not masks.get(square(x//16, y//16), 0) >> (y%16*16 + x%16) & 1
        grid = bytearray(128*98)
        sources = {}
        for y in range(4, 9):
            grid[square(5, y)] = 192
            sources[square(6, y)] = tunnel, base + 1 + 4  # the rim on a rock's east side
        masks = shade.walls(grid, sources=sources, source=30)
        # The rock shades its eight pixels of rim and 16 past it, as the game's tunnels do from the rock's edge.
        self.assertEqual([lit(masks, x, 7*16) for x in (96, 96+7, 96+8, 96+23, 96+24)], [False]*4 + [True])
        # A diagonal edge gives one straight strip: every row's shade is a pixel further west.
        grid = bytearray(128*98)
        sources = {}
        for n in range(8):
            for x in range(10-n):
                grid[square(x, 4+n)] = 192
            sources[square(10-n, 4+n)] = tunnel, base + 1 + 2 + 4
            sources[square(11-n, 4+n)] = tunnel, base + 1
        masks = shade.walls(grid, sources=sources, source=30)
        ends = [max(x for x in range(1, 400) if not lit(masks, x, y)) for y in range(112, 144)]
        self.assertEqual(ends, list(range(ends[0], ends[0]-32, -1)))

    def test_a_rim_across_the_map_is_no_neighbour(self):
        """A rock on one side edge of the map keeps its shade with a rim on the other edge, a row up, level or down."""
        for rock, rim, rows in ((0, 127, (9, 10, 11)), (127, 0, (10, 11, 12))):
            grid = bytearray(128*98)
            grid[10*128 + rock] = 192
            alone = shade.walls(grid, source=30)
            for row in rows:
                masks = shade.walls(grid, sources={row*128 + rim: (shade.RIM[0], shade.RIM[1] + 1)}, source=30)
                self.assertEqual({i: masks.get(i) for i in alone if i % 128 != rim},
                                 {i: mask for i, mask in alone.items() if i % 128 != rim}, (rock, row))

    def test_a_tall_wall_casts_twice_as_far(self):
        """The game's area 28 has fronts three squares tall and 32 pixels of shade, area 11 two squares and 16."""
        def shaded(source, tile):
            grid = bytearray(128*98)
            for x in range(10, 20):
                for y in range(10, 14):
                    grid[y*128 + x] = 192
            sources = {y*128 + x: (source, tile) for x in range(10, 20) for y in range(10, 14)}
            masks = shade.walls(grid, sources=sources, source=source)
            return [sum(masks.get(y*128 + 15, 0) >> (row*16) & 1 for row in range(16)) for y in (14, 15, 16)]
        self.assertEqual(shaded(28, 5), [16, 16, 0])
        self.assertEqual(shaded(11, 5), [16, 0, 0])

    def test_a_wall_ends_where_its_picture_does(self):
        """Area 11's walls stop in the middle of a square, unless the open square beside them holds their picture."""
        grid = bytearray(128*98)
        for x in range(10, 20):
            grid[20*128 + x] = 192
        def under(source):
            foot, _, _ = shade.feet(grid, {}, source)
            return foot[20*128 + 10], foot[20*128 + 15], foot[20*128 + 19]
        self.assertEqual(under(28), (shade.FULL,)*3)
        self.assertEqual(under(11), (shade.RIGHT, shade.FULL, shade.LEFT))
        grid[20*128 + 20] = 5  # a wall's picture on ground to walk on
        self.assertEqual(shade.feet(grid, {}, 11)[0][20*128 + 20], shade.LEFT)

    def test_a_blocked_floor_is_no_wall(self):
        grid = bytearray(128*98)
        grid[5*128 + 5] = 192
        self.assertFalse(shade.walls(grid, sources={5*128 + 5: (30, 51)}))
        self.assertTrue(shade.walls(grid, sources={5*128 + 5: (30, 2)}))

    def test_wake_walls_keep_to_the_helper(self):
        # DSCLOG2 shades a blocked square only with a wall northwest, or both west and north.
        rng = random.Random(5)
        grid = bytes(rng.choice((0, 0, 192)) for _ in range(128*98))
        masks = shade.walls(grid, wake=True)
        def wall(x, y): return x >= 0 and y >= 0 and grid[y*128 + x] >= 192
        for i, value in enumerate(grid):
            y, x = divmod(i, 128)
            west, north, corner = wall(x-1, y), wall(x, y-1), wall(x-1, y-1)
            full = corner or west and north
            expected = shade.FULL if full else 0 if value >= 192 else shade.WEST*west | shade.NORTH*north
            self.assertEqual(masks.get(i, 0), expected, (x, y))

    def test_merges_never_add_up_past_a_quarter(self):
        low = [(1 << n) - 1 for n in (1, 65, 129, 129)]
        ground = [*range(2, 256), 1, 1, 1, 1]
        masks = dict(zip(range(254, 258), low))
        for i, mask in shade.fit_masks(ground, masks).items():
            self.assertLessEqual((mask ^ masks[i]).bit_count(), 64)

    def test_full_map_merges_the_nearest_masks(self):
        ground = [1 + i % 85 for i in range(255)] + [1]
        masks = {i: (0, shade.FULL, shade.WEST)[i//85] for i in range(255)} | {255: shade.WEST ^ 1}
        fitted = shade.fit_masks(ground, masks)
        self.assertEqual(fitted, masks | {255: shade.WEST})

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

    def test_no_shadow_stays_behind_a_person(self):
        for kind in (1, 2, 5):  # an item, a creature, and what 58 of Wake's people are
            head = [0] * len(shade.dataitems.HEADER.unpack(bytes(shade.dataitems.HEADER.size)))
            head[2] = kind
            record = shade.dataitems.HEADER.pack(*head)
            with self.assertRaisesRegex(ValueError, "can move"):
                shade.project({}, (40, 40, 0, 0, 9), {("RDFF", 9): record})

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
