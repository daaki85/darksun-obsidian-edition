"""The start-the-party-here tool (playtest/startat.py): its jump reads as the game's own move and an exit, an area
layout's name finds its area and arrival square, and its scripts go into a script copy once, where a jump is written
in place (with DSUN_SL, Shattered Lands' folder: the real GPLDATA.GFF)."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "playtest"))
sys.path.insert(0, os.path.join(HERE, ".."))
_DISPLAY = os.environ.get("DISPLAY")
import startat  # noqa: E402  (its paths.py sets DISPLAY to the play tests' :55: put it back for the other tests)
if _DISPLAY is None:
    os.environ.pop("DISPLAY", None)
else:
    os.environ["DISPLAY"] = _DISPLAY
from dsloader import gpl  # noqa: E402

SL = os.environ.get("DSUN_SL")


class Jump(unittest.TestCase):
    def test_move_then_exit(self):
        code = bytes([startat.BEGIN]) + startat.jump(0x16, 14, 94)
        ops = gpl.decode(code, b"")
        self.assertEqual([op.code for op in ops], [0x19, 0x5E, 0x31])
        self.assertEqual(ops[1].args, [("n", 0x7FFE), ("n", 0x16), ("n", 14), ("n", 94), ("n", 0)])

    def test_fits_its_script(self):
        self.assertLessEqual(len(startat.jump(0xFF, 127, 97)), startat.ROOM - startat.START)

    def test_wandering_foes_cleared_first(self):
        code = startat.leave_wilderness() + startat.jump(0x07, 78, 37)
        ops = gpl.decode(bytes([startat.BEGIN]) + code, b"")
        self.assertEqual([op.code for op in ops], [0x19, 0x14, 0x5E, 0x31])
        self.assertEqual(ops[1].args, [("n", 1), ("n", 99)])
        self.assertLessEqual(len(code), startat.ROOM - startat.START)

    def test_square_off_the_map_refused(self):
        with self.assertRaises(AssertionError):
            startat.jump(0x16, 128, 10)


class Target(unittest.TestCase):
    def test_layout_by_name_takes_its_first_arrival(self):
        self.assertEqual(startat.target("tunnel", None, None, False)[:3], (22, 14, 94))

    def test_layout_square_given(self):
        self.assertEqual(startat.target("far-sands", 29, 33, False)[:3], (19, 29, 33))

    def test_number(self):
        self.assertEqual(startat.target("0x0B", 62, 37, False)[:3], (11, 62, 37))

    def test_number_needs_a_square(self):
        with self.assertRaises(SystemExit):
            startat.target("0x0B", None, None, False)

    def test_shattered_lands_layout_not_for_the_sequel(self):
        with self.assertRaises(SystemExit):
            startat.target("tunnel", None, None, True)


@unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
class Scripts(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        os.mkdir(os.path.join(self.dir, "dos"))
        shutil.copy(os.path.join(SL, "GPLDATA.GFF"), os.path.join(self.dir, "dos", "GPLDATA.GFF"))
        self.old = startat.MOD, startat.WORK
        startat.MOD, startat.WORK = self.dir, self.dir

    def tearDown(self):
        startat.MOD, startat.WORK = self.old
        shutil.rmtree(self.dir)

    def test_added_once_and_the_game_scripts_kept(self):
        path = os.path.join(self.dir, "dos", "GPLDATA.GFF")
        before = gpl.load_scripts(open(path, "rb").read())[0]
        self.assertTrue(startat.add_script(startat.SL))
        self.assertFalse(startat.add_script(startat.SL))
        after = gpl.load_scripts(open(path, "rb").read())[0]
        for key, code in before.items():
            self.assertEqual(after[key], code, key)
        for n in startat.OWN:
            self.assertEqual(after[("GPL ", n)][:2], bytes([0x19, 0x31]))

    def test_each_jump_a_new_script_written_in_place(self):
        path = os.path.join(self.dir, "dos", "GPLDATA.GFF")
        startat.add_script(startat.SL)
        size = os.path.getsize(path)
        first, second = startat.next_script(startat.SL), startat.next_script(startat.SL)
        self.assertEqual((first, second), startat.OWN[:2])
        startat.write_jump(startat.SL, second, startat.jump(1, 103, 24))
        self.assertEqual(os.path.getsize(path), size)
        script = gpl.load_scripts(open(path, "rb").read())[0][("GPL ", second)]
        self.assertEqual(script[:len(startat.jump(1, 103, 24)) + 1], bytes([0x19]) + startat.jump(1, 103, 24))


if __name__ == "__main__":
    unittest.main()
