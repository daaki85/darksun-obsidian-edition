"""Codex's issue #1011: gff.CopyIndex.write (the class outfits' pictures written in place: sprites.Dresser in
Shattered Lands' SEGOBJEX copy, ravdress.RavDresser in the sequel's OBJEX2.GFF) wrote at the places it had read
even when another copy, laid out differently, had been put at the path since (the Loader preparing one during an
outfit update): other pictures were overwritten and the update reported done. Now the file opened must be the one
the places came from; else nothing is written and the next refresh reads the new copy. CopyIndex is the one
writer for both games' dressers."""
import os
import tempfile
import unittest
from unittest import mock

from dsloader import gff
from test_icons import ranged_gff


def copy(sizes, room):
    """A copy with BMP chunks 1..n of SIZES, each followed by ROOM spare bytes (as new_room leaves)."""
    return ranged_gff({"BMP ": {n: bytes([n]) * size + b"\0" * room for n, size in enumerate(sizes, 1)}})


class ReplacedCopyTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = os.path.join(d.name, "OBJEX2.GFF")
        gff.write_atomic(self.path, copy((40, 40, 40), 30))
        self.index = gff.CopyIndex(self.path)
        self.assertTrue(self.index.refresh()[0])

    def test_a_copy_put_in_place_before_the_write_is_left_alone(self):
        new = copy((10, 10, 10, 10), 5)  # (another layout: picture 1's old place is inside 2's and 3's now)
        gff.write_atomic(self.path, new)
        self.assertFalse(self.index.write({("BMP ", 1): b"\xee" * 60}))
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), new)  # (untouched)
        ok, data = self.index.refresh()  # (read again: its own places)
        self.assertTrue(ok)
        self.assertEqual(data, new)

    def test_a_copy_put_in_place_during_the_write_is_not_taken_for_the_written(self):
        new = copy((10, 10, 10, 10), 5)
        real_fstat = os.fstat

        def swapped(fd):  # (the new copy renamed into place while the old one is open for writing)
            st = real_fstat(fd)
            if not swapped.done:
                swapped.done = True
            else:
                gff.write_atomic(self.path, new)
            return st
        swapped.done = False
        with mock.patch("os.fstat", swapped):
            self.assertFalse(self.index.write({("BMP ", 1): b"\xee" * 60}))
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), new)
        ok, data = self.index.refresh()
        self.assertEqual(data, new)  # (not skipped as already read)

    def test_the_same_copy_is_still_written(self):
        self.assertTrue(self.index.write({("BMP ", 2): b"\xee" * 60}))
        with open(self.path, "rb") as f:
            self.assertEqual(gff.read_gff(f.read())[("BMP ", 2)], b"\xee" * 60)
        self.assertEqual(self.index.refresh(), (True, None))  # (its own write: not read again)
        self.assertTrue(self.index.write({("BMP ", 3): b"\xdd" * 50}))


if __name__ == "__main__":
    unittest.main()
