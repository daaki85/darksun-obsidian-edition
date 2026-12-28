"""The page of a spell shut by a right-click, and what is written under it (both games' "spell_page_again" and
"spell_page_colours"). The game's own bytes are in the patches, so they run here without the game's files."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

CODE, STACK, DATA, ITEMS = 0x200, 0x8000, 0x2000, 0x3000   # (the last two are segments)
# each game's: item's number, far pointer to the item records, a record's length, the window on show, the segments of
# CHOOSE A SPELL's window and of the page's (the selectors stand for themselves here), the page's pointer from the first
GAMES = {gamepatch: (0x33BC, 0x165D, 0x15, 0x418, 0x2F0), ravager: (0x2E62, 0x19C1, 0x17, 0x4C8, 0xE0)}


def patch(module, name):
    return next(p for p in module.PATCHES if p.name == name)


def machine(code):
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x100000)
    mu.mem_write(CODE, code)
    mu.reg_write(r.UC_X86_REG_SP, STACK)
    mu.reg_write(r.UC_X86_REG_DS, DATA)
    return mu


def word(mu, at):
    return struct.unpack("<H", mu.mem_read(at, 2))[0]


@unittest.skipUnless(Uc, "needs unicorn")
class SpellPageTests(unittest.TestCase):
    def right_click(self, module, code, item, name=0):
        """(where the code goes on, SI, AX) for a right-click on the page of record ITEM, the record's first word NAME."""
        number, records, size, _, _ = GAMES[module]
        mu = machine(code)
        mu.mem_write(DATA * 16 + number, struct.pack("<H", item))
        mu.mem_write(DATA * 16 + records, struct.pack("<HH", 0x100, ITEMS))
        mu.mem_write(ITEMS * 16 + 0x100 + item * size & 0xFFFFF, struct.pack("<h", name))
        shut, on = CODE - 7, CODE + len(code)       # (the left-click's way out, seven bytes before; the way on)
        ends = []
        mu.hook_add(4, lambda m, at, size, _: (ends.append(at), m.emu_stop()) if at in (shut, on) else None)
        mu.emu_start(CODE, 0xFFFF, count=100)
        return ends[0] - CODE, mu.reg_read(r.UC_X86_REG_SI), mu.reg_read(r.UC_X86_REG_AX)

    def test_a_spells_page_shuts_and_an_items_turns_as_before(self):
        for module in GAMES:
            p = patch(module, "spell_page_again")
            self.assertEqual(self.right_click(module, p.replacement, 0xFFFF)[0], -7)
            self.assertEqual(self.right_click(module, p.original, 0xFFFF)[0], 56)   # (the game read a record -1)
            for item in (0, 1, 37):
                for name in (0, 5, -5, 30000):
                    self.assertEqual(self.right_click(module, p.replacement, item, name),
                                     self.right_click(module, p.original, item, name))

    def test_the_colours_follow_the_window_under_the_page(self):
        for module, (number, _, _, window, page) in GAMES.items():
            code = b"\xb8" + patch(module, "spell_page_colours").replacement    # (its first two bytes a word "mov ax" takes)
            for segment, colours in ((0, 4), (0x8DAD, 6)):
                mu = machine(code)
                at = window * 16
                mu.mem_write(at, struct.pack("<HH", 4 if segment else 0, segment))
                mu.mem_write(at + page, struct.pack("<HH", 4, 0x7777))
                mu.emu_start(CODE, CODE + len(code))
                self.assertEqual(word(mu, STACK - 2), colours)
                self.assertEqual(bytes(mu.mem_read(at + page, 4)), bytes(4))        # (the page is shut)
                self.assertEqual(word(mu, DATA * 16 + number), 0xFFFF)              # (no item on it)

    def test_the_words_come_back_after_level_and_cancel(self):
        """LEVEL's end calls the opening's last part (from its drawing on) and goes on with the stack it had."""
        places = {gamepatch: (0x858B4, 0x858C1, 0x85C37), ravager: (0x934D1, 0x934DE, 0x93876)}
        for module, (tail, words, after) in places.items():
            frame, end = patch(module, "spell_words_frame"), patch(module, "spell_words_stay")
            base = tail & ~0xF
            mu = machine(b"")
            mu.mem_write(CODE + frame.offset - base, frame.replacement)
            mu.mem_write(CODE + end.offset - base, end.replacement)
            mu.mem_write(CODE + tail - base, b"\x90" * (words - tail) + bytes.fromhex("6a01c9cb"))  # (its own end)
            mu.reg_write(r.UC_X86_REG_BP, 0x7777)
            stop = CODE + after - base
            mu.emu_start(CODE + end.offset - base, stop, count=100)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_IP), mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BP)),
                             (stop, STACK, 0x7777))


if __name__ == "__main__":
    unittest.main()
