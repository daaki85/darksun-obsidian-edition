"""Any picture in more colors than the palette's (dsloader/colors.py)."""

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
from dsloader import colors, owncolors

GAMES = os.environ.get("DSUN_SL", "/tmp/playtest/inst"), os.environ.get("DSUN_WOTR", "/tmp/playtest/rav")
AREAS = tuple((n, 255 - n, n // 2) for n in range(256))
SCENE = tuple((n, n, 255 - n) for n in range(256))
PALETTES = colors.Colors(["", "5.0"], [AREAS, SCENE], [frozenset(range(32, 256)), frozenset(range(1, 256))],
                         colors._runs(AREAS, [], False))
WET = [[40, 2, 0], [None, 41, 5]]  # (2 and 5 are of a run of five)
CLEAR = (0, 0, 0, 0)


def game():
    out = colors.Game.__new__(colors.Game)
    out.sequel, out.colors = False, PALETTES
    return out


class Changes(unittest.TestCase):
    """What our painting changes, laid on the player's colors again."""

    def pictures(self, frame, by):
        """FRAME as the game shows it at each step, with BY added to the red of its first two dots."""
        its = game()
        width = max(map(len, frame.rows))
        return [[(*(c + (by if k == 0 and y == 0 else 0) for k, c in enumerate(its.shown(p, frame.palette, step))), 255) if p else CLEAR
                 for y, row in enumerate(frame.rows) for p in (*row, *[0] * (width - len(row)))] for step in range(its.steps(frame))]

    def test_only_the_change_is_shipped(self):
        frame = colors.Frame(WET, 0)
        change = colors.changes(game(), frame, self.pictures(frame, 0))
        assert change == b""  # (a picture not painted holds nothing of the game's)
        change = colors.changes(game(), frame, self.pictures(frame, 7))
        size = 6
        assert len(change) == 8 + 5 * 3 * size
        reds = change[8:8 + size]
        assert reds[0] == 40 ^ 47 and reds[1] == 2 ^ 9 and not any(reds[2:]) and not any(change[8 + size:8 + 3 * size])

    def test_it_comes_back_as_painted_with_a_color_for_each_step(self):
        frame = colors.Frame(WET, 0)
        rows = colors.painted(game(), frame, colors.changes(game(), frame, self.pictures(frame, 7)))
        assert [[int(p or 0) for p in row] for row in rows] == [[40, 2, 0], [0, 41, 5]]
        still, moving = rows[0][:2]
        assert still.rgb == (47, 215, 20) and not still.steps
        assert moving.steps == tuple((n + 7, 255 - n, n // 2) for n in (2, 3, 4, 5, 1))
        assert not isinstance(rows[1][1], colors.Paint)

    def test_a_scenes_frame_has_the_scenes_colors_and_no_steps(self):
        frame = colors.Frame(WET, 1)
        rows = colors.painted(game(), frame, colors.changes(game(), frame, self.pictures(frame, 1)))
        assert rows[0][1].rgb == (3, 2, 253) and not rows[0][1].steps

    def test_a_change_made_for_another_picture_is_not_laid_on_this_one(self):
        frame = colors.Frame(WET, 0)
        change = colors.changes(game(), frame, self.pictures(frame, 7))
        assert colors.painted(game(), colors.Frame([[40, 2, 0], [None, 41, 6]], 0), change) is None


class File(unittest.TestCase):
    """The file as the program reads it (runtime/paints.c)."""

    def test_a_record(self):
        steps = [(9, 9, 9), (0, 0, 0), (7, 7, 7), (6, 6, 6), (5, 5, 5)]
        rows = [[colors.Paint(40, (1, 2, 3)), colors.Paint(2, steps[0], steps), 0], [None, 41, 5]]
        its = colors.record(rows, False)
        numbers = bytes((40, 2, 0, 0, 41, 5))
        crc = zlib.crc32(struct.pack("<HH", 3, 2) + numbers)
        assert its[:16] == struct.pack("<IHHBBHI", crc, 3, 2, 0, 0, 1, 4)
        assert its[16:28] == bytes((1, 2, 3, 9, 9, 9, 0, 0, 0, 0, 0, 0))  # (a color for each dot with a number; all 0: it stays the game's)
        assert its[28:32] == struct.pack("<HBB", 1, 0, 0)
        assert its[32:] == bytes((9, 9, 9, 1, 1, 1, 7, 7, 7, 6, 6, 6, 5, 5, 5))  # (black is all but black)

    def test_no_record_the_program_would_stop_at(self):
        assert colors.record(WET, False) == b""
        assert colors.record([[colors.Paint(40, (1, 2, 3))] * 321], False) == b""

    def test_the_start(self):
        data = colors.start(PALETTES)
        runs = colors.RUNS[False]
        assert data[:12] == b"COLORS1\0" + bytes((2, len(runs), 0, 0))
        assert len(data) == 12 + 2 * 1024 + sum(4 + 3 * len(run) for run in runs)
        assert data[12 + 4 * 5:16 + 4 * 5] == bytes(4) and data[12 + 4 * 40:16 + 4 * 40] == bytes((1, 40, 215, 20))
        assert data[12 + 2048:12 + 2048 + 7] == bytes((0, 1, 5, 0, 1, 254, 0))

    def test_an_areas_other_colors_of_a_run_are_turned_to_the_same_step(self):
        other = list(AREAS)
        other[1:6] = [(n + 1, 255 - n, 1) for n in (3, 4, 5, 1, 2)]
        runs = colors._runs(AREAS, [AREAS, other], False)
        assert len(runs) == len(colors.RUNS[False]) + 1 and runs[-1] == (1, [(n + 1, 255 - n, 1) for n in (1, 2, 3, 4, 5)])

    def test_a_scenes_script(self):
        def color(number, r, g, b):
            return bytes((6, 0x14, r, number, b, g))
        show = bytes((2, 0x15))
        one, two = colors.scene_palettes(color(3, 63, 0, 0) + show + bytes((4, 9, 1, 1)) + color(4, 0, 63, 0) + show + bytes(2))
        assert one[3] == two[3] and one[3][0] > 250 and not any(one[4]) and two[4][1] > 250

    def test_a_faded_palette_is_the_same_one(self):
        half = tuple(tuple(c // 2 for c in color) for color in AREAS)
        other = tuple((n * 37 % 256, n * 91 % 256, n * 53 % 256) for n in range(256))
        assert set(colors._apart([half, AREAS, other, ((0, 0, 0),) * 256])) == {AREAS, other}


class Films(unittest.TestCase):
    def test_every_kind_of_piece(self):
        def chunk(kind, body):
            return struct.pack("<IH", 6 + len(body), kind) + body

        def frame(*chunks):
            body = b"".join(chunks)
            return struct.pack("<IHH", 16 + len(body), 0xF1FA, len(chunks)).ljust(16, b"\0") + body
        runs = b"".join(b"\1" + bytes((127, 1)) + bytes((127, 1)) + bytes((66, 1)) for _ in range(199)) + b"\1" + bytes((254, 8, 9)) + \
            bytes((127, 1)) * 2 + bytes((64, 1))
        lines = struct.pack("<HH", 1, 1) + bytes((2, 3, 2, 5, 6, 1, 254, 7))  # (line 1: skip 3, two as they are; skip 1, 7 twice)
        data = bytes(128) + frame(chunk(11, struct.pack("<H", 1) + bytes((2, 1, 63, 0, 0))), chunk(15, runs)) + frame(chunk(12, lines)) + \
            frame(chunk(13, b"")) + frame(chunk(16, bytes(range(250)) * 256))
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder) / "1.FLI").write_bytes(data)
            (one, palette), (two, _), (black, _), (whole, last) = colors.film(folder, "1.FLI")
        assert palette[2][0] > 250 and palette == last and not any(palette[3])
        assert one[:63680] == b"\1" * 63680 and one[63680:63683] == b"\x08\x09\1"
        assert two[320:330] == bytes((1, 1, 1, 5, 6, 1, 7, 7, 1, 1)) and two[:320] == one[:320]
        assert not any(black) and whole == bytes(range(250)) * 256


class WhileTheGameRuns(unittest.TestCase):
    def test_a_figure_dressed_anew_is_added_once_and_known_again(self):
        self.addCleanup(setattr, colors, "_frames", None)
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / colors.FILE
            added = colors.Added(folder, False)
            rows = [[colors.Paint(40, (1, 2, 3)), 9]]
            owncolors.note(rows)
            added.add()  # (no file: nothing is made)
            assert not path.exists()
            path.write_bytes(b"start")
            added.add()
            added.add()
            assert path.read_bytes() == b"start" + colors.record(rows, False)
            its, = owncolors.restored([[40, 9]])
            assert its[0].rgb == (1, 2, 3) and its[1] == 9

    def test_a_dot_moved_in_the_palette_keeps_its_paint(self):
        dot = colors.Paint(40, (1, 2, 3), own=7)
        for moved in (dot + 2, 2 + dot, dot.through(lambda n: 42), colors.Paint(dot + 3, dot.rgb, own=7) - 1):
            assert (int(moved), moved.rgb, moved.own) == (42, (1, 2, 3), 7)


class Written(unittest.TestCase):
    def games(self):
        for sequel, folder in enumerate(GAMES):
            if os.path.isfile(os.path.join(folder, "RESOURCE.GFF")):
                yield bool(sequel), folder
        if not any(os.path.isfile(os.path.join(folder, "RESOURCE.GFF")) for folder in GAMES):
            self.skipTest("needs a game's folder (DSUN_SL, DSUN_WOTR)")

    def test_without_the_games_files_an_old_file_goes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / colors.FILE
            path.write_bytes(b"old")
            assert not colors.write(folder, os.path.join(folder, "nowhere"), False) and not path.exists()

    def test_with_nothing_painted_the_file_has_no_picture(self):
        for sequel, its in self.games():
            with tempfile.TemporaryDirectory() as folder, mock.patch.object(colors, "ARCHIVE", pathlib.Path(folder) / "none.zip"):
                assert colors.write(folder, its, sequel)
                data = (pathlib.Path(folder) / (colors.SEQUEL if sequel else colors.FILE)).read_bytes()
                assert data == colors.start(colors.colors_of(its, sequel, story=False)) and data[8] == 1

    def test_a_painted_picture_goes_in_the_file(self):
        for sequel, its in self.games():
            with tempfile.TemporaryDirectory() as folder:
                archive = pathlib.Path(folder) / "a.zip"
                here = colors.Game(sequel, its, folder)
                (_, number) = next(key for key in colors._read(its, "RESOURCE.GFF") if key[0] == "ICON")
                i, frame = next(iter(here.frames(f"RESOURCE.GFF/ICON/{number}").items()))
                width = max(map(len, frame.rows))
                dots = [(1, 2, 3, 255) if p else CLEAR for row in frame.rows for p in (*row, *[0] * (width - len(row)))]
                with ZipFile(archive, "w") as f:
                    f.writestr(f"{colors.GAMES[sequel]}/RESOURCE.GFF/ICON/{number}/{i}", colors.changes(here, frame, [dots] * here.steps(frame)))
                    f.writestr(f"{colors.GAMES[sequel]}/RESOURCE.GFF/ICON/31999/0", b"a picture this copy of the game has not")
                with mock.patch.object(colors, "ARCHIVE", archive):
                    assert colors.write(folder, its, sequel)
                data = (pathlib.Path(folder) / (colors.SEQUEL if sequel else colors.FILE)).read_bytes()
                more = data[len(colors.start(here.colors)):]
                assert more[8] == 0 and struct.unpack_from("<I", more, 12)[0] == sum(map(bool, dots_of(frame)))
                assert {more[16 + 3 * k:19 + 3 * k] for k in range(struct.unpack_from("<I", more, 12)[0])} == {b"\1\2\3"}


def dots_of(frame):
    return [p for row in frame.rows for p in row]


if __name__ == "__main__":
    unittest.main()
