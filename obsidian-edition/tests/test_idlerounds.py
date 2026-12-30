"""What a figure does next as it stands, picked by chance (dsloader/idlerounds.py), and what a person does (idlepeople.py)."""
import random
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, idle, idlebreath, idlepeople, idlerounds, idlewhole, isles
from dsloader.idlerounds import CHANCE, LONGEST, ROOM, Rounds

AT = 40


def laid(loop, most=4):
    """The steps of LOOP from step AT on: (frame, wait), or for a jump (its goal, its bits of chance, None)."""
    return idlerounds.laid(loop, AT, lambda frame, wait: (frame, wait), idle.onward, most)


def goals(record):
    """Every step a jump RECORD can go to."""
    return {record[0] + bits for bits in range(record[CHANCE] + 1) if bits & record[CHANCE] == bits}


def chosen(record, thing, clock):
    """The step the game goes to: stepper.asm's "chosen"."""
    return record[0] + ((thing * clock & 0xFFFF) >> 8 & record[CHANCE])


def played(steps, thing, clock, ticks):
    """Which step the figure at THING is on, by tenths of a second, for TICKS from CLOCK on."""
    at, now, line = 0, 0, []
    while now < ticks:
        line += [at] * (steps[at][1] // 10)
        now += steps[at][1]
        at += 1
        if isinstance(steps[at], bytes):
            at = chosen(steps[at], thing, clock + now) - AT
    return line


class Layout(unittest.TestCase):
    FOUR = Rounds(9, (((1, 50), (2, 50)), ((3, 90), (4, 20), (5, 20)), ((6, 60), (7, 30), (6, 60), (7, 30)), ((8, 99),) * 7), late=True)

    def loops(self):
        yield "four rounds", self.FOUR
        yield "two of them long", Rounds(0, (((1, 50),) * 9, ((2, 50),) * 14))
        yield "one with a rest", [(0, 85), (1, 16), (2, 50), (1, 16)]
        yield "a long one with a rest", [(0, 85), *[(n, 16) for n in range(1, 9)]]
        yield "a flight", [(n, 12) for n in range(6)]
        yield "flames", [(n, 14) for n in range(16)]

    def test_the_games_find_a_figure_in_its_stance(self):
        """They look back from the step it is on, over all that go on, to the stance's first; and not into the stance before
        (stance.asm). One that isn't found has its stance begun again, each time around."""
        for loop in (self.FOUR, [(0, 90), (1, 16)], [(3, 10), (4, 10), (5, 10)]):
            steps = laid(loop)
            goes_on = [not isinstance(s, bytes) or bool(s[2] & idle.IDLE) for s in steps]
            self.assertEqual(goes_on, [True] * (len(steps) - 1) + [False])

    def test_a_jump_goes_to_steps_and_never_to_another_jump(self):
        """The game doesn't follow a jump it lands on: its goal would be drawn as a frame."""
        for name, loop in self.loops():
            for most in (4, 2):
                with self.subTest(name, most=most):
                    steps = laid(loop, most)
                    self.assertIsInstance(steps[-1], bytes)
                    for record in steps:
                        if isinstance(record, bytes):
                            self.assertTrue(all(isinstance(steps[to - AT], tuple) for to in goals(record)))

    def test_every_round_is_played_whole_and_to_its_time(self):
        steps = laid(self.FOUR)
        self.assertEqual(steps[0], (9, idlerounds.SETTLED))
        for n, one in enumerate(self.FOUR.rounds):
            room = steps[2 + n * ROOM:2 + (n + 1) * ROOM]
            own = [s for s in room if isinstance(s, tuple)]
            self.assertGreaterEqual(len(own), 4)
            for frame in {f for f, _ in one}:
                self.assertEqual(sum(w for f, w in own if f == frame), sum(w for f, w in one if f == frame))
        self.assertEqual(len(goals(steps[1])), 16)
        self.assertEqual(goals(steps[-1]), {AT + 2 + n * ROOM + late for n in range(4) for late in (0, 1)})

    def test_a_loop_without_a_rest_keeps_its_round(self):
        for name, loop in list(self.loops())[-2:]:
            steps = laid(loop)
            self.assertEqual(steps[2:-1], list(loop), name)
            self.assertEqual(goals(steps[-1]), {AT + 2})

    def test_no_wait_is_one_the_game_counts_ten_times(self):
        self.assertEqual(idlerounds.held(3, 85), [(3, 85)])
        for ticks in range(10, 400):
            loop = idlerounds.held(3, ticks)
            self.assertEqual(sum(w for _, w in loop), ticks)
            self.assertTrue(all(idlerounds.ARRIVED <= w <= LONGEST for _, w in loop))

    def test_nobody_looks_about_in_a_fight(self):
        """The rounds in which the head turns are the second half, and a jump in a fight goes to none of them."""
        looks = [[(5, 60), (0, 60)], [(6, 60), (0, 60)]]
        rest = [[(1, 60), (0, 60)], [(2, 60), (0, 60)]]
        for most, shown in ((4, {0, 1, 2}), (2, {0, 1})):
            made = idlerounds.laid(Rounds(0, (*rest, *looks), late=True, looks=True), 40, lambda frame, wait: bytes((frame, wait, 0)),
                                   lambda to, bits, last, calm: bytes((to, bits, 1, calm)), most)
            seen = set()
            for jump in (s for s in made if s[2]):
                self.assertTrue(any(made[jump[0] - 40 + n][0] in (5, 6) for n in range(32) if n & jump[1] == n), most)
                for n in (n for n in range(32) if n & jump[1] & jump[3] == n):
                    at = jump[0] - 40 + n
                    while not made[at][2]:
                        seen.add(made[at][0])
                        at += 1
            self.assertEqual(seen, shown)

    def test_a_script_with_little_room_has_fewer_rounds(self):
        """The longest of them (Wake's giants) stood still for good when their jumps went past step 255."""
        loops = {slot: self.FOUR for slot in range(0, 32, 8)}
        places = {n: (4, 9) for n in range(12)}
        from tests.test_idle import person
        for more, chance in ((0, 27), (120, 11), (200, 0)):
            script = person() + bytes((0, 5, idle.FIGHTING, 0, 0, 0, 0, 0)) * more
            made = idle.idling(script, places, loops)
            self.assertLessEqual(len(idle.steps(made)), 256)
            jumps = [made[at:at + 8] for at in range(72 + 8 * (8 + more), len(made), 8) if made[at + 2] & idle.JUMP]
            self.assertEqual(max(j[CHANCE] for j in jumps), chance)


class Chance(unittest.TestCase):
    """Two people of one picture who come to rest side by side."""

    def test_they_seldom_move_as_one(self):
        rnd = random.Random(7)
        for pace in (idlepeople.ALERT, idlepeople.PEACEFUL):
            steps = laid(idlepeople.rounds(0, 1, 2, (3, 4, 5), 924, pace))
            together, picks = 0, [0] * 4
            for _ in range(400):
                thing, clock = 0x6694 + 32 * rnd.randrange(300), rnd.randrange(60000)
                one, other = (played(steps, at, clock, 15 * 96) for at in (thing, thing + 32 * rnd.randrange(1, 60)))
                together += sum(a == b for a, b in zip(one, other)) > .6 * len(one)
                for at in one:
                    picks[max(0, at - 2) // ROOM] += 1
            self.assertLess(together, 400 * .03)
            self.assertGreater(min(picks), sum(picks) * .12)


def figure(shaft=False, robe=False):
    """Somebody 30 rows high, from the front: a head of 5 dots, shoulders, arms that hang below the hips, legs; a shaft."""
    rows = [[None] * 26 for _ in range(34)]

    def fill(left, right, top, low, colour):
        for y in range(top, low + 1):
            rows[y][left:right + 1] = [colour] * (right - left + 1)
    fill(9, 13, 4, 10, 1)
    fill(6, 16, 11, 13, 2)
    fill(7, 15, 14, 22, 3)
    fill(4, 5, 12, 25, 4)
    fill(7, 15, 23, 33, 5) if robe else (fill(7, 10, 23, 33, 5), fill(12, 15, 23, 33, 5))
    if shaft:
        fill(18, 19, 0, 32, 6)
    return rows


def own_figure(name, wake):
    """One of the Grey Isles' people as it stands: from behind, from the side and from the front."""
    return [art.decode_frame(isles.picture(name, "base", wake), frame)[2] for frame in (1, 2, 0)]


class People(unittest.TestCase):
    def dots(self, rows, colour):
        return {(x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == colour}

    def gone(self, before, after, colour):
        """How far each dot of a COLOUR went from one frame to the other: the ways that fit (the new one has a margin)."""
        a, b = self.dots(before, colour), self.dots(after, colour)
        return {(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if {(x + dx + idlepeople.MARGIN, y + dy) for x, y in a} == b}

    def test_a_look_turns_the_head_alone(self):
        rows = figure()
        one, other, *_ = idlepeople.stirring([rows] * 3, 1)[0]
        self.assertEqual((self.gone(rows, one, 1), self.gone(rows, other, 1)), ({(1, 0)}, {(-1, 0)}))
        for colour in (2, 3, 4, 5):
            self.assertEqual(self.gone(rows, one, colour), {(0, 0)})

    def test_a_face_under_long_hair_moves_whole(self):
        """A half-giant's hair comes down to the shoulders, wider with each row: the eyes went aside without the mouth."""
        rows = [[None] * 40 for _ in range(44)]
        for y in range(2, 14):  # (hair, and the face in it: eyes, a mouth, a chin)
            rows[y][19 - y // 2:21 + y // 2] = [1] * (2 + 2 * (y // 2))
        for y, colour in ((6, 7), (7, 8), (8, 7), (9, 7), (10, 9), (11, 7)):
            rows[y][17:23] = [colour] * 6
        for y in range(14, 27):
            rows[y][11:29] = [2] * 18
        for y in range(27, 44):
            rows[y][13:18] = rows[y][22:27] = [5] * 5
        for side, sides in enumerate(idlepeople.stirring([rows] * 3, 1)):
            for pose, way in zip(sides[:2], (-1, 1) if side == 1 else (1, -1)):
                down = int(side == 1 and way == 1)
                for colour in (7, 8, 9):
                    self.assertEqual(self.gone(rows, pose, colour), {(way, down)}, (side, way, colour))
        half, full = idlebreath.breath(rows, 2, 44)
        self.assertEqual(half[2:14], rows[2:14])  # (and as the chest rises, the face isn't pressed together)
        self.assertEqual(full[2:14], rows[2:14])

    def test_a_head_that_goes_on_over_its_place_is_not_turned(self):
        """A slaad's back is over its belly from the side, and its snout over that: a slice of the back went to and fro."""
        rows = figure()
        one = idlepeople.build(rows)
        looks = idlepeople.poses(rows, one._replace(top=one.top + 6), False)[:2]
        self.assertEqual([idlewhole.whole(rows, look) for look in looks], [idlepeople.wider(rows)] * 2)

    def test_a_shift_takes_the_arms_and_a_shaft_whole_and_leaves_the_legs(self):
        for robe in (False, True):
            rows = figure(shaft=True, robe=robe)
            shifted = idlepeople.stirring([rows] * 3, 1)[0][2]
            for colour, way in ((1, 1), (2, 1), (4, 1), (6, 1), (5, 0)):
                self.assertEqual(self.gone(rows, shifted, colour), {(way, 0)}, (robe, colour))

    def test_a_barbed_spear_that_leans_on_the_leg_goes_whole(self):
        rows = figure()
        for y in range(33):
            left = round(23.4 - .26 * y)
            rows[y][left - (y == 3):left + (2 if y else 1)] = [6] * (1 + (y > 0) + (y == 3))  # (its tip one dot, its barb the third row)
        for pose, way in ((idlepeople.leaning(rows, idlepeople.build(rows), way), way) for way in (-1, 1)):
            self.assertEqual(self.gone(rows, idlewhole.whole(rows, pose), 6), {(way, 0)}, way)

    def test_a_shaft_stays_as_thick_as_it_is_down_to_its_foot(self):
        """Its slant over the hips is steeper than the rest of it; a cloak covers half of it for a while, and a dot of another colour
        comes where a leg touches it, as on the Silt Runner with a spear."""
        rows, spear = figure(), set()
        for y in range(33):
            left = 22 - min(y, 16) // 4 - max(0, y - 16) // 8
            for x in (left, left + 1):
                rows[y][x] = 6
                spear.add((x, y))
        for y in range(14, 24):  # (the cloak)
            left = min(x for x, row in spear if row == y)
            rows[y][16:left + 1] = [3] * (left - 15)
            spear.remove((left, y))
        rows[27][16:18] = 5, 7  # (the leg, and beside it a dot of the colour that the spear has in row 30 too)
        rows[30][min(x for x, row in spear if row == 30)] = 7
        one = idlepeople.build(rows)
        self.assertEqual({dot for dot in spear if dot[1] >= 20}, {
            dot for dot in idlepeople.lower(rows, max(idlepeople.shafts(rows, one), key=lambda shaft: shaft.last[1])) if dot[1] >= 20})
        pose = idlewhole.whole(rows, idlepeople.leaning(rows, one, 1))
        for x, y in spear:
            self.assertEqual(pose[y][x + 1 + idlepeople.MARGIN], rows[y][x], (x, y))
            self.assertFalse(y > 23 and pose[y][x + idlepeople.MARGIN] in (6, 7) and (x - 1, y) not in spear, (x, y))

    def test_the_grey_isles_spears_stay_straight(self):
        """The Silt Runner's goes behind the hand and the tail, the House Guard's behind the fist."""
        for name, side, left, thick, seen in (("silt-spearman", 0, 15, 2, range(16, 28)), ("silt-spearman", 2, 4, 2, range(22, 27)),
                                              ("guard", 2, 19, 1, range(22, 29))):
            for wake in (False, True):
                stands = own_figure(name, wake)
                before, after = stands[side], idlepeople.stirring(stands, 1)[side][2]
                for y in seen:
                    new = left + idlepeople.MARGIN + 1
                    spear = before[y][left:left + thick]
                    self.assertEqual(after[y][new:new + thick], spear, (name, side, wake, y))
                    self.assertNotIn(after[y][new - 1], spear, (name, side, wake, y))  # (no thicker)

    def test_the_tips_on_a_head_go_with_it(self):
        """The Jaguar Warrior's ear and the Shaman's feathers, as they nod: a tip hung on the dot that fills the gap, and seemed longer."""
        for name, top, left, right in (("jaguar-warrior", 0, 0, 24), ("shaman", 2, 10, 22)):
            for wake in (False, True):
                stands = own_figure(name, wake)
                with mock.patch.object(idlepeople.facing, "known", return_value=None):  # (the nod of a head that doesn't turn)
                    nod = [row[left + idlepeople.MARGIN:right + idlepeople.MARGIN] for row in idlepeople.stirring(stands, 1)[1][1]]
                self.assertEqual(set(nod[top]), {None}, (name, wake))
                self.assertLessEqual(set(stands[1][top][left:right]), set(nod[top + 1]), (name, wake))

    def test_a_shaft_that_touches_the_head_stays_straight_as_it_turns(self):
        rows = figure(shaft=True)
        for y in range(4, 11):
            rows[y][14:18] = [1] * 4  # (hair as far as the shaft)
        for pose in idlepeople.stirring([rows] * 3, 1)[0][:2]:
            self.assertEqual(self.gone(rows, pose, 6), {(0, 0)})

    def test_feelers_stay_on_the_head(self):
        """Strokes a dot thick that slant away from it: they came off as it turned or bowed (#1739)."""
        rows = figure()
        for x, y in [(13 + n, 4 - n) for n in range(1, 5)] + [(9 - n, 5 - n) for n in range(1, 5)]:
            rows[y][x] = 6
        for side in (0, 1):
            for n, pose in enumerate(idlepeople.stirring([rows] * 3, 1)[side]):
                drawn = {(x, y) for y, row in enumerate(pose) for x, dot in enumerate(row) if dot is not None}
                self.assertEqual((len(idlewhole.parts(drawn)), len(self.dots(pose, 6))), (1, 8), (side, n))

    def test_someone_without_a_head_to_find_stands_still(self):
        rows = [[1] * 4 for _ in range(6)]
        for poses in idlepeople.stirring([rows] * 3, 1):
            self.assertEqual(poses, [idlepeople.wider(rows)] * idlepeople.POSES)

    def test_townspeople_rest_longer_and_giants_breathe_slower(self):
        """How long each stands on its standing frame, and how long a breath takes."""
        def rests(pace):
            return sum(wait for one in idlepeople.rounds(0, 1, 2, (3, 4, 5), 0, pace).rounds for frame, wait in one if frame == 0)
        self.assertGreater(rests(idlepeople.PEACEFUL), 1.3 * rests(idlepeople.ALERT))
        self.assertGreater(idlepeople.HUGE.rise + idlepeople.HUGE.full, 1.5 * (idlepeople.ALERT.rise + idlepeople.ALERT.full))
        for pace in (idlepeople.ALERT, idlepeople.PEACEFUL, idlepeople.HUGE):
            for own in range(0, 9000, 37):
                rounds = idlepeople.rounds(0, 1, 2, (3, 4, 5), own, pace).rounds
                self.assertTrue(all(len(one) < ROOM and all(idlerounds.ARRIVED <= w <= LONGEST for _, w in one) for one in rounds))


if __name__ == "__main__":
    unittest.main()
