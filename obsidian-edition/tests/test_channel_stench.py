"""Wake of the Ravager: Channel Stench's cloud leaves out the priest who breathes it (ravager's stench_* patches). The game's
two routines run on an emulated processor, patched and as they were (the game's own program wanted: DSUN_WOTR)."""
import os
import shutil
import struct
import subprocess
import tempfile
import unittest

try:
    import unicorn
    from unicorn import x86_const as r
except ImportError:
    unicorn = None

from dsloader import ravager

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(os.environ.get("DSUN_WOTR", ""), "DSUN.EXE")
PARTS = (("stench_breather", 1), ("stench_ask", 2), ("stench_spared", 3))
OVERLAY = 0x70000                           # (the file's place of CS:0 as the addresses below count it)
CODE, AREAS, DATA, STACK, BP = 0x1000, 0x3D0, 0x4000, 0x5000, 0x800
TOUCHED = 0x7F598                           # (what an area does to a creature in it)
DOES = {0xF6DC: 4, 0xF409: 3, 0xF539: 3, 0xF77E: 4, 0xF798: 2}  # (the routines it calls, and their words)
PLACED, PIECES, INSTANT, PLACED_END = 0x7EA6E, 0xEAE1, 0x03CA, 0x7EADE
STENCH, TABLE = 0x43, 0x475C6 - 0x43 * 18


class SourceTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("nasm"), "needs nasm")
    def test_built_from_the_source(self):
        for name, part in PARTS:
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "part.bin")
                subprocess.run(["nasm", "-f", "bin", f"-DPART={part}", "-o", out, "rav_stench.asm"], check=True,
                               cwd=os.path.join(HERE, "dos"))
                with open(out, "rb") as f:
                    self.assertEqual(f.read(), next(p for p in ravager.PATCHES if p.name == name).replacement)


@unittest.skipIf(unicorn is None or not os.path.isfile(EXE), "needs unicorn and the game's program (DSUN_WOTR)")
class StenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(EXE, "rb") as f:
            cls.exe = f.read()

    def machine(self, patched):
        exe = bytearray(self.exe)
        for p in ravager.PATCHES:
            if p.name.startswith("area_holds") or patched and p.name.startswith("stench_"):
                self.assertEqual(bytes(exe[p.offset:p.offset + len(p.original)]), p.original)
                exe[p.offset:p.offset + len(p.original)] = p.replacement
        mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        mu.mem_map(0, 0x110000)
        mu.mem_write(AREAS * 16, self.exe[TABLE:TABLE + 112 * 18])
        mu.mem_write(CODE * 16, bytes(exe[OVERLAY:OVERLAY + 0xFFFF]))
        for at in (*DOES, PIECES, INSTANT):     # (the routines they call: a RETF)
            mu.mem_write(CODE * 16 + at, b"\xcb")
        mu.mem_write((DATA - 0xBD0) * 16 + 0x19, b"\1\0")  # (a fight on: the areas hold)
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_DS, DATA), (r.UC_X86_REG_SS, STACK),
                           (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_SI, 0x111), (r.UC_X86_REG_DI, 0x222)):
            mu.reg_write(reg, value)
        return mu

    def words(self, mu, at, count):
        return struct.unpack(f"<{count}H", mu.mem_read(STACK * 16 + at, 2 * count))

    def touched(self, area, creature, kind, call, flag, patched=True, level=20):
        """The routine called and its words (bytes where it reads bytes), None for nothing done."""
        mu, sp, does = self.machine(patched), 0x700, []
        mu.mem_write(STACK * 16 + sp, struct.pack("<8H", 0xEEEE, CODE, creature, area, level, kind, call, flag))

        def look(uc, address, size, _):
            ip = address - CODE * 16
            if ip == 0xEEEE:
                uc.emu_stop()
            elif ip in DOES:
                got = self.words(uc, uc.reg_read(r.UC_X86_REG_SP) + 4, DOES[ip])
                bytes_from = 2 if DOES[ip] != 3 else 1
                does.append((ip,) + tuple(w if n < bytes_from else w & 0xFF for n, w in enumerate(got)))
                uc.reg_write(r.UC_X86_REG_CX, 0x77)
        mu.hook_add(unicorn.UC_HOOK_CODE, look)
        mu.reg_write(r.UC_X86_REG_SP, sp)
        mu.emu_start(CODE * 16 + TOUCHED - OVERLAY, 0, count=400)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BP), mu.reg_read(r.UC_X86_REG_SI),
                          mu.reg_read(r.UC_X86_REG_DI)), (sp + 4, BP, 0x111, 0x222))
        return does

    def test_everything_else_as_the_game(self):
        for area in list(range(112)) + [0xFF, 0xFFFF]:
            for creature in (0, 3, 4, 30):
                for call in (0, 1, 2):
                    for flag in (0, 1):
                        had = self.touched(area, creature, 2, call, flag, False)
                        self.assertEqual(self.touched(area, creature, 2, call, flag), had, (area, creature, call, flag))

    def test_the_breather_is_spared(self):
        for member in range(4):
            for call, flag in ((0, 0), (1, 0), (1, 1)):
                for creature in (0, 1, 2, 3, 4, 7, 30, 0x100 + member):
                    does = self.touched(STENCH, creature, 4 + member, call, flag)
                    if creature == member:
                        self.assertEqual(does, [])
                    else:                   # (a priest's again: the kind 2)
                        self.assertEqual(does, self.touched(STENCH, creature, 2, call, flag, False))
        self.assertTrue(self.touched(STENCH, 1, 2, 0, 0))

    def placed(self, area, turn, kind, patched=True):
        """Where the area's pieces are asked for and with what words."""
        mu, got = self.machine(patched), []
        entry = area * 18
        for at, value in ((-0x0A, AREAS), (-0x0C, entry), (-6, DATA), (-8, 0x3000), (0x0A, kind), (8, 20), (0x10, 0x1234),
                          (0x12, 0x5678), (-4, 60), (-2, 0)):
            mu.mem_write(STACK * 16 + BP + at, struct.pack("<H", value))
        mu.mem_write(DATA * 16 + 0x3017, bytes([area]))
        mu.mem_write(DATA * 16 + 0x426D, struct.pack("<H", turn))

        def look(uc, address, size, _):
            ip = address - CODE * 16
            if ip in (PIECES, INSTANT):
                count = 11 if ip == PIECES else 6
                words = list(self.words(uc, uc.reg_read(r.UC_X86_REG_SP) + 4, count))
                for n in ((8, 9, 10) if ip == PIECES else (5,)):
                    words[n] &= 0xFF
                got.append((ip, words))
        mu.hook_add(unicorn.UC_HOOK_CODE, look)
        mu.reg_write(r.UC_X86_REG_SP, 0x300)
        mu.emu_start(CODE * 16 + PLACED - OVERLAY, CODE * 16 + PLACED_END - OVERLAY, count=200)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x300)
        return got

    def test_the_pieces_keep_the_member(self):
        for area in range(112):
            for turn in (0, 3, 4, 46, 0xFFFF):
                had, now = self.placed(area, turn, 2, False), self.placed(area, turn, 2)
                self.assertEqual(len(had), 1)
                if area == STENCH and turn < 4:
                    self.assertEqual(now[0][1][10], 4 + turn)
                    now[0][1][10] = 2
                self.assertEqual(now, had, (area, turn))


if __name__ == "__main__":
    unittest.main()
