"""shapeshift.py: a druid made a beast and itself again, in the records of a game's memory made up here, both games'."""

import os
import shutil
import struct
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import beastforms, druidicons, game, idle, kits, ravager, ravlog, shapeshift as sh, sprites  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as x86
except ImportError:
    Uc = None

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
HDR, DS, LOAD, TAIL, ROWS = 0x90000, 0x4000, 0x1000, 0x9800, 0x40
CREATURES, SHEETS, LONGS = 0x70000, 0x60000, 0x5F000
DRUID, TIME = 2, 24 * 3600


def every(wake):
    """Each form there is, as the game's own files draw it (beastforms.shown)."""
    return dict(beastforms.WAKE_FORMS if wake else beastforms.SL_FORMS)


class Guest:
    def __init__(self, wake):
        self.mem, self.wake, self.writable = bytearray(0x100000), wake, []
        self.item_gate = None

    def read(self, at, size):
        return bytes(self.mem[at:at + size])

    def allow(self, ranges):
        self.writable = self.writable + list(ranges)

    def write(self, at, data):
        if self.wake and not any(start <= at and at + len(data) <= start + size for start, size in self.writable):
            raise AssertionError(f"{at:x} is not writable")
        self.mem[at:at + len(data)] = data


class Game:
    """What Shape asks of GameData, party member DRUID a druid of LEVEL with KITS."""
    def __init__(self, wake, level=8, kids=()):
        self.wake, self.level, self.kids, self.lay = wake, level, tuple(kids), sh.WAKE if wake else sh.SL
        self.guest, self.ds, self.load_seg = Guest(wake), DS, LOAD
        self.time, self.fighting, self.outside, self.running, self.wild = TIME, True, True, [], {}
        mem, lay = self.guest.mem, self.lay
        for n in range(0x40000, 0x90000):  # (anything at all where nothing is said)
            mem[n] = n * 7 & 0xFF
        for pointer, at in ((lay.creatures, CREATURES), (lay.sheets, SHEETS)):
            struct.pack_into("<HH", mem, DS * 16 + pointer, at & 15, at >> 4)
        struct.pack_into("<HH", mem, (LOAD + game.MONEY_SEG) * 16 + game.LIVE_LONGS, LONGS & 15, LONGS >> 4)
        struct.pack_into("<I", mem, LONGS + 4 * sh.LONG, 0)
        struct.pack_into("<H", mem, HDR + lay.tail, TAIL)
        struct.pack_into("<HH", mem, HDR + lay.live, 0, ROWS)
        mem[TAIL * 16 + ROWS - 5:TAIL * 16 + ROWS] = sh.MARK
        self.at = CREATURES + DRUID * lay.creature_size
        struct.pack_into("<h", mem, self.at, 20)
        struct.pack_into("<H", mem, self.at + game.CREATURE_SHEET_INDEX, 5)
        self.sheet_at = SHEETS + 5 * lay.sheet_size
        struct.pack_into("<H", mem, self.sheet_at + game.SHEET_MAX_HP, 60)
        mem[self.sheet_at + game.SHEET_SAVES + 4] = 12
        mem[self.sheet_at + lay.scores:self.sheet_at + lay.scores + 2] = bytes((17, 15))
        mem[self.at + lay.creature_scores:self.at + lay.creature_scores + 2] = bytes((17, 15))
        self.thing = DS * 16 + lay.things + DRUID * lay.thing_size
        struct.pack_into("<hB", mem, self.thing + lay.script, 9, sh.STANCES[2])
        self.users = DS * 16 + lay.scripts
        mem[self.users + 9 * 9], mem[self.users + 9 * 12] = 3, 2

    def creature(self, n):
        return self.guest.read(CREATURES + n * self.lay.creature_size, self.lay.creature_size)

    def sheet(self, n):
        return self.guest.read(self.sheet_at, self.lay.sheet_size) if n == DRUID else bytes(self.lay.sheet_size)

    def in_party(self, n):
        return n == DRUID

    def creature_name(self, n):
        return "Taru"

    robe = (0, 0)  # (the plus and the power of the robe it wears)

    def robe_worn(self, n):
        beast = self.creature(n)[game.CREATURE_ITEM_LISTS[0]:][:2] == sh.NO_ITEMS  # (its gear put aside)
        return (0, 0) if beast else self.robe

    def kit_ids(self, n):
        return list(self.kids)

    def outdoors(self, n):
        return self.outside

    def game_time(self):
        return self.time

    def fight_on(self):
        return self.fighting

    def effects(self):
        return self.running

    def records(self):
        """All a change may touch but the druid's hit points."""
        lay, read = self.lay, self.guest.read
        return (read(self.at + 2, lay.creature_size - 2), read(self.sheet_at, lay.sheet_size), read(self.thing, lay.thing_size),
                read(self.users, 300))

    def live(self):
        return struct.unpack("<H", self.guest.read(HDR + self.lay.live, 2))[0]

    def row(self, at=0, size=sh.ROW):
        return self.guest.read(TAIL * 16 + ROWS + DRUID * sh.ROW + at, size)


