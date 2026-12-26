"""Wake of the Ravager's table of darker colours (DSCLOG2's DARK) is the area's the party is in: after a move
the shade beside walls was drawn through the last area's, as pink specks, until the party walked."""
import shutil
import struct
import unittest
from pathlib import Path

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_INSN, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from test_dsclog_drawing import DOS, build

IMAGE, GAME, FAR, STACK, BACK = 0x10000, 0x5000, 0x7000, 0x9000, 0xFFF0
TICKS, REGION = 0x046C, 0x140C


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class AreaShadeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe, cls.symbols = build(str(Path(DOS) / "dsclog2.asm"))

    def setUp(self):
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.cpu.mem_map(0, 0x100000)
        self.cpu.mem_write(IMAGE, self.exe[16 * struct.unpack_from("<H", self.exe, 8)[0]:])
        self.cpu.mem_write(IMAGE + self.symbols["ws_build"], b"\xc3")  # (the colours' search itself left out)
        self.cpu.mem_write(IMAGE + self.symbols["pointer_ds"], struct.pack("<H", GAME))
        self.at = 0
        self.palette = [(20 + i % 40, i % 64, 30) for i in range(256)]
        self.cpu.hook_add(UC_HOOK_INSN, self.read, None, 1, 0, reg.UC_X86_INS_IN)
        self.cpu.hook_add(UC_HOOK_INSN, self.out, None, 1, 0, reg.UC_X86_INS_OUT)

    def out(self, _uc, port, _size, value, _data):
        if port == 0x3C7:
            self.at = value * 3

    def read(self, _uc, _port, _size, _data):
        self.at += 1
        return self.palette[(self.at - 1) // 3][(self.at - 1) % 3]

    def word(self, name, size=2):
        return int.from_bytes(self.cpu.mem_read(IMAGE + self.symbols[name], size), "little")

    def look(self, region, ticks):
        """DARK_CHECK in REGION at TICKS: the times DARK was made, whether it may be used, a redraw asked for."""
        self.cpu.mem_write(GAME * 16 + REGION, struct.pack("<H", region))
        self.cpu.mem_write(TICKS, struct.pack("<H", ticks))
        self.cpu.mem_write(IMAGE + self.symbols["view_redraw"], bytes(2))
        self.cpu.mem_write(STACK * 16 + 0x700, struct.pack("<H", BACK))
        for register, value in ((reg.UC_X86_REG_CS, IMAGE // 16), (reg.UC_X86_REG_DS, GAME), (reg.UC_X86_REG_FS, FAR),
                                (reg.UC_X86_REG_SS, STACK), (reg.UC_X86_REG_SP, 0x700)):
            self.cpu.reg_write(register, value)
        self.cpu.emu_start(IMAGE + self.symbols["dark_check"], IMAGE + BACK, count=100000)
        self.assertEqual(self.cpu.reg_read(reg.UC_X86_REG_IP), BACK)
        self.assertEqual(self.cpu.reg_read(reg.UC_X86_REG_DS), GAME)
        return self.word("dark_builds"), self.word("dark_ready", 1), self.word("view_redraw")

    def test_a_new_area_at_once(self):
        """Its palette already in, and the last look a moment ago: made again, and the view drawn again."""
        self.assertEqual(self.look(1, 100), (1, 1, 1))
        self.palette = [(b, g, r) for r, g, b in self.palette]
        self.assertEqual(self.look(1, 101), (1, 1, 0))  # (the same area: a second between looks)
        self.assertEqual(self.look(2, 102), (2, 1, 1))

    def test_a_new_area_in_the_dark(self):
        """No shade while the screen is dark, not the last area's; made at the first look with the palette in."""
        self.look(1, 100)
        lit, self.palette = self.palette, [(0, 0, 0)] * 256
        self.assertEqual(self.look(2, 101), (1, 0, 0))
        self.palette = lit
        self.assertEqual(self.look(2, 102), (2, 1, 1))

    def test_a_fade_in_the_same_area(self):
        lit = self.palette
        self.look(1, 100)
        self.palette = [(0, 0, 0)] * 256
        self.assertEqual(self.look(1, 200), (1, 1, 0))
        self.palette = lit
        self.assertEqual(self.look(1, 300), (1, 1, 0))

    def test_colours_turned_round(self):
        """The mosaic museum turns 32-36 round, past the 1-31 every area does: DARK isn't made for each turn."""
        self.look(1, 100)
        self.palette[32:37] = self.palette[33:37] + self.palette[32:33]
        self.assertEqual(self.look(1, 200), (1, 1, 0))
        self.palette[5] = (63, 63, 63)
        self.assertEqual(self.look(1, 300), (1, 1, 0))
        self.palette[100] = (63, 0, 0)
        self.assertEqual(self.look(1, 400), (2, 1, 1))


if __name__ == "__main__":
    unittest.main()
