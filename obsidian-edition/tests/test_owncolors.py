"""The colors Dark Sun Recompiled gives the figures Wake of the Ravager has from Shattered Lands (dsloader/owncolors.py)."""

import struct
import zlib

import pytest

from dsloader import owncolors, sprites
from dsloader.owncolors import Own
from dsloader.ravdress import Colours

ROWS = [[None, Own(7, 40), 9], [Own(8, 41), None]]
FRAME = struct.pack("<I", zlib.crc32(b"\3\0\2\0" + bytes((0, 7, 9, 8, 0, 0)))) + b"\3\0\2\0"


@pytest.fixture(autouse=True)
def kept():
    with owncolors.kept():
        yield


def written(folder, palette=((1, 2, 3),) * 256, stable=((5, (9, 9, 9)), (40, (4, 5, 6)))):
    owncolors.write(str(folder), palette, stable)
    return (folder / owncolors.FILE).read_bytes()


def test_a_frame_is_written_as_the_program_reads_it(tmp_path):
    sprites.encode_frames([ROWS, [[1, 2]]])
    data = written(tmp_path)
    assert data[:8] == b"OWNCOL1\0" and data[8:11] == b"\1\2\3" and data[776 + 160:776 + 164] == bytes((1, 4, 5, 6)) and not any(data[776:776 + 160])
    assert data[owncolors.HEAD:] == FRAME + bytes((0, 40, 0, 41, 0, 0))
    assert owncolors.there(str(tmp_path))


def test_a_figure_dressed_anew_is_added_once(tmp_path):
    written(tmp_path)
    added = owncolors.Added(str(tmp_path))
    owncolors.note(ROWS)
    added.add()
    added.add()
    owncolors.Added(str(tmp_path)).add()
    path = tmp_path / owncolors.FILE
    assert path.stat().st_size == owncolors.HEAD + 14
    # (a record cut short by a crash makes way for the next)
    path.write_bytes(path.read_bytes()[:-3])
    owncolors.Added(str(tmp_path)).add()
    assert path.stat().st_size == owncolors.HEAD + 14


def test_no_file_and_nobody_keeping_do_no_harm(tmp_path):
    owncolors.note(ROWS)
    owncolors.Added(str(tmp_path)).add()
    assert not list(tmp_path.iterdir()) and not owncolors.there(str(tmp_path))
    with owncolors.kept():
        assert len(written(tmp_path)) == owncolors.HEAD


def test_frames_of_an_earlier_start_are_known_again(tmp_path):
    owncolors.note(ROWS)
    written(tmp_path)
    with owncolors.kept():
        owncolors.Added(str(tmp_path)).add()
        assert owncolors.restored([[None, 7, 9], [8, None, None]])[1][0].own == 41


def test_decoded_frames_get_their_colors_back():
    owncolors.note(ROWS)
    plain = [[None, 7, 9], [8, None, None]]
    assert [[getattr(p, "own", 0) for p in row] for row in owncolors.restored(plain)] == [[0, 40, 0], [41, 0, 0]]
    assert owncolors.restored([[7]]) == [[7]]


def test_only_the_party_s_colors_are_kept():
    palette = [(i, i, i) for i in range(256)]
    stable = [(n, (n, n, n)) for n in range(100, 256)]
    assert Colours(palette, stable, cloth=True)(120).own == 120 and type(Colours(palette, stable)(120)) is int
    # (a color the game cycles goes on shimmering)
    assert not isinstance(Colours(palette, stable, cloth=True)(242), Own)
