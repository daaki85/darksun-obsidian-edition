"""Test from here: the plan, its script and the boxes that run it, on the players' real game files."""
import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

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
        kept = mock.patch.object(areatest, "KEPT", Path(self.folder.name, "area-test-saves"))
        kept.start()
        self.addCleanup(kept.stop)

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

    def test_script_keeps_the_other_half_of_a_long_number(self):
        for word, keep, put in ((214, ~0xFFFF, 0x8001), (215, 0xFFFF, -0x7FFF0000)):
            ops = gpl.decode(areatest.script(12, (10, 11), {word: 0x8001}), b"")
            (_, terms), dest = ops[1].args
            self.assertEqual(terms, ["(", ("var", 0x8A, 7), "&", ("n", keep), ")", "|", ("n", put)])
            self.assertEqual(dest, ("var", 0x0A, 7))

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
        gd = SimpleNamespace(guest=guest, ds=ds, load_seg=load, game_time=lambda: clock[0], region=lambda: 10, number=lambda n: 0,
                             leader_square=lambda: (5, 0xFFF), in_combat=lambda: False)
        log = SimpleNamespace(game=gd)
        test.watch(log)
        self.assertFalse(test.moved)  # (not placed on the map yet)
        gd.leader_square = lambda: (5, 6)
        test.watch(log)
        self.assertEqual(len(test._boxes(gd, records, heads)), 8)
        self.assertEqual(struct.unpack("<hhhhBB", guest.read(records, 10)), (1, 300, 6, 6, 1, 1))
        self.assertEqual(struct.unpack("<i", guest.read(0x80000, 4))[0], 12 * 3600 * 2)  # (20:00, from 08:00)
        clock[0] = 12 * 3600 + 60
        ring = lambda: {struct.unpack("<hh", guest.read(at + areatest.PLACE, 4)) for at in test._boxes(gd, records, heads)}
        gd.leader_square = lambda: (4, 5)  # the party spreads out, its leader off the middle
        test.watch(log)
        self.assertNotIn((3, 4), ring())  # (a step perhaps: left alone)
        test.watch(log)
        self.assertEqual(ring(), {(4 + dx, 5 + dy) for dx, dy in areatest.ROUND})
        gd.leader_square = lambda: (1, 97)  # by the map's edge
        test.watch(log)
        test.watch(log)
        self.assertEqual(ring(), {(1 + dx, 97 + dy) for dx, dy in areatest.ROUND if dy <= 0})
        gd.leader_square = lambda: (5, 6)
        test.watch(log)
        test.watch(log)
        self.assertEqual(len(ring()), 8)
        guest.write(heads + areatest.BOXES, struct.pack("<H", 0xFFFF))  # the party is on the new map
        test.watch(log)
        self.assertEqual(test._boxes(gd, records, heads), [])
        clock[0] = 3600  # a save loaded again
        test.watch(log)
        self.assertEqual(len(test._boxes(gd, records, heads)), 8)

    def test_a_save_made_on_the_map(self):
        """The boxes go once the script has run, though the party is on the same map (#1937)."""
        test = areatest.Test(self.plan())
        test.number, test.ran = 300, 180
        guest, ds, load = Guest(), 0x5000, 0x1000
        records, heads = 0x70000, (load + areatest.HEADS["sl"]) * 16
        numbers = 0x60000
        guest.write((load + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS, struct.pack("<HH", 0, 0x6000))
        guest.write(ds * 16 + areatest.RECORDS["sl"], struct.pack("<HH", 0, 0x7000))
        for n in range(20):
            guest.write(records + n * areatest.SIZE + areatest.NEXT, struct.pack("<H", n + 1 if n < 19 else 0xFFFF))
        # (record 0 is a box of the map's own)
        guest.write(records, struct.pack("<hhhhBBBH", 1, 77, 40, 40, 1, 1, 0, 0xFFFF))
        guest.write(heads + areatest.FREE, struct.pack("<H", 1))
        guest.write(heads + areatest.BOXES, struct.pack("<H", 0))
        guest.write(ds * 16 + game.GAME_TIME_SCALE, b"\x02")
        guest.write(ds * 16 + game.GAME_TIME_PTR, struct.pack("<HH", 0, 0x8000))
        clock, square = [3600], [(20, 20)]
        gd = SimpleNamespace(guest=guest, ds=ds, load_seg=load, game_time=lambda: clock[0], region=lambda: 12,
                             leader_square=lambda: square[0], in_combat=lambda: False,
                             number=lambda n: struct.unpack("<h", guest.read(numbers + 2 * n, 2))[0])
        log = SimpleNamespace(game=gd)

        def listed(head):
            out, n = [], struct.unpack("<H", guest.read(heads + head, 2))[0]
            while n != 0xFFFF:
                out.append(n)
                n = struct.unpack("<H", guest.read(records + n * areatest.SIZE + areatest.NEXT, 2))[0]
            return out
        for hour in (3600, 90000):  # (a save from before the test loaded twice, the second time one with a later hour)
            guest.write(numbers + 2 * 180, bytes(2))
            clock[0], square[0] = hour, (20, 20)
            test.watch(log)
            self.assertEqual(len(listed(areatest.BOXES)), 9)
            guest.write(numbers + 2 * 180, struct.pack("<H", areatest.RUN))  # a step: the script runs, and moves the party
            clock[0], square[0] = 60000, (10, 11)
            test.watch(log)
            self.assertEqual(listed(areatest.BOXES), [0])
            self.assertEqual(sorted(listed(areatest.FREE)), list(range(1, 20)))
            self.assertEqual(gd.number(180), areatest.ARRIVED)
            for row in range(11, 4, -1):  # and it walks on
                square[0] = (10, row)
                for _ in range(3):
                    clock[0] += 1
                    test.watch(log)
                    self.assertEqual(listed(areatest.BOXES), [0])
        clock[0], square[0] = 5000, (10, 8)  # a save made in the test: it has the number, and the party stays
        for _ in range(3):
            test.watch(log)
            self.assertEqual(listed(areatest.BOXES), [0])
        guest.write(numbers + 2 * 180, bytes(2))
        test.watch(log)
        self.assertEqual(len(listed(areatest.BOXES)), 9)
        guest.write(numbers + 2 * 180, struct.pack("<H", areatest.ARRIVED))  # (they were put while it was being loaded)
        test.watch(log)
        self.assertEqual(listed(areatest.BOXES), [0])
        test.ran = None  # (no number free: a party on the map already is left where it is)
        guest.write(heads + areatest.BOXES, struct.pack("<H", 0))
        clock[0] = 100
        test.watch(log)
        self.assertEqual(listed(areatest.BOXES), [0])

    def test_the_number_that_tells(self):
        """No script and no map has it."""
        first = max(areastory.POOLS["sl"] - set(areastory.CLOCK_WORDS["sl"].values()))
        self.plan()
        areas.LAYOUTS = Path(self.folder.name, "areas")
        found = areatest.unused({}, "sl", ())
        self.assertLessEqual(found, first)
        used = gpl.encode_op((0x16, [("n", 1), ("var", areastory.NUMBER, found)])) + b"\x31"
        self.assertLess(areatest.unused({("GPL ", 5): used}, "sl", ()), found)
        self.assertLess(areatest.unused({}, "sl", {found: 0}), found)
        self.assertIsNone(areatest.unused({}, "sl", areastory.POOLS["sl"]))

    def test_saves_put_back(self):
        test = areatest.Test(self.plan())
        with tempfile.TemporaryDirectory() as folder:
            old, cloud = Path(folder, "SAVE01.SAV"), Path(folder, "cloud_saves")
            cloud.mkdir()
            Path(folder, "DSUN.EXE").touch()
            old.write_bytes(b"mine")
            Path(cloud, "SAVE02.SAV").write_bytes(b"cloud")
            mixed = {Path(folder, "Save03.Sav"): b"three", Path(cloud, "CharSave.gff"): b"party"}
            for path, data in mixed.items():
                path.write_bytes(data)
            os.utime(old, (1000, 1000))
            test.keep_saves(folder)
            for path in (old, *mixed):
                path.write_bytes(b"test")
            Path(cloud, "SAVE02.SAV").unlink()
            Path(cloud, "SAVQ01.SAV").write_bytes(b"test")
            self.assertIsNone(test.restore_saves())
            self.assertEqual(old.stat().st_mtime, 1000)  # (the quick saves go by it: #1471)
            self.assertFalse(areatest.pending())
            self.assertEqual(sorted(p.name for p in areatest.KEPT.rglob("*") if p.is_file()),
                             ["CharSave.gff", "SAVE01.SAV", "SAVQ01.SAV", "Save03.Sav"])  # (the test's own, none lost)
            self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([Path(folder), cloud])},
                             {"SAVE01.SAV": b"mine", "SAVE02.SAV": b"cloud", "Save03.Sav": b"three", "CharSave.gff": b"party"})

    def test_a_test_cut_short(self):
        """The Loader ended before it put the saves back: the next one does, once, and keeps the test's (#1469)."""
        self.assertIsNone(areatest.recover())
        with tempfile.TemporaryDirectory() as folder:
            mine, new = Path(folder, "SAVE01.SAV"), Path(folder, "SAVE02.SAV")
            Path(folder, "DSUN.EXE").touch()  # (a game's folder: nothing is put back in another)
            mine.write_bytes(b"mine")
            os.utime(mine, (1000, 1000))
            areatest.Test(self.plan()).keep_saves(folder)
            mine.write_bytes(b"the test's")
            new.write_bytes(b"new in the test")
            self.assertIn("Your saves from before it are back", areatest.recover())
            self.assertEqual((mine.read_bytes(), mine.stat().st_mtime, new.exists()), (b"mine", 1000, False))
            kept = areatest.KEPT / areatest.FROM_TEST
            self.assertEqual({p.name: p.read_bytes() for p in kept.iterdir()},
                             {"SAVE01.SAV": b"the test's", "SAVE02.SAV": b"new in the test"})
            mine.write_bytes(b"played since")
            self.assertIsNone(areatest.recover())
            self.assertEqual(mine.read_bytes(), b"played since")
            # a second, cut short as its copy was written: nothing is put back from a part of one
            areatest.Test(self.plan()).keep_saves(folder)
            (areatest.KEPT / areatest.LIST).unlink()
            self.assertIsNone(areatest.recover())

    def test_a_kept_save_gone_is_said(self):
        """One of the listed saves missing looked like no test to put back: the test's saves stayed, untold (#1519)."""
        with tempfile.TemporaryDirectory() as folder:
            mine = Path(folder, "SAVE01.SAV")
            Path(folder, "DSUN.EXE").touch()
            mine.write_bytes(b"mine")
            areatest.Test(self.plan()).keep_saves(folder)
            mine.write_bytes(b"the test's")
            kept, away = areatest.KEPT / "0.sav", Path(folder, "away")
            kept.rename(away)
            self.assertIn("can't be read", areatest.recover())
            self.assertEqual(mine.read_bytes(), b"the test's")
            away.rename(kept)
            self.assertIn("Your saves from before it are back", areatest.recover())
            self.assertEqual(mine.read_bytes(), b"mine")

    def test_a_second_test_leaves_saves_that_wait(self):
        """Saves that can't be put back yet (their folder away) stay kept through another test, the other game's
        too, and come back once they can (Codex's review of #1481); the Loader starts no test until then."""
        from dsloader import launch
        with tempfile.TemporaryDirectory() as folder:
            sl, away, wake = (Path(folder, name) for name in ("sl", "away", "wake"))
            sl.mkdir()
            wake.mkdir()
            for game_folder in (sl, wake):
                (game_folder / "DSUN.EXE").touch()
            (sl / "SAVE01.SAV").write_bytes(b"before")
            areatest.Test(self.plan()).keep_saves(sl)
            (sl / "SAVE01.SAV").write_bytes(b"test")
            sl.rename(away)
            self.assertIn("couldn't be put back", areatest.recover())
            with mock.patch.object(areatest, "CURRENT", areatest.Test(self.plan())), \
                    mock.patch.multiple(launch, load_settings=mock.DEFAULT, hold_game=mock.DEFAULT, release_game=mock.DEFAULT,
                                        running_game=lambda path: None, _launch=mock.DEFAULT) as made:
                with self.assertRaisesRegex(launch.LaunchError, "No area test starts until they are back"):
                    launch.launch(str(wake))
                made["_launch"].assert_not_called()
            second = areatest.Test(self.plan())
            with self.assertRaises(FileExistsError):  # (nor could it keep its own)
                second.keep_saves(wake)
            second.restore_saves()
            away.rename(sl)
            self.assertIn("are back", areatest.recover())
            self.assertEqual((sl / "SAVE01.SAV").read_bytes(), b"before")
            self.assertFalse(areatest.pending())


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
                self.assertEqual(chunks["GPL ", test.number],
                                 areatest.script(area, (20, 20), {**test.values, test.ran: areatest.RUN}))
                self.assertNotIn(test.ran, test.values)

    def test_from_the_editor(self):
        """The button, a click on open ground, a flag ticked, and the plan the game is started with."""
        import tkinter as tk
        from unittest.mock import patch
        from dsloader import editor
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        path = areas.LAYOUTS / "sl" / "far-sands.json"
        layout = json.loads(path.read_text(encoding="utf-8"))
        window = editor.Editor(root)
        with patch.object(editor.messagebox, "showerror", side_effect=AssertionError):
            window.start(areas.Stock(SL, "sl", WOTR), layout, path)
            window.map.xview_moveto(0)
            window.map.yview_moveto(0)
            root.update()

            def click(col, row):
                window.test_here()
                window.press(SimpleNamespace(x=int(col*16+8-window.map.canvasx(0)), y=int(row*16+8-window.map.canvasy(0)), state=0))
                root.update()
                return root.grab_current()
            grid = window.region["GMAP", layout["area"]]
            wall = next(i for i, value in enumerate(grid) if value >= 192)
            self.assertIsNone(click(wall % areas.COLS, wall // areas.COLS))
            self.assertIn("blocked", window.status.get())
            dialog = click(*layout["arrivals"][0])

            def parts(widget):
                yield widget
                for child in widget.winfo_children():
                    yield from parts(child)
            ticks = {w["text"]: w for w in parts(dialog) if isinstance(w, tk.Checkbutton)}
            self.assertEqual(list(ticks), ["Asked about Toma", "At the stones", "Garr paid", "Hadra dead", "Heard about Toma",
                                           "Knows he's dead", "Met Hadra", "Met Toma", "Saw the cord",
                                           "Snubbed Hadra", "Told Hadra", "Told of the tunnel",
                                           "Toma cured", "Toma dead", "Wants proof", "Won't believe it"])
            ticks["Told Hadra"].invoke()
            with tempfile.TemporaryDirectory() as tmp, patch.object(editor.tempfile, "gettempdir", return_value=tmp), \
                    patch.object(editor.subprocess, "Popen") as started:
                next(w for w in parts(dialog) if isinstance(w, tk.Button) and w["text"] == "Start the game").invoke()
                command = started.call_args[0][0]
                plan = json.loads(Path(command[-1]).read_text(encoding="utf-8"))
        self.assertEqual(command[2:6], ["dsloader", "play", "--game-dir", SL])
        self.assertEqual((plan["file"], plan["square"], plan["hour"], plan["on"]),
                         ("far-sands.json", layout["arrivals"][0], 12, ["Told Hadra"]))


if __name__ == "__main__":
    unittest.main()
