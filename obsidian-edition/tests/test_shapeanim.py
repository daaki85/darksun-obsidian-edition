"""The change into a beast (dsloader/shapeanim.py): its drawing, its pictures and its script."""
import os
import struct
import tempfile
import unittest

from dsloader import art, beastforms, gff, icons, ravdress, ravfigures, ravitems, shapeanim, spritegear
from dsloader.files import find_file

SL, WAKE = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
FLAGS, END = 2, 2
STAFF = {"right": (3, 4, None)}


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
            self.assertEqual([s[FLAGS] & ~ravdress.WR_PARTY_FLAG for s in out], [0] * (shapeanim.FRAMES - 1) + [END])
            self.assertEqual([s[FLAGS] & ~ravdress.WR_PARTY_FLAG for s in back], [0] * (shapeanim.FRAMES - 1) + [END])

    def test_a_picture_is_cut_round_its_foot(self):
        canvas = [[None] * 9 for _ in range(6)]
        canvas[1][3] = canvas[5][4] = 7
        frame, foot = shapeanim.trimmed(canvas, (4, 5), False)
        self.assertEqual((frame, foot), ([[7, None], [None, None], [None, None], [None, None]], 4))
        frame, foot = shapeanim.trimmed(canvas, (4, 5), True)
        self.assertEqual((len(frame), foot), (5, 4))


def read(folder, name):
    with open(find_file(folder, name), "rb") as f:
        return gff.read_gff(f.read())


def stance(script, step, picture):
    """(the frame, where the sequel stands it) of a SCMD's STEP: the step's foot point if it has the party's flag, else the
    middle of the frame's last row, as Shattered Lands always."""
    frame, _, flags, _, _, x, y, _ = steps(script)[step]
    return frame, (x, y) if flags & ravdress.WR_PARTY_FLAG else (len(picture[frame][0]) // 2, len(picture[frame]))


def begun(test, made, figure, walk, dust):
    """FIGURE's change into each beast of MADE, armed as WALK(its gear) has it: nothing but a staff is new."""
    for beast, drawing in shapeanim.drawings().items():
        change = made.get(("BMP ", shapeanim.picture(figure, beast)))
        if change is None:
            continue
        with test.subTest(figure=figure, beast=beast):
            plain, staff = (shapeanim.armed(change, drawing, shapeanim.rows(walk(gear)), dust) for gear in ({}, STAFF))
            test.assertEqual(shapeanim.rows(plain), shapeanim.rows(change))
            test.assertEqual(shapeanim.armed(staff, drawing, shapeanim.rows(walk({})), dust), plain)  # (and put away)
            first, *_, last = shapeanim.rows(staff)
            test.assertEqual(first, [row + [None] * (len(row) % 2) for row in shapeanim.rows(walk(STAFF))[2]])
            test.assertEqual(last, shapeanim.rows(change)[-1])
            test.assertLess(len(staff), len(change) + shapeanim.ROOM)


@unittest.skipUnless(SL, "needs DSUN_SL, Shattered Lands' folder")
class Pictures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        objects = read(SL, "SEGOBJEX.GFF")
        cls.objects = {**objects, **beastforms.sl_chunks(objects)}
        spritegear.set_palette(list(art.palette_colours(read(SL, "GPLDATA.GFF")["PAL ", art.PORTRAIT_PALETTE])))
        cls.made = shapeanim.chunks(cls.objects)

    def test_every_druid_into_every_beast(self):
        for figure in shapeanim.FIGURES:
            for beast in beastforms.SL_FORMS:
                n = shapeanim.picture(figure, beast)
                with self.subTest(figure=figure, beast=beast):
                    self.assertLess(len(self.made["BMP ", n]), 45000)
                    self.assertIn(("BMP ", n + 1), self.made)
                    self.assertEqual(len(steps(self.made["SCMD", n])), shapeanim.BACK_LAST + 1)
        self.assertFalse(set(self.made) & set(self.objects))

    def test_it_begins_with_the_weapon_in_hand(self):
        pictures = shapeanim.party(self.objects)
        for figure in shapeanim.FIGURES:
            begun(self, self.made, figure, lambda gear, figure=figure: pictures.build(figure, False, gear, (), role=shapeanim.ROLE), {})

    def test_the_copy_is_armed_in_place(self):
        """And only where something is new: the game loads those pictures again."""
        staff = shapeanim.party(self.objects).build(300, False, STAFF, (), role=shapeanim.ROLE)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "COPY.GFF")
            icons.write_objects(find_file(SL, "SEGOBJEX.GFF"), path)
            copy = gff.CopyIndex(path)
            copy.refresh()
            self.assertCountEqual(shapeanim.dress(copy, 300, staff), [shapeanim.picture(300, beast) for beast in beastforms.SL_FORMS])
            self.assertEqual(shapeanim.dress(copy, 300, staff), [])

    def test_it_ends_as_the_beast_stands(self):
        for beast in beastforms.SL_FORMS:
            walk, _ = shapeanim.beast_look(self.objects, beast).shown
            last = shapeanim.rows(self.made["BMP ", shapeanim.picture(300, beast)])[-1]
            self.assertEqual(last, [[None] * (len(row) % 2) + row for row in walk[2]])


