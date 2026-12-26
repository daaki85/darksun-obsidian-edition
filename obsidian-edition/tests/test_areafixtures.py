"""Torches, wells and other fixtures of one game on a map of the other, on the players' real game files."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areacheck, areas, dataitems, game, ravitems, worldlights  # noqa: E402
from tests.test_areahooks import GAMES  # noqa: E402

SL, WOTR = GAMES["sl"], GAMES["wotr"]


class Lights(unittest.TestCase):
    def test_a_copy_shines_like_the_light_it_is_of(self):
        self.assertEqual(worldlights.copied("sl", 140, 53), 23053)
        self.assertIsNone(worldlights.copied("wotr", 140, 53))  # The number of another picture there.
        for (game_id, picture), first in worldlights.COPIED.items():
            own = worldlights.SL if game_id == "sl" else worldlights.RAV
            for table in (worldlights.SL, worldlights.RAV):
                self.assertEqual(table[first], own[picture])
                self.assertEqual(table[first + worldlights.AREAS - 1], own[picture])
        # Out, a torch, a tripod and a candle are dark whichever game they stand in. Wake's lights have no such frame.
        self.assertEqual([worldlights.DARK.get(worldlights.copied(*key, 53))
                          for key in (("sl", 140), ("sl", 532), ("sl", 206), ("wotr", 1162))], [2, 1, 1, None])


@unittest.skipUnless(SL and WOTR, "needs both games")
class Borrowed(unittest.TestCase):
    def build(self, game_id, *things, **more):
        stock = (areas.Stock(SL, "sl", WOTR) if game_id == "sl" else areas.Stock(WOTR, "wotr", SL))
        source, area = (9, 17) if game_id == "sl" else (66, 53)
        rows = [[None, [800 + 80*i, 800, 0, 0, n if isinstance(n, dict) else -n if game_id == "sl" else n]]
                for i, n in enumerate(things)]
        imports = areaart.Imports(stock)
        layout = {"game": game_id, "source": source, "area": area, "version": 1, "name": "Test", "fill": 1,
                  "objects": rows, **more}
        stock.build(layout, borrowed=imports)
        return stock, imports

    def record(self, imports, n):
        return dataitems.records(imports.chunks["RDFF", imports.ids[n]])[0]

    def test_wakes_fixtures_in_shattered_lands(self):
        wake = [{"game": "wotr", "object": n} for n in (1088, 2232, 3015, 2951, 1317)]
        stock, imports = self.build("sl", *wake)
        kinds = {n: struct.unpack_from("<H", self.record(imports, n)[0].data, game.ITEM_TYPE)[0] for n in imports.ids}
        self.assertEqual((kinds[1088], kinds[2232], kinds[3015]), (0x43, 0x6c, 0x3d))  # worked, opened, looked at
        brazier = self.record(imports, 3015)
        names = areaart.item_names(stock, stock.resources)
        number = struct.unpack_from("<H", brazier[0].data, game.ITEM_NAME)[0]
        self.assertEqual(names[number].split(b"\0")[0], b"Brazier")
        self.assertEqual([r.number for r in brazier if r.kind == dataitems.NAME and r.level == dataitems.ATTRIBUTE],
                         [number])
        self.assertEqual(self.uses(imports), {2951: {"water": {}}, 1317: {"rest": True}})
        picture, = struct.unpack_from("<H", imports.chunks["OJFF", imports.ids[3015]], 12)
        self.assertEqual(worldlights.SL[picture], worldlights.RAV[1162])

    def test_shattered_lands_fixtures_in_wake(self):
        stock, imports = self.build("wotr", *({"game": "sl", "object": n} for n in (1233, 1326, 1332, 1131)))
        for n, kind, name in ((1233, 0x4c, b"Torch"), (1326, 0x3a, b"Chest"), (1332, 0x32, b"Fountain")):
            data = self.record(imports, n)[0].data
            self.assertEqual(struct.unpack_from("<H", data, game.ITEM_TYPE)[0], kind)
            number, = struct.unpack_from("<H", data, ravitems.ITEM_NAME)
            self.assertEqual(areaart.item_names(stock, stock.resources)[number], name)
            self.assertGreaterEqual(imports.ids[n], 25000)  # Wake gives no use to one numbered 12000 on.
        self.assertNotIn(("RDFF", imports.ids[1131]), imports.chunks)  # A door is a picture.
        torch, = struct.unpack_from("<H", imports.chunks["OJFF", imports.ids[1233]], 12)
        self.assertEqual(torch, worldlights.copied("sl", 140, 53))
        self.assertIn(("SCMD", torch), imports.chunks)  # The flame, and the bracket when it is out.

    def uses(self, imports):
        """{the original object: the use it has here}"""
        known = {obj: n for n, obj in imports.ids.items()}
        return {known.get(a["at"][2], a["at"][2]): {k: v for k, v in a.items() if k != "at"}
                for a in imports.layout["actors"]}

    def test_a_games_own_well_gives_water_too(self):
        _, imports = self.build("sl", 1332)
        self.assertEqual(self.uses(imports), {1332: {"water": {}}})

    def test_what_the_maker_wrote_stands(self):
        ref = {"game": "wotr", "object": 2951}
        written = [{"at": [800, 800, ref], "use": {"actions": [{"message": "It is dry."}]}}]
        _, imports = self.build("sl", ref, actors=written)
        self.assertEqual(set(self.uses(imports)[2951]), {"use"})

    def test_no_rest_where_the_map_forbids_it(self):
        _, imports = self.build("sl", {"game": "wotr", "object": 1317}, rest={"allowed": False})
        self.assertEqual(imports.layout.get("actors", []), [])

    def test_a_chest_keeps_its_home_colours(self):
        """Its shade is in colours that differ from area to area. Area 1 has bright pink there."""
        stock, _ = self.build("wotr")
        self.assertEqual(stock.other.homes[1326], 11)
        self.assertTrue(areacheck.item_flags(stock.other, 1326, areacheck.USES) & areaart.OPENS)


@unittest.skipUnless(SL and WOTR, "needs both games")
class OurArt(unittest.TestCase):
    """The editor shows, and a map borrows, the figures as the mod draws them."""
    def test_our_people_are_listed(self):
        stock = areas.Stock(SL, "sl", WOTR)
        self.assertEqual((stock.names[3150], stock.names[2666], stock.other.names[7000]),
                         ("Celgor", "Dead Body", "Feyr"))
        self.assertEqual(struct.unpack_from("<H", stock.objects["OJFF", 3150], 12)[0], 3150)
        for kind, n in (("BMP ", 3150), ("BMP ", 3151), ("BMP ", 7000)):
            self.assertIn((kind, n), stock.objects if n != 7000 else stock.other.objects)

    def test_a_borrowed_figure_is_the_redrawn_one(self):
        from dsloader import gff, ravfigures
        stock = areas.Stock(SL, "sl", WOTR)
        original = gff.read_gff((Path(WOTR) / "OBJEX.GFF").read_bytes())
        redrawn = ravfigures.object_chunks(original)
        obj = next(n for kind, n in redrawn if kind == "OJFF")
        self.assertNotEqual(stock.other.objects["OJFF", obj], original["OJFF", obj])
        picture, = struct.unpack_from("<H", stock.other.objects["OJFF", obj], 12)
        self.assertNotIn(("BMP ", picture), original)


if __name__ == "__main__":
    unittest.main()
