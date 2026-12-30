"""Heads that turn (dsloader/facing.py), on a figure drawn here: H hair, S skin, E eyes, C cloth."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import facing, idlepeople

COLOURS = {".": None, "H": 1, "S": 2, "E": 3, "C": 4}


def drawn(head, body="CCCCCCCCCCCC"):
    rows = [f"{row:.^16}" for row in head] + [f"{body:.^16}"] * 9 + [f"{'CCC..CCC':.^16}"] * 9
    return [[COLOURS[dot] for dot in row] for row in rows]


FRONT = drawn(["HHHH", "HHHHHH", "HHHHHH", "HSEESH", "HSSSSH", "HSSSSH"])
SIDE = drawn(["HHHH", "HHHHHH", "HHHHHH", "HHHHSE", "HHHHSS", "HHHHSS"])
BEHIND = drawn(["HHHH", "HHHHHH", "HHHHHH", "HHHHHH", "HHHHHH", "HHHHHH"])
HEAD = [[0, 3], *[[-1, 4]] * 5]


class Turned(unittest.TestCase):
    def setUp(self):
        self.bodies = [BEHIND, SIDE, FRONT]
        self.builds = idlepeople.builds(self.bodies)
        self.shape = {"f": HEAD, "e": HEAD, "b": HEAD, "ff": {str(y): [0, 3] for y in (3, 4, 5)}, "ef": {str(y): [3, 4] for y in (3, 4, 5)}}

    def looks(self, side):
        """The heads' six rows as they are drawn, without the column of room on each side."""
        return [[[dot and dot[2] for dot in row[1:-1]] for row in rows] for rows in facing.looks(self.bodies, self.builds, self.shape, side)]

    def test_from_the_front_the_face_goes_to_the_edge_and_hair_comes_behind_it(self):
        one, other, step, back = self.looks(2)
        self.assertEqual(one[4][5:11], [1, 1, 1, 2, 2, 2])
        self.assertEqual(step[4][5:11], [1, 1, 2, 2, 2, 2])
        for turned, mirror in ((one, other), (step, back)):
            self.assertEqual([row[::-1] for row in turned[:6]], mirror[:6])

    def test_every_dot_of_the_face_goes_as_far_as_the_others(self):
        """The eyes stayed where they were while the head turned (Daaki, 2026-12-30). A dot of light keeps its side too."""
        self.bodies[2] = marked = [list(row) for row in FRONT]
        for x, y in ((7, 3), (8, 3), (7, 5)):
            marked[y][x] = 7
        marked[1][7] = 8
        for by, turned in zip((2, -2, 1, -1), self.looks(2)):
            self.assertEqual([x for x in range(16) if turned[1][x] == 8], [7 + by])
            for y in (3, 5):
                self.assertEqual([x for x in range(16) if turned[y][x] == 7], [x + by for x in range(16) if marked[y][x] == 7], (by, y))

    def test_the_beard_goes_with_the_head(self):
        """An old man's beard stayed on his chest (Daaki, 2026-12-30)."""
        self.bodies[2] = bearded = [list(row) for row in FRONT]
        for x, y in ((7, 6), (8, 6), (7, 7)):
            bearded[y][x] = 7
        at = facing.corner(bearded, self.builds[2])
        self.shape["beards"] = {facing.digest(bearded, at, self.shape): {"6": [1, 2], "7": [1, 1]}}
        for by, turned in zip((2, -2, 1, -1), self.looks(2)):
            for y in (6, 7):
                self.assertEqual([x for x in range(16) if turned[y][x] == 7], [x + by for x in range(16) if bearded[y][x] == 7], (by, y))
            self.assertNotIn(None, turned[6][2:14])
        self.shape["c"], self.shape["beards"] = {"6": [1, 2]}, {}
        self.assertEqual([x for x in range(16) if self.looks(2)[0][6][x] == 7], [9, 10])

    def test_nobody_shows_a_whole_side_of_the_face_over_shoulders_from_the_front(self):
        for head in self.looks(2):
            self.assertGreaterEqual(sum(dot in (2, 3) for dot in head[4]), 3)

    def test_from_behind_a_little_of_the_cheek_shows(self):
        one, other, *_ = self.looks(0)
        self.assertEqual([row[5:11] for row in one[4:6]], [[1, 1, 1, 1, 2, 2]] * 2)
        self.assertEqual(other[4][5:11], [2, 2, 1, 1, 1, 1])

    def test_the_body_stays(self):
        for side, rows in enumerate(self.bodies):
            for head in self.looks(side):
                self.assertEqual(head[6:], rows[6:])

    def test_a_head_is_known_by_all_three_views(self):
        """The lizard people have the front of a man with a helmet, and a snout from the side."""
        shapes, facing.HEADS = facing.HEADS, [{**self.shape, "outline": facing.outline(FRONT, self.builds[2])}]
        self.addCleanup(setattr, facing, "HEADS", shapes)
        self.assertIsNotNone(facing.known(self.bodies, self.builds))
        snout = drawn(["HHHH", "HHHHHH", "HHHHHH", "HHHHSE", "HHHHSS", "HHHHSS"])
        for y in range(1, 6):
            snout[y][11:15] = [2] * 4
        narrow = drawn(["HHHH"] * 6)
        self.assertIsNone(facing.known([narrow, snout, FRONT], self.builds))

    def test_the_shapes_measured_by_hand_are_whole(self):
        for shape in facing.HEADS:
            for spans, face in ((shape["f"], shape["ff"]), (shape["e"], shape["ef"])):
                for y, (first, last) in face.items():
                    self.assertTrue(int(y) < len(spans) and spans[int(y)][0] <= first <= last <= spans[int(y)][1], (shape["name"], y))
        self.assertEqual(len({str(shape["outline"]) for shape in facing.HEADS}), len(facing.HEADS))


if __name__ == "__main__":
    unittest.main()
