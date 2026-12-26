"""A figure in mid-stride taken off the map as the party leaves an area (DSUN.EXE 23FCCh to 24048h, gamepatch's
leave_in_stride), run in an emulator from the game's own file: its record holds its animation's number below 0 by then,
and the game looked for the end of its walk in whatever the number led to. With nothing there that reads as an end, it
stood still at PLEASE WAIT (2026-12-26). Wake of the Ravager's own test for it is checked beside it."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, idle, ravager

try:
    from unicorn import Uc, UcError, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

SL_EXE = os.environ.get("DSUN_EXE") or "/tmp/playtest/inst/DSUN.EXE"
WOTR_EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
CS, DS, SS, BP = 0x6000, 0x2000, 0x4000, 0x8000
STEPS_SEG = 0x5000  # (the animation's steps, 8 bytes each)
THING = 0x6694 + 32  # (the second party member's record)


class Loop:
    """Where one game's loop is (its first and past its last byte in DSUN.EXE), its slots' table (DS: 9 bytes each, the
    steps' far pointer first) and what its record holds where."""
    def __init__(self, path, start, end, table, slot, step, place):
        self.path, self.start, self.end, self.table = path, start, end, table
        self.slot, self.step, self.place = slot, step, place


SL = Loop(SL_EXE, 0x23FCC, 0x24048, 0x6453, 0x15, 0x17, 0x09)
WAKE = Loop(WOTR_EXE, 0x279EF, 0x27A72, 0x657A, 0x16, 0x18, 0x0A)


def leave(loop, code, slot, steps=b""):
    """The loop run for a member whose record holds SLOT, on its step 0, with STEPS at slot 3 and nothing anywhere
    else: (step, x, y) as it left them, or None if it never ended."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x110000)
    mu.mem_write(CS * 16, code[loop.start:loop.end])
    mu.mem_write(DS * 16 + loop.table + 3 * 9, struct.pack("<HH", 0, STEPS_SEG))
    mu.mem_write(STEPS_SEG * 16, steps)
    record = bytearray(40)
    struct.pack_into("<HH", record, loop.place, 1000, 600)
    struct.pack_into("<h", record, loop.slot, slot)
    mu.mem_write(DS * 16 + THING, bytes(record))
    mu.mem_write(SS * 16 + BP - 8, struct.pack("<HH", THING, DS))
    for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS),
                       (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_SP, BP - 0x40)):
        mu.reg_write(reg, value)
    end = CS * 16 + loop.end - loop.start
    mu.emu_start(CS * 16, end, count=50000)  # (all 256 steps are some 7,700 instructions)
    if CS * 16 + mu.reg_read(r.UC_X86_REG_IP) != end:
        return None
    record = mu.mem_read(DS * 16 + THING, 40)
    return (record[loop.step], *struct.unpack_from("<HH", record, loop.place))


def stride(*steps):
    """An animation's steps: (flags, x, y) each."""
    return b"".join(struct.pack("<BBBbb3x", 0, 6, flags, x, y) for flags, x, y in steps)


WALK = stride((0, 4, 0), (0, 4, -1), (0, 5, -2), (idle.END, 3, 0))


@unittest.skipUnless(Uc and os.path.exists(SL_EXE), "needs unicorn and the game's DSUN.EXE")
class LeaveInStride(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SL_EXE, "rb") as f:
            cls.game = f.read()
        cls.ours = gamepatch.patched(cls.game)

    def test_the_game_never_ended_it(self):
        self.assertIsNone(leave(SL, self.game, -(idle.SCRIPTS + 2474)))

    def test_a_number_below_0_is_passed_by(self):
        for number in (idle.SCRIPTS + 2474, idle.SCRIPTS, 8632, 174, 1, 0x7FFF, 0x8000):
            self.assertEqual(leave(SL, self.ours, -number), (0, 1000, 600), number)

    def test_a_walk_with_its_slot_is_still_played_to_its_end(self):
        for code in (self.game, self.ours):
            self.assertEqual(leave(SL, code, 3, WALK), (3, 1012, 597))

    def test_no_animation_is_passed_by_as_before(self):
        for code in (self.game, self.ours):
            self.assertEqual(leave(SL, code, 0xFF), (0, 1000, 600))


@unittest.skipUnless(Uc and os.path.exists(WOTR_EXE), "needs unicorn and Wake of the Ravager's DSUN.EXE")
class WakesOwnTest(unittest.TestCase):
    def test_wake_passes_it_by_and_plays_a_walk(self):
        with open(WOTR_EXE, "rb") as f:
            game = f.read()
        ours = gamepatch.patched(game, patches=ravager.PATCHES, size=ravager.WOTR_SIZE)
        for code in (game, ours):
            self.assertEqual(leave(WAKE, code, -2474), (0, 1000, 600))
            self.assertEqual(leave(WAKE, code, 3, WALK), (3, 1012, 597))


if __name__ == "__main__":
    unittest.main()
