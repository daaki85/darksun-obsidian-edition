"""Prismatic Spray's seven rays in Wake of the Ravager (dsloader/prismatic.py, DSCLOG2's PRISMATIC SPRAY): the helper's
rows against the module's, its three sites at the game's patched places in an emulated CPU (a creature's rays, the
spell's record while each is at work and after, the creature come to again, one that falls), the record's own fixes, and
the dice log's lines. nasm and unicorn where needed; the game's files (DSUN_WOTR) for the places in its program."""
import os
import re
import shutil
import struct
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import combatlog, prismatic, ravager, ravhigh, ravpriest  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_INTR, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

ASM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog2.asm")
TSR, DS, SS, CODE, RING = 0x1000, 0x6000, 0x7000, 0x5000, 0x8000  # (RING: the dice log's entries)
CREATURES, SHEETS = 0x4000, 0x4200
BUFFER, CURRENT, SEED = 0x4277, 0x0F4B, 0x384A  # (DS: the one record in memory, whose it is, the game's seed)
COPY = 0x900  # (SS: the loop's own copy of the record, at [BP-12h])
FIGHTERS = 0x3F49 - 0x47E0 + DS
BP, TARGET, PLACE = 0x600, 5, 3
SPRAY = bytes.fromhex("06000014100000" "3c0000002806ffff0cff0040ffffff7c38ff00000200010" "0a1")  # (record 90, as mended)
NEXT, DONE, LOAD = "avenger_cause_area", "prismatic_spray_next", "prismatic_spray_record"
PATCH = {p.name: p for p in ravager.PATCHES if p.name in (NEXT, DONE, LOAD)}


class Tables(unittest.TestCase):
    def test_the_helpers_rows_are_the_rays(self):
        with open(ASM, encoding="utf-8") as f:
            src = f.read()
        block = src[src.index("\npr_rows:"):src.index("\npr_target ") + 1]
        rows = re.findall(r"\n        dw (\d+) .*\n        db (.+?)(?: *;.*)?(?=\n)", block)
        self.assertEqual(len(rows), len(prismatic.RAYS) + 2)  # (then PR_NONE's and a star's)
        self.assertEqual(int(rows[ravpriest.STAR_ROW][0]), ravpriest.STAR_DAMAGE)
        self.assertEqual(rows[ravpriest.STAR_ROW][1].split(",")[-1].strip(), hex(ravhigh.NO_SAVE).replace("a", "A"))
        for ray, (damage, fields) in zip(prismatic.RAYS, rows):
            self.assertEqual(int(damage), ray.damage, ray.name)
            made = prismatic.record(bytes(32), prismatic.RAYS.index(ray))
            self.assertEqual(bytes(int(v, 0) for v in fields.split(",")),
                             bytes(made[at] for at in (4, 5, 6, 7, 8, 0x11, 0x12, 0x19, 0x1A, 0x1B, 0x1F)), ray.name)
        for name, value in (("PR_SPELL", prismatic.SPELL), ("PR_BLIND_HD", prismatic.BLIND_BELOW),
                            ("PR_BLIND", prismatic.COLOURS), ("MN_RAY", prismatic.MANUAL_RAY)):
            self.assertRegex(src, rf"\n{name} +equ {value}\b")

    def test_the_book(self):
        """The Player's Handbook's table: 20, 40, 80 and poison, stone, insanity, another plane."""
        self.assertEqual([(ray.name, ray.damage, ray.save >> 5) for ray in prismatic.RAYS[:7]],
                         [("red", 20, 5), ("orange", 40, 5), ("yellow", 80, 5), ("green", 40, 1), ("blue", 0, 3),
                          ("indigo", 0, 2), ("violet", 10000, 5)])

    def test_the_record_does_nothing_of_its_own(self):
        made = bytearray(bytes.fromhex("06000014100000" "3c0000002806ffff0cff0040ffffff7c38ff46010200080401"))
        for name, (spell, field, was, now) in ravager.RAV_SPELL_FIXES.items():
            if spell == prismatic.SPELL:
                self.assertTrue(name.startswith("prismatic_spray"), name)
                self.assertEqual(bytes(made[field:field + len(was)]), was, name)
                made[field:field + len(now)] = now
        self.assertEqual(bytes(made), SPRAY)

    def test_flesh_to_stone_lasts_as_the_blue_ray(self):
        """Flesh to Stone's record (79), which Prismatic Wall and Sphere cast too: the blue ray's effect and time."""
        made = bytearray(bytes.fromhex("04780001100000" "3c00010000047020080200c0ff152080ffff4600000001" "00a1"))
        spell, field, was, now = ravager.RAV_SPELL_FIXES["flesh_to_stone_lasts"]
        self.assertEqual((spell, bytes(made[field:field + len(was)])), (79, was))
        made[field:field + len(now)] = now
        blue = prismatic.RAYS[4]
        self.assertEqual((made[4], *struct.unpack_from("<Hh", made, 5), made[0x19]), (blue.time, 0, blue.unit, blue.effect))
        self.assertEqual(made[0x1F] >> 5, 5)  # (its own save, against a spell, as the game's manual)
        # (the wall's and the sphere's other layers, casts of their own records, turn no one to stone)
        for name, wall in (("prismatic_wall_layers", 100), ("prismatic_sphere_layers", 109)):
            self.assertEqual(ravager.RAV_SPELL_FIXES[name], (wall, 0x19, bytes([blue.effect]), b"\0"))

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "DSUN_WOTR not set")
    def test_places(self):
        with open(os.path.join(os.environ["DSUN_WOTR"], "DSUN.EXE"), "rb") as f:
            exe = f.read()
        for patch in PATCH.values():
            self.assertEqual(exe[patch.offset:patch.offset + len(patch.original)], patch.original, patch.name)
        # (the loop: the call to the routine that does the spell, right before DONE's; one creature on after it)
        self.assertEqual(exe[0x7E7CE:0x7E7D6], bytes.fromhex("9a6b0098 0583c41a".replace(" ", "")))
        self.assertEqual(exe[0x7E83B:0x7E83E], bytes.fromhex("ff46e0"))
        # (the wall's poison layer: its kinds in the call's push, and the test of its damage before the slaying)
        poison, saved = (next(p for p in ravager.PATCHES if p.name == n) for n in ("prismatic_wall_poison", "prismatic_wall_saved"))
        self.assertEqual(exe[0x7F4E8:0x7F4EE], bytes.fromhex("666864000100"))
        self.assertEqual(exe[0x7F4F8:0x7F50D], bytes.fromhex("a80174116668ffffe8036aff569a7f00980583c408"))
        self.assertEqual((poison.offset, struct.unpack("<H", poison.replacement)[0]), (0x7F4EC, 0x0801))
        self.assertEqual((saved.offset, saved.replacement[1]), (0x7F4FA, saved.original[1]))


