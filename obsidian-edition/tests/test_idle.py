"""Figures that move while they stand (dsloader/idle.py): the wyvern's wings, people's breath, on Dark Sun Recompiled only."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import beastforms, gff, icons, idle, idlerounds, launch, ravager, sprites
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
            rounds, at = [], loop[0]
            self.assertTrue(self.made[at + 1][2] & idle.JUMP)  # (a moment's stand, and then one of four rounds)
            for at in range(loop[0] + 2, loop[0] + 34, 8):
                frames = []
                while not self.made[at][2] & idle.JUMP:
                    self.assertEqual(self.made[at][2] & (idle.END | idle.IDLE), idle.END | idle.IDLE)
                    self.assertEqual(bool(self.made[at][2] & idle.MIRROR), facing == idle.WEST)
                    self.assertLess(self.made[at][0], idle.frame_count(self.picture))
                    frames.append((self.made[at][0], self.made[at][1]))
                    at += 1
                self.assertEqual(self.made[at][0], loop[0] + 2)
                rounds.append(tuple(frames))
            self.assertEqual(len(set(rounds)), 4)

    def test_a_walk_and_a_blow_end_in_the_stance(self):
        for slot in (17, 19):
            at = self.slots[slot]
            for _ in range(9):
                at = self.made[at][0] if self.made[at][2] & idle.JUMP else at + 1
            self.assertEqual(idle.facing(self.made, at), 2)
        self.assertEqual([idle.facing(self.made, self.slots[slot]) for slot in (0, 8, 16, 24)], [0, 1, 2, 3])

    def test_a_script_without_them_says_nothing_of_the_facing(self):
        self.assertIsNone(idle.facing(idle.steps(person()), 2))


class Saved(unittest.TestCase):
    """A game saved before all this: its people stand on the game's own steps until idle.Waker looks."""
    DS = 0x100

    def setUp(self):
        self.memory = memory = bytearray(0x20000)

        class Guest:
            @staticmethod
            def read(at, size):
                return bytes(memory[at:at + size])

            @staticmethod
            def write(at, data):
                memory[at:at + len(data)] = data
        self.gd = SimpleNamespace(guest=Guest, ds=self.DS)
        self.picture, places, loops = idle.breathing(picture(), person())
        self.script = idle.idling(person(), places, loops)

    def figure(self, waker, n, script, step, first=0x10, shown=7000):
        things, size, at, picture_at, _ = waker.PLACES[waker.wake]
        where = self.DS * 16 + things + n * size
        self.memory[where] = first
        struct.pack_into("<hB", self.memory, where + at, script, step)
        struct.pack_into("<H", self.memory, where + picture_at, shown)
        return where, where + at

    def loops(self):
        slots = struct.unpack_from(f"<{idle.SLOTS}H", self.script)
        return {f: idle.sequence(slots, idle.steps(self.script), f)[0] for f in (idle.AWAY, idle.EAST, idle.TOWARD, idle.WEST)}

    def waker(self, wake, objects):
        waker = idle.Waker(self.gd, wake)
        waker.learn(objects)
        return waker

    def test_each_stance_goes_on_in_its_own_loop(self):
        goes, made = idle.stood(idle.steps(self.script)), idle.steps(self.script)
        self.assertEqual(idle.stood(idle.steps(person())), {})
        for old, stance in ((0, idle.AWAY), (1, idle.EAST), (2, idle.TOWARD), (3, idle.WEST)):
            with self.subTest(stance=stance):
                self.assertEqual(made[goes[old]][0], idle.steps(person())[old][0])
                self.assertTrue(made[goes[old]][2] & idle.IDLE)

    def test_wake_sets_going_those_at_rest_alone(self):
        waker = self.waker(True, {("SCMD", 7000): self.script})
        rest = self.figure(waker, 0, -7000, 2)
        others = [self.figure(waker, 1, -7000, 2, 0x11), self.figure(waker, 2, -7000, 2, 0xFF),
                  self.figure(waker, 3, -7000, 4), self.figure(waker, 4, -31, 2)]
        before = [bytes(self.memory[w:w + 37]) for w, _ in others]
        self.assertEqual(waker.update(), 1)
        self.assertEqual(struct.unpack_from("<hB", self.memory, rest[1]), (-7000, idle.stood(idle.steps(self.script))[2]))
        self.assertTrue(self.memory[rest[0]] & waker.RUNNING)
        self.assertEqual([bytes(self.memory[w:w + 37]) for w, _ in others], before)
        self.assertEqual(waker.update(), 0)  # (not before a second has passed)
        waker.next = 0.0
        self.assertEqual(waker.update(), 0)

    def test_shattered_lands_gives_them_our_script_for_the_games(self):
        ours = idle.SCRIPTS
        waker = self.waker(False, {("SCMD", 174): person(), ("SCMD", ours): self.script,
                                   ("OJFF", 9): bytes(12) + struct.pack("<HH", 7000, ours)})
        slot = self.DS * 16 + waker.PLACES[False][4] + 9 * 3
        struct.pack_into("<BH", self.memory, slot, 2, 174)
        loaded, left, other = (self.figure(waker, 0, 3, 2), self.figure(waker, 1, -174, 0), self.figure(waker, 2, 3, 2, shown=6))
        self.assertEqual(waker.update(), 2)
        goes = idle.stood(idle.steps(self.script))
        self.assertEqual(struct.unpack_from("<hB", self.memory, loaded[1]), (-ours, goes[2]))
        self.assertEqual(struct.unpack_from("<hB", self.memory, left[1]), (-ours, goes[0]))
        self.assertEqual(struct.unpack_from("<hB", self.memory, other[1]), (3, 2))  # (a picture that has no breath)
        self.assertEqual(self.memory[slot], 1)

    def test_a_dosbox_copy_wakes_nobody(self):
        waker = self.waker(True, {("SCMD", 7000): person(), ("BMP ", 7000): picture()})
        self.figure(waker, 0, -7000, 2)
        self.assertEqual(waker.update(), 0)

    def test_in_dosbox_one_saved_on_a_new_frame_stands_as_it_did(self):
        """Such a picture has no such frame there: the figure was drawn as nobody until it next moved."""
        ours, count = idle.steps(self.script), idle.frame_count(picture())
        for wake, number in ((True, 7000), (False, idle.SCRIPTS + 7000), (False, 174)):
            waker = self.waker(wake, {("SCMD", number): person(), ("BMP ", 7000): picture()})
            new = {(idle.facing(ours, n), s[0]): n for n, s in enumerate(ours) if s[2] & idle.IDLE and s[0] >= count}
            new = [(step, frame) for (_, frame), step in new.items()]
            self.assertEqual(len(new), 8)  # (half a breath and a full one, on each side)
            for n, (step, frame) in enumerate(new):
                where, _ = self.figure(waker, n, -number, step)
                self.memory[where + waker.FRAME + wake] = frame
            standing, _ = self.figure(waker, 20, -number, 2)
            self.assertEqual(waker.update(), len(new))
            things, size, at, _, _ = waker.PLACES[wake]
            for n, (step, _) in enumerate(new):
                where = self.DS * 16 + things + n * size
                self.assertEqual(struct.unpack_from("<hB", self.memory, where + at), (-number, idle.facing(ours, step)))
                self.assertEqual(self.memory[where], 0x11)
            self.assertEqual(self.memory[standing], 0x10)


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

    def test_dosbox_has_the_scripts_a_save_names(self):
        """Shattered Lands' of ours, each the game's own there; the rest of DOSBox's copies as without all this."""
        moving, still = self.copies[False, True], self.copies[False, False]
        ours = {n for kind, n in moving if kind == "SCMD" and n >= idle.SCRIPTS}
        self.assertEqual({n for kind, n in still if kind == "SCMD" and n >= idle.SCRIPTS}, ours)
        for n in ours:
            self.assertIn(still["SCMD", n], [data for (kind, m), data in still.items() if kind == "SCMD" and m < idle.SCRIPTS])
        self.assertEqual(idle.chunks(self.copies[True, False], True, True), {})

    def test_the_numbers_a_save_keeps_are_free_and_fit(self):
        """Shattered Lands' scripts of ours: past every one of the game's, and in the save's signed word."""
        still = self.copies[False, False]
        ours = {n for kind, n in self.copies[False, True] if kind == "SCMD" and n >= idle.SCRIPTS}
        self.assertGreater(len(ours), 40)
        self.assertLess(max(ours), 0x8000)
        self.assertTrue(all(("BMP ", n - idle.SCRIPTS) in still for n in ours))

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

    def test_nobody_is_left_standing(self):
        """Each figure whose stances can move at all does: one whose script grew past what a step can count stood still, and
        nothing said so."""
        for wake in (False, True):
            objects, still, able = self.copies[wake, True], self.copies[wake, False], set()
            drawn = {struct.unpack_from("<H", d, 12)[0]: struct.unpack_from("<H", d, 14)[0] for (kind, _), d in sorted(still.items())
                     if kind == "OJFF" and len(d) >= 16}
            for figure in (*idle.beasts(still, wake), *idle.people(still, wake)):
                number = figure.wake if wake else figure.sl
                script = still.get(("SCMD", number if wake else drawn.get(number)))
                if script and ("BMP ", number) in still:
                    try:
                        _, places, loops = figure.move(still["BMP ", number], script)
                        idle.stances(script, places, loops, 0)
                    except (ValueError, IndexError, struct.error):
                        continue  # (a spell's light, which moves already)
                    able.add(number)
            moving = {n for (kind, n), data in objects.items() if kind == "SCMD" and any(s[2] & idle.IDLE for s in idle.steps(data))}
            shown = {struct.unpack_from("<H", d, 12)[0] for (kind, _), d in objects.items()
                     if kind == "OJFF" and len(d) >= 16 and struct.unpack_from("<H", d, 12 if wake else 14)[0] in moving}
            self.assertGreater(len(able), 100)
            self.assertEqual(able - moving - shown, set(), wake)

    def test_chance_goes_to_steps_that_are_there(self):
        """And no wait of a figure at rest is one the game counts ten times (above 99)."""
        for wake in (False, True):
            chances = 0
            for (kind, number), data in self.copies[wake, True].items():
                made = idle.steps(data) if kind == "SCMD" else []
                for at, s in enumerate(made):
                    if s[2] & idle.IDLE:
                        self.assertLessEqual(s[1], idlerounds.LONGEST, (wake, number, at))
                    bits = s[idlerounds.CHANCE] if s[2] & idle.JUMP else 0
                    chances += bool(bits)
                    for more in {n & bits for n in range(bits + 1)} if bits else ():
                        self.assertFalse(made[s[0] + more][2] & idle.JUMP, (wake, number, at))
            self.assertGreater(chances, 1000)

    def test_a_maps_own_people_move_too(self):
        """areas.install adds a map's people to a copy already gone over, and has it gone over again."""
        for wake in (False, True):
            objects = dict(self.copies[wake, True])
            self.assertEqual(idle.again(objects, wake), {})
            stock = self.copies[wake, False]
            who = next(p for p in idle.people(stock, wake) if (p.wake if wake else p.sl) not in idle.LARGE[wake])
            theirs = stock["OJFF", next(n for (k, n), d in stock.items() if k == "OJFF" and len(d) >= 16
                                        and struct.unpack_from("<H", d, 12)[0] == (who.wake if wake else who.sl))]
            script = who.wake if wake else struct.unpack_from("<H", theirs, 14)[0]
            objects.update({("OJFF", 9990): theirs[:12] + struct.pack("<HH", 9990, 9990) + theirs[16:],
                            ("BMP ", 9990): stock["BMP ", who.wake if wake else who.sl], ("SCMD", 9990): stock["SCMD", script]})
            objects.update(idle.again(objects, wake))
            number = 9990 if wake else struct.unpack_from("<H", objects["OJFF", 9990], 14)[0]
            made = [s for s in idle.steps(objects["SCMD", number]) if s[2] & idle.IDLE]
            self.assertTrue(made)
            self.assertLess(max(s[0] for s in made), idle.frame_count(objects["BMP ", 9990]))

    def test_a_map_brings_a_copy_no_more_than_its_own_people_need(self):
        """In DOSBox's copy a number for the script of the map's own man; in a file that was not gone over, nothing."""
        with open(find_file(SL, icons.OBJECTS_FILE), "rb") as f:
            stock = gff.read_gff(f.read())
        held = self.copies[False, False]
        number = next(p.sl for p in idle.people(held, False) if ("SCMD", idle.SCRIPTS + p.sl) in held and p.sl not in idle.LARGE[False])
        man = next(d for (k, _), d in held.items() if k == "OJFF" and len(d) >= 16 and struct.unpack_from("<H", d, 12)[0] == number)
        theirs = {("OJFF", 9990): man[:12] + struct.pack("<H", 9990) + man[14:], ("BMP ", 9990): held["BMP ", number]}
        self.assertEqual(set(idle.again({**held, **theirs}, False)), {("SCMD", idle.SCRIPTS + 9990)})
        self.assertEqual(idle.again({**stock, **theirs}, False), {})
        self.assertEqual(idle.again(self.copies[True, False], True), {})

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
