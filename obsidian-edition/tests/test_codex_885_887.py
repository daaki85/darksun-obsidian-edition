"""Codex's #885, #886 and #887 (Wake of the Ravager): a roster place whose character record is cut short is an
error the transfer window shows, not a crash past it; the sequel's gear (and the arrows', glows' and icons') read
Shattered Lands' and the sequel's files whatever case their names have; and the region palettes are found in a
folder whose name has brackets, every case of RGNnnn.GFF, and only that folder's."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import dataitems, gff, ravitems, ravtransfer as rt  # noqa: E402

SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


class CutRosterRecordTests(unittest.TestCase):  # (#885)
    def roster(self, char):
        return {("CACT", 32): b"\x18\x80", ("CHAR", 32): char}

    def test_cut_record_is_a_gff_error(self):
        cre = bytearray(rt.CREATURE)
        cre[rt.CREATURE_NAME:rt.CREATURE_NAME + 3] = b"Lex"
        whole = dataitems.chunk([dataitems.Record(1, 1, 2, 0, 0, bytes(cre))],
                                dataitems.HEADER.pack(dataitems.END, 1, 2, 0, 0, 0))
        self.assertEqual(rt.roster_name(self.roster(whole), 32), b"Lex")
        cut = whole[:-dataitems.HEADER.size]  # (the end record gone)
        with self.assertRaises(rt.GffError) as caught:
            rt.roster_name(self.roster(cut), 32)
        self.assertIn("place 32", str(caught.exception))
        self.assertIsInstance(caught.exception.__cause__, ValueError)
        self.assertIsNone(rt.roster_name({("CACT", 32): b"\0\0", ("CHAR", 32): cut}, 32))  # (a free place: not read)


class RegionPalettesTests(unittest.TestCase):  # (#887)
    def palette_file(self, path, fill):
        Path(path).write_bytes(rt._gff_file({("PAL ", 1): bytes([fill]) * 768}))

    def test_brackets_and_cases(self):
        with tempfile.TemporaryDirectory() as d:
            mine, sibling = os.path.join(d, "Dark Sun [GOG]"), os.path.join(d, "Dark Sun G")
            os.makedirs(mine)
            os.makedirs(sibling)
            self.palette_file(os.path.join(mine, "RGN001.GFF"), 1)
            self.palette_file(os.path.join(mine, "Rgn002.Gff"), 2)
            self.palette_file(os.path.join(sibling, "RGN001.GFF"), 9)
            os.makedirs(os.path.join(mine, "RGN003.GFF"))  # (a folder: not a palette)
            self.assertEqual(ravitems.region_palettes(mine), [bytes([1]) * 768, bytes([2]) * 768])
            self.assertEqual(ravitems.region_palettes(os.path.join(d, "nowhere")), [])


@unittest.skipUnless(SL and WOTR, "needs DSUN_SL and DSUN_WOTR (both games' folders)")
class LowercaseGearFilesTests(unittest.TestCase):  # (#886, #887 with the real files)
    def copy_of(self, src, dest, lower):
        """DEST: SRC's files linked, those named in LOWER under small letters."""
        os.makedirs(dest)
        for name in os.listdir(src):
            target = name.lower() if name.upper() in lower else name
            os.symlink(os.path.join(src, name), os.path.join(dest, target))
        return dest

    def test_gear_alike_whatever_the_case_and_folder_name(self):
        from dsloader import ravarrows, ravgear, ravglow, ravicons
        with open(rt.game_file(WOTR, "OBJEX.GFF"), "rb") as f:
            objects = gff.read_gff(f.read())
        makers = {"gear": ravgear.from_files, "arrows": ravarrows.from_files, "glows": ravglow.from_files,
                  "icons": ravicons.from_files}
        with tempfile.TemporaryDirectory() as d:
            sl = self.copy_of(SL, os.path.join(d, "SL [GOG]"), {"SEGOBJEX.GFF", "GPLDATA.GFF"})
            wotr = self.copy_of(WOTR, os.path.join(d, "Dark Sun [GOG]"), {"RESOURCE.GFF", "ITEMS.BIN"})
            for what, make in makers.items():
                with self.subTest(what):
                    self.assertEqual(make(dict(objects), sl, wotr), make(dict(objects), SL, WOTR))


if __name__ == "__main__":
    unittest.main()
