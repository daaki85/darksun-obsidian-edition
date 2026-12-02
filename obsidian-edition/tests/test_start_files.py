"""The Loader's start on the player's real game files: launch.prepare_patched_game on Shattered Lands
(DSUN_SL, its folder) with every switch at its default, its copies written into a temporary dos folder.
It must say no problem and leave nothing out. The writers are unit-tested on made-up data elsewhere;
this catches a writer that breaks on the real files (2026-11-26: weaponpages.slot's UnboundLocalError
stopped every start, on either engine). Wake of the Ravager's start the same: ravager.prepare on the
sequel's folder (DSUN_WOTR; with DSUN_SL, Shattered Lands' too, for the new items' pictures) writes every
copy with no problem. Without the folders they are skipped (CI has the games only in the tests workflow's
game-files job, once its secret is set)."""

import os
import sys
from pathlib import Path
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import launch, ravager  # noqa: E402

SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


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

    def test_occupied_lantern_form_preserves_the_window_and_other_additions(self):
        from dsloader import gff, icons, lightslot
        stock = Path(SL, "RESOURCE.GFF").read_bytes()
        resource = gff.read_gff(stock)
        with tempfile.TemporaryDirectory() as folder:
            source, dest = Path(folder, "RESOURCE.GFF"), Path(folder, "patched.gff")
            occupied = {("APFM", lightslot.FORM): resource["APFM", lightslot.WAIST_FORM]}
            source.write_bytes(icons.with_chunks(stock, occupied))
            icons.write_resources(str(source), str(dest))
            patched = gff.read_gff(dest.read_bytes())
        self.assertEqual(patched["WIND", lightslot.WINDOW], resource["WIND", lightslot.WINDOW])
        self.assertEqual(patched["APFM", lightslot.FORM], occupied["APFM", lightslot.FORM])
        self.assertIn(("ICON", icons.GRACE_ICON), patched)

    def test_every_copy_made_after_the_sequel(self):
        """The same with the sequel's layout left on, as a sequel's game played from the Loader's window
        leaves it (2026-11-27: the new items, people and icons were left out)."""
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.test_every_copy_made()


@unittest.skipUnless(WOTR, "needs DSUN_WOTR (Wake of the Ravager's folder)")
class RavagerStartTests(unittest.TestCase):
    def test_every_copy_made(self):
        with tempfile.TemporaryDirectory() as dos:
            problem = ravager.prepare(WOTR, dos, dict(launch.SWITCH_DEFAULTS), SL)
            self.assertIsNone(problem)
            for name in (ravager.PATCHED_EXE, ravager.RESOURCE_COPY, ravager.SCRIPT_COPY, ravager.OBJECTS_COPY):
                self.assertTrue(os.path.getsize(os.path.join(dos, name)) > 0, name)


if __name__ == "__main__":
    unittest.main()
