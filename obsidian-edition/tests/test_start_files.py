"""The Loader's start on the player's real game files: launch.prepare_patched_game on Shattered Lands
(DSUN_SL, its folder) with every switch at its default, its copies written into a temporary dos folder.
It must say no problem and leave nothing out. The writers are unit-tested on made-up data elsewhere;
this catches a writer that breaks on the real files (2026-11-26: weaponpages.slot's UnboundLocalError
stopped every start, on either engine). Wake of the Ravager's start the same: ravager.prepare on the
sequel's folder (DSUN_WOTR; with DSUN_SL, Shattered Lands' too, for the new items' pictures) writes every
copy with no problem. Without the folders they are skipped (CI has the games only in the tests workflow's
game-files job, once its secret is set)."""

import json
import os
import re
import shutil
import struct
import sys
from contextlib import contextmanager
from pathlib import Path
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import areanumbers, areas, areastory, dataitems, game, gamepatch, gff, gpl, icons, itemtables, launch, lightart, lightslot, paints, prepcache, ravager, ravitems, spelltexts  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[2] / "playtest" / "areas"
SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


@contextmanager
def empty_areas(test, dos, game_id):
    """Compare with the normal mod copies just before area installation.
    This includes every MAS doorway, GPL conversation and regional override.
    """
    install = areas.install
    before = {}

    def copies():
        return {p.name: p.read_bytes() for p in Path(dos).iterdir()
                if p.suffix.upper() == ".GFF" or p.name.endswith("-areas.json")}

    def checked(*args):
        before.update(copies())
        return install(*args)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        active = root / "areas"
        (active / game_id).mkdir(parents=True)
        staged = root / "grey-isles" / "areas" / game_id
        staged.mkdir(parents=True)
        sample = "desert.json" if game_id == "sl" else "tyr.json"
        shutil.copyfile(EXAMPLES / sample, staged / "isles-test.json")
        with mock.patch.object(areas, "LAYOUTS", active), mock.patch.object(
                areas, "install", side_effect=checked) as called:
            yield
            called.assert_called_once()
            test.assertFalse(areas.LEFT_OUT)
            test.assertIn("GPLDATA.GFF" if game_id == "sl" else ravager.SCRIPT_COPY, before)
            check_free_numbers(test, game_id, before["GPLDATA.GFF" if game_id == "sl" else ravager.SCRIPT_COPY],
                               SL if game_id == "sl" else WOTR)
            after = copies()
            test.assertEqual(before.keys(), after.keys())
            for name in before:
                test.assertTrue(before[name] == after[name], f"Empty areas changed {name}")


def check_free_numbers(test, game_id, scripts, source):
    """SCRIPTS (the finished copy, before the mod's maps join it) use no saved number that the area editor offers."""
    found, fields = gpl.load_scripts(scripts)
    used = {n for script in found.values() for kind, n in areastory.variables(gpl.decode(script, fields))
            if kind == areastory.NUMBER}
    test.assertFalse(used & set(areastory.pool(areas.Stock(source, game_id))))


def check_moved_gifts(test, objects):
    """What the mod's maps took from somebody to give elsewhere, they no longer carry (3.0.8's people had it back)."""
    moved = {name for path in areas.LAYOUTS.joinpath("sl").glob("*.json")
             for name in re.findall(r'"gift": ?"([^"]+)"', path.read_text(encoding="utf-8"))}
    test.assertTrue({"Greenbright", "Linebreaker", "Boots of Speed", "Ring of Protection +1"} <= moved)
    for name in moved - {"Inixhide", "Hooded Lantern", "Eternal Light Coin", "Lantern of Continual Light",
                         "Lantern of Continual Darkness"}:  # (one more of each of these is made)
        owner, item = areastory.gift_owner(name)
        with test.subTest(name):
            test.assertNotIn(dataitems.placed(item), dataitems.items_of(objects["RDFF", owner]))


