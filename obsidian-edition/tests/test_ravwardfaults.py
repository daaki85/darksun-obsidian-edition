"""Faults of the games' own that ElWardoLoco found (ravager.py's purchase_refused, prayer_side, strength_of_one_*,
fight_member_record, hold_ends, script_save_sign, sunray_saved, magma_golem_fire; gamepatch.py's purchase_refused): the game's own code, patched and
not, run in an emulated CPU on made-up creatures and effects. Needs unicorn and the games' files (DSUN_SL, DSUN_WOTR)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
CODE, DS, SS, FAR = 0x5000, 0x2000, 0x4000, 0x3000  # (segments; FAR: where the game's far pointers lead)
BP = 0x800


class Run:
    """The program's code from START to an address of STOPS, its calls answered by CALLS: {(selector, offset) or file
    offset: a function of this Run (its arguments: arg(0) the first word pushed last)}. Selectors are the file's own words."""

    def __init__(self, folder, patches, names, patched):
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            data = bytearray(f.read())
        found = set()
        for p in patches:
            if p.name in names:
                assert data[p.offset:p.offset + len(p.original)] == p.original
                found.add(p.name)
                if patched:
                    data[p.offset:p.offset + len(p.original)] = p.replacement
        assert found == set(names), found
        self.data, self.mu = bytes(data), Uc(UC_ARCH_X86, UC_MODE_16)
        self.mu.mem_map(0, 0x100000)

    def write(self, seg, off, *words):
        self.mu.mem_write(seg * 16 + off, struct.pack("<%dH" % len(words), *(w & 0xFFFF for w in words)))

    def read(self, seg, off, size=2):
        return int.from_bytes(self.mu.mem_read(seg * 16 + off, size), "little")

    def reg(self, name, value=None):
        n = getattr(r, "UC_X86_REG_" + name.upper())
        if value is None:
            return self.mu.reg_read(n)
        return self.mu.reg_write(n, value)

    def go(self, start, stops, calls, **regs):
        base = start & ~0xFFF
        self.mu.mem_write(CODE * 16, self.data[base:base + 0x4000])
        at = {CODE * 16 + s - base: s for s in stops}
        where = {(k[0] * 16 + k[1] if isinstance(k, tuple) else CODE * 16 + k - base): (k, f) for k, f in calls.items()}
        self.end, steps = None, [0]

        def code(mu, address, size, _):
            steps[0] += 1
            if address in at or steps[0] > 20000:
                self.end = at.get(address)
                mu.emu_stop()
            elif address in where:
                key, f = where[address]
                sp = self.reg("sp")
                self.args = sp + 4  # (every call here is far or "push cs / call near")
                f(self)
                self.reg("cs", self.read(SS, sp + 2))
                self.reg("ip", self.read(SS, sp))
                self.reg("sp", sp + 4)
        self.mu.hook_add(UC_HOOK_CODE, code)
        for k, v in dict(dict(cs=CODE, ds=DS, es=0, ss=SS, sp=BP - 0x400, bp=BP), **regs).items():
            self.reg(k, v)
        self.mu.emu_start(CODE * 16 + start - base, 0xFFFFF)
        return self.end

    def arg(self, i):
        return self.read(SS, self.args + 2 * i)


def _nothing(run):
    pass


