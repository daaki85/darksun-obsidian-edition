"""Region packing and playable layouts, including the saved doorway references."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, gff, gpl, kalzith, ravager

EXAMPLES = Path(__file__).resolve().parents[2] / "playtest" / "areas"


class AreaChecks:
    def setUp(self):
        folder = os.getenv("DSUN_" + self.game.upper())
        if not folder:
            self.skipTest("Needs the game's own folder")
        self.stock = areas.Stock(folder, self.game)
        self.layout = json.loads((EXAMPLES / self.example).read_text())
        self.src = self.layout["source"]
        self.dst = self.layout["area"]

    def test_all_regions_round_trip(self):
        files = {name for name in self.stock.files if name.startswith("RGN") and name.endswith(".GFF")}
        self.assertTrue({self.stock.filename(i) for i in areas.SLOTS[self.game] - areas.FREE[self.game]} <= files)
        for name in sorted(files):
            with self.subTest(name=name):
                raw = self.stock.files[name].read_bytes()
                self.assertEqual(gff.write_gff(raw, gff.read_gff(raw)), raw)

    def test_edits(self):
        stock, src, dst = self.stock, self.src, self.dst
        donor = 3 if self.game == "sl" else 1
        tile = 1 if self.game == "sl" else 0
        chunk = stock.region(donor)["TILE", tile]
        original = list(areas.OBJECT.iter_unpack(stock.region(src)["ETAB", src]))
        obj = original[0][-1]
        placed = [39, 40, -1, 128, obj]
        layout = dict(self.layout, grid=[[127, 97, 192]], tiles=[[0, 0, donor, tile], [1, 0, donor, tile]],
                      objects=[[0, None], [1, placed], [None, [52, 50, 2, 0, obj]]])
        if self.game == "wotr":
            layout["palette"] = [[42, 31, 0, 8]]
        else:
            layout["walls"] = [[2, 1, 1]]
        region, art = stock.build(layout)
        raw = stock.files[stock.filename(src)].read_bytes()
        result = gff.read_gff(gff.write_gff(raw, region))
        a, b = result[stock.ground, dst][:2]
        self.assertEqual(a, b)
        self.assertEqual(result["TILE", a], chunk)
        self.assertEqual(result["GMAP", dst][-1], 192)
        objects = list(areas.OBJECT.iter_unpack(result["ETAB", dst]))
        self.assertEqual(objects, sorted(original[2:] + [tuple(placed), (52, 50, 2, 0, obj)], key=lambda o: o[1]))
        if self.game == "wotr":
            self.assertEqual(result["RNME", dst], b"Tyr Gardens\0")
            self.assertEqual(result["PAL ", dst][126:129], bytes([31, 0, 8]))
        else:
            self.assertEqual(art["WALL", 101], stock.scripts["WALL", 100])
            self.assertEqual(art["PAL ", dst], stock.scripts["PAL ", src])

    def test_stock_placement_numbers_and_growing_table(self):
        stock, src = self.stock, self.src
        original = stock.region(src)["ETAB", src]
        obj = next(areas.OBJECT.iter_unpack(original))[-1]
        moved, added = [48, 1500, 0, 128, obj], [50, 10, 0, 0, obj]
        layout = dict(version=1, game=self.game, source=src, area=src,
                      objects=[[0, moved], [None, added]])
        region, _ = stock.build(layout)
        raw = stock.files[stock.filename(src)].read_bytes()
        result = gff.read_gff(gff.write_gff(raw, region))
        self.assertEqual(result["ETAB", src], areas.OBJECT.pack(*moved) + original[8:] + areas.OBJECT.pack(*added))

    def test_all_templates_and_free_slots(self):
        stock = self.stock
        for src in areas.SLOTS[self.game] - areas.FREE[self.game]:
            raw = stock.files[stock.filename(src)].read_bytes()
            for dst in areas.FREE[self.game]:
                with self.subTest(source=src, area=dst):
                    door = {**self.layout["door"], "from": src}
                    layout = dict(version=1, game=self.game, source=src, area=dst, door=door)
                    region, _ = stock.build(layout)
                    result = gff.read_gff(gff.write_gff(raw, region))
                    for key, chunk in region.items():
                        if key[0] != "GFFI":
                            self.assertEqual(result[key], chunk)
                    scripts = dict(stock.scripts)
                    areas.doorway(scripts, layout)
                    self.assertIn(("MAS ", dst), scripts)

    def test_install_and_remove(self):
        stock, src, dst = self.stock, self.src, self.dst
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            path = folder / self.example
            path.write_text(json.dumps(self.layout))
            scripts = dos / (ravager.SCRIPT_COPY if self.game == "wotr" else "GPLDATA.GFF")
            scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
            self.assertIsNone(areas.install(stock.files["GPLDATA.GFF"].parent, dos, self.game))
            target = dos / stock.filename(dst, True)
            result = gff.read_gff(target.read_bytes())
            self.assertEqual(result["ETAB", dst], stock.region(src)["ETAB", src])
            data = scripts.read_bytes()
            chunks = gff.read_gff(data)
            table = list(kalzith.ENTRY.iter_unpack(chunks[kalzith.ENTRIES]))
            scripts_by_id, fields = gpl.load_scripts(data)
            for area, target_id, side, arrival in [(src, dst, "outside", "enter"), (dst, src, "inside", "leave")]:
                ops = gpl.decode(scripts_by_id["MAS ", area], fields)
                trigger = [op for op in ops if op.code == 0x6A][-1]
                x, y, w, h, at, script, flags = [a[1] for a in trigger.args]
                self.assertEqual([x, y, w, h], self.layout["door"][side])
                self.assertEqual(flags, 0)
                self.assertIn((at, script), [e[1:] for e in table])
                move = gpl.op_at(scripts_by_id["GPL ", script], at, fields)
                self.assertEqual(move.code, 0x5E)
                self.assertEqual([a[1] for a in move.args], [0x7FFE, target_id, *self.layout["door"][arrival], 0])
            path.unlink()
            self.assertIsNone(areas.install(stock.files["GPLDATA.GFF"].parent, dos, self.game))
            self.assertFalse(target.exists())

    def test_bad_layout_left_out(self):
        """A layout that can't be built is named in LEFT_OUT and the others still go in: never a stopped start."""
        stock, dst = self.stock, self.dst
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            (folder / self.example).write_text(json.dumps(self.layout))
            (folder / "0-broken.json").write_text(json.dumps(dict(self.layout, area=7777)))
            scripts = dos / (ravager.SCRIPT_COPY if self.game == "wotr" else "GPLDATA.GFF")
            scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
            self.assertIsNone(areas.install(stock.files["GPLDATA.GFF"].parent, dos, self.game))
            self.assertEqual(len(areas.LEFT_OUT), 1)
            self.assertIn("0-broken.json", areas.LEFT_OUT[0])
            self.assertTrue((dos / stock.filename(dst, True)).exists())

    def test_editor_paint_and_place(self):
        import tkinter as tk
        from types import SimpleNamespace
        from dsloader import editor
        try:
            root = tk.Tk()
        except tk.TclError as e:
            self.skipTest(f"No Tk display: {e}")
        self.addCleanup(root.destroy)
        with patch.object(editor.messagebox, "showerror", side_effect=AssertionError), tempfile.TemporaryDirectory() as tmp:
            window = editor.Editor(root)
            window.start(self.stock, dict(self.layout))
            root.update_idletasks()
            first = SimpleNamespace(x=4, y=4)
            last = SimpleNamespace(x=41, y=5)
            window.choose(SimpleNamespace(x=25, y=30))
            window.press(first)
            window.drag(last)
            window.release(last)
            self.assertEqual(window.region[self.stock.ground, self.dst][:3], bytes([int(window.brush.get())])*3)
            window.mode.set("Blocking")
            window.tools()
            window.brush.set("192")
            window.press(first)
            window.release(first)
            self.assertEqual(window.region["GMAP", self.dst][0], 192)
            window.mode.set("Objects")
            window.tools()
            window.choose(SimpleNamespace(x=34, y=40))
            count = len(window.placed)
            window.press(first)
            window.release(first)
            self.assertEqual(len(window.placed), count + 1)
            window.press(first)
            window.release(last)
            window.mirror()
            self.assertEqual(window.placed[window.selected][:4], (41, 5, 0, 128))
            window.delete()
            self.assertEqual(len(window.placed), count)
            window.undo()
            window.path = Path(tmp) / "layout.json"
            window.save()
            self.assertEqual(json.loads(window.path.read_text()), window.layout)
            self.assertEqual(self.stock.build(window.layout)[0], window.region)

    def test_reject_invalid_edits(self):
        for edit in (dict(area=46), dict(grid=[[128, 0, 1]]), dict(grid=[[0, 0, 256]]),
                     dict(objects=[[-1, None]]), dict(game="unknown")):
            with self.assertRaises(ValueError):
                self.stock.build(dict(self.layout, **edit))


class SL(AreaChecks, unittest.TestCase):
    game, example = "sl", "desert.json"


class WotR(AreaChecks, unittest.TestCase):
    game, example = "wotr", "tyr.json"