class Machine:
    """The helper in an emulated CPU, with combatant TARGET a creature of LEVELS, and the Spray's record in memory."""

    def __init__(self, levels=(9, 0, 0), state=1, kind=2, seed=1):
        from test_dsclog import real_mode_interrupt
        from test_dsclog_drawing import build
        exe, self.sym = build(ASM)
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        mu.mem_write(TSR * 16, exe[struct.unpack_from("<H", exe, 8)[0] * 16:])
        mu.mem_write(TSR * 16 + self.sym["ring_seg"], struct.pack("<H", RING))
        mu.mem_write(ravager.VEC_SITE * 4, struct.pack("<HH", self.sym["site_int"], TSR))
        mu.mem_write(FIGHTERS * 16 + 0xC33 + TARGET * 3, struct.pack("<BH", kind, 7))
        mu.mem_write(DS * 16 + 0x19C9, struct.pack("<HH", 0, CREATURES))
        mu.mem_write(DS * 16 + 0x19C5, struct.pack("<HH", 0, SHEETS))
        mu.mem_write(CREATURES * 16 + 7 * 0x31 + 4, struct.pack("<H", 2))
        mu.mem_write(SHEETS * 16 + 2 * ravager.SHEET_SIZE + 0x1E, bytes(levels))
        mu.mem_write(DS * 16 + SEED, struct.pack("<I", seed))
        self.state(state)
        self.load(prismatic.SPELL, SPRAY)
        self.word(-0x1A, TARGET)
        self.word(-0x20, PLACE)
        self.word(-0x22, 0)
        self.word(-0x12, COPY)
        self.word(-0x10, SS)
        mu.mem_write(SS * 16 + COPY, SPRAY)

    def state(self, value):
        self.mu.mem_write(CREATURES * 16 + 7 * 0x31 + 0x14, bytes((value,)))

    def load(self, spell, rec):
        self.mu.mem_write(DS * 16 + BUFFER, rec)
        self.mu.mem_write(DS * 16 + CURRENT, struct.pack("<H", spell))

    def record(self):
        return bytes(self.mu.mem_read(DS * 16 + BUFFER, 32))

    def word(self, at, value=None):
        if value is not None:
            self.mu.mem_write(SS * 16 + BP + at, struct.pack("<H", value & 0xFFFF))
        return struct.unpack("<H", self.mu.mem_read(SS * 16 + BP + at, 2))[0]

    def tail(self, name, size=2):
        return int.from_bytes(self.mu.mem_read(TSR * 16 + self.sym[name], size), "little")

    def site(self, name, **regs):
        mu, code = self.mu, PATCH[name].replacement
        at = 0x100 * sorted(PATCH).index(name)
        mu.mem_write(CODE * 16 + at, code + b"\xF4")
        kept = dict(eax=0x1111, ebx=0x2222, ecx=0x3333, edx=0x4444, esi=2, edi=prismatic.SPELL, es=0x1234, fs=0, gs=0)
        kept.update(regs)
        for key, value in dict(cs=CODE, ds=DS, ss=SS, esp=0x500, ebp=BP, eflags=0x202, **kept).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + key.upper()), value)
        mu.emu_start(CODE * 16 + at, CODE * 16 + at + len(code), count=200000)
        got = {key: mu.reg_read(getattr(r, "UC_X86_REG_" + key.upper())) for key in (*kept, "ds", "esp", "ebp", "ip")}
        assert (got["ds"], got["esp"], got["ebp"], got["ip"]) == (DS, 0x500, BP, at + len(code)), got
        for key in ("ebx", "ecx", "edx", "esi", "edi", "es"):
            assert got[key] == kept[key], (key, got)
        return got

    def said(self):
        """The dice log's entry's frame (the helper's MN_FRAME): creature, ray, which, hit dice."""
        return struct.unpack("<4H", self.mu.mem_read(TSR * 16 + self.sym["mn_frame"], 8))

    def strike(self, fell=None):
        """Every pass of the game's loop for the creature: [(what was said, its damage, the record at work)]."""
        out = []
        for _ in range(5):
            self.mu.mem_write(TSR * 16 + self.sym["mn_frame"], struct.pack("<4H", *[0xFFFF] * 4))
            self.site(NEXT, eax=0)
            assert self.word(-0x14) == self.word(-0x16)
            out.append((self.said(), self.word(-0x14), self.record()))
            assert bytes(self.mu.mem_read(SS * 16 + COPY + 0x1A, 2)) == self.record()[0x1A:0x1C]  # (the damage's kinds)
            if fell is not None:
                self.state(fell)
            self.site(DONE, eax=0x0701)
            assert self.record() == SPRAY and self.word(-0x22) == 1
            if self.word(-0x20) == PLACE:
                return out
            assert self.word(-0x20) == PLACE - 1
            self.word(-0x20, PLACE)  # (the loop's own "inc")
        raise AssertionError("the loop never goes on")


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class Rays(unittest.TestCase):
    def test_each_ray(self):
        """800 creatures of 9 hit dice: the seven colours and the eighth's two, each the module's row, about 1 in 8."""
        m = Machine()
        seen = Counter()
        for _ in range(800):
            passes = m.strike()
            for (who, ray, which, dice), damage, rec in passes:
                self.assertEqual((who, dice), (TARGET, 9))
                self.assertLess(ray, prismatic.COLOURS)
                self.assertEqual(damage, prismatic.RAYS[ray].damage)
                self.assertEqual(rec, prismatic.record(SPRAY, ray))
            self.assertEqual([said[2] for said, _, _ in passes], [0] if len(passes) == 1 else [1, 2])
            seen[passes[0][0][1] if len(passes) == 1 else "two"] += 1
        self.assertEqual(set(seen), {*range(7), "two"})
        self.assertTrue(all(65 <= n <= 140 for n in seen.values()), seen)

    def test_the_weaker_are_blinded_last(self):
        for levels, blind in (((7, 0, 0), True), ((8, 0, 0), False), ((3, 7, 5), True), ((3, 5, 8), False)):
            passes = Machine(levels, seed=5).strike()
            self.assertEqual([said[1] == prismatic.COLOURS for said, _, _ in passes],
                             [False] * (len(passes) - blind) + [True] * blind, levels)
            if blind:
                said, damage, rec = passes[-1]
                self.assertEqual((said[3], damage), (max(levels), 0))
                self.assertEqual((rec[4], rec[0x19], rec[0x1F] & 1), (0x42, 10, 0))  # (2d4 rounds of Blind, no save)

    def test_one_that_falls_is_struck_no_more(self):
        """Out Cold, Dying, Petrified, Dead or Gone by its first ray: neither its second nor the blindness."""
        for fell in (3, 4, 6, 7, 8):
            m = Machine((2, 0, 0))
            self.assertEqual(len(m.strike(fell)), 1)
            m.state(1)
            self.assertGreaterEqual(len(m.strike()), 2)  # (the next creature its own rays)

    def test_a_thing_or_one_down_takes_nothing(self):
        for made in (dict(kind=1), dict(state=7), dict(state=4)):
            (said, damage, rec), = Machine(**made).strike()
            self.assertEqual((said, damage), ((0xFFFF,) * 4, 0))
            self.assertEqual((rec[0x19], rec[0x1F] & 1), (0, 0))

    def test_the_record_read_again_mid_ray(self):
        """Another spell's record read in between, then the Spray's from the file: its ray again, then its own bytes."""
        m = Machine()
        m.site(NEXT, eax=0)
        ray = prismatic.record(SPRAY, m.said()[1])
        self.assertEqual(m.record(), ray)
        m.load(0, bytes(range(32)))
        m.site(LOAD, esi=40)
        self.assertEqual((m.record(), m.tail("pr_on", 1)), (bytes(range(32)), 1))
        self.assertEqual(struct.unpack("<H", m.mu.mem_read(DS * 16 + CURRENT, 2))[0], 40)
        m.load(0, SPRAY)
        m.site(LOAD, esi=prismatic.SPELL)
        self.assertEqual(m.record(), ray)
        m.site(DONE, eax=0)
        self.assertEqual(m.record(), SPRAY)
        m.load(0, SPRAY)  # (no ray at work: as the file has it)
        m.site(LOAD, esi=prismatic.SPELL)
        self.assertEqual(m.record(), SPRAY)

    def test_another_spells_buffer_is_left_alone(self):
        m = Machine()
        m.site(NEXT, eax=0)
        m.load(40, bytes(range(32)))
        m.site(DONE, eax=0)
        self.assertEqual(m.record(), bytes(range(32)))

    def test_stone_holds_as_paralysis_does(self):
        """The game's tests of Paralyzed (69) in the effects' bits take Petrified (70) too, and no other."""
        for name in ("petrified_acts", "petrified_turn", "petrified_speed"):
            patch, = (p for p in ravager.PATCHES if p.name == name)
            self.assertEqual((patch.original[:3], patch.original[3], patch.replacement[3]),
                             (patch.replacement[:3], 1 << 69 % 8, 1 << 69 % 8 | 1 << 70 % 8))

    def test_other_spells(self):
        m = Machine()
        m.word(-0x16, 60)
        m.site(NEXT, eax=33, edi=26)
        self.assertEqual((m.word(-0x14), m.word(-0x16), m.record()), (33, 60, SPRAY))
        got = m.site(DONE, eax=0x0702, edi=26)
        self.assertEqual((got["eax"] & 0xFFFF, m.word(-0x22), m.word(-0x20)), (2, 2, PLACE))


