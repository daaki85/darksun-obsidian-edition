"""Exercise the same opportunity-attack eligibility rule in the two assembled helpers."""
import shutil
import struct
import unittest
from pathlib import Path

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from test_dsclog_drawing import DOS, build


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class OpportunityTests(unittest.TestCase):
    def check_independent_strikers(self, asm, ds, actors, records_ptr, size, status, reactions, double=False):
        # Seventeen foes take their first opportunity against the same party member before
        # their next turns. Each has one blow. Spend it through AOO_MAY as AOO_NEAR does.
        exe, symbols = build(str(Path(DOS) / asm))
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        image = 0x10000
        body = bytearray(exe[16 * struct.unpack_from("<H", exe, 8)[0]:])
        if asm == "dsclog.asm":  # (TAIL_SEG, as DSCLOG's install sets it: AOO_SQUARE runs from the tail, TAIL_GO)
            body[1834:1836] = struct.pack("<H", image // 16 + struct.unpack_from("<H", body, 1836)[0])
        cpu.mem_write(image, bytes(body))
        cpu.mem_write(image + symbols["mn_rec"], b"\xc3")  # omit only publication to the dice log
        segment = image // 16 + symbols.get("TAIL_PARAS", 0) if asm == "dsclog2.asm" else image // 16
        cpu.mem_write(ds * 16 + records_ptr, struct.pack("<HH", 0, 0x8000))
        for actor in range(18):
            cpu.mem_write(actors + actor * 3, struct.pack("<BH", 2, actor))
            record = 0x80000 + actor * size
            cpu.mem_write(record, struct.pack("<H", 10))
            cpu.mem_write(record + status, bytes((1, 7 if actor else 0)))
        cpu.mem_write(reactions + 1, bytes([1]) * 17)
        if double:  # (Mislead's, the sequel's: creature 4 on the summons' side)
            cpu.mem_write(image + symbols["mislead_on"], b"\1")
            cpu.mem_write(0x80000 + 4 * size + status + 1, b"\4")
        for striker in range(1, 18):
            cpu.mem_write(0x90700, struct.pack("<H", 0xFFF0))
            for register, value in ((reg.UC_X86_REG_CS, segment), (reg.UC_X86_REG_DS, ds),
                                    (reg.UC_X86_REG_GS, image // 16), (reg.UC_X86_REG_SS, 0x9000),
                                    (reg.UC_X86_REG_SP, 0x700), (reg.UC_X86_REG_DI, striker),
                                    (reg.UC_X86_REG_BX, striker), (reg.UC_X86_REG_SI, 0),
                                    (reg.UC_X86_REG_DX, 0), (reg.UC_X86_REG_CX, 2)):
                cpu.reg_write(register, value)
            cpu.emu_start(image + symbols["aoo_may"], segment * 16 + 0xFFF0, count=30000)
            self.assertEqual(cpu.reg_read(reg.UC_X86_REG_IP), 0xFFF0)
            refused = double and striker == 4
            self.assertEqual(bool(cpu.reg_read(reg.UC_X86_REG_EFLAGS) & 1), refused, f"striker {striker}")
            self.assertEqual(cpu.mem_read(reactions + striker, 1), b"\x01" if refused else b"\x00")

    def test_shattered_lands_independent_strikers(self):
        self.check_independent_strikers("dsclog.asm", 0x4356, 0x39720 + 0xC36, 0x1665,
                                       0x3A, 0x1C, 0x39310 + 0x231)

    def test_ravager_independent_strikers(self):
        self.check_independent_strikers("dsclog2.asm", 0x47E0, 0x3F490 + 0xC33, 0x19C9,
                                       0x31, 0x14, 0x3E710 + 0xB1A)

    def test_ravager_double_strikes_no_one(self):
        self.check_independent_strikers("dsclog2.asm", 0x47E0, 0x3F490 + 0xC33, 0x19C9,
                                       0x31, 0x14, 0x3E710 + 0xB1A, double=True)

    def test_ravager_pair_struck_once(self):
        # AOO_PAIR, the sequel's one test behind both a step away (AOO_TEST) and a shot or bare hands
        # (AOO_MAY): the striker's first blow at a mover spends a blow; a second at the same mover is refused.
        exe, symbols = build(str(Path(DOS) / "dsclog2.asm"))
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        image, ds, reactions = 0x10000, 0x47E0, 0x3E710 + 0xB1A
        cpu.mem_write(image, exe[16 * struct.unpack_from("<H", exe, 8)[0]:])
        segment = image // 16 + symbols.get("TAIL_PARAS", 0)
        cpu.mem_write(reactions + 3, bytes([2]))
        for blows_left, refused in ((1, False), (1, True)):
            cpu.mem_write(0x90700, struct.pack("<H", 0xFFF0))
            for register, value in ((reg.UC_X86_REG_CS, segment), (reg.UC_X86_REG_DS, ds),
                                    (reg.UC_X86_REG_SS, 0x9000), (reg.UC_X86_REG_SP, 0x700),
                                    (reg.UC_X86_REG_AX, 0x0503), (reg.UC_X86_REG_CX, 99)):
                cpu.reg_write(register, value)
            cpu.emu_start(image + symbols["aoo_pair"], segment * 16 + 0xFFF0, count=1000)
            self.assertEqual(bool(cpu.reg_read(reg.UC_X86_REG_EFLAGS) & 1), refused)
            self.assertEqual(cpu.mem_read(reactions + 3, 1)[0], blows_left)
            if not refused:
                self.assertEqual(cpu.reg_read(reg.UC_X86_REG_CX), blows_left)
            self.assertEqual(cpu.reg_read(reg.UC_X86_REG_AX), 0x0503)

    def test_ravager_held_strikes_no_one(self):
        # AOO_BARRED, the sequel's one test behind both (AOO_TEST, AOO_MAY): ZF for a striker Paralyzed (69),
        # Petrified (70) or Afraid (35); not for one merely Blessed (9), nor for another's stone.
        exe, symbols = build(str(Path(DOS) / "dsclog2.asm"))
        image, ds, striker = 0x10000, 0x47E0, 5
        count, effects = ds * 16 + 0x2100, 0x3E71 * 16 + 0x24D  # (EFFECTS_COUNT; EFFECTS_BASE, 10 bytes each)
        segment = image // 16 + symbols["TAIL_PARAS"]
        for owner, effect, barred in ((striker, 69, True), (striker, 70, True), (striker, 35, True),
                                      (striker, 9, False), (striker + 1, 70, False)):
            cpu = Uc(UC_ARCH_X86, UC_MODE_16)
            cpu.mem_map(0, 0x100000)
            cpu.mem_write(image, exe[16 * struct.unpack_from("<H", exe, 8)[0]:])
            cpu.mem_write(count, struct.pack("<H", 1))
            cpu.mem_write(effects, struct.pack("<HHHB3x", owner, 0, 0, effect))
            cpu.mem_write(0x90700, struct.pack("<H", 0xFFF0))
            for register, value in ((reg.UC_X86_REG_CS, segment), (reg.UC_X86_REG_DS, ds),
                                    (reg.UC_X86_REG_SS, 0x9000), (reg.UC_X86_REG_SP, 0x700),
                                    (reg.UC_X86_REG_AX, 0x1234), (reg.UC_X86_REG_CX, 0x5678),
                                    (reg.UC_X86_REG_DI, striker)):
                cpu.reg_write(register, value)
            cpu.emu_start(image + symbols["aoo_barred"], segment * 16 + 0xFFF0, count=1000)
            self.assertEqual(bool(cpu.reg_read(reg.UC_X86_REG_EFLAGS) & 0x40), barred, (owner, effect))
            self.assertEqual((cpu.reg_read(reg.UC_X86_REG_AX), cpu.reg_read(reg.UC_X86_REG_CX)), (0x1234, 0x5678))
