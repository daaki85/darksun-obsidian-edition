"""The creatures that come in numbers (dsloader/idlecrowds.py): what of them moves, and what stays."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import gff, icons, idle, idlebeasts, idlecrowds, isles, ravager
from dsloader.files import find_file
from dsloader.idlerounds import CHANCE, LONGEST, ROOM
from test_idlebeasts import SIDES, Creature

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


class Limbs(unittest.TestCase):
    ARM = {(x, 0): 100 + x for x in range(12)}

    def test_how_far_along_a_limb_a_dot_is(self):
        """As the limb goes, not as the crow flies: a hook's tip is its end, though it comes back to the root."""
        hook = {**{(x, 0): 1 for x in range(5)}, **{(4, y): 1 for y in range(1, 4)}, **{(x, 3): 1 for x in range(4)}}
        far = idlecrowds.along(hook, lambda x, y: True, (0, 0))
        self.assertEqual((far[0, 0], far[0, 3]), (0, 1))
        self.assertLess(far[4, 1], far[2, 3])

    def test_a_bent_limb_stays_whole_and_rooted(self):
        out = idlecrowds.bent(self.ARM, (lambda x, y: True, (0, 0), [(0, 0), (0, -1), (0, -2)]))
        self.assertEqual({at: out[at] for at in ((0, 0), (3, 0), (11, -2))}, {(0, 0): 100, (3, 0): 103, (11, -2): 111})
        columns = {x: [y for at, y in out if at == x] for x in range(12)}
        self.assertTrue(all(abs(min(columns[x]) - min(columns[x + 1])) <= 1 for x in range(11)))


def dots_of(creature, side):
    return creature.sides[side][0], creature.sides[side][1:]


class Creatures(unittest.TestCase):
    """What holds for every one of them."""

    def check(self, creature, name):
        self.assertLessEqual(len(idle.steps(creature.played)), 256)
        self.assertEqual([creature.played[at + CHANCE] for at in range(len(creature.script), len(creature.played), idle.STEP)
                          if creature.played[at + 2] & idle.JUMP].count(ROOM * 3 + 1) >= 4, True)
        for side, slot in SIDES.items():
            with self.subTest(creature=name, side=side):
                standing, poses = dots_of(creature, side)
                rounds = creature.loops[slot].rounds
                self.assertEqual(len(rounds), 4)
                self.assertTrue(all(len(one) < ROOM and all(10 <= wait <= LONGEST for _, wait in one) for one in rounds))
                self.assertGreaterEqual(len(poses), 3)
                for n, pose in enumerate(poses, 1):
                    changed = sum(standing.get(at) != pose.get(at) for at in {*standing, *pose})
                    self.assertGreater(changed, 0, n)
                    self.assertLessEqual(set(pose.values()), set(standing.values()), n)  # (its own colours)
                    self.assertAlmostEqual(len(pose), len(standing), delta=.08 * len(standing), msg=str(n))
                    if creature.move is idlecrowds.VERINI and side == "away":
                        continue  # (seen from behind, the tail it sways is what is lowest)
                    ground = max(y for _, y in standing)
                    self.assertEqual({at for at in pose if at[1] == ground}, {at for at in standing if at[1] == ground}, n)

    def test_the_isles(self):
        for wake in (False, True):
            for name, move in idlecrowds.DRAWN.items():
                self.check(Creature(move, isles.picture(name, "base", wake), isles.motion(name, wake)), (name, wake))

    def test_they_are_known_by_their_drawing(self):
        """A map gives each of its own figures a number, so another map's silt spawn has another one."""
        for wake in (False, True):
            objects = {("BMP ", number): isles.picture(name, "base", wake) for number, name in ((5316, "silt-spawn"), (7001, "kank"))}
            found = idlecrowds.figures(objects, wake)
            self.assertEqual({(f.wake if wake else f.sl): f.move for f in found}, {5316: idlecrowds.SPAWN, 7001: idlecrowds.KANK})
            self.assertEqual(idlebeasts.figures(objects, wake), [])

    @unittest.skipUnless(SL and WOTR, "both games' files")
    def test_the_games(self):
        with tempfile.TemporaryDirectory() as folder:
            sl, wake = os.path.join(folder, "sl"), os.path.join(folder, "wake")
            icons.write_objects(find_file(SL, icons.OBJECTS_FILE), sl, {idle.SKIP: False})
            ravager.write_objects(WOTR, wake, frozenset({idle.SKIP}), SL)
            copies = {False: gff.read_gff(Path(sl).read_bytes()), True: gff.read_gff(Path(wake).read_bytes())}
        for figure in idlecrowds.NUMBERED:
            objects, number = copies[bool(figure.wake)], figure.wake or figure.sl
            script = number if figure.wake else idle.SCRIPTS + number
            self.check(Creature(figure.move, objects["BMP ", number], objects["SCMD", script]), number)


if __name__ == "__main__":
    unittest.main()