class Lines(unittest.TestCase):
    def test_lines(self):
        self.assertEqual(prismatic.line("Draxan", 0, 0, 15),
                         ["Prismatic Spray strikes Draxan: 1d8 = 1, a red ray: 20 damage, half on a save"])
        self.assertEqual(prismatic.line("Draxan", 1, 1, 15),
                         ["Prismatic Spray strikes Draxan: 1d8 = 8, two rays, an orange ray: 40 damage, half on a save"])
        self.assertEqual(prismatic.line("Draxan", 4, 2, 15),
                         ["Prismatic Spray strikes Draxan again: a blue ray: turned to stone, unless it saves"])
        self.assertEqual(prismatic.line("Draxan", 7, 0, 5),
                         ["Prismatic Spray blinds Draxan too, 2d4 rounds: 5 hit dice, under 8 (no save)"])
        immune, = prismatic.line("Skeleton", 7, 0, 3, True)
        self.assertEqual(prismatic.short(immune), "Prismatic Spray can't blind Skeleton")
        self.assertEqual(prismatic.line("Draxan", 8, 0, 5), [])

    def test_short(self):
        for number in range(8):
            for which in (0, 1, 2):
                text, = prismatic.line("Int. Devourer", number, which, 6)
                want = ("Prismatic Spray blinds Int. Devourer" if number == 7 else
                        f"{'An' if number in (1, 5) else 'A'} {prismatic.RAYS[number].name} ray strikes Int. Devourer")
                self.assertEqual(combatlog.shorten(text, "short"), want)
        self.assertIsNone(prismatic.short("Prismatic Spray damage: 1d4 = 3"))

    def test_saves(self):
        self.assertEqual([(prismatic.result(n, True), prismatic.result(n, False)) for n in (2, 3, 4, 5, 6, 7, None)],
                         [("saved: half damage, 40", "failed: full damage, 80"), ("saved: 20 damage", "failed: death"),
                          ("saved: unharmed", "failed: turned to stone"), ("saved: unharmed", "failed: insane"),
                          ("saved: unharmed", "failed: gone to another plane"), (None, None), (None, None)])


if __name__ == "__main__":
    unittest.main()
