"""Capacity checks use the final ETAB, including shared scenery and private art."""
import json
import os
import struct
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areaitems, arealimits, areas, dataitems


class AreaLimits(unittest.TestCase):
    def test_thresholds(self):
        for used, expected in [(269, ""), (270, "Warning"), (300, "Warning"), (301, "Error")]:
            row = arealimits.Usage("Pictures", used, 300)
            self.assertEqual(row.level, expected)
            if used > 300:
                with self.assertRaisesRegex(ValueError, "Pictures  301 / 300"):
                    arealimits.require_room([row])
            else:
                arealimits.require_room([row])

    def test_shared_scenery_and_view_edges(self):
        rows = [(0, 0, 0, 32, 7), (319, 199, 0, 0, 7), (320, 200, 0, 0, 8)]
        self.assertEqual(arealimits.peak(rows, "sl"), 2)
        self.assertEqual(arealimits.peak(rows[:2], "wotr"), 1)
        self.assertEqual(arealimits.peak(rows, "wotr"), 2)
        self.assertEqual(arealimits.peak([], "sl"), 0)

    def test_compiled_banks_and_triggers(self):
        for game in ("sl", "wotr"):
            with self.subTest(game=game):
                stock = SimpleNamespace(game=game, objects={}, resources={}, ground="RMAP")
                imports = areaart.Imports(stock)
                imports.layout = {"area": 1}
                imports.chunks["BMP ", 90] = bytes(200)
                combat = ("CBMP", 90) if game == "wotr" else ("BMP ", 91)
                imports.chunks[combat] = bytes(301)
                edits = {("OJFF", 20000): struct.pack("<12xHH", 90, 0),
                         ("RDFF", 20000): dataitems.HEADER.pack(1, 0, 2, 0, 0, 0)}
                region = {("ETAB", 1): areas.OBJECT.pack(32, 32, 0, 14, -20000)*2,
                          ("RMAP", 1): bytes([0, 5, 5, 12])}
                hook = areas._command(0x6a, 0, 0, 1, 1, 1, 80, 0)
                chunks = {("MAS ", 1): hook * 200 + b"\x31",
                          ("MAS ", 99): areas._command(0x6e, 1, 80, -1) + b"\x31"}
                usage = arealimits.measure(imports, region, chunks, edits)
                self.assertTrue(all(u.tip for u in usage), usage)
                slots, size = arealimits.BASE_CACHE[game]
                self.assertEqual([u.used for u in usage[:6]], [6, 6, 2, slots+2, size+501, 201])
                with self.assertRaisesRegex(ValueError, "Triggers on area 1"):
                    arealimits.require_room(usage)

    def test_draw_list_includes_party_and_counts_every_shared_row(self):
        for game, count in (("sl", 1250), ("wotr", 1500)):
            with self.subTest(game=game):
                stock = SimpleNamespace(game=game, objects={}, resources={}, ground="RMAP")
                imports = areaart.Imports(stock)
                imports.layout = {"area": 1}
                rows = [areas.OBJECT.pack(i % 80 * 24, i // 80 * 24, 0, 32, 7)
                        for i in range(count - 3)]
                region = {("RMAP", 1): bytes(1)}
                for n in (count - 5, count - 4, count - 3):
                    region["ETAB", 1] = b"".join(rows[:n])
                    usage = arealimits.measure(imports, region, {("MAS ", 1): b"\x31"}, {})
                    self.assertEqual(usage[0].used, n + 4)
                    if n + 4 <= count:
                        arealimits.require_room(usage)
                    else:
                        with self.assertRaisesRegex(ValueError, "Objects on the map"):
                            arealimits.require_room(usage)

    def test_only_sl_copies_replace_the_destination_wall_set(self):
        for game, src in (("sl", 38), ("sl", 32), ("wotr", 50)):
            with self.subTest(game=game, source=src):
                dst = 53 if game == "wotr" else 32
                first = dst * 100
                chunks = {("WALL", first + w): b"old" for w in range(32)}
                areas.apply_art(chunks, dict(game=game, source=src, area=dst), {("WALL", first): b"new"})
                self.assertEqual(chunks["WALL", first], b"new")
                self.assertEqual(chunks["WALL", first + 31], b"old")
                self.assertEqual(len(chunks), 2 if game == "sl" and src != dst else 32)

    def test_wall_banks_and_store_overflow(self):
        for game in ("sl", "wotr"):
            with self.subTest(game=game):
                stock = SimpleNamespace(game=game, objects={}, resources={}, ground="RMAP")
                imports = areaart.Imports(stock)
                imports.layout = {"area": 1}
                region = {("ETAB", 1): areas.OBJECT.pack(0, 0, 0, 8, 10), ("RMAP", 1): b"\x01"}
                chunks = {("MAS ", 1): b"\x31", ("WALL", 100): bytes(50), ("WALL", 200): bytes(70)}
                edits = {("OJFF", 10): struct.pack("<12xHH", 20, 0),
                         ("BMP ", 20): bytes(arealimits.STORE[game] + 1)}
                usage = arealimits.measure(imports, region, chunks, edits)
                self.assertEqual(usage[3].used, arealimits.BASE_CACHE[game][0] + (2 if game == "sl" else 1))
                with self.assertRaisesRegex(ValueError, "Picture memory"):
                    arealimits.require_room(usage)


@unittest.skipUnless(os.environ.get("DSUN_SL"), "Set DSUN_SL to the player's Shattered Lands")
class WallNumberTests(unittest.TestCase):
    """Nothing on a map has a wall's picture number: the game would draw the wall for it, or nothing (the cursed ruins'
    wyverns, the Cliff's columns, a quest item dropped in Draj's market; 2026-12-25)."""
    def test_every_shipped_map(self):
        stock = areas.Stock(os.environ["DSUN_SL"], "sl")
        self.assertGreater(areaitems.SL_PICTURE_FIRST, 100 * max(areas.SLOTS["sl"]) + 30)
        maps = sorted(Path(areas.__file__).parents[1].glob("areas/sl/*.json"))
        self.assertGreater(len(maps), 15)
        for path in maps:
            with self.subTest(map=path.name):
                usage = arealimits.preview(stock, json.loads(path.read_text(encoding="utf-8")))
                self.assertFalse([u for u in usage if "wall's picture number" in u.name])
