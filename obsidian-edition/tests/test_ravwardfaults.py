"""Faults of the games' own that ElWardoLoco found (ravager.py's purchase_refused, prayer_side, strength_of_one_*,
fight_member_record, hold_ends, script_save_sign, sunray_saved, magma_golem_fire, target_* to save_list_ten; gamepatch.py's
purchase_refused, save_list_ten, turn_outline): the game's own code, patched and not, run in an emulated CPU on made-up creatures and effects. Needs unicorn and the games' files (DSUN_SL, DSUN_WOTR)."""

import os
import shutil
import struct
import subprocess
import sys
import tempfile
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

    def go(self, start, stops, calls, overlay=None, **regs):
        """OVERLAY: where the code's overlay starts, for code that reads its own (cs)."""
        base = start & ~0xFFF if overlay is None else overlay
        self.mu.mem_write(CODE * 16, self.data[base:base + 0x5800])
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


def listed(folder, patches, start, taken, passed, patched):
    """The numbers of save files (0 to 11 and 99) that the save window's list of ten reads."""
    out = []
    for number in (*range(12), 99):
        end = Run(folder, patches, ["save_list_ten"], patched).go(start, [taken, passed], {}, ax=number, di=10)
        if end == taken:
            out.append(number)
    return out


LISTED = list(range(1, 11))
FREE = {25: 99, 24: 95, 23: 90, 22: 80, 19: 50, 18: 25, 17: 13, 16: 10, 14: 7, 12: 2, 8: 1, 3: 0}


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

    def test_the_pieces_are_built_from_their_source(self):
        if not shutil.which("nasm"):
            self.skipTest("needs nasm")
        have = {p.name: p.replacement for p in ravager.PATCHES}
        have["spikes_slow"] = ravager.SPIKES_SLOW
        names = ("target_sides", "target_picked", "target_entranced", "target_sanctuary", "target_level", "target_saves",
                 "plan_of_thing", "free_strength", "tarr_locals", "tarr_facing", "spikes_slow", "item_moves")
        dos = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
        with tempfile.TemporaryDirectory() as tmp:
            for part, name in enumerate(names, 1):
                out = os.path.join(tmp, name)
                subprocess.run(["nasm", "-f", "bin", "-DPART=%d" % part, "-DPIECES=0x5C450", "-o", out,
                                "rav_number_mixups.asm"], check=True, cwd=dos)
                with open(out, "rb") as f:
                    self.assertEqual(f.read(), have[name], name)

    TARGETS = ("target_sides", "target_picked", "target_entranced", "target_sanctuary", "target_level", "target_saves")

    def target(self, picks, entranced_by=None, sanctuary=(), saves=False, patched=True, side=7):
        """Thing 20 (record 6, sheet 2 of level 9) picks its target from the things 12, 0 and 31, the random draws PICKS:
        the one taken, the sides asked for, and what was asked."""
        run, seen, draws = self.run_of(*self.TARGETS, patched=patched), [], list(picks)
        run.write(SS, 0x19C9, 0, FAR)
        run.write(SS, 0x19C5, 0x4000, FAR)
        run.write(SS, BP + 6, 20, 6, 0x300, 0, 0, 1)  # (its thing, its record, where the answer goes)
        run.write(SS, 0x300, 0xFFFF)
        run.write(FAR, 6 * 0x31 + 4, 2)
        run.mu.mem_write(FAR * 16 + 6 * 0x31 + 0x15, bytes((side,)))
        run.mu.mem_write(FAR * 16 + 0x4000 + 2 * 0x42 + 0x1E, b"\x09")
        run.write(0x370, 0x24F + 10 * 5, 0 if entranced_by is None else entranced_by)

        def people(run):
            seen.append(("sides", run.arg(1)))
            at = run.arg(3)
            for i, thing in enumerate((12, 0, 31)):
                run.write(SS, at + 4 * i, 0, thing)
            run.reg("ax", 3)

        def effect(run):
            who, kind = run.arg(0), run.arg(1)
            seen.append((kind, who))
            has = entranced_by is not None and who == 20 if kind == 0x21 else who in sanctuary
            run.reg("ax", 5 if has else 0xFFFF)

        def save(run):
            seen.append(("save", run.arg(0), run.arg(1), run.arg(2), run.arg(3) & 0xFF))
            run.reg("ax", int(saves))
        end = run.go(0x5C3F0, [0x5C5DB], {0x5AA79: people, (0, 0x822): lambda q: q.reg("ax", draws.pop(0) * 0x2AAB + 1),
                                          (0xD8, 0xA8): effect, (0x598, 0x75): save},
                     overlay=0x5A920, ds=SS)
        self.assertEqual(end, 0x5C5DB)
        got = run.read(SS, 0x300)
        return (None if got == 0xFFFF else got), seen

    def test_a_target_is_asked_by_its_own_number(self):
        for patched, asked in ((True, 12), (False, 0)):
            got, seen = self.target([0], patched=patched)
            self.assertEqual((got, seen[1:]), (12, [(0x21, 20), (0x57, asked)]))
        # entranced by thing 12: it goes for somebody else (the game's own went for the one at place 12)
        self.assertEqual(self.target([0, 2], entranced_by=12)[0], 31)
        self.assertEqual(self.target([0, 2], entranced_by=12, patched=False)[0], 12)
        self.assertEqual(self.target([0], entranced_by=0x270F)[0], 12)
        # Sanctuary on thing 31: the chooser saves, at its own sheet's level, or picks again
        got, seen = self.target([2, 1], sanctuary=(31,))
        self.assertEqual((got, seen[3]), (0, ("save", 20, 31, 0x7D, 9)))
        self.assertEqual(self.target([2], sanctuary=(31,), saves=True)[0], 31)
        self.assertEqual(self.target([2, 1], sanctuary=(31,), patched=False)[0], 31)

    def test_the_sides_a_creature_goes_for_are_as_they_were(self):
        for side in range(16):
            self.assertEqual(self.target([0], side=side)[1][0], self.target([0], side=side, patched=False)[1][0], side)

    def test_the_plan_forgotten_is_the_creatures_own(self):
        def forgotten(thing, patched=True):
            run = self.run_of("target_sides", "plan_of_thing", patched=patched)
            run.write(0x2E0, 0x19, 1)
            for seg, off, n in ((0x308, 0xDC, 84), (0x308, 0x184, 42), (0x370, 0xAC6, 42), (0x370, 0xB1A, 21)):
                run.write(seg, off, *([0x1111] * n))
            for i in range(48):
                run.write(0x388, 0xC34 + 3 * i, (i + 30) % 48)
            run.write(SS, BP - 0x400, 0x100, CODE, thing)
            before = bytes(run.mu.mem_read(0, 0x10000))
            run.go(0x5B20E, [0x5B277], {}, overlay=0x5A920, si=7)
            self.assertEqual(run.reg("si"), 7)
            after = bytes(run.mu.mem_read(0, 0x10000))
            return [i for i in range(0x10000) if before[i] != after[i]]

        def places(n):
            return sorted([0x3080 + 0xDC + 4 * n + i for i in range(4)] + [0x3080 + 0x184 + n, 0x3080 + 0x1AE + n]
                          + [0x3700 + 0xAC6 + 2 * n, 0x3700 + 0xAC7 + 2 * n, 0x3700 + 0xB1A + n])
        self.assertEqual(forgotten(20), places(2))
        self.assertEqual(forgotten(20, patched=False), places(20))
        self.assertEqual(forgotten(0x270F), [])  # (no creature behind the power)
        self.assertEqual(forgotten(13), [])  # (a record past the table's 42)
        self.assertNotEqual(forgotten(0x270F, patched=False), [])

    def test_the_piece_for_a_plan_always_comes_back_to_its_caller(self):
        """Dark Sun Recompiled calls it as a C function: one that took its way back off the stack left the game with the
        stack a frame off, and the combat log lost the game (issue 2077)."""
        for thing in (20, 13, 0x270F):
            run = self.run_of("target_sides", "plan_of_thing")
            run.write(0x2E0, 0x19, 1)
            for i in range(48):
                run.write(0x388, 0xC34 + 3 * i, (i + 30) % 48)
            run.write(SS, BP - 0x400, 0x100, CODE, thing)
            end = run.go(0x5B20E, [0x5B225, 0x5B275], {}, overlay=0x5A920, si=7)
            self.assertEqual((end, run.reg("sp")), (0x5B225, BP - 0x400 - 4))

    def test_a_creature_breaks_free_by_its_own_strength(self):
        def free(strength, patched=True, roll=50):
            run = self.run_of("free_strength", "bend_bars", patched=patched)
            run.write(DS, 0x19C9, 0, FAR)
            run.write(0x388, 0xC34 + 3 * 20, 6)
            run.mu.mem_write(FAR * 16 + 6 * 0x31 + 0x19, bytes((strength,)))
            run.mu.mem_write(FAR * 16 + 20 * 0x31 + 0x19, b"\x0A")
            run.write(SS, BP - 0x400, 0x100, CODE, 20)
            run.go(0x82C9F, [0x82D9C], {(0xB0, 0x391D): lambda q: q.reg("ax", roll)}, overlay=0x81770)
            return run.reg("si")
        scores = (25, 24, 23, 22, 19, 18, 17, 16, 14, 12, 8, 3)
        self.assertEqual([free(s) for s in scores], [FREE[s] for s in scores])
        self.assertEqual(free(25, patched=False), 1)  # (another's STR 10)

    def test_the_tarr_turns_from_the_way_it_faces(self):
        def turns(facing, patched=True):
            run, seen = self.run_of("tarr_locals", "tarr_facing", "tarr_turns", patched=patched), []
            run.write(DS, 0x19C9, 0, FAR)
            run.write(0x388, 0xC34 + 3 * 20, 6)
            run.mu.mem_write(FAR * 16 + 6 * 0x31 + 0x1F, bytes((facing,)))
            run.write(SS, BP - 0x400, 0x100, CODE, 20)
            run.go(0x89D95, [0x89E24], {(0xB8, 0x18C): _nothing, (0xB0, 0x2A25): _nothing,
                                        (0x670, 0x20): lambda q: seen.append([q.arg(i) for i in range(5)])},
                   overlay=0x897C0)
            frame = run.reg("bp")
            self.assertEqual((run.read(SS, frame - 4, 4), run.reg("sp"), run.reg("di")), (0, frame - 10, 20))
            self.assertEqual([(a[0], a[1], a[3], a[4]) for a in seen], [(20, 20, 0, 0xFFFF)] * len(seen))
            return [a[2] for a in seen]
        self.assertEqual([turns(f) for f in range(8)],
                         [[0, 6, 4], [2, 0, 6, 4], [2, 0, 6, 4], [2, 0, 6, 4], [4], [6, 4], [6, 4], [6, 4]])
        self.assertEqual(turns(2, patched=False), [0, 6, 4])  # (whatever way record 20 faces: 0)

    def test_a_blow_asks_the_attackers_thing_for_a_shell(self):
        for patched, asked in ((True, 20), (False, 6)):
            run, seen = self.run_of("blow_shell", patched=patched), []
            run.write(SS, BP + 0x0E, 6)
            run.write(SS, BP + 0x18, 20)
            run.go(0x5CF2B, [0x5CF38], {(0x608, 0x20): lambda q: seen.append((q.arg(0), q.arg(1)))})
            self.assertEqual(seen, [(asked, 4)])

    def test_a_spell_with_no_creature_behind_it_lands(self):
        for patched, at in ((True, 0x844FC), (False, 0x84482)):
            run = self.run_of("spell_no_caster", patched=patched)
            for source, end in ((0x270F, at), (4, 0x844FC)):
                run.write(SS, BP + 8, source)
                self.assertEqual(run.go(0x8447C, [0x844FC, 0x84482], {}), end)

    def test_spike_growth_slows_by_a_third(self):
        def moves(rate, slowed, patched=True):
            run, asked = self.run_of("fight_over_charmed", "spikes_slow", patched=patched), []

            def effect(q):
                asked.append((q.arg(0), q.arg(1)))
                q.reg("ax", 5 if slowed else 0xFFFF)
            end = run.go(0x5B825, [0x5B82F], {(0x628, 0x89): lambda q: q.reg("ax", rate), (0xD8, 0xA8): effect},
                         overlay=0x5A920, di=20, si=6)
            self.assertEqual((end, run.reg("sp"), run.reg("di"), run.reg("si")), (0x5B82F, BP - 0x400, 20, 6))
            self.assertEqual(asked, [(20, 0x53)] if patched else [])
            return run.reg("ax") // 10
        self.assertEqual([moves(n, True) for n in (0, 1, 2, 3, 6, 9, 12, 15, 24, 36)], [0, 1, 1, 2, 4, 6, 8, 10, 16, 24])
        self.assertEqual([moves(n, False) for n in (0, 1, 12)], [0, 1, 12])
        self.assertEqual(moves(12, True, patched=False), 12)

    def test_spike_growth_hurts_in_full(self):
        def left(spell, saved, percent, damage=8, patched=True):
            run = self.run_of("spike_growth_full", patched=patched)
            run.write(SS, BP + 0x0E, 0x40, FAR)
            run.write(SS, BP - 6, percent, 0)
            run.mu.mem_write(SS * 16 + BP - 1, bytes((saved,)))
            self.assertEqual(run.go(0x65244, [0x6526D], {}, si=spell, ax=damage), 0x6526D)
            self.assertEqual((run.reg("bx"), run.reg("es"), run.reg("sp")), (0x40, FAR, BP - 0x400))
            return run.read(FAR, 0x40)
        self.assertEqual([left(161, 1, 50), left(161, 0, 100), left(161, 1, 50, patched=False)], [8, 8, 4])
        for spell, saved, percent, damage in ((206, 1, 50, 7), (206, 0, 100, 4), (0xFFFF, 0, 0, 90), (20, 1, 25, 999)):
            self.assertEqual(left(spell, saved, percent, damage), left(spell, saved, percent, damage, patched=False))

    def test_a_save_past_the_list_is_passed_over(self):
        self.assertEqual(listed(WOTR, ravager.PATCHES, 0x7D4CC, 0x7D4D3, 0x7D515, True), LISTED)
        self.assertEqual(listed(WOTR, ravager.PATCHES, 0x7D4CC, 0x7D4D3, 0x7D515, False), LISTED + [11, 99])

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

    def test_a_save_past_the_list_is_passed_over(self):
        self.assertEqual(listed(SL, gamepatch.PATCHES, 0x744B6, 0x744BD, 0x744F7, True), LISTED)
        self.assertEqual(listed(SL, gamepatch.PATCHES, 0x744B6, 0x744BD, 0x744F7, False), LISTED + [11, 99])

    def test_the_outline_asks_the_record_of_the_one_whose_turn_it_is(self):
        for patched, end in ((True, 0x577C1), (False, 0x577AC)):  # (record 6, thing 20's, is under Computer Control)
            run = Run(SL, gamepatch.PATCHES, ["turn_outline"], patched)
            run.write(DS, 0x1665, 0, FAR)
            run.write(DS, 0x300, 6)
            run.mu.mem_write(FAR * 16 + 6 * 0x3A + 0x21, b"\x20")
            self.assertEqual(run.go(0x57797, [0x577C1, 0x577AC], {}, si=20, di=0x300), end)


if __name__ == "__main__":
    unittest.main()
