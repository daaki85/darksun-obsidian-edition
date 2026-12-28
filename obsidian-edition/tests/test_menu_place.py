"""Where a member's END MOVE menu opens: beside the figure, and never past the screen's left edge (both games' "menu_left").

The game's routine is in the patch whole, before and after, so it runs here without the game's files."""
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

MENU = 146
STACK, BACK = 0x8000, 0x4000


def place(code, x, figure, menu=MENU, start=0):
    """The left edge the routine CODE gives a menu for a figure at X (the top, from START 21h)."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x10000)
    mu.mem_write(0x100, code)
    mu.mem_write(STACK, struct.pack("<HHhHH", BACK, 0, x, figure, menu))    # (a far call's way back, its arguments)
    mu.reg_write(r.UC_X86_REG_SP, STACK)
    mu.reg_write(r.UC_X86_REG_BP, 0x1234)
    mu.emu_start(0x100 + start, BACK, count=100)
    assert mu.reg_read(r.UC_X86_REG_SP) == STACK + 4 and mu.reg_read(r.UC_X86_REG_BP) == 0x1234
    return struct.unpack("<h", struct.pack("<H", mu.reg_read(r.UC_X86_REG_AX)))[0]


@unittest.skipUnless(Uc, "needs unicorn")
class MenuPlaceTests(unittest.TestCase):
    def test_the_menu_is_whole_on_the_screen_and_else_where_the_game_put_it(self):
        for module in (gamepatch, ravager):
            patch = next(p for p in module.PATCHES if p.name == "menu_left")
            cut = 0
            for x in range(-900, 900, 2):
                for figure in (16, 32, 48, 64):
                    was, now = place(patch.original, x, figure), place(patch.replacement, x, figure)
                    self.assertEqual(now, min(max(was, 0), 320 - MENU), (module.__name__, x, figure))
                    cut += 0 <= x < 320 and was < 0
            self.assertTrue(cut)                # (the game's own was past the edge at some of them)

    def test_the_menus_top_is_the_games(self):
        """The top's routine, 21h bytes on, is worked out in fewer bytes: beside the figure's middle, on the screen, as the game's."""
        for module in (gamepatch, ravager):
            patch = next(p for p in module.PATCHES if p.name == "menu_left")
            for y in range(-400, 600, 3):
                for figure in (15, 16, 33, 48):
                    for menu in (67, 68):
                        was = 0 if y + figure // 2 < menu // 2 else \
                            199 - menu if y + figure // 2 + menu // 2 >= 199 else y + figure // 2 - menu // 2
                        self.assertEqual(place(patch.replacement, y, figure, menu, 0x21), was, (module.__name__, y, figure, menu))


if __name__ == "__main__":
    unittest.main()
