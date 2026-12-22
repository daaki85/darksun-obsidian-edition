"""Test from here: the plan, its script and the boxes that run it, on the players' real game files."""
import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, areaset, areastory, areatest, game, gpl

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
LAYOUT = {"version": 1, "game": "sl", "area": 12, "source": 12, "name": "Trial",
          "flags": {"Met": {"number": 190, "bit": 0}, "Paid": {"number": 190, "bit": 15}, "Visit": 191,
                    "Whole": 192, "Night": 193, "Appeared": 194},
          "counters": {"Deaths: Wolves": 195}, "night flag": "Night", "external": ["Night"],
          "encounter": {"visit": "Visit", "appeared": "Appeared", "chance": 50, "group": "Wolves"}}


class Guest:
    """1 MB of guest memory."""
    def __init__(self):
        self.data = bytearray(1 << 20)

    def read(self, at, size):
        return bytes(self.data[at:at + size])

    def write(self, at, data):
        self.data[at:at + len(data)] = data


class Plan(unittest.TestCase):
    def setUp(self):
        self.shipped = areas.LAYOUTS
        self.folder = tempfile.TemporaryDirectory()

    def tearDown(self):
        areas.LAYOUTS = self.shipped
        self.folder.cleanup()

    def plan(self, **kw):
        other = dict(LAYOUT, name="An older copy")
        return areatest.write(self.folder.name, "sl", {"trial.json": LAYOUT, "older.json": other},
                              "trial.json", (10, 11), **kw)

    def test_flags_by_name(self):
        self.assertEqual(areatest.choices(LAYOUT, "sl"), ["Met", "Paid", "Whole"])
        # (the clock's word is the Loader's; the visit's cleared, so the encounter rolls)
        self.assertEqual(areatest.words(LAYOUT, "sl", ["Paid", "Whole"]), {190: 0x8000, 191: 0, 192: 1, 194: 0, 195: 0})
        with self.assertRaisesRegex(ValueError, "No such flag: Lost"):
            areatest.words(LAYOUT, "sl", ["Lost"])

    def test_script(self):
        code = areatest.script(12, (10, 11), {190: 0x8000, 192: 1})
        ops = gpl.decode(code, b"")
        self.assertEqual([op.code for op in ops], [0x19, 0x16, 0x16, 0x5E, 0x31])
        self.assertEqual([arg[1] for arg in ops[3].args], [gpl.PARTY, 12, 10, 11, 0])

    def test_one_map_a_number(self):
        path = self.plan(on=["Met"], hour=20)
        test = areatest.Test(path)
        self.assertEqual((test.area, test.square, test.hour, test.values[190]), (12, [10, 11], 20, 1))
        self.assertEqual([p.name for p in (areas.LAYOUTS / "sl").iterdir()], ["trial.json"])

    def test_boxes_once_a_load(self):
        test = areatest.Test(self.plan(hour=20))
        test.number = 300
        guest, ds, load = Guest(), 0x5000, 0x1000
        records, heads = 0x70000, (load + areatest.HEADS["sl"]) * 16
        guest.write(ds * 16 + areatest.RECORDS["sl"], struct.pack("<HH", 0, 0x7000))
        for n in range(20):
            guest.write(records + n * areatest.SIZE + areatest.NEXT, struct.pack("<H", n + 1 if n < 19 else 0xFFFF))
        guest.write(heads + areatest.FREE, struct.pack("<H", 0))
        guest.write(heads + areatest.BOXES, struct.pack("<H", 0xFFFF))
        guest.write(ds * 16 + game.GAME_TIME_SCALE, b"\x02")
        guest.write(ds * 16 + game.GAME_TIME_PTR, struct.pack("<HH", 0, 0x8000))
        clock = [3600]
        gd = SimpleNamespace(guest=guest, ds=ds, load_seg=load, game_time=lambda: clock[0], region=lambda: 10,
                             party_position=lambda: (5 * 16, 0xFFFF), in_combat=lambda: False)
        log = SimpleNamespace(game=gd)
        test.watch(log)
        self.assertFalse(test.moved)  # (not placed on the map yet)
        gd.party_position = lambda: (5 * 16 + 3, 6 * 16)
        test.watch(log)
        self.assertEqual(test._boxes(gd, records, heads), 8)
        self.assertEqual(struct.unpack("<hhhhBB", guest.read(records, 10)), (1, 300, 6, 6, 1, 1))
        self.assertEqual(struct.unpack("<i", guest.read(0x80000, 4))[0], 12 * 3600 * 2)  # (20:00, from 08:00)
        guest.write(heads + areatest.BOXES, struct.pack("<H", 0xFFFF))  # the party is on the new map
        clock[0] = 12 * 3600 + 60
        test.watch(log)
        self.assertEqual(test._boxes(gd, records, heads), 0)
        clock[0] = 3600  # a save loaded again
        test.watch(log)
        self.assertEqual(test._boxes(gd, records, heads), 8)

    def test_saves_put_back(self):
        test = areatest.Test(self.plan())
        with tempfile.TemporaryDirectory() as folder:
            old, cloud = Path(folder, "SAVE01.SAV"), Path(folder, "cloud_saves")
            cloud.mkdir()
            old.write_bytes(b"mine")
            Path(cloud, "SAVE02.SAV").write_bytes(b"cloud")
            test.keep_saves(folder)
            old.write_bytes(b"test")
            Path(cloud, "SAVE02.SAV").unlink()
            Path(cloud, "SAVQ01.SAV").write_bytes(b"test")
            test.restore_saves()
            self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([Path(folder), cloud])},
                             {"SAVE01.SAV": b"mine", "SAVE02.SAV": b"cloud"})


@unittest.skipUnless(SL and WOTR, "needs both games")
class Installed(unittest.TestCase):
    def test_script_in_the_copy(self):
        """A start with a plan ends with the plan's script in the copy, and a normal start has none."""
        import shutil
        from dsloader import gff, icons, kalzith, ravager
        shipped = areas.LAYOUTS
        for name, folder, other, copies in (
                ("sl", SL, WOTR, {"GPLDATA.GFF": kalzith.SCRIPTS_FILE, "SEGOBJEX.GFF": icons.OBJECTS_FILE}),
                ("wotr", WOTR, SL, {"GPLDATA.GFF": ravager.SCRIPT_COPY, "OBJEX.GFF": ravager.OBJECTS_COPY})):
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                stock = areas.Stock(folder, name, other)
                area = max(areas.FREE[name])
                layout = {"version": 1, "game": name, "source": 2 if name == "sl" else 50, "area": area, "name": "Trial",
                          "flags": {"Met": {"number": areastory.pool(stock)[-1], "bit": 3}}}
                dos = Path(tmp, "dos")
                dos.mkdir()
                for source, copy in copies.items():
                    shutil.copyfile(stock.files[source], dos / copy)
                plan = areatest.write(tmp, name, {"trial.json": layout}, "trial.json", (20, 20), on=["Met"])
                try:
                    test = areatest.begin(plan)
                    self.assertIsNone(areas.install(folder, dos, name, other))
                    self.assertEqual(areas.LEFT_OUT, [])
                finally:
                    areas.LAYOUTS, areatest.CURRENT = shipped, None
                chunks = gff.read_gff((dos / next(iter(copies.values()))).read_bytes())
                self.assertEqual(chunks["GPL ", test.number], areatest.script(area, (20, 20), test.values))


if __name__ == "__main__":
    unittest.main()
