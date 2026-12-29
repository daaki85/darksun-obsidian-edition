"""The colors Dark Sun Recompiled gives the figures Wake of the Ravager has from Shattered Lands (dsloader/owncolors.py)."""

import os
import pathlib
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import icons, owncolors, sprites
from dsloader.owncolors import Own
from dsloader.ravdress import Colours

ROWS = [[None, Own(7, 40), 9], [Own(8, 41), None]]
FRAME = struct.pack("<I", zlib.crc32(b"\3\0\2\0" + bytes((0, 7, 9, 8, 0, 0)))) + b"\3\0\2\0"


def written(folder, palette=((1, 2, 3),) * 256, stable=((5, (9, 9, 9)), (40, (4, 5, 6)))):
    owncolors.write(str(folder), palette, stable)
    return (folder / owncolors.FILE).read_bytes()


class OwnColors(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(owncolors.kept())

    def test_a_frame_is_written_as_the_program_reads_it(self):
        sprites.encode_frames([ROWS, [[1, 2]]])
        data = written(self.folder)
        assert data[:8] == b"OWNCOL1\0" and data[8:11] == b"\1\2\3" and data[776 + 160:776 + 164] == bytes((1, 4, 5, 6)) and not any(data[776:776 + 160])
        assert data[owncolors.HEAD:] == FRAME + bytes((0, 40, 0, 41, 0, 0))
        assert owncolors.there(str(self.folder))

    def test_a_figure_dressed_anew_is_added_once(self):
        written(self.folder)
        added = owncolors.Added(str(self.folder))
        owncolors.note(ROWS)
        added.add()
        added.add()
        owncolors.Added(str(self.folder)).add()
        path = self.folder / owncolors.FILE
        assert path.stat().st_size == owncolors.HEAD + 14
        # (a record cut short by a crash makes way for the next)
        path.write_bytes(path.read_bytes()[:-3])
        owncolors.Added(str(self.folder)).add()
        assert path.stat().st_size == owncolors.HEAD + 14

    def test_no_file_and_nobody_keeping_do_no_harm(self):
        owncolors.note(ROWS)
        owncolors.Added(str(self.folder)).add()
        assert not list(self.folder.iterdir()) and not owncolors.there(str(self.folder))
        with owncolors.kept():
            assert len(written(self.folder)) == owncolors.HEAD

    def test_frames_of_an_earlier_start_are_known_again(self):
        owncolors.note(ROWS)
        written(self.folder)
        with owncolors.kept():
            owncolors.Added(str(self.folder)).add()
            assert owncolors.restored([[None, 7, 9], [8, None, None]])[1][0].own == 41

    def test_decoded_frames_get_their_colors_back(self):
        owncolors.note(ROWS)
        plain = [[None, 7, 9], [8, None, None]]
        assert [[getattr(p, "own", 0) for p in row] for row in owncolors.restored(plain)] == [[0, 40, 0], [41, 0, 0]]
        assert owncolors.restored([[7]]) == [[7]]

    def test_a_redrawn_picture_is_paired_with_shattered_lands_own(self):
        # (7 is a color the sequel cycles: it goes on shimmering)
        owncolors.paired(icons.encode([[50, 0, 7], [51, 52, 0]]), icons.encode([[40, 0, 41], [42, 43, 0]]))
        rows = owncolors.restored([[50, None, 7], [51, 52, None]])
        assert [[getattr(p, "own", 0) for p in row] for row in rows] == [[40, 0, 0], [42, 43, 0]]

    def test_the_windows_have_a_file_of_their_own(self):
        owncolors.write(str(self.folder), ((1, 2, 3),) * 256, (), owncolors.SCREENS)
        assert owncolors.there(str(self.folder), owncolors.SCREENS) and not owncolors.there(str(self.folder))

    def test_shattered_lands_has_a_file_for_our_own_violets(self):
        owncolors.write(str(self.folder), ((255, 85, 255),) * 256, ((5, (9, 9, 9)), (40, (4, 5, 6))), owncolors.HOME)
        data = (self.folder / owncolors.HOME).read_bytes()
        n = owncolors.VIOLETS[0]
        assert data[8 + 3 * n:11 + 3 * n] == bytes(owncolors.OURS[n]) and data[8:11] == b"\xff\x55\xff"
        assert data[776 + 160:776 + 164] == bytes((1, 4, 5, 6)) and not any(data[776:776 + 160])  # (5 shimmers there)
        added = owncolors.Added(str(self.folder), owncolors.HOME)
        owncolors.note([[Own(174, n)]])
        added.add()
        assert (self.folder / owncolors.HOME).read_bytes()[-1] == n and not owncolors.there(str(self.folder))

    def test_one_game_s_figures_stay_out_of_the_other_s_file(self):
        written(self.folder)
        owncolors.write(str(self.folder), ((1, 2, 3),) * 256, (), owncolors.HOME)
        owncolors.Added(str(self.folder))
        owncolors.note(ROWS)
        owncolors.Added(str(self.folder), owncolors.HOME).add()
        assert (self.folder / owncolors.HOME).stat().st_size == owncolors.HEAD

    def test_a_violet_of_shattered_lands_stays_itself_in_the_sequel(self):
        palette = [(i, i, i) for i in range(256)]
        ours = Colours(palette, [(n, (n, n, n)) for n in range(100, 256)], cloth=True)(Own(174, 81))
        assert ours == 174 and ours.own == 81

    def test_only_the_party_s_colors_are_kept(self):
        palette = [(i, i, i) for i in range(256)]
        stable = [(n, (n, n, n)) for n in range(100, 256)]
        assert Colours(palette, stable, cloth=True)(120).own == 120 and type(Colours(palette, stable)(120)) is int
        # (a color the game cycles goes on shimmering)
        assert not isinstance(Colours(palette, stable, cloth=True)(242), Own)


if __name__ == "__main__":
    unittest.main()
