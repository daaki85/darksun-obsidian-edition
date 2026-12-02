"""A stack sold in the sequel offered at its total (DSCLOG2's SELL_COUNT, site 249, "mov ax,[es:bx+2]" at
90F83h): the shop's offer shows the dword at [BP-6] and TAKE IT pays it times AX (kept at [BP-2]) for a type
that stacks, so for a stack of more than one [BP-6] becomes the total and AX 1; anything else is the game's
(AX the count). Emulated (nasm and unicorn, else skipped)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import ravager  # noqa: E402

try:
    from unicorn import x86_const as r
    from test_dsclog_drawing import Scene, TSR, GAME_DS, SS
except ImportError:
    Scene = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM = os.path.join(HERE, "dos", "dsclog2.asm")
ITEM_SEG, TYPES_SEG, BP = 0x6800, 0x6900, 0x900


@unittest.skipIf(Scene is None, "nasm or unicorn not installed")
class SellCountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = Scene(ASM)

    def read(self, count, price, stacks):
        s = self.scene
        s.ds(0x19CD, struct.pack("<HH", 0, TYPES_SEG))
        s.mu.mem_write(ITEM_SEG * 16 + 0x40 + 2, struct.pack("<H", count))
        s.mu.mem_write(ITEM_SEG * 16 + 0x40 + 0x0A, struct.pack("<H", 5))
        s.mu.mem_write(TYPES_SEG * 16 + 5 * 0x0F + 0x0B, bytes((0x02 if stacks else 0x40,)))
        s.mu.mem_write(SS * 16 + BP - 6, struct.pack("<I", price))
        sp = 0x700
        s.mu.mem_write(SS * 16 + sp, struct.pack("<HHH", 0xFFF0, TSR, 0x2))  # (the INT's frame: back to a HLT)
        s.mu.mem_write(TSR * 16 + 0xFFF0, b"\xf4")
        for reg, value in dict(cs=TSR, ds=GAME_DS, es=ITEM_SEG, ss=SS, esp=sp, ebp=BP, ebx=0x40,
                               edx=0x12345678, eax=0xABCD0000, eflags=0x2).items():
            s.mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        s.mu.emu_start(TSR * 16 + s.sym["sell_count"], TSR * 16 + 0xFFF0, count=500)
        self.assertEqual([s.mu.reg_read(x) for x in (r.UC_X86_REG_ES, r.UC_X86_REG_BX, r.UC_X86_REG_EDX,
                                                     r.UC_X86_REG_SP, r.UC_X86_REG_BP)],
                         [ITEM_SEG, 0x40, 0x12345678, sp + 6, BP])
        total = struct.unpack("<I", s.mu.mem_read(SS * 16 + BP - 6, 4))[0]
        return s.mu.reg_read(r.UC_X86_REG_AX), total

    def test_the_patch(self):
        p = next(p for p in ravager.PATCHES if p.name == "sell_count")
        self.assertEqual((p.offset, p.original, p.replacement), (0x90F83, bytes.fromhex("268b4702"),
                                                                 bytes((0xCD, ravager.VEC_SITE, 249, 0x90))))

    def test_a_stack_offered_at_its_total(self):
        self.assertEqual(self.read(240, 1, True), (1, 240))
        self.assertEqual(self.read(20, 150, True), (1, 3000))
        self.assertEqual(self.read(300, 9000, True), (1, 2700000))  # (32 bits: the sequel's offer is %lu)

    def test_the_rest_as_the_game(self):
        self.assertEqual(self.read(1, 9, True), (1, 9))
        self.assertEqual(self.read(0, 9, True), (0, 9))
        self.assertEqual(self.read(5, 7, False), (5, 7))  # (no stack: the count is not paid for)


    def test_price_line(self):
        """The price under an item (PRICE_LINE, site 151, DX:AX the markup's result): "<number>$" at
        SS:[BP-56h], a stack's 32-bit total whole; the patches multiply in 32 bits and jump past the sprintf."""
        p = {q.name: q for q in ravager.PATCHES}
        self.assertEqual((p["stack_price_mul"].offset, p["stack_price_mul"].replacement.hex()), (0x90E84, "f7e15250eb089090"))
        self.assertEqual(p["stack_price_line"].replacement, bytes((0xCD, ravager.VEC_SITE, 151)) + bytes.fromhex("eb0f"))
        s = self.scene
        for total, text in ((216000, b"216000$"), (250, b"250$")):
            s.mu.mem_write(SS * 16 + BP - 0x56, b"\xaa" * 16)
            sp = 0x700
            s.mu.mem_write(SS * 16 + sp, struct.pack("<HHH", 0xFFF0, TSR, 0x2))
            s.mu.mem_write(TSR * 16 + 0xFFF0, b"\xf4")
            for reg, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=sp, ebp=BP, eax=total & 0xFFFF, edx=total >> 16,
                                   ebx=0x1234, eflags=0x2).items():
                s.mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
            s.mu.emu_start(TSR * 16 + s.sym["price_line"], TSR * 16 + 0xFFF0, count=2000)
            self.assertEqual(bytes(s.mu.mem_read(SS * 16 + BP - 0x56, len(text) + 1)), text + b"\0")
            self.assertEqual([s.mu.reg_read(x) for x in (r.UC_X86_REG_AX, r.UC_X86_REG_DX, r.UC_X86_REG_BX,
                                                         r.UC_X86_REG_SP)], [total & 0xFFFF, total >> 16, 0x1234, sp + 6])


if __name__ == "__main__":
    unittest.main()
