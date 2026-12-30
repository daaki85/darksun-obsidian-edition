"""Figures that move while they stand (dsloader/idle.py): the wyvern's wings, people's breath, on Dark Sun Recompiled only."""
import itertools
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import (arenabox, art, beastforms, celgor, classoutfits, dosboxx, gff, icons, idle, idlepeople, idlerounds, idlewhole, launch, picturelimit, ravager,
                      ravdress, shapeanim, sprites)
from dsloader.files import find_file

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as x86
except ImportError:
    Uc = None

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


def parts(picture, frame):
    """How many separate parts what is drawn in a FRAME of PICTURE has."""
    rows = art.decode_frame(picture, frame)[2]
    return len(idlewhole.parts({(x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot is not None}))


def picture():
    return sprites.encode_frames([[[129 + i] * 9 for i in range(20)] for _ in range(12)])


class Engines(unittest.TestCase):
    def test_only_the_recompiled_program_has_them(self):
        names = {idle.SKIP, *idle.PATCH_NAMES, *ravager.RECOMPILED_ONLY}
        with mock.patch.object(launch, "RECOMPILED_NOW", None), mock.patch.object(launch, "recompiled_program", lambda s: None):
            self.assertTrue(idle.held({}))
            self.assertLessEqual(names, set(ravager.skipped({})))
        with mock.patch.object(launch, "RECOMPILED_NOW", "dsun"):
            self.assertFalse(idle.held({}))
            self.assertFalse(names & set(ravager.skipped({})))

    def test_a_program_without_the_sequel_leaves_dosbox_its_own_files(self):
        """Dark Sun Recompiled found, or named on the command line, but with no Wake of the Ravager in it: DOSBox-X or
        GOG's DOSBox starts the game, so nothing that is Dark Sun Recompiled's alone goes in (the click that ends a
        voice showed a second pointer there, Codex's review of 3.0.1)."""
        names = {idle.SKIP, *idle.PATCH_NAMES, *ravager.RECOMPILED_ONLY}
        for named in (None, "dsun"):
            for engine in (dosboxx.DOSBOX_X, dosboxx.GOG):
                with self.subTest(named=named, engine=engine), tempfile.TemporaryDirectory() as folder:
                    for file in ("DSUN.EXE", "dosbox_darksun2.conf", "DOSBOX/DOSBox.exe"):
                        os.makedirs(os.path.dirname(os.path.join(folder, file)), exist_ok=True)
                        open(os.path.join(folder, file), "wb").close()
                    given = []

                    def prepare(_game, _dos, settings, *_):
                        given.append(ravager.skipped(settings))
                        return "enough"
                    with mock.patch.object(launch, "RECOMPILED_NOW", named), \
                            mock.patch.object(launch, "recompiled_program", lambda *_: "dsun"), \
                            mock.patch.object(launch, "recompiled_has_sequel", lambda *_: False), \
                            mock.patch.object(dosboxx, "engine", lambda *_: engine), \
                            mock.patch.object(dosboxx, "problem", lambda *_: None), \
                            mock.patch.object(ravager, "prepare", prepare), \
                            self.assertRaisesRegex(launch.LaunchError, "enough"):
                        launch._launch_wotr(folder, {})
                    self.assertLessEqual(names, given[0])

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

    def test_no_sequence_begins_with_a_jump(self):
        """The game draws the first step of what it starts before it goes on: a jump's number for its frame (#1719)."""
        slots, made = list(struct.unpack_from(f"<{idle.SLOTS}H", person())), idle.steps(person())
        slots[3], slots[11], slots[12] = 8, 8, 9  # (a blow of one step for two sides, and one that ends on it)
        made += [step(9, idle.FOOT | idle.FIGHTING | idle.END), step(3, idle.FOOT | idle.FIGHTING), step(9, idle.FOOT | idle.END)]
        script = struct.pack(f"<{idle.SLOTS}H", *slots) + b"".join(made)
        ours = idle.idling(script, *idle.breathing(picture(), script)[1:])
        now, steps = struct.unpack_from(f"<{idle.SLOTS}H", ours), idle.steps(ours)
        for slot in (3, 11, 12):
            self.assertFalse(steps[now[slot]][2] & idle.JUMP)
        self.assertEqual([(steps[now[slot]][0], idle.facing(steps, now[slot])) for slot in (3, 11)], [(9, 0), (9, 1)])

    def test_the_breath_is_the_figures_not_the_frames(self):
        """Empty rows over a figure, or under it, aren't part of it: the head isn't cut, and the feet stay."""
        body = [[n] * 3 for n in range(1, 21)]
        for over, under in ((0, 0), (16, 0), (6, 10)):
            rows = [[None] * 3] * over + body + [[None] * 3] * under
            half, full = idle.breath(rows, over, over + len(body))
            self.assertEqual((half[over - 1:over] + half[over:over + 6], half[-under - 7:]), (rows[over - 1:over] + rows[over:over + 6] if over
                             else rows[:6], rows[-under - 7:]))
            self.assertEqual((full[over:over + 6], full[-under - 7:], len(full)), (body[:6], rows[-under - 7:], len(rows) + 1))

    def test_a_jaguars_frame_is_as_wide_on_both_sides_of_its_foot(self):
        for wide, x, off in ((28, 18, 0), (25, 15, 0), (23, 13, 0), (57, 32, -4), (24, 6, 0)):
            rows, foot = idle.level([[1] * wide], x, off)
            self.assertEqual(len(rows[0]) // 2 - foot, off)
            self.assertEqual(rows[0][foot - x:][:wide], [1] * wide)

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

    def test_one_whose_walk_is_over_stays_where_it_is(self):
        """The save has the last stride's way behind it: the figure goes to the stance, not to that stride again (#1717)."""
        goes, made = idle.stood(idle.steps(self.script)), idle.steps(self.script)
        self.assertEqual(goes[5], self.loops()[idle.TOWARD])
        self.assertTrue(all(made[at][3:5] == b"\0\0" for at in goes.values()))

    def test_one_that_hovers_goes_on_the_way_it_looks(self):
        """Its loops have none of the frames it stood on (#1715)."""
        whole = sprites.encode_frames([[[129 + i] * 20 for i in range(20)] for _ in range(15)])
        made = idle.steps(idle.idling(person(), *idle.flying(whole, person())[1:]))
        goes = idle.stood(made)
        self.assertEqual([idle.facing(made, goes[old]) for old in range(4)], [0, 1, 2, 3])

    def test_a_zombie_drawn_as_a_living_man_stands_still(self):
        """Shattered Lands' share picture 1118 and the game's script with the followers (#1712)."""
        ours = idle.SCRIPTS
        waker = self.waker(False, {("SCMD", 2): person(), ("SCMD", ours): self.script,
                                   ("OJFF", 57): bytes(12) + struct.pack("<HH", 7000, ours),
                                   ("OJFF", 235): bytes(12) + struct.pack("<HH", 7000, 2)})
        man, zombie = self.figure(waker, 0, -2, 2), self.figure(waker, 1, -2, 2)
        for (where, _), who in ((man, 57), (zombie, 235)):
            struct.pack_into("<H", self.memory, where + waker.OBJECT, who)
        self.assertEqual(waker.update(), 1)
        self.assertEqual([struct.unpack_from("<h", self.memory, at)[0] for _, at in (man, zombie)], [-ours, -2])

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
            new = {(idle.facing(ours, n), s[0]): n for n, s in enumerate(ours)
                   if s[2] & idle.IDLE and not s[2] & idle.JUMP and s[0] >= count}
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


class Program:
    """The game's own DSUN.EXE in an emulated CPU, with one figure on a made-up map: what starts the stance of somebody who
    isn't going anywhere, and the step routine. PATCHES: which of idle.py's are in it."""
    BASE, STACK, SCRIPTS, RECORDS, VIEW, END = 0x100, 0x7000, 0x7800, 0x7900, 0x7A00, 0x7FF0
    # (File offsets: what stands ALL of the party and the ONE whose turn it is, the step routine, what it draws with, the calls
    # that have no part in this, and where the segment of the first two starts. DS: the steps of the scripts in memory, their
    # slots, the creatures' records, one's size and its side, the first of those to stand, whose turn it is, what must be on,
    # the draw list, the clock. FAR: a segment, and in it each thing's kind and record, what it does, and the next one)
    GAMES = {
        False: SimpleNamespace(ds=0x4356, all=0x1C3C4, one=0x1BFB6, step=0x256D9, draw=0x24F1F, idle=(0x206BD, 0x22489), cs=0x1AC70,
                               steps=0x6453, slots=0x57CC, records=0x1665, size=0x3A, side=0x38, first=0x4D78, now=0x4979,
                               on=(0xBB6, 0x1F80, 0x1F7E, 0x1F82, 0x11AC), view=0x6690, clock=0x11D6, far=(0x3972, 0xC36, 0x8AA, 0x8B8)),
        True: SimpleNamespace(ds=0x47E0, all=0x1FCD1, one=0x1F414, step=0x29837, draw=0x28B60, idle=(0x23F7A, 0x26043), cs=0x1DE90,
                              steps=0x657A, slots=0x6573, records=0x19C9, size=0x31, side=0x1F, first=0x5AF5, now=0x426D,
                              on=(0xD9C, 0x265A, 0x265B, 0x265C, 0x1437), view=0x67B7, clock=0x145E, far=(0x3F49, 0xC33, 0x8A7, 0x8B5))}

    def __init__(self, wake, script, patches, who=0):
        self.wake, self.who, self.at = wake, who, self.GAMES[wake]
        at, (things, size, field, _, _) = self.at, idle.Waker.PLACES[wake]
        exe = bytearray(Path(find_file(WOTR if wake else SL, "DSUN.EXE")).read_bytes())
        for patch in patches:
            assert exe[patch.offset:patch.offset + len(patch.original)] == patch.original
            exe[patch.offset:patch.offset + len(patch.original)] = patch.replacement
        count, header, table = (struct.unpack_from("<H", exe, n)[0] for n in (6, 8, 24))
        self.header = header * 16
        for n in range(count):
            offset, segment = struct.unpack_from("<HH", exe, table + 4 * n)
            place = self.header + segment * 16 + offset
            struct.pack_into("<H", exe, place, (struct.unpack_from("<H", exe, place)[0] + self.BASE) & 0xFFFF)
        for place in (*at.idle, at.draw):
            exe[place:place + 3] = b"\x31\xC0\xCB"
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.cpu.mem_map(0, 0x200000)
        self.cpu.mem_write(self.BASE * 16, bytes(exe[self.header:self.header + (self.STACK - self.BASE) * 16]))
        self.cpu.hook_add(UC_HOOK_CODE, self.draw, None, self.linear(at.draw), self.linear(at.draw))
        self.ds = self.BASE + at.ds
        self.thing, self.field = self.ds * 16 + things + size * who, field
        for word in at.on:
            self.poke(word, "<B", 1)
        self.view(0, 320, 0, 200)
        self.poke(at.records, "<HH", 0, self.RECORDS)
        self.poke(at.view, "<HH", 0, self.VIEW)
        self.poke(at.slots, "<HH", 0, self.SCRIPTS)
        self.poke(at.steps + 9, "<HHH", 0x100, self.SCRIPTS, (len(script) - 72) // 8)  # (the script is the second in memory)
        self.cpu.mem_write(self.SCRIPTS * 16 + 72, script[:72])
        self.cpu.mem_write(self.SCRIPTS * 16 + 0x100, script[72:])
        self.cpu.mem_write(self.thing, bytes((0x10, who, 0, 100, 0, 100, 0)))
        self.cpu.mem_write(self.thing + field, struct.pack("<h", 1))
        if wake:  # (a figure of one part)
            self.cpu.mem_write(self.thing + 0x21, b"\xFF\xFF")
        segment, kind, does, after = at.far
        self.far = (self.BASE + segment) * 16
        self.cpu.mem_write(self.far + kind + 3 * who, struct.pack("<BH", 2, 1))
        self.cpu.mem_write(self.far + does + 19 * who, struct.pack("<H", 2))
        self.cpu.mem_write(self.far + after + 19 * who, b"\xFF")
        self.poke(at.first, "<H", who)
        self.poke(at.now, "<H", who)
        self.clock, self.shown = 5000, None

    def linear(self, place):
        return place - self.header + self.BASE * 16

    def view(self, *words):
        """What Dark Sun Recompiled says it shows (stepper.asm's VIEW)."""
        self.cpu.mem_write(0x4F4, struct.pack("<4H", *words))

    def poke(self, place, form, *values):
        self.cpu.mem_write(self.ds * 16 + place, struct.pack(form, *values))

    def draw(self, cpu, *_):
        """What the game's own does with a step's record: its frame, its wait, the time, and at rest on an end step."""
        sp = cpu.reg_read(x86.UC_X86_REG_SP)
        where, offset, segment = struct.unpack("<HHH", cpu.mem_read(self.STACK * 16 + sp + 4, 6))
        assert self.ds * 16 + where == self.thing
        frame, wait, flags = cpu.mem_read(segment * 16 + offset, 3)
        self.shown = frame
        cpu.mem_write(self.thing + self.field - 1, bytes((wait,)))
        cpu.mem_write(self.thing + self.field + 7, struct.pack("<I", self.clock))
        if flags & idle.END:
            self.running(False)

    def running(self, on):
        first = self.cpu.mem_read(self.thing, 1)[0]
        self.cpu.mem_write(self.thing, bytes((first & 0xFE | on,)))

    def call(self, routine, *words):
        sp = 0x800
        self.cpu.mem_write(self.STACK * 16 + sp, struct.pack(f"<{2 + len(words)}H", 0, self.END, *words))
        for register, value in ((x86.UC_X86_REG_SS, self.STACK), (x86.UC_X86_REG_SP, sp), (x86.UC_X86_REG_DS, self.ds),
                                (x86.UC_X86_REG_ES, 0), (x86.UC_X86_REG_CS, self.linear(self.at.cs) // 16)):
            self.cpu.reg_write(register, value)
        self.cpu.emu_start(self.linear(routine), self.END * 16, count=100000)
        assert self.cpu.reg_read(x86.UC_X86_REG_SP) == sp + 4, "it didn't come back"

    def look(self, side):
        self.cpu.mem_write(self.RECORDS * 16 + self.at.size + self.at.side, bytes((side,)))

    def stand(self, routine):
        self.call(routine, 0x900)  # (the place for a side, which it leaves 8: nobody goes anywhere)

    def turn(self, routine, ticks):
        """TICKS of the clock (96 a second): the main loop's two calls each. {frame shown: ticks}, in the order seen."""
        seen = []
        for _ in range(ticks):
            self.clock += 1
            self.poke(self.at.clock, "<I", self.clock)
            self.stand(routine)
            self.call(self.at.step, 0, 0, 319, 199, self.who, 0)
            if not seen or seen[-1][0] != self.shown:
                seen.append([self.shown, 0])
            seen[-1][1] += 1
        return seen

    def step(self, to=None):
        if to is not None:
            self.cpu.mem_write(self.thing + self.field + 2, bytes((to,)))
        return self.cpu.mem_read(self.thing + self.field + 2, 1)[0]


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

    def test_none_is_too_large_to_be_drawn(self):
        """Four of the sequel's figures were not there at all, in any program one of them (picturelimit)."""
        for wake, folder, name in ((False, SL, icons.OBJECTS_FILE), (True, WOTR, ravager.OBJECTS_FILE)):
            stock = gff.read_gff(Path(find_file(folder, name)).read_bytes())
            for moving in (False, True):
                large = {key: len(data) for key, data in self.copies[wake, moving].items()
                         if key[0] in picturelimit.KINDS and not picturelimit.fits(data, wake)
                         and picturelimit.fits(stock.get(key, b""), wake)}
                self.assertEqual(large, {}, (wake, moving))

    def test_the_large_ones_breathe_and_lose_nothing_that_is_seen(self):
        stock = ravager.ravfigures.load()["files"]["OBJEX.GFF"]
        for moving in (False, True):
            copy = self.copies[True, moving]
            for number in (914, 1412, 2469, 2470, 7404):
                script, picture = copy["SCMD", number], copy["BMP ", number]
                self.assertEqual(any(step[2] & idle.IDLE for step in idle.steps(script)), moving, number)
                for frame in picturelimit.shown(script, False):
                    drawn = art.decode_frame(picture, frame)[2]
                    self.assertTrue(any(dot is not None for row in drawn for dot in row), (number, frame))
                    if number == 1412 and frame < idle.frame_count(stock["BMP ", number]):
                        self.assertEqual(drawn, art.decode_frame(stock["BMP ", number], frame)[2])

    def test_no_frame_stays_where_the_last_one_stood(self):
        """The games set a figure's place anew only for a step that names another than it has (idle.grounded)."""
        for wake in (False, True):
            copy = self.copies[wake, True]
            drawn = {struct.unpack_from("<HH", data, 12) for (kind, _), data in copy.items() if kind == "OJFF" and len(data) >= 16}
            for number, script in sorted((p, p if wake else s) for p, s in drawn):
                if ("BMP ", number) not in copy or ("SCMD", script) not in copy:
                    continue
                picture = copy["BMP ", number]
                rounds = [step for step in idle.steps(copy["SCMD", script]) if step[2] & idle.IDLE and not step[2] & idle.JUMP]
                if max((step[0] for step in rounds), default=0) >= idle.frame_count(picture):
                    continue  # (the ready-made party's, drawn with the party's own pictures)
                for step in rounds:
                    if not step[2] & idle.FOOT:
                        width, height = idle.frame_size(picture, step[0])
                        self.assertEqual((step[5], step[6]), (width // 2, height), (wake, number, step[0]))

    def test_the_party_in_all_its_gear_is_drawn(self):
        """The largest of the sequel's party, moving: in each of their outfits, armed in both hands and all else on."""
        sources = ravdress.Sources.from_files(SL, WOTR)
        sources.pics.breath = sprites.BREATH
        blade = (2, 1, "magic", 1)
        gear = {"right": blade, "left": (19, 1), "missile": (1, 1), "ammo": (62, 1), "cloak": (108, 1)}
        heaviest = {hand: (44, 4, "magic", 1) for hand in ("right", "left")} | {  # (a half-giant's: a gythka in each hand)
            "helm": (5, 4), "cloak": (65, 4), "missile": (1, 4), "ammo": (62, 4), "lantern": (1, 0)}
        roles = {308: classoutfits.HALF_GIANT_ROLES, 309: classoutfits.HALF_GIANT_ROLES, 313: {}}
        for obj, wear in roles.items():
            for role in (None, *sorted(set(wear.values()))):
                for held in (gear, {**gear, "left": (44, 1)}, heaviest):
                    for picture in sources.pictures(obj, role, held):
                        self.assertLess(len(picture), picturelimit.LIMIT[True], (obj, role))

    def test_a_half_giant_of_the_party_looks_about_too(self):
        """One pose a side in the sequel (idlepeople.party_poses), all of them in Shattered Lands, and the script shows them all."""
        for wake, obj, poses in ((True, 308, 1), (True, 309, 1), (True, 300, idlepeople.POSES), (False, 308, idlepeople.POSES)):
            copy = self.copies[wake, True]
            number = ravdress.party_pictures(copy)[obj] if wake else sprites.picture_ids(obj)[0]
            script = copy["SCMD", number if wake else struct.unpack_from("<H", copy["OJFF", obj], 14)[0]]
            new = sorted(frame for frame in picturelimit.shown(script, False) if frame > sprites.partyweapons.STANDING)
            self.assertEqual(len(new), (2 + poses) * 3, (wake, obj))
            self.assertEqual(new[-1], idle.frame_count(copy["BMP ", number]) - 1)

    def test_a_dosbox_start_has_none_of_it(self):
        for wake in (False, True):
            self.assertFalse(idle.breathes(self.copies[wake, False]))
            self.assertTrue(idle.breathes(self.copies[wake, True]))

    def test_celgor_is_himself_in_both(self):
        """His own picture is known in the copy, whether figures move there or not, and has the frames the steps of the
        Defiler he stands in for name (celgor.own_figure gives that one's place in the area his picture alone)."""
        for moving in (False, True):
            self.assertTrue(celgor.figure_in(Path(self.folders[moving], icons.OBJECTS_FILE).read_bytes()), moving)
            his, stock = (self.copies[False, moving]["BMP ", number] for number in (celgor.FIGURE, celgor.STOCK))
            self.assertEqual(*([idle.frame_size(picture, frame) for frame in range(idle.frame_count(picture))]
                               for picture in (his, stock)), moving)

    def test_dosbox_has_the_scripts_a_save_names(self):
        """Shattered Lands' of ours, each the game's own there; the rest of DOSBox's copies as without all this. (Only the arena's
        Announcer has the same round in both: scenery, as the crowd beside him is.)"""
        moving, still = self.copies[False, True], self.copies[False, False]
        ours = {n for kind, n in moving if kind == "SCMD" and n >= idle.SCRIPTS}
        self.assertEqual({n for kind, n in still if kind == "SCMD" and n >= idle.SCRIPTS}, ours)
        for key in (("SCMD", arenabox.SCRIPT), ("OJFF", arenabox.OBJECT), ("BMP ", arenabox.PICTURE)):
            self.assertEqual(still[key], moving[key])
        for n in ours - {arenabox.SCRIPT}:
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
                        if s[2] & idle.IDLE and not s[2] & idle.JUMP:
                            self.assertLess(s[0], frames, (wake, picture, script))
                    self.assertGreaterEqual(frames, idle.frame_count(still["BMP ", picture]), (wake, picture))
            self.assertGreater(moving, 150)
            self.assertFalse(any(objects["BMP ", n] != still["BMP ", n] for n in idle.STILL[wake] if ("BMP ", n) in still))

    def test_nothing_comes_loose(self):
        """Nobody who stands is shown in a frame of more separate parts than their first: a feeler, a plume, an ear or a mace
        left its figure for a moment (#1739). Fire and water throw sparks and drops."""
        for wake, sparks in ((False, {1077}), (True, {2540, 3955})):
            objects, frames, loose = self.copies[wake, True], 0, []
            drawn = {struct.unpack_from("<H", d, 12)[0]: struct.unpack_from("<H", d, 12 if wake else 14)[0]
                     for (kind, _), d in objects.items() if kind == "OJFF" and len(d) >= 16}
            for number, script in sorted(drawn.items()):
                picture, made = objects.get(("BMP ", number)), idle.steps(objects.get(("SCMD", script), b""))
                if picture is None or number in sparks:
                    continue
                for first in idle.stances(made)[:3]:  # (the fourth is the second, mirrored)
                    stance = itertools.takewhile(lambda step: step[2] & idle.IDLE, made[first:])
                    shown = sorted({step[0] for step in stance if not step[2] & idle.JUMP})
                    if shown[-1] < idle.frame_count(picture):  # (else the ready-made party's script on a picture without them)
                        most = parts(picture, shown[0])
                        loose += [(number, frame) for frame in shown[1:] if parts(picture, frame) > most]
                        frames += len(shown)
            self.assertEqual(loose, [], wake)
            self.assertGreater(frames, 1500)

    def test_nothing_the_party_holds_comes_loose(self):
        """A cahulaks' head hung in the air under the hand, and a bow's end beside the leg (#1739)."""
        pictures, each = sprites.Pictures(gff.read_gff(Path(find_file(SL, "SEGOBJEX.GFF")).read_bytes()), True), 2 + idlepeople.POSES
        cahulaks, bow = (21, 4), (1, 4)
        for obj, held in itertools.product((302, 310, 311), ({"left": cahulaks}, {"right": cahulaks}, {"missile": bow})):
            picture = pictures.build(obj, False, held, ())
            first = idle.frame_count(picture) - 3 * each
            for n, standing in enumerate(sprites.BREATH):
                new = [parts(picture, frame) for frame in range(first + n * each, first + (n + 1) * each)]
                self.assertLessEqual(max(new), parts(picture, standing), (obj, held, standing))

    def test_nobody_is_left_standing(self):
        """Each figure whose stances can move at all does: one whose script grew past what a step can count stood still, and
        nothing said so."""
        for wake in (False, True):
            objects, still, able = self.copies[wake, True], self.copies[wake, False], set()
            stone = idle.still_ones(still, wake)
            drawn = {struct.unpack_from("<H", d, 12)[0]: struct.unpack_from("<H", d, 14)[0] for (kind, who), d in sorted(still.items())
                     if kind == "OJFF" and len(d) >= 16 and who not in stone}
            for figure in (*idle.beasts(still, wake), *idle.people(still, wake)):
                number = figure.wake if wake else figure.sl
                script = still.get(("SCMD", number if wake else drawn.get(number)))
                if number in drawn and script and ("BMP ", number) in still:
                    try:
                        _, places, loops, *_ = figure.move(still["BMP ", number], script)
                        idle.with_rounds(script, places, loops, 0)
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

    def test_the_dead_and_the_stone_stand_still(self):
        """By the figures the finished copies give them: some have the pictures of living people (#1712, #1713)."""
        for wake, who in ((False, (164, 165, 235, 266, 279)), (True, (406, 407, 414, 418, 419, 424, 428, 479, 480, 481, 540))):
            objects = self.copies[wake, True]
            self.assertLessEqual(set(who), idle.still_ones(objects, wake))
            for obj in who:
                picture, script = struct.unpack_from("<HH", objects["OJFF", obj], 12)
                self.assertFalse(any(s[2] & idle.IDLE for s in idle.steps(objects["SCMD", picture if wake else script])), (wake, obj))
        followers = {struct.unpack_from("<H", self.copies[False, True]["OJFF", obj], 14)[0] for obj in (56, 57, 58, 226)}
        self.assertEqual(followers, {idle.SCRIPTS + 1118})

    def test_the_black_mastyrial_in_its_own_colours(self):
        objects = self.copies[False, True]
        picture, script = struct.unpack_from("<HH", objects["OJFF", 295], 12)
        self.assertEqual((picture, script), (2101, idle.SCRIPTS + 2101))
        colours = [{p for n in frames for row in shapeanim.rows(objects["BMP ", picture])[n] for p in row} for frames in
                   (range(15), range(15, 21))]
        self.assertLessEqual(colours[1], colours[0])

    def test_the_wyvern_hovers_in_one_place(self):
        """Its body rises and sinks 3 dots at most in a round, and never goes sideways. (On its way, from the side, it
        jumps up 12 and falls 16.) It rises one at a time. The head and the body between the wings are found by their dots:
        each frame's laid over the one before (a quarter alike at least: from the side a wing covers much of the head)."""
        parts = {idle.AWAY: lambda x, y: abs(x) < 5 and y > 27, idle.TOWARD: lambda x, y: abs(x) < 5 and y < 17,
                 idle.EAST: lambda x, y: x > 18 and y < 28}  # (its head)
        for wake, number in ((False, 1204), (True, 8602)):
            objects = self.copies[wake, True]
            script = objects["SCMD", number if wake else idle.SCRIPTS + number]
            pictures = shapeanim.rows(objects["BMP ", number])
            for slot, part in parts.items():
                beats, drawn = idle.beats(script, slot), []
                self.assertTrue(all(beat[2] & idle.FOOT for beat in beats))
                for beat in beats:
                    drawn.append({(x - beat[5], beat[6] - y): p for y, row in enumerate(pictures[beat[0]])
                                  for x, p in enumerate(row) if p})
                height = [0]
                for before, now in zip(drawn, drawn[1:] + drawn[:1]):
                    head = [at for at in before if part(*at)]
                    same, right, up = max((sum(now.get((x + right, y + up)) == before[x, y] for x, y in head), right, up)
                                          for right in range(-5, 6) for up in range(-18, 19))
                    self.assertGreater(same, len(head) // 4)
                    self.assertLessEqual(abs(up), 1, (wake, slot))
                    self.assertEqual(right, 0, (wake, slot))
                    height.append(height[-1] + up)
                self.assertEqual(height[-1], 0)
                self.assertLessEqual(max(height) - min(height), 3, (wake, slot, height))

    def test_the_beasts_fit_in_each_game(self):
        """A picture past the game's limit is never drawn, a frame's number is a byte, and a longer wait counts ten times."""
        for wake in (False, True):
            objects = self.copies[wake, True]
            for number in (8602 if wake else 1204, 8600):
                picture = objects["BMP ", number]
                self.assertTrue(picturelimit.fits(picture, wake), (wake, number))
                self.assertLess(idle.frame_count(picture), 255)
                script = objects["SCMD", idle.SCRIPTS + number if number == 1204 else number]
                self.assertTrue(all(beat[1] <= 99 for slot in idle.SIDES for beat in idle.beats(script, slot)))

    def test_the_wings_new_drawings_only_name_the_games_own_dots(self):
        """The zip holds places in the wyvern's frames, never a colour; Wake leaves some drawings out, in the same time."""
        beats = idle.wing_beats()
        self.assertEqual(set(beats), {"frames", "away", "toward", "side"})
        for side in ("away", "toward", "side"):
            for beat in beats[side]:
                for y, x, n, sy, sx, dots in beat.get("runs", ()):
                    width, height = beats["frames"][n]
                    self.assertTrue(0 <= sy < height and 0 <= sx and sx + dots <= width)
                    self.assertTrue(0 <= y < beat["size"][1] and x + dots <= beat["size"][0])
        rounds = [[sum(beat[1] for beat in idle.beats(self.copies[wake, True]["SCMD", number], slot)) for slot in parts]
                  for parts in ((idle.AWAY, idle.EAST, idle.TOWARD),)
                  for wake, number in ((False, idle.SCRIPTS + 1204), (True, 8602))]
        self.assertEqual(*rounds)

    def test_the_jaguars_tail_comes_up_bit_by_bit(self):
        """From the front it is behind the body, then its tip shows, half of it, and all: never more than half at once."""
        for wake in (False, True):
            objects = self.copies[wake, True]
            tall = [idle.frame_size(objects["BMP ", 8600], beat[0])[1]
                    for beat in idle.beats(objects["SCMD", 8600], idle.TOWARD)]
            whole = max(tall) - tall[0]
            self.assertGreater(whole, 10)
            self.assertTrue(all(abs(one - two) <= whole / 2 for one, two in zip(tall, tall[1:] + tall[:1])), tall)

    def test_a_maps_jaguar_moves_as_the_druids(self):
        """Under the number its map gives it (#1711)."""
        for wake in (False, True):
            still, objects = self.copies[wake, False], dict(self.copies[wake, True])
            theirs = next(d for (k, _), d in still.items() if k == "OJFF" and len(d) >= 16)
            objects.update({("OJFF", 9990): theirs[:12] + struct.pack("<HH", 9990, 9990) + theirs[16:],
                            ("BMP ", 9990): still["BMP ", 8600], ("SCMD", 9990): still["SCMD", 8600]})
            objects.update(idle.again(objects, wake))
            self.assertEqual(objects["BMP ", 9990], objects["BMP ", 8600])
            self.assertEqual(objects["SCMD", 9990], objects["SCMD", 8600])

    def test_wakes_party_breathes_without_the_other_game(self):
        """Then its pictures are the game's own, with none of the outfits' frames at their end (#1709)."""
        with tempfile.TemporaryDirectory() as folder:
            ravager.write_objects(WOTR, os.path.join(folder, "o.gff"), frozenset(), None)
            objects = gff.read_gff(Path(folder, "o.gff").read_bytes())
        for number in idle.party_pictures(objects, True):
            if ("BMP ", number) not in objects:
                continue  # (the spares)
            slots, made = struct.unpack_from(f"<{idle.SLOTS}H", objects["SCMD", number]), idle.steps(objects["SCMD", number])
            sides = [{s[0] for s in idle.beats(objects["SCMD", number], slot)} for slot in idle.SIDES]
            walks = {made[n][0] for slot in range(idle.FALLEN) if slot % 8 and slots[slot] < len(made)
                     for n in idle.sequence(slots, made, slot)}
            self.assertEqual([len(side) for side in sides], [3, 3, 3])
            self.assertLessEqual(max(map(len, (sides[0] & sides[1], sides[1] & sides[2], sides[2] & sides[0]))), 0)
            self.assertTrue(all(len(side & walks) <= 1 for side in sides), number)  # (the standing frame alone)

    def test_all_that_a_script_plays_goes_the_way_it_did(self):
        """Every sequence of every script, begun or, in a saved game, half played: the same frames and the same way, and then
        the stance of the side it ended on, with no jump for a first step."""
        def play(made, at):
            """The stepper's round, for a figure that is moving."""
            seen = []
            while len(seen) < 300 and at < len(made):
                if made[at][2] & idle.THERE:
                    at = made[at][0]
                seen.append((made[at][0], *made[at][3:5]))
                if made[at][2] & idle.END:
                    break
                at += 1
                if at < len(made) and made[at][2] & idle.JUMP:
                    at = made[at][0]
            return seen, at
        for wake in (False, True):
            still = self.copies[wake, False]
            for (kind, number), ours in self.copies[wake, True].items():
                theirs = still.get((kind, number)) if kind == "SCMD" and idle.breathes({(kind, number): ours}) else None
                if theirs is None:
                    continue
                made, was = idle.steps(ours), idle.steps(theirs)
                slots, before = (struct.unpack_from(f"<{idle.SLOTS}H", script) for script in (ours, theirs))
                goes, loops = idle.stood(made), idle.stances(made)
                self.assertEqual([idle.facing(made, before[slot]) for slot in (0, 8, 16, 24)], [0, 1, 2, 3], (wake, number))
                for slot in range(idle.SLOTS):
                    if before[slot] >= len(was) or slot % 8 and not before[slot]:
                        continue
                    played = idle.sequence(before, was, slot)
                    for then, now in ((before[slot], slots[slot]), *((n, n) for n in played)):
                        (old, _), (new, at) = play(was, then), play(made, now)
                        if old[-1][1:] == (0, 0):  # (the stance, whose first frame can be another now: the wyvern's)
                            old, new = old[:-1], new[:-1]
                        self.assertEqual(new, old, (wake, number, slot, then))
                        if slot < idle.FALLEN and len(old) < 300:
                            self.assertIn(idle.rest(made, at), loops, (wake, number, slot))
                    if slot < idle.FALLEN and was[played[-1]][2] & idle.END:
                        self.assertIn(goes[played[-1]], loops, (wake, number, slot))
                        self.assertFalse(made[slots[slot]][2] & idle.JUMP, (wake, number, slot))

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
            made = [s for s in idle.steps(objects["SCMD", number]) if s[2] & idle.IDLE and not s[2] & idle.JUMP]
            self.assertTrue(made)
            self.assertLess(max(s[0] for s in made), idle.frame_count(objects["BMP ", 9990]))

    def test_a_maps_still_object_stays_still(self):
        """One drawn with a moving person's picture and a stock script of a single frame got that person's breath (#1822)."""
        objects, stock = self.copies[False, True], self.copies[False, False]
        man, script = next((d, s) for (k, n), d in stock.items() if k == "OJFF" and len(d) >= 16 for s in struct.unpack_from("<H", d, 14)
                           if struct.unpack_from("<H", objects[k, n], 14)[0] == idle.SCRIPTS + struct.unpack_from("<H", d, 12)[0])
        for own, moves in ((85, False), (script, True)):
            thing = man[:14] + struct.pack("<H", own) + man[16:]
            theirs = idle.again({**objects, ("OJFF", 9990): thing}, False)
            self.assertEqual(theirs.get(("OJFF", 9990), thing) != thing, moves, own)

    def test_a_script_of_ours_is_known_by_the_games_own(self):
        """Each object's old script by the new one, in the maps' objects and in a saved game's (Waker)."""
        objects, stock, seen = self.copies[False, True], self.copies[False, False], 0
        for (kind, n), data in stock.items():
            if kind == "OJFF" and len(data) >= 16:
                was, now = (struct.unpack_from("<H", d, 14)[0] for d in (data, objects[kind, n]))
                if now != was and now >= idle.SCRIPTS:
                    seen += 1
                    self.assertTrue(idle.alike(stock["SCMD", was], objects["SCMD", now]), (n, was, now))
                    self.assertFalse(idle.alike(stock["SCMD", 85], objects["SCMD", now]), (n, now))
        self.assertGreater(seen, 40)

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

    def test_a_change_goes_on_into_the_beasts_own(self):
        """The change ends on the frame the beast's own round begins with, or, for the wyvern, on its last beat, which the
        beast begins with then: the change has shown the ones before it."""
        def foot(objects, picture, step):  # (without the flag both games stand it on the middle of its last row)
            rows = shapeanim.rows(objects["BMP ", picture])[step[0]]
            return tuple(step[5:7]) if step[2] & idle.FOOT else (len(rows[0]) // 2, len(rows))

        def dots(objects, picture, step):
            x, y = foot(objects, picture, step)
            return {(i - x, j - y, p) for j, row in enumerate(shapeanim.rows(objects["BMP ", picture])[step[0]])
                    for i, p in enumerate(row) if p}
        for wake in (False, True):
            objects, shown = self.copies[wake, True], beastforms.shown(self.folders[True], wake)
            for name in ("jaguar", "wyvern", "mastyrial"):
                form = shown[name]
                beats = idle.beats(objects["SCMD", form.script])
                first = beats[-1 if name == "wyvern" else 0]
                self.assertEqual((first[0], *foot(objects, form.picture, first)), form.stood[:3], (wake, name))
                stands = idle.steps(objects["SCMD", form.script])[form.stances[shapeanim.FACES]]
                self.assertEqual((stands[0], stands[2:]), (first[0], first[2:]))  # (its wait can be another: idlerounds.SETTLED)
                for figure in shapeanim.FIGURES:
                    n = shapeanim.picture(figure, name)
                    last = idle.steps(objects["SCMD", n])[shapeanim.OUT_LAST]
                    with self.subTest(wake=wake, name=name, figure=figure):
                        self.assertEqual(dots(objects, n, last), dots(objects, form.picture, first))


@unittest.skipIf(Uc is None or not (SL and WOTR), "needs unicorn, DSUN_SL and DSUN_WOTR")
class Standing(unittest.TestCase):
    """The game puts each of the party on the stance for the side they look to, every pass of its main loop."""
    def setUp(self):
        shown, places, loops = idle.breathing(picture(), person())
        self.script = idle.idling(person(), places, loops)
        self.slots = struct.unpack_from(f"<{idle.SLOTS}H", self.script)
        self.made = idle.steps(self.script)

    def program(self, wake, stance=True):
        """One who begins to stand, looking away."""
        stepper = [f"idle_{at:x}" for at, _, _ in (idle.WAKE_STEPPER if wake else idle.SL_STEPPER)]
        game = Program(wake, self.script, [p for p in idle.patches(wake) if stance or p.name in stepper])
        game.step(self.slots[idle.AWAY])
        game.running(True)
        return game

    def stance(self, slot):
        """The steps of the stance in SLOT, its last jump after them."""
        first = self.slots[slot]
        return range(first, next(n for n in range(first, len(self.made)) if not self.made[n][2] & idle.IDLE))

    def test_the_breath_goes_round(self):
        """Every step of its stance for its time, whichever round comes next; and of more rounds than one."""
        stance = self.stance(idle.AWAY)
        for wake in (False, True):
            for routine in ("all", "one"):
                with self.subTest(wake=wake, routine=routine):
                    game, seen = self.program(wake), []
                    for _ in range(3000):
                        game.turn(getattr(game.at, routine), 1)
                        if not seen or seen[-1][0] != game.step():
                            seen.append([game.step(), 0])
                        seen[-1][1] += 1
                    self.assertLess({at for at, _ in seen}, set(stance))
                    self.assertTrue(all(abs(ticks - self.made[at][1]) < 2 for at, ticks in seen[1:-1]), seen)
                    self.assertGreater(len({(at - stance[2]) // idlerounds.ROOM for at, _ in seen[1:]}), 1)
                    self.assertEqual({self.made[at][0] for at, _ in seen}, {1, 12, 13})

    def test_the_games_own_stops_it_at_the_second_step(self):
        for wake in (False, True):
            for routine in ("all", "one"):
                game, lasted = self.program(wake, stance=False), 0
                for _ in range(600):
                    game.turn(getattr(game.at, routine), 1)
                    lasted = 0 if game.step() == self.slots[idle.AWAY] else lasted + 1
                    self.assertLess(lasted, 3)

    def test_only_those_in_view_go_on(self):
        """In view: what Dark Sun Recompiled says it shows, about the game's own view (its corner is at 0, 0 here; #1718)."""
        for wake in (False, True):
            game = self.program(wake)
            game.view(100, 540, 60, 360)  # (a hundred dots more on the left, 120 on the right; 60 above and 100 below)
            for x, y, goes_on in ((-100, 0, True), (-101, 0, False), (440, 0, True), (441, 0, False), (9, -60, True), (9, -61, False),
                                  (9, 300, True), (9, 301, False)):
                game.cpu.mem_write(game.thing + 3, struct.pack("<hh", x, y))
                game.running(False)
                game.step(self.slots[idle.AWAY])
                game.turn(game.at.all, 200)
                self.assertEqual(game.step() != self.slots[idle.AWAY], goes_on, (wake, x, y))

    def test_a_script_put_out_of_memory_is_loaded_again(self):
        """For one that moves at rest; with no room for it the figure stands still after a few tries."""
        for wake, loader in ((False, 0x24CC9), (True, 0x28808)):
            for room in (True, False):
                game, asked = self.program(wake), []
                place = game.linear(loader)
                game.cpu.mem_write(place, b"\xCB")  # (before any of it has run: the emulator keeps what it read)
                game.turn(game.at.all, 30)
                game.cpu.mem_write(game.thing + game.field, struct.pack("<h", -7))

                def load(cpu, *_):
                    if struct.unpack("<h", cpu.mem_read(game.thing + game.field, 2))[0] > 0:
                        return  # (the game asks for every step it draws)
                    asked.append(1)
                    if room:
                        cpu.mem_write(game.thing + game.field, struct.pack("<h", 1))
                game.cpu.hook_add(UC_HOOK_CODE, load, None, place, place)
                shown = []
                for _ in range(400):
                    game.clock += 1
                    game.poke(game.at.clock, "<I", game.clock)
                    game.call(game.at.step, 0, 0, 319, 199, 0, 0)
                    shown.append(game.shown)
                self.assertEqual((len(set(shown)), len(asked) if room else 0 < len(asked) < 4), (3, 1) if room else (1, True))

    def test_one_saved_before_its_last_stride_makes_it_and_stands(self):
        """The step it was about to show is a jump here: to that stride, once, and then the stance (#1717)."""
        for wake in (False, True):
            game = self.program(wake, stance=False)
            made, was = idle.steps(self.script), idle.steps(person())
            at = self.slots[17] + 1
            self.assertEqual((made[at][2] & idle.THERE, was[at][3]), (idle.THERE, 1))
            game.step(at)
            game.running(True)
            game.clock += 1000
            game.poke(game.at.clock, "<I", game.clock)
            game.call(game.at.step, 0, 0, 319, 199, 0, 0)
            self.assertEqual((game.shown, idle.steps(self.script)[game.step()][3]), (was[at][0], 1))
            seen = []
            for _ in range(300):
                game.clock += 1
                game.poke(game.at.clock, "<I", game.clock)
                game.call(game.at.step, 0, 0, 319, 199, 0, 0)
                seen.append((game.shown, game.step()))
            self.assertLess([n for n, (_, step) in enumerate(seen) if made[step][3]][-1], idle.SETTLE + 1)
            self.assertEqual(idle.facing(made, seen[-1][1]), 2)

    def test_only_a_step_of_that_stance_is_left_alone(self):
        """Every step a figure can be on, for each side it can look to (8: none, which is away)."""
        made = idle.steps(self.script)
        for wake in (False, True):
            game, theirs = self.program(wake), self.program(wake, stance=False)
            for routine in ("all", "one"):
                for side, slot in enumerate((0, 8, 8, 8, 16, 24, 24, 24, 0)):
                    first, stance = self.slots[slot], self.stance(slot)
                    for step in range(len(made)):
                        for each in (game, theirs):
                            each.look(side)
                            each.running(False)
                            each.step(step)
                            each.stand(getattr(each.at, routine))
                        goes_on = step in stance
                        self.assertEqual((game.step(), game.cpu.mem_read(game.thing, 1)[0] & 1),
                                         (step, 0) if goes_on else (first, 1), (wake, routine, side, step))
                        self.assertEqual(theirs.step(), first)

    def test_the_sequels_party_still_walks_on(self):
        """The end of a step begun (1FBE8h), which is shorter there to make room: the side it goes to, its step and the walk's bit."""
        for stance in (False, True):
            game = self.program(True, stance)
            frame = game.STACK * 16 + 0x800
            game.cpu.mem_write(frame - 0x1E, struct.pack("<HH", 0x1111, 0x2222))  # (its di and si, kept)
            game.cpu.mem_write(frame, struct.pack("<HHHH", 0x3333, 0, game.END, 0))
            for place, value in ((-0x14, 6), (-0x0C, self.slots[17]), (-8, game.ds), (-0x0A, game.thing - game.ds * 16)):
                game.cpu.mem_write(frame + place, struct.pack("<H", value))
            for register, value in ((x86.UC_X86_REG_SS, game.STACK), (x86.UC_X86_REG_SP, 0x800 - 0x1E), (x86.UC_X86_REG_BP, 0x800),
                                    (x86.UC_X86_REG_DS, game.ds), (x86.UC_X86_REG_SI, 0),
                                    (x86.UC_X86_REG_CS, game.linear(game.at.cs) // 16)):
                game.cpu.reg_write(register, value)
            game.cpu.emu_start(game.linear(0x1FBE8), game.END * 16, count=10000)
            self.assertEqual((game.step(), game.cpu.mem_read(game.thing, 1)[0]), (self.slots[17], 0x31))
            self.assertEqual(game.cpu.mem_read(game.RECORDS * 16 + game.at.size + game.at.side, 1)[0], 6)
            self.assertEqual([game.cpu.reg_read(r) for r in (x86.UC_X86_REG_DI, x86.UC_X86_REG_SI, x86.UC_X86_REG_BP, x86.UC_X86_REG_SP)],
                             [0x1111, 0x2222, 0x3333, 0x806])


if __name__ == "__main__":
    unittest.main()
