"""The search for what is under the pointer passes by a dead companion the game doesn't draw (both games'
"fallen_no_click"), run in an emulator from the games' own files."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

SL_EXE = os.environ.get("DSUN_EXE") or os.path.join(os.environ.get("DSUN_SL") or "/tmp/playtest/inst", "DSUN.EXE")
WOTR_EXE = os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")
CS, DS, SS, LIST = 0x2000, 0x7000, 0x9000, 0xA000
UNDRAWN, WALK, LOOK, SPELL = 0x10, 1, 2, 3
NOTHING = 0xFFFF


class FallenNoClick:
    def find(self, entries, pointer=(110, 110), mode=WALK, mended=True):
        """What the search finds: ENTRIES the draw list, back to front, each (thing, flags, x, top, width, height). A
        picture's own dot is not asked: the test of it, and the loading of a picture, are answered yes."""
        with open(self.EXE, "rb") as f:
            data = bytearray(f.read())
        patch = next(p for p in self.PATCHES if p.name == "fallen_no_click")
        self.assertEqual(data[patch.offset:patch.offset + len(patch.original)], patch.original)
        if mended:
            data[patch.offset:patch.offset + len(patch.original)] = patch.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x110000)
        mu.mem_write(CS * 16, bytes(data[self.BASE:self.BASE + 0x1000]))
        mu.mem_write(CS * 16 + (self.BOUNDS - self.BASE & 0xFFFF), b"\xcb")  # (the drawn part of the map: left wide, below)
        def word(at, *values):
            mu.mem_write(DS * 16 + at, struct.pack("<%dh" % len(values), *values))
        word(self.POINTER, 0x40, LIST - 0x10000)
        word(self.COUNT, len(entries))
        word(self.FIRST, 0)
        word(self.LEFTMOST, -30000)
        word(self.RIGHTMOST, 30000)
        word(self.TEST, 1)
        word(self.MODE, mode)
        for i, (thing, flags, x, top, width, height) in enumerate(entries):
            mu.mem_write(LIST * 16 + 0x40 + 8 * i, struct.pack("<hhBBh", x, top, 0, flags, thing))
            rec = bytearray(self.SIZE)
            rec[0] = 0x10
            struct.pack_into("<hhh", rec, 1, i, x, top)
            struct.pack_into("<h", rec, self.PICTURE, 7)
            rec[self.PICTURE + 3], rec[self.PICTURE + 4] = width, height
            mu.mem_write(DS * 16 + self.THINGS + thing * self.SIZE, bytes(rec))
        for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_SP, 0x800)):
            mu.reg_write(reg, value)
        mu.mem_write(SS * 16 + 0x800, struct.pack("<HHhhhh", 0, 0, 0, 0, *pointer))
        done = []

        def step(uc, address, _size, _):
            at = address - CS * 16 + self.BASE
            if at == self.PICTURED:  # (its picture is asked: a dot there)
                frame = uc.reg_read(r.UC_X86_REG_BP)
                off, seg = struct.unpack("<HH", uc.mem_read(SS * 16 + frame - 4, 4))
                done.append(struct.unpack("<H", uc.mem_read(seg * 16 + off + 6, 2))[0])
                uc.emu_stop()
            elif at == self.END:
                done.append(uc.reg_read(r.UC_X86_REG_AX))
                uc.emu_stop()
        mu.hook_add(UC_HOOK_CODE, step)
        mu.emu_start(CS * 16 + self.START - self.BASE, 0, count=4000)
        return done[0]

    CITLALI, FALLEN = (28, 0x0F, 100, 100, 20, 40), (2, 0x9F, 90, 95, 46, 49)

    def test_who_stands_behind_the_dead(self):
        self.assertEqual(self.find([self.CITLALI, self.FALLEN], mended=False), 2)
        for mode in (WALK, LOOK, 4):
            self.assertEqual(self.find([self.CITLALI, self.FALLEN], mode=mode), 28)

    def test_the_dead_alone(self):
        self.assertEqual(self.find([self.FALLEN]), NOTHING)
        self.assertEqual(self.find([self.CITLALI, self.FALLEN], mode=SPELL), 2)  # (Raise Dead)

    def test_the_living_as_before(self):
        front = (3, 0x8F, 90, 95, 46, 49)
        for mended in (False, True):
            for entries, pointer, found in (([self.CITLALI, front], (110, 110), 3), ([front, self.CITLALI], (110, 110), 28),
                                            ([front], (90, 95), 3), ([front], (136, 144), 3), ([front], (137, 120), NOTHING),
                                            ([front], (89, 120), NOTHING), ([front], (110, 94), NOTHING),
                                            ([front], (110, 145), NOTHING)):
                self.assertEqual(self.find(entries, pointer, mended=mended), found, (entries, pointer, mended))


@unittest.skipUnless(Uc and os.path.isfile(SL_EXE), "Unicorn or Shattered Lands' files not here")
class ShatteredLandsTests(FallenNoClick, unittest.TestCase):
    EXE, PATCHES, BASE = SL_EXE, gamepatch.PATCHES, 0x25800
    START, END, PICTURED, BOUNDS = 0x25B52, 0x25D14, 0x25C5A, 0x23773
    POINTER, COUNT, FIRST, LEFTMOST, RIGHTMOST = 0x6690, 0x57C8, 0x57CA, 0x574A, 0x5746
    TEST, MODE, THINGS, SIZE, PICTURE = 0x1F82, 0x11B8, 0x6694, 32, 0x0F


@unittest.skipUnless(Uc and os.path.isfile(WOTR_EXE), "Unicorn or Wake of the Ravager's files not here")
class RavagerTests(FallenNoClick, unittest.TestCase):
    EXE, PATCHES, BASE = WOTR_EXE, ravager.PATCHES, 0x29800
    START, END, PICTURED, BOUNDS = 0x29DBD, 0x2A1A3, 0x29EFD, 0x2700A
    POINTER, COUNT, FIRST, LEFTMOST, RIGHTMOST = 0x67B7, 0x656F, 0x6571, 0x6569, 0x6565
    TEST, MODE, THINGS, SIZE, PICTURE = 0x265C, 0x1440, 0x67BB, 37, 0x10


if __name__ == "__main__":
    unittest.main()
