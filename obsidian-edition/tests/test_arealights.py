"""A placed person's torch or lantern: from the layout to the light the game draws and the one a foe drops."""
import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import (areacheck, arealights, areas, areaweather, dataitems, game, gff, icons, kalzith, nighttint,  # noqa: E402
                      npclights, ravager, worldlights)
from tests.test_areaeditpages import Pages as EditorPages  # noqa: E402

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
SOURCE, AREA = {"sl": 2, "wotr": 50}, {"sl": 17, "wotr": 64}
PERSON = {"sl": 212, "wotr": 216}
FOE = {"sl": 289, "wotr": 204}
BEAST = {"sl": "Mastyrial", "wotr": "Feyr"}


def layout(name, *actors, **more):
    """ACTORS: (a stock object, what its actor has)."""
    rows = [([1504, 448 + 32 * i, n], extra) if name == "sl" else ([704, 560 + 32 * i, n], extra)
            for i, (n, extra) in enumerate(actors)]
    return {"version": 1, "game": name, "source": SOURCE[name], "area": AREA[name], "name": "Shore",
            "objects": [[None, [x, y, 0, 0, n]] for (x, y, n), _ in rows],
            "actors": [{"at": at, "mood": "peaceful", **extra} for at, extra in rows], **more}


class Rules(unittest.TestCase):
    def test_what_an_actor_can_have(self):
        self.assertIsNone(arealights.check({"at": [1, 1, 1]}))
        self.assertEqual(arealights.check({"light": "lantern", "mood": "talk"}), "lantern")
        for actor, words in (({"light": "candle", "mood": "talk"}, "torch or lantern"), ({"light": 1, "mood": "talk"}, "torch or"),
                             ({"light": ["torch"], "mood": "talk"}, "torch or"), ({"light": "torch", "loot": []}, "Only a person")):
            with self.subTest(actor), self.assertRaisesRegex(ValueError, words):
                arealights.check(actor)

    def test_the_markers_row(self):
        for row in (None, ["open", 5], ["open", 5, [], 6]):
            self.assertIs(arealights.marked(row, {}), row)
        for row, before in ((None, [None, None, [], None]), (["open", 5], ["open", 5, [], None]),
                            ([None, None, [12001]], [None, None, [12001], None]),
                            (["open", 5, [12001], 6], ["open", 5, [12001], 6])):
            made = json.loads(json.dumps(arealights.marked(row, {20003: "torch", 20001: "lantern"})))
            self.assertEqual(made[:4], before)
            self.assertEqual(arealights.read(made), {20001: 2, 20003: 1})
        self.assertEqual(arealights.read(["open", 5, [], 6]), {})

    def test_the_running_game_reads_it(self):
        with tempfile.TemporaryDirectory() as dos:
            for name in GAMES:
                gd = SimpleNamespace(sequel=name == "wotr")
                path = Path(dos, name + "-areas.json")
                path.write_text(json.dumps({AREA[name]: arealights.marked(None, {20001: "torch"}), SOURCE[name]: None}))
                areaweather.attach(gd, dos)
                self.assertEqual(arealights.of(gd), {AREA[name]: {20001: 1}})
                self.assertEqual(arealights.carried(gd), {20001: 1})
                self.assertFalse(getattr(gd, "area_sky", None))
                path.write_text(json.dumps([AREA[name]]))
                other = SimpleNamespace(sequel=name == "wotr")
                areaweather.attach(other, dos)
                self.assertEqual(arealights.carried(other), {})


