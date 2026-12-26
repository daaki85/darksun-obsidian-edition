"""The games' keyboard interrupt with a second one inside it (gamepatch and ravager "keys_once"): the game's
own code run in the emulator, a key arriving between the first one's look for a key and its read."""

import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_INTR, UC_MODE_16, Uc
    from unicorn import x86_const as x86
except ImportError:
    Uc = None

GAMES = {"DSUN_SL": (gamepatch.PATCHES, 0x35608), "DSUN_WOTR": (ravager.PATCHES, 0x39E1E)}
START, SIZE = 9, 0xAC  # (the handler's start before the guard's test; its length)
CODE, DS, STACK, CALLER = 0x1000, 0x3000, 0x5000, 0x7000  # segments
ENTRY = 0xB5  # where the handler is in its segment, both games
CF, ZF = 1, 0x40


class Keyboard:
    """The handler with KEYS in the BIOS's buffer as it starts and LATE's put there, with a keyboard interrupt of
    their own, as it has just seen the first: the keys handed to the game, and whether a read waited for ever."""

    def __init__(self, code, keys, late):
        self.buffer, self.late, self.waits = list(keys), list(late), False
        self.uc = uc = Uc(UC_ARCH_X86, UC_MODE_16)
        uc.mem_map(0, 0x100000)
        code = bytearray(code)
        at = code.index(b"\x9A")  # (the call that hands the event on: a far return in its place)
        self.event = struct.unpack_from("<HH", code, at + 1)
        struct.pack_into("<HH", code, at + 1, 0, CALLER)
        old = struct.unpack_from("<H", code, code.index(b"\x2E\xFF\x1E") + 3)[0]
        on = struct.unpack_from("<H", code, code.index(b"\x80\x3E") + 2)[0]
        struct.pack_into("<H", code, code.index(b"\xB8") + 1, DS)
        uc.mem_write(CODE * 16 + ENTRY, bytes(code))
        uc.mem_write(CODE * 16 + 0x11, b"\xCB")  # (the shifts asked: no answer needed)
        uc.mem_write(CODE * 16 + old, struct.pack("<HH", 0x10, CALLER))  # (the interrupt it hooked)
        uc.mem_write(CALLER * 16, b"\xCB" + bytes(15) + b"\xCF")
        uc.mem_write(DS * 16 + on, b"\x01")
        self.taken = []
        uc.hook_add(UC_HOOK_INTR, self.interrupt)
        for reg, value in ((x86.UC_X86_REG_CS, CALLER), (x86.UC_X86_REG_SS, STACK), (x86.UC_X86_REG_SP, 0x8000)):
            uc.reg_write(reg, value)
        self.enter(CALLER, 0x20)
        uc.emu_start(CODE * 16 + ENTRY, CALLER * 16 + 0x20, count=20000)

    def enter(self, cs, ip):
        """A keyboard interrupt, the way back CS:IP."""
        uc = self.uc
        sp = uc.reg_read(x86.UC_X86_REG_SP) - 6
        uc.mem_write(STACK * 16 + sp, struct.pack("<HHH", ip, cs, uc.reg_read(x86.UC_X86_REG_EFLAGS) & 0xFFFF))
        for reg, value in ((x86.UC_X86_REG_SP, sp), (x86.UC_X86_REG_CS, CODE), (x86.UC_X86_REG_IP, ENTRY)):
            uc.reg_write(reg, value)

    def interrupt(self, uc, number, _):
        assert number == 0x16, hex(number)
        ax = uc.reg_read(x86.UC_X86_REG_AX)
        flags = uc.reg_read(x86.UC_X86_REG_EFLAGS) & ~ZF
        if ax >> 8 == 2:
            uc.reg_write(x86.UC_X86_REG_AX, ax & 0xFF00)  # (no shift held, as before)
        elif ax >> 8 == 1:
            uc.reg_write(x86.UC_X86_REG_EFLAGS, flags | (0 if self.buffer else ZF))
            if self.buffer:
                uc.reg_write(x86.UC_X86_REG_AX, self.buffer[0])
                if self.late:
                    self.buffer, self.late = self.buffer + self.late, []
                    self.enter(uc.reg_read(x86.UC_X86_REG_CS), uc.reg_read(x86.UC_X86_REG_IP))
        elif self.buffer:
            self.taken.append(self.buffer[0])
            uc.reg_write(x86.UC_X86_REG_AX, self.buffer.pop(0))
        else:
            self.waits = True
            uc.emu_stop()


@unittest.skipUnless(Uc, "needs unicorn")
class KeysOnce(unittest.TestCase):
    def test_a_second_key_leaves_the_first_ones_read_alone(self):
        played = 0
        for variable, (patches, at) in GAMES.items():
            path = os.path.join(os.environ.get(variable, ""), "DSUN.EXE")
            if not os.path.isfile(path):
                continue
            with open(path, "rb") as f:
                f.seek(at - START)
                stock = f.read(SIZE)
            patch = next(p for p in patches if p.name == "keys_once")
            self.assertEqual((patch.offset, stock[START:START + 6]), (at, patch.original), variable)
            fixed = stock[:START] + patch.replacement + stock[START + 6:]
            for keys, late in (([0x1071], []), ([0x1071], [0x1265]), ([0x1071], [0x1265, 0x3920])):
                run = Keyboard(fixed, keys, late)
                self.assertEqual((run.taken, run.waits), (keys + late, False), variable)
            self.assertTrue(Keyboard(stock, [0x1071], [0x1265]).waits)  # (the game's own: for ever)
            played += 1
        if not played:
            self.skipTest("needs a game's files (DSUN_SL, DSUN_WOTR)")


if __name__ == "__main__":
    unittest.main()
