"""The windows' pictures painted in more colors than a palette holds (dsloader/paints.py)."""

import os
import pathlib
import struct
import sys
import tempfile
import unittest
import zlib
from unittest import mock
from zipfile import ZipFile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import paints

SL = os.environ.get("DSUN_SL", "/tmp/playtest/inst")
COLORS = [(0, 0, 0), (10, 20, 30), (250, 0, 5), (0, 0, 0)]          # (number 3 isn't steady)
TABLES = tuple(bytes(c[k] for c in COLORS) + bytes(252) for k in range(3))
FRAME = 3, 2, bytes((0, 1, 2, 3, 0, 1))
HEAD = struct.pack("<I", zlib.crc32(b"\3\0\2\0" + FRAME[2])) + b"\3\0\2\0"
COUNTS = [181, 178, 305]  # (faces, the sequel's faces, the inventory's paintings)
CLEAR = (0, 0, 0, 0)
DOTS = [CLEAR, (15, 25, 35, 255), (4, 0, 5, 255), CLEAR, CLEAR, (0, 0, 0, 255)]


class Paints(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.archive = self.folder / "a.zip"
        self.record = paints._pack(FRAME, TABLES, DOTS)
        with ZipFile(self.archive, "w") as archive:
            archive.writestr("faces", self.record * 2)
        self.enterContext(mock.patch.object(paints, "ARCHIVE", self.archive))

    def test_only_the_change_is_shipped(self):
        assert self.record[:8] == HEAD
        # (all reds, all greens, all blues; a dot left alone has no change, so nothing of the player's game is in it)
        assert self.record[8:] == bytes((0, 5, 254, 0, 0, 11, 0, 13, 0, 0, 0, 21, 0, 61, 0, 0, 0, 31))

    def test_a_change_is_laid_on_the_players_own_colors(self):
        (number, colors), = paints.painted("faces", {25: FRAME}, TABLES)
        # (one painted black is all but black, since all 0 leaves a dot as it is)
        assert number == 25 and colors == bytes((0, 0, 0, 15, 25, 35, 4, 0, 5, 0, 0, 0, 0, 0, 0, 1, 1, 1))

    def test_another_picture_there_now_keeps_its_colors(self):
        assert not list(paints.painted("faces", {25: (3, 2, bytes((0, 1, 1, 3, 0, 1)))}, TABLES))

    def test_a_number_that_shimmers_or_changes_by_area_is_not_steady(self):
        base = bytes(3) + bytes((1, 2, 3)) * 3 + bytes(756)
        other = base[:6] + b"\7" + base[7:]
        reds = paints._steady(base, [base, other], {3})[0]
        assert reds[1] and not (reds[0] or reds[2] or reds[3])

    def test_without_the_games_files_an_old_file_goes(self):
        (self.folder / paints.FILE).write_bytes(b"old")
        assert paints.write(str(self.folder), str(self.folder / "nowhere")) == 0 and not (self.folder / paints.FILE).exists()
        assert paints.write(str(self.folder), None) == 0


class Shipped(unittest.TestCase):
    def test_the_archive_is_whole(self):
        with ZipFile(paints.ARCHIVE) as archive:
            assert sorted(archive.namelist()) == sorted(paints.GROUPS)
        assert [len(paints._changes(group)) for group in paints.GROUPS] == COUNTS

    @unittest.skipUnless(os.path.isfile(os.path.join(SL, "GPLDATA.GFF")), "needs the game's folder (DSUN_SL)")
    def test_every_painting_of_the_inventory_is_known(self):
        with tempfile.TemporaryDirectory() as folder:
            assert paints.write(folder, SL) >= COUNTS[2]
            data = (pathlib.Path(folder) / paints.FILE).read_bytes()
            assert data.startswith(paints.MAGIC)
            frames = paints.figures(paints._read(SL, "RESOURCE.GFF"))
            assert all(paints.head(frame) in data for frame in frames.values())


if __name__ == "__main__":
    unittest.main()
