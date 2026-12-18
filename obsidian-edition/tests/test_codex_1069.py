"""Codex #1069: the item icon writer finds the game's files whatever their case (a lower-case copy
on Linux), as the Loader does, and still names a file that isn't there."""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import docicons


def fake_read(data):
    return {("PAL ", 1): data, ("PAL ", 1000): data}


class LowerCaseGameFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir, self.out = self.tmp.name, os.path.join(self.tmp.name, "out")
        patches = (mock.patch.object(docicons.gff, "read_gff", side_effect=fake_read),
                   mock.patch.object(docicons.art, "palette_colours", return_value=[(0, 0, 0)] * 256))
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def touch(self, name):
        with open(os.path.join(self.dir, name), "wb") as f:
            f.write(b"x")

    def test_shattered_lands_palette_lower_case(self):
        self.touch("gpldata.gff")
        self.touch("segobjex.gff")
        missing = docicons.write(self.dir, os.path.join(self.dir, "segobjex.gff"), self.out)
        self.assertEqual(sorted(missing), sorted(docicons.ICONS))  # (read: no pictures in the fake)

    def test_ravager_files_lower_case(self):
        self.touch("objex.gff")
        self.touch("resource.gff")
        missing = docicons.write_ravager(self.dir, self.out)
        self.assertEqual(sorted(missing), sorted(docicons.RAV_ICONS))

    def test_a_file_not_there_is_named(self):
        self.touch("objex.gff")
        with self.assertRaisesRegex(FileNotFoundError, "RESOURCE.GFF"):
            docicons.write_ravager(self.dir, self.out)


if __name__ == "__main__":
    unittest.main()
