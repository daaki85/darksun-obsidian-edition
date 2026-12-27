"""A thing picked up off the ground with another held on the pointer: the held one goes down where the new one lay (both
games' "swap_place"), run in an emulator from the games' own files. The games passed the top edge of the new thing's picture
for both numbers; its feet are the place it stands on."""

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

SL_EXE = os.environ.get("DSUN_EXE") or "/tmp/playtest/inst/DSUN.EXE"
WOTR_EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
CS, DS, SS, SP = 0x6000, 0x2000, 0x4000, 0x8000
THING, CORNER, PLACE = 172, (1764, 364), (1772, 380)


def put_down(code, start, call, places, feet, stride):
    """What the routine's words from START push for its CALL (put the held thing down at x, y, then take the thing up)."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x110000)
    mu.mem_write(CS * 16, code[start:call])
    mu.mem_write(DS * 16 + places + THING * stride, struct.pack("<hh", *CORNER))
    mu.mem_write(DS * 16 + feet + THING * stride, struct.pack("<hh", *PLACE))
    for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, SP),
                       (r.UC_X86_REG_SI, THING)):
        mu.reg_write(reg, value)
    mu.emu_start(CS * 16, CS * 16 + call - start, count=20)
    assert mu.reg_read(r.UC_X86_REG_SP) == SP - 6
    return struct.unpack("<hhH", mu.mem_read(SS * 16 + SP - 6, 6))


class Swaps:
    path, patches, size = "", (), 0
    start = call = places = feet = stride = 0

    def setUp(self):
        with open(self.path, "rb") as f:
            self.game = f.read()
        self.ours = gamepatch.patched(self.game, patches=self.patches, size=self.size)

    def test_the_game_took_the_y_for_the_x(self):
        self.assertEqual(put_down(self.game, self.start, self.call, self.places, self.feet, self.stride),
                         (CORNER[1], CORNER[1], THING))

    def test_the_held_thing_goes_where_the_new_one_lay(self):
        self.assertEqual(put_down(self.ours, self.start, self.call, self.places, self.feet, self.stride), (*PLACE, THING))


@unittest.skipUnless(Uc and os.path.exists(SL_EXE), "needs unicorn and the game's DSUN.EXE")
class ShatteredLands(Swaps, unittest.TestCase):
    path, patches, size = SL_EXE, gamepatch.PATCHES, gamepatch.GOG_SIZE
    start, call, places, feet, stride = 0x5EEC0, 0x5EED3, 0x6697, 0x669D, 32


@unittest.skipUnless(Uc and os.path.exists(WOTR_EXE), "needs unicorn and Wake of the Ravager's DSUN.EXE")
class Wake(Swaps, unittest.TestCase):
    path, patches, size = WOTR_EXE, ravager.PATCHES, ravager.WOTR_SIZE
    start, call, places, feet, stride = 0x63387, 0x6339A, 0x67BE, 0x67C5, 0x25


if __name__ == "__main__":
    unittest.main()
