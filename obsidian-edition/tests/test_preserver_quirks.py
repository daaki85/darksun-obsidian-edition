"""Quirks of the original that the Preserver Engine lists, fixed here: the music's volume after a fight
(gamepatch's fight_music_volume). The fight's end once gave the music driver its own volume less 15; it now
gives it the game menu's MUSIC volume (DS:232Eh). Run in an emulated CPU (needs unicorn, else skipped); with
DSUN_SL naming the game's folder, the patch is checked against the game's own bytes too."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

PATCH = next(p for p in gamepatch.PATCHES if p.name == "fight_music_volume")


class FightMusicVolume(unittest.TestCase):
    def test_same_length_and_place(self):
        self.assertEqual(PATCH.offset, 0x5729D)
        self.assertEqual(len(PATCH.original), len(PATCH.replacement))
        # the segment word before it ("mov ax,348h" at 57298h, fixed up when the overlay loads) is not touched
        self.assertGreater(PATCH.offset, 0x57298 + 2)

    @unittest.skipIf(Uc is None, "needs unicorn")
    def test_pushes_the_menus_volume(self):
        # the block as patched: "mov ax,348h / mov es,ax", the patch, then "push ax" (the driver's argument)
        code = bytes.fromhex("b848038ec0") + PATCH.replacement + bytes.fromhex("50")
        for setting, driver in ((100, 100), (70, 85), (127, 100), (0, 15)):
            with self.subTest(setting=setting):
                mu = Uc(UC_ARCH_X86, UC_MODE_16)
                mu.mem_map(0, 0x40000)
                mu.mem_write(0x1000, code)
                ds, es = 0x2000, 0x348
                mu.mem_write(ds * 16 + 0x232E, bytes([setting]))
                mu.mem_write(es * 16 + 0x2AE, bytes([driver]))  # the driver's volume (the old read)
                mu.reg_write(r.UC_X86_REG_DS, ds)
                mu.reg_write(r.UC_X86_REG_SS, 0x3000)
                mu.reg_write(r.UC_X86_REG_SP, 0x100)
                mu.reg_write(r.UC_X86_REG_AX, 0xFFFF)
                mu.emu_start(0x1000, 0x1000 + len(code))
                pushed = int.from_bytes(mu.mem_read(0x3000 * 16 + 0xFE, 2), "little")
                self.assertEqual(pushed, setting)

    @unittest.skipIf(Uc is None, "needs unicorn")
    def test_the_games_own_block_lowered_by_15(self):
        # the game's block gave the driver its volume less 15: with the volume cut at 100, 85
        code = bytes.fromhex("b848038ec0") + PATCH.original + bytes.fromhex("50")
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x40000)
        mu.mem_write(0x1000, code)
        mu.mem_write(0x348 * 16 + 0x2AE, bytes([100]))
        mu.reg_write(r.UC_X86_REG_SS, 0x3000)
        mu.reg_write(r.UC_X86_REG_SP, 0x100)
        mu.emu_start(0x1000, 0x1000 + len(code))
        self.assertEqual(int.from_bytes(mu.mem_read(0x3000 * 16 + 0xFE, 2), "little"), 85)

    def test_in_the_games_file(self):
        folder = os.environ.get("DSUN_SL")
        if not folder:
            self.skipTest("DSUN_SL names no game folder")
        data = open(os.path.join(folder, "DSUN.EXE"), "rb").read()
        self.assertEqual(data[0x57298:0x5729D], bytes.fromhex("b848038ec0"))
        self.assertEqual(data[PATCH.offset:PATCH.offset + len(PATCH.original)], PATCH.original)
        self.assertEqual(data[PATCH.offset + len(PATCH.original)], 0x50)  # push ax


if __name__ == "__main__":
    unittest.main()
