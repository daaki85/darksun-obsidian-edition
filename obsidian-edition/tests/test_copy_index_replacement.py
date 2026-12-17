"""An outfit prepared against an earlier copy must not overwrite a rebuilt copy."""
import tempfile
import unittest
from pathlib import Path

from dsloader import gff
from test_core import build_gff


class CopyReplacementTests(unittest.TestCase):
    def test_rebuild_between_refresh_and_write(self):
        picture = ("BMP ", 25)
        other = ("BMP ", 599)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "objects.gff"
            path.write_bytes(build_gff({picture: b"original", other: b"next"}))
            index = gff.CopyIndex(str(path))
            self.assertTrue(index.refresh()[0])

            # The new layout puts a different picture at the old offset.
            replacement = build_gff({other: b"unrelated", picture: b"plain"})
            gff.write_atomic(str(path), replacement)
            accepted = index.write({picture: b"dress"})
            self.assertEqual(path.read_bytes(), replacement)
            self.assertFalse(accepted)

            self.assertEqual(index.refresh(), (True, replacement))
            self.assertTrue(index.write({picture: b"dress"}))
            self.assertEqual(gff.read_gff(path.read_bytes()), {other: b"unrelated", picture: b"dress"})
