"""A typed box's key test (gamepatch and ravager "typed_percent"): the patch's bytes run in the emulator for every key
0-255, refusing "%" and keeping the game's 20h-7Eh for the rest, in both games' copies of the code."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, Uc
    from unicorn import x86_const as x86
except ImportError:
    Uc = None

TAKE, REFUSE = 0x3228A - 0x3227A, (0x32129 - 0x3227A) & 0xFFFF  # (the game's targets, the patch at IP 0)


def patch(patches):
    return next(p for p in patches if p.name == "typed_percent")


def taken(code, key):
    """Whether the bytes CODE, run with DI the key, go on to the key's use (not the refusal's jump)."""
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x30000)
    base = 0x10000  # CS 1000h, IP 0
    uc.mem_write(base, code)
    uc.reg_write(x86.UC_X86_REG_CS, 0x1000)
    uc.reg_write(x86.UC_X86_REG_DI, key)
    stops = {base + TAKE, base + REFUSE}
    uc.hook_add(UC_HOOK_CODE, lambda uc, at, size, _: at in stops and uc.emu_stop())
    uc.emu_start(base, base + 0x20000, count=8)  # (at most five orders and the jump)
    ip = uc.reg_read(x86.UC_X86_REG_IP)
    assert ip in (TAKE, REFUSE), hex(ip)
    return ip == TAKE


@unittest.skipIf(Uc is None, "unicorn is not installed")
class TypedPercent(unittest.TestCase):
    def test_the_games_bytes_take_percent(self):
        self.assertTrue(taken(patch(gamepatch.PATCHES).original, 0x25))

    def test_every_key_but_percent_as_the_game_had_it(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            p = patch(patches)
            for key in range(256):
                with self.subTest(offset=hex(p.offset), key=key):
                    self.assertEqual(taken(p.replacement, key), 0x20 <= key <= 0x7E and key != 0x25)
                    self.assertEqual(taken(p.original, key), 0x20 <= key <= 0x7E)

    def test_both_games_the_same_bytes(self):
        sl, wotr = patch(gamepatch.PATCHES), patch(ravager.PATCHES)
        self.assertEqual((sl.original, sl.replacement), (wotr.original, wotr.replacement))
        self.assertEqual(wotr.offset, 0x36A8F)


if __name__ == "__main__":
    unittest.main()
