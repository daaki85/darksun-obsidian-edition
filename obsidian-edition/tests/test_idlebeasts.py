"""Creatures whose idle movement is their own (dsloader/idlebeasts.py): which dots may move, and which stay."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, gff, icons, idle, idlebeasts, isles, ravager
from dsloader.files import find_file
from dsloader.idlerounds import Rounds

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
SIDES = {"away": idle.AWAY, "east": idle.EAST, "toward": idle.TOWARD}


def placed(picture, frame, foot):
    """A frame's dots by where they are from the ground point it stands on."""
    dots = idlebeasts.drawn(art.decode_frame(picture, frame)[2])
    return {(x - foot[0], y - foot[1]): colour for (x, y), colour in dots.items()}


class Creature:
    """A creature's picture with its new poses: sides["east"] is its standing frame and those shown after it."""

    def __init__(self, move, picture, script):
        self.move, self.picture, self.script = move, picture, script
        self.new, self.places, self.loops = move(picture, script)
        self.played = idle.idling(script, self.places, self.loops)
        slots, made = struct.unpack_from(f"<{idle.SLOTS}H", script), idle.steps(script)
        self.sides = {}
        for name, slot in SIDES.items():
            loop = self.loops[slot]
            shown = {frame for one in (loop.rounds if isinstance(loop, Rounds) else [loop]) for frame, _ in one}
            frames = [made[slots[slot]][0], *sorted(shown - {made[slots[slot]][0]})]
            self.sides[name] = [placed(self.new, f, self.places[f]) for f in frames]


def ours(name, wake=False):
    return Creature(idlebeasts.DRAWN[name], isles.picture(name, "base", wake), isles.motion(name, wake))


class Kit(unittest.TestCase):
    BAR = {(x, 0): 100 + x for x in range(6)}

    def test_a_part_moves_whole_and_leaves_no_gap(self):
        out = idlebeasts.moved(self.BAR, (idlebeasts.box(3, 0, 5, 0), 0, -1))
        self.assertEqual({at: c for at, c in out.items() if at[1] == -1}, {(x, -1): 100 + x for x in (3, 4, 5)})
        self.assertEqual({at: c for at, c in out.items() if at[1] == 0}, {(x, 0): 100 + x for x in range(3)})  # (they touch)
        out = idlebeasts.moved(self.BAR, (idlebeasts.box(3, 0, 5, 0), 2, 0))
        self.assertEqual([out.get((x, 0)) for x in range(8)], [100, 101, 102, 103, 103, 103, 104, 105])

    def test_a_frame_has_as_much_room_on_both_sides_of_its_foot(self):
        rows, foot = idlebeasts.framed({**self.BAR, (-2, -1): 7}, (6, 3), (3, 3))
        self.assertEqual((len(rows[0]), len(rows), foot), (10, 4, (5, 4)))
        self.assertEqual(rows[0][0], 7)

    def test_a_long_wait_is_several_steps(self):
        """Over 99 a step's wait is ten times its number: 112 for a wait of 1.4 seconds was 11.7 of them."""
        self.assertEqual(idlebeasts.seconds((0, .5), (1, 1.6)), [(0, 48), (1, 77), (1, 77)])
        self.assertEqual(idlebeasts.seconds((0, 2.1)), [(0, 67), (0, 67), (0, 68)])


class Poses:
    """What holds for every one of them."""

    def check(self, creature, name):
        count = idle.frame_count(creature.picture)
        for n in range(count):
            self.assertEqual(art.decode_frame(creature.new, n), art.decode_frame(creature.picture, n))
        self.assertLessEqual(len(idle.steps(creature.played)), 256)
        self.assertLess(idle.frame_count(creature.new), 256)
        for side, slot in SIDES.items():
            with self.subTest(creature=name, side=side):
                loop, frames = creature.loops[slot], creature.sides[side]
                loop = [step for one in loop.rounds for step in one] if isinstance(loop, Rounds) else loop
                stand = creature.loops[slot].first if isinstance(creature.loops[slot], Rounds) else loop[0][0]
                self.assertLess(stand, count)  # (begun and ended as it stands)
                self.assertTrue(all(0 < wait < 100 for _, wait in loop))
                self.assertGreater(len(frames), 2)
                stands = frames[0]
                for n, pose in enumerate(frames[1:], 1):
                    self.assertNotEqual(pose, stands)
                    self.assertEqual(max(y for _, y in pose), max(y for _, y in stands), n)  # (the shadow starts there)
                    changed = {at for at in pose.keys() | stands.keys() if pose.get(at) != stands.get(at)}
                    self.assertTrue(changed)
                    near = {(x + a, y + b) for x, y in stands for a in range(-4, 5) for b in range(-3, 4)}  # (a tongue, a spark)
                    self.assertFalse(set(pose) - near, n)
                for frame, _ in loop:
                    width, height, _ = art.decode_frame(creature.new, frame)
                    x, y = creature.places[frame]
                    self.assertLessEqual(abs(width // 2 - x - (art.decode_frame(creature.new, loop[0][0])[0] // 2
                                                               - creature.places[loop[0][0]][0])), 1)

    def still(self, creature, side, part):
        """The dots of a side's standing frame from its ground point that PART names are in all its poses."""
        frames = creature.sides[side]
        kept = {at: colour for at, colour in frames[0].items() if part(*at)}
        self.assertTrue(kept)
        for n, pose in enumerate(frames[1:], 1):
            self.assertEqual({at: colour for at, colour in pose.items() if part(*at)}, kept, (side, n))