class ShapeshiftTests(unittest.TestCase):
    FACES = 2  # (as the druid stood)
    COPY = frozenset()  # (no pictures of the change in this copy of the game: AnimationTests)

    def setUp(self):
        level = mock.patch.object(sh.shapekits, "druid_level", lambda sheet: self.gd.level)
        level.start()
        self.addCleanup(level.stop)
        shown = mock.patch.object(sh.beastforms, "shown", lambda folder, wake: every(wake))
        shown.start()
        self.addCleanup(shown.stop)
        plain = mock.patch.object(sh.beastforms, "scripts", lambda folder, wake: self.COPY)
        plain.start()
        self.addCleanup(plain.stop)

    def start(self, wake, rolls=(3,), **how):
        self.gd, rolls = Game(wake, **how), list(rolls)
        self.shape = sh.Shape(wake, roll=lambda low, high: rolls.pop(0) if len(rolls) > 1 else rolls[0])
        self.shape.update(self.gd, HDR)
        return self.gd, self.shape

    def ask(self, back=False):
        said, answer = self.shape.ask(self.gd, HDR, DRUID, back)
        return said, answer

    def test_the_silk_robe_gives_a_change_more(self):
        """Worn, the Wyrm Silk Robe (+2 with a power of its own): one change more a day, whatever the kit; the Veiled Robe none."""
        for wake in (False, True):
            for kids, most in (((), 3), ((kits.SHAPESHIFTER,), 6), ((kits.GROVE_WARDEN,), 2)):
                gd, shape = self.start(wake, level=8)
                gd.kids = kids
                for robe, more in (((0, 0), 0), ((1, 0), 0), ((2, 0), 0), ((2, 88), 1)):
                    with self.subTest(wake=wake, kids=kids, robe=robe):
                        gd.robe = robe
                        self.assertEqual(shape.left(gd, DRUID), most + more)
                for _ in range(most + 1):
                    shape._use_up(gd, DRUID, False)
                self.assertEqual(shape.left(gd, DRUID), 0)
                gd.robe = (0, 0)  # (taken off with every change used)
                self.assertEqual(shape.left(gd, DRUID), 0)

    def test_the_robes_change_is_counted_as_the_gear_goes(self):
        """The line says what is left with the robe on, though the beast's gear is put aside by then."""
        for wake in (False, True):
            with self.subTest(wake=wake):
                gd, shape = self.start(wake, level=8)
                gd.robe = (2, 88)
                said, _ = shape.ask(gd, HDR, DRUID, False)
                self.assertIn("(3 left today)", said.log[0])
                self.assertEqual(gd.robe_worn(DRUID), (0, 0))

    def test_there_and_back(self):
        """The beast's numbers over the druid's, and every byte of the druid's own back; healed both ways."""
        for wake in (False, True):
            for level, name in ((8, "wyvern"), (13, "mastyrial"), (18, "fire drake" if wake else "mastyrial")):
                with self.subTest(wake=wake, name=name):
                    gd, shape = self.start(wake, level=level)
                    lay, mem, beast, before = gd.lay, gd.guest.mem, sh.BEASTS[name], gd.records()
                    self.assertEqual(gd.row(0, 28).rstrip(b"\0"), b"\x06SHAPESHIFT (3 LEFT)")
                    said, answer = self.ask()
                    self.assertEqual((said.text, answer), ("", sh.TURN_OVER))
                    self.assertEqual(said.log, [f"Taru becomes a {name}, healed 12 HP: d6 = 3, 30% of the 40 lost (2 left today)"])
                    self.assertEqual(gd.live(), 1 << DRUID)
                    self.assertEqual(struct.unpack_from("<bB", mem, gd.at + lay.ac), (beast.ac, beast.move))
                    self.assertEqual(struct.unpack_from("<bB", mem, gd.sheet_at + lay.sheet_ac), (beast.ac, beast.move))
                    natural = struct.unpack_from("9B3b", mem, gd.sheet_at + lay.natural)
                    self.assertEqual(tuple(zip(*[iter(natural)] * 3))[0], tuple(a[0] for a in (*beast.attacks, (0,) * 4)[:3]))
                    form = (beastforms.WAKE_FORMS if wake else beastforms.SL_FORMS)[name]
                    self.assertEqual(struct.unpack_from("<hB", mem, gd.thing + lay.script), (-form.script, form.stances[self.FACES]))
                    self.assertEqual(struct.unpack_from("<H", mem, gd.thing + lay.picture)[0], form.picture)
                    if wake:
                        self.assertEqual(struct.unpack_from("<H", mem, HDR + sh.WAKE_POWERS + 2 * DRUID)[0], beast.power)
                    shape.update(gd, HDR)
                    self.assertEqual(gd.row(0, 28).rstrip(b"\0"), b"\x07OWN SHAPE")
                    struct.pack_into("<h", mem, gd.thing + lay.script, 12)  # (the game has loaded the beast's script)
                    said, answer = self.ask(back=True)
                    self.assertEqual(answer, sh.TURN_OVER)
                    self.assertEqual(said.log, [f"Taru is no longer a {name}, healed 8 HP: d6 = 3, 30% of the 28 lost"])
                    after = [bytearray(part) for part in gd.records()]
                    self.assertEqual(after[3][9 * 12], 1)  # (and it is let go of)
                    after[3][9 * 12] = 2
                    self.assertEqual(after[2][lay.slot:lay.slot + 2], b"\xff\xff")  # (the druid's picture loaded again)
                    after[2][lay.slot:lay.slot + 2] = before[2][lay.slot:lay.slot + 2]
                    self.assertEqual(after[2][0], before[2][0] | 1)  # (its script to be run)
                    after[2][0] = before[2][0]
                    self.assertEqual(tuple(map(bytes, after)), before)
                    self.assertEqual((gd.live(), struct.unpack_from("<h", mem, gd.at)[0]), (0, 40))
                    self.assertEqual(shape.update(gd, HDR), [])

    def test_after_a_walk(self):
        """A druid that walked first has its walk's last step to run, which would take it a step aside when it is itself again;
        and in the sequel its walk's order still up, which stops the change's script on the square the walk led to."""
        for wake in (False, True):
            for last, stance in ((8, 0), (30, 1), (42, 2), (36, 2), (55, 3), (61, 3)):
                with self.subTest(wake=wake, last=last):
                    gd, _ = self.start(wake)
                    mem, script = gd.guest.mem, gd.thing + gd.lay.script + 2
                    order = LOAD * 16 + sh.WAKE_ORDERS + 0x13 * DRUID
                    for other in (15, 3):  # (a walk's, and any other is left alone)
                        mem[script] = last
                        struct.pack_into("<H", mem, order, other)
                        self.ask()
                        self.assertEqual(struct.unpack_from("<H", mem, order)[0], 0 if wake and other == 15 else other)
                        self.ask(back=True)
                        self.assertEqual(mem[script], sh.STANCES[stance])

    def test_a_beast_that_moves_faces_as_the_druid_did(self):
        """Where figures move while they stand, the druid rests on a step of one of its script's four loops, and the beast
        has the script and the steps the copy gives it."""
        def step(frame, flags):
            return bytes((frame, 0, flags, 0, 0, 0, 0, 0))
        end, loops = idle.END | idle.IDLE, [step(0, idle.END)]
        for facing in range(4):
            loops += [step(facing, end), step(facing + 4, end), step(1 + 3 * facing, idle.JUMP)]
        loops += [step(2, end), step(7, idle.JUMP)]  # (a walk's end: a moment on it, then toward us)
        for wake in (False, True):
            for at, facing in ((1, 0), (5, 1), (7, 2), (13, 2), (10, 3)):
                with self.subTest(wake=wake, at=at):
                    gd, shape = self.start(wake)
                    lay, mem = gd.lay, gd.guest.mem
                    shape.shown = {"wyvern": beastforms.Form(1204, 8620, (2, 28, 44, 57, 44), (70, 75, 80, 85))}
                    struct.pack_into("<HHH", mem, gd.users + 9 * 9 + 3, 0, 0x8800, len(loops))
                    mem[0x88000:0x88000 + 8 * len(loops)] = b"".join(loops)
                    mem[gd.thing + lay.script + 2] = at
                    self.ask()
                    looks = self.FACES if self.COPY else facing  # (a change that is seen ends sideways)
                    self.assertEqual(struct.unpack_from("<hB", mem, gd.thing + lay.script), (-8620, 70 + 5 * looks))
                    self.ask(back=True)
                    self.assertEqual(mem[gd.thing + lay.script + 2], 1 + 3 * facing)  # (standing, its walk behind it)

    def test_so_does_one_whose_druid_has_its_script_out_of_memory(self):
        """Then its number is in the figure, less, and its steps in the copy the game reads (#1716)."""
        def step(frame, flags):
            return bytes((frame, 0, flags, 0, 0, 0, 0, 0))
        end, loops = idle.END | idle.IDLE, [step(0, idle.END)]
        for facing in range(4):
            loops += [step(facing, end), step(facing + 4, end), step(1 + 3 * facing, idle.JUMP)]
        script = bytes(2 * idle.SLOTS) + b"".join(loops)
        for wake in (False, True):
            for facing in range(4):
                for there in (script, b""):  # (none in the copy: as in a game whose figures stand still)
                    with self.subTest(wake=wake, facing=facing, there=bool(there)):
                        gd, shape = self.start(wake)
                        lay, mem = gd.lay, gd.guest.mem
                        shape.shown = {"wyvern": beastforms.Form(1204, 8620, (2, 28, 44, 57, 44), (70, 75, 80, 85))}
                        struct.pack_into("<hB", mem, gd.thing + lay.script, -174, 2 + 3 * facing if there else sh.STANCES[facing])
                        with mock.patch.object(beastforms, "script_in", lambda folder, wake, n: there if n == 174 else b""):
                            self.ask()
                            looks = self.FACES if self.COPY else facing
                            self.assertEqual(struct.unpack_from("<hB", mem, gd.thing + lay.script), (-8620, 70 + 5 * looks))
                            self.ask(back=True)
                        self.assertEqual(struct.unpack_from("<hB", mem, gd.thing + lay.script),
                                         (-174, 1 + 3 * facing if there else sh.STANCES[facing]))

    def test_refusals(self):
        for wake in (False, True):
            gd, shape = self.start(wake, kids=(kits.GROVE_WARDEN,))
            before = gd.records()
            gd.outside = False
            self.assertEqual((self.ask()[0].text, self.ask()[1]), ("Taru can only change shape outdoors.", sh.REFUSED))
            gd.outside = True
            for _ in range(2):
                self.ask(), self.ask(back=True)
            self.assertEqual(self.ask()[0].text, "Taru can't change shape again today.")
            self.assertEqual(self.ask()[1], sh.REFUSED)
            self.assertEqual(gd.live(), 0)
            gd.time += 24 * 3600
            self.assertEqual(self.ask()[1], sh.TURN_OVER)
            self.assertNotEqual(before, gd.records())
            gd.fighting = False
            self.assertEqual(self.ask(back=True), (None, sh.REFUSED))
        gd, shape = self.start(False, level=6)
        self.assertEqual((gd.row(0, 1), self.ask()), (b"\0", (None, sh.REFUSED)))

    def test_spell_weapons_end_first(self):
        """A Flame Blade in the hand: the game's own routine is to end it, and the button is asked again."""
        for wake, blade in ((False, 70), (True, 39)):
            gd, shape = self.start(wake)
            before = gd.records()
            gd.running = [SimpleNamespace(owner=DRUID, caster=DRUID, id=blade)]
            self.assertEqual(self.ask(), (None, sh.AGAIN))
            self.assertEqual((gd.records(), gd.live()), (before, 0))
            gd.running = [SimpleNamespace(owner=1, caster=DRUID, id=blade), SimpleNamespace(owner=DRUID, caster=DRUID, id=1)]
            self.assertEqual(self.ask()[1], sh.TURN_OVER)

    def test_shapeshifter(self):
        """Free but once a round, and the day's 4th change a save against spells: failed, stuck until the fight ends, also
        for a Loader started anew (#1663)."""
        for wake in (False, True):
            gd, shape = self.start(wake, rolls=(5,), kids=(kits.SHAPESHIFTER,))
            for change in range(3):
                self.assertEqual(self.ask()[1], sh.MADE)
                self.assertEqual(self.ask(back=True)[0].text, "Taru can change shape only once a round.")
                self.shape = sh.Shape(wake, roll=lambda low, high: 5)
                self.assertEqual(self.ask(back=True)[0].text, "Taru can change shape only once a round.")
                gd.time += 6
                self.assertEqual(self.ask(back=True)[1], sh.MADE)
                gd.time += 6
            said, answer = self.ask()
            self.assertEqual(answer, sh.MADE)
            self.assertIn("save against spells: d20 = 5, needs 12 -> stuck in this shape for the fight", said.log[0])
            gd.time += 6
            for loader in (self.shape, sh.Shape(wake)):
                self.shape = loader
                self.assertEqual(self.ask(back=True)[0].text, "The beast won't let go of Taru until the fight is over.")
                self.assertEqual(loader.update(gd, HDR), [])
                self.assertEqual(loader.live, {DRUID: "wyvern"})
            gd.fighting = False
            loader._undo(gd, HDR, loader.rows(gd, HDR), DRUID)  # (as the helper does)
            self.assertEqual(loader.update(gd, HDR), ["The fight is over, and Taru is no longer a wyvern"])
            self.assertEqual(gd.row(sh.TIME, 4), bytes(4))

    def test_turned_back_in_a_fight(self):
        """The helper's ways back with the fight still on: a fall, and the party leaving the area."""
        for wake in (False, True):
            for hp, line in ((0, "Taru falls and is no longer a wyvern"), (28, "Taru is no longer a wyvern")):
                gd, shape = self.start(wake)
                self.ask()
                struct.pack_into("<h", gd.guest.mem, gd.at, hp)
                sh.Shape(wake)._undo(gd, HDR, shape.rows(gd, HDR), DRUID)  # (as the helper does)
                self.assertEqual(shape.update(gd, HDR), [line])

    def test_blows(self):
        """A Wilderness Avenger's and a Wild Fury's numbers in the beast's own THAC0 and attacks, and gone with it."""
        for wake in (False, True):
            for kid, wild, better, damage, more in ((kits.AVENGER, {}, 1, 1, 0), (kits.WILD_FURY, {DRUID: True}, -3, 3, 2),
                                                    (kits.WILD_FURY, {DRUID: False}, -3, 0, 0), (kits.WILD_FURY, {}, 0, 0, 0)):
                with self.subTest(wake=wake, kid=kid, wild=wild):
                    gd, _ = self.start(wake, kids=(kid,))
                    lay, gd.wild = gd.lay, wild
                    own = gd.guest.mem[gd.at + lay.thac0]
                    self.ask()
                    self.assertEqual(gd.guest.mem[gd.at + lay.thac0], own - better)
                    natural = struct.unpack_from("9B3b", gd.guest.mem, gd.sheet_at + lay.natural)
                    self.assertEqual((natural[:3], natural[9:]), ((2 + more, 2, 0), (damage, damage, 0)))
                    self.ask(back=True)
                    self.assertEqual(gd.guest.mem[gd.at + lay.thac0], own)

    def test_the_save_against_the_sting(self):
        """Given to the helper by beast and druid level as the druid changes, read back each pass; the dice log's words."""
        for wake in (False, True):
            for level, want in ((7, 4), (8, 4), (9, 2), (11, 0)):
                with mock.patch.dict(sh.shapekits.STING_SAVES, {"wyvern": ((11, 0), (9, 2), (7, 4))}):
                    gd, shape = self.start(wake, level=level)
                    self.ask()
                    shape.update(gd, HDR)
                self.assertEqual(gd.sting_saves, (0, 0, want, 0))
                view = mock.Mock(sting_saves=gd.sting_saves, beasts=gd.beasts, STINGS=(ravlog.RavGameData if wake else game.GameData).STINGS)
                said = lambda *asked: game.GameData.sting_save(view, *asked)
                self.assertEqual(said(DRUID, sh.BEASTS["wyvern"].power if wake else 119), [(want, "a druid's sting")] if want else [])
                self.assertEqual((said(9, 119), said(DRUID, 60)), ([], []))
            gd, shape = self.start(wake)
            self.ask()
            shape.update(gd, HDR)
            self.assertEqual(gd.sting_saves, (0, 0, 0, 0))

    def test_an_aim_is_dropped(self):
        """A power's aim left up goes with the change, both ways; the eye stays, and a change refused leaves the aim."""
        for wake in (False, True):
            gd, _ = self.start(wake)
            at = [DS * 16 + pointer for pointer in gd.lay.pointers]
            point = lambda *modes: [struct.pack_into("<H", gd.guest.mem, a, mode) for a, mode in zip(at, modes)]
            modes = lambda: [struct.unpack_from("<H", gd.guest.mem, a)[0] for a in at]
            for back in (False, True):
                point(5, 5)
                self.ask(back=back)
                self.assertEqual(modes(), [1, 1])
            point(2, 5)
            self.ask()
            self.assertEqual(modes(), [2, 1])
            gd.outside, gd.fighting = False, False
            point(5, 5)
            self.ask(back=True)
            self.assertEqual(modes(), [5, 5])

    def test_mastyrial_mends(self):
        """3 HP each new round, never past the most; and the sequel's class for crushing weapons (Shattered Lands' is its kind's)."""
        for wake in (False, True):
            gd, shape = self.start(wake, level=13)
            hp = lambda: struct.unpack_from("<h", gd.guest.mem, gd.at)[0]
            resist = gd.guest.mem[gd.at + sh.WAKE_RESIST]
            self.ask()
            self.assertEqual(hp(), 32)
            if wake:
                self.assertEqual(gd.guest.mem[gd.at + sh.WAKE_RESIST], sh.CRUSHING_CLASS)
            shape.update(gd, HDR)
            self.assertEqual(hp(), 32)
            for _ in range(2):
                gd.time += 60
                for _ in range(3):
                    shape.update(gd, HDR)
            self.assertEqual(hp(), 38)
            for now, want in ((59, 60), (60, 60), (0, 0), (-3, -3)):
                struct.pack_into("<h", gd.guest.mem, gd.at, now)
                gd.time += 60
                shape.update(gd, HDR)
                self.assertEqual(hp(), want)
            self.ask(back=True)
            self.assertEqual(gd.guest.mem[gd.at + sh.WAKE_RESIST], resist)

    def test_crushing_class(self):
        """The sequel's class 8: crushing weapons do nothing, magic ones neither, everything else all of it; class 16 stays as it was."""
        words = {p.name: struct.unpack("<H", p.replacement)[0] for p in ravager.PATCHES if p.name in ("mastyrial_class", "resist_class_16")}
        taken = lambda name, *kinds: [ravlog.resist_percent(words[name], 0, kind) for kind in kinds]
        self.assertEqual(taken("mastyrial_class", 0x8, 0x1008, 0x3008, 0xB008), [0, 0, 0, 0])
        self.assertEqual(set(taken("mastyrial_class", 0x10, 0x1010, 0x3010, 0xB010, 0x20, 0xB020, 0x202, 0xA04, 0xFFFF)), {100})
        self.assertEqual(taken("resist_class_16", 0x10, 0x3010, 0xB010, 0x202), [0, 0, 100, 0])

    @unittest.skipIf(Uc is None or not os.environ.get("DSUN_WOTR"), "needs unicorn and DSUN_WOTR")
    def test_crushing_class_in_the_game(self):
        """The sequel's own test of a class and a hit (85080h to 85100h), unpatched and patched: only class 8 differs."""
        with open(os.path.join(os.environ["DSUN_WOTR"], "DSUN.EXE"), "rb") as f:
            plain = bytearray(f.read())
        ours = [p for p in ravager.PATCHES if p.name in ("mastyrial_class", "resist_class_magic", "resist_class_16")]
        patched = bytearray(plain)
        for p in ours:
            self.assertIn(plain[p.offset:p.offset + len(p.original)], (p.original, p.replacement))
            plain[p.offset:p.offset + len(p.original)] = p.original
            patched[p.offset:p.offset + len(p.original)] = p.replacement
        table = next(p.offset for p in ours if p.name == "mastyrial_class") - 2 * sh.CRUSHING_CLASS

        def takes(exe, resist, kinds):
            mu = Uc(UC_ARCH_X86, UC_MODE_16)
            mu.mem_map(0, 0x100000)
            mu.mem_write(0x10000, bytes(exe[0x85000:0x85200]))
            mu.mem_write(0x20000 + ravlog.RESIST_IMMUNE, bytes(exe[table:table + 36]))
            mu.mem_write(0x20000 + 0x19C9, struct.pack("<HH", 0, 0x3000))
            mu.mem_write(0x30000 + ravlog.CREATURE_RESIST, bytes((resist,)))
            mu.mem_write(0x40100 + 0x0C, struct.pack("<H", kinds))
            for reg, value in ((x86.UC_X86_REG_CS, 0x1000), (x86.UC_X86_REG_DS, 0x2000), (x86.UC_X86_REG_SS, 0x4000),
                               (x86.UC_X86_REG_BP, 0x100), (x86.UC_X86_REG_SP, 0x80), (x86.UC_X86_REG_SI, 0xFFFF)):
                mu.reg_write(reg, value)
            mu.emu_start(0x10080, 0x10100, count=60)
            self.assertEqual(mu.reg_read(x86.UC_X86_REG_IP), 0x100)
            return mu.reg_read(x86.UC_X86_REG_SI) != 0
        hits = [kind | magic for kind in (0x8, 0x10, 0x20, 0x1, 0x2, 0x4, 0x100, 0x200, 0x400) for magic in (0, 0x1000, 0x3000, 0xB000)] + [0xFFFF]
        for resist in range(18):
            for kinds in hits:
                want = kinds == 0xFFFF or not kinds & 8 if resist == sh.CRUSHING_CLASS else takes(plain, resist, kinds)
                self.assertEqual(takes(patched, resist, kinds), want, (resist, hex(kinds)))
                word, = struct.unpack_from("<H", patched, table + 2 * resist)
                self.assertEqual(ravlog.resist_percent(word, 0, kinds) != 0, want, (resist, hex(kinds)))

    def test_lifebinder(self):
        """A Lifebinder heals a tenth more, and each of its beast's hits does 1 less; an attack it hasn't stays none."""
        for wake in (False, True):
            gd, _ = self.start(wake, kids=(kits.LIFEBINDER,))
            self.assertIn("healed 16 HP: d6 = 3, 40% of the 40 lost", self.ask()[0].log[0])
            self.assertEqual(struct.unpack_from("9B3b", gd.guest.mem, gd.sheet_at + gd.lay.natural)[9:], (-1, -1, 0))

    def test_scores(self):
        """Strength cast on the druid or on the beast helps both; the druid's own scores come back with what is left of it."""
        for wake in (False, True):
            gd, shape = self.start(wake)
            at, sheet = gd.at + gd.lay.creature_scores, gd.sheet_at + gd.lay.scores
            gd.guest.mem[at] = 17 + 3
            self.ask()
            self.assertEqual((gd.guest.read(at, 2), gd.guest.read(sheet, 2)), (bytes((15, 12)), bytes((12, 12))))
            gd.guest.mem[at:at + 2] = bytes((12, 12 + 4))  # (the one ends, Cat's Grace starts)
            self.ask(back=True)
            self.assertEqual((gd.guest.read(at, 2), gd.guest.read(sheet, 2)), (bytes((17, 19)), bytes((17, 15))))

    def test_used_up(self):
        used = [sh.Used(3, 0), sh.Used(6, 2), sh.Used(), sh.Used(7, 3)]
        self.assertEqual(sh.unpack(sh.pack(used, 4095 + 9), 4095 + 9), used)
        self.assertEqual(sh.unpack(sh.pack(used, 9), 10), [sh.Used()] * 4)
        self.assertLess(sh.pack(used, 4095), 1 << 32)

    def test_wakes_places(self):
        """The sequel's, against ravager's own."""
        self.assertEqual((sh.WAKE.ac, sh.WAKE.sheet_ac, sh.WAKE.natural, sh.WAKE.kind), (0x12, 0x21, 0x25, 0x0E))
        self.assertEqual((sh.WAKE.creature_scores, sh.WAKE.scores), (0x19, 0x15))
        self.assertEqual({p.offset for p in ravager.PATCHES if p.name.startswith("shape_")},
                         {0x5B0AD, 0x70F6A, 0x97384, 0x5A150, 0x999B4, 0x77647, 0x873A7, 0x652A4, 0x7CF70})


