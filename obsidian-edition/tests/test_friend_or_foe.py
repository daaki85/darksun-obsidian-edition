"""Wake of the Ravager: the spells that take only friends or only foes and the party's own summoned creature
(ravager's friend_or_foe patches): the patched compares run on an emulated processor."""
import struct
import unittest

try:
    from unicorn import UC_ARCH_X86, UC_MODE_16, Uc
    from unicorn.x86_const import (UC_X86_REG_AX, UC_X86_REG_BP, UC_X86_REG_BX, UC_X86_REG_CS, UC_X86_REG_DI,
                                   UC_X86_REG_DS, UC_X86_REG_IP, UC_X86_REG_SI, UC_X86_REG_SP, UC_X86_REG_SS)
except ImportError:
    Uc = None

from dsloader import ravager

BASE = 0x91890                              # (the overlay's code in the file: CS:0)
FAIL, OK, TABLE = 0x0FB9, 0x1108, 0x112C
CODE, STUB, DATA, STACK = 0x1000, 0x628, 0x3000, 0x4000
CASES = {29: 1, 34: 4, 36: 5, 115: 8, 116: 9, 127: 10}  # (each spell's place in the cases' table)
PARTY, SUMMONED, FOE = 0, 4, 7


@unittest.skipIf(Uc is None, "unicorn is not installed")
class FriendOrFoeTests(unittest.TestCase):
    def takes(self, spell, caster, target, patched=True, enemy_near=0):
        """Whether SPELL cast by a creature of the side CASTER takes one of the side TARGET."""
        code = bytearray(0x1200)
        table = {1: 0x10E8, 4: 0x10F8, 5: 0x10F8, 8: 0x10DA, 9: 0x10F8, 10: 0x10DA}
        for n, at in table.items():
            struct.pack_into("<H", code, TABLE + 2 * n, at)
        for p in ravager.PATCHES:
            if p.name.startswith("friend_or_foe"):
                at = p.offset - BASE
                if at >= TABLE:             # (the table as the game has it, before the patch)
                    self.assertEqual(bytes(code[at:at + 2]), p.original)
                code[at:at + len(p.original)] = p.replacement if patched else p.original
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(CODE * 16, bytes(code))
        cpu.mem_write(STUB * 16 + 0xC5, bytes((0xB8, enemy_near, 0x00, 0xCB)))  # (mov ax,enemy_near / retf)
        cpu.mem_write(DATA * 16 + 0x15, bytes([target]))
        cpu.mem_write(STACK * 16 + 0x800 - 4, struct.pack("<HH", 0, DATA))      # ([BP-4]: the target's creature)
        for reg, value in ((UC_X86_REG_CS, CODE), (UC_X86_REG_DS, DATA), (UC_X86_REG_SS, STACK), (UC_X86_REG_BP, 0x800),
                           (UC_X86_REG_SP, 0x7F0), (UC_X86_REG_DI, caster), (UC_X86_REG_SI, 5),
                           (UC_X86_REG_AX, 0x370), (UC_X86_REG_BX, 0x1110)):
            cpu.reg_write(reg, value)
        start = struct.unpack_from("<H", code, TABLE + 2 * CASES[spell])[0]
        ends = []

        def look(uc, address, size, _):
            if address - CODE * 16 in (FAIL, OK):
                ends.append(address - CODE * 16)
                uc.emu_stop()
        from unicorn import UC_HOOK_CODE
        cpu.hook_add(UC_HOOK_CODE, look)
        cpu.emu_start(CODE * 16 + start, 0, count=100)
        self.assertEqual(cpu.reg_read(UC_X86_REG_SP), 0x7F0)
        self.assertEqual(cpu.reg_read(UC_X86_REG_SI), 5)
        return ends == [OK]

    def test_summoned_is_a_friend(self):
        for spell in (29, 115, 127):        # Haste, Bless, Aid
            self.assertTrue(self.takes(spell, PARTY, SUMMONED))
            self.assertFalse(self.takes(spell, PARTY, SUMMONED, patched=False))
        for spell in (34, 36, 116):         # Minor Malison, Slow, Curse
            self.assertFalse(self.takes(spell, PARTY, SUMMONED))
            self.assertTrue(self.takes(spell, PARTY, SUMMONED, patched=False))

    def test_the_rest_as_the_game(self):
        for spell in CASES:
            for caster in (PARTY, FOE, 8, 11):
                for target in (PARTY, 1, FOE, 8, 11):
                    for near in (0, 1):
                        self.assertEqual(self.takes(spell, caster, target, True, near),
                                         self.takes(spell, caster, target, False, near), (spell, caster, target, near))

    def test_foes_spells_on_a_summoned_one(self):
        self.assertTrue(self.takes(116, FOE, SUMMONED))
        self.assertFalse(self.takes(29, FOE, SUMMONED))
        self.assertFalse(self.takes(115, SUMMONED, PARTY, enemy_near=1))
        self.assertTrue(self.takes(115, SUMMONED, PARTY))


if __name__ == "__main__":
    unittest.main()
