"""What must stay whole as a standing figure breathes (dsloader/idlebreath.py): eyes, teeth, belts, feelers and what it holds.
The figures of the games themselves need their files (DSUN_SL, DSUN_WOTR)."""

import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, gff, idle, idlebreath, idlepeople, idlewhole

SKIN, CLOTH, EYE, BELT, BLADE = 10, 40, 80, 120, 200
WIDE, TALL = 13, 30


def person():
    """A head of eight rows, a body to row 18 and legs, in the middle of a wide picture."""
    rows = [[None] * WIDE for _ in range(TALL)]
    for y in range(TALL):
        half = 2 if y < 8 else 4 if y < 19 else 2
        for x in range(6 - half, 7 + half):
            rows[y][x] = SKIN if y < 10 else CLOTH
    return rows


def dots(rows, colour):
    return sorted((x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == colour)


def moved(points, up):
    return [(x, y - up) for x, y in points]


class Breath(unittest.TestCase):
    def breath(self, rows, load=None):
        return idlebreath.breath(rows, 0, TALL, load)

    def test_the_chest_rises_then_the_head_and_the_feet_stay(self):
        rows = person()
        for y, colour in ((2, 81), (13, 82), (28, 83)):  # (a mark on the head, one on the chest, one on a foot)
            rows[y][6] = colour
        half, full = self.breath(rows)
        self.assertEqual((len(half), len(full)), (TALL, TALL + 1))
        # (counted from the ground: a dot up is a row less)
        self.assertEqual([dots(half, c) for c in (81, 82, 83)], [[(6, 2)], [(6, 12)], [(6, 28)]])
        self.assertEqual([dots(full, c) for c in (81, 82, 83)], [[(6, 2)], [(6, 13)], [(6, 29)]])

    def test_eyes_and_belts_are_neither_lost_nor_doubled(self):
        """At every height, the neck's and the waist's own among them (#1741, #1743)."""
        for y in range(1, TALL - 1):
            rows = person()
            rows[y][5] = rows[y][7] = EYE
            for x in range(WIDE):
                if y > 9 and rows[y][x] == CLOTH:
                    rows[y][x] = BELT
            for frame in self.breath(rows):
                with self.subTest(row=y, tall=len(frame)):
                    self.assertEqual((len(dots(frame, EYE)), len(dots(frame, BELT))), (len(dots(rows, EYE)), len(dots(rows, BELT))))

    def test_a_feeler_stays_joined_to_the_head(self):
        """A stroke one dot thick, from the head down past the neck's row on the outside of the figure (#1739)."""
        rows = person()
        stroke = [(9 + min(n, 3), 2 + n) for n in range(6)]
        for x, y in stroke:
            rows[y][x] = EYE
        for frame in self.breath(rows):
            now = dots(frame, EYE)
            self.assertEqual(sorted(moved(now, now[0][1])), sorted(moved(stroke, 2)))

    def test_a_mace_goes_up_with_the_hand_it_hangs_from(self):
        """By a thong a dot thick that slants out from the hand: it stayed under the waist, a row away from it (#1739)."""
        thong, mace = [(11, 15), (12, 16), (13, 17)], [(x, y) for x in range(12, 16) for y in range(18, 22)]
        for around in (0, 1, 2):  # (wherever the waist is)
            rows = [row + [None] * 3 for row in person()]
            for x, y in thong + mace:
                rows[y + 2 * around][x] = BLADE
            for frame in self.breath(rows):
                self.assertEqual(len(idlewhole.parts({(x, y) for y, row in enumerate(frame) for x, dot in enumerate(row) if dot is not None})), 1)
                self.assertEqual(len(dots(frame, BLADE)), len(thong + mace))

    def carrying(self, thing, hands=1, hung=()):
        bare = person()
        load = idlebreath.Load(bare, [list(row) for row in bare], hands, [(10, 14), (2, 14)])
        for x, y in hung:
            load.hung[y][x] = BELT
        rows = [list(row) for row in load.hung]
        for x, y in thing:
            rows[y][x] = BLADE
        return self.breath(rows, load)

    def test_a_blade_goes_up_whole_with_the_hand(self):
        """From over the head to the knee (#1740)."""
        blade = [(12 - n // 8, 1 + n) for n in range(22)]
        half, full = self.carrying(blade)
        self.assertEqual(dots(half, BLADE), sorted(moved(blade, 1)))
        self.assertEqual(dots(full, BLADE), sorted(blade))  # (the frame is a row taller: a dot up)

    def test_a_staff_on_the_ground_stays(self):
        staff = [(12, y) for y in range(2, TALL)]
        half, full = self.carrying(staff)
        self.assertEqual(dots(half, BLADE), staff)
        self.assertEqual(dots(full, BLADE), moved(staff, -1))

    def test_a_staff_stays_as_the_shield_goes_with_its_hand(self):
        staff, shield = [(12, y) for y in range(2, TALL)], [(x, y) for x in range(4) for y in range(12, 17)]
        half, _ = self.carrying(staff + shield, 2)
        self.assertEqual(dots(half, BLADE), sorted(staff + moved(shield, 1)))

    def test_a_blade_cut_in_two_by_the_leg_stays_one(self):
        blade = [(11, y) for y in range(10, 26) if not 18 < y < 22]
        half, _ = self.carrying(blade)
        now = dots(half, BLADE)
        self.assertLessEqual(set(moved(blade, 1)), set(now))

    def test_a_bow_on_the_back_goes_with_the_chest_and_a_pouch_on_the_leg_stays(self):
        bow, pouch = [(1, y) for y in range(10, 16)], [(9, y) for y in range(23, 26)]
        half, _ = self.carrying([], 0, bow + pouch)
        self.assertEqual(dots(half, BELT), sorted(moved(bow, 1) + pouch))


class Poses(unittest.TestCase):
    def test_what_is_carried_stays_whole_as_the_head_turns_and_the_weight_shifts(self):
        """A staff beside the head and a blade across the body, on each side: they stay for a look, and go with a shift."""
        bare = person()
        staff, blade = [(9, y) for y in range(TALL)], [(3 + n, 12 + n) for n in range(6)]
        rows = [list(row) for row in bare]
        for things, colour in ((staff, BLADE), (blade, BELT)):
            for x, y in things:
                rows[y][x] = colour
        for side in range(3):
            frames = idlepeople.stirring([rows], side, [bare])[0]
            self.assertEqual(len(frames), idlepeople.POSES)
            for frame, right in zip(frames, (0, 0, -1 if side == 0 else 1)):
                with self.subTest(side=side, right=right):
                    self.assertNotEqual([row[idlepeople.MARGIN:][:WIDE] for row in frame], rows)
                    for things, colour in ((staff, BLADE), (blade, BELT)):
                        self.assertEqual(dots(frame, colour), sorted((x + idlepeople.MARGIN + right, y) for x, y in things if rows[y][x] == colour))


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs the game's files (DSUN_SL)")
class Figures(unittest.TestCase):
    def test_faces_are_whole(self):
        """The House Guards' eyes, the slaadi's and the Slig's teeth, the Tohr-kreen's feelers: all there with the chest up."""
        with open(os.path.join(os.environ["DSUN_SL"], "SEGOBJEX.GFF"), "rb") as f:
            objects = gff.read_gff(f.read())
        for number in (1691, 2076, 2081, 2331):
            with self.subTest(picture=number):
                script = next(objects["SCMD", struct.unpack_from("<H", data, 14)[0]] for (kind, _), data in sorted(objects.items())
                              if kind == "OJFF" and struct.unpack_from("<H", data, 12)[0] == number)
                made, slots = idle.steps(script), struct.unpack_from(f"<{idle.SLOTS}H", script)
                rows = art.decode_frame(objects["BMP ", number], made[slots[idle.TOWARD]][0])[2]
                top, sole = idlebreath.stands(rows)
                half, _ = idlebreath.breath(rows, top, sole)
                middle, dear = len(rows[0]) // 2, 0
                for x in range(middle - 5, middle + 6):
                    costs = idlebreath.detail([row[x] for row in rows])
                    for y in range(top, top + round((sole - top) * .4)):
                        if costs[y] >= 4:
                            dear += 1
                            self.assertIn(rows[y][x], (half[y][x], half[y - 1][x]), (x, y))  # (or on the chest's side)
                self.assertGreater(dear, 4)


if __name__ == "__main__":
    unittest.main()
