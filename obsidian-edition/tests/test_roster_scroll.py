"""Wake of the Ravager's ADD window leaves nothing behind for the SAVE and LOAD windows (ravager.PATCHES' "roster_scroll"),
run in an emulator from the game's own file. The three share the row chosen and how far the list is scrolled; SAVE never sets
the scroll, so after ADD's list was scrolled it read its lines past the end of its list and the game stopped."""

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

EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
START, END = 0x5903C, 0x5904C  # (ADD's way out: ES its words, up to the jump on "has it a list")
CS, DS, SS, SP, WORDS, DI = 0x6000, 0x2000, 0x4000, 0x8000, 0x3000, 0x1234
LIST = 0x40C8


@unittest.skipUnless(Uc and os.path.exists(EXE), "needs unicorn and the sequel's DSUN.EXE")
class RosterScroll(unittest.TestCase):
    def leave(self, code, has_list):
        """(the row, the scroll, the window's address, whether the jump sees no list) after ADD's way out."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x110000)
        mu.mem_write(CS * 16, code[START:END])
        mu.mem_write(WORDS * 16, struct.pack("<HHI", 5, 29, 0x5A950004))
        mu.mem_write(DS * 16 + LIST, struct.pack("<I", 0x5A460004 if has_list else 0))
        for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, SP),
                           (r.UC_X86_REG_ES, WORDS), (r.UC_X86_REG_DI, DI)):
            mu.reg_write(reg, value)
        mu.emu_start(CS * 16, CS * 16 + END - START, count=20)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_DI)), (SP, DI))
        return (*struct.unpack("<HHI", mu.mem_read(WORDS * 16, 8)), bool(mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40))

    def test_nothing_left(self):
        with open(EXE, "rb") as f:
            game = f.read()
        ours = gamepatch.patched(game, patches=ravager.PATCHES, size=ravager.WOTR_SIZE)
        for has_list in (True, False):
            with self.subTest(has_list=has_list):
                self.assertEqual(self.leave(game, has_list), (5, 29, 0, not has_list))
                self.assertEqual(self.leave(ours, has_list), (0, 0, 0, not has_list))


if __name__ == "__main__":
    unittest.main()
