"""Codex's #955: a Loader attached to a running Dark Sun Recompiled game with DOSBox chosen for the next
start judged the game folder by that next start: with no bundled DOSBOX/DOSBox.exe in it the folder was
refused, so F5 and F9 went by another install found on the drives (F5 wrote over slot 1 while slot 5 was
free) or, with none, did nothing. The running game's folder now needs only DSUN.EXE. A folder with its
DOSBox, Recompiled chosen for the next start and Wake of the Ravager are the controls."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import launch
from test_codex_946 import QuickSaveEngineTests

WANT = [b"SAVQ05.SAV", 4]
_TOUCH = Path.touch


def _no_dosbox(path, *args, **kw):
    """Path.touch, but no bundled DOSBox.exe in the fixture's game folder."""
    if path.name != "DOSBox.exe":
        return _TOUCH(path, *args, **kw)


class RunningFolderTests(unittest.TestCase):
    def keys(self, candidates, sequel, next_native, dosbox):
        with patch.object(launch, "_SEARCHED", {}), \
                patch.object(launch, "candidate_dirs", lambda: iter(candidates)):
            t = QuickSaveEngineTests()
            if dosbox:
                return t.keys(sequel, next_native)
            with patch.object(Path, "touch", _no_dosbox):
                return t.keys(sequel, next_native)

    def test_folder_without_dosbox(self):
        with tempfile.TemporaryDirectory() as other:  # (another install, no saves of its own)
            (Path(other) / "DOSBOX").mkdir()
            (Path(other) / "DOSBOX/DOSBox.exe").touch()
            (Path(other) / "DSUN.EXE").touch()
            for candidates in ([], [other]):
                for sequel in (False, True):
                    for next_native in (True, False):
                        for dosbox in (True, False):
                            with self.subTest(other=bool(candidates), sequel=sequel, next_native=next_native,
                                              dosbox=dosbox):
                                self.assertEqual(self.keys(candidates, sequel, next_native, dosbox), WANT)

    def test_not_running_unchanged(self):
        """Not running as Recompiled, a folder with no DOSBox and DOSBox the next engine is still refused."""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "DSUN.EXE").touch()
            with patch.object(launch, "load_settings", lambda *a, **k: {"recompiled": False}):
                self.assertFalse(launch.is_game_dir(tmp))
                self.assertTrue(launch.is_game_dir(tmp, recompiled_running=True))
            self.assertFalse(launch.is_game_dir(os.path.join(tmp, "nowhere"), recompiled_running=True))


if __name__ == "__main__":
    unittest.main()
