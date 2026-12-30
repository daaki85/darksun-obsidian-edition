"""The arena's callers move in their box (dsloader/arenabox.py): the old Announcer, and Papan after the war."""
import os
import struct
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import arenabox, art, gff, idle, isles, islesart
from dsloader.files import find_file

SL = os.environ.get("DSUN_SL")


def frames(picture):
    return [art.decode_frame(picture, n)[2] for n in range(idle.frame_count(picture))]


def changed(a, b):
    return {(x, y) for y, row in enumerate(a) for x, dot in enumerate(row) if dot != b[y][x]}


class Rounds(unittest.TestCase):
    def test_every_frame_is_shown_and_the_round_begins_again(self):
        for round_, count in ((arenabox.ROUND, 10), (arenabox.PAPAN_ROUND, 6)):
            self.assertEqual({frame for frame, _ in round_}, set(range(count)))
            self.assertTrue(all(0 < wait <= 99 for _, wait in round_))  # (over 99 the game waits ten times as long)
            steps = idle.steps(arenabox.script(round_, (10, 95)))
            self.assertEqual((steps[-1][0], steps[-1][2]), (0, idle.JUMP))
            self.assertTrue(all(step[2] == 0 and tuple(step[5:7]) == (10, 95) for step in steps[:-1]))


class Faces(unittest.TestCase):
    def test_each_is_as_wide_all_the_way_down_and_turns_by_way_of_the_half_turned_one(self):
        for faces, columns in ((arenabox.FACES, 8), (arenabox.PAPAN_FACES, 10)):
            self.assertEqual(len(faces), 4)
            for face in faces:
                rows = [row.split() for row in face.split("\n")[1:]]
                self.assertEqual([len(row) for row in rows], [columns] * 8)
        for round_ in (arenabox.ROUND, arenabox.PAPAN_ROUND):
            order = [frame for frame, _ in round_]
            for full, half in ((arenabox.LEFT, arenabox.HALF_LEFT), (arenabox.RIGHT, arenabox.HALF_RIGHT)):
                at = order.index(full)
                self.assertEqual((order[at - 1], order[at + 1]), (half, half))


class Papan(unittest.TestCase):
    def setUp(self):
        self.chunks = {}
        islesart.place(self.chunks, "sl", "papan-box", 20001, 20002)
        self.drawn = frames((isles.ROOT / "scenery" / "sl" / "papan-box.chunk").read_bytes())[0]
        self.frames = frames(self.chunks["BMP ", 20002])

    def test_she_has_a_round_of_her_own(self):
        self.assertEqual(struct.unpack_from("<HH", self.chunks["OJFF", 20001], 12), (20002, 20002))
        self.assertEqual(self.chunks["SCMD", 20002], arenabox.script(arenabox.PAPAN_ROUND, islesart.BOX["papan-box"]))
        self.assertEqual(len(self.frames), 6)

    def test_at_rest_she_is_as_drawn(self):
        for x, y in changed(self.drawn, self.frames[0]):
            self.assertIsNone(self.drawn[y][x])
            self.assertEqual(self.frames[0][y][x], arenabox.behind(arenabox.PAPAN_AT[1] + y))

    def test_every_frame_hides_the_announcer_and_leaves_her_hands_on_the_rim(self):
        for rows in self.frames:
            self.assertFalse([at for at in arenabox.COVER if rows[at[1]][at[0]] is None])
        for rows in self.frames[1:]:
            self.assertTrue(changed(self.frames[0], rows))
            self.assertEqual(rows[arenabox.PAPAN_WAIST + 1:], self.frames[0][arenabox.PAPAN_WAIST + 1:])


