"""A magical item sold in the sequel kept to buy back (DSCLOG2's SELL_KEEP, "push word [1A32h]" at 91043h): it goes
last into the merchant's last item list. An open shop knows its goods by their place in those lists, so put first (up
to 3.0.4) it moved the rest on by one: a click paid 1,512 for the arrows +1 shown and gave the plain staff sling before them, worth 2
(2026-12-30). Emulated (nasm and unicorn, else skipped)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from unicorn import x86_const as r
    from test_dsclog_drawing import Scene, TSR, GAME_DS, SS
except ImportError:
    Scene = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM = os.path.join(HERE, "dos", "dsclog2.asm")
ITEM_SEG, CREATURE_SEG = 0x6800, 0x6900
ITEM, CREATURE, NONE = 0x17, 0x31, 9999
POINTER, MERCHANT, WORN, GOODS = 523, 77, 330, 331  # (things)
SOLD = 10


@unittest.skipIf(Scene is None, "nasm or unicorn not installed")
class SellKeepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = Scene(ASM)

    def thing(self, number, kind=None, value=None):
        at = (GAME_DS + self.scene.sym.get("FIGHTERS_SEG", 0x3F49 - 0x47E0)) * 16 + 0x0C33 + number * 3
        if kind is not None:
            self.scene.mu.mem_write(at, struct.pack("<BH", kind, value))
        return struct.unpack("<BH", self.scene.mu.mem_read(at, 3))

    def item(self, number, after=NONE, slot=0, plus=0):
        rec = bytearray(ITEM)
        struct.pack_into("<H", rec, 4, after)
        rec[0x13], rec[0x16] = slot, plus & 0xFF
        self.scene.mu.mem_write(ITEM_SEG * 16 + 0x30 + number * ITEM, bytes(rec))

    def order(self, thing):
        out, at = [], self.thing(thing)[1]
        while at < NONE and len(out) < 20:
            out.append(at)
            at, = struct.unpack("<H", self.scene.mu.mem_read(ITEM_SEG * 16 + 0x30 + at * ITEM + 4, 2))
        return out

    def sell(self, plus, goods):
        """The item sold; the merchant's things, WORN holding item 3 and GOODS the items given: the thing pushed."""
        s = self.scene
        s.mu.mem_write(TSR * 16 + s.sym["rules_hi"], struct.pack("<H", 16))  # (RULE_HI_CHA_PRICES)
        s.ds(0x1A30, struct.pack("<HH", MERCHANT, POINTER))
        s.ds(0x19C1, struct.pack("<HH", 0x30, ITEM_SEG))
        s.ds(0x19C9, struct.pack("<HH", 0x20, CREATURE_SEG))
        s.mu.mem_write(CREATURE_SEG * 16 + 0x20 + 4 * CREATURE + 8, struct.pack("<HHH", WORN, GOODS, 0xFFFF))
        self.thing(MERCHANT, 2, 4)
        self.thing(POINTER, 1, SOLD)
        self.thing(WORN, 1, 3)
        self.thing(GOODS, 1, goods[0] if goods else NONE)
        self.item(3, slot=14)
        self.item(SOLD, slot=99, plus=plus)
        for n, i in enumerate(goods):
            self.item(i, goods[n + 1] if n + 1 < len(goods) else NONE, 15 + n)
        sp = 0x700
        s.mu.mem_write(SS * 16 + sp, struct.pack("<HHH", 0xFFF0, TSR, 0x2))  # (the INT's frame: back to a HLT)
        s.mu.mem_write(TSR * 16 + 0xFFF0, b"\xf4")
        held = dict(eax=0x1111, ebx=0x2222, ecx=0x3333, edx=0x4444, esi=0x5555, edi=0x6666, es=0x7777, fs=0x1234)
        for reg, value in dict(held, cs=TSR, ds=GAME_DS, ss=SS, esp=sp, eflags=0x2).items():
            s.mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        s.mu.emu_start(TSR * 16 + s.sym["sell_keep"], TSR * 16 + 0xFFF0, count=2000)
        self.assertEqual({k: s.mu.reg_read(getattr(r, "UC_X86_REG_" + k.upper())) for k in held}, held)
        self.assertEqual(s.mu.reg_read(r.UC_X86_REG_SP), sp + 4)
        return struct.unpack("<H", s.mu.mem_read(SS * 16 + sp + 4, 2))[0]

    def slot(self, number):
        return self.scene.mu.mem_read(ITEM_SEG * 16 + 0x30 + number * ITEM + 0x13, 1)[0]

    def test_kept_last(self):
        self.assertEqual(self.sell(1, [20, 21, 22]), NONE)
        self.assertEqual(self.order(GOODS), [20, 21, 22, SOLD])
        self.assertEqual(self.order(WORN), [3])
        self.assertEqual(self.slot(SOLD), 18)  # (the first free cell: 14 to 17 taken)
        self.assertEqual(self.thing(POINTER), (0, 0))

    def test_one_thing_and_none(self):
        self.sell(1, [20])
        self.assertEqual(self.order(GOODS), [20, SOLD])
        self.sell(1, [])
        self.assertEqual(self.order(GOODS), [SOLD])

    def test_a_plain_thing_freed(self):
        self.assertEqual(self.sell(0, [20, 21]), POINTER)
        self.assertEqual(self.order(GOODS), [20, 21])
        self.assertEqual(self.thing(POINTER), (1, SOLD))


if __name__ == "__main__":
    unittest.main()
