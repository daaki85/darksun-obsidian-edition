"""Quirks of the original that the Preserver Engine lists, fixed here: the music's volume after a fight
(gamepatch's fight_music_volume) and its end (fight_music_ends). The fight's end once gave the music driver its
own volume less 15; it now gives it the game menu's MUSIC volume (DS:232Eh). A fight's own music level now goes to
the scripts' latch (DS:0D9Ah) too, so that the fight's end asks for the walking music. Run in an emulated CPU (needs unicorn, else skipped); with
DSUN_SL naming the game's folder, the patch is checked against the game's own bytes too."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

PATCH = next(p for p in gamepatch.PATCHES if p.name == "fight_music_volume")
ENDS = next(p for p in gamepatch.PATCHES if p.name == "fight_music_ends")
LEVEL, WALK = 0x62FD1, 0x63004  # the call the level's push goes to; the fight's end
WALK_CODE = bytes.fromhex("558bec803e9a0d017418c6069a0d01833e621100740ca09a0db400509a00007002595dcb")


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


class FightMusicEnds(unittest.TestCase):
    """A fight whose music only its foe's level asked for ends with the walking music (branch 1)."""

    def asked(self, code, latch):
        """The levels asked of the music driver by a fight's start with a level of 8, then by its end."""
        ds, stack, driver, back = 0x2000, 0x3000, 0x70000, 0x7F000
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        call = bytes.fromhex("9a00000070")  # (the driver's segment, as the overlay's loading fixes it up)
        mu.mem_write(0x1000, code + call + b"\x59\xcb")  # pop cx / retf, as at 62FD6h (no frame here)
        mu.mem_write(0x1100, WALK_CODE.replace(bytes.fromhex("9a00007002"), call))
        mu.mem_write(driver, b"\xcb")
        mu.mem_write(ds * 16 + 0x0D9A, bytes([latch]))
        mu.mem_write(ds * 16 + 0x1162, b"\x01\x00")
        asked = []

        def hook(mu, address, size, _):
            if address == driver:
                top = mu.reg_read(r.UC_X86_REG_SS) * 16 + mu.reg_read(r.UC_X86_REG_SP)
                asked.append(int.from_bytes(mu.mem_read(top + 4, 2), "little"))

        mu.hook_add(UC_HOOK_CODE, hook)
        for start in (0x1000, 0x1100):
            mu.reg_write(r.UC_X86_REG_CS, 0)
            mu.reg_write(r.UC_X86_REG_DS, ds)
            mu.reg_write(r.UC_X86_REG_SS, stack)
            mu.reg_write(r.UC_X86_REG_SP, 0x100)
            mu.reg_write(r.UC_X86_REG_DX, 8)
            mu.mem_write(stack * 16 + 0x100, bytes.fromhex("00f00070"))  # back to 7000:F000
            mu.emu_start(start, back)
        return asked, mu.mem_read(ds * 16 + 0x0D9A, 1)[0]

    @unittest.skipIf(Uc is None, "needs unicorn")
    def test_the_walking_music_is_back(self):
        self.assertEqual(self.asked(ENDS.original, 1), ([8], 1))  # the game's own: 8 for ever
        self.assertEqual(self.asked(ENDS.replacement, 1), ([8, 1], 1))
        self.assertEqual(self.asked(ENDS.replacement, 8), ([8, 1], 1))  # (a script asked for it as well)

    def test_in_the_games_file(self):
        folder = os.environ.get("DSUN_SL")
        if not folder:
            self.skipTest("DSUN_SL names no game folder")
        data = open(os.path.join(folder, "DSUN.EXE"), "rb").read()
        self.assertEqual(ENDS.offset + len(ENDS.original), LEVEL)
        self.assertEqual(data[ENDS.offset:LEVEL], ENDS.original)
        self.assertEqual(data[LEVEL], 0x9A)  # the call: its segment word is fixed up, and not touched
        self.assertEqual(data[WALK:WALK + len(WALK_CODE)], WALK_CODE)


if __name__ == "__main__":
    unittest.main()
