"""The mod's own items in a layout: the list, the pictures, and an item put in a pack, a chest and a talk."""
import contextlib
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areacheck, areaeditstory, areaitems, areamade, areas, dataitems, gff, gpl, icons, launch, ravager  # noqa: E402
from tests.test_areahooks import GAMES  # noqa: E402


@contextlib.contextmanager
def closed(root):
    try:
        yield
    finally:
        root.destroy()


ITEM = {"sl": "Headsman +2, metal", "wotr": "Cloud Helm +3"}
GIVEN = "Shadowseeker +1, metal"  # (Wake's: given as the game is played, so in no pack of the finished objects, #1533)


class Text(unittest.TestCase):
    def test_names_in_scripts(self):
        for words in ("Headsman +2, metal", "Fogbolt book"):
            value = {"made": words}
            self.assertEqual(areaeditstory.parse_item(areaeditstory.item_id(value)), value)
            for test in ({"has": value}, {"quantity": [value, ">=", 2]}):
                self.assertEqual(areaeditstory.parse_test(areaeditstory.test_text(test)), test)
        self.assertTrue(areamade.used([{"loot": [{"made": "x"}]}]))
        self.assertFalse(areamade.used([{"loot": [{"item": "made"}], "made": 1, "x": 2}]))

    def test_another_maps_item_is_copied_in(self):
        data, spec = {"area": 9}, {"base": 1, "name": "Relic"}
        self.assertEqual(areaitems.adopt(data, "relic", spec), "relic")
        self.assertEqual(areaitems.adopt(data, "relic", spec), "relic")
        self.assertEqual(areaitems.adopt(data, "relic", dict(spec, base=2)), "relic-2")
        self.assertEqual(set(data["items"]), {"relic", "relic-2"})