def check_lantern_fallback(test, source, sequel):
    with tempfile.TemporaryDirectory() as tmp:
        folder, dos = Path(tmp, "game"), Path(tmp, "dos")
        folder.mkdir()
        dos.mkdir()
        for f in Path(source).iterdir():
            if f.is_file() and f.suffix.upper() in (".GFF", ".EXE") and f.name.upper() != "RESOURCE.GFF":
                shutil.copyfile(f, folder / f.name)
        stock = Path(source, "RESOURCE.GFF").read_bytes()
        resource = gff.read_gff(stock)
        occupied = {("APFM", lightslot.FORM): resource["APFM", lightslot.WAIST_FORM]}
        (folder / "RESOURCE.GFF").write_bytes(icons.with_chunks(stock, occupied))
        with mock.patch.object(launch, "DOS_DIR", str(dos)):
            problem = ravager.prepare(str(folder), str(dos), {}, SL) if sequel else launch.prepare_patched_game(str(folder), {})
        test.assertIsNone(problem)
        patched = gff.read_gff((dos / (ravager.RESOURCE_COPY if sequel else "RESOURCE.GFF")).read_bytes())
        test.assertEqual(patched["APFM", lightslot.FORM], occupied["APFM", lightslot.FORM])
        test.assertEqual(struct.unpack_from("<H", patched["BMP ", 13007], 4)[0], 23)
        exe = (dos / (ravager.PATCHED_EXE if sequel else launch.PATCHED_EXE)).read_bytes()
        patches = ravager.PATCHES if sequel else gamepatch.PATCHES
        for patch in patches:
            if patch.name in gamepatch.LANTERN_PATCHES:
                test.assertEqual(exe[patch.offset:patch.offset + len(patch.original)], patch.original, patch.name)
        if sequel:
            chunks = gff.read_gff((dos / ravager.OBJECTS_COPY).read_bytes())
            test.assertEqual(chunks[ravager.TYPES_CHUNK][ravager.LANTERN_TYPE * ravager.TYPE_SIZE + 5], 2)
            if SL:
                records, _ = dataitems.records(chunks["RDFF", ravitems.own_object(lightart.LANTERN)])
                record = next(r for r in records if r.kind == ravager.TYPE_KIND_RECORD)
                test.assertEqual(record.data[5], 2)
        else:
            test.assertEqual(patched["WIND", lightslot.WINDOW], resource["WIND", lightslot.WINDOW])
            test.assertIn(("ICON", icons.GRACE_ICON), patched)
            chunks = gff.read_gff((dos / "GPLDATA.GFF").read_bytes())
            test.assertEqual(chunks[itemtables.TYPES_CHUNK][game.LANTERN_TYPE * itemtables.TYPE_SIZE + 9], 2)


@unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
class ShatteredLandsStartTests(unittest.TestCase):
    def test_every_copy_made(self):
        with tempfile.TemporaryDirectory() as dos:
            for name in os.listdir(launch.DOS_DIR):  # (the mod's own DOS programs the copies sit beside)
                if name.upper().endswith((".EXE", ".COM")) and name.upper() != launch.PATCHED_EXE:
                    with open(os.path.join(launch.DOS_DIR, name), "rb") as f, \
                            open(os.path.join(dos, name), "wb") as out:
                        out.write(f.read())
            with mock.patch.object(launch, "DOS_DIR", dos), empty_areas(self, dos, "sl"):
                problem = launch.prepare_patched_game(SL, dict(launch.SWITCH_DEFAULTS))
            self.assertIsNone(problem)
            self.assertIsNone(launch.left_out_line())
            self.assertTrue(os.path.isfile(os.path.join(dos, launch.PATCHED_EXE)))
            self.assertGreaterEqual(paints.write(dos, SL), 400)  # (of 181 talk faces and 305 paintings, those known in the copies)
            copy = gff.read_gff(Path(dos, "RESOURCE.GFF").read_bytes())
            objects = gff.read_gff(Path(dos, icons.OBJECTS_FILE).read_bytes())
            eye = dataitems.records(objects["RDFF", 11])[0][0].data
            self.assertEqual(eye[game.CREATURE_NAME:].split(b"\0", 1)[0], b"Old One-Eye")
            # The dice ring identifies Gedron's safe only by script position and range.
            scripts, fields = gpl.load_scripts(Path(dos, "GPLDATA.GFF").read_bytes())
            rolls = [key for key, data in scripts.items()
                     for op in gpl.walk(gpl.decode(data, fields))
                     if op.at + 3 == 6165 and op.code == 0x52 and op.args == [("n", 99)]]
            self.assertEqual(rolls, [("GPL ", 71)])
            for obj, name in ((94, b"Magera Guard"), (71, b"Magera")):
                raider = dataitems.records(objects["RDFF", obj])[0][0].data
                self.assertEqual(raider[game.CREATURE_NAME:].split(b"\0", 1)[0], name)
            for number in (9, 18, 20, 75, 164, 166):
                self.assertEqual(copy["SPIN", number], spelltexts.TEXTS[number].encode("ascii") + b"\r\n")
            gaze = icons.decode(copy["ICON", 21006])
            turning = icons.decode(copy["ICON", 21048])
            self.assertEqual([len(row) for row in gaze], [16] * 16)
            self.assertNotEqual(gaze, turning)
            self.assertTrue(set(sum(gaze, [])) <= set(range(30, 80)) | set(range(128, 223)))

    def test_a_start_with_nothing_changed_builds_nothing(self):
        """Every start built all the new areas again, half a minute with the Loader's window frozen (2026-12-24)."""
        with tempfile.TemporaryDirectory() as dos, mock.patch.object(launch, "DOS_DIR", dos), \
                mock.patch.object(areas, "install", side_effect=areas.install) as install:
            settings = dict(launch.SWITCH_DEFAULTS)

            def start(**changed):
                install.reset_mock()
                self.assertIsNone(launch.prepare_patched_game(SL, {**settings, **changed}))
                self.assertIsNone(launch.left_out_line())
                return install.call_count, {p.name: p.read_bytes() for p in Path(dos).iterdir()
                                            if p.is_file() and p.name != prepcache.CACHE_FILE}
            built, first = start()
            self.assertEqual(built, 1)
            self.assertIn("sl-areas.json", first)
            check_moved_gifts(self, gff.read_gff(first[icons.OBJECTS_FILE]))
            built, second = start()
            self.assertEqual(built, 0)
            self.assertEqual(first.keys(), second.keys())
            for name in first:
                self.assertTrue(first[name] == second[name], name)
            Path(dos, "RGN2E.GFF").unlink()  # (a copy gone, or a switch turned: all of them again)
            built, again = start()
            self.assertEqual(built, 1)
            self.assertTrue(first["RGN2E.GFF"] == again["RGN2E.GFF"])
            built, off = start(night_tint=False)
            self.assertEqual(built, 1)
            self.assertFalse(first["GPLDATA.GFF"] == off["GPLDATA.GFF"])

    def test_staged_area_and_doorway_require_active_copy(self):
        """A private area-20 doorway must disappear again on the next clean start."""
        self.assertEqual(areas.LAYOUTS, Path(__file__).resolve().parents[1] / "areas")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            active = root / "areas" / "sl" / "test.json"
            staged = root / "grey-isles" / "areas" / "sl" / "test.json"
            dos = root / "dos"
            for folder in (active.parent, staged.parent, dos):
                folder.mkdir(parents=True)
            layout = json.loads((EXAMPLES / "desert.json").read_text())
            layout["door"]["from"] = 20
            staged.write_text(json.dumps(layout))

            def build(enabled):
                self.assertIsNone(launch.prepare_patched_game(SL, dict(launch.SWITCH_DEFAULTS)))
                self.assertIsNone(launch.left_out_line())
                self.assertEqual((dos / "RGN01.GFF").exists(), enabled)
                self.assertEqual((dos / "sl-areas.json").exists(), enabled)
                return gff.read_gff((dos / "GPLDATA.GFF").read_bytes())

            with mock.patch.object(launch, "DOS_DIR", str(dos)), mock.patch.object(areas, "LAYOUTS", active.parent.parent), \
                    mock.patch.object(launch, "RECOVERED", []), mock.patch.object(areanumbers, "leave"):  # (it writes to the game's own folder)
                normal = build(False)
                shutil.copyfile(staged, active)
                self.assertNotEqual(build(True)["MAS ", 20], normal["MAS ", 20])
                active.unlink()
                restored = build(False)
                self.assertEqual(restored.keys(), normal.keys())
                for key in normal:
                    self.assertTrue(restored[key] == normal[key], key)

    def test_occupied_lantern_form(self):
        check_lantern_fallback(self, SL, False)

    def test_every_copy_made_after_the_sequel(self):
        """The same with the sequel's layout left on, as a sequel's game played from the Loader's window
        leaves it (2026-11-27: the new items, people and icons were left out)."""
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.test_every_copy_made()


