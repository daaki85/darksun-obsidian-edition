"""The sequel's delay and its second way to wait (ravager.py's scene_wait, dos/rav_scene_wait.asm), for the pictures of the
Tarrasque's death: the game's own code, patched and not, run in an emulated CPU with a made-up timer. Needs unicorn and the
game's files (DSUN_WOTR)."""

import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import ravager  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

WOTR = os.environ.get("DSUN_WOTR")
ROOT, DELAY, COUNT = 0x5200, 0x12FA, 0x12BF  # (the resident code's place in the file; the delay; the timer's counter)
CODE, DS, SS, LOOK_US = 0x1000, 0x2000, 0x3000, 20
SITES = (0x89ED4, 0x89FD8, 0x8A050, 0x8A2E2)


@unittest.skipUnless(Uc and WOTR, "needs unicorn and DSUN_WOTR")
class SceneWait(unittest.TestCase):
    def waited(self, argument, patched, load):
        """Microseconds the delay takes with the timer counting from LOAD; the registers a caller keeps are checked."""
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            data = bytearray(f.read())
        patch = next(p for p in ravager.PATCHES if p.name == "scene_wait")
        self.assertEqual(data[patch.offset:patch.offset + len(patch.original)], patch.original)
        if patched:
            data[patch.offset:patch.offset + len(patch.original)] = patch.replacement
        mu, now = Uc(UC_ARCH_X86, UC_MODE_16), [1000]
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16, bytes(data[ROOT:ROOT + 0x3000]))
        mu.mem_write(DS * 16 + 0x3904, struct.pack("<HH", 2386, 0))
        mu.mem_write(SS * 16 + 0x800, struct.pack("<HHH", 0xFFF0, CODE, argument))  # (the way back, far)

        def code(mu, address, size, _):
            now[0] += 1
            mu.mem_write(0x46C, struct.pack("<H", now[0] * 18207 // 10 ** 9 + 0xFFFE & 0xFFFF))  # (18.2 a second)
            if address == CODE * 16 + 0xFFF0:
                mu.emu_stop()
            elif address == CODE * 16 + COUNT:  # (two counts at a time, as the timer does; a look takes LOOK_US)
                now[0] += LOOK_US
                left = load - now[0] * 2386 // 1000 % load
                sp = mu.reg_read(r.UC_X86_REG_SP)
                mu.reg_write(r.UC_X86_REG_AX, ~left & 0xFFFF)
                mu.reg_write(r.UC_X86_REG_BX, ~left & 0xFFFF)
                mu.reg_write(r.UC_X86_REG_SP, sp + 2)
                mu.reg_write(r.UC_X86_REG_IP, struct.unpack("<H", mu.mem_read(SS * 16 + sp, 2))[0])
        mu.hook_add(UC_HOOK_CODE, code)
        keep = {"SI": 0x1111, "DI": 0x2222, "BP": 0x3333, "DS": DS}
        for name, value in dict(keep, CS=CODE, SS=SS, SP=0x800, ES=0).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name), value)
        mu.emu_start(CODE * 16 + DELAY, 0xFFFFF, count=3000000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), 0xFFF0)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x804)
        for name, value in keep.items():
            self.assertEqual(mu.reg_read(getattr(r, "UC_X86_REG_" + name)), value, name)
        return now[0] - 1000

    def test_milliseconds_wait_as_before(self):
        for load in (65536, 1193):
            for ms in (10, 50, 400):
                was, now = (self.waited(ms, patched, load) for patched in (False, True))
                self.assertLess(abs(was - now), 1000 if load == 65536 else 400, (load, ms, was, now))
        self.assertLess(self.waited(400, False, 1193), 20000)  # (the game's own fault: 400 ms over in 15)

    def test_ticks(self):
        for ticks in (1, 4):
            us = self.waited(0x8000 | ticks, True, 1193)
            self.assertTrue((ticks - 1) * 54900 <= us <= ticks * 55000, us)

    def test_the_scenes_wait_four_ticks(self):
        have = {p.offset: p for p in ravager.PATCHES}
        for site in SITES:
            self.assertEqual(have[site].replacement, b"\x68" + struct.pack("<H", 0x8004))

    def test_built_from_its_source(self):
        if not shutil.which("nasm"):
            self.skipTest("needs nasm")
        dos = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "wait")
            subprocess.run(["nasm", "-f", "bin", "-o", out, "rav_scene_wait.asm"], check=True, cwd=dos)
            with open(out, "rb") as f:
                self.assertEqual(f.read(), next(p.replacement for p in ravager.PATCHES if p.name == "scene_wait"))


if __name__ == "__main__":
    unittest.main()
