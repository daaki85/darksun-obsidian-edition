"""The talk menu's paging fixes (gamepatch's menu_page, ravager's menu_page_up and menu_page_down),
run in an emulated CPU (needs unicorn, else skipped): a new menu pages from its first line, not from
where the last menu's paging left off (a kept bug of the original that Shattered Lands Enhanced lists)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

CODE, DATA = 0x1000, 0x20000  # the code (CS 0) and the data segment, linear


def run(code: bytes, words: dict, bytes_: dict = None, ax: int = 0x1234):
    """Run CODE with DS's words and bytes set; the data segment after it."""
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x40000)
    uc.mem_write(CODE, code)
    for at, value in words.items():
        uc.mem_write(DATA + at, struct.pack("<H", value & 0xFFFF))
    for at, value in (bytes_ or {}).items():
        uc.mem_write(DATA + at, bytes((value,)))
    uc.reg_write(r.UC_X86_REG_DS, DATA >> 4)
    uc.reg_write(r.UC_X86_REG_SS, 0x3000)
    uc.reg_write(r.UC_X86_REG_SP, 0x100)
    uc.reg_write(r.UC_X86_REG_AX, ax)
    uc.emu_start(CODE, CODE + len(code), timeout=1000000, count=200)
    word = lambda at: struct.unpack("<h", uc.mem_read(DATA + at, 2))[0]
    byte = lambda at: uc.mem_read(DATA + at, 1)[0]
    return word, byte


@unittest.skipIf(Uc is None, "unicorn not installed")
class MenuPagingTests(unittest.TestCase):
    def test_sl_new_menu_sets_the_paging_to_0(self):
        p = {x.name: x for x in gamepatch.PATCHES}["menu_page"]
        word, byte = run(p.replacement, {0x1F0A: 0x0700, 0x5502: 0x0903})
        self.assertEqual((byte(0x1F0A), word(0x1F0B), byte(0x5502)), (0xFF, 0, 0))
        self.assertEqual(byte(0x5503), 9)  # (the menu's count, beside the first line, kept)

    def _sequel(self, name, top, count, stale):
        p = {x.name: x for x in ravager.PATCHES}[name]
        word, byte = run(p.replacement, {0x044C: stale}, {0x6321: top, 0x6322: count})
        return word(0x044C), byte(0x6321)

    def _sequel_original(self, name, top, count):
        """The game's own block with its paging word in step with the first line (as it is within one menu)."""
        p = {x.name: x for x in ravager.PATCHES}[name]
        word, byte = run(p.original, {0x044C: top}, {0x6321: top, 0x6322: count})
        return word(0x044C), byte(0x6321)

    def test_sequel_pages_from_the_menu_s_first_line(self):
        # a new menu of 12 lines (first line 0) after a menu left its paging at 3: down shows line 5 on
        self.assertEqual(self._sequel("menu_page_down", 0, 12, 3), (5, 5))
        self.assertEqual(self._sequel("menu_page_up", 5, 12, 8), (0, 0))

    def test_sequel_same_as_the_game_within_one_menu(self):
        for count in range(0, 20):
            for top in range(0, max(1, count - 4)):
                for name in ("menu_page_down", "menu_page_up"):
                    self.assertEqual(self._sequel(name, top, count, 77), self._sequel_original(name, top, count),
                                     (name, top, count))


if __name__ == "__main__":
    unittest.main()
