"""What the area builder writes and refuses, on the players' real game files."""
import json
import os
import sys
import struct
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areacheck, areahooks, arealimits, areanumbers, areas, areaset, areastory, dataitems, gpl, kalzith

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


@unittest.skipUnless(SL, "needs Shattered Lands")
class ShatteredLands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl", WOTR)

    def test_a_world_gift_on_a_map_without_new_art(self):
        """Save and Check area said "'NoneType' object has no attribute 'get'"."""
        for gift in ("Hooded Lantern", "Eternal Light Coin", "Windlash", "Lotulis +1"):
            with self.subTest(gift):
                layout = dict(version=1, game="sl", source=2, area=19, objects=[[None, [800, 800, 0, 0, -1063]]],
                              actors=[{"at": [800, 800, 1063], "use": {"actions": [{"give": {"gift": gift}}]}}])
                for _ in range(2):  # (nor does one build leave the gift in the next one's way)
                    self.assertTrue(arealimits.preview(self.stock, layout))

    def test_pehtucl_gives_up_his_ring_and_looks_the_same(self):
        from dsloader import npcgear, npcitems, worldgear
        owner, ring = areastory.gift_owner("Ring of Protection +1")
        chunks = {**self.stock.objects, ("RDFF", owner): dataitems.with_items(self.stock.objects["RDFF", owner], [ring])}
        chunks.update(npcgear.object_chunks(chunks, only=None))
        imports = SimpleNamespace(stock=self.stock, objects=chunks, chunks={}, numbers=areanumbers.Numbers())
        number = areastory.world_gift(imports, "Ring of Protection +1")
        self.assertEqual(owner, npcitems.PEHTUCL)
        self.assertNotIn(("OJFF", owner), imports.chunks)
        self.assertNotIn(dataitems.placed(ring), dataitems.items_of(imports.chunks["RDFF", owner]))
        self.assertEqual(worldgear.game_object_item(imports.chunks, number), dataitems.placed(ring))

    def test_a_light_is_one_more_and_leaves_no_owner(self):
        from dsloader import worldgear
        for gift, light in (("Hooded Lantern", worldgear.LANTERN_ITEM), ("Eternal Light Coin", worldgear.LIGHT_COIN_ITEM)):
            with self.subTest(gift):
                made = worldgear.data_chunks(self.stock.objects, {})
                imports = SimpleNamespace(stock=self.stock, objects={**self.stock.objects, **made}, chunks={}, numbers=areanumbers.Numbers())
                number = areastory.world_gift(imports, gift)
                self.assertEqual(worldgear.game_object_item(imports.objects, number), dataitems.placed(light))
                self.assertEqual(imports.chunks, {})
                imports.objects = self.stock.objects  # (new items off)
                self.assertEqual(areastory.world_gift(imports, gift), areastory.GIFTS[gift])

    def test_a_second_inixhide_has_its_own_picture(self):
        """The captain's Inixhide is the mod's, by its picture, by which Alagorn knows it; Legcrusher keeps his."""
        from dsloader import icons, npcitems, worldgear
        picture = 0x10000 - icons.PICTURES["Inixhide"]
        chunks = {**self.stock.objects, ("OJFF", picture): self.stock.objects["OJFF", 1022]}
        imports = SimpleNamespace(stock=self.stock, objects=chunks, chunks={})
        number = areastory.world_gift(imports, "Inixhide")
        self.assertEqual({key for key in imports.chunks}, {("OJFF", number), ("RDFF", number)})
        item = worldgear.game_object_item(imports.chunks, number)
        self.assertEqual(struct.unpack_from("<h", item)[0], -picture)
        self.assertEqual(item[2:], dataitems.placed(npcitems.CHEST_ARMOR)[2:])
        imports = SimpleNamespace(stock=self.stock, objects=self.stock.objects, chunks={})
        self.assertEqual(areastory.world_gift(imports, "Inixhide"), 1022)  # (new items off: the plain leather)

    def test_who_gives_up_a_weapon_is_not_drawn_with_it(self):
        """The Hot Springs guard kept the figure drawn with the lotulis that a new area had given to someone else."""
        kind, stock = ("OJFF", 2624), self.stock.objects  # (the guard's own copy, as worldgear makes it from 168)
        armed = stock["OJFF", 168][:12] + struct.pack("<HH", 7510, 7510)
        pack = dataitems.with_items(stock["RDFF", 168], [areastory.gift_owner("Lotulis +1")[1]])
        chunks = {**stock, kind: armed, ("RDFF", 2624): pack}
        imports = SimpleNamespace(stock=self.stock, objects=chunks, chunks={}, numbers=areanumbers.Numbers())
        areastory.world_gift(imports, "Lotulis +1")
        self.assertEqual(struct.unpack_from("<HH", imports.chunks[kind], 12), (1484, 2))
        self.assertEqual(imports.chunks[kind][:12], armed[:12])

    def test_who_has_nothing_to_fight_with_is_not_drawn_with_it(self):
        """Kurzak sat in a cell of his own pens with both his swords (Daaki, 2026-12-23)."""
        drawn, empty_hands = {}, areastory.Story.empty_hands

        def watch(story, made, objects, source, obj):
            empty_hands(story, made, objects, source, obj)
            drawn[source, bool(dataitems.items_of(made["RDFF", obj]))] = struct.unpack_from("<HH", made["OJFF", obj], 12)
        layout = json.loads((areas.LAYOUTS / "sl" / "draj-pens.json").read_text(encoding="utf-8"))
        with patch.object(areastory.Story, "empty_hands", watch):
            arealimits.preview(self.stock, layout)
        in_chains = [drawn[body, False] for body in (37, 29)]  # (Pehtucl and Kurzak; Count Kalkin's own figure has its own)
        self.assertEqual(len(set(in_chains)), 2)
        self.assertEqual([actor["at"][2]["art"] for actor in layout["actors"] if actor.get("group") == "Count's cell"],
                         ["grey-isles/kalkin-unarmed"])
        for body, (picture, script) in zip((37, 29), in_chains):
            self.assertEqual(picture, script)  # (a copy of its own)
            self.assertNotEqual(picture, struct.unpack_from("<H", self.stock.objects["OJFF", body], 12)[0])
        # Free again and in charge, he carries his guard's sword and is drawn with it.
        self.assertEqual(drawn[90, True], struct.unpack_from("<HH", self.stock.objects["OJFF", 90], 12))

    def test_who_gives_up_an_item_is_drawn_with_what_is_left(self):
        """Arant without Greenbright holds his long sword and shield. Dagger without his boots keeps the lotulis."""
        from dsloader import gff, npcgear, worldgear
        objects = gff.read_gff((Path(SL) / "SEGOBJEX.GFF").read_bytes())
        for gift, tag in (("Greenbright", "sl-258-long-sword-wood-shield"), ("Boots of Speed", "sl-394-lotulis")):
            with self.subTest(gift):
                owner, record = areastory.gift_owner(gift)
                carried = [record] + ([worldgear.weapon(*worldgear.OBSIDIAN_LOTULIS_1)] if owner == 202 else [])
                chunks = {**objects, ("RDFF", owner): dataitems.with_items(objects["RDFF", owner], carried)}
                chunks.update(npcgear.object_chunks(chunks, only=owner))
                imports = SimpleNamespace(stock=self.stock, objects=chunks, chunks={}, numbers=areanumbers.Numbers())
                areastory.world_gift(imports, gift)
                with zipfile.ZipFile(npcgear.DATA) as archive:
                    picture = json.loads(archive.read("index.json"))["sl"]["variants"][tag]["picture"]
                shown = {**chunks, **imports.chunks}
                self.assertEqual(struct.unpack_from("<H", shown["OJFF", owner], 12)[0], picture)
                self.assertIn(("BMP ", picture), shown)


    def test_what_the_owners_are_left_with(self):
        """Arant, his Cahulaks +1 in both hands, has no shield; the Announcer has the dagger his figure holds."""
        from dsloader import game, gff, npcgear, worldgear
        objects = gff.read_gff((Path(SL) / "SEGOBJEX.GFF").read_bytes())
        numbers = worldgear.header_numbers(objects)
        cahulaks = worldgear.weapon(worldgear.weaponchoice.PLAIN[worldgear.KIND("cahulaks")], 1)
        for gift, more, has, hasnt, tag in (
                ("Greenbright", [cahulaks], game.CAHULAKS_TYPE, worldgear.WOODEN_SHIELD_TYPE, "sl-258-bone-cahulaks"),
                ("Headsman", [], game.BONE_DAGGER_TYPE, game.METAL_GREAT_AXE_TYPE, None)):
            with self.subTest(gift):
                owner, record = areastory.gift_owner(gift)
                chunks = {**objects, ("RDFF", owner): dataitems.with_items(objects["RDFF", owner], [record] + more, numbers)}
                chunks.update(npcgear.object_chunks(chunks, only=owner))
                imports = SimpleNamespace(stock=self.stock, objects=chunks, chunks={}, numbers=areanumbers.Numbers())
                areastory.world_gift(imports, gift)
                kinds = [struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in dataitems.items_of(imports.chunks["RDFF", owner])]
                self.assertIn(has, kinds)
                self.assertNotIn(hasnt, kinds)
                picture, = struct.unpack_from("<H", {**chunks, **imports.chunks}["OJFF", owner], 12)
                with zipfile.ZipFile(npcgear.DATA) as archive:
                    variants = json.loads(archive.read("index.json"))["sl"]["variants"]
                self.assertEqual(picture, variants[tag]["picture"] if tag else 2219)


