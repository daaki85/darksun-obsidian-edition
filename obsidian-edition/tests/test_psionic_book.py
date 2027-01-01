"""Nine psionic powers by the Complete Psionics Handbook (psionicbook.py): the bytes are what the sources build, and the
patched programs' own routines, run in the emulator, do what the book has, with the rest as the game's. The routines run
from the real program (DSUN_SL, DSUN_WOTR), the far calls answered here."""

import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, psionicbook, ravager  # noqa: E402

try:
    import unicorn
    from unicorn import x86_const as r
except ImportError:
    unicorn = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ME, FRIEND, FOE = 1, 2, 5  # (numbers in the fight)
SS, DS, CODE = 0x8000, 0x7000, 0x1000  # (segments)
EFFECT = 10


class Sl:
    env, bytes_of, sources = "DSUN_SL", psionicbook.SL, {"psionic_static.asm": 0x5C8B0, "psionic_powers.asm": 0x78BA0}
    patches, size = gamepatch.PATCHES, gamepatch.GOG_SIZE
    effects, table, count, live, combat, sheet = 0x390, 0x106, 0x1E24, 0x360, 0x1665, 0x1661
    link, combat_size, sheet_size, state = 0xC37, 0x3A, 0x47, 0x1C
    team, places, place_size = 0x1D, 0x669D, 32
    bit = {"controlled": 10, "shield": 28, "static": 30, "bar": 32, "energy": 37, "graft": 49, "prayer": 73, "extra": 69}
    power = {"force": 140, "ballistic": 141, "control": 142, "barrier": 143, "energy": 145, "drain": 146, "graft": 155,
             "domination": 158, "mass": 159, "bar": 167, "static": 170}
    bits, resistance = 10, 0x29
    backs = (0x79472, 0x79483), (0x7A50A, 0x7A528), (0x7C249, 0x7C266)
    to_hit, heal, drain, strength, resist = 0x7C3E9, 0x7BC1D, 0x7BD0E, 0x7C211, 0x7A4A1
    static, damage_end, frame_dice = (0x5D5D8, 0x5D67E, 0x5D6CC), (0x79D30, 0x79D38), (-0x0E, -0x10)
    calls = {"bits": (0x598, 0x25), "find": (0x598, 0xBB), "add": (0x598, 0x39), "plus": (0x508, 0x5C),
             "spell_dice": (0x598, 0x70), "dice": (0x4E0, 0x6B), "ability": (0x508, 0x57), "rand": (0xA0, 0x2FA9),
             "mod": (0x508, 0x61), "mod_far": (0x508, 0x66)}
    saved, save, energy_half = (0x78DD0, 0x78E32), (0x79B6A, 0x79B79), (0x7B580, 0x7B59C, 0x7B5B7)
    save_frame, saved_bits = (-0x20, -0x10), -0x12


class Wake:
    env, bytes_of = "DSUN_WOTR", psionicbook.WAKE
    sources = {"rav_psionic_static.asm": 0x61540, "rav_psionic_cast.asm": 0x642E0, "rav_psionic_powers.asm": 0x83400}
    patches, size = ravager.PATCHES, ravager.WOTR_SIZE
    effects, table, count, live, combat, sheet = 0x370, 0x24D, 0x2100, 0x388, 0x19C9, 0x19C5
    link, combat_size, sheet_size, state = 0xC34, 0x31, 0x48, 0x14
    team, places, place_size = 0x15, 0x67C5, 0x25
    bit = {"controlled": 20, "shield": 47, "static": 58, "bar": 64, "energy": 74, "graft": 106, "prayer": 72, "extra": 34}
    power = {name: n + 97 for name, n in Sl.power.items()}
    bits, resistance = 16, 0x23
    backs = (0x83A59, 0x83A80), (0x84B31, 0x84B4F), (0x863E9, 0x86407)
    to_hit, heal, drain, strength, resist = 0x8599E, 0x86105, 0x862C0, 0x863B2, 0x84AB5
    static, damage_end, frame_dice = (0x61D6B, 0x61E11, 0x61E5F), (0x835FA, 0x83602), (-0x10, -0x12)
    calls = {"bits": (0x608, 0x25), "find": (0xD8, 0x61), "add": (0x608, 0x39), "plus": (0x98, 0x2A7),
             "spell_dice": (0x608, 0x70), "dice": (0x568, 0x66), "ability": (0x98, 0x4A0), "rand": (0xC8, 0x3A03),
             "last": (0xD8, 0xA8), "score": (0x98, 0xC1), "harm": (0x598, 0x7F), "record": (0xB8, 3),
             "mod": (0x98, 0x2C0), "mod_far": (0x98, 0x2D9)}
    saved, save, energy_half = (0x651DF, 0x65222), (0x66E59, 0x66E68), (0x85189, 0x851A5, 0x851C0)
    save_frame, saved_bits = (-0x0C, -0x1C), -0x20


