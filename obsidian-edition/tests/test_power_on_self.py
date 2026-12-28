"""A creature's psionic power that isn't an attack is its own (gamepatch's and ravager's power_on_self): the computer
aimed every power at a foe. The routine runs in the emulator, the game's and ours, for each power."""

import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    import unicorn
    from unicorn import x86_const as r
except ImportError:
    unicorn = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE, DS, ES, SS, SP, BP = 0x1000, 0x4000, 0x6000, 0x8000, 0x700, 0x800
USER, FOE = 7, 2
PLACES = {USER: (0x1230, 0x0450), FOE: (0x0780, 0x1010)}
ATTACKS = {0, 1, 2, 3, 4, 8, 20, 21, 22, 25, 26, 31}  # (Detonate to Control Body, Life Draining, ... Psionic Blast)


class Sl:
    patches, source, places, size, listed, power = gamepatch.PATCHES, "power_on_self.asm", 0x669D, 32, 0x1C, BP - 4
    clear, call = (0x20, 0xA4), bytes.fromhex("9aa400200083c40c0bc07403e9c300")
    span = bytes.fromhex("8bdfc1e3058b879f66c1e804508bdfc1e3058b879d66c1e804508bdec1e3058b879f66c1e804508bdec1e305"
                         "8b879d66c1e80450")

    def target(mu):
        return mu.reg_read(r.UC_X86_REG_DI)


class Wake:
    patches, source, places, size, listed, power = ravager.PATCHES, "rav_power_on_self.asm", 0x67C5, 0x25, 0, BP - 2
    clear, call = (0x40, 0xA4), bytes.fromhex("9aa400400083c40c0bc07403e9e400")

    def target(mu):
        return struct.unpack("<H", mu.mem_read(SS * 16 + BP + 8, 2))[0]


def code(which, side):
    """From the power drawn to the distance's call: the first patch, the clear line's call and test, and the rest."""
    parts = {p.name: getattr(p, side) for p in which.patches}
    return parts["power_on_self"] + which.call + parts.get("power_on_self_far", getattr(which, "span", b""))


class PowerOnSelfTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("nasm"), "needs nasm")
    def test_built_from_the_source(self):
        for which in (Sl, Wake):
            with self.subTest(which.source), tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "power.bin")
                subprocess.run(["nasm", "-f", "bin", "-o", out, which.source], check=True, cwd=os.path.join(HERE, "dos"))
                with open(out, "rb") as f:
                    built = f.read()
                self.assertEqual(built, code(which, "replacement")[:len(built)])

    def test_the_rest_is_the_games(self):
        """What the test puts between and after the patches is in the program itself."""
        for which, variable in ((Sl, "DSUN_SL"), (Wake, "DSUN_WOTR")):
            exe = os.path.join(os.environ.get(variable, ""), "DSUN.EXE")
            if os.path.isfile(exe):
                with open(exe, "rb") as f:
                    self.assertIn(code(which, "original"), f.read())

    def run_code(self, which, side, power):
        """The target after, the power kept, what the clear line's and the distance's calls are given, SP and the user."""
        mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        mu.mem_map(0, 0x100000)
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_ES, ES), (r.UC_X86_REG_SS, SS),
                           (r.UC_X86_REG_SP, SP), (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_BX, 0x100),
                           (r.UC_X86_REG_SI, USER), (r.UC_X86_REG_DI, FOE), (r.UC_X86_REG_ECX, 0xFFFFFFFF)):
            mu.reg_write(reg, value)
        text = code(which, side)
        mu.mem_write(CODE * 16, text)
        clear = which.clear[0] * 16 + which.clear[1]
        mu.mem_write(clear, b"\x33\xc0\xb9\x55\x55\xcb")  # (xor ax,ax: clear; CX spoilt; retf)
        mu.mem_write(ES * 16 + 0x100 + which.listed, bytes([power]))
        mu.mem_write(SS * 16 + BP + 8, struct.pack("<H", FOE))
        for who, place in PLACES.items():
            mu.mem_write(DS * 16 + which.places + who * which.size, struct.pack("<2H", *place))
        line = []
        mu.hook_add(unicorn.UC_HOOK_CODE, lambda mu, at, size, _: line.extend(struct.unpack(
            "<6H", mu.mem_read(SS * 16 + mu.reg_read(r.UC_X86_REG_SP) + 4, 12))), begin=clear, end=clear)
        mu.emu_start(CODE * 16, CODE * 16 + len(text))
        sp = mu.reg_read(r.UC_X86_REG_SP)
        return (which.target(mu), struct.unpack("<H", mu.mem_read(SS * 16 + which.power, 2))[0], tuple(line),
                struct.unpack("<4H", mu.mem_read(SS * 16 + sp, 8)), sp, mu.reg_read(r.UC_X86_REG_SI))

    @unittest.skipIf(unicorn is None, "unicorn isn't installed")
    def test_only_an_attack_goes_to_the_foe(self):
        user, foe = ([at >> 4 for at in PLACES[who]] for who in (USER, FOE))
        for which, most in ((Sl, 31), (Wake, 33)):  # (no list of SL's has a power past 31)
            for power in range(most + 1):
                with self.subTest(which.source, power=power):
                    for side, attack in (("original", True), ("replacement", power in ATTACKS)):
                        aim, at = (FOE, foe) if attack else (USER, user)
                        self.assertEqual(self.run_code(which, side, power),
                                         (aim, power, (*user, 0, *at, 0), (*user, *at), SP - 8, USER))


if __name__ == "__main__":
    unittest.main()
