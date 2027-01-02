"""DSCLOG2's SIZE_PRE and BOX_PICS (sites 250, 255: DSCLOG's, Shattered Lands' item box), run in an emulated
CPU: an item box's damage line in Wake of the Ravager given the dice against a large foe after it
("1D8+4/1D12+4", as Shattered Lands' box: the user's both-games rule, 2026-11-27), made to fit before the
box's INFO button, Shillelagh's line 1D6+1, and the box's small copies of tall weapon pictures. Needs nasm
and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import ravager  # noqa: E402
import test_ravkits  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

ASM = test_ravkits.ASM
TSR, SS, GDS, CODE, STUB = 0x1000, 0x4000, 0x6000, 0x3000, 0x7000
WAY_BACK, BP = 0x0100, 0x600
LONG_SWORD, TWOHAND_SWORD, DARTS, SHILLELAGH = 16, 101, 38, 90
BONE_GREAT_SWORD = 145  # (the mod's type: SL's 158, a two-handed sword)
GYTHKA = 52  # (the sequel's)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class SizeLineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def machine(self, text, creature, x=0xEC, y=50):
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(CODE * 16, b"\xF4" * 0x400)
        # the text routine: push bp / mov bp,sp / mov ax,[bp+10h] (the y) / mov cs:[0102h],ax /
        # inc word cs:[0100h] / pop bp / retf
        mu.mem_write(STUB * 16, bytes.fromhex("5589e58b46102ea302012eff0600015dcb"))
        mu.mem_write(STUB * 16 + 0x100, bytes(4))
        mu.mem_write(CODE * 16 + WAY_BACK - 10, struct.pack("<HH", 0, STUB))  # (the game's call's far address)
        mu.mem_write(SS * 16 + BP - 0x2E, text.encode() + bytes(40 - len(text)))
        mu.mem_write(SS * 16 + BP - 6, struct.pack("<I", creature))
        mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", 1))
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<HHHHHHHH", 0x1234, 0x5678, 0, x, 0, y, 0xB5, 0xC2))  # (x +0Ch, y +10h)
        return mu

    def run_site(self, mu, label, kind, sp=0x7F0):
        mu.mem_write(SS * 16 + sp, struct.pack("<HHH", WAY_BACK, CODE, 0x202))
        for reg, value in dict(cs=TSR, ds=GDS, es=0x1111, ss=SS, esp=sp, ebp=BP, eax=0xAAAA, ebx=0xBBBB,
                               esi=kind, edi=0xD1D1, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym[label], CODE * 16 + WAY_BACK, count=200000)
        self.assertEqual([mu.reg_read(x) & 0xFFFF for x in (r.UC_X86_REG_BP, r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                             r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
                         [BP, 0xAAAA, 0xBBBB, kind, 0xD1D1, 0x1111])

    def pre(self, text, kind, box=False, x=0xEC, y=50):
        """SIZE_PRE on the line TEXT at X, Y (BOX: an item box's, no creature): (the line, the word it pushed,
        SP after)."""
        mu = self.machine(text, 0 if box else 0x10000030, x, y)
        sp = 0x7F0
        self.run_site(mu, "size_pre", kind, sp)
        got = bytes(mu.mem_read(SS * 16 + BP - 0x2E, 40)).split(b"\0")[0].decode()
        new_sp = mu.reg_read(r.UC_X86_REG_SP) & 0xFFFF
        return got, struct.unpack("<H", mu.mem_read(SS * 16 + new_sp, 2))[0], new_sp

    def test_wide_inventory_large_damage(self):
        from unicorn import UC_HOOK_CODE
        for kind, small, large in [(LONG_SWORD, "1.5x1D8+13", "1D12+13"),
                                   (0xFFFF, "1D4+8", "1D4+8")]:
            mu = self.machine(small, 0x10000030)
            lines = []
            def observe(cpu, address, size, data):
                if address == TSR * 16 + self.sym["wide_damage_begin"]:
                    cpu.reg_write(r.UC_X86_REG_AX, 1)
                else:
                    p = cpu.reg_read(r.UC_X86_REG_ES) * 16 + cpu.reg_read(r.UC_X86_REG_DI)
                    lines.append(bytes(cpu.mem_read(p, 32)).split(b"\0")[0].decode())
            for label in ("wide_damage_begin", "wide_damage_emit"):
                at = TSR * 16 + self.sym[label]
                mu.hook_add(UC_HOOK_CODE, observe, begin=at, end=at)
            self.run_site(mu, "size_pre", kind)
            self.assertEqual(lines, [large])
            self.assertEqual(bytes(mu.mem_read(SS * 16 + BP - 0x2E, len(small)+1)),
                             small.encode() + b"\0")

    def test_shillelagh_before(self):
        """Shillelagh's 2D4 made 1D6+1 (the rate kept); another weapon's line as it was; the push made (the
        game's [BP+14h])."""
        self.assertEqual(self.pre("2D4", SHILLELAGH), ("1D6+1", 0xC2, 0x7F0 - 2 + 6))
        self.assertEqual(self.pre("1.5x2D4+2", SHILLELAGH)[0], "1.5x1D6+3")
        self.assertEqual(self.pre("1D8+7", LONG_SWORD)[0], "1D8+7")

    def test_box_lines(self):
        """A long sword's 1D8+4 is 1D8+4/1D12+4 in an item box, as Shattered Lands' box; the sequel's own
        two-handed sword (RAV_LARGE) and the mod's bone great sword (by kind) 3D6; Shillelagh's 1D6+1 its 2D4."""
        box = lambda text, kind: self.pre(text, kind, box=True, x=13, y=42)[0]
        self.assertEqual(self.pre("1D8+4", LONG_SWORD, box=True, x=13, y=42), ("1D8+4/1D12+4", 0xC2, 0x7F0 - 2 + 6))
        self.assertEqual(box("1D8", 73), "1D8/1D12")
        self.assertEqual(box("1D10+1", TWOHAND_SWORD), "1D10+1/3D6+1")
        self.assertEqual(box("1D10+1", BONE_GREAT_SWORD), "1D10+1/3D6+1")
        self.assertEqual([box("1D10-1", 61), box("1D8+1", 39)], ["1D10-1/1D12-1", "1D8+1"])  # (the lotulis and double spear, by kind)
        self.assertEqual(box("2D4", SHILLELAGH), "1D6+1/2D4")
        # (Moonlight, moonlight.py: one die by day, two at night)
        self.assertEqual([box(line, ravager.MOONLIGHT_OWN) for line in ("1D8+2", "2D8+4")],
                         ["1D8+2/1D12+2", "2D8+4/2D12+4"])

    def test_left_alone(self):
        """No large dice for a weapon of the same dice on any size (the sequel's darts 38), a thing of no
        weapon kind, nor on the inventory screen or the Look box (a creature's)."""
        self.assertEqual(self.pre("1D2", DARTS, box=True, x=13)[0], "1D2")
        self.assertEqual(self.pre("1D4", 9, box=True, x=13)[0], "1D4")
        self.assertEqual(self.pre("1D8+7", LONG_SWORD)[0], "1D8+7")

    def test_box_fit(self):
        """On the box's last row, INFO's (y 46 on: a gythka's picture, 23 high, put the line at 49 before
        BOX_PICS), a line too long for the ten characters before the button is cut to the game's own, its first
        dice (Daaki's Bone +1 Gythka, 2026-11-29); a row above, as it is."""
        box = lambda text, kind, y=49: self.pre(text, kind, box=True, x=13, y=y)[0]
        self.assertEqual(box("2D4+1", GYTHKA), "2D4+1")
        self.assertEqual(box("2D4+1", GYTHKA, y=42), "2D4+1/1D10+1")
        self.assertEqual(box("1D10+1", TWOHAND_SWORD), "1D10+1")
        self.assertEqual(box("1D8", 73), "1D8/1D12")
        self.assertEqual(box("2D4", SHILLELAGH), "1D6+1/2D4")

    def test_patches(self):
        """SIZE_PRE (site 250) and BOX_PICS (site 255, both its places) patched; site 249, once SIZE_LINE's, SELL_COUNT's now (test_ravsellcount)."""
        for name, offset, original, site in (("size_pre", 0x7B1B2, "ff7614", 250),
                                             ("box_picture_item", 0x9A6A4, "66260fbf470c", 255),
                                             ("box_picture_object", 0x9A6E6, "660fb746f0", 255)):
            p = next(p for p in ravager.PATCHES if p.name == name)
            self.assertEqual((p.offset, p.original.hex()), (offset, original))
            self.assertEqual(p.replacement, bytes((0xCD, ravager.VEC_SITE, site)) + b"\x90" * (len(original) // 2 - 3))
            at = self.sym["site_table"] + 2 * site
            self.assertEqual(struct.unpack_from("<H", self.image, at)[0],
                             self.sym["box_pic_s" if site == 255 else name])  # (BOX_PICS: the tail's, its stub)
        self.assertNotIn("size_line", [p.name for p in ravager.PATCHES])
        self.assertEqual(struct.unpack_from("<H", self.image, self.sym["site_table"] + 2 * 249)[0], self.sym["sell_count"])

    def box_pic(self, item_site, own, icon):
        """BOX_PICS at its item site (ITEM_SITE) or its object's: the item's own picture OWN (+0Ch), the
        object's icon ICON ([BP-10h]): EAX after."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        after = b"\x90\x90\x90\x66\x50" if item_site else b"\x90\x90\x66\x50"
        mu.mem_write(CODE * 16 + WAY_BACK, after + b"\xF4")
        mu.mem_write(GDS * 16 + 0x200 + 0x0C, struct.pack("<h", own))
        mu.mem_write(SS * 16 + BP - 0x10, struct.pack("<H", icon))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp, struct.pack("<HHH", WAY_BACK, CODE, 0x202))
        for reg, value in dict(cs=TSR, ds=0x2222, es=GDS, ebx=0x200, ss=SS, esp=sp, ebp=BP, esi=0x5151, ecx=0xC0C0,
                               eax=0xAAAAAAAA, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["box_pic_s"], CODE * 16 + WAY_BACK, count=20000)  # (its stub: the tail's)
        self.assertEqual([mu.reg_read(x) & 0xFFFF for x in (r.UC_X86_REG_SI, r.UC_X86_REG_CX, r.UC_X86_REG_BP,
                                                             r.UC_X86_REG_DS, r.UC_X86_REG_SP)],
                         [0x5151, 0xC0C0, BP, 0x2222, sp + 6])
        return mu.reg_read(r.UC_X86_REG_EAX)

    def test_box_pictures(self):
        """BOX_PICS: a tall weapon picture's number (ravager.BOX_TALL) made its small copy's (BOX_SMALL on), the
        item's own (+0Ch) at the item site, its object's icon at the object's; another picture as it is."""
        gythka = ravager.BOX_TALL.index(2314)
        self.assertEqual(self.box_pic(True, 2314, 7), ravager.BOX_SMALL + gythka)
        self.assertEqual(self.box_pic(False, 7, 2314), ravager.BOX_SMALL + gythka)
        self.assertEqual(self.box_pic(True, 2210, 2314), 2210)
        self.assertEqual(self.box_pic(False, 2314, 2210), 2210)
        self.assertEqual(self.box_pic(True, ravager.BOX_TALL[-1], 0),
                         ravager.BOX_SMALL + len(ravager.BOX_TALL) - 1)
        self.assertEqual(self.box_pic(True, 2240, 0), ravager.BOX_SMALL + ravager.BOX_TALL.index(2240))  # (a quarterstaff)
        self.assertEqual(self.box_pic(True, -2, 0), 0xFFFFFFFE)  # (movsx, as the game's)

    def test_box_tall_table(self):
        """DSCLOG2's rbox_tall is ravager.BOX_TALL, its BOX_SMALL ravager's, and the copies' numbers are free in the
        Loader's copy (below 22419, past the sequel's 3993)."""
        text = open(ASM).read()
        block = text[text.index("rbox_tall dw"):text.index("RBOX_TALL_COUNT equ")]
        import re
        numbers = [int(n) for line in block.splitlines() for n in re.findall(r"\b\d+\b", line.split(";")[0])]
        self.assertEqual(tuple(numbers), ravager.BOX_TALL)
        self.assertIn("RBOX_SMALL equ %d" % ravager.BOX_SMALL, text)
        self.assertEqual(len(set(ravager.BOX_TALL)), len(ravager.BOX_TALL))
        self.assertTrue(3993 < ravager.BOX_SMALL and ravager.BOX_SMALL + len(ravager.BOX_TALL) < 8433)


class BoxCopyTests(unittest.TestCase):
    def test_box_copies(self):
        """ravager.box_copies: each BOX_TALL picture (the sequel's PLNR form, or art's) drawn 16 at most at
        BOX_SMALL + its place, its colours kept; one missing or unreadable left without one."""
        from dsloader import art, icons
        tall = [[(x + y) % 5 + 1 if x == y else None for x in range(23)] for y in range(23)]
        chunks = {("BMP ", 2314): art.plnr_frames([tall]), ("BMP ", 2078): icons.encode(tall),
                  ("BMP ", 2320): b"\x00" * 8}
        out = ravager.box_copies(chunks)
        self.assertEqual(sorted(out), [("BMP ", ravager.BOX_SMALL + ravager.BOX_TALL.index(n)) for n in (2078, 2314)])
        for key in out:
            rows = icons.decode(out[key])
            self.assertEqual((len(rows), max(len(r) for r in rows)), (16, 16))
            self.assertEqual({p for r in rows for p in r} - {None}, {1, 2, 3, 4, 5})


if __name__ == "__main__":
    unittest.main()