GAMES = (Sl, Wake)
PROGRAMS = {}


def program(which, book=True):
    """The game's patched program, without the powers by the book when BOOK is False."""
    if (which, book) not in PROGRAMS:
        with open(os.path.join(os.environ[which.env], "DSUN.EXE"), "rb") as f:
            data = f.read()
        data = bytearray(gamepatch.patched(data, frozenset(), which.patches, which.size))
        for p in () if book else which.bytes_of:
            data[p.offset:p.offset + len(p.original)] = p.original
        PROGRAMS[which, book] = bytes(data)
    return PROGRAMS[which, book]


class Machine:
    """One overlay of a program in the emulator, the segments its code asks for each given memory of its own."""

    def __init__(self, which, near, book=True):
        self.which, self.exe = which, program(which, book)
        self.base = max(b for b in which.sources.values() if b <= near)
        code = bytearray(self.exe[self.base:self.base + 0x9000])
        self.data = {which.effects: 0x2000, which.live: 0x3000, 0x408 if which is Sl else 0x3D0: 0x4000, 0x3B0: 0x4400}
        for p in which.patches:  # (the helper's places, INTs, as the game had them: no helper here)
            i, end = p.offset - self.base, p.offset + len(p.original)
            if 0 <= i < len(code) and p.replacement[0] == 0xCD and not any(
                    q.offset < end and p.offset < q.offset + len(q.original) for q in which.bytes_of):
                code[i:i + len(p.original)] = p.original
        self.stubs, self.log, self.dice = {}, [], []
        for at in gamepatch.overlay_fixed(program(which, False)):
            i = at - self.base
            if 0 <= i < len(code) - 1:
                sel = struct.unpack_from("<H", code, i)[0]
                segment = self.data.get(sel) or self.stubs.setdefault(sel, 0x9000 + 0x130 * len(self.stubs))
                struct.pack_into("<H", code, i, segment)
        mu = self.mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        mu.mem_map(0, 0x200000)
        mu.mem_write(CODE * 16, bytes(code))
        for name, (sel, off) in which.calls.items():
            if sel in self.stubs:
                at = self.stubs[sel] * 16 + off
                mu.mem_write(at, b"\xcb")
                mu.hook_add(unicorn.UC_HOOK_CODE, lambda mu, at, size, name: self.far(name), name, at, at)
        mu.hook_add(unicorn.UC_HOOK_INTR, lambda mu, n, _: self.reg(IP=self.get("IP") + 1))  # (a helper's place left: its number)
        self.known = {self.stubs[sel] * 16 + off for sel, off in which.calls.values() if sel in self.stubs}
        mu.hook_add(unicorn.UC_HOOK_CODE, lambda mu, at, size, _: self.astray(at), None, 0x90000, 0xFFFFF)
        self.place = {ME: (400, 400), FRIEND: (420, 400), FOE: (600, 400)}
        self.table, self.hp, self.most, self.team = [], {}, {}, {}
        self.states, self.plus = {}, 0

    def astray(self, at):
        if at not in self.known:  # (a far call no answer is given to: call()'s assert says it)
            self.mu.emu_stop()

    def word(self, segment, offset, *values):
        self.mu.mem_write(segment * 16 + offset, struct.pack(f"<{len(values)}H", *(v & 0xFFFF for v in values)))

    def read(self, segment, offset, form="<h"):
        return struct.unpack(form, self.mu.mem_read(segment * 16 + offset, struct.calcsize(form)))[0]

    def effect(self, name, owner, caster=0, spell=0):
        self.table.append((owner, caster, spell, self.which.bit[name]))

    def set_up(self):
        w, live = self.which, self.data[self.which.live]
        self.word(DS, w.count, len(self.table))
        for i, (owner, caster, spell, kind) in enumerate(self.table):
            self.word(self.data[w.effects], w.table + EFFECT * i, owner, caster, spell, kind)
        self.word(DS, w.combat, 0x100, 0x6000)
        self.word(DS, w.sheet, 0x100, 0x6800)
        for who in range(12):
            self.word(live, w.link + 3 * who, who)
            at = 0x100 + w.combat_size * who
            self.word(0x6000, at, self.hp.get(who, 20))
            self.word(0x6000, at + 4, who)
            self.mu.mem_write(0x60000 + at + w.team, bytes([self.team.get(who, 1)]))
            self.mu.mem_write(0x60000 + at + w.state, bytes([self.states.get(who, 1)]))
            self.word(0x6800, 0x100 + w.sheet_size * who + 8, self.most.get(who, 20))
            self.word(DS, w.places + w.place_size * who, *self.place.get(who, (0, 0)))
        self.reg(DS=DS, SS=SS, ES=0x5000, CS=CODE)

    def reg(self, **values):
        for name, value in values.items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name), value & 0xFFFFFFFF)

    def get(self, name):
        return self.mu.reg_read(getattr(r, "UC_X86_REG_" + name))

    def far(self, name):
        sp = self.get("SP")
        args = struct.unpack("<8h", self.mu.mem_read(SS * 16 + sp + 4, 16))
        self.log.append((name, *args[:7]))
        ax = 0
        if name == "bits":  # (the creature, where its effects' bits go)
            bits = bytearray(20)
            for owner, _, _, kind in self.table:
                if owner == args[0]:
                    bits[kind >> 3] |= 1 << (kind & 7)
            self.mu.mem_write(SS * 16 + (args[1] & 0xFFFF), bytes(bits[:self.which.bits]))
        elif name == "find":
            ax = next((i for i, (owner, _, _, kind) in enumerate(self.table) if (owner, kind) == args[:2]), len(self.table))
        elif name == "last":
            ax = max((i for i, (owner, _, _, kind) in enumerate(self.table) if (owner, kind) == args[1::-1]), default=-1)
        elif name in ("dice", "spell_dice", "rand"):
            ax = self.dice.pop(0)
        elif name == "ability":
            ax = 16 + (args[0] == FOE)
        elif name == "plus":
            ax = self.plus
        elif name == "record":
            self.reg(DX=0x4800)
        self.reg(AX=ax)

    def call(self, at, *args):
        """The routine AT, a far call's, given ARGS: AX, signed."""
        self.set_up()
        self.mu.mem_write(0x1F0000, b"\xf4")
        self.reg(SP=0x800, BP=0x900)
        self.word(SS, 0x800, 0x0, 0x0800, *args)  # (back to 0800h:0)
        self.reg(SI=0x1111, DI=0x2222)
        self.mu.emu_start(CODE * 16 + at - self.base, 0x8000, count=20000)
        assert self.get("IP") == 0 and self.get("CS") == 0x800, "the routine didn't come back"
        assert (self.get("SP"), self.get("BP"), self.get("SI"), self.get("DI")) == (0x804, 0x900, 0x1111, 0x2222)
        return struct.unpack("<h", struct.pack("<H", self.get("AX")))[0]

    def run(self, start, *ends):
        """From START to the first of ENDS, in the frame at 900h: which."""
        stop = []
        for end in ends:
            at = CODE * 16 + end - self.base
            hook = self.mu.hook_add(unicorn.UC_HOOK_CODE, lambda mu, a, s, e: (stop.append(e), mu.emu_stop()), end, at, at)
        self.mu.emu_start(CODE * 16 + start - self.base, 0, count=20000)
        assert stop, "none of the ends reached"
        return stop[0]


