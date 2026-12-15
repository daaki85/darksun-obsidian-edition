"""Codex's #889: ravfigures' pack stops, the archive left as it was, when the import folder isn't there,
one of its files can't be read, or nothing was imported; a real import is still packed."""

import os
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import ravfigures, ravtransfer as rt  # noqa: E402


class PackGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        d = self.tmp.name
        self.stock, self.imported = os.path.join(d, "stock"), os.path.join(d, "imported")
        os.makedirs(self.stock)
        os.makedirs(self.imported)
        Path(self.stock, "RESOURCE.GFF").write_bytes(rt._gff_file({("BMP ", 7): b"old"}))
        self.dest = os.path.join(d, "figures.zip")
        Path(self.dest).write_bytes(b"the archive before")

    def kept(self):
        self.assertEqual(Path(self.dest).read_bytes(), b"the archive before")

    def test_missing_folder(self):
        with self.assertRaises(ravfigures.FigureError):
            ravfigures.pack(os.path.join(self.tmp.name, "missing"), self.stock, self.dest)
        self.kept()

    def test_nothing_imported(self):
        with self.assertRaises(ravfigures.FigureError):
            ravfigures.pack(self.imported, self.stock, self.dest)  # (an empty folder)
        Path(self.imported, "RESOURCE.GFF").write_bytes(rt._gff_file({("BMP ", 7): b"old"}))
        with self.assertRaises(ravfigures.FigureError):
            ravfigures.pack(self.imported, self.stock, self.dest)  # (a file, unchanged)
        self.kept()

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "needs file modes")
    def test_unreadable_file(self):
        path = Path(self.imported, "RESOURCE.GFF")
        path.write_bytes(rt._gff_file({("BMP ", 7): b"new"}))
        path.chmod(0)
        self.addCleanup(path.chmod, 0o644)
        with self.assertRaises(ravfigures.FigureError):
            ravfigures.pack(self.imported, self.stock, self.dest)
        self.kept()

    def test_unreadable_folder_entry(self):
        os.makedirs(os.path.join(self.imported, "RESOURCE.GFF"))  # (there, but no file: an error, not skipped)
        with self.assertRaises(ravfigures.FigureError):
            ravfigures.pack(self.imported, self.stock, self.dest)
        self.kept()

    def test_moves_alone_are_refused(self):
        """An object moved to another stock picture with no OBJEX.GFF picture changed: object_chunks would
        apply nothing, so nothing is packed (Codex's review of #890); with a changed picture it is packed."""
        record = bytearray(ravfigures.PICTURE + 4)
        struct.pack_into("<H", record, ravfigures.PICTURE, 2452)
        stock = {("OJFF", 83): bytes(record), ("BMP ", 2452): b"a" * 16, ("BMP ", 1): b"b" * 16}
        Path(self.stock, "OBJEX.GFF").write_bytes(rt._gff_file(stock))
        moved = bytearray(record)
        struct.pack_into("<H", moved, ravfigures.PICTURE, 1)
        Path(self.imported, "OBJEX.GFF").write_bytes(rt._gff_file(stock | {("OJFF", 83): bytes(moved)}))
        with self.assertRaises(ravfigures.FigureError):
            ravfigures.pack(self.imported, self.stock, self.dest)
        self.kept()
        Path(self.imported, "OBJEX.GFF").write_bytes(rt._gff_file(stock | {("OJFF", 83): bytes(moved),
                                                                           ("BMP ", 1): b"c" * 16}))
        counts = ravfigures.pack(self.imported, self.stock, self.dest)
        self.assertEqual(counts, {"OBJEX.GFF": 1, "objects": 1})
        data = ravfigures.load(self.dest)
        out = ravfigures.object_chunks(stock, data)
        self.assertEqual(struct.unpack_from("<H", out[("OJFF", 83)], ravfigures.PICTURE)[0], 1)

    def test_a_change_is_packed(self):
        Path(self.imported, "RESOURCE.GFF").write_bytes(rt._gff_file({("BMP ", 7): b"new"}))
        counts = ravfigures.pack(self.imported, self.stock, self.dest)
        self.assertEqual(counts, {"RESOURCE.GFF": 1, "objects": 0})
        with zipfile.ZipFile(self.dest) as z:
            self.assertIn(ravfigures.MANIFEST, z.namelist())


if __name__ == "__main__":
    unittest.main()