@unittest.skipUnless(all(f and (Path(f) / "GPLDATA.GFF").exists() for f in GAMES.values()), "needs both games")
class Items(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        with patch.object(launch, "DOS_DIR", cls.folder.name):
            cls.stocks = {game: areas.Stock(folder, game, GAMES[{"sl": "wotr", "wotr": "sl"}[game]])
                          for game, folder in GAMES.items()}
            for stock in cls.stocks.values():
                stock.made

    def setUp(self):
        patcher = patch.object(launch, "DOS_DIR", self.folder.name)
        patcher.start()
        self.addCleanup(patcher.stop)

    def layout(self, game, label=None):
        stock = self.stocks[game]
        people = {"sl": (2, 12, 1), "wotr": (50, 64, 1)}[game]
        npc = next(n for (kind, n), chunk in sorted(stock.objects.items())
                   if kind == "RDFF" and dataitems.records(chunk)[0][0].kind == 2 and ("OJFF", n) in stock.objects)
        item = {"made": label or ITEM[game]}
        row = [160, 160, 0, 0, npc]
        return {"version": 1, "game": game, "source": people[0], "area": people[1], "name": "Test",
                "objects": [[None, row]], "flags": {},
                "actors": [{"at": [160, 160, npc], "mood": "talk", "talk": [
                    {"text": "Here.", "if": {"has": item}, "actions": [{"take": item}, {"give": item}]}, {"text": "No."}]}]}

    def test_every_item_is_named_once_and_drawn(self):
        for game, stock in self.stocks.items():
            made, objects = stock.made
            self.assertIn(ITEM[game], made)
            self.assertGreater(len(made), 50)
            for label, item in made.items():
                self.assertIn(("OJFF", item.picture), objects, label)
                self.assertEqual(areaeditstory.parse_item("mod/" + label), {"made": label})
                self.assertIn(areamade.stand_in(stock, item), stock.names, label)

    def test_build(self):
        for game, stock in self.stocks.items():
            with self.subTest(game):
                imports = areaart.Imports(stock)
                stock.build(self.layout(game), borrowed=imports)
                obj, = imports.made.values()
                item = stock.made[0][ITEM[game]]
                record = dataitems.records(imports.chunks["RDFF", obj])[0][0].data
                self.assertEqual(struct.unpack_from("<h", record)[0], -item.picture)
                self.assertEqual(imports.shown, {obj: -item.picture})
                with self.assertRaisesRegex(ValueError, "no item called"):
                    areamade.place(imports, "Nothing")

    def test_check(self):
        for game, stock in self.stocks.items():
            layout = self.layout(game)
            region, _ = stock.build(layout)
            self.assertFalse([p for p in areacheck.check(stock, layout, region) if "item" in str(p).lower()], game)
            layout["actors"][0]["talk"][0]["actions"][1]["give"] = {"made": "Nothing"}
            self.assertIn("Nothing", str(areacheck.check(stock, layout, region)))

    def test_installed(self):
        """The item in play is the mod's own while the new items are on, and a plain one like it while they are off."""
        for game, label in (*ITEM.items(), ("wotr", GIVEN)):
            stock, rav = self.stocks[game], game == "wotr"
            for on in (True, False):
                with self.subTest(game, label=label, on=on), tempfile.TemporaryDirectory() as tmp, \
                        patch.object(areas, "LAYOUTS", Path(tmp)):
                    dos = Path(tmp)
                    (dos / game).mkdir()
                    (dos / game / "test.json").write_text(json.dumps(self.layout(game, label)))
                    scripts = dos / (ravager.SCRIPT_COPY if rav else "GPLDATA.GFF")
                    objects = dos / (ravager.OBJECTS_COPY if rav else icons.OBJECTS_FILE)
                    source = stock.files[areamade.OBJECTS[game]].read_bytes()
                    if on:
                        source = Path(self.folder.name, "editor", areamade.OBJECTS[game]).read_bytes()
                    scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
                    objects.write_bytes(source)
                    areas.install(stock.folder, dos, game, stock.other_folder)
                    self.assertEqual(areas.LEFT_OUT, [])
                    made, chunks = gff.read_gff(objects.read_bytes()), gff.read_gff(scripts.read_bytes())
                    talk = [op for (kind, n), data in chunks.items() if kind == "GPL " and
                            ("GPL ", n) not in stock.scripts for op in gpl.decode(data, b"")]
                    given, = [-op.args[1][1] for op in talk if op.code == 0x39]
                    taken, = [-op.args[1][1] for op in talk if op.code == 0x5c]
                    item = stock.made[0][label]
                    if on:
                        self.assertEqual((given, taken), (29999, item.picture))
                        record = dataitems.records(made["RDFF", given])[0][0].data
                        self.assertEqual(areamade.loose(record, rav), item.record)
                    else:
                        self.assertEqual(given, taken)
                        self.assertIn(("RDFF", given), stock.objects)

    def test_given_only_with_the_new_items(self):
        """A party's own Shadowseeker, brought across with the new items off, brings its picture alone."""
        stock = self.stocks["wotr"]
        _, objects = stock.made
        types, names = areamade.tables(stock, objects)
        self.assertEqual(list(areamade.given(stock, objects, types, names)), [GIVEN])
        picture = stock.made[0][GIVEN].picture
        brought = {**stock.objects, **{(kind, picture): objects[kind, picture] for kind in ("OJFF", "RDFF")}}
        self.assertEqual(areamade.given(stock, brought, types, names), {})

    def test_list(self):
        """Every row has its name and picture, and another map's item becomes this map's as it is taken."""
        import tkinter as tk
        from dsloader import areaeditpicker, editor
        for game, stock in self.stocks.items():
            with self.subTest(game):
                try:
                    root = tk.Tk()
                except tk.TclError as error:
                    self.skipTest(f"No Tk display: {error}")
                with patch.object(editor.messagebox, "showerror", side_effect=AssertionError), \
                        closed(root):
                    window = editor.Editor(root)
                    window.start(stock, self.layout(game))
                    window.switch("Objects")
                    page = areaeditstory.StoryDialog(window, (ValueError,))
                    box, shown = page.items(page.row())
                    root.update()
                    self.assertIn({"made": ITEM[game]}, shown)
                    self.assertTrue(any(box.photos.values()))
                    box.search.insert(0, "mod")
                    box.find()
                    values = [v for v in shown if isinstance(v, dict) and "made" in v]
                    self.assertEqual(len(values), len(stock.made[0]))
                    for value in values:
                        self.assertEqual(box.picture(value).size, (areaeditpicker.SIZE,) * 2)
                    shown[:] = [areaeditpicker.Elsewhere("cliff.json", "relic", {"base": 1, "name": "Relic"})]
                    self.assertNotIn("relic", page.data.get("items", {}))
                    self.assertEqual(shown[0], {"item": "relic"})
                    self.assertEqual(page.data["items"]["relic"]["name"], "Relic")


if __name__ == "__main__":
    unittest.main()
