"""The END MOVE window stays shut while an enemy stands beside a member who can't walk but can strike (both games'
"end_move_waits"), run in an emulator from the games' own files."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

SL_EXE = os.path.join(os.environ.get("DSUN_SL") or "/tmp/playtest/inst", "DSUN.EXE")
WOTR_EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
CS, DS, SP, BP = 0x2000, 0x7000, 0xF000, 0xF200
WALK, STRIKE = 1, 2


@unittest.skipIf(Uc is None, "needs unicorn")
class EndMove:
    def opens(self, can=STRIKE, once=1, turn=2, computer=False, near=0):
        """Whether the window opens for the member at TURN, who CAN still do these things, with NEAR enemies beside them."""
        with open(self.EXE, "rb") as f:
            data = bytearray(f.read())
        patch = next(p for p in self.PATCHES if p.name == "end_move_waits")
        end = patch.offset + len(patch.original)
        self.assertEqual(data[patch.offset:end], patch.original)
        data[patch.offset:end] = patch.replacement
        base = patch.offset - 0x100
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x110000)
        mu.mem_write(CS * 16, bytes(data[base:base + 0x400]))
        mu.mem_write(DS * 16 + self.TURN, struct.pack("<H", turn))
        mu.mem_write(DS * 16 + self.ONCE, struct.pack("<H", once))
        mu.mem_write(DS * 16 + BP - 3, bytes((computer,)))  # (Wake's)
        for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, DS), (r.UC_X86_REG_SP, SP),
                           (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_DI, 0x20 if computer else 0), (r.UC_X86_REG_AX, can)):
            mu.reg_write(reg, value)
        seen, asked = [], []

        def step(uc, address, _size, _):
            at = address - CS * 16 + base
            if at in (self.OPEN, self.LEAVE):
                seen.append(at == self.OPEN)
                uc.emu_stop()
            elif address == self.NEAR[0] * 16 + self.NEAR[1]:
                sp = uc.reg_read(r.UC_X86_REG_SP)
                ip, cs, thing, sides, squares, out = struct.unpack("<6H", uc.mem_read(DS * 16 + sp, 12))
                asked.append((thing, sides, squares))
                self.assertTrue(sp + 12 <= out <= SP - 192)  # (room for all 48 things)
                uc.mem_write(DS * 16 + out, b"\xff" * 192)
                for reg in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX, r.UC_X86_REG_ES):
                    uc.reg_write(reg, 0xDEAD)
                uc.reg_write(r.UC_X86_REG_AX, near)
                uc.reg_write(r.UC_X86_REG_SP, sp + 4)
                uc.reg_write(r.UC_X86_REG_CS, cs)
                uc.reg_write(r.UC_X86_REG_IP, ip)
        mu.hook_add(UC_HOOK_CODE, step)
        mu.emu_start(CS * 16 + 0x100, 0, count=200)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), SP)
        for one in asked:
            self.assertEqual(one, (turn, self.FOES, 1))
        return seen[0]

    def test_an_enemy_beside_them_keeps_it_shut(self):
        for turn in range(4):
            self.assertTrue(self.opens(turn=turn, near=0))
            for near in (1, 3, 48):
                self.assertFalse(self.opens(turn=turn, near=near))

    def test_it_stays_shut_as_before(self):
        for case in (dict(can=0), dict(can=WALK | STRIKE), dict(can=WALK), dict(once=0), dict(turn=5), dict(computer=True)):
            with self.subTest(**case):
                self.assertFalse(self.opens(**case))


@unittest.skipUnless(os.path.isfile(SL_EXE), "Shattered Lands' files not here")
class ShatteredLandsTests(EndMove, unittest.TestCase):
    EXE, PATCHES, TURN, ONCE, OPEN, LEAVE = SL_EXE, gamepatch.PATCHES, 0x4979, 0xBC3, 0x1C8AE, 0x1C8E4
    NEAR, FOES = (0x41BE, 0x25), 2


@unittest.skipUnless(os.path.isfile(WOTR_EXE), "Wake of the Ravager's files not here")
class RavagerTests(EndMove, unittest.TestCase):
    EXE, PATCHES, TURN, ONCE, OPEN, LEAVE = WOTR_EXE, ravager.PATCHES, 0x426D, 0xDA7, 0x1FF42, 0x1FF77
    NEAR, FOES = (0x4671, 0x25), 0xF80


if __name__ == "__main__":
    unittest.main()
