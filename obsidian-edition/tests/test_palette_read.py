"""The helpers' reads of the palette (dos/shared_routines.inc, DAC_READ). Both games turn their moving
colours round from the timer: that reads colours through the same port and leaves the card's read index
at the end of its own. A helper's read that such a tick breaks into has to go on at its own colour."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
CODE, BUFFER, STOP = 0x1000, 0x4000, 0x1F00
CYCLED_END = 32  # (the colour after the last one the games move)
IF = 0x200


class Palette:
    """The card's read index, and 768 values that differ from place to place."""

    def __init__(self):
        self.values = bytes((i * 7 + i // 64) & 63 for i in range(768))
        self.at = 0

    def out(self, _uc, port, _size, value, _data):
        if port == 0x3C7:
            self.at = value * 3

    def read(self, _uc, port, _size, _data):
        assert port == 0x3C9
        value = self.values[self.at]
        self.at = (self.at + 1) % 768
        return value


@unittest.skipUnless(shutil.which("nasm"), "needs nasm")
class PaletteReadTests(unittest.TestCase):

    def run_read(self, body, tick_every):
        """What BODY leaves in the buffer, a timer tick after every TICK_EVERY instructions it is let in at."""
        from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INSN, UC_MODE_16, Uc
        from unicorn.x86_const import (UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_DI, UC_X86_REG_EFLAGS, UC_X86_REG_SP)
        with tempfile.TemporaryDirectory() as tmp:
            source, out = os.path.join(tmp, "read.asm"), os.path.join(tmp, "read.bin")
            with open(source, "w") as f:
                f.write(f'bits 16\ncpu 386\norg {CODE}\n%include "shared_routines.inc"\n{body}\n jmp {STOP}\n')
            subprocess.run(["nasm", "-f", "bin", "-I", DOS + "/", "-o", out, source], check=True)
            with open(out, "rb") as f:
                code = f.read()
        mu, palette, steps = Uc(UC_ARCH_X86, UC_MODE_16), Palette(), [0, 0]
        mu.mem_map(0, 0x10000)
        mu.mem_write(CODE, code)
        mu.reg_write(UC_X86_REG_SP, 0x9000)
        mu.reg_write(UC_X86_REG_DI, BUFFER)
        mu.reg_write(UC_X86_REG_EFLAGS, IF | 2)

        def step(uc, _address, _size, _data):
            steps[0] += 1
            if steps[0] >= tick_every and uc.reg_read(UC_X86_REG_EFLAGS) & IF:
                steps[0] = 0
                steps[1] += 1
                palette.at = CYCLED_END * 3
        mu.hook_add(UC_HOOK_CODE, step)
        mu.hook_add(UC_HOOK_INSN, palette.read, None, 1, 0, UC_X86_INS_IN)
        mu.hook_add(UC_HOOK_INSN, palette.out, None, 1, 0, UC_X86_INS_OUT)
        mu.emu_start(CODE, STOP, count=100000)
        self.assertTrue(steps[1] or tick_every > 100000)
        self.assertTrue(mu.reg_read(UC_X86_REG_EFLAGS) & IF)
        return bytes(mu.mem_read(BUFFER, 768)), palette.values

    def test_the_whole_palette(self):
        got, want = self.run_read("DAC_READ", 10**9)
        self.assertEqual(got, want)

    def test_a_tick_in_the_middle(self):
        for every in (1, 5, 97, 1000):
            with self.subTest(every=every):
                got, want = self.run_read("DAC_READ", every)
                self.assertEqual(got, want)

    def test_the_plain_read_went_wrong(self):
        """(the control: the run of 768 the helpers had, and the tick this test makes)"""
        got, want = self.run_read("mov dx, 0x3C7\nxor al, al\nout dx, al\nmov dx, 0x3C9\nmov cx, 768\n"
                                  ".r: in al, dx\nstosb\nloop .r", 1500)
        self.assertNotEqual(got, want)

    def test_every_read_is_guarded(self):
        """Each place a helper sets the read index has interrupts off, and reads one colour."""
        found = 0
        for name in ("dsclog.asm", "dsclog2.asm", "shared_routines.inc"):
            with open(os.path.join(DOS, name)) as f:
                lines = [re.sub(r";.*", "", line).strip() for line in f]
            lines = [line for line in lines if line]
            for i, line in enumerate(lines):
                if re.search(r"\bmov\s+dx,\s*0x3C7\b", line, re.I):
                    found += 1
                    where = f"{name}: {line} after {lines[i - 1]!r}"
                    self.assertEqual(lines[i - 1], "cli", where)
                    rest = lines[i + 1:lines.index("popf", i)]
                    self.assertEqual(sum(part in ("insb", "in al, dx") for part in rest), 3, where)
        self.assertEqual(found, 2)


if __name__ == "__main__":
    unittest.main()