class Ours(unittest.TestCase, Poses):
    """The Isles' and Draj's own, whose drawings are in this repository."""

    def test_all_are_drawn_in_both_games_colours(self):
        for name in idlebeasts.DRAWN:
            for wake in (False, True):
                self.check(ours(name, wake), (name, wake))

    def test_the_erdlus_legs_and_body_stand(self):
        bird = ours("erdlu")
        for side in SIDES:
            self.still(bird, side, lambda x, y: y > -27)

    def test_the_floaters_dome_and_eye_go_as_one(self):
        for side in SIDES:
            floater = ours("floater").sides[side]
            top = min(y for _, y in floater[0])
            dome = {(x, y): c for (x, y), c in floater[0].items() if y < top + 17}
            for pose in floater[1:]:
                up = top - min(y for _, y in pose)
                self.assertIn(up, (0, 1))
                self.assertEqual({(x, y + up): c for (x, y), c in pose.items() if y + up < top + 17}, dome)

    def test_a_picture_of_another_size_is_refused(self):
        with self.assertRaises(ValueError):
            idlebeasts.FLOATER(isles.picture("erdlu", "base", False), isles.motion("erdlu", False))

    def test_a_map_of_a_players_own_has_them_under_its_own_number(self):
        objects = {("BMP ", n): isles.picture(name, "base", False) for n, name in ((9990, "floater"), (9992, "kank"))}
        self.assertEqual(idlebeasts.figures(objects, False), [idle.Figure(9990, 0, idlebeasts.FLOATER)])
        objects = {("BMP ", 9990): isles.picture("erdlu", "base", True), ("BMP ", 2540): b""}
        self.assertEqual([(f.wake, f.move) for f in idlebeasts.figures(objects, True)],
                         [(2540, idlebeasts.FIRE), (9990, idlebeasts.ERDLU)])


@unittest.skipUnless(SL and WOTR, "both games' files")
class Theirs(unittest.TestCase, Poses):
    """The games' own creatures, as the Loader's copies have them (in DOSBox's: standing still)."""
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            sl, wake = os.path.join(folder, icons.OBJECTS_FILE), os.path.join(folder, ravager.OBJECTS_COPY)
            icons.write_objects(find_file(SL, icons.OBJECTS_FILE), sl, {idle.SKIP: False})
            ravager.write_objects(WOTR, wake, frozenset({idle.SKIP}), SL)
            cls.objects = {False: gff.read_gff(Path(sl).read_bytes()), True: gff.read_gff(Path(wake).read_bytes())}

    def creature(self, number, wake):
        objects = self.objects[wake]
        move = next(f.move for f in idlebeasts.NUMBERED if (f.wake if wake else f.sl) == number)
        drawn = (struct.unpack_from("<HH", d, 12) for (kind, _), d in sorted(objects.items()) if kind == "OJFF" and len(d) >= 16)
        script = number if wake else next(script for picture, script in drawn if picture == number)
        return Creature(move, objects["BMP ", number], objects["SCMD", script])

    def test_every_one_is_there_and_moves(self):
        for figure in idlebeasts.NUMBERED:
            for number, wake in ((figure.sl, False), (figure.wake, True)):
                if number:
                    self.check(self.creature(number, wake), number)

    def test_the_copies_have_them(self):
        made = {True: idle.chunks(self.objects[True], True),  # (Shattered Lands' still copy has the numbers of our scripts)
                False: idle.chunks({at: data for at, data in self.objects[False].items() if at[1] < idle.SCRIPTS}, False)}
        for figure in idlebeasts.NUMBERED:
            for number, wake in ((figure.sl, False), (figure.wake, True)):
                if number:
                    self.assertEqual(made[wake]["BMP ", number], self.creature(number, wake).new, number)

    def test_coils_lie_still(self):
        for number in (1755, 2843, 2844, 2895):
            snake = self.creature(number, True)
            self.still(snake, "toward", lambda x, y: y > -8 and x < 9)  # (past that the hand hangs before them)
            self.still(snake, "away", lambda x, y: y > -13)
            self.still(snake, "east", lambda x, y: y > -7)
        snake = self.creature(1756, True)
        self.still(snake, "toward", lambda x, y: y > -10)
        self.still(snake, "away", lambda x, y: y > -18)
        self.still(snake, "east", lambda x, y: y > -16)

    def test_the_waves_foot_and_the_beetles_shell_are_still(self):
        wave, beetle = self.creature(3955, True), self.creature(2079, False)
        self.still(wave, "toward", lambda x, y: y > -15)
        self.still(wave, "away", lambda x, y: y > -24)
        self.still(wave, "east", lambda x, y: y > -26)
        self.still(beetle, "toward", lambda x, y: abs(x) < 8 and y < -5)
        self.still(beetle, "away", lambda x, y: abs(x) < 7 and y > -26)

    def test_the_fire_elementals_bracers_are_never_burnt(self):
        for number, wake in ((1077, False), (2540, True)):
            for side, frames in self.creature(number, wake).sides.items():
                green = range(120, 128) if wake else range(188, 194)
                count = sum(c in green for c in frames[0].values())
                self.assertTrue(count)
                for pose in frames[1:]:
                    self.assertEqual(sum(c in green for c in pose.values()), count, (number, side))


if __name__ == "__main__":
    unittest.main()