class Running(unittest.TestCase):
    """A map with two of the area editor's people, one with a light, as the game holds it."""
    def scene(self, rv, area, kind=1, hp=20):
        shape = npclights.RAV_THING if rv else npclights.SL_THING
        memory = bytearray(0x10000)
        for thing, obj in ((6, 20001), (7, 20002)):
            at = shape.things + thing * shape.size
            struct.pack_into("<HH", memory, at + shape.feet, 160, 160)
            struct.pack_into("<h", memory, at + shape.obj, obj)
            memory[at + shape.height] = 30
        record = bytearray(game.CREATURE_SIZE)
        struct.pack_into("<h", record, 0, hp)
        gd = Mock(ds=0, area_lights={64 if rv else 17: {20001: kind}}, staged_npc_lights={})
        gd.guest.read.side_effect = lambda a, n: bytes(memory[a:a + n])
        gd.region.return_value = area
        gd.combatants.return_value = {6: 40, 7: 41}
        gd.combatant_creature.side_effect = {6: 40, 7: 41}.get
        gd.creature.return_value = bytes(record)
        return gd

    def lights(self, gd, rv, **more):
        with patch.object(npclights, "region_homes", return_value={}), \
                patch.object(worldlights, "listed", return_value={6, 7}):
            found = worldlights.profiles(gd, rv, **more)
        return {n: tuple(found[2 * n:2 * n + 2]) for n in range(worldlights.COUNT) if found[2 * n]}

    def test_only_the_bearer_is_lit_while_alive(self):
        for rv in (False, True):
            home = 64 if rv else 17
            for kind, height in ((1, 10), (2, 20)):
                with self.subTest(rv=rv, kind=kind):
                    self.assertEqual(self.lights(self.scene(rv, home, kind), rv), {6: (kind, height)})
            self.assertEqual(self.lights(self.scene(rv, home, hp=0), rv), {})
            # Sent to another map by a script, the light goes along.
            self.assertEqual(self.lights(self.scene(rv, 9), rv), {6: (1, 10)})
            # By day, under a roof only.
            self.assertEqual(self.lights(self.scene(rv, home), rv, daytime_sky=lambda at: False), {6: (1, 10)})
            self.assertEqual(self.lights(self.scene(rv, home), rv, daytime_sky=lambda at: True), {})

    def test_a_fire_the_games_view_has_not_reached_is_lit_on_the_wide_map_alone(self):
        for rv, picture in ((False, 806), (True, 1162)):
            shape = npclights.RAV_THING if rv else npclights.SL_THING
            memory = bytearray(0x10000)
            at = shape.things + 6 * shape.size
            struct.pack_into("<H", memory, at + shape.picture, picture)
            struct.pack_into("<H", memory, at + shape.slot, 0xffff)
            gd = self.scene(rv, 1)
            gd.area_lights = {}
            gd.guest.read.side_effect = lambda a, n, memory=memory: bytes(memory[a:a + n])
            rules = worldlights.RAV if rv else worldlights.SL
            with self.subTest(rv=rv):
                self.assertEqual(self.lights(gd, rv), {})
                self.assertEqual(self.lights(gd, rv, wide=True), {6: rules[picture]})

    def test_by_day_the_lights_are_looked_for_on_its_map(self):
        for lights, looked in (({17: {20001: 1}}, True), ({18: {20001: 1}}, False), ({}, False)):
            gd = Mock(area_lights=lights, area_sky={})
            gd.region.return_value = 17
            gd.game_time.return_value = 4 * 3600  # noon
            gd.combatant_creature.return_value = None
            night = nighttint.NightTint()
            night.world_capable = night._extended = True
            with patch.object(night, "_night_on", return_value=1), \
                    patch.object(worldlights, "profiles", return_value=worldlights.EMPTY) as profiles:
                night.update(gd, 0, True, 1, 10.0, dac=lambda: bytes(768))
            self.assertEqual(profiles.called, looked, lights)

    def test_a_foe_drops_a_real_one(self):
        for rv in (False, True):
            for kind, obj in ((1, npclights.lightart.TORCH), (2, npclights.lightart.LANTERN)):
                with self.subTest(rv=rv, kind=kind), \
                        patch.object(npclights, "region_homes", return_value={}), \
                        patch.object(npclights.rings, "enemies", return_value=[6, 7]), \
                        patch.object(npclights, "_template", return_value=bytes(game.ITEM_SIZE)) as template, \
                        patch.object(npclights.Path, "is_file", return_value=True), \
                        patch.object(npclights.Path, "stat", return_value=SimpleNamespace(st_mtime_ns=1)), \
                        patch("dsloader.shopstock.held_pictures", return_value=set()), \
                        patch.object(npclights.ring, "Items") as items, patch.object(npclights.itemgate, "hold"), \
                        patch.object(npclights.npcitems, "add_to", return_value=True) as add:
                    items.return_value.word.return_value = 7
                    gd = self.scene(rv, 64 if rv else 17, kind)
                    npclights.give_loot(gd, rv)
                    add.assert_called_once()
                    self.assertEqual(add.call_args.args[1], 40)
                    self.assertEqual(template.call_args.args[2], npclights.ravitems.own_object(obj) if rv else obj)


