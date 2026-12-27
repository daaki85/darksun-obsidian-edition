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

STACK, BACK, DRAW = 0x8000, 0x4000, 0x5000
GAMES = {gamepatch: (0x4C25, 0x11B8, 0x17A0), ravager: (0x4596, 0x1440, 0x1A34)}   # the mode before, the mode, the thing held
NOTHING, HELD = 0xFFFF, 3


def place(module, offset):
    """Where the file's OFFSET is in the emulated segment."""
    return offset - {gamepatch: 0x1B000, ravager: 0x1E000}[module] + 0x9000


def machine(module, which, **words):
    """The two routines (WHICH: "original" or "replacement") and what they call, with the game's words set."""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x10000)
    for name in ("held_pointer", "held_pointer_end", "pointer_kept", "dead_lead"):
        patch = next(p for p in module.PATCHES if p.name == name)
        mu.mem_write(place(module, patch.offset), getattr(patch, which))
        if name == "held_pointer":
            mu.mem_write(place(module, patch.offset) + len(patch.original), b"\x9a" + struct.pack("<HH", DRAW, 0))
    mu.mem_write(DRAW, b"\xcb")
    for name, value in words.items():
        mu.mem_write(GAMES[module][("kept", "mode", "held").index(name)], struct.pack("<H", value))
    return mu


def word(mu, at):
    return struct.unpack("<H", mu.mem_read(at, 2))[0]


def patch_at(module, name):
    patch = next(p for p in module.PATCHES if p.name == name)
    return place(module, patch.offset), len(patch.original)


def put_away(module, mode, times, which="replacement", held=NOTHING):
    """(the note of the mode to come back to, the mode) once the map's pointer was put away TIMES times for a window, from MODE."""
    mu = machine(module, which, mode=mode, held=held)
    start, size = patch_at(module, "pointer_kept")
    for _ in range(times):
        mu.reg_write(r.UC_X86_REG_DX, 0)
        mu.reg_write(r.UC_X86_REG_SP, STACK)
        mu.emu_start(start, start + size, count=100)
        assert mu.reg_read(r.UC_X86_REG_SP) == STACK and mu.reg_read(r.UC_X86_REG_DX) == 0
    return word(mu, GAMES[module][0]), word(mu, GAMES[module][1])


def shut(module, note, held, which="replacement"):
    """(the mode kept, the mode drawn or None) as the routine runs with NOTE from before the window and HELD on the pointer."""
    mu = machine(module, which, kept=note, mode=0, held=held)
    mu.mem_write(STACK, struct.pack("<H", BACK))
    mu.reg_write(r.UC_X86_REG_SP, STACK)
    mu.reg_write(r.UC_X86_REG_BP, 0x1234)
    drawn = []
    mu.hook_add(4, lambda m, at, size, _: drawn.append(word(m, m.reg_read(r.UC_X86_REG_SP) + 4)) if at == DRAW else None)
    mu.emu_start(patch_at(module, "held_pointer")[0], BACK, count=100)
    assert mu.reg_read(r.UC_X86_REG_SP) == STACK + 4 and mu.reg_read(r.UC_X86_REG_BP) == 0x1234
    return word(mu, GAMES[module][1]), drawn[0] if drawn else None


@unittest.skipUnless(Uc, "needs unicorn")
class HeldPointerTests(unittest.TestCase):
    def test_a_held_thing_is_the_pointer_and_else_the_one_before_comes_back(self):
        for module in GAMES:
            for before in (1, 2, 3, 4):
                self.assertEqual(shut(module, before, NOTHING), (before, before))
                self.assertEqual(shut(module, before, 0), (HELD, HELD))
                self.assertEqual(shut(module, before, NOTHING, "original"), (before, before))
                self.assertEqual(shut(module, before, 37, "original"), (before, before))     # (the game's: the thing forgotten)

    def test_who_held_a_thing_before_the_window_keeps_the_pointer_they_chose(self):
        """A walk with the arrow and a thing held: NO PATH FROM HERE is a window that opens and shuts by itself."""
        for module in GAMES:
            for mode in (1, 2, 3, 4):
                note, away = put_away(module, mode, 1, held=0)
                self.assertEqual(away, 0)
                self.assertEqual(shut(module, note, 0), (mode, mode))
                self.assertEqual(put_away(module, mode, 3, held=0), (note, 0))
                self.assertEqual(shut(module, note, NOTHING), (mode, mode))  # (put down in the window)
                self.assertEqual(shut(module, put_away(module, mode, 1)[0], 0), (HELD, HELD))  # (taken in it)
            self.assertEqual(put_away(module, 5, 1, held=0), (5, 0))  # (an aim: others compare the note with 5)

    def test_the_mode_is_kept_though_a_window_puts_the_pointer_away_twice(self):
        for module in GAMES:
            for mode in (1, 2, 3, 4):
                for times in (1, 2, 3):
                    self.assertEqual(put_away(module, mode, times), (mode, 0))
                self.assertEqual(put_away(module, mode, 1, "original"), (mode, 0))
                self.assertEqual(put_away(module, mode, 2, "original"), (0, 0))     # (the game's: the mode lost)


if __name__ == "__main__":
    unittest.main()
