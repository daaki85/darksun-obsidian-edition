"""LINE_KITS in both helpers: what the kits and a fight under way add to a DAM line (the inventory's, View
Character's) is what the attack routine gives (kits.py): the Arena Champion's +1 with a shield and Wild Fighting's
+3 and extra attack were left out of the lines (the playtest of 27 December 2026)."""
import os
import shutil
import struct
import unittest

import test_restrict

try:
    from unicorn import UC_ARCH_X86, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

from dsloader import kitpages, kits

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TSR, DS, SS, CREATURES, SHEETS, TYPES = 0x1000, 0x5000, 0x6000, 0x7000, 0x7800, 0x8000
MEMBER, SHEET, MELEE, MISSILE, BACK = 2, 5, 7, 8, 0xFFF0
GLADIATOR, FIGHTER = ((10,), 1), ((9,), 1)  # (the game's class numbers, the race)
ELF_CLERIC_FIGHTER, HALF_ELF_DRUID_FIGHTER, MUL_DRUID_FIGHTER = ((1, 9), 3), ((5, 9), 4), ((5, 9), 7)


class Game:
    """One game's records, as its helper reads them."""
    def __init__(self, asm, creatures, sheets, types, creature, sheet, type_, melee):
        self.asm, self.creatures, self.sheets, self.types = asm, creatures, sheets, types
        self.creature, self.sheet, self.type, self.melee = creature, sheet, type_, melee


SL = Game("dsclog.asm", 0x1665, 0x1661, 0x1669, 0x3A, 0x47, 0x14, 0x0A)
WAKE = Game("dsclog2.asm", 0x19C9, 0x19C5, 0x19CD, 0x31, 0x48, 0x0F, 6)


def sl_sheet(who, kit_byte):
    """Shattered Lands' sheet of WHO (classes, race) at 5th level with a kit byte."""
    classes, race = who
    sheet = bytearray(test_restrict.sheet(*classes, race=race))
    sheet[0x24:0x24 + len(classes)] = bytes((5,) * len(classes))
    sheet[kitpages.KIT_BYTE] = kit_byte
    return bytes(sheet)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class LineKitsTests(unittest.TestCase):
    def line(self, g, who, kid, type_, shield=False, wild=0, dance=0):
        """(damage, halves) LINE_KITS adds for WHO with kit KID and an item type."""
        from test_dsclog_drawing import build
        from test_ravkits import wotr_sheet
        exe, sym = build(os.path.join(DOS, g.asm))
        image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, bytes(image))
        mu.mem_write(TSR * 16 + BACK, b"\xf4")
        put = lambda name, data: mu.mem_write(TSR * 16 + sym[name], data)
        if "TAIL_PARAS" in sym:  # (Shattered Lands' MULTI_FIND is in the tail)
            put("tail_seg", struct.pack("<H", TSR + sym["TAIL_PARAS"]))
        put("rules_hi", struct.pack("<H", 1))
        put("kit_wild", bytes((wild << (MEMBER + 4),)))
        put("kit_dance", bytes((0, 0, dance & 0xFF, 0)))
        put("p_flags", bytes((4 if shield else 0,)))
        put("prot_scan" if g is SL else "prot_here", b"\xf8\xc3")  # (what is worn: P_FLAGS as put)
        for at, seg in ((g.creatures, CREATURES), (g.sheets, SHEETS), (g.types, TYPES)):
            mu.mem_write(DS * 16 + at, struct.pack("<HH", 0, seg))
        mu.mem_write(CREATURES * 16 + MEMBER * g.creature + 4, struct.pack("<H", SHEET))
        kit = 0 if kid is None else next(b for b in range(1, 4) if kid in kitpages.kit_ids(sl_sheet(who, b)))
        sheet = sl_sheet(who, kit) if g is SL else wotr_sheet(who[0], (5,) * len(who[0]), who[1], kit)
        mu.mem_write(SHEETS * 16 + SHEET * g.sheet, bytes(sheet))
        mu.mem_write(TYPES * 16 + MELEE * g.type + g.melee, b"\x01")
        mu.mem_write(TYPES * 16 + MISSILE * g.type + g.melee, b"\x02")
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", BACK))
        kept = dict(ebx=0x1111, ecx=0x2222, esi=type_, edi=0x4444, ebp=0x5555, es=0x6666)
        for name, value in dict(kept, cs=TSR, ds=DS, ss=SS, esp=0x7FC, eax=MEMBER, edx=0x7777, eflags=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + sym["line_kits"], TSR * 16 + BACK, count=20000)
        got = {name: mu.reg_read(getattr(r, "UC_X86_REG_" + name.upper())) for name in (*kept, "esp", "eip")}
        self.assertEqual(got, dict(kept, esp=0x7FE, eip=BACK))
        value = mu.reg_read(r.UC_X86_REG_AX)
        return value - 0x10000 if value & 0x8000 else value, mu.reg_read(r.UC_X86_REG_DX)

    def test_lines_have_the_attacks_kits(self):
        for g in (SL, WAKE):
            for name, who, kid, extra, melee, missile in (
                    ("a champion with a shield", GLADIATOR, kits.CHAMPION, dict(shield=True), (1, 0), (0, 0)),
                    ("a champion with none", GLADIATOR, kits.CHAMPION, {}, (0, 0), (0, 0)),
                    ("a dancer dancing", ELF_CLERIC_FIGHTER, kits.BATTLE_DANCER, dict(dance=1), (1, 0), (1, 0)),
                    ("a dancer out of step", ELF_CLERIC_FIGHTER, kits.BATTLE_DANCER, dict(dance=-1), (-1, 0), (-1, 0)),
                    ("an avenger", HALF_ELF_DRUID_FIGHTER, kits.AVENGER, {}, (1, 0), (1, 0)),
                    ("one fighting wild", MUL_DRUID_FIGHTER, kits.WILD_FURY, dict(wild=1), (3, 2), (3, 0)),
                    ("no kit", FIGHTER, None, dict(shield=True), (0, 0), (0, 0))):
                with self.subTest(game=g.asm, who=name):
                    self.assertEqual(self.line(g, who, kid, MELEE, **extra), melee)
                    self.assertEqual(self.line(g, who, kid, MISSILE, **extra), missile)


if __name__ == "__main__":
    unittest.main()