@unittest.skipUnless(SL and WAKE, "needs DSUN_SL and DSUN_WOTR, both games' folders")
class WakePictures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        objects = read(WAKE, "OBJEX.GFF")
        cls.resources = read(WAKE, "RESOURCE.GFF")
        cls.resources.update(ravfigures.resource_chunks(cls.resources))  # (the drake the mod's copy of it has)
        cls.objects = {**objects, **beastforms.from_files(objects, SL)}
        cls.made = shapeanim.from_files(cls.objects, SL, WAKE)

    def test_every_druid_into_every_beast(self):
        steady = {n for n, _ in ravitems.stable_colours(self.resources, ravitems.region_palettes(WAKE))}
        for figure in shapeanim.FIGURES:
            for beast in beastforms.WAKE_FORMS:
                n = shapeanim.picture(figure, beast)
                with self.subTest(figure=figure, beast=beast):
                    self.assertLess(len(self.made["BMP ", n]), 45000)
                    self.assertIn(("CBMP", n), self.made)
                    used = {p for frame in shapeanim.rows(self.made["BMP ", n]) for row in frame for p in row} - {None}
                    own = {p for bank in ("BMP ", "CBMP") for frame in shapeanim.rows(self.resources[bank, 11006])
                           for row in frame for p in row} if beast == "fire drake" else set()
                    self.assertLessEqual(used, steady | own)
        self.assertFalse(set(self.made) & (set(self.objects) | set(self.resources)))

    def test_it_begins_with_the_weapon_in_hand(self):
        sources = ravdress.Sources.from_files(SL, WAKE)
        for figure in shapeanim.FIGURES:
            begun(self, self.made, figure, lambda gear, figure=figure: sources.pictures(figure, shapeanim.ROLE, gear)[0], shapeanim.DUST)

    def test_it_ends_as_the_beast_stands(self):
        """On the same foot point as its own picture sideways: the drake's faces west and is turned round, but not the point."""
        for beast, form in beastforms.WAKE_FORMS.items():
            theirs = self.resources if beast == "fire drake" else self.objects
            n = shapeanim.picture(300, beast)
            walks = shapeanim.rows(theirs["BMP ", form.picture], beast == "fire drake")
            frame, (x, y) = stance(theirs["SCMD", form.script], form.stances[shapeanim.FACES], walks)
            changes = shapeanim.rows(self.made["BMP ", n])
            last, (middle, foot) = stance(self.made["SCMD", n], shapeanim.OUT_LAST, changes)
            walk, rows = walks[frame], changes[last]
            with self.subTest(beast):
                self.assertEqual(form.stood[:3], (frame, x, y))
                self.assertEqual({(i - middle, j - foot, p) for j, row in enumerate(rows) for i, p in enumerate(row) if p},
                                 {(i - x, j - y, p) for j, row in enumerate(walk) for i, p in enumerate(row) if p})


if __name__ == "__main__":
    unittest.main()
