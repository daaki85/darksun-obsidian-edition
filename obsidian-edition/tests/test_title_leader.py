"""The title menu putting the leader's number back to the first member (gamepatch's title_leader), run in an emulator
from the games' own files: RESTART left the last party's leader, and a new party with nobody in that slot stood still
as its game began, its memory list written over (Shattered Lands), or had nobody on the map (Wake of the Ravager)."""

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

SL_EXE = os.environ.get("DSUN_EXE") or "/tmp/playtest/inst/DSUN.EXE"
WOTR_EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
CS, SS = 0x6000, 0x4000
LEADER = 0x369  # (in the leader's segment)


def title(code, patch, window):
    """The routine's test of its window's far pointer, WINDOW, up to the message for none, or past it: (the leader's
    number after it, a third member's before; whether it took the window as opened)."""
    window_seg, leader_seg = struct.unpack_from("<H", patch.original, 1)[0], struct.unpack_from("<H", patch.replacement, 1)[0]
    at = patch.offset
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x110000)
    mu.mem_write(CS * 16, code[at:at + 0x20])
    # (the game's loader turns the segments' numbers into addresses; here the numbers are the addresses)
    mu.mem_write(window_seg * 16, struct.pack("<HH", *window))
    mu.mem_write(leader_seg * 16 + LEADER, b"\x03\x00")
    for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, 0x8000),
                       (r.UC_X86_REG_ES, window_seg), (r.UC_X86_REG_AX, window[0]), (r.UC_X86_REG_DX, window[1])):
        mu.reg_write(reg, value)
    refused, opened = CS * 16 + 14, CS * 16 + 14 + 9  # (after the "jne", and where it goes)
    seen = []

    def step(uc, address, size, _):
        if address in (refused, opened):
            seen.append(address == opened)
            uc.emu_stop()
    mu.hook_add(UC_HOOK_CODE, step)
    mu.emu_start(CS * 16, CS * 16 + 0x20, count=40)
    assert mu.reg_read(r.UC_X86_REG_SP) == 0x8000
    return struct.unpack("<H", mu.mem_read(leader_seg * 16 + LEADER, 2))[0], seen[0]


class Titles:
    path, patches, size = "", (), 0

    def setUp(self):
        with open(self.path, "rb") as f:
            self.game = f.read()
        self.patch = next(p for p in self.patches if p.name == "title_leader")
        self.ours = gamepatch.patched(self.game, patches=self.patches, size=self.size)

    def test_the_game_left_the_leader(self):
        self.assertEqual(title(self.game, self.patch, (0x10, 0x5000)), (3, True))

    def test_the_first_member_leads_again(self):
        for window in ((0x10, 0x5000), (0, 0x5000), (4, 0)):
            self.assertEqual(title(self.ours, self.patch, window), (0, True), window)

    def test_a_window_that_did_not_open_is_still_told(self):
        for code in (self.game, self.ours):
            self.assertFalse(title(code, self.patch, (0, 0))[1])


@unittest.skipUnless(Uc and os.path.exists(SL_EXE), "needs unicorn and the game's DSUN.EXE")
class ShatteredLands(Titles, unittest.TestCase):
    path, patches, size = SL_EXE, gamepatch.PATCHES, gamepatch.GOG_SIZE


@unittest.skipUnless(Uc and os.path.exists(WOTR_EXE), "needs unicorn and Wake of the Ravager's DSUN.EXE")
class Wake(Titles, unittest.TestCase):
    path, patches, size = WOTR_EXE, ravager.PATCHES, ravager.WOTR_SIZE


if __name__ == "__main__":
    unittest.main()
