"""Those who follow the party keep up with it (gamepatch and ravager "follower_pace", "far_search"), and those who
stand are no wall ("follower_squares", "gather_marks"): the games' own code and the Loader's, run on made-up places."""
import os
import struct
import sys
import unittest

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import gamepatch, ravager

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
CODE, DS, SS = 0x3000, 0x5000, 0x7000  # segments
BP, LONG = 0x700, 87  # (LONG: the test's own length; a search is made if it is run to its end)
# (the program, the patches, the test's place, the game's clock, the last far search's time)
GAMES = {"Shattered Lands": (SL, gamepatch.PATCHES, 0x203C8, 0x11D6, 0x164C),
         "Wake of the Ravager": (WOTR, ravager.PATCHES, 0x23C3B, 0x145E, 0x19AE)}


def patch(patches, name):
    return next(p for p in patches if p.name == name)


@unittest.skipIf(Uc is None or not (SL and WOTR), "needs unicorn and both games' files")
class FarSearchTests(unittest.TestCase):
    def searches(self, game, patched, distance, since, who=9, last=0):
        """Whether creature WHO, DISTANCE squares from its goal, looks for a way SINCE ticks after LAST's search; the
        time noted then (None: the old one) and by whom."""
        folder, patches, at, clock, noted = GAMES[game]
        base, now = at - 0x1000, 100000
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            f.seek(base)
            code = bytearray(f.read(0x2000))
        test = patch(patches, "far_search")
        self.assertEqual((bytes(code[0x1000:0x1000 + LONG]), len(test.original), len(test.replacement)),
                         (test.original, LONG, LONG))
        if patched:
            code[0x1000:0x1000 + LONG] = test.replacement
        measure = code.index(b"\x9a", 0x1000) + 1  # (the call that measures: here it answers DISTANCE)
        struct.pack_into("<HH", code, measure, 0, CODE - 0x100)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16, bytes(code))
        mu.mem_write((CODE - 0x100) * 16, b"\xb8" + struct.pack("<H", distance) + b"\xcb")
        mu.mem_write(DS * 16 + clock, struct.pack("<I", now))
        mu.mem_write(DS * 16 + noted, struct.pack("<I", now - since))
        if patched:
            mu.mem_write(DS * 16 + noted + 2, struct.pack("<H", last))
        for register, value in ((r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_CS, CODE),
                                (r.UC_X86_REG_SP, 0x600), (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_SI, who)):
            mu.reg_write(register, value)
        ip = 0x1000
        for _ in range(80):
            mu.emu_start(mu.reg_read(r.UC_X86_REG_CS) * 16 + ip, 0, count=1)
            ip = mu.reg_read(r.UC_X86_REG_IP)
            if mu.reg_read(r.UC_X86_REG_CS) == CODE and not 0x1000 <= ip < 0x1000 + LONG:
                break
        else:
            self.fail("never ended")
        time, by = struct.unpack("<HH", mu.mem_read(DS * 16 + noted, 4))
        return ip == 0x1000 + LONG, None if time == (now - since) & 0xFFFF else time == now & 0xFFFF, by

    def test_a_near_way_is_always_looked_for(self):
        for game in GAMES:
            self.assertEqual(self.searches(game, True, 24, 0)[:2], (True, None))

    def test_a_far_one_notes_its_time(self):
        for game in GAMES:
            with self.subTest(game):
                self.assertEqual(self.searches(game, True, 25, 40), (True, True, 9))
                # the game's own notes it only once a way is found, so one with no way looks at every turn
                self.assertEqual(self.searches(game, False, 25, 40)[:2], (True, None))

    def test_the_next_waits_and_all_get_their_turn(self):
        for game in GAMES:
            for who, last, since, looks in ((9, 5, 10, False), (9, 5, 18, True), (5, 9, 18, False), (5, 9, 26, True),
                                            (9, 9, 18, False), (9, 9, 26, True)):
                with self.subTest(game, who=who, last=last, since=since):
                    self.assertEqual(self.searches(game, True, 40, since, who, last)[0], looks)

    def test_the_games_own_note_is_gone(self):
        for game, (folder, patches, *_rest) in GAMES.items():
            note = patch(patches, "far_search_time")
            self.assertEqual(note.replacement, b"\x90" * len(note.original), game)


