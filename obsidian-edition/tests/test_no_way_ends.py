"""Somebody sent off the map's edge (column -1) where no way leads (both games' "no_way_ends"): the walk routine gives up, as for
any other place out of reach. Run in an emulator from the games' own files, the way search answering "none"."""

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
CS, DS, SS, BP, RECORD = 0x6000, 0x2000, 0x4000, 0x8000, 0x100
MINER, HERE = 36, (2, 69)


class NoWay:
    path, patches, size = "", (), 0
    code = top = out = far_off = search = none = record = 0  # (file offsets; the record's far pointer from BP)

    def setUp(self):
        with open(self.path, "rb") as f:
            self.game = f.read()
        self.ours = gamepatch.patched(self.game, patches=self.patches, size=self.size)

    def searches(self, exe, column, row=69):
        """How many ways the routine looks for before it gives up on COLUMN, ROW (None: it never does, 50 at the most)."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x110000)
        mu.mem_write(CS * 16, exe[self.code:self.code + 0x1000])
        for at, to in ((self.far_off, self.search), (self.search, self.none)):  # (the test of ways over 24 squares: near enough)
            mu.mem_write(CS * 16 + at - self.code, b"\xe9" + struct.pack("<h", to - at - 3))
        mu.mem_write(SS * 16 + BP + self.record, struct.pack("<HH", RECORD, DS))
        mu.mem_write(SS * 16 + BP - 10, struct.pack("<hhhh", row, column, HERE[1], HERE[0]))
        for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_BP, BP),
                           (r.UC_X86_REG_SP, BP - 0x700), (r.UC_X86_REG_SI, MINER)):
            mu.reg_write(reg, value)
        seen = []

        def passed(mu, address, size, _):
            place = address - CS * 16 + self.code
            if place == self.out:
                mu.emu_stop()
            elif place == self.search:
                seen.append(1)
                if len(seen) == 50:
                    mu.emu_stop()

        mu.hook_add(UC_HOOK_CODE, passed)
        mu.emu_start(CS * 16 + self.top - self.code, 0, count=20000)
        return len(seen) if len(seen) < 50 else None

    def test_the_game_never_gave_up_on_the_edge(self):
        self.assertIsNone(self.searches(self.game, -1))

    def test_the_edge_is_given_up(self):
        self.assertEqual(self.searches(self.ours, -1), 1)

    def test_any_other_place_as_before(self):
        for exe in (self.game, self.ours):
            self.assertEqual(self.searches(exe, 40), 1)


@unittest.skipUnless(Uc and os.path.exists(SL_EXE), "needs unicorn and the game's DSUN.EXE")
class ShatteredLands(NoWay, unittest.TestCase):
    path, patches, size = SL_EXE, gamepatch.PATCHES, gamepatch.GOG_SIZE
    code, top, out, far_off, search, none, record = 0x20000, 0x2032E, 0x20363, 0x203B6, 0x20433, 0x205A3, -0x1E


@unittest.skipUnless(Uc and os.path.exists(WOTR_EXE), "needs unicorn and Wake of the Ravager's DSUN.EXE")
class Wake(NoWay, unittest.TestCase):
    path, patches, size = WOTR_EXE, ravager.PATCHES, ravager.WOTR_SIZE
    code, top, out, far_off, search, none, record = 0x23600, 0x23BA2, 0x23BD6, 0x23C29, 0x23C92, 0x23E53, -0x1C


if __name__ == "__main__":
    unittest.main()