@unittest.skipUnless(WOTR, "needs DSUN_WOTR (Wake of the Ravager's folder)")
class RavagerStartTests(unittest.TestCase):
    def test_occupied_lantern_form(self):
        check_lantern_fallback(self, WOTR, True)

    def test_every_copy_made(self):
        with tempfile.TemporaryDirectory() as dos:
            with empty_areas(self, dos, "wotr"):
                problem = ravager.prepare(WOTR, dos, dict(launch.SWITCH_DEFAULTS), SL)
            self.assertIsNone(problem)
            self.assertGreaterEqual(paints.write(dos, SL, WOTR), 400)  # (178 and 305)
            copy = gff.read_gff(Path(dos, ravager.RESOURCE_COPY).read_bytes())
            for number, sl in ((9, 9), (18, 18), (20, 20), (121, 75), (261, 164), (263, 166)):
                self.assertEqual(copy["SPIN", number], spelltexts.TEXTS[sl].encode("ascii") + b"\r\n")
            for name in (ravager.PATCHED_EXE, ravager.RESOURCE_COPY, ravager.SCRIPT_COPY, ravager.OBJECTS_COPY):
                self.assertTrue(os.path.getsize(os.path.join(dos, name)) > 0, name)
            objects = gff.read_gff(Path(dos, ravager.OBJECTS_COPY).read_bytes())
            names = gff.read_gff(Path(dos, ravager.RESOURCE_COPY).read_bytes())["TEXT", 1000].splitlines()
            for obj, name in ((3317, b"Switch"), (3318, b"Switch"), (5043, b"Ore car"), (5044, b"Ore car")):
                item = dataitems.records(objects["RDFF", obj])[0][0].data
                index = int.from_bytes(item[ravitems.ITEM_NAME:ravitems.ITEM_NAME + 2], "little")
                self.assertGreater(index, 0)
                self.assertEqual(names[index - 1].strip(), name)
            at = ravager.creature_field(game.CREATURE_NAME)
            for number in (401, 494, 545):
                feyr = dataitems.records(objects["RDFF", number])[0][0].data
                self.assertEqual(feyr[at:].split(b"\0", 1)[0], b"Great Feyr")
            row = 112 * ravager.CREATURE_SIZE + at
            self.assertEqual(objects["ALL ", 2][row:row + 11], b"\x0aGreat Feyr")


if __name__ == "__main__":
    unittest.main()