@unittest.skipIf(Uc is None or not WOTR, "needs unicorn and the sequel's files (DSUN_WOTR)")
class WakeTests(unittest.TestCase):
    def run_of(self, *names, patched=True):
        return Run(WOTR, ravager.PATCHES, names, patched)

    def buy(self, given, patched=True):
        run, seen = self.run_of("purchase_refused", patched=patched), []
        run.mu.mem_write(0x2E8 * 16 + 0x357, struct.pack("<I", 100000))
        run.mu.mem_write(SS * 16 + BP - 4, struct.pack("<I", 700))

        def give(run):  # (90C1Dh leaves with ZF set only when nothing was given)
            seen.append(("give", run.arg(0)))
            run.reg("eax", 0x1234)
            run.reg("edx", 0x55555555)
            run.reg("eflags", 2 if given else 0x42)
        end = run.go(0x90B20, [0x90B76], {0x90C1D: give, 0x9128C: lambda _: seen.append("money"),
                                          (0x5E8, 0x61): lambda q: seen.append("thanks")}, ebx=100, esi=7)
        self.assertEqual((end, run.reg("sp"), run.reg("si")), (0x90B76, BP - 0x400, 7))
        return run.read(0x2E8, 0x357, 4), seen

    def test_a_refused_purchase_costs_nothing(self):
        self.assertEqual(self.buy(True), (30000, [("give", 7), "money", "thanks"]))
        self.assertEqual(self.buy(False), (100000, [("give", 7)]))
        self.assertEqual(self.buy(False, patched=False)[0], 30000)  # (the game's own kept the money)

    def prayer(self, caster_side, patched=True, side=0, save=False):
        """What a Prayer cast by thing 9 (creature record 4, on CASTER_SIDE) adds for thing 6 (record 2, on SIDE): to a
        blow's damage, or to a saving throw."""
        run = self.run_of("prayer_side", "prayer_side_save", patched=patched)
        run.write(DS, 0x19C9, 0, FAR)
        for thing, record in ((6, 2), (9, 4)):
            run.write(0x388, 0xC34 + thing * 3, record)
        for record in range(12):
            run.mu.mem_write(FAR * 16 + record * 0x31 + 0x15, bytes([caster_side if record == 4 else side if record == 2 else 77]))
        run.write(0x370, 0x24D + 3 * 10, 6, 9)
        run.write(SS, BP + 0x0C, 6)
        run.write(SS, BP - 0x0A, 2 * 0x31, FAR)  # (the save's: the target's creature)
        if save:
            self.assertEqual(run.go(0x83843, [0x8387F], {}, bx=30, es=0x370, dx=3, si=6, di=20), 0x8387F)
        else:
            self.assertEqual(run.go(0x834BB, [0x834FA], {}, bx=30, es=0x370, dx=3, si=20, di=6), 0x834FA)
        self.assertEqual((run.reg("sp"), run.reg("di" if not save else "si")), (BP - 0x400, 6))
        return run.reg("si" if not save else "di") - 20

    def test_prayer_asks_its_casters_side(self):
        self.assertEqual((self.prayer(0), self.prayer(1)), (1, -1))
        self.assertEqual(self.prayer(0, patched=False), -1)  # (record 9's side: a friend's prayer did harm)

    def test_prayer_helps_the_partys_summons(self):
        """The party is side 0 and what it summons 4 (issue 1943); every other side as it was."""
        for save in (False, True):
            for one in (0, 1, 3, 4, 5, 6, 7, 11):
                for other in (0, 1, 3, 4, 5, 6, 7, 11):
                    friends = one == other or {one, other} == {0, 4}
                    self.assertEqual(self.prayer(one, side=other, save=save), 1 if friends else -1, (one, other, save))
        self.assertEqual(self.prayer(0, side=4, save=True, patched=False), -1)

    def strength(self, sheets, scores, patched=True):
        """The strength the loop finds among four members whose sheets are SHEETS."""
        run = self.run_of("strength_of_one_sheet", "strength_of_one_read", "strength_of_one_take", patched=patched)
        run.write(DS, 0x19C5, 0, FAR)
        for sheet, score in enumerate(scores):
            run.mu.mem_write(FAR * 16 + sheet * 0x42 + 0x15, bytes([score]))

        def sheet_of(run):
            who = run.arg(0)
            run.write(run.arg(2), run.arg(1), 30)  # (the creature's record first, then the sheet)
            run.write(run.arg(4), run.arg(3), sheets[who])
            run.reg("eax", 1)
        end = run.go(0x8536E, [0x853C8], {(0xC8, 0x3E64): sheet_of})
        self.assertEqual(end, 0x853C8)
        return run.read(SS, BP - 0x0E)

    def test_strength_of_one_reads_every_member(self):
        scores = (10, 12, 14, 19)
        for sheets in ((0, 1, 2, 3), (3, 2, 1, 0), (1, 0, 3, 2)):
            self.assertEqual(self.strength(sheets, scores), 19)
        self.assertEqual(self.strength((0, 1, 2, 3), scores, patched=False), 19)
        self.assertEqual(self.strength((3, 1, 2, 0), (10, 19, 14, 12)), 19)
        self.assertEqual(self.strength((3, 1, 2, 0), (10, 19, 14, 12), patched=False), 12)  # (one sheet looked at)

    def hold(self, start, owner, source, patched=True):
        """The calls made as effect 6Fh (82883h) or 6Eh (82899h) ends on OWNER."""
        run, seen = self.run_of("hold_ends", patched=patched), []
        run.write(0x370, 0x24D + 5 * 10, owner, source)
        end = run.go(start, [0x82A59], {
            0x82B76: lambda q: seen.append(("held ends", q.arg(0), q.arg(1), q.arg(2))),
            (0x608, 0xC5): lambda q: seen.append(("row out", q.arg(0), q.arg(1))),
            (0x608, 0x4D): lambda q: seen.append(("kind ends", q.arg(0), q.arg(1))),
            (0xB0, 0x2C9E): lambda q: seen.append(("told", q.arg(0))),
            (0x568, 0xF2): lambda q: seen.append(("drawn", q.arg(0)))}, dx=5, si=owner)
        self.assertEqual((end, run.reg("sp"), run.reg("si")), (0x82A59, BP - 0x400, owner))
        return seen

    def test_a_hold_ending_takes_only_its_own_effects(self):
        self.assertEqual(self.hold(0x82883, 2, 11), [
            ("held ends", 2, 0x6F, 0x13E), ("kind ends", 11, 0x6E), ("told", 2), ("drawn", 2)])
        self.assertEqual(self.hold(0x82899, 11, 2), [
            ("held ends", 2, 0x6F, 0x13E), ("kind ends", 11, 0x6F), ("told", 2), ("drawn", 2)])
        self.assertIn(("row out", 11, 0x6E), self.hold(0x82883, 2, 11, patched=False))

    def test_a_scripts_saving_throw_keeps_its_sign(self):
        for patched, saved in ((True, False), (False, True)):
            run = self.run_of("script_save_sign", patched=patched)
            run.mu.mem_write(SS * 16 + BP - 2, bytes([12, 8]))  # (the die 12, 8 needed)
            run.write(SS, BP + 0x0C, -25)
            end = run.go(0x8DFB1, [0x8DF8E, 0x8DFBF], {})
            self.assertEqual(end == 0x8DF8E, saved)
        for bonus, end in ((-4, 0x8DF8E), (-5, 0x8DFBF), (3, 0x8DF8E)):
            run = self.run_of("script_save_sign")
            run.mu.mem_write(SS * 16 + BP - 2, bytes([12, 8]))
            run.write(SS, BP + 0x0C, bonus)
            self.assertEqual(run.go(0x8DFB1, [0x8DF8E, 0x8DFBF], {}), end)

    def after_a_save(self, name, start, saved, patched):
        """What the power's own code does to a target of 3: [(the call, its first words)]."""
        run, seen = self.run_of(name, patched=patched), []
        run.mu.mem_write(SS * 16 + BP + 0x10, bytes([saved]))
        run.write(SS, BP + 0x18, 6)
        run.write(SS, BP + 0x12, 0x100)
        end = run.go(start, [0x657E6], {(0xB0, 0x391D): lambda q: q.reg("ax", 11),
                                        (0x608, 0x39): lambda q: seen.append(("effect", q.arg(0), q.arg(3))),
                                        0x66CE5: lambda q: seen.append(("harm", q.arg(0), q.arg(3)))}, di=3)
        self.assertEqual((end, run.reg("sp")), (0x657E6, BP - 0x400))
        return seen

    def test_sunray_leaves_a_creature_that_saves_alone(self):
        for patched, saved, seen in ((True, 1, []), (True, 0, []), (False, 1, [("effect", 3, 10)]), (False, 0, [])):
            self.assertEqual(self.after_a_save("sunray_saved", 0x6575C, saved, patched), seen)

    def test_the_magma_golems_fire_goes_on_without_a_save(self):
        for patched, saved, seen in ((True, 1, []), (True, 0, [("harm", 3, 11)]), (False, 1, [("harm", 3, 11)]),
                                     (False, 0, [])):
            self.assertEqual(self.after_a_save("magma_golem_fire", 0x657C3, saved, patched), seen)

    def test_the_fight_asks_the_members_own_record(self):
        for patched, record in ((True, 9), (False, 2)):
            run = self.run_of("fight_member_record", patched=patched)
            run.write(DS, 0x19C9, 0, FAR)
            run.go(0x5DC8E, [0x5DC99], {}, si=2, di=9)
            self.assertEqual(run.reg("bx"), record * 0x31)