@unittest.skipUnless(shutil.which("nasm"), "needs nasm")
class SourcesTests(unittest.TestCase):
    def test_built_from_the_sources(self):
        for which in GAMES:
            for source, base in which.sources.items():
                with self.subTest(source), tempfile.TemporaryDirectory() as tmp:
                    out = os.path.join(tmp, "o.bin")
                    subprocess.run(["nasm", "-f", "bin", "-o", out, source], check=True, cwd=os.path.join(HERE, "dos"))
                    with open(out, "rb") as f:
                        built = f.read()
                    mine = [p for p in which.bytes_of if base <= p.offset < base + len(built)]
                    self.assertTrue(mine)
                    for p in mine:
                        self.assertEqual(built[p.offset - base:p.offset - base + len(p.replacement)], p.replacement, p.name)
                    rest = bytearray(built)  # (and no code of the source's left out of the patches)
                    for p in mine:
                        rest[p.offset - base:p.offset - base + len(p.replacement)] = b"\xf1" * len(p.replacement)
                    self.assertEqual(set(rest), {0xF1})


def each_game(test):
    """TEST(self, which) for each game whose files are here."""
    def run(self):
        there = [which for which in GAMES if os.path.isfile(os.path.join(os.environ.get(which.env, ""), "DSUN.EXE"))]
        if not there:
            self.skipTest("needs the games' files")
        for which in there:
            with self.subTest(which.__name__):
                test(self, which)
    run.__doc__ = test.__doc__
    return run


