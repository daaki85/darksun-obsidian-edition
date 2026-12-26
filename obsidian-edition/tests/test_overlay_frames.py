"""BP at the helpers' calls of the game's code: the game's own, or a frame's whose first word is the BP before it. Borland's
overlay manager goes from BP to BP down the stack each time the game brings an overlay in, so a number left in it
stopped the game for good (FREE_LOOK's, the view scrolled in a foe's turn, 2026-12-23)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_dsclog as td  # noqa: E402
import test_dsclog_drawing as tdd  # noqa: E402
import test_ravkits  # noqa: E402

try:
    from unicorn import UC_HOOK_CODE, x86_const as r
except ImportError:  # pragma: no cover
    r = None

GAME_DS, SS, TSR, BP = td.GAME_DS, td.SS, td.TSR, td.BP
CAM_X, CAM_Y = 0x1178, 0x117A
STRIKER_CREATURE = 0x2A


@unittest.skipIf(td.Uc is None, "unicorn not installed")
class OverlayFrameTests(unittest.TestCase):
    THINGS_SEG, CREATURES, ITEMS, TYPES = (getattr(td.RingTests, n) for n in ("THINGS_SEG", "CREATURES", "ITEMS", "TYPES"))

    def setUp(self):
        td.RingTests.setUp(self)
        self.image, self.sym = tdd.build()
        self.mu.mem_write(TSR * 16, td.load_image())
        self.mu.mem_map(0x100000, 0x10000)  # (a far call past 1 MB is answered as any other)

    def run_routine(self, name, tail=0, **regs):
        """NAME run with the game's BP, each far call into the game answered at once: BP and the words over the
        way back at each. TAIL the paragraph of the helper's part it is in."""
        seen, mu, code = [], self.mu, TSR + tail
        stop = 0xFFF0
        mu.mem_write(code * 16 + stop, b"\xf4")
        mu.mem_write(SS * 16 + 0x7F0, struct.pack("<H", stop))
        for reg, value in dict(cs=code, ds=GAME_DS, ss=SS, esp=0x7F0, ebp=BP, eflags=2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)

        def step(mu, at, size, _):
            cs = mu.reg_read(r.UC_X86_REG_CS)
            if cs not in (TSR, code):
                sp = mu.reg_read(r.UC_X86_REG_SP)
                back, segment, *words = struct.unpack("<6H", mu.mem_read(SS * 16 + sp, 12))
                seen.append((mu.reg_read(r.UC_X86_REG_BP), *words))
                mu.reg_write(r.UC_X86_REG_SP, sp + 4)
                mu.reg_write(r.UC_X86_REG_CS, segment)
                mu.reg_write(r.UC_X86_REG_IP, back)
        hook = mu.hook_add(UC_HOOK_CODE, step)
        try:
            mu.emu_start(TSR * 16 + self.sym[name], code * 16 + stop, count=5000)
        finally:
            mu.hook_del(hook)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), stop)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_BP), BP)
        return seen

    def test_the_view_scrolled_in_a_foes_turn(self):
        # (TAIL_GO in its place: pop bx / add bx,2 / mov cx,2 / mov ax,64 / mov si,48 / jmp bx, FL_PLAN_FAR's "the view
        # to (64, 48)")
        self.mu.mem_write(TSR * 16 + self.sym["tail_go"], bytes.fromhex("5b83c302b90200b84000be3000ffe3"))
        self.mu.mem_write(GAME_DS * 16 + CAM_X, struct.pack("<HH", 320, 400))
        centring, = self.run_routine("free_look")
        self.assertEqual(centring, (BP, 64 + 160, 48 + 100, 1, centring[4]))

    def test_the_sequels_attack_of_opportunity(self):
        self.image, self.sym = tdd.build(test_ravkits.ASM)
        self.mu.mem_write(TSR * 16, self.image[struct.unpack_from("<H", self.image, 8)[0] * 16:])
        calls = self.run_routine("aoo_blow", self.sym["TAIL_PARAS"], ebx=STRIKER_CREATURE, esi=6, edi=5)
        self.assertEqual(len(calls), 5)
        self.assertEqual({call[0] for call in calls}, {BP})
        self.assertEqual(calls[-1][1], STRIKER_CREATURE)


if __name__ == "__main__":
    unittest.main()