@unittest.skipIf(Uc is None or not SL, "needs unicorn and Shattered Lands' files (DSUN_SL)")
class ShatteredLandsTests(unittest.TestCase):
    def buy(self, given, patched=True):
        run, seen = Run(SL, gamepatch.PATCHES, ["stack_cost_test", "purchase_refused"], patched), []
        run.mu.mem_write(0x2C0 * 16 + 0x357, struct.pack("<I", 200000))

        def give(run):
            seen.append(("give", run.arg(0)))
            run.reg("eax", 0x1234)
            run.reg("eflags", 2 if given else 0x42)
        end = run.go(0x838AC, [0x838FA], {0x839A2: give, (0x578, 0x6B): lambda _: seen.append("money"),
                                          (0x578, 0x70): lambda q: seen.append("words %x" % q.arg(0))},
                     cx=700, bx=100, si=7)
        self.assertEqual((end, run.reg("sp"), run.reg("si")), (0x838FA, BP - 0x400, 7))
        return run.read(0x2C0, 0x357, 4), seen

    def test_a_refused_purchase_costs_nothing(self):
        self.assertEqual(self.buy(True), (130000, [("give", 7), "money", "words 2ee1"]))
        self.assertEqual(self.buy(False), (200000, [("give", 7)]))
        self.assertLess(self.buy(False, patched=False)[0], 200000)  # (the game's own kept the money)


if __name__ == "__main__":
    unittest.main()