class Saved(unittest.TestCase):
    """A game saved while they were still pictures keeps them at rest: the Loader begins their round, in DOSBox too."""

    def test_the_loader_begins_it_once(self):
        memory = bytearray(0x20000)
        guest = SimpleNamespace(read=lambda at, size: bytes(memory[at:at + size]),
                                write=lambda at, data: memory.__setitem__(slice(at, at + len(data)), data))
        waker = idle.Waker(SimpleNamespace(guest=guest, ds=0x100), False)
        box = islesart.BOX["papan-box"]
        waker.learn({("SCMD", arenabox.SCRIPT): arenabox.script(arenabox.ROUND, arenabox.FOOT),
                     ("SCMD", 20002): arenabox.script(arenabox.PAPAN_ROUND, box), ("SCMD", 7): arenabox.script(((0, 9),), box)})
        things, size, at, picture, _ = waker.PLACES[False]

        def thing(n, first, script, step):
            where = 0x1000 + things + n * size
            memory[where] = first
            struct.pack_into("<hB", memory, where + at, script, step)
            return where
        caller, she = thing(0, 0x10, -arenabox.SCRIPT, 0xFF), thing(1, 0x10, -20002, 0xFF)
        others = thing(2, 0x10, -7, 0xFF), thing(3, 0x11, -arenabox.SCRIPT, 4), thing(4, 0x10, -arenabox.SCRIPT, 4)
        before = [bytes(memory[where:where + size]) for where in others]
        self.assertEqual(waker.update(), 2)
        for where in (caller, she):
            self.assertEqual((memory[where], memory[where + at + 2]), (0x11, 0))
        self.assertEqual([bytes(memory[where:where + size]) for where in others], before)
        waker.next = 0.0
        self.assertEqual(waker.update(), 0)


class AnotherBox(unittest.TestCase):
    def test_a_box_that_is_not_the_games_is_left_alone(self):
        self.assertEqual(arenabox.object_chunks({}), {})
        record = struct.pack("<Hhh6xHH4x", 16, 31, 62, arenabox.PICTURE, 0)
        self.assertEqual(arenabox.object_chunks({("OJFF", arenabox.OBJECT): record, ("BMP ", arenabox.PICTURE): b"\0" * 20}), {})


@unittest.skipUnless(SL, "needs Shattered Lands (DSUN_SL)")
class Announcer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = gff.read_gff(Path(find_file(SL, "SEGOBJEX.GFF")).read_bytes())
        cls.made = arenabox.object_chunks(cls.game)
        cls.frames = frames(cls.made["BMP ", arenabox.PICTURE])

    def test_the_box_plays_his_round(self):
        was, now = self.game["OJFF", arenabox.OBJECT], self.made["OJFF", arenabox.OBJECT]
        self.assertEqual((now[:14], struct.unpack_from("<H", now, 14)[0], now[16:]), (was[:14], arenabox.SCRIPT, was[16:]))
        self.assertEqual(struct.unpack_from("<hh", was, 2), arenabox.FOOT)
        self.assertNotIn(("SCMD", arenabox.SCRIPT), self.game)
        self.assertEqual(self.frames[0], frames(self.game["BMP ", arenabox.PICTURE])[0])

    def test_he_moves_and_the_stone_does_not(self):
        left, top, right, bottom = arenabox.MAN
        still = self.frames[0]
        colours = {dot for row in still for dot in row}
        for n, rows in enumerate(self.frames[1:], 1):
            moved = changed(still, rows)
            self.assertGreater(len(moved), 10, n)
            for x, y in moved:
                self.assertTrue(left <= x <= right and top - 1 <= y <= bottom, (n, x, y))
                self.assertIn(rows[y][x], colours)

    def test_papan_covers_him_wherever_he_is(self):
        shown = {at for pose in arenabox.announcer_poses(self.frames[0]) for at in pose}
        self.assertEqual({(x - arenabox.PAPAN_AT[0], y - arenabox.PAPAN_AT[1]) for x, y in shown}, arenabox.COVER)

    def test_done_once(self):
        self.assertEqual(arenabox.object_chunks({**self.game, **self.made}), {})


if __name__ == "__main__":
    unittest.main()
