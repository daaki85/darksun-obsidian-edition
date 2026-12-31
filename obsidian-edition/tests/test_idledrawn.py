"""The creatures drawn after the books (dsloader/idledrawn.py, isles.BLOWS): they move in drawings of their own while they
stand, strike in six, and stand on the same place in all of them."""
import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, idle, idledrawn, idlerounds, idlewhole, isles, picturelimit

GAMES = (False, True)
SIDES = {idle.TOWARD: 0, idle.AWAY: 1, idle.EAST: 2}  # (each stance's standing frame)


def objects(name, wake, number=9100):
    """A copy of the objects' file with NAME in it, as a map puts it there."""
    fighting = ("CBMP", number) if wake else ("BMP ", number + 1)
    return {("BMP ", number): isles.picture(name, "base", wake), fighting: isles.picture(name, "combat", wake),
            ("SCMD", number): isles.motion(name, wake), ("OJFF", number): struct.pack("<12xHH", number, number)}


def moving(name, wake):
    made = idle.chunks(objects(name, wake), wake)
    return made["BMP ", 9100], made["SCMD", 9100]


def shown(script, slot):
    """The steps a figure at rest on SLOT may come to, but for jumps."""
    made, todo, seen = idle.steps(script), [struct.unpack_from("<36H", script)[slot]], set()
    while todo:
        at = todo.pop()
        if at in seen:
            continue
        seen.add(at)
        if made[at][2] & idle.JUMP:
            todo += [made[at][0] + (n & made[at][idlerounds.CHANCE]) for n in range(made[at][idlerounds.CHANCE] + 1)]
        elif made[at][2] & idle.IDLE:
            todo.append(at + 1)
    return [made[at] for at in sorted(seen) if not made[at][2] & idle.JUMP]


class Standing(unittest.TestCase):
    def test_each_has_a_way(self):
        self.assertEqual(set(idledrawn.WAYS), set(isles.BLOWS))

    def test_every_drawing_is_in_one_piece(self):
        """A wall-walker's feeler lost its end in one drawing of its walk and one of its idle movement."""
        for name in idledrawn.WAYS:
            for kind in ("base", "combat", "idle"):
                picture = isles.picture(name, kind, False)
                for frame in range(idle.frame_count(picture)):
                    rows = art.decode_frame(picture, frame)[2]
                    dots = {(x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot is not None}
                    self.assertEqual(len(idlewhole.parts(dots)), 1, (name, kind, frame))

    def test_they_move_in_both_games(self):
        """All their drawings in Shattered Lands; in Wake as many as a picture has room for."""
        for wake in GAMES:
            for name in idledrawn.WAYS:
                with self.subTest(name=name, wake=wake):
                    picture, script = moving(name, wake)
                    self.assertTrue(picturelimit.fits(picture, wake))
                    drawings = idle.frame_count(picture) - 15
                    each = len(isles.bank(name, wake)["idle"]) // 3
                    self.assertGreaterEqual(each, 6)
                    if wake:
                        self.assertGreaterEqual(drawings, 3 * 2)
                    else:
                        self.assertEqual(drawings, 3 * each)
                    for slot, stands in SIDES.items():
                        frames = {step[0] for step in shown(script, slot)}
                        self.assertEqual(len(frames), 1 + drawings // 3)
                        self.assertIn(stands, frames)

    def test_a_golem_moves_though_its_kind_stands_still(self):
        for wake in GAMES:
            with mock.patch.object(idle, "still_ones", return_value={9100}):
                self.assertIn(("BMP ", 9100), idle.chunks(objects("wood-golem", wake), wake))

    def test_every_drawing_stands_on_the_same_place(self):
        """The foot point of each is its step's, turned round with the picture to the west."""
        for wake in GAMES:
            for name in idledrawn.WAYS:
                picture, script = moving(name, wake)
                points = {tuple(point) for part in ("base", "idle") for point in isles.bank(name, wake)[part]}
                for slot in (*SIDES, idle.WEST):
                    for step in shown(script, slot):
                        width, _, rows = art.decode_frame(picture, step[0])
                        room = min(next(x for x, dot in enumerate(row) if dot is not None) for row in rows if any(dot is not None for dot in row))
                        x = width - step[5] if step[2] & idle.MIRROR else step[5]
                        self.assertTrue(step[2] & idle.FOOT, name)
                        self.assertIn((x - room, step[6]), points, (name, slot, step[0]))

    def test_the_drawings_are_picked_evenly(self):
        self.assertEqual(idledrawn.picked(7, 7), [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(idledrawn.picked(7, 3), [2, 4, 6])
        self.assertEqual(idledrawn.picked(6, 2), [2, 5])
        for all_ in (6, 7):
            for most in range(1, all_ + 1):
                self.assertEqual(len(idledrawn.picked(all_, most)), most)


class Blows(unittest.TestCase):
    def test_a_blow_has_six_drawings_in_their_order(self):
        for wake in GAMES:
            for name, waits in isles.BLOWS.items():
                script = isles.motion(name, wake)
                slots, made = struct.unpack_from("<36H", script), idle.steps(script)
                for slot, facing in ((0, 1), (8, 2), (16, 0), (24, 2)):
                    blow = [made[at] for at in idle.sequence(slots, made, slot + 4)]
                    before, between, after = (11 + 3 * facing + n for n in range(3))
                    first = 3 * facing
                    self.assertEqual([step[0] for step in blow], [before, first, between, first + 1, first + 2, after, facing], name)
                    self.assertEqual([step[1] for step in blow], [*waits, 0], name)
                    self.assertTrue(24 <= sum(waits) <= 64, name)  # (a third to two thirds of a second)
                    hurt = [made[at][0] for at in idle.sequence(slots, made, slot + 5)]
                    self.assertEqual(hurt, [9, facing], name)

    def test_no_two_drawings_are_the_same(self):
        for name in isles.BLOWS:
            for part in ("base", "combat", "idle"):
                picture = isles.picture(name, part, False)
                frames = [str(art.decode_frame(picture, n)) for n in range(idle.frame_count(picture))]
                self.assertEqual(len(frames), len(set(frames)) + (0 if part != "base" else 0), (name, part))


if __name__ == "__main__":
    unittest.main()
