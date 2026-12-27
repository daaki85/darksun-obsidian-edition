"""The map's pointer as the inventory shuts: a thing held on it stays there (both games' "held_pointer"), and its mode
is kept as a window opens (both games' "pointer_kept"). The game's own
routine is in the patches but for its far call, so it runs here without the game's files."""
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

CODE, STACK, BACK, DRAW = 0x200, 0x8000, 0x4000, 0x5000
GAMES = {gamepatch: (0x4C25, 0x11B8, 0x17A0), ravager: (0x4596, 0x1440, 0x1A34)}   # the mode before, the mode, the thing held
NOTHING, HELD = 0xFFFF, 3


def shut(module, before, held, which="replacement"):
    """(the mode kept, the mode drawn or None) as the routine runs with the mode BEFORE the inventory and HELD on the pointer."""
    was, mode, thing = GAMES[module]
    start, end = (getattr(next(p for p in module.PATCHES if p.name == name), which) for name in ("held_pointer", "held_pointer_end"))
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x10000)
    mu.mem_write(CODE, start + b"\x9a" + struct.pack("<HH", DRAW, 0) + end)
    mu.mem_write(DRAW, b"\xcb")
    for at, value in ((was, before), (mode, 0), (thing, held), (STACK, BACK)):
        mu.mem_write(at, struct.pack("<H", value))
    mu.reg_write(r.UC_X86_REG_SP, STACK)
    mu.reg_write(r.UC_X86_REG_BP, 0x1234)
    drawn = []
    mu.hook_add(4, lambda m, at, size, _: drawn.append(struct.unpack("<H", m.mem_read(m.reg_read(r.UC_X86_REG_SP) + 4, 2))[0])
                if at == DRAW else None)
    mu.emu_start(CODE, BACK, count=100)
    assert mu.reg_read(r.UC_X86_REG_SP) == STACK + 4 and mu.reg_read(r.UC_X86_REG_BP) == 0x1234
    return struct.unpack("<H", mu.mem_read(mode, 2))[0], drawn[0] if drawn else None


def put_away(module, mode, times, which="replacement"):
    """(the mode to come back to, the mode) once the map's pointer was put away TIMES times for a window, from MODE."""
    was, at, _ = GAMES[module]
    code = getattr(next(p for p in module.PATCHES if p.name == "pointer_kept"), which)
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x10000)
    mu.mem_write(CODE, code)
    mu.mem_write(at, struct.pack("<H", mode))
    for _ in range(times):
        mu.reg_write(r.UC_X86_REG_DX, 0)
        mu.emu_start(CODE, CODE + len(code), count=100)
    return tuple(struct.unpack("<H", mu.mem_read(place, 2))[0] for place in (was, at))


@unittest.skipUnless(Uc, "needs unicorn")
class HeldPointerTests(unittest.TestCase):
    def test_a_held_thing_is_the_pointer_and_else_the_one_before_comes_back(self):
        for module in GAMES:
            for before in (1, 2, 3, 4):
                self.assertEqual(shut(module, before, NOTHING), (before, before))
                self.assertEqual(shut(module, before, 0), (HELD, HELD))
                self.assertEqual(shut(module, before, NOTHING, "original"), (before, before))
                self.assertEqual(shut(module, before, 37, "original"), (before, before))     # (the game's: the thing forgotten)

    def test_the_mode_is_kept_though_a_window_puts_the_pointer_away_twice(self):
        for module in GAMES:
            for mode in (1, 2, 3, 4):
                for times in (1, 2, 3):
                    self.assertEqual(put_away(module, mode, times), (mode, 0))
                self.assertEqual(put_away(module, mode, 1, "original"), (mode, 0))
                self.assertEqual(put_away(module, mode, 2, "original"), (0, 0))     # (the game's: the mode lost)


if __name__ == "__main__":
    unittest.main()
