"""A charm's end in Shattered Lands gives a creature its side back (gamepatch's charm_end_foe): the game's own bytes from DSUN_SL,
run in an emulated CPU (needs unicorn)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

PATCH = next(p for p in gamepatch.PATCHES if p.name == "charm_end_foe")
THINGS, FIGHT = 0x3972, 0x377E  # (the segments the game fills in for 360h, and the fight's word)
CS, DS, CREATURES, SHEETS = 0x1000, 0x5000, 0x7000, 0x8000
THING, CREATURE, SHEET = 6, 5, 9


class CharmEnd(unittest.TestCase):
    def test_the_games_words_stay(self):
        """The two words that the game fills in as it loads the overlay are where they were."""
        self.assertEqual(len(PATCH.original), len(PATCH.replacement))
        for at in (0x787EE, 0x78817):
            at -= PATCH.offset
            self.assertEqual(PATCH.original[at:at + 3], PATCH.replacement[at:at + 3])
            self.assertEqual(PATCH.original[at + 1:at + 3], bytes.fromhex("6003"))
        self.assertEqual([i for i in range(len(PATCH.replacement)) if PATCH.replacement[i:i + 2] == bytes.fromhex("6003")],
                         [6, 0x2F])

    @unittest.skipIf(Uc is None, "needs unicorn")
    def test_sides(self):
        folder = os.environ.get("DSUN_SL")
        if not folder:
            self.skipTest("DSUN_SL names no game folder")
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        self.assertEqual(exe[PATCH.offset:PATCH.offset + len(PATCH.original)], PATCH.original)

        def side(code, on_sheet, fight):
            mu = Uc(UC_ARCH_X86, UC_MODE_16)
            mu.mem_map(0, 0x100000)
            mu.mem_write(CS * 16, bytes(code).replace(bytes.fromhex("6003"), struct.pack("<H", THINGS)))
            mu.mem_write(DS * 16 + 0x1665, struct.pack("<HH", 0x20, CREATURES))
            mu.mem_write(DS * 16 + 0x1661, struct.pack("<HH", 0x30, SHEETS))
            mu.mem_write(THINGS * 16 + 0xC37 + THING * 3, struct.pack("<H", CREATURE))
            creature = CREATURES * 16 + 0x20 + CREATURE * 0x3A
            mu.mem_write(creature + 4, struct.pack("<H", SHEET))
            mu.mem_write(creature + 0x1D, b"\x01")
            mu.mem_write(SHEETS * 16 + 0x30 + SHEET * 0x47 + 0x3C, bytes([on_sheet]))
            mu.mem_write(FIGHT * 16 + 0x19, struct.pack("<H", fight))
            for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, DS), (r.UC_X86_REG_SP, 0xF000),
                               (r.UC_X86_REG_SI, THING), (r.UC_X86_REG_DI, 0x77), (r.UC_X86_REG_BP, 0xF100)):
                mu.reg_write(reg, value)
            mu.emu_start(CS * 16, CS * 16 + len(code), count=100)
            self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_BP)],
                             [0xF000, THING, 0x77, 0xF100])
            return mu.mem_read(creature + 0x1D, 1)[0]

        for on_sheet in (1, 2, 4):
            for fight in (0, 1, 2, 4):
                with self.subTest(on_sheet=on_sheet, fight=fight):
                    self.assertEqual(side(PATCH.original, on_sheet, fight), on_sheet)
                    self.assertEqual(side(PATCH.replacement, on_sheet, fight), 2 if on_sheet == 4 and fight else on_sheet)


if __name__ == "__main__":
    unittest.main()
