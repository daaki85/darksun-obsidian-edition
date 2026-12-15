"""Codex's #881: Wake of the Ravager's CD sheet for DOSBox-X keeps a folder's own bytes on Linux and macOS
(UTF-8 there), so an install under José or 東京 still has its CD; the sheet's other bytes are kept as they were."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import ravager  # noqa: E402


@unittest.skipIf(os.name == "nt", "Windows writes the sheet's paths as before")
class CdSheetNamesTests(unittest.TestCase):
    def test_folder_names_kept(self):
        for folder in ("Plain", "José", "Łukasz", "東京"):
            with self.subTest(folder=folder), tempfile.TemporaryDirectory() as d:
                try:
                    game = os.path.join(d, folder)
                    os.makedirs(os.path.join(game, "MUSIC"))
                except (OSError, UnicodeEncodeError):
                    self.skipTest("the file system can't hold the name")
                Path(game, "MUSIC", "Track02.ogg").write_bytes(b"")
                Path(game, "game.ins").write_bytes(b'FILE "music\\Track02.ogg" MP3\r\n  TRACK 02 AUDIO \xe9\r\n')
                out = os.path.join(d, "ravager-cd.cue")
                self.assertEqual(ravager.cd_sheet(game, out), out)
                lines = Path(out).read_bytes().split(b"\r\n")
                want = os.fsencode(os.path.abspath(os.path.join(game, "MUSIC", "Track02.ogg")))
                self.assertEqual(lines[0], b'FILE "' + want + b'" MP3')
                self.assertTrue(os.path.isfile(os.fsdecode(lines[0].split(b'"')[1])))
                self.assertEqual(lines[1], b"  TRACK 02 AUDIO \xe9")  # (the sheet's own bytes as they were)


if __name__ == "__main__":
    unittest.main()
