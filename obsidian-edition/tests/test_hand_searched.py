"""A script's search of the party (gamepatch and ravager "hand_searched"): the game's own routine run in the emulator
over parties of one to four with a thing on the pointer, which every search should reach once after the last member."""

import os
import struct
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

# variable: patches, header, the routine, the party's far pointer, record size, the pointer's thing, its segment, table
GAMES = {"DSUN_SL": (gamepatch.PATCHES, 0x5400, 0x1F785, 0x1665, 0x3A, 0x179E, 0x3972, 0xC36),
         "DSUN_WOTR": (ravager.PATCHES, 0x5200, 0x22D76, 0x19C9, 0x31, 0x1A32, 0x3F49, 0xC33)}
DS, PARTY, RET, NONE, HELD = 0x6000, 0x8000, 0x9000, 0x270F, 523


def search(image, game, members):
    """The results of the routine called again and again from 270Fh, MEMBERS the party's slots in use."""
    _, header, at, party_ptr, size, thing, seg, table = game
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x100000)
    uc.mem_write(0, image[header:])  # (loaded at segment 0: the routine's segment numbers as they are)
    cs = at - header >> 4
    uc.mem_write(DS * 16 + party_ptr, struct.pack("<HH", 0, PARTY))
    for n in range(4):
        uc.mem_write(PARTY * 16 + n * size + 6, struct.pack("<h", -1 if n in members else 0))
    uc.mem_write(DS * 16 + thing, struct.pack("<H", HELD))
    uc.mem_write(seg * 16 + 0xA, b"\x01\x00")
    uc.mem_write(seg * 16 + table + HELD * 3, b"\x01")
    found, dx = [], NONE
    uc.hook_add(UC_HOOK_CODE, lambda uc, a, s, _: a == RET * 16 and uc.emu_stop())
    for _ in range(8):
        uc.reg_write(x86.UC_X86_REG_SS, 0x7000)
        uc.mem_write(0x70000 + 0xFC, struct.pack("<HHH", 0, RET, dx))  # (the far return, then the argument)
        uc.reg_write(x86.UC_X86_REG_SP, 0xFC)
        uc.reg_write(x86.UC_X86_REG_DS, DS)
        uc.reg_write(x86.UC_X86_REG_CS, cs)
        uc.emu_start((at - header), RET * 16, count=400)
        dx = uc.reg_read(x86.UC_X86_REG_AX)
        if dx == NONE:
            return found
        found.append(dx)
    return found


@unittest.skipIf(Uc is None, "unicorn is not installed")
class HandSearched(unittest.TestCase):
    def check(self, variable):
        path = os.path.join(os.environ.get(variable, ""), "DSUN.EXE")
        if not os.path.exists(path):
            self.skipTest("needs a game's files (DSUN_SL, DSUN_WOTR)")
        game = GAMES[variable]
        original = open(path, "rb").read()
        patch = next(p for p in game[0] if p.name == "hand_searched")
        self.assertEqual(original[patch.offset:patch.offset + len(patch.original)], patch.original)
        fixed = bytearray(original)
        fixed[patch.offset:patch.offset + len(patch.replacement)] = patch.replacement
        for members in ([0, 1, 2, 3], [0, 1, 2], [0], [0, 2], [1, 3], [3], []):
            with self.subTest(members=members):
                self.assertEqual(search(bytes(fixed), game, members), members + [HELD])
        self.assertEqual(search(original, game, [0, 1, 2, 3]), [0, 1, 2, 3, HELD])
        self.assertEqual(search(original, game, [0, 1, 2]), [0, 1, 2])  # (the game's bug: no thing on the pointer)

    def test_shattered_lands(self):
        self.check("DSUN_SL")

    def test_wake_of_the_ravager(self):
        self.check("DSUN_WOTR")


if __name__ == "__main__":
    unittest.main()
