"""Codex's #967: the Ravager portrait import took a folder's pictures by a case-sensitive *.png glob, so on Linux
13.PNG and 14.Png were left out unsaid (a zip's were taken). Now any case of .png is taken from a folder too."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import ravportraits as rp  # noqa: E402


class ImportCaseTests(unittest.TestCase):
    def test_folder_and_zip_take_every_case(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("PIL not installed")
        names = {12: "12.png", 13: "13.PNG", 14: "14.Png"}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, "faces")
            folder.mkdir()
            want = {}
            for port, name in names.items():
                face = [[(x * port + y) % 256 for x in range(32)] for y in range(32)]
                image = Image.new("P", (32, 32))
                image.putpalette([c for i in range(256) for c in (i, 255 - i, i // 2)])
                image.putdata([p for row in face for p in row])
                image.save(folder / name, format="PNG")
                want[port] = face
            (folder / "notes.txt").write_text("not a face")
            (folder / "15.png.bak").write_text("not a face")
            source = Path(tmp, "faces.zip")
            with ZipFile(source, "w") as z:
                for name in names.values():
                    z.write(folder / name, name)
            for pictures in (folder, source):
                with self.subTest(source=pictures.name):
                    bundle = Path(tmp, "bundle.zip")
                    ZipFile(bundle, "w").close()
                    with patch.object(rp, "ARCHIVE", bundle):
                        self.assertEqual(rp.import_faces(str(pictures)), 3)
                        self.assertEqual(rp.painted_faces(), want)


if __name__ == "__main__":
    unittest.main()
