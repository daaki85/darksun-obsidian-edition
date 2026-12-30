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
PALETTE = [(0, 0, 0), (10, 20, 30), (250, 0, 5), (0, 0, 0)]
ROWS = [[None, 1, 2], [3, None, 1]]
HEAD = struct.pack("<I", zlib.crc32(b"\3\0\2\0" + bytes((0, 1, 2, 3, 0, 1)))) + b"\3\0\2\0"
CHANGE = bytes((0, 0, 0, 5, 5, 5, 10, 0, 0, 0, 0, 0, 0, 0, 0, 246, 236, 226))


class Fake:
    palette = PALETTE

    def __init__(self, rows=ROWS):
        self.shown = rows

    def rows(self, kind, number, classes):
        return self.shown


class Paints(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.archive = self.folder / "a.zip"
        with ZipFile(self.archive, "w") as archive:
            archive.writestr("face/25", HEAD + CHANGE)
        self.enterContext(mock.patch.object(paints, "ARCHIVE", self.archive))

    def test_a_change_is_laid_on_the_players_own_colors(self):
        (which, rows, colors), = paints.painted(Fake())
        assert which == ("face", 25, ()) and rows is ROWS
        # (a dot left black stays the game's; one painted black is all but black, since all 0 leaves a dot as it is)
        assert colors == bytes((0, 0, 0, 15, 25, 35, 4, 0, 5, 0, 0, 0, 0, 0, 0, 1, 1, 1))

    def test_another_picture_there_now_keeps_its_colors(self):
        assert not list(paints.painted(Fake([[None, 1, 1], [3, None, 1]])))

    def test_the_program_reads_what_is_written(self):
        with mock.patch.object(paints, "Home", lambda folder: Fake()):
            assert paints.write(str(self.folder), "game") == 1
        assert (self.folder / paints.FILE).read_bytes().startswith(paints.MAGIC + HEAD + b"\0\0\0\x0f")

    def test_without_the_games_files_an_old_file_goes(self):
        (self.folder / paints.FILE).write_bytes(b"old")
        assert paints.write(str(self.folder), str(self.folder / "nowhere")) == 0 and not (self.folder / paints.FILE).exists()
        assert paints.write(str(self.folder), None) == 0


class Shipped(unittest.TestCase):
    def test_every_picture_is_in_the_archive_and_no_picture_of_the_games(self):
        with ZipFile(paints.ARCHIVE) as archive:
            assert sorted(archive.namelist()) == sorted(paints._entry(*which) for which in paints.PICTURES.values())

    @unittest.skipUnless(os.path.isfile(os.path.join(SL, "GPLDATA.GFF")), "needs the game's folder (DSUN_SL)")
    def test_all_are_known_in_the_game(self):
        assert len(list(paints.painted(paints.Home(SL)))) == len(paints.PICTURES)


if __name__ == "__main__":
    unittest.main()
