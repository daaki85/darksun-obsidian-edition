"""The Dragon of Crimson Sands (dsloader/crimsonsands.py), on made-up pictures of the right sizes. With DSUN_CRIMSON, a folder with a
copy of that game, and DSUN_SL or DSUN_WOTR, the real one too."""
import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_core import build_gff

from dsloader import art, crimsonsands, isles, launch, sprites, ssiart


def drawn(width, height, colour):
    return [[colour if (x + y) % 3 else None for x in range(width)] for y in range(height)]


def copies():
    """{version: its files' pictures}, each frame in a colour of its own: both hold the same figure."""
    last = [drawn(*size, 200 + i) for i, size in enumerate(crimsonsands.SIZES)]
    # (version 1.0's front and back are smaller)
    first = [rows if len(rows[0]) > 40 or i in (2, 13, 23) else drawn(28, 48, 200 + i) for i, rows in enumerate(last)]
    return {"last": {"BMP ": last[:15], "CBMP": last[15:]}, "1.0": {"BMP ": first[:3] + first[15:] + first[3:15]}}


class TheDragon(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.settings = {}
        patch = mock.patch.object(launch, "load_settings", lambda *a, **k: dict(self.settings))
        patch.start()
        self.addCleanup(patch.stop)

    def put(self, place, banks, name="Objex.gff"):
        place.mkdir(parents=True, exist_ok=True)
        (place / name).write_bytes(build_gff({(kind, crimsonsands.DRAGON): sprites.encode_frames(rows) for kind, rows in banks.items()}))
        return place

    def test_every_version_gives_one_figure(self):
        for version, banks in copies().items():
            with self.subTest(version):
                self.settings[crimsonsands.SETTING] = str(self.put(self.folder / version / "inside", banks).parent)
                points = isles.bank("dragon")
                for part, count, first in (("base", 15, 0), ("combat", 11, 15)):
                    data = isles.picture("dragon", part, True)
                    self.assertEqual(struct.unpack_from("<H", data, 4)[0], count)
                    self.assertEqual(len(points[part]), count)
                    for i, (x, y) in enumerate(points[part]):
                        width, height, rows = art.decode_frame(data, i)
                        self.assertTrue(0 <= x < width and 0 <= y < height, (part, i))
                        if first + i < crimsonsands.FRAMES:
                            self.assertEqual((width, height), crimsonsands.SIZES[first + i])
                            self.assertEqual({p for row in rows for p in row} - {None}, {200 + first + i})

    def test_it_moves_every_way(self):
        self.settings[crimsonsands.SETTING] = str(self.put(self.folder, copies()["last"]))
        for rav in (False, True):
            script = isles.motion("dragon", rav)
            steps = (len(script) - 72) // 8
            for slot in (way + does for way in range(0, 32, 8) for does in (0, 1, 3, 4, 5, 7)):
                at, = struct.unpack_from("<H", script, 2 * slot)
                self.assertLess(at, steps, slot)
                self.assertTrue(script[72 + 8 * at + 2] & 64)  # (it stands on its foot point)

    def test_without_it_or_with_something_else(self):
        self.assertIsNone(crimsonsands.find())
        with self.assertRaisesRegex(ValueError, "Crimson Sands"):
            isles.picture("dragon", "base", False)
        other = {"BMP ": [drawn(30, 40, 200)] * 15, "CBMP": [drawn(30, 40, 200)] * 9}
        for name, banks in (("short", {"BMP ": other["BMP "][:3]}), ("another", other)):
            self.assertIsNone(crimsonsands.objects_in(str(self.put(self.folder / name, banks))))
        broken = self.folder / "broken"
        broken.mkdir()
        (broken / "OBJEX.GFF").write_bytes(b"GFFI")
        self.assertIsNone(crimsonsands.objects_in(str(broken)))
        self.assertIsNone(crimsonsands.objects_in(str(self.folder / "nowhere")))

    def test_found_beside_either_game(self):
        game = self.folder / "Dark Sun"
        game.mkdir()
        put = self.put(self.folder / "Dark Sun Online - Crimson Sands", copies()["last"])
        for setting in ("game_dir", "wotr_dir"):
            self.settings = {setting: str(game)}
            self.assertEqual(crimsonsands.find(), str(put / "Objex.gff"))

    def test_the_colours_are_the_same_on_every_map(self):
        # (Shattered Lands' other numbers change from map to map, and some of them move)
        steady = {*range(16, 29), *range(30, 80), *range(128, 224), *range(249, 255)} - {252}
        self.assertLessEqual(set(crimsonsands.SHATTERED_LANDS.values()), steady)

    def test_no_map_needs_the_other_game_for_it(self):
        from dsloader import areaart
        layout = {"objects": [[None, [64, 64, 0, 0, {"art": ssiart.DRAGON}]]]}
        for game in ("sl", "wotr"):
            self.assertFalse(areaart.needs_other({**layout, "game": game}))


class InAGame(unittest.TestCase):
    """On a map of each game that is here: the Dragon with Crimson Sands, the stand-in without."""

    def test_on_a_map(self):
        from dsloader import areaart, areas, dataitems, game, ravager
        here = [g for g in ("sl", "wotr") if os.getenv("DSUN_" + g.upper())]
        if not here:
            self.skipTest("Needs a game")
        copy = os.getenv("DSUN_CRIMSON")
        for name in here:
            stock = areas.Stock(os.environ["DSUN_" + name.upper()], name)
            rav = name == "wotr"
            for folder in filter(None, ("", copy)) if copy else ("",):
                with self.subTest(name, copy=bool(folder)), \
                        mock.patch.object(launch, "load_settings", lambda *a, **k: {crimsonsands.SETTING: folder}):
                    imports = areaart.Imports(stock, stock.objects)
                    obj = imports.resolve({"art": ssiart.DRAGON, "stats": {"hp": 99}})
                    pic, = struct.unpack_from("<H", imports.chunks["OJFF", obj], 12)
                    look = "dragon" if folder else crimsonsands.STAND_IN
                    self.assertEqual(imports.chunks["BMP ", pic], isles.picture(look, "base", rav))
                    record = dataitems.records(imports.chunks["RDFF", obj])[0][0].data
                    at = ravager.creature_field(game.CREATURE_NAME) if rav else game.CREATURE_NAME
                    self.assertEqual(record[at:at + 7], b"Dragon\0")
                    self.assertEqual(struct.unpack_from("<h", record)[0], 99)


if __name__ == "__main__":
    unittest.main()
