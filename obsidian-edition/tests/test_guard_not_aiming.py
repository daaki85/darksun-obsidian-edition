"""G (GUARD) and WAIT do nothing while a spell is aimed (both games' "guard_not_aiming", "wait_not_aiming"), run in an
emulator from the games' own files."""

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
CS, DS = 0x2000, 0x7000
AIM = 5


def goes_on(code, start, end, out, fight_seg, turn, mode, fight=2, who=1, pointer=1):
    """Whether GUARD or WAIT (START, its tests over at END) goes on, and not to OUT; the turn in AX if it does."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x110000)
    mu.mem_write(CS * 16, code)
    mu.mem_write(DS * 16 + turn, struct.pack("<H", who))
    mu.mem_write(DS * 16 + mode, struct.pack("<H", pointer))
    mu.mem_write(fight_seg * 16 + 0x19, struct.pack("<H", fight))
    base = start - 0x100
    for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_AX, 0x5555)):
        mu.reg_write(reg, value)
    seen = []

    def step(uc, address, _size, _):
        if address - CS * 16 + base in (end, out):
            seen.append(address - CS * 16 + base == end)
            uc.emu_stop()
    mu.hook_add(UC_HOOK_CODE, step)
    mu.emu_start(CS * 16 + 0x100, 0, count=40)
    if seen[0]:
        assert mu.reg_read(r.UC_X86_REG_AX) == who
    return seen[0]


class NotAiming:
    def run_it(self, name, mended=True, **more):
        with open(self.EXE, "rb") as f:
            data = bytearray(f.read())
        patch = next(p for p in self.PATCHES if p.name == name)
        end = patch.offset + len(patch.original)
        self.assertEqual(data[patch.offset:end], patch.original)
        if mended:
            data[patch.offset:end] = patch.replacement
        return goes_on(bytes(data[patch.offset - 0x100:patch.offset + 0xA00]), patch.offset, end, **self.PLACES, **more)

    def test_both(self):
        for name in ("guard_not_aiming", "wait_not_aiming"):
            for mended in (False, True):
                for who in range(4):
                    for pointer in (0, 1, 2, 3, 4):
                        self.assertTrue(self.run_it(name, mended, who=who, pointer=pointer))
                self.assertFalse(self.run_it(name, mended, fight=0))
                for who in (4, 43, 0x85, 0x100):
                    self.assertFalse(self.run_it(name, mended, who=who))
            self.assertTrue(self.run_it(name, False, pointer=AIM))
            self.assertFalse(self.run_it(name, True, pointer=AIM))


@unittest.skipUnless(Uc and os.path.isfile(SL_EXE), "Unicorn or Shattered Lands' files not here")
class ShatteredLandsTests(NotAiming, unittest.TestCase):
    EXE, PATCHES = SL_EXE, gamepatch.PATCHES
    PLACES = dict(out=0x71BA0, fight_seg=0x2B8, turn=0x4979, mode=0x11B8)


@unittest.skipUnless(Uc and os.path.isfile(WOTR_EXE), "Unicorn or Wake of the Ravager's files not here")
class RavagerTests(NotAiming, unittest.TestCase):
    EXE, PATCHES = WOTR_EXE, ravager.PATCHES
    PLACES = dict(out=0x7A209, fight_seg=0x2E0, turn=0x426D, mode=0x1440)


if __name__ == "__main__":
    unittest.main()
