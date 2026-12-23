"""The sequel's shop prices for the leader's CHA (DSCLOG2's PRICE_CX, site 54, "mov cx,[es:bx+6]"), against
prices.py: 5% off at CHA 18, 5% more a point to 40% at 25, never below 1, 9999 and 0 kept; on a festival day
(the header's FESTIVAL_DAY, the Loader's: festivals.py) 10% more, 40% the most. Emulated (nasm and unicorn,
else skipped)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import prices, ravlog  # noqa: E402

try:
    from unicorn import x86_const as r
    from test_dsclog_drawing import Scene, TSR, GAME_DS, SS
except ImportError:
    Scene = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM = os.path.join(HERE, "dos", "dsclog2.asm")
ITEM_SEG, CREATURE_SEG = 0x6800, 0x6900
RULES_HI, CHA_PRICES_ON = 270, 16  # (the header's rules' second word; RULE_HI_CHA_PRICES)
WHOSE_TURN, CREATURES_PTR, CREATURE_SIZE, CREATURE_CHA = 0x426D, 0x19C9, 0x31, 0x1E


@unittest.skipIf(Scene is None, "nasm or unicorn not installed")
class RavPriceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = Scene(ASM)

    def price(self, value, cha, festival=False, whose=0):
        s = self.scene
        hdr = TSR * 16 + s.sym["hdr"]
        s.mu.mem_write(hdr + RULES_HI, struct.pack("<H", CHA_PRICES_ON))
        s.mu.mem_write(hdr + ravlog.RAV_FESTIVAL_DAY, struct.pack("<H", 1 if festival else 0))
        s.ds(WHOSE_TURN, struct.pack("<H", whose))
        s.ds(CREATURES_PTR, struct.pack("<HH", 0, CREATURE_SEG))
        s.mu.mem_write(CREATURE_SEG * 16 + whose * CREATURE_SIZE + CREATURE_CHA, bytes((cha,)))
        s.mu.mem_write(ITEM_SEG * 16 + 0x40 + 6, struct.pack("<H", value))
        sp = 0x700
        s.mu.mem_write(SS * 16 + sp, struct.pack("<HHH", 0xFFF0, TSR, 0x2))  # (the INT's frame: back to a HLT)
        s.mu.mem_write(TSR * 16 + 0xFFF0, b"\xf4")
        for reg, value_ in dict(cs=TSR, ds=GAME_DS, es=ITEM_SEG, ss=SS, esp=sp, ebx=0x40, ecx=0x3333,
                                eax=0x1111, edx=0x4444, eflags=0x2).items():
            s.mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value_)
        s.mu.emu_start(TSR * 16 + s.sym["price_cx"], TSR * 16 + 0xFFF0, count=2000)
        self.assertEqual([s.mu.reg_read(x) & 0xFFFF for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_DX,
                                                              r.UC_X86_REG_DS, r.UC_X86_REG_ES)],
                         [0x1111, 0x40, 0x4444, GAME_DS, ITEM_SEG])
        return s.mu.reg_read(r.UC_X86_REG_CX) & 0xFFFF

    def test_the_header_holds_it(self):
        self.assertEqual(self.scene.sym["festival_day"] - self.scene.sym["hdr"], ravlog.RAV_FESTIVAL_DAY)
        self.assertGreaterEqual(self.scene.sym["hdr_end"] - self.scene.sym["hdr"], ravlog.FESTIVAL_HDR_END)
        self.assertEqual(self.scene.sym["rw_off"] - self.scene.sym["hdr"], ravlog.RAV_RW_OFF)  # (Reverse Winds' marks)
        self.assertGreaterEqual(self.scene.sym["hdr_end"] - self.scene.sym["hdr"], ravlog.RW_HDR_END)

    def test_prices(self):
        for festival in (False, True):
            for cha in (3, 17, 18, 20, 23, 25, 30):
                for value in (0, 1, 7, 100, 1000, 9999, 43500):
                    with self.subTest(festival=festival, cha=cha, value=value):
                        self.assertEqual(self.price(value, cha, festival), prices.price(value, cha, festival))

    def test_no_leader(self):
        self.assertEqual(self.price(100, 25, True, whose=4), 100)


if __name__ == "__main__":
    unittest.main()
