"""The creation screen's kit rows (DSCLOG's and DSCLOG2's KIT_ROW and KIT_MARKS) in an emulated CPU (needs unicorn
and nasm, else skipped): which kit a click leaves on the sheet, and which rows are marked and which out of use
after it. After a change of class nothing is marked; NO KIT marked keeps no kit out of use."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

from dsloader import game

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TSR, GDS, SS, SHEET = 0x1000, 0x6000, 0x8000, 0x500
RULES_HI = 270
NO_KIT, NOTHING = 0, 0xFF
CLERIC, FIGHTER = 1, 3  # (the screen's class numbers)
HEALER = 2
# (each helper: the sheet's classes and kit byte, and what KIT_ROW calls that draws or rolls: returned from at once)
HELPERS = {
    "dsclog.asm": (0x21, 0x43, ("kit_made", "kit_rolls")),
    "dsclog2.asm": (0x1B, 0x3D, ("kit_rolls_due", "kit_reroll", "cr_show", "cr_thac0_draw")),
}


def build_equ(asm):
    from test_dsclog_room import build_map
    return build_map(asm)[1]


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class KitRowTests(unittest.TestCase):
    def rows(self, asm, class_, kit, click, sphere=0):
        """Row CLICK (0 NO KIT, 1 to 3) clicked with KIT on the sheet: (the sheet's kit, the rows marked, those
        out of use)."""
        from test_dsclog_drawing import build
        exe, sym = build(os.path.join(DOS, asm))
        equ = build_equ(asm)
        classes, kit_byte, calls = HELPERS[asm]
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, exe[struct.unpack_from("<H", exe, 8)[0] * 16:])
        mu.mem_write(TSR * 16 + sym["hdr"] + RULES_HI, struct.pack("<H", game.RULE_KITS >> 16))
        sheet = bytearray(0x60)
        sheet[classes], sheet[kit_byte] = class_, kit
        mu.mem_write(SS * 16 + SHEET, bytes(sheet))
        mu.mem_write(GDS * 16 + equ["WP_CREATION"], struct.pack("<HH", SHEET, SS))
        mu.mem_write(GDS * 16 + equ["WP_SPHERE_MASK"], struct.pack("<H", sphere))
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
        first = equ["KIT_ROW"] + 3 * (class_ - 1)
        marked, grey = set(), set()
        skipped = {TSR * 16 + sym[name] for name in calls}
        button, mark = TSR * 16 + sym["wp_button_op"], TSR * 16 + sym["wp_mark"]

        def step(mu, address, size, _):
            if address not in skipped and address not in (button, mark):
                return
            sp = SS * 16 + mu.reg_read(r.UC_X86_REG_SP)
            back, arg = struct.unpack("<HH", mu.mem_read(sp, 4))
            row = mu.reg_read(r.UC_X86_REG_DH)
            pop = 2
            if address in (button, mark):
                pop = 4  # (each takes its word off the stack)
            if address == button:
                ax = mu.reg_read(r.UC_X86_REG_AX)
                self.assertEqual(ax, first + row - 1 if row else equ["KIT_NONE"])
                if arg in (0, 1):
                    (grey.add if arg else grey.discard)(row)
            elif address == mark and arg:
                marked.add(row)
            mu.reg_write(r.UC_X86_REG_SP, mu.reg_read(r.UC_X86_REG_SP) + pop)
            mu.reg_write(r.UC_X86_REG_IP, back)

        mu.hook_add(UC_HOOK_CODE, step)
        for name, value in dict(CS=TSR, DS=GDS, ES=SS, SS=SS, SP=0x7FC, EFLAGS=2,
                                AX=first + click - 1 if click else equ["KIT_NONE"]).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name), value)
        mu.emu_start(TSR * 16 + sym["kit_row"], TSR * 16 + 0xFFF0, count=20000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), 0xFFF0)
        return mu.mem_read(SS * 16 + SHEET + kit_byte, 1)[0], marked, grey

    def test_clicks(self):
        others = {2: {0, 1, 3}}
        for asm in HELPERS:
            for kit, click, after, marked, grey in (
                (NOTHING, 2, 2, {2}, others[2]),      # a kit, with nothing marked
                (NOTHING, 0, NO_KIT, {0}, set()),     # NO KIT: the kits stay in use
                (NO_KIT, 2, 2, {2}, others[2]),       # ... and one click takes one of them
                (NO_KIT, 0, NOTHING, set(), set()),   # NO KIT taken back
                (2, 2, NOTHING, set(), set()),        # a kit taken back
                (2, 3, 2, {2}, others[2]),            # another, or NO KIT, while a kit is chosen: nothing
                (2, 0, 2, {2}, others[2]),
            ):
                with self.subTest(asm=asm, kit=kit, click=click):
                    self.assertEqual(self.rows(asm, FIGHTER, kit, click), (after, marked, grey))

    def test_healer(self):
        """A Healer's row stays out of use without the water sphere, NO KIT marked or nothing."""
        for asm in HELPERS:
            water = build_equ(asm)["HEALER_SPHERE_MASK"]
            for kit in (NOTHING, NO_KIT):
                with self.subTest(asm=asm, kit=kit):
                    self.assertEqual(self.rows(asm, CLERIC, kit, HEALER, sphere=8 * water),
                                     (kit, {0} if kit == NO_KIT else set(), {HEALER}))
                    self.assertEqual(self.rows(asm, CLERIC, kit, HEALER, sphere=water), (HEALER, {HEALER}, {0, 1, 3}))