class Built(unittest.TestCase):
    def setUp(self):
        if not all(GAMES.values()):
            self.skipTest("needs both games")

    def install(self, name, *layouts):
        """What a start writes: (the marker, {area: its region file}, the objects)."""
        stock = areas.Stock(GAMES[name], name)
        rav = name == "wotr"
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            (dos / name).mkdir()
            for i, one in enumerate(layouts):
                (dos / name / f"{i}.json").write_text(json.dumps(one))
            scripts = dos / (ravager.SCRIPT_COPY if rav else kalzith.SCRIPTS_FILE)
            scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
            objects = dos / (ravager.OBJECTS_COPY if rav else icons.OBJECTS_FILE)
            objects.write_bytes(stock.files["OBJEX.GFF" if rav else icons.OBJECTS_FILE].read_bytes())
            self.assertIsNone(areas.install(GAMES[name], dos, name))
            left, regions = list(areas.LEFT_OUT), {}
            for one in layouts:
                path = dos / stock.filename(one["area"], True)
                regions[one["area"]] = path.read_bytes() if path.exists() else None
            marker = dos / (name + "-areas.json")
            return left, json.loads(marker.read_text()) if marker.exists() else None, regions, objects.read_bytes(), scripts.read_bytes()

    def test_the_built_persons_number_is_kept(self):
        for name in GAMES:
            with self.subTest(name):
                more = {"sky": "open"} if name == "sl" else {}
                left, marker, regions, _, _ = self.install(name, layout(
                    name, (PERSON[name], {"light": "torch"}), (PERSON[name], {}), (FOE[name], {"mood": "hostile", "light": "lantern"}),
                    **more))
                self.assertEqual(left, [])
                chunk = gff.read_gff(regions[AREA[name]])["ETAB", AREA[name]]
                x = 1504 if name == "sl" else 704
                stood = {y: abs(obj) for at, y, _, _, obj in areas.OBJECT.iter_unpack(chunk) if at == x and abs(obj) >= 20000}
                torch, plain, lantern = (stood[y] for y in sorted(stood))
                row = marker[str(AREA[name])]
                self.assertEqual(row[0], more.get("sky"))
                self.assertEqual(arealights.read(row), {torch: 1, lantern: 2})
                self.assertNotIn(plain, arealights.read(row))

    def test_nothing_else_changes(self):
        """A light touches the marker alone, and a layout without one leaves the marker the list it was."""
        for name in GAMES:
            with self.subTest(name):
                plain = self.install(name, layout(name, (PERSON[name], {})))
                lit = self.install(name, layout(name, (PERSON[name], {"light": "torch"})))
                self.assertEqual(plain[1], [AREA[name]])
                self.assertEqual(plain[2:], lit[2:])

    def test_a_wrong_light_leaves_the_map_out(self):
        for extra, words in (({"light": "candle"}, "torch or lantern"), ({"light": True}, "torch or lantern")):
            left, marker, regions, _, _ = self.install("sl", layout("sl", (PERSON["sl"], extra)))
            self.assertRegex(left[0], words)
            self.assertIsNone(marker)

    def test_check_area(self):
        for name, folder in GAMES.items():
            with self.subTest(name):
                stock = areas.Stock(folder, name)
                beast = next(n for kind, n in sorted(stock.objects) if kind == "RDFF" and stock.names.get(n) == BEAST[name]
                             and dataitems.records(stock.objects[kind, n])[0][0].kind == 2)
                one = layout(name, (PERSON[name], {"light": "torch"}), (FOE[name], {"mood": "hostile", "light": "torch"}),
                             (beast, {"mood": "hostile", "light": "torch"}), (beast, {"mood": "hostile"}))
                found = [f for f in areacheck.check(stock, one, stock.build(one)[0]) if "torch" in f.text]
                self.assertEqual([f.actor for f in found], [2])
                self.assertIn("no hands", found[0].text)

    def test_the_approved_people_have_hands(self):
        for name, folder in GAMES.items():
            stock = areas.Stock(folder, name)
            rav = name == "wotr"
            approved = {obj for rows in (npclights.RAV if rav else npclights.SL).values() for _, obj in rows}
            for obj in approved | set(npclights.RAV_BANDS if rav else npclights.SL_BANDS):
                if ("RDFF", obj) in stock.objects:
                    self.assertTrue(arealights.has_hands(stock, obj), (name, obj, stock.names.get(obj)))

    def test_figures_of_our_own(self):
        stock = areas.Stock(GAMES["sl"], "sl")
        for art, words in (("guard", None), ("kank", "no hands"), ("heir", "lying down")):
            actor = {"at": [16, 16, {"art": "grey-isles/" + art}], "mood": "peaceful", "light": "torch"}
            found = list(arealights.warnings(stock, actor))
            self.assertEqual(len(found), int(words is not None))
            if words:
                self.assertIn(words, found[0])


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Page(unittest.TestCase):
    open, widgets, press = EditorPages.open, EditorPages.widgets, EditorPages.press

    def test_the_choice(self):
        page = self.open(layout("sl", (PERSON["sl"], {"group": "Watch"})))
        window = self.window
        window.switch("Objects")
        window.select(next(i for i, row in enumerate(window.placed) if tuple(row[:2]) == (1504, 448)))
        page.switch(page.placement)

        def box():
            return next(w for w in self.widgets(page, "Combobox") if "Lantern" in w["values"])
        self.assertEqual((box()["values"], box().get()), (("Nothing", "Torch", "Lantern"), "Nothing"))
        page.switch(page.placement)
        self.assertNotIn("light", page.data["actors"][0])
        box().set("Lantern")
        self.press(page, "Attack on sight")  # (a change of mood keeps it)
        self.assertEqual(page.data["actors"][0]["light"], "lantern")
        self.assertEqual(page.data["actors"][0]["mood"], "hostile")
        self.assertEqual(box().get(), "Lantern")
        box().set("Nothing")
        page.switch(page.placement)
        self.assertNotIn("light", page.data["actors"][0])


del EditorPages  # (its own tests run in their file)

if __name__ == "__main__":
    unittest.main()