# (the program, its patches, its segment's place in the file, the orders' table less order 1's row, the routine that measures,
# the test of a figure's squares, the things' records, their size, where a record has its wait, and where the steps go on)
STEPS = {"Shattered Lands": (SL, gamepatch.PATCHES, 0x1F4A0, 0x20CEB, 0x22045, 0x2067B, 0x6694, 0x20, 0x14,
                              (0x208B5, 0x209D1, 0x209EF, 0x20A31)),
         "Wake of the Ravager": (WOTR, ravager.PATCHES, 0x22600, 0x245B5, 0x25BEF, 0x23F2C, 0x67BB, 0x25, 0x15,
                                 (0x2417D, 0x24299, 0x242BB, 0x242FD))}
WALK_UP, FOLLOW, GO_FOR = 10, 11, 18
WHO = 7


@unittest.skipIf(Uc is None or not (SL and WOTR), "needs unicorn and both games' files")
class StepTests(unittest.TestCase):
    def step(self, game, patched, order, distance, walks=True, crowded=False):
        """(where ORDER's step goes on for WHO, DISTANCE squares from the leader, the wait of WHO's figure after it).
        CROWDED: another creature stands on WHO's square."""
        folder, patches, segment, table, far, squares, things, size, wait, ends = STEPS[game]
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            program = bytearray(f.read())
        for p in patches:
            if patched and p.name.startswith("follower"):
                self.assertEqual(program[p.offset:p.offset + len(p.original)], p.original, p.name)
                program[p.offset:p.offset + len(p.original)] = p.replacement
        program[far:far + 4] = b"\xb8" + struct.pack("<H", distance) + b"\xcb"
        program[squares:squares + 4] = b"\xb8" + struct.pack("<h", -crowded) + b"\xcb"
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16, bytes(program[segment:segment + 0x4000]))
        thing = DS * 16 + things + WHO * size
        mu.mem_write(thing, bytes((0x10 | walks,)))
        mu.mem_write(thing + wait, b"\x32")
        for register, value in ((r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_CS, CODE),
                                (r.UC_X86_REG_SP, 0x600), (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_SI, WHO)):
            mu.reg_write(register, value)
        ip, = struct.unpack_from("<H", program, table + 2 * (order - 1))
        for _ in range(60):
            mu.emu_start(CODE * 16 + ip, 0, count=1)
            ip = mu.reg_read(r.UC_X86_REG_IP)
            if ip + segment in ends:
                break
        else:
            self.fail("never ended")
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x600)
        return ip + segment, mu.mem_read(thing + wait, 1)[0]

    def test_each_goes_on_where_the_games_own_does(self):
        for game in STEPS:
            for order in (WALK_UP, FOLLOW, GO_FOR):
                for distance in (0, 1, 2, 3, 4, 5, 999):
                    with self.subTest(game, order=order, distance=distance):
                        self.assertEqual(self.step(game, True, order, distance)[0], self.step(game, False, order, distance)[0])

    def test_a_follower_waits_only_as_it_stands(self):
        """One beside the leader ran through its idle movement at sixteen times its speed."""
        for game in STEPS:
            for distance in (1, 9):
                with self.subTest(game, distance=distance):
                    self.assertEqual(self.step(game, True, FOLLOW, distance)[1], 0)
                    self.assertEqual(self.step(game, True, FOLLOW, distance, walks=False)[1], 0x32)

    def test_a_follower_near_enough_stops_only_on_a_square_of_its_own(self):
        for game, (*_rest, (stand, _keep, _open, go_on)) in STEPS.items():
            for distance, crowded, end in ((2, False, stand), (2, True, go_on), (0, True, go_on), (3, False, go_on)):
                with self.subTest(game, distance=distance, crowded=crowded):
                    self.assertEqual(self.step(game, True, FOLLOW, distance, crowded=crowded)[0], end)


# (the program, its patches, its header's size, the squares' routines' segment in the file, "taken", "remark", the test of a
# square, the data segment and the tables' (in the loaded program), kinds, orders, records and their size, a record's x, the
# word that says a fight is on, the walk map's pointer, where the members were last marked, the pointer to their hit points)
SQUARES = {"Shattered Lands": (SL, gamepatch.PATCHES, 0x5400, 0x196F0, 0x3AF, 0x242, 0xDC, 0x5000, 0x3972, 0xC36, 0x8AA, 0x6694,
                               0x20, 9, 0x377E * 16 + 0x19, 0x556,
                               0x546, 0x1665),
           "Wake of the Ravager": (WOTR, ravager.PATCHES, 0x5200, 0x1ACF0, 0x27F, 0x210, 0xE1, 0x5000, 0x3F49, 0xC33, 0x8A7, 0x67BB,
                                   0x25, 10, 0x3C10 * 16 + 0x19, 0x538,
                                   0x528, 0x19C9)}
