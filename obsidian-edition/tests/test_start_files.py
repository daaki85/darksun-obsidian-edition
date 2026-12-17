"""The Loader's start on the player's real game files: launch.prepare_patched_game on Shattered Lands
(DSUN_SL, its folder) with every switch at its default, its copies written into a temporary dos folder.
It must say no problem and leave nothing out. The writers are unit-tested on made-up data elsewhere;
this catches a writer that breaks on the real files (2026-11-26: weaponpages.slot's UnboundLocalError
stopped every start, on either engine). Wake of the Ravager's start the same: ravager.prepare on the
sequel's folder (DSUN_WOTR; with DSUN_SL, Shattered Lands' too, for the new items' pictures) writes every
copy with no problem. Without the folders they are skipped (CI has the games only in the tests workflow's
game-files job, once its secret is set)."""

import os
import shutil
import struct
import sys
from pathlib import Path
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dataitems, game, gamepatch, gff, icons, itemtables, launch, lightart, lightslot, ravager, ravitems  # noqa: E402

SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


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
            with mock.patch.object(launch, "DOS_DIR", dos):
                problem = launch.prepare_patched_game(SL, dict(launch.SWITCH_DEFAULTS))
            self.assertIsNone(problem)
            self.assertIsNone(launch.left_out_line())
            self.assertTrue(os.path.isfile(os.path.join(dos, launch.PATCHED_EXE)))
            copy = gff.read_gff(Path(dos, "RESOURCE.GFF").read_bytes())
            gaze = icons.decode(copy["ICON", 21006])
            turning = icons.decode(copy["ICON", 21048])
            self.assertEqual([len(row) for row in gaze], [16] * 16)
            self.assertNotEqual(gaze, turning)
            self.assertTrue(set(sum(gaze, [])) <= set(range(30, 80)) | set(range(128, 223)))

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
            problem = ravager.prepare(WOTR, dos, dict(launch.SWITCH_DEFAULTS), SL)
            self.assertIsNone(problem)
            for name in (ravager.PATCHED_EXE, ravager.RESOURCE_COPY, ravager.SCRIPT_COPY, ravager.OBJECTS_COPY):
                self.assertTrue(os.path.getsize(os.path.join(dos, name)) > 0, name)


if __name__ == "__main__":
    unittest.main()
