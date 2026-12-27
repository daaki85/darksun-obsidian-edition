"""Wake of the Ravager's Return to the Earth (ravager's dust_case and dust_ends): its effect, ended by the clock, does its
creature 10,000 points of damage, Disintegrate's death; ended any other way it does nothing, and Extra Hit Points' end
does nothing either. The game's own routine (82770h) runs in an emulated CPU (needs unicorn); its bytes from DSUN_WOTR."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

ROUTINE, END, TABLE = 0x82770, 0x82B29, 0x13BA  # (its table is at cs:13BAh, 82B2Ah in the file)
CODE, STACK, SP = 0x1000, 0x3000, 0x800
CLOCK, ELSEWHERE = 0x50A, 0x1234  # (where the effect's end goes back to)
DAMAGE, EFFECTS = 0x0568005C, 0x06080025  # (the far calls: the damage, and which effects a creature has)
RETURNING, EXTRA_HP, OWNER = 86, 34, 21


@unittest.skipIf(Uc is None or not os.environ.get("DSUN_WOTR"), "needs unicorn and DSUN_WOTR")
class ReturnToTheEarth(unittest.TestCase):
    def ended(self, effect, back):
        with open(os.path.join(os.environ["DSUN_WOTR"], "DSUN.EXE"), "rb") as f:
            exe = bytearray(f.read())
        for patch in ravager.PATCHES:
            if patch.name in ("dust_case", "dust_ends"):
                self.assertEqual(bytes(exe[patch.offset:patch.offset + len(patch.original)]), patch.original)
                exe[patch.offset:patch.offset + len(patch.original)] = patch.replacement
        base = 0x82B2A - TABLE
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16 + ROUTINE - base, bytes(exe[ROUTINE:END + 0x60]))
        # the caller's frame (its own bp, then where it goes back to), then the routine's: back to F000h, owner, effect
        mu.mem_write(STACK * 16 + SP, struct.pack("<5H", 0xF000, CODE, OWNER, effect, 0))
        mu.mem_write(STACK * 16 + SP + 0x40, struct.pack("<3H", 0, back, 0x2000))
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_SP, SP),
                           (r.UC_X86_REG_BP, SP + 0x40), (r.UC_X86_REG_DS, STACK)):
            mu.reg_write(reg, value)
        calls = []

        def step(uc, address, size, _):
            if uc.mem_read(address, 1)[0] != 0x9A:
                return
            to, = struct.unpack("<I", uc.mem_read(address + 1, 4))
            sp = STACK * 16 + uc.reg_read(r.UC_X86_REG_SP)
            if to == EFFECTS:
                at, = struct.unpack("<H", uc.mem_read(sp + 2, 2))
                uc.mem_write(STACK * 16 + at, b"\xff" * 16)
            else:
                calls.append((to, struct.unpack("<2H", uc.mem_read(sp, 4))))
            uc.reg_write(r.UC_X86_REG_IP, uc.reg_read(r.UC_X86_REG_IP) + 5)

        mu.hook_add(UC_HOOK_CODE, step)
        mu.emu_start(CODE * 16 + ROUTINE - base, CODE * 16 + 0xF000, count=2000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), SP + 4)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_BP), SP + 0x40)
        return [args for to, args in calls if to == DAMAGE]

    def test_the_time_up(self):
        self.assertEqual(self.ended(RETURNING, CLOCK), [(OWNER, 10000)])

    def test_dispelled_or_dead(self):
        self.assertEqual(self.ended(RETURNING, ELSEWHERE), [])

    def test_extra_hit_points(self):
        for back in (CLOCK, ELSEWHERE):
            self.assertEqual(self.ended(EXTRA_HP, back), [])


@unittest.skipIf(Uc is None, "needs unicorn")
class OnlyTheUndead(unittest.TestCase):
    """undead_only: whom the immunity routine's test for the spells marked 4 and 400h sends on, and whom it calls immune."""

    def immune(self, mark, race):
        patch = next(p for p in ravager.PATCHES if p.name == "undead_only")
        self.assertEqual(len(patch.replacement), 0x8486E - 0x8484A)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16 + 0x800, patch.replacement)
        mu.mem_write(STACK * 16 + 0x211, struct.pack("<H", mark))  # (the record, es:bx)
        mu.mem_write(STACK * 16 + SP - 5, bytes([race]))
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_ES, STACK),
                           (r.UC_X86_REG_BX, 0x200), (r.UC_X86_REG_BP, SP)):
            mu.reg_write(reg, value)
        ends = {0x800 + 0x24: False, 0x800 + 0x84562 - 0x8484A & 0xFFFF: True}
        went = []

        def step(_, address, size, data):
            if address - CODE * 16 in ends:
                went.append(ends[address - CODE * 16])
                mu.emu_stop()

        mu.hook_add(UC_HOOK_CODE, step)
        mu.emu_start(CODE * 16 + 0x800, 0, count=40)
        self.assertEqual(len(went), 1)
        return went[0]

    def test_marked_for_the_undead(self):
        self.assertFalse(self.immune(0x4600, 9))
        self.assertTrue(self.immune(0x4600, 1))
        self.assertTrue(self.immune(0x4600, 11))

    def test_marked_4_as_before(self):
        self.assertEqual([self.immune(0x4204, race) for race in (1, 9, 11)], [False, True, True])

    def test_not_marked(self):
        for mark in (0x4200, 0x4240):  # (40h: a spell that can be dodged, Fireball's)
            self.assertFalse(any(self.immune(mark, race) for race in (1, 9, 11)))


if __name__ == "__main__":
    unittest.main()
