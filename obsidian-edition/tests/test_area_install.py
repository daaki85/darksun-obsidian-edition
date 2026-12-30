"""An area must be available at launch and its map and scripts must agree."""
import errno
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areas, gff, gpl, icons, kalzith, ravager
from test_core import build_gff

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


class AreaInstallTests(unittest.TestCase):
    def test_repack_keeps_room_for_party_outfits(self):
        import struct
        for tag in ("BMP ", "CBMP", "SCMD"):
            with self.subTest(tag=tag):
                raw = bytearray(build_gff({(tag, 12): bytes(48), ("OJFF", 7): b"next"}))
                # A small initial picture followed by space reserved for changing gear.
                index, _, _ = gff.index_places(raw, tag)[12]
                struct.pack_into("<I", raw, index+4, 8)
                chunks = gff.read_gff(raw)
                chunks[tag, 13] = b"new"
                packed = gff.write_gff(raw, chunks, preserve_room=(tag,))
                self.assertEqual(gff.read_gff(packed), chunks)
                self.assertEqual(gff.rooms(packed, tag)[12], 48)
                self.assertEqual(len(chunks[tag, 12]), 8)

    def prepare(self, game, source):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        folder, dos, layouts = root / "game", root / "dos", root / game
        for directory in (folder, dos, layouts):
            directory.mkdir()
        layouts_patch = patch.object(areas, "LAYOUTS", root)
        layouts_patch.start()
        self.addCleanup(layouts_patch.stop)
        self.addCleanup(areas.LEFT_OUT.clear)
        script = 80 if game == "sl" else 39
        scripts = build_gff({
            ("MAS ", source): b"\x31", ("MAS ", source + 1): b"\x31",
            ("GPL ", script): b"\x31", kalzith.ENTRIES: kalzith.ENTRY.pack(0, 0, script),
            ("PAL ", source): bytes(768),
        })
        (folder / "GPLDATA.GFF").write_bytes(scripts)
        copy = dos / (kalzith.SCRIPTS_FILE if game == "sl" else ravager.SCRIPT_COPY)
        copy.write_bytes(scripts)
        stock = areas.Stock(folder, game)
        squares = bytes(areas.COLS * areas.ROWS)
        region = build_gff({
            (stock.ground, source): squares, ("GMAP", source): squares,
            ("ETAB", source): b"", ("PAL ", source): bytes(768),
        })
        (folder / stock.filename(source)).write_bytes(region)
        return folder, dos, layouts / "edit.json", copy

    def test_dense_layout_refused_before_writing_map_or_door(self):
        for game, source, dest, count in (("sl", 2, 1, 273), ("wotr", 50, 53, 272)):
            with self.subTest(game=game):
                folder, dos, path, scripts = self.prepare(game, source)
                objects = "SEGOBJEX.GFF" if game == "sl" else "OBJEX.GFF"
                (folder / objects).write_bytes(build_gff({("OJFF", 123): bytes(16)}))
                (folder / "RESOURCE.GFF").write_bytes(build_gff({("BMP ", 0): bytes(20)}))
                before = scripts.read_bytes()
                door = dict(outside=[1, 1, 1, 1], inside=[2, 2, 1, 1], enter=[4, 4], leave=[5, 5])
                door["from"] = source
                rows = [[None, [i, 32, 0, 0, 123]] for i in range(count)]
                path.write_text(json.dumps(dict(game=game, version=1, source=source,
                                                area=dest, objects=rows, door=door)))
                self.assertIsNone(areas.install(folder, dos, game))
                self.assertIn("Objects on one screen", areas.LEFT_OUT[0])
                self.assertFalse((dos / areas.Stock(folder, game).filename(dest, True)).exists())
                self.assertEqual(scripts.read_bytes(), before)

    def test_slot_occupied_after_save(self):
        for game, source, dest in (("sl", 2, 1), ("wotr", 50, 53)):
            for occupied in (False, True):
                with self.subTest(game=game, occupied=occupied):
                    folder, dos, path, copy = self.prepare(game, source)
                    stock = areas.Stock(folder, game)
                    before = copy.read_bytes()
                    layout = dict(game=game, version=1, source=source, area=dest)
                    areas.check_slot(stock, layout, path)
                    path.write_text(json.dumps(layout))
                    if occupied:
                        region, _ = stock.build(dict(layout, grid=[[0, 0, 192]]))
                        raw = stock.files[stock.filename(source)].read_bytes()
                        (folder / stock.filename(dest)).write_bytes(gff.write_gff(raw, region))
                        with self.assertRaises(ValueError):
                            areas.check_slot(areas.Stock(folder, game), layout, path)
                    areas.install(folder, dos, game)
                    self.assertEqual((dos / stock.filename(dest, True)).exists(), not occupied)
                    if occupied:
                        self.assertEqual(copy.read_bytes(), before)
                        self.assertTrue(any(path.name in note for note in areas.LEFT_OUT))
                    else:
                        self.assertFalse(areas.LEFT_OUT)

    def test_map_and_doorway_stay_together(self):
        for game, source in (("sl", 2), ("wotr", 50)):
            for fail in (False, True):
                with self.subTest(game=game, fail=fail):
                    folder, dos, path, copy = self.prepare(game, source)
                    before = copy.read_bytes()
                    door = {"from": source + 1, "outside": [30, 30, 1, 1], "inside": [30, 30, 1, 1],
                            "enter": [31, 31], "leave": [31, 31]}
                    layout = dict(game=game, version=1, source=source, area=source, door=door, grid=[[0, 0, 192]])
                    path.write_text(json.dumps(layout))
                    target = dos / areas.Stock(folder, game).filename(source, True)
                    write = gff.write_atomic

                    def save(filename, data):
                        if fail and Path(filename) == copy:
                            raise OSError(errno.EIO, "test script write failure")
                        write(filename, data)

                    with patch.object(gff, "write_atomic", save):
                        problem = areas.install(folder, dos, game)
                    if fail:
                        self.assertIn("test script write failure", problem)
                        self.assertEqual(copy.read_bytes(), before)
                        self.assertFalse(target.exists(), target.name)
                    else:
                        self.assertIsNone(problem)
                        self.assertFalse(areas.LEFT_OUT)
                        self.assertNotEqual(copy.read_bytes(), before)
                        self.assertTrue(target.exists())


