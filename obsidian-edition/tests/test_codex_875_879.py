"""Codex's #875, #877, #878 and #879: an oversized GPL script left as it is before a repair's jump could
overflow (both games); the manual's anchors for a third heading of one name; DOSBox-X's blank memory file
setting and a relative memory folder; and only the sequel's own save names converted."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import dosboxx, manual, ravager, scriptfixes  # noqa: E402


class OversizedScriptTests(unittest.TestCase):  # (#875)
    def repair(self, relocate=()):
        return scriptfixes.Repair(31, 2, b"\x01\x02\x03", b"\x01\x02\x03\x04\x05", "test", relocate)

    def test_oversized_script_is_left_alone(self):
        for relocate in ((), (0,)):  # (Shattered Lands' plain detour; the sequel's relocated address)
            for size in (12_000, 65_535, 70_000):
                code = b"\x00\x00\x01\x02\x03" + bytes(size - 5)
                with self.subTest(relocate=relocate, size=size):
                    self.assertEqual(scriptfixes.repaired(31, code, [self.repair(relocate)], 11_376), code)

    def test_script_that_fits_is_still_repaired(self):
        code = b"\x00\x00\x01\x02\x03" + bytes(100)
        fixed = scriptfixes.repaired(31, code, [self.repair()], 11_376)
        self.assertNotEqual(fixed, code)
        self.assertEqual(fixed[2], scriptfixes.JUMP)

    def test_growth_past_the_limit_is_still_refused(self):
        code = b"\x00\x00\x01\x02\x03" + bytes(100)
        self.assertEqual(scriptfixes.repaired(31, code, [self.repair()], len(code) + 2), code)


class ManualAnchorTests(unittest.TestCase):  # (#877)
    def anchors(self, *headings):
        page = manual.Page("# T\n" + "".join(f"## {h}\n" for h in headings))
        return [a for a, _, _ in page.sections], page.body

    def test_repeated_headings_get_distinct_anchors(self):
        for headings, want in ((("Magic",) * 3, ["magic", "magic-1", "magic-2"]),
                               (("Magic", "Magic-1", "Magic"), ["magic", "magic-1", "magic-2"]),
                               (("Magic", "Magic", "Magic-1"), ["magic", "magic-1", "magic-1-1"])):
            with self.subTest(headings=headings):
                got, body = self.anchors(*headings)
                self.assertEqual(got, want)
                for a in want:
                    self.assertEqual(body.count(f'id="{a}"'), 1)


class DosboxxMemoryFileTests(unittest.TestCase):  # (#878)
    def conf(self, text):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "obsidian.conf")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            return dosboxx.conf_memory_file(path)

    def test_blank_setting_is_no_file(self):
        for blank in ("", " ", "\t", " \t "):
            with self.subTest(blank=blank):
                self.assertIsNone(self.conf(f"[dosbox]\nmemory file={blank}\nmemsize=32\n"))

    def test_named_file_kept_whole(self):
        self.assertEqual(self.conf("[dosbox]\nmemory file = /tmp/a b/x.mem  \nmemsize=32\n"), "/tmp/a b/x.mem")
        self.assertEqual(self.conf("MEMORY FILE=\tx.mem\n"), "x.mem")

    def test_relative_memory_folder_made_whole(self):
        with tempfile.TemporaryDirectory() as d:
            here = os.getcwd()
            os.makedirs(os.path.join(d, "mem"))
            try:
                os.chdir(d)
                got = dosboxx.memory_dir({dosboxx.MEMORY_DIR_SETTING: "mem"})
                path = dosboxx.memory_path(d, {dosboxx.MEMORY_DIR_SETTING: "mem"})
            finally:
                os.chdir(here)
            want = os.path.join(os.path.realpath(d), "mem")
            self.assertTrue(os.path.isabs(got))
            self.assertEqual(os.path.realpath(got), want)
            self.assertEqual(os.path.realpath(os.path.dirname(path)), want)


class SequelSaveNamesTests(unittest.TestCase):  # (#879)
    def test_only_the_games_own_names(self):
        with tempfile.TemporaryDirectory() as d:
            files = ["CHARSAVE.GFF", "darkrun.gff", "SAVE01.SAV", "save10.sav", "SAVB05.SAV", "SAVC01.SAV",
                     "SAVD10.SAV", "SAVQ10.SAV", "SAVE01-backup.SAV", "SAVE11.SAV", "SAVE00.SAV", "SAVQ1.SAV",
                     "other.SAV", "SAVE01.SAV.42H"]
            for n in files:
                Path(d, n).write_bytes(b"x")
            os.makedirs(os.path.join(d, "SAVE-archive.SAV"))
            os.makedirs(os.path.join(d, "SAVE02.SAV"))  # (a folder with a save's name: still not a file)
            got = sorted(os.path.basename(p) for p in ravager.sheet_files(d))
            self.assertEqual(got, sorted(["CHARSAVE.GFF", "darkrun.gff", "SAVE01.SAV", "save10.sav", "SAVB05.SAV",
                                          "SAVC01.SAV", "SAVD10.SAV", "SAVQ10.SAV"]))
            self.assertEqual(ravager.widen_files(d), [])  # (no folder opened: no "Is a directory")


if __name__ == "__main__":
    unittest.main()
