"""What lets Dark Sun Recompiled's shadows follow the clock: the table of the maps and the hour's record (sunshade.py)."""
import json
import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import game, icons, kalzith, nighttint, sunshade, tome  # noqa: E402

CELLS = sunshade.COLS * sunshade.ROWS


def parts(data):
    """({picture: kind}, {object: kind}, {area: its part}) of a file, read as the program reads it."""
    assert data[:8] == sunshade.MAGIC
    counts = struct.unpack_from("<3H", data, 8)
    at, lists = 14, []
    for n in counts[:2]:
        lists.append(dict(struct.unpack_from("<HB", data, at + 3 * i) for i in range(n)))
        at += 3 * n
    return *lists, {region: data[start:] for region, start in (struct.unpack_from("<HxxI", data, at + 8 * i) for i in range(counts[2]))}


class Sunshade(unittest.TestCase):
    def test_the_hour(self):
        """The game's clock starts at 8:00; no clock is minute 0."""
        for seconds, minute in ((0, 8 * 60), (16 * 3600, 0), (game.DAY + 59, 8 * 60), (None, -1)):
            record = sunshade.record(seconds)
            self.assertEqual((len(record), record[:4], struct.unpack_from("<H", record, 4)[0]), (sunshade.RECORD_SIZE, b"SUN1", minute + 1))
            self.assertEqual(record[-1], sum(record[:-1]) & 255)
        self.assertGreaterEqual(sunshade.RECORD_AT, nighttint.BOOK_AT + len(nighttint.BOOK_MARK))

    def test_table(self):
        """A walled map's feet and colors, a roof cut out of the sky, an indoor map left out, a map of ours all sky."""
        region, wall = 0x29, 20 * sunshade.COLS + 30
        ways = bytearray(CELLS)
        for i in range(3):
            ways[wall + i] = 192
        chunks = {("GMAP", region): bytes(ways), ("RMAP", region): bytes(CELLS)}
        roofed = {("GMAP", 5): bytes(CELLS), ("RMAP", 5): bytes([1]) * CELLS}
        casts, walls, areas = parts(sunshade.table("sl", {region: chunks, 5: roofed}, {region}, {}, {region: ((0, 0, 1, 0),)}, [25]))
        self.assertEqual((casts, walls, set(areas)), (sunshade.CASTS["sl"], {}, {region, 25}))
        part, sky = areas[region], CELLS // 8
        self.assertEqual(part[0], 0b11111100)
        self.assertEqual({n: part[sky + n] for n in range(256) if part[sky + n]}, {dark: lit for dark, (lit, _) in sunshade.LIFTS[region].items()})
        count, = struct.unpack_from("<H", part, sky + 512)
        feet = [struct.unpack_from("<HB", part, sky + 514 + 36 * i) for i in range(count)]
        self.assertTrue({wall, wall + 1, wall + 2} <= {square for square, _ in feet})
        self.assertEqual({height for _, height in feet}, {32})
        self.assertEqual(areas[25][:sky + 514], b"\xff" * sky + bytes(514))

    def test_no_wall_at_the_void(self):
        """The void round area 0Dh is shut too, and casts nothing."""
        region = 0x0D
        ways, tiles = bytearray(CELLS), bytearray(CELLS)
        ways[500], tiles[500] = 192, 1
        ways[900], tiles[900] = 192, 30
        part = parts(sunshade.table("sl", {region: {("GMAP", region): bytes(ways), ("RMAP", region): bytes(tiles)}}, {region}, {}, {}))[2][region]
        count, = struct.unpack_from("<H", part, CELLS // 8 + 512)
        squares = {struct.unpack_from("<H", part, CELLS // 8 + 514 + 36 * i)[0] for i in range(count)}
        self.assertIn(900, squares)
        self.assertNotIn(500, squares)

    def test_things_on_plain_floor(self):
        """A rock or a fence shuts its squares and is no wall: its floor lies open elsewhere. A shaded tile there is a wall's, and stays."""
        region = 0x2A
        dark = next(iter(sunshade.LIFTS[region]))
        ways, tiles = bytearray(CELLS), bytearray([1]) * CELLS
        ways[500], ways[900] = 192, 192
        tiles[900:903] = bytes([2]) * 3
        chunks = {("GMAP", region): bytes(ways), ("RMAP", region): bytes(tiles),
                  **{("TILE", n): icons.encode([[dot] * 16 for _ in range(16)]) for n, dot in ((1, 7), (2, dark))}}
        self.assertEqual(sunshade._things(region, chunks), {500})
        end = sunshade.THINGS_ALSO[region][0]  # (a fence's end on a shaded floor)
        tiles[end], ways[end] = 2, 192
        self.assertEqual(sunshade._things(region, {**chunks, ("GMAP", region): bytes(ways), ("RMAP", region): bytes(tiles)}), {500, end})
        self.assertEqual(sunshade._things(0x0D, chunks), frozenset())
        part = parts(sunshade.table("sl", {region: chunks}, {region}, {}, {}))[2][region]
        count, = struct.unpack_from("<H", part, CELLS // 8 + 512)
        feet = {struct.unpack_from("<H", part, at)[0]: part[at + 2:at + 36] for at in range(CELLS // 8 + 514, CELLS // 8 + 514 + 36 * count, 36)}
        self.assertTrue(any(feet[900]))
        self.assertEqual(feet[500], bytes(34))  # (named, with no foot: the program else takes it for a wall's top)

    def test_moved_pictures(self):
        """The crystals' pictures under the numbers the Loader's copy has them by."""
        moved = {**{kalzith.SCROLL_OBJECT + k: kalzith.MOVED_ICONS + k for k in range(6)}, **{book.object: book.moved for book in tome.BOOKS}}
        self.assertLessEqual(sunshade.MOVED.items(), moved.items())
        named = {*sunshade.CASTS["sl"], *(picture for of, _ in sunshade.SHADES for picture in of)}
        self.assertEqual(named & moved.keys(), sunshade.MOVED.keys())
        self.assertFalse(sunshade.CASTS["sl"].keys() & moved.keys())

    def test_shade_in_pictures(self):
        """The end of Shattered Lands' file: each picture with shade drawn in, and the shade's numbers. The sequel's has none."""
        data = sunshade.table("sl", {}, (), {}, {})
        self.assertEqual(data[-8:-4], b"BARE")
        at, = struct.unpack("<I", data[-4:])
        sets, = struct.unpack_from("<H", data, at)
        numbers = [int.from_bytes(data[at + 2 + 32 * i:at + 34 + 32 * i], "little") for i in range(sets)]
        at += 2 + 32 * sets
        count, = struct.unpack_from("<H", data, at)
        self.assertEqual(at + 2 + 3 * count, len(data) - 8)
        found = dict(struct.unpack_from("<HB", data, at + 2 + 3 * i) for i in range(count))
        self.assertEqual(len(found), sum(len(pictures) for pictures, _ in sunshade.SHADES))  # (no picture twice)
        for pictures, shade in sunshade.SHADES:
            for picture in pictures:
                self.assertEqual({n for n in range(256) if numbers[found[sunshade.MOVED.get(picture, picture)]] >> n & 1}, shade)
        self.assertNotIn(b"BARE", sunshade.table("wotr", {}, (), {}, {}))

    def test_no_picture_twice(self):
        for stands, bulky in ((sunshade.SL_STANDS, sunshade.SL_BULKY), (sunshade.WOTR_STANDS, sunshade.WOTR_BULKY)):
            self.assertFalse(stands & bulky)
        self.assertFalse(sunshade.SL_PALES & (sunshade.SL_STANDS | sunshade.SL_BULKY))

    def test_written_or_taken_away(self):
        """No maps to read: a file with none. One that can't be read: no file, not a stopped start."""
        with tempfile.TemporaryDirectory() as folder:
            dest = os.path.join(folder, sunshade.FILES["sl"])
            with open(os.path.join(folder, "sl-areas.json"), "w") as f:
                json.dump({"25": ["open", None], "24": ["roofed", None], "38": None}, f)
            sunshade.write("sl", folder, folder)
            with open(dest, "rb") as f:
                self.assertEqual(set(parts(f.read())[2]), {25})
            with open(os.path.join(folder, "RGN29.GFF"), "wb") as f:
                f.write(b"no map")
            sunshade.write("sl", folder, folder)
            self.assertFalse(os.path.exists(dest))


if __name__ == "__main__":
    unittest.main()
