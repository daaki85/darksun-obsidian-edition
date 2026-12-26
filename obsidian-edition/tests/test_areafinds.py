"""Things to find in furniture and bones that the games never let anyone search, on the players' real game files."""
import json
import struct
import sys
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))
from dsloader import areaart, areacheck, areas, areastory, dataitems, game, islesart, usable  # noqa: E402
from tests.test_areahooks import GAMES  # noqa: E402

SL, WOTR = GAMES["sl"], GAMES["wotr"]
CLUB, CERAMIC = 1185, 1388
# Llod's obelisk gems, Dinos's necklace, the poisoned guava, a pot of water, grain and rope: the stories count these.
NEVER = {*range(1347, 1353), 1107, 31031, 1095, 1213, 1254, 30106}


class Built(unittest.TestCase):
    def build(self, stock, ref, **actor):
        rav = stock.game == "wotr"
        placed = ref if isinstance(ref, dict) or rav else -ref
        layout = {"version": 1, "game": stock.game, "source": 66 if rav else 9, "area": 53 if rav else 17, "name": "Test",
                  "fill": 1, "objects": [[None, [800, 800, 0, 0, placed]]], "actors": [{"at": [800, 800, ref], **actor}]}
        imports = areaart.Imports(stock)
        region, extra = stock.build(layout, borrowed=imports)
        scripts = {**stock.scripts, **extra}
        areas.doorway(scripts, layout)
        made = areastory.compile_story(imports, region, scripts)
        at, = [row[4] for row in areas.OBJECT.iter_unpack(region["ETAB", layout["area"]]) if row[:2] == (800, 800)]
        return {**stock.objects, **imports.chunks, **made}, abs(at)

    def found(self, stock, ref):
        """What the piece REF is as a container: its type opens, its name number and what is in it."""
        objects, n = self.build(stock, ref, loot=[CLUB, CERAMIC] if stock.game == "sl" else [609])
        records = dataitems.records(objects["RDFF", n])[0]
        opens = areacheck.item_flags(stock, n, areacheck.USES, objects) & areaart.OPENS
        self.fixed = areacheck.item_flags(stock, n, objects=objects) & usable.SCENERY
        name, = struct.unpack_from("<H", records[0].data, 20 if stock.game == "wotr" else game.ITEM_NAME)
        inside = [-struct.unpack_from("<h", data)[0] for data in dataitems.items_of(objects["RDFF", n])]
        return bool(opens), name, inside, objects["OJFF", n], records


@unittest.skipUnless(SL, "needs Shattered Lands")
class ShatteredLands(Built):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl", WOTR)

    def test_furniture_that_was_a_picture_opens_under_its_own_name(self):
        for ref in sorted(islesart.HOLDS, key=str):
            with self.subTest(ref):
                piece = {"art": "grey-isles/" + ref} if isinstance(ref, str) else ref
                opens, name, inside, picture, records = self.found(self.stock, piece)
                self.assertTrue(opens)
                self.assertTrue(self.fixed)  # (nobody puts a cupboard in a pack)
                self.assertEqual(name, islesart.LOOKS[ref])
                self.assertEqual([r.number for r in records if r.kind == dataitems.NAME
                                  and r.level == dataitems.ATTRIBUTE and r.of == 0], [name])  # (Look reads this one)
                self.assertEqual(inside, [CLUB, CERAMIC])
                self.assertTrue(struct.unpack_from("<H", picture)[0] & 0x10)  # (or the eye passes over it)
                if isinstance(ref, int):
                    self.assertEqual(picture[2:], self.stock.objects["OJFF", ref][2:])  # (looks as it did)

    def test_a_wardrobe_opens_and_stays_a_wardrobe(self):
        for ref in (1217, 1218, 1220):
            with self.subTest(ref):
                own, = struct.unpack_from("<H", areastory.item(self.stock.objects, ref), game.ITEM_NAME)
                self.assertFalse(areacheck.item_flags(self.stock, ref, areacheck.USES) & areaart.OPENS)
                self.assertEqual(self.found(self.stock, ref)[:3], (True, own, [CLUB, CERAMIC]))

    def test_the_games_own_containers_keep_their_record(self):
        for ref in (1060, 1077, 1564, 2266, 2294):
            with self.subTest(ref):
                own = areastory.item(self.stock.objects, ref)
                records = self.found(self.stock, ref)[4]
                self.assertEqual(records[0].data[2:], own[2:])

    def test_a_rock_holds_nothing(self):
        for ref in (10160, {"art": "grey-isles/obelisk"}):
            with self.subTest(ref), self.assertRaisesRegex(ValueError, "openable chest"):
                self.build(self.stock, ref, loot=[CLUB])

    def test_our_maps_finds(self):
        placed = 0
        for path in sorted((MOD / "areas/sl").glob("*.json")):
            layout = json.loads(path.read_bytes())
            for actor in layout.get("actors", []):
                if "loot" not in actor or "mood" in actor:
                    continue
                with self.subTest(map=path.stem, at=actor["at"]):
                    placed += 1
                    self.assertFalse(NEVER.intersection(n for n in actor["loot"] if isinstance(n, int)))
                    for n in actor["loot"]:
                        self.assertIn(("RDFF", n), self.stock.objects)
        self.assertGreater(placed, 100)


@unittest.skipUnless(SL and WOTR, "needs both games")
class Wake(Built):
    def test_shattered_lands_furniture_opens_there_too(self):
        stock = areas.Stock(WOTR, "wotr", SL)
        chest, = struct.unpack_from("<H", areastory.item(stock.objects, 2201), 20)
        for ref in ({"game": "sl", "object": 9552}, {"art": "grey-isles/crate"}, {"art": "grey-isles/chest"}, 2201):
            with self.subTest(ref):
                self.assertEqual(self.found(stock, ref)[:3], (True, chest, [609]))


if __name__ == "__main__":
    unittest.main()
