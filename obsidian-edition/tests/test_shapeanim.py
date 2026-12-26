"""The change into a beast (dsloader/shapeanim.py): its drawing, its pictures and its script."""
import os
import struct
import unittest

from dsloader import art, beastforms, gff, shapeanim, spritegear
from dsloader.files import find_file

SL = os.environ.get("DSUN_SL")
FLAGS, END = 2, 2


def steps(script):
    return [struct.unpack_from("<BBBbbBBB", script, at) for at in range(72, len(script), 8)]


class Drawing(unittest.TestCase):
    def test_every_beast_has_its_frames(self):
        for name, drawing in shapeanim.drawings().items():
            with self.subTest(name):
                self.assertLessEqual(len(drawing["frames"]), shapeanim.FRAMES)
                self.assertEqual(drawing["frames"][0]["druid"]["frame"], 2)  # (the druid as it stands)
                self.assertNotIn("druid", drawing["frames"][-1])

    def test_the_numbers(self):
        self.assertEqual(shapeanim.number(2450, "wyvern", False), shapeanim.FIRST)
        self.assertIsNone(shapeanim.number(2450, "fire drake", False))
        self.assertIsNone(shapeanim.number(2454, "wyvern", False))  # (a dwarf is no druid)
        used = [shapeanim.picture(f, b) + i for f in shapeanim.FIGURES for b in shapeanim.BEASTS for i in (0, 1)]
        self.assertEqual(len(used), len(set(used)))
        self.assertLessEqual(set(used), shapeanim.OWN)
        self.assertFalse({form.picture for form in beastforms.SL_FORMS.values()} & shapeanim.OWN)

    def test_the_script_runs_both_ways(self):
        for count in (shapeanim.FRAMES, shapeanim.FRAMES - 1):
            frames = [[[1] * (2 * i + 2)] * 3 for i in range(count)]
            made = steps(shapeanim.script(frames, [3] * count))
            out = made[shapeanim.OUT_STEP:shapeanim.OUT_LAST + 1]
            back = made[shapeanim.BACK_STEP:shapeanim.BACK_LAST + 1]
            self.assertEqual(len(made), shapeanim.BACK_LAST + 1)
            self.assertEqual([s[0] for s in out], [s[0] for s in back][::-1])
            self.assertEqual((made[0][0], out[0][0], out[-1][0]), (count - 1, 0, count - 1))
            self.assertEqual([s[FLAGS] for s in out], [0] * (shapeanim.FRAMES - 1) + [END])
            self.assertEqual([s[FLAGS] for s in back], [0] * (shapeanim.FRAMES - 1) + [END])

    def test_a_picture_is_cut_round_its_foot(self):
        canvas = [[None] * 9 for _ in range(6)]
        canvas[1][3] = canvas[5][4] = 7
        frame, foot = shapeanim.trimmed(canvas, (4, 5), False)
        self.assertEqual((frame, foot), ([[7, None], [None, None], [None, None], [None, None]], 4))
        frame, foot = shapeanim.trimmed(canvas, (4, 5), True)
        self.assertEqual((len(frame), foot), (5, 4))


@unittest.skipUnless(SL, "needs DSUN_SL, Shattered Lands' folder")
class Pictures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(name):
            with open(find_file(SL, name), "rb") as f:
                return gff.read_gff(f.read())
        cls.objects = read("SEGOBJEX.GFF")
        spritegear.set_palette(list(art.palette_colours(read("GPLDATA.GFF")["PAL ", art.PORTRAIT_PALETTE])))
        cls.made = shapeanim.chunks({**cls.objects, **beastforms.sl_chunks(cls.objects)})

    def test_every_druid_into_every_beast(self):
        for figure in shapeanim.FIGURES:
            for beast in shapeanim.drawings():
                n = shapeanim.picture(figure, beast)
                with self.subTest(figure=figure, beast=beast):
                    self.assertLess(len(self.made["BMP ", n]), 45000)
                    self.assertIn(("BMP ", n + 1), self.made)
                    self.assertEqual(len(steps(self.made["SCMD", n])), shapeanim.BACK_LAST + 1)
        self.assertFalse(set(self.made) & set(self.objects))

    def test_it_ends_as_the_beast_stands(self):
        for beast in shapeanim.drawings():
            walk, _ = shapeanim.beast_look({**self.objects, **beastforms.sl_chunks(self.objects)}, beast).shown
            last = shapeanim.rows(self.made["BMP ", shapeanim.picture(300, beast)])[-1]
            own = [[None] * (len(row) % 2) + row for row in walk[2]]
            self.assertEqual(last, own)


if __name__ == "__main__":
    unittest.main()
