"""Figures that move while they stand (dsloader/idle.py): the wyvern's wings, people's breath, on Dark Sun Recompiled only."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import beastforms, gff, icons, idle, launch, ravager, sprites
from dsloader.files import find_file

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


def step(frame, flags, dx=0):
    return bytes((frame, 5, flags, dx & 0xFF, 0, 4, 9, 0))


def person():
    """A script of four stances (steps 0 to 3), a walk toward us (4, 5) and a blow that ends in the stance (6, 7)."""
    slots = [0] * idle.SLOTS
    slots[0], slots[8], slots[16], slots[24], slots[17], slots[19] = 0, 1, 2, 3, 4, 6
    foot = idle.FOOT
    made = [step(1, foot | idle.END), step(2, foot | idle.END), step(0, foot | idle.END),
            step(2, foot | idle.END | idle.MIRROR), step(4, foot, 1), step(5, foot | idle.END, 1),
            step(3, foot | idle.FIGHTING), step(0, foot | idle.END)]
    return struct.pack(f"<{idle.SLOTS}H", *slots) + b"".join(made)


def picture():
    return sprites.encode_frames([[[129 + i] * 9 for i in range(20)] for _ in range(12)])


class Engines(unittest.TestCase):
    def test_only_the_recompiled_program_has_them(self):
        names = {idle.SKIP, *idle.PATCH_NAMES}
        with mock.patch.object(launch, "RECOMPILED_NOW", None), mock.patch.object(launch, "recompiled_program", lambda s: None):
            self.assertTrue(idle.held({}))
            self.assertLessEqual(names, set(ravager.skipped({})))
        with mock.patch.object(launch, "RECOMPILED_NOW", "dsun"):
            self.assertFalse(idle.held({}))
            self.assertFalse(names & set(ravager.skipped({})))

    def test_every_patch_is_in_the_list(self):
        self.assertEqual({p.name for wake in (False, True) for p in idle.patches(wake)}, idle.PATCH_NAMES)


class Scripts(unittest.TestCase):
    def setUp(self):
        self.picture, places, loops = idle.breathing(picture(), person())
        self.script = idle.idling(person(), places, loops)
        self.slots, self.made = struct.unpack_from(f"<{idle.SLOTS}H", self.script), idle.steps(self.script)

    def test_a_stance_goes_round_through_frames_the_picture_has(self):
        for facing in (idle.AWAY, idle.EAST, idle.TOWARD, idle.WEST):
            loop = idle.sequence(self.slots, self.made, facing)
            self.assertEqual(len(loop), 1)  # (every step of it is an end step, for a blow that waits for the figure)
            at, frames = loop[0], []
            while not self.made[at][2] & idle.JUMP:
                self.assertEqual(self.made[at][2] & (idle.END | idle.IDLE), idle.END | idle.IDLE)
                self.assertEqual(bool(self.made[at][2] & idle.MIRROR), facing == idle.WEST)
                self.assertLess(self.made[at][0], idle.frame_count(self.picture))
                frames.append(self.made[at][0])
                at += 1
            self.assertEqual((self.made[at][0], len(frames)), (loop[0], 4))
            self.assertEqual(frames[1], frames[3])

    def test_a_walk_and_a_blow_end_in_the_stance(self):
        for slot in (17, 19):
            at = self.slots[slot]
            for _ in range(9):
                at = self.made[at][0] if self.made[at][2] & idle.JUMP else at + 1
            self.assertEqual(idle.facing(self.made, at), 2)
        self.assertEqual([idle.facing(self.made, self.slots[slot]) for slot in (0, 8, 16, 24)], [0, 1, 2, 3])

    def test_a_script_without_them_says_nothing_of_the_facing(self):
        self.assertIsNone(idle.facing(idle.steps(person()), 2))


@unittest.skipUnless(SL and WOTR, "both games' files")
class Copies(unittest.TestCase):
    """The Loader's copies of the figures' files, for a start of the recompiled program and for DOSBox's."""
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.copies, cls.folders = {}, {}
        for moving in (False, True):
            to = cls.folders[moving] = os.path.join(folder.name, str(moving))
            os.mkdir(to)
            sl, wake = os.path.join(to, icons.OBJECTS_FILE), os.path.join(to, ravager.OBJECTS_COPY)
            icons.write_objects(find_file(SL, icons.OBJECTS_FILE), sl, {idle.SKIP: moving})
            ravager.write_objects(WOTR, wake, frozenset() if moving else frozenset({idle.SKIP}), SL)
            cls.copies[False, moving], cls.copies[True, moving] = (gff.read_gff(Path(f).read_bytes()) for f in (sl, wake))

    def test_a_dosbox_start_has_none_of_it(self):
        for wake in (False, True):
            self.assertFalse(idle.breathes(self.copies[wake, False]))
            self.assertTrue(idle.breathes(self.copies[wake, True]))

    def test_every_figure_has_the_frames_its_script_names(self):
        for wake in (False, True):
            objects, still = self.copies[wake, True], self.copies[wake, False]
            moving = 0
            for (kind, number), data in objects.items():
                if wake and kind == "SCMD":
                    pairs = [(number, number)]
                elif not wake and kind == "OJFF" and len(data) >= 16 and number not in sprites.PARTY_CREATURES:
                    # (the ready-made party's: the Loader gives them the party's pictures on the map)
                    pairs = [struct.unpack_from("<HH", data, 12)]
                else:
                    continue
                for picture, script in pairs:
                    made = idle.steps(objects.get(("SCMD", script), b""))
                    if ("BMP ", picture) not in objects or not any(s[2] & idle.IDLE for s in made):
                        continue
                    moving += 1
                    self.assertLessEqual(len(made), 256)
                    frames = idle.frame_count(objects["BMP ", picture])
                    for s in made:
                        if s[2] & idle.IDLE:
                            self.assertLess(s[0], frames, (wake, picture, script))
                    self.assertGreaterEqual(frames, idle.frame_count(still["BMP ", picture]), (wake, picture))
            self.assertGreater(moving, 150)
            self.assertFalse(any(objects["BMP ", n] != still["BMP ", n] for n in idle.STILL[wake] if ("BMP ", n) in still))

    def test_the_party_breathes_dressed_or_not(self):
        for wake in (False, True):
            objects = self.copies[wake, True]
            for number in idle.party_pictures(objects, wake):
                self.assertGreaterEqual(idle.frame_count(objects["BMP ", number]), 21, (wake, number))

    def test_a_druid_takes_the_beasts_own_scripts(self):
        for moving in (False, True):
            for wake in (False, True):
                shown = beastforms.shown(self.folders[moving], wake)
                self.assertEqual(set(shown), {"jaguar", "wyvern", "mastyrial"} | ({"fire drake"} if wake else set()))
                shown.pop("fire drake", None)  # (its picture and script are in another of the game's files)
                for name, form in shown.items():
                    if not moving:
                        self.assertEqual(form, (beastforms.WAKE_FORMS if wake else beastforms.SL_FORMS)[name])
                    made = idle.steps(self.copies[wake, moving]["SCMD", form.script])
                    self.assertEqual([idle.facing(made, at) for at in form.stances], [0, 1, 2, 3] if moving else [None] * 4)


if __name__ == "__main__":
    unittest.main()
