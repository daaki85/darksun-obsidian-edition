"""The beasts a druid turns into (dsloader/beastforms.py): their pictures and scripts in both games."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, beastforms, gff, icons, idle, ravager, ravdress, ravfigures, ravitems, shapeanim
from dsloader.files import find_file

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


def read(folder, name):
    return gff.read_gff(Path(find_file(folder, name)).read_bytes())


def frames(bank):
    return [art.decode_frame(bank, i)[2] for i in range(struct.unpack_from("<H", bank, 4)[0])]


def steps(script):
    first = 2 * ravdress.SLOTS
    return [script[at:at + ravdress.STEP] for at in range(first, len(script), ravdress.STEP)]


def bank(size):
    return beastforms.sprites.encode_frames([[[129] * (4 + i)] * 6 for i in range(size)])


class Scripts(unittest.TestCase):
    def test_a_missing_frame_stands_and_a_missing_body_is_none(self):
        slots = [0] * ravdress.SLOTS
        slots[5], slots[beastforms.FALLEN] = 1, 3
        data = struct.pack(f"<{ravdress.SLOTS}H", *slots) + b"".join(
            bytes(s) for s in ((1, 0, 2, 0, 0, 0, 0, 0), (10, 0, 32, 0, 0, 0, 0, 0), (2, 0, 2, 0, 0, 0, 0, 0),
                               (13, 0, 34, 0, 0, 0, 0, 0)))
        walk, fight = bank(3), bank(9)
        made = beastforms.script(data, walk, fight)
        self.assertEqual(struct.unpack_from("<H", made, 2 * beastforms.FALLEN)[0], ravdress.WR_NONE)
        self.assertEqual([(s[0], s[2]) for s in steps(made)], [(1, 2), (2, 0), (2, 2), (1, 2)])
        self.assertEqual([s[5:7] for s in steps(made)], [bytes((2, 6)), bytes((3, 6)), bytes((3, 6)), bytes((2, 6))])

    def test_a_pair_goes_by_turns(self):
        made = beastforms.recoloured(beastforms.sprites.encode_frames([[[7, 7, None], [7, 7, 8]]]), {7: (1, 2), 8: 9})
        self.assertEqual(art.decode_frame(made, 0)[2], [[1, 2, None], [2, 1, 9]])

    def test_a_number_already_taken_leaves_them_all_out(self):
        self.assertEqual(beastforms.sl_chunks({("SCMD", beastforms.JAGUAR): b""}), {})
        self.assertEqual(beastforms.wake_chunks({("CBMP", beastforms.JAGUAR): b""}), {})

    def test_the_jaguar_needs_no_other_game(self):
        made = beastforms.wake_chunks({})
        self.assertEqual(set(beastforms.forms(made, True)), {"jaguar", "fire drake"})
        self.assertEqual(set(beastforms.forms(beastforms.sl_chunks({}), False)), {"jaguar"})
        self.assertEqual(set(beastforms.shown("no such folder", True)), {"fire drake"})


@unittest.skipUnless(SL and WOTR, "DSUN_SL and DSUN_WOTR not set")
class Games(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sl = read(SL, icons.OBJECTS_FILE)
        cls.made = beastforms.from_files({}, SL)
        resources = read(WOTR, ravager.RESOURCE_FILE)
        cls.resources = resources
        cls.steady = {n for n, _ in ravitems.stable_colours(resources, ravitems.region_palettes(WOTR))}

    def banks(self, name):
        number = beastforms.WAKE_FORMS[name].picture
        return self.made["BMP ", number], self.made["CBMP", number], self.made["SCMD", number]

    def test_every_frame_is_the_games_own_in_wakes_steady_colours(self):
        for name in beastforms.COLOURS:
            theirs = beastforms.SL_FORMS[name].picture
            for i, mine in enumerate(self.banks(name)[:2]):
                for old, new in zip(frames(self.sl["BMP ", theirs + i]), frames(mine), strict=True):
                    self.assertEqual([[p is None for p in r] for r in old], [[p is None for p in r] for r in new])

    def test_wake_changes_none_of_the_colours_and_no_figure_is_flat(self):
        for name in (*beastforms.COLOURS, "jaguar"):
            for part in self.banks(name)[:2]:
                for i, rows in enumerate(frames(part)):
                    used = {p for r in rows for p in r if p is not None}
                    self.assertLessEqual(used, self.steady, (name, i))
                    self.assertGreaterEqual(len(used), 10, (name, i))

    def test_scripts_name_only_frames_the_figures_have(self):
        for name in (*beastforms.COLOURS, "jaguar"):
            walk, fight, script = self.banks(name)
            for step in steps(script):
                self.assertLess(step[0], len(frames(fight if step[2] & ravdress.WR_FIGHTING else walk)), name)

    def test_the_numbers_are_free_in_both_games(self):
        for folder in (SL, WOTR):
            for path in Path(folder).glob("*.GFF"):
                try:
                    chunks = gff.read_gff(path.read_bytes())
                except gff.GffError:
                    continue
                taken = {n for k, n in chunks if k in ("BMP ", "CBMP", "SCMD")}
                self.assertFalse(taken & set(range(beastforms.JAGUAR, beastforms.MASTYRIAL_FORM + 2)), path.name)

    def test_the_fire_drake_is_whole_in_wakes_own_file(self):
        number = beastforms.WAKE_FORMS["fire drake"].picture
        self.assertTrue(all((kind, number) in self.resources for kind in ("BMP ", "CBMP", "SCMD")))

    def test_the_copies_have_every_form(self):
        """As the games have them stand. (Where the figures move at rest: test_idle.py.)"""
        with tempfile.TemporaryDirectory() as folder:
            done = ravager.write_objects(WOTR, os.path.join(folder, "OBJEX2.GFF"), frozenset({idle.SKIP}), SL)
            self.assertIn(beastforms.SKIP, done)
            copy = gff.read_gff(Path(folder, "OBJEX2.GFF").read_bytes())
            self.assertEqual(beastforms.forms(copy, True), beastforms.WAKE_FORMS)
            drake = ravfigures.resource_chunks(self.resources)
            for name, form in beastforms.WAKE_FORMS.items():
                self.stood(drake if name == "fire drake" else copy, form, True)
            icons.write_objects(find_file(SL, icons.OBJECTS_FILE), os.path.join(folder, "OBJECTS.GFF"), {idle.SKIP: False})
            copy = gff.read_gff(Path(folder, "OBJECTS.GFF").read_bytes())
            self.assertEqual(beastforms.forms(copy, False), beastforms.SL_FORMS)
            for form in beastforms.SL_FORMS.values():
                self.stood(copy, form, False)

    def stood(self, chunks, form, wake):
        """FORM.stood is what its script's step sideways has: a frame stands on its bottom's middle, but for the sequel's
        steps with the flag 40h, which stand on the point they name."""
        frame, _, flags, _, _, x, y, _ = steps(chunks["SCMD", form.script])[form.stances[1]]
        picture = shapeanim.rows(chunks["BMP ", form.picture])[frame]
        wide, high = len(picture[0]), len(picture)
        self.assertEqual(form.stood, (frame, *((x, y) if wake and flags & 0x40 else (wide // 2, high)), wide, high))


if __name__ == "__main__":
    unittest.main()
