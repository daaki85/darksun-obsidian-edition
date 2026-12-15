"""Dwarves' and halflings' saves as Dark Sun's rules have them (Tables 9 and 11: a bonus by CON against
rods, staves and wands, wizard spells and poison), in place of the games' bonus by class group (found by
the Preserver Engine's team, their DwarfSaveBonusByGroup): DSCLOG2's RACE_SAVE, RACE_POISON and CON_SAVE
run in an emulated CPU (DSCLOG's are test_dsclog's test_dwarves_poison_saves), and the dice log's model
of them (game.race_bonus, race_save_counts). Needs nasm and unicorn for the helper's, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

ASM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog2.asm")
TSR, GAME_DS, SS, SHEET_SEG, CREATURE_SEG = 0x1000, 0x5000, 0x4000, 0x7000, 0x8000
BP, BACK = 0x600, 0xFF00
HUMAN, DWARF, HALFLING = 1, 2, 6


class ModelTests(unittest.TestCase):
    def test_tables(self):
        """Tables 9 and 11: 1 at CON 4-6, 2 at 7-10, 3 at 11-14, 4 at 15-18, 5 at 19-21, a dwarf's 6 from
        22 (25 too), a halfling's 5 from 19; another race none."""
        cons = (3, 4, 6, 7, 10, 11, 14, 15, 18, 19, 21, 22, 24, 25)
        self.assertEqual([game.race_bonus(DWARF, c) for c in cons], [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6])
        self.assertEqual([game.race_bonus(HALFLING, c) for c in cons], [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 5, 5])
        self.assertEqual(game.race_bonus(HUMAN, 18), 0)

    def test_which_saves(self):
        """Rod, staff and wand whatever the spell; a poison (its kinds' bit 0); a wizard spell; the sequel's
        poison check (no spell) on its paralysis/poison/death save; not a priest's spell, paralysis or
        death, nor breath."""
        counts = game.race_save_counts
        self.assertTrue(counts(2, -1, 0, False))
        self.assertTrue(counts(1, 57, 1, False))
        self.assertTrue(counts(5, 10, 0, True))
        self.assertTrue(counts(1, None, 0, False))
        self.assertTrue(counts(2, None, 0, False))
        self.assertFalse(counts(5, 120, 0, False))
        self.assertFalse(counts(1, 120, 0, False))
        self.assertFalse(counts(4, None, 0, False))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class SequelSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def run_site(self, site, rules_hi, words, regs, outs):
        """SITE as the game's INT reaches it, its IRET to BACK (a HLT at BACK + each way out); WORDS
        {offset from BP: (format, values)}. The way out (from BACK) and the registers."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        for out in outs:
            mu.mem_write(TSR * 16 + BACK + out, b"\xf4")
        mu.mem_write(TSR * 16 + self.sym["rules_hi"], struct.pack("<H", rules_hi))
        mu.mem_write(GAME_DS * 16 + 0x880, bytes(range(26)))  # (CON's adjustment: the CON itself, to tell)
        for at, (fmt, values) in words.items():
            mu.mem_write(SS * 16 + BP + at, struct.pack(fmt, *values))
        mu.mem_write(SS * 16 + 0x7F0, struct.pack("<HHH", BACK, TSR, 0x2))
        values = dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7F0, ebp=BP, eflags=0x2, es=0x4444, eax=0x1234)
        values.update(regs)
        for name, value in values.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + self.sym[site], 0, count=2000)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_ES,
                                                     r.UC_X86_REG_AX)], [0x7F6, BP, 0x4444, 0x1234])
        self.mu = mu
        return mu.reg_read(r.UC_X86_REG_IP) - BACK - 1

    def con_after(self, con):
        """CON_SAVE right after (same machine): CON's adjustment as the game gets it."""
        mu = self.mu
        mu.mem_write(TSR * 16 + BACK, b"\xf4")
        mu.mem_write(SS * 16 + 0x7F0, struct.pack("<HHH", BACK, TSR, 0x2))
        for name, value in dict(esp=0x7F0, eax=con, cs=TSR).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["con_save"], 0, count=200)
        return mu.reg_read(r.UC_X86_REG_AL)

    def save(self, rules_hi, kind, spell, kinds, race, con):
        """RACE_SAVE (83A56h): (the bonus added to DI, the way out, CON's adjustment; None past the getter)."""
        ppd, rest = 0x83A80 - 0x83A59, 0x83A89 - 0x83A59
        words = {0x12: ("<Hh", (kind, spell)), -4: ("<H", (kinds,)), -0x0E: ("<HH", (0x100, SHEET_SEG)),
                 -0x0A: ("<HH", (0x200, CREATURE_SEG))}
        sheet = bytearray(0x48)
        sheet[0x12] = race
        out = self.run_site_with(words, sheet, con, "race_save", rules_hi, dict(edi=100), (ppd, rest))
        bonus = self.mu.reg_read(r.UC_X86_REG_DI) - 100
        return bonus, out, self.con_after(con) if out == ppd else None

    def poison(self, rules_hi, kind, race, con):
        """RACE_POISON (8E067h, the poison check: [BP+0Ch] the save, [BP-8] the sheet, [BP-4] the creature)."""
        ppd, rest = 0x8E091 - 0x8E06A, 0x8E09A - 0x8E06A
        words = {0x0C: ("<H", (kind,)), -8: ("<HH", (0x100, SHEET_SEG)), -4: ("<HH", (0x200, CREATURE_SEG))}
        sheet = bytearray(0x48)
        sheet[0x12] = race
        out = self.run_site_with(words, sheet, con, "race_poison", rules_hi, dict(esi=100), (ppd, rest))
        bonus = self.mu.reg_read(r.UC_X86_REG_SI) - 100
        return bonus, out, self.con_after(con) if out == ppd else None

    def run_site_with(self, words, sheet, con, site, rules_hi, regs, outs):
        """run_site with the sheet (SHEET_SEG:100h) and the creature (CREATURE_SEG:200h, CON at +1Bh)
        written as WORDS entries of their own."""
        words = dict(words)
        words[(SHEET_SEG * 16 + 0x100) - (SS * 16 + BP)] = ("<" + "B" * len(sheet), tuple(sheet))
        creature = bytearray(0x40)
        creature[0x1B] = con
        words[(CREATURE_SEG * 16 + 0x200) - (SS * 16 + BP)] = ("<" + "B" * len(creature), tuple(creature))
        return self.run_site(site, rules_hi, words, regs, outs)

    def test_patches(self):
        """The two sites where the sequel adds the racial bonus, its CON getter's two callers."""
        patches = {p.name: p for p in ravager.PATCHES}
        self.assertEqual((patches["race_save"].offset, patches["race_save"].replacement[2]), (0x83A56, 177))
        self.assertEqual((patches["race_poison"].offset, patches["race_poison"].replacement[2]), (0x8E067, 178))

    def test_race_save(self):
        on = 1024
        ppd, rest = 0x83A80 - 0x83A59, 0x83A89 - 0x83A59
        self.assertEqual(self.save(on, 2, -1, 0, DWARF, 17), (4, rest, None))
        self.assertEqual(self.save(on, 1, 30, 1, DWARF, 17), (4, ppd, 0))  # (a poison: no CON adjustment)
        self.assertEqual(self.save(on, 5, 0x72, 0, HALFLING, 22), (5, rest, None))  # (the last wizard spell)
        self.assertEqual(self.save(on, 5, 320, 0, DWARF, 22), (6, rest, None))  # (a new wizard spell)
        self.assertEqual(self.save(on, 5, 326, 0, DWARF, 22), (0, rest, None))  # (a new priest spell)
        self.assertEqual(self.save(on, 5, 0x73, 0, DWARF, 22), (0, rest, None))  # (the first priest spell)
        self.assertEqual(self.save(on, 1, 0x80, 0, DWARF, 17), (0, ppd, 17))  # (paralysis: CON's adjustment)
        self.assertEqual(self.save(on, 2, -1, 0, HUMAN, 17), (0, rest, None))
        self.assertEqual(self.save(0, 1, -1, 0, DWARF, 17), (4, ppd, 17))  # (the game's, the rule off)
        self.assertEqual(self.save(0, 2, -1, 0, DWARF, 17), (0, rest, None))

    def test_race_poison(self):
        on = 1024
        ppd, rest = 0x8E091 - 0x8E06A, 0x8E09A - 0x8E06A
        self.assertEqual(self.poison(on, 1, DWARF, 17), (4, ppd, 0))
        self.assertEqual(self.poison(on, 2, HALFLING, 25), (5, rest, None))
        self.assertEqual(self.poison(on, 4, DWARF, 17), (0, rest, None))
        self.assertEqual(self.poison(on, 1, HUMAN, 17), (0, ppd, 17))
        self.assertEqual(self.poison(0, 1, HALFLING, 18), (5, ppd, 18))
        self.assertEqual(self.poison(0, 2, HALFLING, 18), (0, rest, None))


if __name__ == "__main__":
    unittest.main()
