"""A click or a key while the creation screen's DONE is running: no button's of the screen (both games' "cr_done_clicks").

The start of the screen's own handler is in the patch, so its choice by message runs here without the game's files."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

STACK, AT = 0x8000, 0x100
OPEN, CLICK, KEY = 1, 2, 6
NOTHING, REFUSED, BUTTONS, KEYS = "nothing", "refused", "buttons", "keys"
MARK = 0x46                             # (its DS address: a byte of a message the C library never prints in play)
#: each game's: the place the opening sets to 0 and its size, and where the handler goes on
#: from its start (nothing, no answer at all, a button's click, a key), counted from the patch's first byte
GAMES = ((gamepatch, 0x11DA, 2, {0x163: NOTHING, 0x181: REFUSED, 0x43: BUTTONS, 0x21: KEYS}),
         (ravager, 0x1462, 1, {0x15A: NOTHING, 0x178: REFUSED, 0x42: BUTTONS, 0x20: KEYS}))


def handled(code, message, mark, opened_at, ways):
    """(where the handler goes on or its answer, the mark after, the opening's word after)"""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x10000)
    mu.mem_write(AT, code)
    mu.mem_write(MARK, bytes([mark]))
    mu.mem_write(opened_at, b"\x34\x12")
    mu.reg_write(r.UC_X86_REG_BP, STACK)
    mu.reg_write(r.UC_X86_REG_SP, STACK - 2)
    mu.mem_write(STACK, struct.pack("<HHHH", 0, 0, 0, message))
    went = []

    def step(mu, at, size, _):
        if not AT <= at < AT + len(code):
            went.append(at - AT)
            mu.emu_stop()
        elif bytes(mu.mem_read(at, 1)) == b"\xcb":          # (the handler's own end: LEAVE, RETF)
            assert mu.reg_read(r.UC_X86_REG_SP) == STACK + 2
            went.append(mu.reg_read(r.UC_X86_REG_AX))
            mu.emu_stop()

    mu.hook_add(UC_HOOK_CODE, step)
    mu.emu_start(AT, 0, count=40)
    return ways.get(went[0], went[0]), mu.mem_read(MARK, 1)[0], struct.unpack("<H", mu.mem_read(opened_at, 2))[0]


@unittest.skipUnless(Uc, "needs unicorn")
class CreationDoneTests(unittest.TestCase):
    def test_a_click_and_a_key_are_refused_only_while_done_runs(self):
        for module, opened_at, size, ways in GAMES:
            patches = {p.name: p for p in module.PATCHES}
            code, begun = patches["cr_done_clicks"].replacement, patches["cr_done_begun"].replacement
            self.assertEqual(begun, b"\xc6\x06" + struct.pack("<HB", MARK, 0xFE))
            for mark in (0xFF, 0xFE):
                with self.subTest(game=module.__name__, mark=mark):
                    run = lambda message: handled(code, message, mark, opened_at, ways)  # noqa: E731
                    self.assertEqual(run(OPEN), (0xFFFF, 0xFF, 0 if size == 2 else 0x1200))
                    self.assertEqual(run(CLICK), (BUTTONS if mark == 0xFF else REFUSED, mark, 0x1234))
                    self.assertEqual(run(KEY), (KEYS if mark == 0xFF else REFUSED, mark, 0x1234))
                    self.assertEqual(run(3)[1:], (mark, 0x1234))
                    self.assertNotIn(run(3)[0], (BUTTONS, KEYS))


if __name__ == "__main__":
    unittest.main()