@unittest.skipUnless(SL and WOTR, "needs both games")
class BothGames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {"sl": areas.Stock(SL, "sl", WOTR), "wotr": areas.Stock(WOTR, "wotr", SL)}

    def test_a_rim_off_the_map_is_refused(self):
        """One far off stopped "Check all maps". One nearer was built outside the map."""
        ground = [[50, 1]] * 4
        for rim in ([200, 10, 3], [-3, 10, 3], [5000, 10, 3]):
            with self.subTest(rim), self.assertRaisesRegex(ValueError, "Expected a number"):
                self.stocks["wotr"].build(dict(
                    version=1, game="wotr", source=50, area=53, rims=[rim],
                    recast={"-5": {"kit": "cliffs", "ramp": [96, 97, 98], "land": ground, "low": ground}}))

    def test_scripts_on_a_stock_map_the_loader_adds_to(self):
        """Tyr's streets with a trigger painted on were saved, then left out: "Area script needs an end"."""
        for game, area in (("sl", 4), ("wotr", 50)):
            stock, key = self.stocks[game], ("MAS ", area)
            fields = areahooks.fields(stock.scripts)
            stock_ops = gpl.decode(stock.scripts[key], fields)
            loaders = dict(stock.scripts)
            scene = kalzith._Script()
            areastory.command(scene, 0x5D, 72)
            # (as the Loader's own scenes go in: the script's end becomes a jump past it, and one back)
            areahooks.insert(loaders, key, stock_ops, len(stock_ops) - 2, scene)
            self.assertFalse(loaders[key].endswith(b"\x31"))
            for chunks in (dict(stock.scripts), loaders):
                with self.subTest(game, plain=chunks is not loaders):
                    layout = dict(version=1, game=game, source=area, area=area, triggers=[
                        {"rect": [60 + i, 60, 1, 1], "actions": [{"message": "You see a mark."}]} for i in (0, 1)])
                    borrowed = areaart.Imports(stock)
                    region, _ = stock.build(layout, borrowed=borrowed)
                    areastory.compile_story(borrowed, region, chunks)
                    found = self.walk(gpl.decode(chunks[key], fields))
                    marks = [[a[1] for a in op.args[:4]] for op in found if op.code == 0x6A]
                    self.assertEqual([m for m in marks if m[1:] == [60, 1, 1]], [[60, 60, 1, 1], [61, 60, 1, 1]])
                    had = [op.code for op in stock_ops if op.code != 0x31]
                    self.assertEqual(sorted(op.code for op in found if op.code not in (0x31, 0x64)),
                                     sorted(had + [0x6A, 0x6A] + [0x5D] * (chunks is loaders)))

    def test_a_map_nobody_can_enter(self):
        for game, source, area in (("sl", 2, 12), ("wotr", 50, 64)):
            stock = self.stocks[game]
            layout = dict(version=1, game=game, source=source, area=area)
            for extra, told in (({}, True), ({"arrivals": [[60, 60]]}, False), ({"area": source}, False)):
                with self.subTest(game, extra=extra):
                    made = {**layout, **extra}
                    found = [f.text for f in areacheck.check(stock, made, stock.build(made)[0])]
                    self.assertEqual(any("No way in" in text for text in found), told)

    @staticmethod
    def walk(ops):
        """The commands of a map script in the order they run, by its plain jumps (its tests all passed)."""
        at, order = {op.at: i for i, op in enumerate(ops)}, []
        i = 0
        while i < len(ops) and len(order) < 2 * len(ops):
            order.append(ops[i])
            if ops[i].code == 0x31:
                break
            i = at[ops[i].args[0][1]] if ops[i].code == 0x64 else i + 1
        return order

    def test_whatever_one_map_raises_the_others_are_checked(self):
        for game, stock in self.stocks.items():
            first, second = sorted(areas.FREE[game])[-2:]
            source = 2 if game == "sl" else 50
            layouts = {f"{n}.json": dict(version=1, game=game, source=source, area=n) for n in (first, second)}
            build = stock.build

            def broken(layout, *args, **options):
                if layout["area"] == first:
                    raise struct.error("a number too big")
                return build(layout, *args, **options)
            with self.subTest(game), patch.object(stock, "build", broken), patch.object(areaset, "build", return_value=[]):
                rows = areaset.check(stock, layouts)
                self.assertEqual([(r.file, "a number too big" in r.text) for r in rows if "Cannot" in r.text],
                                 [(f"{first}.json", True)])


if __name__ == "__main__":
    unittest.main()