@unittest.skipIf(unicorn is None, "unicorn isn't installed")
class PowerTests(unittest.TestCase):
    @each_game
    def test_control_body_attacks_worse(self, which):
        for book in (False, True):
            m = Machine(which, which.to_hit, book)
            m.effect("controlled", ME, FOE, which.power["control"])
            with_it = m.call(which.to_hit, FOE, ME)
            self.assertEqual(with_it, -6 if book else 0)
            m = Machine(which, which.to_hit, book)
            m.effect("controlled", ME, FOE, which.power["domination"])  # (Domination's the same effect)
            m.effect("controlled", FRIEND, FOE, which.power["control"])
            self.assertEqual(m.call(which.to_hit, FOE, ME), 0)

    @each_game
    def test_the_rest_of_to_hit_as_it_was(self, which):
        """Any effects but Control Body's: the same number, Prayer's among them."""
        rng = random.Random(1)
        for _ in range(60):
            table = [(rng.choice((ME, FRIEND, FOE)), rng.choice((ME, FOE)), 1,
                      rng.choice((which.bit["prayer"], which.bit["shield"], rng.randrange(1, 100)))) for _ in range(5)]
            table.append((ME, ME, which.power["barrier"], which.bit["shield"]))
            out = []
            for book in (False, True):
                m = Machine(which, which.to_hit, book)
                m.table, m.team = list(table), {FOE: 2}
                out.append(m.call(which.to_hit, FOE, ME))
            self.assertEqual(*out, table)

    @each_game
    def test_a_prayer_helps_the_partys_summons(self, which):
        """Wake's party is side 0 and what it summons 4 (issue 1943); SL gives a summons its summoner's side."""
        for one, other, worth in ((0, 4, 1), (4, 0, 1), (4, 4, 1), (7, 7, 1), (4, 7, -1), (7, 4, -1), (1, 4, -1), (3, 7, -1)):
            m = Machine(which, which.to_hit)
            m.effect("prayer", ME, FRIEND)
            m.team = {ME: one, FRIEND: other}
            self.assertEqual(m.call(which.to_hit, FOE, ME), worth if which is Wake or one == other else -1, (one, other))

    @each_game
    def test_heal_as_it_was(self, which):
        for hp, most, gain, state in ((5, 20, 6, 1), (18, 20, 6, 1), (20, 20, 6, 1), (26, 20, 6, 1), (-3, 20, 5, 2),
                                      (0, 20, 5, 3), (-12, 20, 5, 7), (5, 20, 0, 1)):
            out = []
            for book in (False, True):
                m = Machine(which, which.heal, book)
                m.hp[ME], m.most[ME], m.states[ME] = hp, most, state
                m.call(which.heal, ME, gain)
                at = 0x100 + which.combat_size * ME
                out.append((m.read(0x6000, at), m.read(0x6000, at + which.state, "B")))
            self.assertEqual(*out, (hp, most, gain, state))

    @each_game
    def test_no_cure_for_the_dead(self, which):
        """Issue #2054: Shattered Lands gave the dead hit points and left them dead; the sequel never did."""
        dead = 5 if which is Sl else 7
        for state, after, then in ((dead, 0, dead), (1, 6, 1), (3, 6, 1)):
            m = Machine(which, which.heal)
            m.hp[ME], m.most[ME], m.states[ME] = 0, 20, state
            m.call(which.heal, ME, 6)
            at = 0x100 + which.combat_size * ME
            self.assertEqual((m.read(0x6000, at), m.read(0x6000, at + which.state, "B")), (after, then))

    @each_game
    def test_life_draining(self, which):
        """Wounds first, the rest extra hit points for an hour, never more than 10 over the healthy total. After the spell's case the
        game gives what all the target's Extra Hit Points are worth (the most + their amounts, or as many more for one below
        it), once "or byte [bp-n],4" has asked for it. The new effect takes the old one's place, so its amount holds what was
        over already. With nothing left over there is no new one, and the game mustn't ask: an older drain's came again (a 4
        healed 7)."""
        for hp, gain, healed, extra in ((10, 6, 16, 0), (17, 6, 20, 3), (20, 6, 20, 6), (26, 6, 26, 10), (26, 2, 26, 8), (30, 5, 30, 0),
                                        (35, 5, 35, 0)):
            m = Machine(which, which.drain)
            m.hp[ME] = hp
            calls = self.drained(m, which, which.power["drain"], gain)
            self.assertEqual(m.read(0x6000, 0x100 + which.combat_size * ME), healed, (hp, gain))
            self.assertEqual([c for c in calls if c[0] == "add"],
                             [("add", ME, ME, which.power["drain"], which.bit["extra"], 3600, 0, extra)] if extra else [])
            self.assertEqual(m.get("AX") & 0xFF, 4 if extra else 0, (hp, gain))
        asks, = (p for p in which.bytes_of if p.name == "psi_drain_adds")  # (or [bp-n],al / nop)
        self.assertEqual((asks.original[:1], asks.original[3:]), (b"\x80", b"\x04"))
        self.assertEqual(asks.replacement, bytes((8, 0x46, asks.original[2], 0x90)))

    def drained(self, m, which, spell, gain):
        if which is Sl:  # (the harm's own routine, called first, does nothing here)
            m.mu.mem_write(CODE * 16 + 0x79A01 - m.base, b"\xcb")
        m.call(which.drain, FOE, ME, gain, spell)
        return m.log

    @each_game
    def test_vampiric_touch_as_it_was(self, which):
        out = []
        for book in (False, True):
            m = Machine(which, which.drain, book)
            m.hp[ME] = 12
            calls = self.drained(m, which, 39, 6)
            out.append((m.read(0x6000, 0x100 + which.combat_size * ME), [c for c in calls if c[0] == "add"]))
        self.assertEqual(*out)
        self.assertEqual(len(out[0][1]), 1)

    @each_game
    def test_graft_weapon_harm(self, which):
        for held, more in (("graft", 1), ("shield", 0)):
            m = Machine(which, which.strength)
            m.effect(held, ME)
            m.plus = 3
            self.assertEqual(m.call(which.strength, ME, 7), 10 + more)
            self.assertEqual(Machine(which, which.strength, False).call(which.strength, ME, 7), 7)

    @each_game
    def test_the_way_back_from_the_helpers(self, which):
        """Where a helper's INT comes back to bytes that are some power's now, the way on is the game's (RACE_SAVE's own
        goes past them)."""
        for back, on in which.backs:
            m = Machine(which, back)
            m.set_up()
            m.reg(SP=0x800, BP=0x900, SI=7, AX=1, DX=2)
            m.run(back, on)
            self.assertEqual((m.get("SP"), m.get("SI"), m.get("AX"), m.get("DX")), (0x800, 7, 1, 2), hex(back))

    # -- Inertial Barrier

    def barrier(self, which, harm, kinds, spell=-1, missile=1, dice=(4,), where=(420, 400), owner=ME):
        """What is left of HARM on FRIEND, at 420,400, and the calls."""
        m = Machine(which, which.damage_end[0])
        m.effect("shield", FOE, FOE, 1)
        m.effect("shield", owner, owner, which.power["barrier"])
        m.place[ME], m.dice = where, list(dice)
        m.set_up()
        attack, entry, parent, frame = 0xD00, 0xC80, 0xC00, 0x900  # (the damage routine's far entry between)
        m.word(SS, attack + which.frame_dice[0], 2)
        m.word(SS, attack + which.frame_dice[1], 6)
        m.word(SS, parent, entry)
        m.word(SS, entry, attack)
        m.word(SS, parent + 0x14, missile)
        m.word(SS, parent + 0x1C, 7)
        m.word(SS, frame, parent)
        m.word(SS, frame + 0x12, kinds)
        m.word(SS, frame + 0x14, spell)
        m.reg(SP=0x800, BP=frame, SI=harm, DI=FRIEND)
        m.run(which.damage_end[0], which.damage_end[1])
        self.assertEqual((m.get("SP"), m.get("DI"), m.get("BP")), (0x800, FRIEND, frame))
        return m.get("AX"), m.log

    @each_game
    def test_inertial_barrier(self, which):
        left, log = self.barrier(which, 9, 0x10)  # (an arrow's: the weapon's own dice, 2d6, no plus)
        self.assertEqual((left, log[0][:4]), (5, ("dice", 2, 6, 0)))
        self.assertEqual(self.barrier(which, 3, 0x10)[0], 0)
        left, log = self.barrier(which, 30, 0x02, 26, 0, (12,))  # (a fire spell's dice at its level)
        self.assertEqual((left, log[0][:4]), (18, ("spell_dice", 26, 7, 0)))
        self.assertEqual(self.barrier(which, 5, 0x08, which.power["ballistic"], 0)[0], 1)
        for kinds, spell, missile in ((0x10, -1, 0), (0x04, 58, 0), (0x80, 32, 0), (0x200, 1, 0),
                                      (0x08, which.power["force"], 0)):
            self.assertEqual(self.barrier(which, 9, kinds, spell, missile), (9, []), (kinds, spell))  # (none of its)
        for harm in (0, -4):
            self.assertEqual(self.barrier(which, harm, 0x10), (0, []))

    @each_game
    def test_inertial_barrier_covers_three_yards(self, which):
        for where, inside in (((420, 400), True), ((456, 400), True), ((457, 400), False), ((420, 364), True),
                              ((420, 363), False), ((445, 425), True), ((446, 426), False), ((3000, 400), False),
                              ((420, 1900), False)):
            self.assertEqual(self.barrier(which, 9, 0x10, where=where)[0], 5 if inside else 9, where)

    # -- Synaptic Static

    def static(self, which, user, spell, places, dice, book=True):
        """Where the user's power comes to: "stopped", or "on" to its own check."""
        m = Machine(which, which.static[0], book)
        m.effect("static", ME, ME, which.power["static"])
        m.place.update(places)
        m.dice = list(dice)
        m.set_up()
        self.scores(which, m)
        frame = 0x900
        m.word(SS, frame + 6, user)
        m.word(SS, frame + 8, spell - which.power["force"] + 2)
        m.word(SS, frame + 0x0A, 0)
        m.word(SS, frame - 4, ME)
        m.reg(SP=0x800, BP=frame, SI=user, DI=spell - which.power["force"] + 2)
        end = m.run(which.static[0], which.static[1], which.static[2])
        self.assertEqual(m.get("SP"), 0x800)
        self.assertEqual((m.get("SI"), m.get("DI")), (user, spell - which.power["force"] + 2))
        return ("stopped" if end == which.static[1] else "on"), m

    def scores(self, which, m):
        table, size, at = 0x4000, *((8, 0) if which is Sl else (3, 0x7E0))
        for n in range(33):  # (every power by the third score, no change to it)
            m.mu.mem_write(table * 16 + at + size * n, bytes([3]))

    @each_game
    def test_static_by_both_scores(self, which):
        """17 the foe's score, 15 the static's: a power goes on when its user's roll is made and the static's is failed or
        lower. Past 20 and 50 yards the static's score is worse, past 90 there is no roll."""
        near, far, farther, out = ({ME: (400, 400), FOE: (400 + yards * 12, 400)} for yards in (15, 45, 80, 91))
        for places, its in ((near, 15), (far, 13), (farther, 10), (out, None)):
            for user in range(1, 21):
                for static in range(1, 21):
                    end, m = self.static(which, FOE, which.power["ballistic"], places, (user, static))
                    goes = its is None or user <= 17 and (static > its or static < user)
                    self.assertEqual((end, len(m.dice)), ("on" if goes else "stopped", 0 if its else 2), (user, static, its))
        # (the game's: the user's score was lost, so no roll was good enough)
        self.assertEqual({self.static(which, FOE, which.power["ballistic"], near, (user, 20), False)[0]
                          for user in range(2, 21)}, {"stopped"})

    # -- Energy Containment

    @each_game
    def test_energy_containment(self, which):
        """The save's d20 doubled, no damage when it is made and half when it isn't: fire, cold and electricity alone."""
        fire, cold, shock, magic, blade = 2, 4, 0x80, 0x200, 0x10
        for held in (True, False):
            for kinds in (fire, cold, shock, magic, blade, fire | magic, 0):
                with self.subTest(held=held, kinds=kinds):
                    self.assertEqual(self.save_roll(which, held, kinds, 9), 18 if held and kinds & 0x86 else 9)
                    alone = held and kinds in (fire, cold, shock, fire | magic)
                    self.assertEqual(self.harm(which, held, kinds, 20), 10 if alone else 20)
                    self.assertEqual(self.made(which, held, kinds), (0 if alone else 50))

    def save_roll(self, which, held, kinds, d20):
        m = Machine(which, which.save[0])
        m.set_up()
        kinds_at, bits_at = which.save_frame
        m.reg(SP=0x800, BP=0x900)
        m.mu.mem_write(SS * 16 + 0x900 - 2, bytes([d20]))
        m.word(SS, 0x900 + kinds_at, kinds)
        n = which.bit["energy"]
        m.mu.mem_write(SS * 16 + 0x900 + bits_at + (n >> 3), bytes([held << (n & 7)]))
        m.run(which.save[0], which.save[1])
        return m.read(SS, 0x900 - 2, "B")

    def made(self, which, held, kinds):
        """The hundredths of the damage taken with the save made, against a spell a save halves."""
        m = Machine(which, which.saved[0])
        m.set_up()
        n = which.bit["energy"]
        m.word(SS, 0x900 - 6, 100, 0)
        m.word(SS, 0x900 + 0x0C, kinds)
        m.mu.mem_write(SS * 16 + 0x900 + which.saved_bits + (n >> 3), bytes([held << (n & 7)]))
        m.reg(SP=0x800, BP=0x900, EFLAGS=0x46)  # (ZF: the save isn't one that stops the lot)
        m.run(which.saved[0], which.saved[1])
        return m.read(SS, 0x900 - 6)

    def harm(self, which, held, kinds, harm):
        """The damage after the routine's percent (Fire Shield's half before it: 40 in, 20 at the kinds' test)."""
        m = Machine(which, which.energy_half[0])
        m.set_up()
        n = which.bit["energy"]
        m.mu.mem_write(0x50000 + 0x300 + (n >> 3), bytes([held << (n & 7)]))
        m.word(SS, 0x900 + 0x0C, kinds)
        m.reg(SP=0x800, BP=0x900, BX=0x300, SI=harm)
        m.run(which.energy_half[0] + 9, which.energy_half[1], which.energy_half[2])
        return m.get("SI")

    # -- Mind Bar

    @each_game
    def test_mind_bar(self, which):
        """75 in 100 against Domination and Mass Domination, whatever the creature's own magic resistance; against a spell
        of the mind that much more than its own; and its own alone against the rest, or without the power."""
        for held, spell, mind, chance in (
                (True, "domination", 0, 75), (True, "mass", 0, 75), (False, "domination", 0, 20), (True, "ballistic", 0, 20),
                (True, "ballistic", 0x24, 95), (False, "ballistic", 0x24, 20)):
            m = Machine(which, which.resist)
            if held:
                m.effect("bar", ME)
            m.set_up()
            spell = which.power[spell]
            m.mu.mem_write(0x68000 + 0x100 + which.sheet_size * ME + which.resistance, bytes([20]))
            m.word(*((0x4400, 0x30 + 32 * spell + 0x11) if which is Sl else (0x4800, 0x11)), mind)
            self.assertEqual(m.call(which.resist, ME, spell, 9) & 0xFF, chance, (held, spell, mind))

    @each_game
    def test_mind_bar_rolls(self, which):
        """A d100 of 75 is stopped and 76 passes (gamepatch's and ravager's resist_equal)."""
        compare, stopped, passes = (0x79BEC, 0x79BF0, 0x79BF5) if which is Sl else (0x66EEE, 0x66EF2, 0x66EF6)
        for roll, end in ((1, stopped), (75, stopped), (76, passes), (100, passes)):
            m = Machine(which, which.resist)
            m.effect("bar", ME)
            chance = m.call(which.resist, ME, which.power["domination"], 9) & 0xFF
            m = Machine(which, compare)
            m.reg(CS=CODE, SS=SS, SP=0x800, BP=0x900, AX=chance, DX=roll)
            self.assertEqual(m.run(compare, stopped, passes), end, roll)
        for number, roll, end in ((0, 1, passes), (30, 30, stopped), (30, 31, passes), (100, 100, stopped)):  # (a creature's)
            m = Machine(which, compare)
            m.reg(CS=CODE, SS=SS, SP=0x800, BP=0x900, AX=number, DX=roll)
            self.assertEqual(m.run(compare, stopped, passes), end, (number, roll))

    @each_game
    def test_project_force_asks_for_the_whole_ac(self, which):
        """The AC added to its damage is asked for as from the front, DEX and shield counted (project_force_front)."""
        start, call, spell = (0x79D05, 0x79D10, 140) if which is Sl else (0x834FA, 0x83505, 237)
        m = Machine(which, start)
        m.word(SS, 0x900 + 0x14, spell)
        m.reg(CS=CODE, DS=DS, SS=SS, SP=0x800, BP=0x900, DI=FOE)
        self.assertEqual(m.run(start, call, call + 0x0A), call)
        self.assertEqual([m.read(SS, 0x7FA + 2 * i) for i in range(3)], [FOE, FOE, 0])

    def test_mind_bar_meets_only_the_dominations(self):
        """The sequel's test for powers: the two go to Mind Bar's roll, if they touch the mind; the others go on."""
        if not os.environ.get(Wake.env):
            self.skipTest("needs the sequel's files")
        for spell, mind, end in ((255, 1, 0x84750), (256, 1, 0x84750), (255, 0, 0x8471E), (254, 1, 0x8471E), (257, 1, 0x8471E)):
            m = Machine(Wake, 0x84730)
            m.word(0x6000, 0x208, mind)
            m.word(SS, 0x908, 0x200, 0x6000)
            m.reg(CS=CODE, DS=DS, SS=SS, SP=0x800, BP=0x900, SI=spell)
            self.assertEqual(m.run(0x84730, 0x84750, 0x8471E), end, (spell, mind))


if __name__ == "__main__":
    unittest.main()
