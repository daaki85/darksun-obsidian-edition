"""A class clicked on and off on the creation screen gives no points (SHARED_rl_roll, in both helpers): what its
least scores added to a score and to the die's total goes back at the next change of class (2026-12-27)."""

import os
import shutil
import struct
import subprocess
import tempfile
import unittest

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as x86
except ImportError:
    Uc = None

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
CODE, CREATURE, STACK = 0x1000, 0x3000, 0x4000
# the game's loop (DSUN.EXE 6591Bh, the sequel's 6D52Dh): the old score, raised to the class's least (LEASTS), stored
# by the INT; DI (the sequel's [BP+6]) 1 a roll, the new scores then in ROLLED
SOURCE = """bits 16
%include "shared_routines.inc"
start:  xor si, si
.each:  mov bx, si
        mov al, [es:bx + {at}]
        mov ah, [cs:leasts + si]
        cmp byte [bp + 6], 0
        je .kept
        mov al, [cs:rolled + si]
.kept:  cmp al, ah
        jae .got
        mov al, ah
.got:   pushf
        push cs
        call rl_roll
        inc si
        cmp si, 6
        jl .each
        hlt
rl_roll:
        SHARED_rl_roll {at}, {{{roll}}}
rl_total:
        push ax
        push bx
        xor ax, ax
        xor dx, dx
        xor bx, bx
.add:   mov al, [es:bx + {at}]
        add dx, ax
        inc bx
        cmp bx, 6
        jb .add
        pop bx
        pop ax
        ret
        align 16
leasts   times 6 db 0
rolled   times 6 db 0
rl_pool  dw 0
rl_extra times 6 db 0
rl_lent  db 0
"""
STATE = 6 + 6 + 2 + 6 + 1
NONE, DRUID, GLADIATOR, RANGER = (0,) * 6, (0, 0, 0, 0, 12, 15), (13, 12, 15, 0, 0, 0), (13, 13, 14, 0, 14, 0)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class ClassLeastTests(unittest.TestCase):
    def games(self):
        for at, roll in ((0x22, "or di, di"), (0x19, "cmp byte [bp + 6], 0")):
            with tempfile.TemporaryDirectory() as tmp:
                src, out = os.path.join(tmp, "t.asm"), os.path.join(tmp, "t.bin")
                with open(src, "w") as f:
                    f.write(SOURCE.format(at=at, roll=roll))
                subprocess.run(["nasm", "-f", "bin", "-I", DOS + "/", "-o", out, src], check=True)
                with open(out, "rb") as f:
                    code = f.read()
            self.mu, self.at, self.data = Uc(UC_ARCH_X86, UC_MODE_16), at, CODE * 16 + len(code) - STATE
            self.mu.mem_map(0, 0x100000)
            self.mu.mem_write(CODE * 16, code)
            with self.subTest(at=at):
                yield

    def pick(self, leasts, rolled=None):
        """The classes changed to ones with LEASTS, or the die pressed (ROLLED): (scores, the most)."""
        mu = self.mu
        mu.mem_write(self.data, bytes(leasts) + bytes(rolled or NONE))
        for reg, value in (("CS", CODE), ("SS", STACK), ("ES", CREATURE), ("SP", 0x800), ("BP", 0x900),
                           ("DI", int(bool(rolled)))):
            mu.reg_write(getattr(x86, "UC_X86_REG_" + reg), value)
        mu.mem_write(STACK * 16 + 0x906, bytes((int(bool(rolled)),)))
        mu.emu_start(CODE * 16, 0, count=5000)
        self.assertEqual(mu.reg_read(x86.UC_X86_REG_SI), 6)
        self.assertEqual(mu.reg_read(x86.UC_X86_REG_SP), 0x800)
        return self.scores(), struct.unpack("<H", mu.mem_read(self.data + 12, 2))[0]

    def scores(self):
        return tuple(self.mu.mem_read(CREATURE * 16 + self.at, 6))

    def click(self, score, by):
        at = CREATURE * 16 + self.at + score
        self.mu.mem_write(at, bytes((self.mu.mem_read(at, 1)[0] + by,)))

    ROLL = (14, 11, 16, 9, 10, 8)  # (68)

    def test_on_and_off(self):
        for _ in self.games():
            self.assertEqual(self.pick(NONE, self.ROLL), (self.ROLL, 68))
            for _ in range(3):
                self.assertEqual(self.pick(DRUID), ((14, 11, 16, 9, 12, 15), 77))
                self.assertEqual(self.pick(NONE), (self.ROLL, 68))

    def test_from_class_to_class(self):
        for _ in self.games():
            self.pick(NONE, self.ROLL)
            self.pick(DRUID)
            self.assertEqual(self.pick(RANGER), ((14, 13, 16, 9, 14, 8), 74))
            self.assertEqual(self.pick(GLADIATOR), ((14, 12, 16, 9, 10, 8), 69))
            self.assertEqual(self.pick(NONE), (self.ROLL, 68))

    def test_clicks_between_stay(self):
        """A point moved while the class is on stays moved; points to spare fill a least first, as before."""
        for _ in self.games():
            self.pick(NONE, self.ROLL)
            self.pick(DRUID)
            self.click(0, -1)
            self.click(5, 1)
            self.assertEqual(self.pick(NONE), ((13, 11, 16, 9, 10, 9), 68))
            self.click(2, -4)
            self.assertEqual(self.pick(DRUID), ((13, 11, 12, 9, 12, 15), 72))
            self.assertEqual(self.pick(NONE), ((13, 11, 12, 9, 10, 9), 68))

    def test_a_roll_forgets(self):
        for _ in self.games():
            self.pick(NONE, self.ROLL)
            self.pick(DRUID)
            rolled = (15, 15, 15, 15, 15, 16)
            self.assertEqual(self.pick(DRUID, rolled), (rolled, 91))
            self.assertEqual(self.pick(NONE), (rolled, 91))


if __name__ == "__main__":
    unittest.main()
