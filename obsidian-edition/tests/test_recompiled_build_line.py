"""The Loader's status line while Dark Sun Recompiled builds the game on its first start
(gamereports.recompiled_build_line): read from the builder's build/<tag>/progress.json, in place of the
"can't find DOSBox guest RAM" line that looked like a fault all through a build (Daaki 2026-12-15)."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import freeze, gamereports


class BuildLineTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="buildline-")
        self.program = os.path.join(self.root, "dsun.exe")
        open(self.program, "w").close()

    def progress(self, tag, **info):
        d = os.path.join(self.root, "build", tag)
        os.makedirs(d, exist_ok=True)
        base = {"tag": tag, "game": "Shattered Lands (Obsidian Edition)", "state": "running", "percent": 62,
                "step": 7, "steps": 8, "step_name": "compiling", "detail": "56 of 65 files done, 9 compiling",
                "elapsed": 252, "left": 160, "pid": 1, "updated": 1000.0}
        base.update(info)
        with open(os.path.join(d, "progress.json"), "w") as f:
            json.dump(base, f)

    def test_running(self):
        self.progress("ds1o")
        line = gamereports.recompiled_build_line(self.program, 990.0, now=1005.0)
        self.assertEqual(line, "Building Shattered Lands (Obsidian Edition) for Dark Sun Recompiled (first start "
                               "only): 62%, step 7 of 8 (compiling), 56 of 65 files done, 9 compiling, 4:12 so far, "
                               "about 3 min left.")

    def test_a_data_folder(self):
        """Started by RecompLauncher (or with --data) the program builds and logs in that folder, not beside itself."""
        self.progress("ds1o")
        with open(os.path.join(self.root, gamereports.RECOMPILED_LOG), "w") as f:
            f.write("its last line\n")
        program = os.path.join(tempfile.mkdtemp(prefix="buildline-"), "dsun.exe")
        self.assertIsNone(gamereports.recompiled_build_line(program, 990.0, now=1005.0))
        with mock.patch.dict(os.environ, {"RECOMPLAUNCHER_DATA": self.root + os.sep}):
            self.assertIn("62%, step 7 of 8", gamereports.recompiled_build_line(program, 990.0, now=1005.0))
            self.assertEqual(gamereports.recompiled_log_tail(program, 0.0), "its last line")
            with mock.patch("dsloader.freeze._program", return_value=program), \
                    mock.patch("dsloader.freeze.bundle_files") as files:
                freeze.loader_bundle({"game_dir": self.root}, False, True)
        self.assertIn(os.path.join(self.root, gamereports.RECOMPILED_LOG), files.call_args[0][3])

    def test_no_estimate_yet(self):
        self.progress("ds1o", left=None, percent=3, step=1, step_name="reading the game's program", detail="",
                      elapsed=4)
        self.assertTrue(gamereports.recompiled_build_line(self.program, 990.0, now=1001.0).endswith(
            "3%, step 1 of 8 (reading the game's program), 0:04 so far."))

    def test_none_without_a_build(self):
        self.assertIsNone(gamereports.recompiled_build_line(self.program, 990.0, now=1001.0))
        self.assertIsNone(gamereports.recompiled_build_line(None))

    def test_stale_running_is_not_a_build(self):
        self.progress("ds1o")                               # (a builder closed mid-way: "running" left)
        self.assertIsNone(gamereports.recompiled_build_line(self.program, 0.0, now=1000.0 + 60))

    def test_older_than_this_start_is_ignored(self):
        self.progress("ds1o")
        self.assertIsNone(gamereports.recompiled_build_line(self.program, 2000.0, now=1005.0))

    def test_newest_build_wins(self):
        self.progress("ds1o", updated=900.0)
        self.progress("ds2o", game="Wake of the Ravager (Obsidian Edition)", updated=1000.0)
        self.assertIn("Building Wake of the Ravager", gamereports.recompiled_build_line(self.program, 0.0, now=1001.0))

    def test_done_and_failed(self):
        self.progress("ds1o", state="done", percent=100)
        self.assertIn("has built Shattered Lands", gamereports.recompiled_build_line(self.program, 0.0, now=1010.0))
        self.assertIsNone(gamereports.recompiled_build_line(self.program, 0.0, now=1100.0))
        self.progress("ds1o", state="failed")
        self.assertIn("stopped: its window says why", gamereports.recompiled_build_line(self.program, 0.0, now=1100.0))

    def test_a_folder_name_with_brackets_is_no_pattern(self):
        """Codex on #871: "Dark Sun [GOG]" read as a character class missed its own build and took a
        sibling folder's ("Dark Sun G")."""
        parent = self.root
        self.root = os.path.join(parent, "Dark Sun [GOG]")
        os.makedirs(self.root)
        self.program = os.path.join(self.root, "dsun.exe")
        open(self.program, "w").close()
        self.progress("ds1o")
        sibling = os.path.join(parent, "Dark Sun G", "build", "ds2o")
        os.makedirs(sibling)
        with open(os.path.join(sibling, "progress.json"), "w") as f:
            json.dump({"game": "Wake of the Ravager (Obsidian Edition)", "state": "running", "updated": 1004.0}, f)
        line = gamereports.recompiled_build_line(self.program, 990.0, now=1005.0)
        self.assertIn("Building Shattered Lands (Obsidian Edition)", line)

    def test_half_written_file_is_skipped(self):
        d = os.path.join(self.root, "build", "ds1")
        os.makedirs(d)
        with open(os.path.join(d, "progress.json"), "w") as f:
            f.write('{"tag": "ds1", "sta')
        self.assertIsNone(gamereports.recompiled_build_line(self.program, 0.0, now=1000.0))


if __name__ == "__main__":
    unittest.main()