MAP, HITS, OTHER = 0x7800, 0x7C00, 0x100  # (segments: the walk map's; the sheets'; one that isn't the routines' own)
STANDS, WALKS, AWAY, TAKEN = 0x10, 0x31, 0x90, 0x60
X, Y = 30, 40


@unittest.skipIf(Uc is None or not (SL and WOTR), "needs unicorn and both games' files")
class SquareTests(unittest.TestCase):
    def load(self, game, people, mark=TAKEN, fight=0, alive=True, dead=None):
        """The program in memory with PEOPLE, {number: (flags, order)}, on the square X, Y, which has MARK."""
        folder, patches, header, _base, _taken, _remark, _test, ds, tables, kinds, orders, records, size, place, on, map_at, own, hp = (
            SQUARES[game])
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            program = bytearray(f.read(header + ds * 16))
        for p in patches:
            if p.name.startswith("follower"):
                program[p.offset:p.offset + len(p.original)] = p.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(0, bytes(program[header:]))
        mu.mem_write(tables * 16 + kinds, bytes(48 * 3))
        for number, (flags, order) in people.items():
            mu.mem_write(tables * 16 + kinds + 3 * number, b"\x02" + struct.pack("<H", number == dead))
            mu.mem_write(tables * 16 + orders + 0x13 * number, struct.pack("<H", order))
            mu.mem_write(ds * 16 + records + size * number, bytes((flags,)))
            mu.mem_write(ds * 16 + records + size * number + place, struct.pack("<HH", X * 16 + 8, Y * 16 + 8))
        mu.mem_write(on, struct.pack("<H", fight))
        mu.mem_write(ds * 16 + map_at, struct.pack("<HH", 0, MAP))
        mu.mem_write(ds * 16 + 0x19B6, struct.pack("<h", -1))  # (the sequel's: no kind of floor asked for)
        mu.mem_write(MAP * 16 + Y * 128 + X, bytes((mark,)))
        mu.mem_write(ds * 16 + own, struct.pack("<HH", X, Y) * 4)
        mu.mem_write(ds * 16 + hp, struct.pack("<HH", 0, HITS))
        mu.mem_write(HITS * 16, struct.pack("<H", 9 * alive) + bytes(0x3A))  # (sheet 1 is a dead one's)
        mu.reg_write(r.UC_X86_REG_DS, ds)
        mu.reg_write(r.UC_X86_REG_SS, SS)
        return mu

    def call(self, mu, game, routine, *words, caller=OTHER):
        """AX after a far call of ROUTINE with WORDS, made by a routine that a far call from segment CALLER made."""
        _folder, _patches, header, base, *_rest = SQUARES[game]
        segment = (base - header) // 16
        mine = 0x1000  # (the calling routine's segment: its frame has CALLER's return address)
        mu.mem_write(SS * 16 + 0x5F0, struct.pack("<HHH", 0, 0x10, caller if caller != "own" else mine))
        stack = struct.pack(f"<HH{len(words)}H", 0xFFF0, mine, *(word & 0xFFFF for word in words))
        mu.mem_write(SS * 16 + 0x500, stack)
        for register, value in ((r.UC_X86_REG_SP, 0x500), (r.UC_X86_REG_BP, 0x5F0), (r.UC_X86_REG_SI, 0x1234),
                                (r.UC_X86_REG_CS, segment)):
            mu.reg_write(register, value)
        mu.emu_start(segment * 16 + routine, mine * 16 + 0xFFF0, count=20000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_CS), mu.reg_read(r.UC_X86_REG_IP)), (mine, 0xFFF0), "never came back")
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BP), mu.reg_read(r.UC_X86_REG_SI)),
                         (0x504, 0x5F0, 0x1234))
        return mu.reg_read(r.UC_X86_REG_AX)

    def shut(self, game, people, caller=OTHER, row=Y, **more):
        return bool(self.call(self.load(game, people, **more), game, SQUARES[game][4], X, row, caller=caller) & 0xFF)

    def test_whoever_follows_is_no_wall_outside_a_fight(self):
        follower, walker, other, member = (STANDS, FOLLOW), (WALKS, FOLLOW), (STANDS, 0), (STANDS, 0)
        for game in SQUARES:
            for name, people, more, shut in (
                    ("one who follows", {7: follower}, {}, False), ("walking", {7: walker}, {}, False),
                    ("two who follow", {7: follower, 47: follower}, {}, False),
                    ("in a fight", {7: follower}, {"fight": 1}, True), ("another creature", {7: other}, {}, True),
                    ("one who follows and is away", {7: (AWAY, FOLLOW)}, {}, True), ("a member", {2: member}, {}, True),
                    ("a thing", {}, {}, True), ("free", {}, {"mark": 0}, False)):
                with self.subTest(game, square=name):
                    self.assertEqual(self.shut(game, people, **more), shut)

    def test_nobody_looks_for_a_place_to_stop_where_somebody_stands(self):
        for game in SQUARES:
            for name, people, mark, shut in (("one who follows", {7: (STANDS, FOLLOW)}, TAKEN, True), ("free", {}, 0, False),
                                             ("the one who looks", {7: (STANDS, FOLLOW)}, 0, False),
                                             ("two there, the mark off", {7: (STANDS, FOLLOW), 8: (STANDS, FOLLOW)}, 0, True)):
                with self.subTest(game, square=name):
                    self.assertEqual(self.shut(game, people, caller="own", mark=mark), shut)

    def test_a_crowded_square_is_told(self):
        for game in SQUARES:
            for people, shut in (({7: (STANDS, FOLLOW)}, False), ({}, False), ({7: (STANDS, FOLLOW), 1: (STANDS, 0)}, True),
                                 ({7: (STANDS, FOLLOW), 8: (AWAY, 0)}, False)):
                with self.subTest(game, people=people):
                    self.assertEqual(self.shut(game, people, row=Y | 0x4000), shut)

    def test_whoever_stays_marks_the_square_again(self):
        """(One who leaves a square takes its mark away.)"""
        for game in SQUARES:
            for name, leaves, people, more, marked in (
                    ("nobody else", 9, {}, {}, False), ("one who follows", 9, {7: (STANDS, FOLLOW)}, {}, True),
                    ("one who follows, a member leaves", 0, {7: (STANDS, FOLLOW)}, {}, True),
                    ("the leader", 9, {1: (STANDS, 0)}, {}, True),
                    ("a dead member, as the game's own marking", 9, {1: (STANDS, 0)}, {"alive": False}, False),
                    ("a dead member, a member leaves", 0, {1: (STANDS, 0)}, {"dead": 1}, False),
                    ("the leader, a member leaves", 0, {1: (STANDS, 0)}, {}, True),
                    ("one who walks too", 9, {7: (WALKS, FOLLOW)}, {}, False),
                    ("in a fight", 9, {7: (STANDS, FOLLOW)}, {"fight": 1}, False)):
                with self.subTest(game, stays=name):
                    mu = self.load(game, {leaves: (WALKS, FOLLOW), **people}, mark=0, **more)
                    self.call(mu, game, SQUARES[game][5], leaves, X, Y)
                    self.assertEqual(mu.mem_read(MAP * 16 + Y * 128 + X, 1)[0], TAKEN * marked)

    def test_the_shorter_neighbours_do_what_the_games_own_did(self):
        """The two that take a square's 40h and 80h away, and the one that takes the party's marks off."""
        for game, (free, lift, own, ds) in {"Shattered Lands": (0x20F, 0x26D, 0x546, 0x5000),
                                            "Wake of the Ravager": (0x1DD, 0x648, 0x528, 0x5000)}.items():
            with self.subTest(game):
                for routine, left in ((free, 0xBF), (free + 0x2F, 0x7F)):
                    mu = self.load(game, {}, mark=0xFF)
                    self.call(mu, game, routine, X, Y)
                    self.assertEqual(mu.mem_read(MAP * 16 + Y * 128 + X, 1)[0], left)
                mu = self.load(game, {0: (STANDS, 0), 1: (AWAY, 0), 3: (STANDS, 0)}, mark=0)
                for n in range(4):
                    mu.mem_write(ds * 16 + own + 4 * n, struct.pack("<HH", X + n, Y))
                    mu.mem_write(MAP * 16 + Y * 128 + X + n, bytes((TAKEN,)))
                self.call(mu, game, lift)
                self.assertEqual(bytes(mu.mem_read(MAP * 16 + Y * 128 + X, 4)), bytes((0, TAKEN, TAKEN, 0)))


if __name__ == "__main__":
    unittest.main()
