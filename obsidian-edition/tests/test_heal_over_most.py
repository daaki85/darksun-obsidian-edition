"""Healing someone who is above their maximum heals nothing (ravager "heal_over_most", both games' "lend_over_most"):
the games' own code and the Loader's, run on made-up creatures."""
import os
import struct
import sys
import unittest

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import gamepatch, ravager

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
CODE, DS, SS, CREATURES, SHEETS = 0x2000, 0x4000, 0x7000, 0x8000, 0x9000  # segments
KINDS = 0x388  # the sequel's overlays name the segment of the table of combatants so
BP, STOP = 0x700, 0xFFF0


@unittest.skipIf(Uc is None or not (SL and WOTR), "needs unicorn and both games' files")
class HealOverMostTests(unittest.TestCase):
    def machine(self, folder, patches, names, base, patched):
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            f.seek(base)
            code = bytearray(f.read(0x1000))
        for patch in patches:
            if patched and patch.name in names:
                at = patch.offset - base
                self.assertEqual(bytes(code[at:at + len(patch.original)]), patch.original)
                code[at:at + len(patch.replacement)] = patch.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16, bytes(code))
        for register, value in ((r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_CS, CODE),
                                (r.UC_X86_REG_SP, 0x600), (r.UC_X86_REG_BP, BP)):
            mu.reg_write(register, value)
        return mu

    def heal(self, patched, now, most, amount):
        """The sequel's healing routine: combatant 3 (creature 2, sheet 1) at NOW of MOST healed by AMOUNT."""
        mu = self.machine(WOTR, ravager.PATCHES, ("heal_over_most",), 0x86105, patched)
        mu.mem_write(DS * 16 + 0x19C9, struct.pack("<HH", 0, CREATURES))
        mu.mem_write(DS * 16 + 0x19C5, struct.pack("<HH", 0, SHEETS))
        mu.mem_write(KINDS * 16 + 0xC33 + 3 * 3, struct.pack("<BH", 2, 2))
        mu.mem_write(CREATURES * 16 + 2 * 0x31, struct.pack("<hHH", now, 0, 1))
        mu.mem_write(CREATURES * 16 + 2 * 0x31 + 0x14, b"\x01")
        sheet = ravager.SHEET_SIZE if patched else ravager.GAME_SHEET_SIZE  # (the Loader's sheets are longer)
        mu.mem_write(SHEETS * 16 + sheet + 8, struct.pack("<h", most))
        mu.mem_write(SS * 16 + 0x600, struct.pack("<HHHH", STOP, CODE, 3, amount))
        mu.emu_start(CODE * 16, CODE * 16 + STOP, count=2000)
        return struct.unpack("<h", mu.mem_read(CREATURES * 16 + 2 * 0x31, 2))[0]

    def lend(self, game, patched, giver, now, most):
        """What Lend Health's code asks to be healed: None when it does nothing."""
        folder, patches, start, asks, gives_up, places = {
            "Shattered Lands": (SL, gamepatch.PATCHES, 0x795A6, 0x795E4, 0x79830, (0x10, 0xC, 8)),
            "Wake of the Ravager": (WOTR, ravager.PATCHES, 0x664D4, 0x66512, 0x66A32, (0xE, 0xA, 6))}[game]
        mu = self.machine(folder, patches, ("lend_over_most", "lend_nothing"), start, patched)
        for i, (place, value) in enumerate(zip(places, (giver, now, most))):
            at = 0x100 * i
            mu.mem_write(SS * 16 + BP - place, struct.pack("<HH", at, CREATURES))
            mu.mem_write(CREATURES * 16 + at + (8 if i == 2 else 0), struct.pack("<h", value))
        ends = {asks - start: True, gives_up - start: False}
        for _ in range(60):
            at = mu.reg_read(r.UC_X86_REG_IP)
            if at in ends:
                return struct.unpack("<h", mu.mem_read(SS * 16 + BP - 2, 2))[0] if ends[at] else None
            mu.emu_start(CODE * 16 + at, 0, count=1)
        self.fail("never ended")

    def test_a_cure_adds_nothing_past_the_maximum(self):
        for now, most, amount, after in ((10, 40, 8, 18), (36, 40, 8, 40), (40, 40, 8, 40), (52, 40, 8, 52)):
            with self.subTest(now=now, most=most):
                self.assertEqual(self.heal(True, now, most, amount), after)
                self.assertEqual(self.heal(False, now, most, amount), after if now <= most else now + amount)

    def test_lending_health(self):
        for game in ("Shattered Lands", "Wake of the Ravager"):
            for giver, now, most, asked in ((30, 20, 40, 20), (15, 20, 40, 10), (30, 40, 40, None),
                                            (30, 52, 40, None), (4, 20, 40, None)):
                with self.subTest(game, giver=giver, now=now):
                    self.assertEqual(self.lend(game, True, giver, now, most), asked)
        self.assertEqual(self.lend("Shattered Lands", False, 30, 52, 40), -12)  # the giver gained 12
        self.assertEqual(self.lend("Wake of the Ravager", False, 30, 52, 40), 25)  # and here lost 25


if __name__ == "__main__":
    unittest.main()
