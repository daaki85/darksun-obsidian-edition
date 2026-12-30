"""A human's old class rests in the games' own level routine (oldclass.py), and Computer Control stays as the player set it
when an effect ends (computercontrol.py): the patched routines run on bytes of the patches alone, with the real programs
when they are here (DSUN_SL, DSUN_WOTR)."""
import os
import struct
import unittest

from dsloader import computercontrol, game, gamepatch, oldclass, ravager

try:
    from unicorn import UC_ARCH_X86, UC_MODE_16, Uc
    from unicorn import x86_const as X
except ImportError:
    Uc = None

SETUPS = (("DSUN_SL", False), ("DSUN_WOTR", True))
CODE, DATA, STACK, END = 0x20000, 0x40000, 0x60000, 0x500


class Machine:
    """One game's program, its overlay code at the file's own places, the selectors it loads made one segment."""

    def __init__(self, path, wake):
        self.wake = wake
        with open(os.path.join(path, "DSUN.EXE"), "rb") as f:
            self.exe = bytearray(f.read())
        for p in oldclass.patches(wake) + computercontrol.patches(wake):
            assert self.exe[p.offset:p.offset + len(p.original)] == p.original, p.name
            self.exe[p.offset:p.offset + len(p.replacement)] = p.replacement

    def run(self, start, base, size, stop, regs, memory, frame=()):
        uc = Uc(UC_ARCH_X86, UC_MODE_16)
        uc.mem_map(0, 0x100000)
        uc.mem_write(CODE, bytes(self.exe[base:base + size]))
        for at, data in memory:
            uc.mem_write(at, data)
        uc.mem_write(STACK + 0x800, b"".join(struct.pack("<H", w & 0xFFFF) for w in frame))
        for r, v in dict(CS=CODE >> 4, DS=DATA >> 4, ES=0, SS=STACK >> 4, SP=0x800, **regs).items():
            uc.reg_write(getattr(X, "UC_X86_REG_" + r), v)
        uc.emu_start(CODE + start - base, stop if stop < CODE else CODE + stop - base, count=2000)
        return uc

    def level(self, race, classes, levels, cls):
        """The level routine's answer for party member 0."""
        start = oldclass.START[self.wake]
        sheets, creatures, number, at = (0x19C5, 0x19C9, 0x0C34, (0x12, 0x1B, 0x1E)) if self.wake else \
            (0x1661, 0x1665, 0x0C37, (0x18, 0x21, 0x24))
        sheet = bytearray(0x50)
        sheet[at[0]] = race
        sheet[at[1]:at[1] + 3], sheet[at[2]:at[2] + 3] = bytes(classes), bytes(levels)
        selector = struct.unpack_from("<H", self.exe, start + 0x12)[0]
        uc = self.run(start, start, 0x82, END, {}, [
            (DATA + sheets, struct.pack("<HH", 0x3000, DATA >> 4)), (DATA + creatures, struct.pack("<HH", 0x2000, DATA >> 4)),
            (DATA + 0x3000, bytes(sheet)), (DATA + 0x2000, bytes(0x40)), (selector * 16 + number, bytes(2))],
            (END, 0, 0, cls))
        self.kept = uc.reg_read(X.UC_X86_REG_SP) == 0x804
        return uc.reg_read(X.UC_X86_REG_AX) & 0xFFFF

    def _creature(self, flags):
        at, size, number, table, selector = (0x18, 0x31, 0x0C34, 0x19C9, 0x388) if self.wake else \
            (0x21, 0x3A, 0x0C37, 0x1665, 0x360)
        rec = bytearray(size)
        rec[at] = flags
        return DATA + 0x2000 + at, [(DATA + table, struct.pack("<HH", 0x2000, DATA >> 4)), (DATA + 0x2000, bytes(rec)),
                                    (selector * 16 + number, bytes(2))]

    def begins(self, flags):
        at, memory = self._creature(flags)
        start, stop = (0x826B1, 0x826CE) if self.wake else (0x78664, 0x78681)
        base = 0x82000 if self.wake else 0x78000
        return self.run(start, base, 0x1000, stop, {"SI": 0, "BP": 0x900}, memory).mem_read(at, 1)[0]

    def ends(self, flags, effect, there, fight=True):
        """An effect's end: EFFECT, those there with it (itself too), from the test of the effects on."""
        at, memory = self._creature(flags)
        bits = bytearray(16)
        for e in set(there) | {effect}:
            bits[e // 8] |= 1 << e % 8
        start, stop, base, frame = (0x82A6E, 0x82B26, 0x82000, 0x14) if self.wake else (0x788C3, 0x78960, 0x78000, 0x0A)
        memory += [(STACK + 0x900 - frame, bytes(bits)), (STACK + 0x908, struct.pack("<H", effect)),
                   (0x2E0 * 16 + 0x19, struct.pack("<H", fight))]
        return self.run(start, base, 0x1000, stop, {"SI": 0, "BP": 0x900}, memory).mem_read(at, 1)[0]


@unittest.skipUnless(Uc, "unicorn isn't installed")
class OldClassAndControlTests(unittest.TestCase):
    def machines(self):
        found = [(Machine(os.environ[v], wake), wake) for v, wake in SETUPS if os.environ.get(v)]
        if not found:
            self.skipTest("needs DSUN_SL or DSUN_WOTR")
        return found

    def test_old_class_rests(self):
        for m, wake in self.machines():
            with self.subTest(wake=wake):
                for race, classes, levels, cls, want in (
                        (1, (2, 17, 0), (3, 9, 0), 17, 0),      # resting
                        (1, (2, 17, 0), (9, 9, 0), 17, 0),      # as high is not higher
                        (1, (2, 17, 0), (10, 9, 0), 17, 9),     # back
                        (1, (2, 17, 0), (3, 9, 0), 2, 3),       # the new class
                        (3, (11, 12, 17), (6, 6, 7), 17, 7),    # no human: all of its classes
                        (3, (11, 12, 17), (6, 6, 7), 12, 6),
                        (1, (9, 5, 17), (6, 5, 8), 5, 5),       # changed twice: one back, one resting
                        (1, (9, 5, 17), (6, 5, 8), 17, 0),
                        (1, (9, 12, 0), (3, 9, 0), 12, 1),      # a resting psionicist: as anyone without the class
                        (1, (9, 12, 0), (10, 9, 0), 12, 9),
                        (1, (9, 0, 0), (3, 0, 0), 12, 1),
                        (1, (9, 0, 0), (3, 0, 0), 17, 0)):
                    self.assertEqual(m.level(race, classes, levels, cls), want, (race, classes, levels, cls))
                    self.assertTrue(m.kept)

    def test_control_kept(self):
        for m, wake in self.machines():
            fear, berserk, other = (35, 7, 38) if wake else (17, 3, 38)
            with self.subTest(wake=wake):
                self.assertEqual(m.ends(0x20, other, []), 0x20)       # another kind of effect changes nothing
                self.assertEqual(m.ends(0x00, other, []), 0x00)
                for before in (0x00, 0x20):
                    held = m.begins(before)
                    self.assertEqual(held & 0x60, 0x60)
                    self.assertEqual(m.begins(held), held)            # a second one keeps the first's
                    self.assertEqual(m.ends(held, other, [fear]) & 0x60, 0x60)
                    self.assertEqual(m.ends(held, fear, [berserk]) & 0x60, 0x60)
                    self.assertEqual(m.ends(held, fear, []), before)  # back as the player had it
                    self.assertEqual(m.ends(held, berserk, []), before)

    def test_codes_past_31(self):
        """SL: effects 35, 42, 43 and 49 (3, 10, 11 and 17 + 32) are not the four."""
        for m, wake in self.machines():
            if not wake:
                for effect in (35, 42, 43, 49):
                    self.assertEqual(m.ends(0x70, effect, [effect - 32]), 0x70)


class PatchTests(unittest.TestCase):
    def test_in_both_games(self):
        for wake, module in ((False, gamepatch), (True, ravager)):
            names = {p.name for p in module.PATCHES}
            for p in oldclass.patches(wake) + computercontrol.patches(wake):
                self.assertIn(p.name, names)
                self.assertEqual(len(p.original), len(p.replacement), p.name)

    def test_level(self):
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_RACE] = game.HUMAN
        sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 2] = b"\x02\x11"
        for levels, want in ((b"\x03\x09", 0), (b"\x0a\x09", 9)):
            sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 2] = levels
            self.assertEqual(oldclass.level(bytes(sheet), game.THIEF), want)


if __name__ == "__main__":
    unittest.main()