class AnimationTests(ShapeshiftTests):
    """Every rule again, and the changes as they are seen: the animation's figure until it is over, there and back."""
    FACES, FIGURE, COPY = sh.shapeanim.FACES, 11, frozenset(sh.shapeanim.OWN)

    def setUp(self):
        super().setUp()
        self.clock = 100.0
        patch = mock.patch.object(sh.time, "monotonic", lambda: self.clock)
        patch.start()
        self.addCleanup(patch.stop)

    def start(self, wake, rolls=(3,), **how):
        gd, shape = super().start(wake, rolls, **how)
        struct.pack_into("<H", gd.guest.mem, gd.at + gd.lay.figure, self.FIGURE)
        self.pictures(20)
        slot = gd.thing + gd.lay.slot
        x, y = struct.unpack_from("<hh", gd.guest.mem, slot - 6)  # (its feet)
        struct.pack_into("<hh", gd.guest.mem, gd.thing + sprites.THING_PLACE, x - gd.guest.mem[gd.thing + sh.FOOT], y - gd.guest.mem[gd.thing + sh.FOOT + 1])
        self.own, = struct.unpack_from("<H", gd.guest.mem, gd.thing + gd.lay.picture)
        return gd, shape

    def ask(self, back=False):
        """The button, and time enough for the animation."""
        said, answer = super().ask(back)
        self.over(sh.shapeanim.BACK_LAST if back else sh.shapeanim.OUT_LAST)
        return said, answer

    def pictures(self, count, end=400000):
        """The game has COUNT pictures loaded, the last of them up to END in its store."""
        gd = self.gd
        struct.pack_into("<H", gd.guest.mem, gd.ds * 16 + gd.lay.loaded, count)
        for n in range(count):
            struct.pack_into("<HIi", gd.guest.mem, gd.load_seg * 16 + gd.lay.table + 16 * n, 100 + n, 1000, end - 1000 * (count - n))
        struct.pack_into("<HIi", gd.guest.mem, gd.load_seg * 16 + gd.lay.table, 100, 9999999, -1)  # (one that isn't in it)

    def over(self, step):
        gd = self.gd
        if self.figure()[0] in sh.shapeanim.OWN:
            struct.pack_into("<hB", gd.guest.mem, gd.thing + gd.lay.script, 12, step)  # (the game has loaded and run it)
            gd.guest.mem[gd.thing + gd.lay.slot + 2] = sh.shapeanim.last_frame(self.shape.live.get(DRUID, "wyvern"), step == sh.shapeanim.BACK_LAST)
            gd.guest.mem[gd.users + 9 * 12] += 1
            self.assertEqual(self.shape.update(gd, HDR), [])

    def figure(self):
        gd = self.gd
        return (*struct.unpack_from("<H", gd.guest.mem, gd.thing + gd.lay.picture),
                *struct.unpack_from("<hB", gd.guest.mem, gd.thing + gd.lay.script))

    def test_seen(self):
        """The animation's steps, then the beast's own figure; back the same way, a beast until it is over."""
        anim, press, shift = sh.shapeanim, super().ask, sh.shapeanim.picture(300 + self.FIGURE, "wyvern")
        for wake in (False, True):
            gd, shape = self.start(wake)
            before, form = gd.records(), (beastforms.WAKE_FORMS if wake else beastforms.SL_FORMS)["wyvern"]
            press()
            self.assertEqual(self.figure(), (shift, -shift, anim.OUT_STEP))
            for step in (anim.OUT_STEP, anim.OUT_LAST - 1, anim.OUT_LAST):  # (the last still to run: the one before it shows)
                struct.pack_into("<hB", gd.guest.mem, gd.thing + gd.lay.script, 12, step)
                gd.guest.mem[gd.thing + gd.lay.slot + 2] = max(step - 2, 0)
                shape.update(gd, HDR)
                self.assertEqual((self.figure(), shape.changing), ((shift, 12, step), True))
            self.over(anim.OUT_LAST)
            self.assertFalse(shape.changing)
            beast = (form.picture, -form.script, form.stances[anim.FACES])
            self.assertEqual(self.figure(), beast)
            frame, x, y, wide, high = form.stood  # (drawn so at once: the game may be a second in running its script)
            slot = gd.thing + gd.lay.slot
            feet = struct.unpack_from("<hh", gd.guest.mem, slot - 6)
            self.assertEqual(struct.unpack_from("<hh", gd.guest.mem, gd.thing + sprites.THING_PLACE), (feet[0] - x, feet[1] - y))
            self.assertEqual(tuple(gd.guest.mem[slot + 2:slot + 5]), (frame, wide, high))
            self.assertEqual(gd.guest.mem[gd.users + 9 * 12], 2)  # (its script let go of)
            shape.update(gd, HDR)
            self.assertEqual(self.figure(), beast)
            press(back=True)
            self.assertEqual((self.figure(), gd.live()), ((shift, -shift, anim.BACK_STEP), 1 << DRUID))
            self.assertEqual((press(back=True), shape.changing), ((None, sh.REFUSED), True))
            self.over(anim.BACK_LAST)
            self.assertFalse(shape.changing)
            self.assertEqual((gd.live(), shape.live, self.figure()[0]), (0, {}, self.own))
            self.assertEqual([part[:1] for part in gd.records()[:2]], [part[:1] for part in before[:2]])
            self.assertEqual(gd.records()[:2], before[:2])

    def test_no_room(self):
        """The game's store of pictures full, its table, or a figure without a picture: changed at once, as before."""
        press = super().ask
        for wake in (False, True):
            for how in ("store", "table", "figure"):
                gd, _ = self.start(wake)
                if how == "figure":
                    struct.pack_into("<H", gd.guest.mem, gd.at + gd.lay.figure, 2)
                else:
                    self.pictures(20 if how == "store" else 281, gd.lay.store - (100000 if how == "store" else 700000))
                press()
                self.assertNotIn(self.figure()[0], sh.shapeanim.OWN)
                press(back=True)
                self.assertEqual((self.figure()[0], gd.live()), (self.own, 0))

    def test_no_room_needed(self):
        """The last place an animation takes; past it only one in the table since the last change plays (the way back)."""
        for wake in (False, True):
            gd, shape = self.start(wake)
            shift = sh.shapeanim.picture(300 + self.FIGURE, "wyvern")
            self.pictures(280)
            self.assertEqual(shape._animation(gd, DRUID, "wyvern"), shift)
            self.pictures(281)
            self.assertIsNone(shape._animation(gd, DRUID, "wyvern"))
            struct.pack_into("<H", gd.guest.mem, gd.load_seg * 16 + gd.lay.table + 16 * 280, shift)
            self.assertEqual(shape._animation(gd, DRUID, "wyvern"), shift)

    def test_cut_short(self):
        """An animation the game doesn't get on with, one the druid acts in, and one a Loader started anew finds."""
        press, anim = super().ask, sh.shapeanim
        for wake in (False, True):
            for how in ("time", "act", "anew"):
                with self.subTest(wake=wake, how=how):
                    gd, _ = self.start(wake)

                    def cut(step):
                        if how == "act":
                            step = 0
                        struct.pack_into("<hB", gd.guest.mem, gd.thing + gd.lay.script, 12, step)
                        if how == "time":
                            self.clock += sh.ANIMATION_MOST + 1
                        elif how == "anew":
                            self.shape = sh.Shape(wake, roll=lambda low, high: 3)
                        self.assertEqual(self.shape.update(gd, HDR), [])
                    press()
                    cut(anim.OUT_STEP + 2)
                    self.assertNotIn(self.figure()[0], (*sh.shapeanim.OWN, self.own))
                    self.assertEqual(gd.live(), 1 << DRUID)
                    press(back=True)
                    cut(anim.BACK_STEP + 2)
                    self.assertEqual((self.figure()[0], gd.live(), self.shape.live), (self.own, 0, {}))

    def test_ended_by_the_helper(self):
        """The fight over, or the druid down, while it changes back: told once, as the button was pressed."""
        press = super().ask
        gd, shape = self.start(False)
        press(), self.over(sh.shapeanim.OUT_LAST), press(back=True)
        struct.pack_into("<H", gd.guest.mem, HDR + gd.lay.live, 0)
        self.assertEqual((shape.update(gd, HDR), shape.live, shape._leaving), ([], {}, {}))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(unittest.TestCase):
    """Each helper's own code, run on what the Loader wrote."""
    HELPER, STACK = 0xB000, 0xD000  # (segments for the helper's own words and the stack)

    def undone(self, wake, meanwhile=lambda gd: None):
        """A druid changed by the Loader, MEANWHILE, and turned back by the helper's SHAPE_UNDO: the druid before, and after."""
        from test_dsclog_drawing import build
        exe, sym = build(os.path.join(DOS, "dsclog2.asm" if wake else "dsclog.asm"))
        tail = sym["TAIL_PARAS"] * 16
        image = struct.unpack_from("<H", exe, 8)[0] * 16 + tail
        with mock.patch.dict(globals(), ROWS=sym["shape_rows"] - tail):
            gd = Game(wake)
            shape = sh.Shape(wake, roll=lambda low, high: 1)
            shape.shown = every(wake)
            gd.guest.mem[gd.at + gd.lay.creature_scores] = 17 + 3
            before = gd.records()
            shape._change(gd, HDR, shape.rows(gd, HDR), DRUID, "wyvern")
            meanwhile(gd)
            mu = Uc(UC_ARCH_X86, UC_MODE_16)
            mu.mem_map(0, 0x100000)
            mu.mem_write(0, bytes(gd.guest.mem[:0x100000]))
            rows = sym["shape_rows"]
            mu.mem_write(TAIL * 16, exe[image:image + rows - tail - 5])
            mu.mem_write(self.HELPER * 16 + sym["shape_live"], struct.pack("<H", gd.live()))
            for name, value in dict(ax=DRUID, ds=DS, gs=self.HELPER, ss=self.STACK, sp=0x800, cs=TAIL).items():
                mu.reg_write(getattr(x86, "UC_X86_REG_" + name.upper()), value)
            mu.mem_write(self.STACK * 16 + 0x800, struct.pack("<H", 0xFFF0))
            mu.emu_start(TAIL * 16 + sym["shape_undo"] - tail, TAIL * 16 + 0xFFF0, count=5000)
            self.assertEqual(mu.reg_read(x86.UC_X86_REG_SP), 0x802)
            self.assertEqual(bytes(mu.mem_read(self.HELPER * 16 + sym["shape_live"], 2)), bytes(2))
            gd.guest.mem[:0x100000] = mu.mem_read(0, 0x100000)
            return gd, before, gd.records()

    def test_undo(self):
        for wake in (False, True):
            gd, before, after = self.undone(wake)
            self.assertEqual(after[:2], before[:2])
            self.assertEqual(after[2][0], before[2][0] | 1)  # (its script to be run)

    def test_a_spell_that_ended_meanwhile(self):
        """Strength runs out and Cat's Grace starts with no Loader to see it (#1672); a score is never past 1 to 25."""
        for wake in (False, True):
            for now, want in (((12, 16), (17, 19)), ((1, 25), (6, 25))):
                def spells(gd):
                    at = gd.at + gd.lay.creature_scores
                    gd.guest.mem[at:at + 2] = bytes(now)
                gd, before, after = self.undone(wake, spells)
                self.assertEqual(gd.guest.read(gd.at + gd.lay.creature_scores, 2), bytes(want))
                self.assertEqual(after[1], before[1])

    def site(self, wake, name, live, words, nops=0, own=(), **regs):
        """NAME's code as its INT runs it for a party with LIVE changed, WORDS put at (segment, offset) and OWN's (label, bytes)
        in the helper: the registers after."""
        from test_dsclog_drawing import build
        exe, sym = build(os.path.join(DOS, "dsclog2.asm" if wake else "dsclog.asm"))
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        start = struct.unpack_from("<H", exe, 8)[0] * 16
        mu.mem_write(self.HELPER * 16, exe[start:])  # (its tail behind it)
        mu.mem_write(self.HELPER * 16 + sym["tail_seg"], struct.pack("<H", self.HELPER + sym["TAIL_PARAS"]))
        mu.mem_write(self.HELPER * 16 + sym["shape_live"], struct.pack("<H", live))
        for (seg, off), value in words.items():
            mu.mem_write(seg * 16 + off, struct.pack("<H", value))
        for (label, at), value in ((("pp_arming", 0), nops >> 8),) if name == "pp_click" else ():
            mu.mem_write(self.HELPER * 16 + sym[label] + at, bytes((value,)))
        for label, data in own:
            mu.mem_write(self.HELPER * 16 + sym[label], data)
        mu.mem_write(LOAD * 16, bytes((0x90, 0x90, 0x90 if nops & 1 else 0x26, 0x90, 0xF4)))
        mu.mem_write(self.STACK * 16 + 0x800, struct.pack("<3H", 0, LOAD, 0x202))
        for reg, value in dict(dict(ds=DS, es=0x3000, ss=self.STACK, sp=0x800, bp=0x900, cs=self.HELPER), **regs).items():
            mu.reg_write(getattr(x86, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(self.HELPER * 16 + sym[name], LOAD * 16, count=20000)
        self.assertEqual(mu.reg_read(x86.UC_X86_REG_SP), 0x806)
        return dict({reg: mu.reg_read(getattr(x86, "UC_X86_REG_" + reg.upper())) for reg in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es", "eflags")},
                    stack=mu.mem_read(self.STACK * 16, 0x1000))

    def played(self, wake, scene, clock=lambda frames: 0):
        """How many of the game's frames SHAPE_PLAY draws, the druid's figure SCENE(frames drawn so far): (picture, slot)."""
        from unicorn import UC_HOOK_CODE, UC_HOOK_INSN
        from test_dsclog_drawing import build
        exe, sym = build(os.path.join(DOS, "dsclog2.asm" if wake else "dsclog.asm"))
        mu, lay, frames = Uc(UC_ARCH_X86, UC_MODE_16), sh.WAKE if wake else sh.SL, []
        mu.mem_map(0, 0x110000)
        mu.mem_write(self.HELPER * 16, exe[struct.unpack_from("<H", exe, 8)[0] * 16:][:0x10000])
        thing = DS * 16 + lay.things + DRUID * lay.thing_size
        frame = (DS + (0x4799 - 0x47E0 if wake else 0x42F2 - 0x4356)) * 16 + 0x34  # (from the game's own data segment)
        mu.mem_write(frame, b"\xCB")

        def stands():
            for at, word in zip((lay.picture, lay.slot), scene(len(frames))):
                mu.mem_write(thing + at, struct.pack("<H", word))

        def drawn(mu, *_):
            sp = mu.reg_read(x86.UC_X86_REG_SP)
            frames.append(struct.unpack("<H", mu.mem_read(self.STACK * 16 + sp + 4, 2))[0])
            for reg in (x86.UC_X86_REG_AX, x86.UC_X86_REG_CX, x86.UC_X86_REG_DX, x86.UC_X86_REG_BX, x86.UC_X86_REG_ES):
                mu.reg_write(reg, 0x1234)  # (the game keeps none of them)
            stands()
        mu.hook_add(UC_HOOK_CODE, drawn, begin=frame, end=frame)
        mu.hook_add(UC_HOOK_INSN, lambda mu, port, size, _: clock(len(frames)), None, 1, 0, x86.UC_X86_INS_IN)
        stands()
        for reg, value in dict(ds=DS, es=0x3000, ss=self.STACK, sp=0x800, cs=self.HELPER, di=DRUID).items():
            mu.reg_write(getattr(x86, "UC_X86_REG_" + reg.upper()), value)
        mu.mem_write(self.STACK * 16 + 0x800, struct.pack("<H", 0xFFF0))
        mu.emu_start(self.HELPER * 16 + sym["shape_play"], self.HELPER * 16 + 0xFFF0, count=200000)
        self.assertEqual((mu.reg_read(x86.UC_X86_REG_SP), mu.reg_read(x86.UC_X86_REG_IP)), (0x802, 0xFFF0))
        self.assertEqual(set(frames), {1} if frames else set())
        return len(frames)

    def test_the_turn_waits_for_the_change(self):
        """Every frame of the animation and those until the next figure is loaded; none where nothing is to be seen."""
        for wake in (False, True):
            for picture in (min(sh.shapeanim.OWN), max(sh.shapeanim.OWN)):
                self.assertEqual(self.played(wake, lambda n: (picture, 0xFFFF if n < 1 else 60) if n < 30 else (1204, 0xFFFF if n < 32 else 61)), 32)
            self.assertEqual(self.played(wake, lambda n: (1204, 0xFFFF if n < 2 else 60)), 2)  # (no animation: till it is loaded)
            self.assertEqual(self.played(wake, lambda n: (2450, 60)), 0)  # (refused)
            for picture in (min(sh.shapeanim.OWN) - 1, max(sh.shapeanim.OWN) + 1):
                self.assertEqual(self.played(wake, lambda n: (picture, 60)), 0)
            self.assertEqual(self.played(wake, lambda n: (8610, 60), clock=lambda frames: frames // 100 % 60), 400)  # (it never ends: 4 seconds)

    def test_detonate_finds_nothing_on_a_beast(self):
        """Its pack is safe too (#1677)."""
        for wake in (False, True):
            for target, want in ((DRUID, 0), (0, 5), (9, 5)):
                after = self.site(wake, "shape_blast", 1 << DRUID, {(self.STACK, 0x906): target}, ax=5, cx=77, dx=88)
                self.assertEqual((after["ax"], after["cx"], after["dx"]), (5, want, 0))

    def test_claws_on_and_by_a_beast_cut(self):
        """The game has every natural attack crushing, which nothing would hurt a mastyrial with but weapons' edges."""
        for wake in (False, True):
            for attacker, target, item, want in ((9, DRUID, -1, 0x10), (DRUID, 9, -1, 0x10), (9, 8, -1, 8), (9, DRUID, 3, 8)):
                after = self.site(wake, "kreen_claws" if wake else "ns_fist", 1 << DRUID,
                                  {(self.STACK, 0x908): target, (self.STACK, 0x8FE): item & 0xFFFF, (self.STACK, 0x8EC): 8,
                                   (self.STACK, 0x8DE): 1, (self.STACK, 0x8E0): 1, (self.STACK, 0x8F4): 0}, si=attacker)
                self.assertEqual(struct.unpack("<H", after["stack"][0x8EC:0x8EE])[0], want)

    def test_a_save_against_the_sting(self):
        """What the Loader says a foe adds, and only against the sting of the druid it is for: none at 0, for a wild wyvern's
        sting, another power of the druid's, or the druid in its own shape."""
        for wake in (False, True):
            stings, name, sum_ = ((179, 274), "prot_save", "di") if wake else ((119, 177), "probe_ring_save", "si")
            for sting in stings:
                for bonus, caster, power, live, want in ((4, DRUID, sting, 1 << DRUID, 4), (-2, DRUID, sting, 1 << DRUID, -2),
                                                         (0, DRUID, sting, 1 << DRUID, 0), (4, 9, sting, 1 << DRUID, 0),
                                                         (4, 1, sting, 1 << DRUID | 2, 0), (4, DRUID, 60, 1 << DRUID, 0),
                                                         (4, DRUID, sting, 0, 0)):
                    own = [("shape_saves", struct.pack("4b", 0, 0, bonus, 0))]
                    if wake:
                        own.append(("shape_powers", struct.pack("<4H", 0xFFFF, sting, sting, 0xFFFF)))
                    stack = {(self.STACK, 0x906): 9, (self.STACK, 0x908): caster, (self.STACK, 0x912): 1, (self.STACK, 0x914): power}
                    after = self.site(wake, name, live, stack, own=own, ax=5, bx=6, cx=7, dx=8, si=9, di=9)
                    self.assertEqual(struct.unpack("<h", struct.pack("<H", after[sum_]))[0], want, (wake, sting, bonus, caster, power, live))
                    self.assertEqual((after["bx"], after["cx"], after["dx"], after["bp"]), (6, 7, 8, 0x900))

    def test_the_button_ends_no_turn(self):
        """Where letting go of Turn Undead asks whether a fight is on, to end the turn: no for our buttons, which end it themselves."""
        for wake in (False, True):
            for arming, fight, zero in ((0, 1, False), (0, 0, True), (6, 1, True), (7, 1, True)):
                after = self.site(wake, "pp_click", 0, {(0x3000, 0x19): fight}, nops=arming << 8 | 1, ax=5, bx=6, cx=7)
                self.assertEqual(bool(after["eflags"] & 0x40), zero)
                self.assertEqual((after["ax"], after["bx"], after["cx"], after["bp"], after["ds"]), (5, 6, 7, 0x900, DS))


class IconTests(unittest.TestCase):
    def test_green(self):
        """Both icons on the tile in green, the paw's middle dark or gold, no color left of the stone's."""
        for colours in (druidicons.SHATTERED_LANDS, druidicons.WAKE_OF_THE_RAVAGER):
            stone = list(colours.green) + list(colours.old)
            earth = [[stone[(x + y) % len(stone)] if 0 < x < 15 and 0 < y < 15 else stone[0] for x in range(16)] for y in range(16)]
            for rows in druidicons.drawn(earth, colours).values():
                shown = {p for row in rows for p in row}
                self.assertLessEqual(shown, {*colours.green.values(), colours.dark, colours.light, colours.gold})
                self.assertLessEqual({colours.dark, colours.gold}, shown)


if __name__ == "__main__":
    unittest.main()
