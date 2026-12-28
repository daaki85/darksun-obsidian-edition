"""A walk's steps move on whatever the pointer shows (both games' "walk_goes_on"), run in an emulator."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

GAMES = ((gamepatch.PATCHES, 0x11B8, os.environ.get("DSUN_SL") or "/tmp/playtest/inst"),
         (ravager.PATCHES, 0x1440, os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav"))
HOURGLASS, WALK, EYE, SWORD, SPELL = 0, 1, 2, 4, 5


def ticked(code: bytes, mode: int, pointer: int) -> bool:
    """Whether the tick's argument that CODE works out (AX) moves the steps on, with the POINTER up."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x20000)
    mu.mem_write(0x10000 + mode, struct.pack("<H", pointer))
    mu.mem_write(0x100, code)
    mu.reg_write(r.UC_X86_REG_DS, 0x1000)
    mu.reg_write(r.UC_X86_REG_AX, 0x5555)
    mu.emu_start(0x100, 0x100 + len(code))
    return mu.reg_read(r.UC_X86_REG_AX) != 0


class WalkGoesOnTests(unittest.TestCase):
    @unittest.skipUnless(Uc, "Unicorn not here")
    def test_pointers(self):
        for patches, mode, _ in GAMES:
            patch = next(p for p in patches if p.name == "walk_goes_on")
            for pointer in (HOURGLASS, WALK, EYE, SWORD, SPELL):
                self.assertEqual(ticked(patch.original, mode, pointer), pointer == WALK)
                self.assertEqual(ticked(patch.replacement, mode, pointer), pointer != HOURGLASS)

    def test_the_games_own_bytes(self):
        for patches, _, folder in GAMES:
            path = os.path.join(folder, "DSUN.EXE")
            if not os.path.isfile(path):
                continue
            patch = next(p for p in patches if p.name == "walk_goes_on")
            with open(path, "rb") as f:
                f.seek(patch.offset)
                self.assertEqual(f.read(len(patch.original)), patch.original)


if __name__ == "__main__":
    unittest.main()
