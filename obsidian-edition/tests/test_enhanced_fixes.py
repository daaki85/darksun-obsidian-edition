"""Fixes from Shattered Lands Enhanced's list of the original's bugs, run in an emulated CPU where they are
code (needs unicorn, else skipped): the thri-kreen bite's race test (gamepatch's kreen_bite_race), and the
halfling's +1 with a sling or a thrown weapon (game.halfling_shot, the dice log's and the THAC0 shown)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import game, gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

CODE = 0x1000      # CS 0: the patch at IP 1000h, so its jumps land at 1000h + (7A6DDh, 7A6E0h - 7A6BAh)
DATA = 0x20000     # DS
STACK = 0x30000    # SS, BP 100h
CREATURE = 0x8000  # the attacker's creature (the far pointer at [bp-0Eh]): its word +16h
SHEETS = 0x9000    # what DS:1661h points at: 47h-byte records, the race at +18h
SKIP, GO = 0x1000 + 0x7A6DD - 0x7A6BA, 0x1000 + 0x7A6E0 - 0x7A6BA


def run(monster_word: int, race: int):
    """The patched block for an attacker whose sheet is record 2: where it goes on, and [bp-4]'s byte."""
    code = {p.name: p for p in gamepatch.PATCHES}["kreen_bite_race"].replacement
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x40000)
    uc.mem_write(CODE, code)
    uc.mem_write(DATA + 0x1661, struct.pack("<HH", 0, SHEETS >> 4))
    uc.mem_write(SHEETS + 2 * 0x47 + 0x18, bytes((race,)))
    uc.mem_write(CREATURE + 0x16, struct.pack("<H", monster_word))
    bp = 0x100
    uc.mem_write(STACK + bp - 0x0E, struct.pack("<HH", 0, CREATURE >> 4))
    uc.mem_write(STACK + bp - 0x08, struct.pack("<H", 2))
    uc.mem_write(STACK + bp - 0x04, struct.pack("<H", 0x5C5C))  # (a stale word)
    uc.reg_write(r.UC_X86_REG_DS, DATA >> 4)
    uc.reg_write(r.UC_X86_REG_SS, STACK >> 4)
    uc.reg_write(r.UC_X86_REG_SP, 0x80)
    uc.reg_write(r.UC_X86_REG_BP, bp)
    stops = []
    uc.hook_add(__import__("unicorn").UC_HOOK_CODE,
                lambda u, address, size, data: (stops.append(address), u.emu_stop()) if address in (SKIP, GO) else None)
    uc.emu_start(CODE, CODE + 0x100, timeout=1000000, count=100)
    return stops[0], uc.mem_read(STACK + bp - 4, 1)[0]


@unittest.skipIf(Uc is None, "unicorn not installed")
class KreenBiteTests(unittest.TestCase):
    def test_a_person_goes_on_only_as_a_thri_kreen(self):
        self.assertEqual(run(0, 8), (GO, 8))
        self.assertEqual(run(0, 3), (SKIP, 3))

    def test_a_monster_goes_on_with_its_race_read(self):
        self.assertEqual(run(1, 8), (GO, 8))
        self.assertEqual(run(15, 1), (GO, 1))  # (no longer the stale word: no bite by chance)

    def test_the_bite_test_reads_a_byte(self):
        self.assertEqual({p.name: p for p in gamepatch.PATCHES}["kreen_bite_test"].replacement, bytes((0x80,)))


class HalflingTests(unittest.TestCase):
    def test_slings_and_thrown_weapons(self):
        halfling, human = bytes(game.SHEET_RACE) + bytes((6,)), bytes(game.SHEET_RACE) + bytes((1,))
        self.assertTrue(game.halfling_shot(halfling, 0x02))   # a sling: shoots, no ammunition flag
        self.assertTrue(game.halfling_shot(halfling, 0x12))   # a thrown weapon
        self.assertTrue(game.halfling_shot(halfling, 0x11))   # a melee weapon that may be thrown
        self.assertFalse(game.halfling_shot(halfling, 0x0A))  # a bow (shoots arrows)
        self.assertFalse(game.halfling_shot(halfling, 0x01))  # a plain melee weapon
        self.assertFalse(game.halfling_shot(human, 0x02))

    def test_both_games_ask_for_a_shot_from_the_first_weapon(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            by = {p.name: p for p in patches}
            self.assertEqual(by["halfling_range"].replacement, bytes((1,)))   # (a distance over 1: a shot)
            self.assertEqual(by["halfling_weapon"].replacement, bytes((0xFE,)))  # (-2: the finder's "from the first")
        self.assertEqual({p.name: p for p in gamepatch.PATCHES}["halfling_thrown"].replacement, bytes.fromhex("1000"))


if __name__ == "__main__":
    unittest.main()
