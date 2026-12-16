"""Codex's #929 and #931, the freeze report's saves, both games.

#929: a folder holding SAVE01.SAV and save01.sav (a case-sensitive file system) bundled whichever spelling the
folder listed first, not the file the game sees (namedsaves.visible_save: the exact spelling).
#931: any SAV<letter><two digits>.SAV counted as a slot, so five newer files named like slots the game can't load
(SAVE00, SAVE11, SAVQ99, SAVX01, SAVZ01) took every place of the five newest saves."""
import os
import sys
import tempfile
import time
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import freeze, namedsaves  # noqa: E402


def _case_sensitive(folder):
    probe = os.path.join(folder, "Probe")
    open(probe, "w").close()
    try:
        return not os.path.exists(os.path.join(folder, "probe"))
    finally:
        os.remove(probe)


class SpellingTests(unittest.TestCase):
    def test_the_spelling_the_game_sees(self):
        for wotr, overlay in ((False, False), (False, True), (True, False)):
            with tempfile.TemporaryDirectory() as tmp:
                if not _case_sensitive(tmp):
                    self.skipTest("a case-insensitive file system")
                saves = os.path.join(tmp, "cloud_saves") if overlay else tmp
                os.makedirs(saves, exist_ok=True)
                with open(os.path.join(saves, "save01.sav"), "wb") as f:
                    f.write(b"older")
                with open(os.path.join(saves, "SAVE01.SAV"), "wb") as f:
                    f.write(b"current")
                self.assertEqual(open(namedsaves.visible_save(tmp, "SAVE01.SAV", wotr, overlay), "rb").read(),
                                 b"current")
                listed = os.listdir
                for lower_first in (False, True):
                    with mock.patch("os.listdir", lambda folder: sorted(listed(folder), reverse=lower_first)):
                        files, _ = freeze.bundle_files(tmp, wotr, overlay)
                    got = dict(files)
                    self.assertEqual(got["saves/SAVE01.SAV"], b"current", (wotr, overlay, lower_first))

    def test_only_a_lower_case_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "save03.sav"), "wb") as f:
                f.write(b"mine")
            files, _ = freeze.bundle_files(tmp, False, False)
            self.assertEqual(dict(files)["saves/SAVE03.SAV"], b"mine")


class SlotNameTests(unittest.TestCase):
    SLOTS = ["SAVE01.SAV", "SAVB01.SAV", "SAVC10.SAV", "SAVD01.SAV", "SAVQ10.SAV"]
    OTHERS = ["SAVX01.SAV", "SAVE00.SAV", "SAVE11.SAV", "SAVQ99.SAV", "SAVZ01.SAV"]

    def test_names_the_game_cant_load_take_no_place(self):
        for wotr in (False, True):
            with tempfile.TemporaryDirectory() as tmp:
                def add(names, stamp):
                    for name in names:
                        path = os.path.join(tmp, name)
                        with open(path, "wb") as f:
                            f.write(b"fixture")
                        os.utime(path, (stamp, stamp))
                add(self.SLOTS, 1700000000)
                add(self.OTHERS, 1700000100)
                files, _ = freeze.bundle_files(tmp, wotr, False)
                path = freeze.write_report(tmp, time.time(), "test", b"", files)
                with zipfile.ZipFile(path) as z:
                    got = sorted(n[6:] for n in z.namelist() if n.startswith("saves/"))
                self.assertEqual(got, sorted(self.SLOTS), wotr)

    def test_the_pattern(self):
        for name in ("SAVE01.SAV", "savb10.sav", "SAVQ05.SAV", "SAVD09.SAV"):
            self.assertTrue(freeze.SAVE_FILE.match(name), name)
        for name in self.OTHERS + ["SAVE1.SAV", "SAVE010.SAV"]:
            self.assertFalse(freeze.SAVE_FILE.match(name), name)


if __name__ == "__main__":
    unittest.main()
