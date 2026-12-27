"""A new game after RESTART starts with the picture store empty (Shattered Lands; gamepatch's pic_restart).

The last game's pictures kept their slots and their room, and the arena's found none: figures and ground went from the
map (2026-12-27). Run on the game's own code, which needs the game's files (DSUN_SL)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import gamepatch  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

GAME = os.environ.get("DSUN_SL", "")
HEADER = 0x5400                                 # (the code in DSUN.EXE begins there: segment 0 of its far calls)
OPENS, WALLS = 0x1CD5D, 0x24643                 # the map opened anew, its region's number pushed; the routine it calls
DGROUP, STACK, LIST = 0x5000, 0x7000, 0x6000    # (segments of the test's own: the code is given its DS)
TABLE = 0x3E60                                  # the 300 slots' segment, 16 bytes each: +0 the picture's number
SLOTS, THINGS = 0x1F84, 0x1F72                  # DS: the slots taken; the map's things, listed from [6690h]


@unittest.skipUnless(Uc and os.path.exists(os.path.join(GAME, "DSUN.EXE")), "needs unicorn and DSUN_SL")
class RestartTests(unittest.TestCase):
    def opened(self, patched):
        """(the slots taken, the first slot's picture, a thing's slot) as the map's opening comes to its walls."""
        with open(os.path.join(GAME, "DSUN.EXE"), "rb") as f:
            program = bytearray(f.read())
        for p in gamepatch.PATCHES:
            if patched and p.name.startswith("pic_restart"):
                self.assertEqual(program[p.offset:p.offset + len(p.original)], p.original, p.name)
                program[p.offset:p.offset + len(p.original)] = p.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(0, bytes(program[HEADER:HEADER + 0x40000]))
        ds, thing = DGROUP * 16, DGROUP * 16 + 0x6694
        mu.mem_write(ds + 0x117C, struct.pack("<H", 1))
        mu.mem_write(ds + SLOTS, struct.pack("<H", 209))
        mu.mem_write(TABLE * 16, b"\x07\x00".ljust(16, b"\0") * 300)
        mu.mem_write(ds + THINGS, struct.pack("<H", 1))
        mu.mem_write(ds + 0x6690, struct.pack("<HH", 0, LIST))  # (one thing in the list, the first)
        mu.mem_write(LIST * 16, bytes(8))
        mu.mem_write(thing + 0x0F, struct.pack("<H", 12))
        for register, value in ((r.UC_X86_REG_DS, DGROUP), (r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_SP, 0x600),
                                (r.UC_X86_REG_BP, 0x700), (r.UC_X86_REG_CS, 0x1000)):
            mu.reg_write(register, value)
        mu.emu_start(OPENS - HEADER, WALLS - HEADER, count=100000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_CS) * 16 + mu.reg_read(r.UC_X86_REG_IP), WALLS - HEADER)
        sp = STACK * 16 + mu.reg_read(r.UC_X86_REG_SP)
        self.assertEqual(struct.unpack("<HHH", mu.mem_read(sp, 6))[2], 1)       # (the region's number, for the walls)
        return tuple(struct.unpack("<H", mu.mem_read(at, 2))[0] for at in (ds + SLOTS, TABLE * 16, thing + 0x0F))

    def test_the_last_games_pictures_are_let_go(self):
        self.assertEqual(self.opened(False), (209, 7, 12))
        self.assertEqual(self.opened(True), (0, 0xFFFF, 0xFFFF))


if __name__ == "__main__":
    unittest.main()
