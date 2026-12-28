"""Armour keeps a multiclass preserver from its preserver spells alone, its priest spells cast all the same
(Daaki, 2026-12-28): the places of both games that ask "can this character cast" (gamepatch.ARMOUR_CASTS,
ravager.ARMOUR_CASTS), each run in an emulated CPU with every answer the helpers give and a spell of each list.
The answers themselves: test_dsclog.NoCastTests (PROBE_NO_CAST) and CastArmourTests here (CAST_ARMOUR).
Needs unicorn (and nasm for CAST_ARMOUR), else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, gamepatch, ravager, ravspells  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_INTR, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

ASM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog2.asm")
CODE, DS, SS, BP = 0x1000, 0x3000, 0x4000, 0x900
WHO = 2
WIZARD, PRIEST = "wizard", "priest"
SL = {p.name: p for p in gamepatch.ARMOUR_CASTS}
WAKE = {p.name: p for p in ravager.ARMOUR_CASTS}


@unittest.skipIf(Uc is None, "unicorn is not installed")
class PlacesTests(unittest.TestCase):
    def setUp(self):
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.hook_add(UC_HOOK_INTR, self.ns_cmp)

    def ns_cmp(self, mu, number, _):
        """DSCLOG2's NS_CMP at the quick spells' icons: "cmp si,73h", past the site's number."""
        self.assertEqual(number, ravspells.VEC_SITE)
        flags = mu.reg_read(r.UC_X86_REG_EFLAGS) & ~1
        mu.reg_write(r.UC_X86_REG_EFLAGS, flags | (mu.reg_read(r.UC_X86_REG_SI) < 0x73))
        ip = mu.reg_read(r.UC_X86_REG_IP)
        self.assertEqual(mu.mem_read(CODE * 16 + ip, 1)[0], ravspells.NS_CMP)
        mu.reg_write(r.UC_X86_REG_IP, ip + 1)

    def run_place(self, patches, base, start, ends, answer, stack=(), after=b"", **regs):
        """Run the patched bytes from file offset START until one of ENDS; that offset. The stack as it was
        left with STACK's words taken."""
        mu = self.mu
        mu.mem_write(CODE * 16, b"\xF4" * 0x10000)
        for p in patches:
            mu.mem_write(CODE * 16 + p.offset - base, p.replacement + after)
        if 0x89B4D - base in range(0x10000):
            mu.mem_write(CODE * 16 + 0x89B4D - base, b"\xCB")  # (the test itself: retf, AX its answer)
        sp = 0x800 - 2 * len(stack)
        mu.mem_write(SS * 16 + sp, struct.pack(f"<{len(stack)}H", *stack))
        for name, value in dict(cs=CODE, ds=DS, ss=SS, esp=sp, ebp=BP, eflags=2, eax=answer, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        ip = start - base
        for _ in range(20):
            if ip + base in ends and ip + base != start:
                self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x800)
                return ip + base
            mu.emu_start(CODE * 16 + ip, 0, count=1)
            ip = mu.reg_read(r.UC_X86_REG_IP)
        self.fail(f"never came to {ends}: {ip + base:X}")

    def test_shattered_lands_quick_spell(self):
        for answer, spell, casts in ((0, 0, 1), (0, 1, 1), (1, 0, 0), (1, 1, 1), (2, 0, 0), (2, 1, 0)):
            self.mu.mem_write(SS * 16 + BP - 3, bytes((spell,)))
            at = self.run_place([SL["no_cast_quick"]], 0x55000, 0x55BF5, (0x55C08, 0x55BFB), answer, (WHO,))
            self.assertEqual(at == 0x55C08, bool(casts), (answer, spell))

    def test_shattered_lands_quick_priest_icon(self):
        for answer, casts in ((0, 1), (1, 1), (2, 0)):
            at = self.run_place([SL["no_cast_quick_icon"]], 0x55000, 0x5607E, (0x56082, 0x560A2), answer)
            self.assertEqual(at == 0x56082, bool(casts), answer)

    def test_shattered_lands_use_screen(self):
        for answer, shown, casts in ((0, 1, 1), (0, 2, 1), (1, 1, 0), (1, 2, 1), (2, 1, 0), (2, 2, 0)):
            self.mu.mem_write(DS * 16 + 0x4AE8, bytes(shown if n == WHO else 3 - shown for n in range(4)))
            at = self.run_place([SL["no_cast_use"]], 0x87D60, 0x89313, (0x89327, 0x8931F), answer, ebx=WHO)
            self.assertEqual(at == 0x89327, bool(casts), (answer, shown))
            at = self.run_place([SL["no_cast_use_lit"]], 0x87D60, 0x898F2, (0x898FE, 0x89923), answer, ebx=WHO)
            self.assertEqual(at == 0x898FE, bool(casts), (answer, shown))

    def test_not_okay_casts_nothing(self):
        self.assertEqual(SL["no_cast_okay"].replacement, bytes.fromhex("b80200"))

    WAKE_ANSWERS = ((2, WIZARD, 1), (2, PRIEST, 1), (1, WIZARD, 0), (1, PRIEST, 1), (0, WIZARD, 0), (0, PRIEST, 0))

    def test_wake_quick_icons(self):
        for name, start, end in (("cast_quick_icon", 0x59EA8, 0x59EB6), ("cast_quick_icon_2", 0x5A575, 0x5A583)):
            for answer, kind, casts in self.WAKE_ANSWERS:
                for spell in ((0, 0x72) if kind is WIZARD else (0x73, 0xEA)):
                    self.run_place([WAKE[name]], 0x59430, start, (end,), answer, (4, WHO, 0), esi=spell)
                    self.assertEqual(self.mu.reg_read(r.UC_X86_REG_AL), casts, (name, answer, spell))

    def test_wake_quick_spell(self):
        for answer, kind, casts in self.WAKE_ANSWERS:
            self.mu.mem_write(SS * 16 + BP - 2, bytes((kind is PRIEST,)))
            at = self.run_place([WAKE["cast_quick"]], 0x59430, 0x5A179, (0x5A190, 0x5A183), answer, (4, WHO, 0))
            self.assertEqual(at == 0x5A190, bool(casts), (answer, kind))

    def test_wake_use_screen(self):
        for asked, start, yes, no in (("cast_use_asked", 0x973B0, 0x973C0, 0x973B9),
                                      ("cast_use_lit_asked", 0x97A5B, 0x97A68, 0x97A64)):
            for answer, kind, casts in self.WAKE_ANSWERS:
                # (the third argument: the list on show, and the next member's in its high byte)
                shown = 0x0300 | (2 if kind is PRIEST else 1)
                at = self.run_place([WAKE[asked]], 0x95E10, start, (yes, no), answer, (4, WHO, shown),
                                    after=bytes((yes - start - 9,)))  # (the game's own jump's distance)
                self.assertEqual(at == yes, bool(casts), (asked, answer, kind))
        for name in ("cast_use", "cast_use_lit"):  # push word [bx+43E8h] / push bx, where the game pushed 0 and BX
            self.mu.mem_write(DS * 16 + 0x43E8 + WHO, b"\x02\x01")
            p = WAKE[name]
            self.mu.mem_write(CODE * 16, p.replacement)
            for reg, value in dict(cs=CODE, ds=DS, ss=SS, esp=0x800, ebx=WHO).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
            self.mu.emu_start(CODE * 16, CODE * 16 + 5)
            self.assertEqual(struct.unpack("<HH", self.mu.mem_read(SS * 16 + 0x7FC, 4)), (WHO, 0x0102))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class CastArmourTests(unittest.TestCase):
    """CAST_ARMOUR's answer, 2 or 1, ARMOUR_WORN stood in for."""
    TSR, SHEETS, CREATURES = 0x1000, 0x8000, 0x8800

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def answer(self, classes, armoured, race=2, member=1):
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(self.TSR * 16, self.image)
        mu.mem_write(self.TSR * 16 + self.sym["armour_worn"], b"\xF9\xC3" if armoured else b"\xF8\xC3")
        mu.mem_write(self.TSR * 16 + self.sym["own_light"], b"\xC3")
        mu.mem_write(self.TSR * 16 + self.sym["rules"], struct.pack("<H", game.RULE_RESTRICT))
        mu.mem_write(DS * 16 + 0x19C9, struct.pack("<HH", 0, self.CREATURES))
        mu.mem_write(DS * 16 + 0x19C5, struct.pack("<HH", 0, self.SHEETS))
        mu.mem_write(SS * 16 + 0x7FA, struct.pack("<HHH", 0xFFF0, self.TSR, 2))
        size = 0x48  # (CU_SHEET_SIZE, "sheet_stride")
        mu.mem_write(self.CREATURES * 16 + member * 0x31 + 4, struct.pack("<H", member))
        sheet = bytearray(size)
        sheet[0x12], sheet[0x1B:0x1E] = race, bytes(classes)
        mu.mem_write(self.SHEETS * 16 + member * size, bytes(sheet))
        for name, value in dict(cs=self.TSR, ds=DS, ss=SS, esp=0x7FA, edi=member, ebx=0x2222, edx=0x3333,
                                eflags=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(self.TSR * 16 + self.sym["cast_armour"], self.TSR * 16 + 0xFFF0, count=500)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BX), mu.reg_read(r.UC_X86_REG_DX)),
                         (0x800, 0x2222, 0x3333))
        return mu.reg_read(r.UC_X86_REG_AX)

    def test_answers(self):
        self.assertEqual(self.answer((1, 11, 0), True), 1)     # cleric/preserver: priest spells alone
        self.assertEqual(self.answer((13, 11, 17), True), 1)   # ranger/preserver/thief
        self.assertEqual(self.answer((1, 11, 0), False), 2)
        self.assertEqual(self.answer((1, 9, 0), True), 2)      # no preserver
        self.assertEqual(self.answer((11, 0, 0), True), 2)     # (that class alone wears none)
        for classes in ((11, 9, 0), (2, 11, 0), (11, 2, 0), (17, 2, 11)):  # (a human who changed class)
            self.assertEqual(self.answer(classes, True, race=game.HUMAN), 1, classes)
            self.assertEqual(self.answer(classes, False, race=game.HUMAN), 2, classes)
        for classes in ((11, 0, 0), (2, 9, 0)):
            self.assertEqual(self.answer(classes, True, race=game.HUMAN), 2, classes)
        self.assertEqual(self.answer((1, 11, 0), True, member=5), 2)  # (not of the party)


if __name__ == "__main__":
    unittest.main()
