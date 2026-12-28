"""A weapon whose power is a bonus (a score's or movement's, 140h-147h) casts no spell on a hit (ravager's
weapon_bonus_cast): the sequel's own lines run in an emulated CPU (needs unicorn) with every power, and the
Agafari Sage and Sandstrider by their objects. The bytes come from DSUN_WOTR; skipped without it."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import dataitems, gff, itempowers, ravager, ravhigh, ravspells  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

START, CAST, NEXT = 0x5D239, 0x5D258, 0x5D255  # (the item's power read; the cast; the jump past it)
CODE, STACK, DATA, ITEMS = 0x1000, 0x3000, 0x4000, 0x5000
FRAME = 0x800
WOTR = os.environ.get("DSUN_WOTR", "")


@unittest.skipIf(Uc is None, "needs unicorn")
@unittest.skipUnless(WOTR, "DSUN_WOTR names no game folder")
class WeaponBonusCast(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            self.stock = f.read()
        patch = next(p for p in ravager.PATCHES if p.name == "weapon_bonus_cast")
        at = slice(patch.offset, patch.offset + len(patch.original))
        self.assertEqual(self.stock[at], patch.original)
        self.assertEqual(len(patch.replacement), len(patch.original))
        self.patched = self.stock[:patch.offset] + patch.replacement + self.stock[at.stop:]

    def spell_cast(self, exe, power):
        """The spell a hit with a weapon of POWER goes on to cast, None for none."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        code = CODE * 16
        mu.mem_write(code, exe[START:CAST + 3])
        mu.mem_write(DATA * 16 + 0x19C1, struct.pack("<HH", 0, ITEMS))
        mu.mem_write(ITEMS * 16 + 0x17 + 0x10, struct.pack("<H", power))
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_DS, DATA),
                           (r.UC_X86_REG_BP, FRAME), (r.UC_X86_REG_SP, FRAME - 0x100), (r.UC_X86_REG_SI, 1)):
            mu.reg_write(reg, value)
        for _ in range(20):
            at = START + mu.reg_read(r.UC_X86_REG_IP)
            if at == CAST:
                return struct.unpack("<H", mu.mem_read(STACK * 16 + FRAME - 0x18, 2))[0]
            if at == NEXT:
                return None
            mu.emu_start(code + at - START, 0, count=1)
        self.fail("the lines lead nowhere")

    def test_a_bonus_is_no_spell(self):
        for power in range(1, ravhigh.SPELLS_END + 2):
            with self.subTest(power=power):
                self.assertEqual(self.spell_cast(self.patched, power),
                                 power - 1 if power < itempowers.RAV_SCORES else None)

    def test_the_two_blades(self):
        with open(os.path.join(WOTR, "OBJEX.GFF"), "rb") as f:
            objects = gff.read_gff(f.read())
        for obj, spell in ((685, ravspells.FOG), (688, ravspells.WHIRLWIND)):
            with self.subTest(object=obj):
                item = next(x for x in dataitems.records(objects[("RDFF", obj)])[0] if x.kind == dataitems.ITEM)
                power, = struct.unpack_from("<H", item.data, 0x10)
                self.assertEqual(self.spell_cast(self.stock, power), spell)  # (the fault)
                self.assertIsNone(self.spell_cast(self.patched, power))


if __name__ == "__main__":
    unittest.main()