@unittest.skipUnless(SL and WOTR, "needs both games")
class WellsAndCamps(unittest.TestCase):
    """The drink and the rest the builder gives a map's wells and borrowed fire rings, in what is installed:
    with "actors" left out of the layout as with an empty list (#1329)."""

    def installed(self, game, source, dest, rows, **more):
        """(objects on the map, the scripts added, the area's own script) of a layout of ROWS installed."""
        folder, other = (SL, WOTR) if game == "sl" else (WOTR, SL)
        stock = areas.Stock(folder, game, other)
        rav = game == "wotr"
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            (dos / game).mkdir()
            (dos / game / "wells.json").write_text(json.dumps(dict(
                game=game, version=1, source=source, area=dest, objects=[[None, row] for row in rows], **more)))
            scripts = dos / (ravager.SCRIPT_COPY if rav else kalzith.SCRIPTS_FILE)
            scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
            name = "OBJEX.GFF" if rav else icons.OBJECTS_FILE
            (dos / (ravager.OBJECTS_COPY if rav else name)).write_bytes(stock.files[name].read_bytes())
            self.assertIsNone(areas.install(folder, dos, game, other))
            self.assertEqual(areas.LEFT_OUT, [])
            chunks = gff.read_gff(scripts.read_bytes())
            region = gff.read_gff((dos / stock.filename(dest, True)).read_bytes())
        placed = {(x, y): abs(n) for x, y, _, _, n in areas.OBJECT.iter_unpack(region["ETAB", dest])}
        added = {n for kind, n in chunks if kind == "GPL " and ("GPL ", n) not in stock.scripts}
        return placed, added, gpl.decode(chunks["MAS ", dest], b"")

    def drinks(self, placed, added, mas, at):
        hooks = [op for op in mas if op.code == 0x6d and op.args[-1] == ("n", -placed[at])]
        self.assertEqual(len(hooks), 1)
        self.assertIn(hooks[0].args[1][1], added)

    def test_borrowed(self):
        for game, source, dest, theirs, well, ring in (("sl", 9, 17, "wotr", 2951, 1317), ("wotr", 66, 53, "sl", 1332, 1310)):
            rows = [[240, 312, 0, 0, {"game": theirs, "object": well}], [400, 312, 0, 0, {"game": theirs, "object": ring}]]
            for more in ({}, {"actors": []}):
                with self.subTest(game=game, **more):
                    placed, added, mas = self.installed(game, source, dest, rows, **more)
                    self.drinks(placed, added, mas, (240, 312))
                    self.assertEqual(placed[400, 312], areaart.CAMPS[game])

    def test_the_games_own_well(self):
        for game, source, dest, well in (("sl", 9, 17, 1332), ("wotr", 66, 53, 2951)):
            with self.subTest(game=game):
                self.drinks(*self.installed(game, source, dest, [[240, 312, 0, 0, well]]), (240, 312))
