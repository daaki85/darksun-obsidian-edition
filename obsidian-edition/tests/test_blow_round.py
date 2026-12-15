"""A power carried by a hit shares its charge only during that attack."""

from pathlib import Path
import re
import struct
import subprocess
import tempfile
import unittest

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn import x86_const as x86


DOS = Path(__file__).resolve().parents[1] / "dos"


def helper(name):
    with tempfile.TemporaryDirectory() as folder:
        listing = Path(folder) / "helper.lst"
        exe = Path(folder) / "helper.exe"
        subprocess.run(["nasm", "-f", "bin", "-l", str(listing), "-o", str(exe), name + ".asm"],
                       cwd=DOS, check=True)
        data = exe.read_bytes()
        text = listing.read_text()

    def address(label):
        match = re.search(r"\s" + label + r":\s*\n\s*\d+\s+([0-9A-F]{8}) ", text)
        return int(match[1], 16)

    return data[struct.unpack_from("<H", data, 8)[0] * 16:], address


class BlowRoundTests(unittest.TestCase):
    def check_round(self, name, blow, spell, turn, target, stoneskin):
        image, address = helper(name)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(0x10000, image)
        mu.hook_add(UC_HOOK_CODE, lambda cpu, at, size, data: cpu.emu_stop() if 0x30000 <= at < 0x31000 else None)

        def words(at, *values):
            mu.mem_write(at, struct.pack("<" + "H" * len(values), *values))

        words(0x10000 + 1834, 0x1000 + struct.unpack_from("<H", image, 1836)[0])
        words(0x60000 + target, 1)

        def call(label, actor=5):
            words(0x60000 + turn, actor)
            words(0x80700, 0x100, 0x3000, 2)  # interrupt return IP, CS and flags
            words(0x80906, 1, stoneskin if label == "acid_use" else actor)
            for reg, value in (("CS", 0x1000), ("DS", 0x6000), ("SS", 0x8000), ("BP", 0x900),
                               ("SP", 0x700), ("AX", 25), ("SI", 1), ("DI", actor)):
                mu.reg_write(getattr(x86, "UC_X86_REG_" + reg), value)
            mu.emu_start(0x10000 + address(label), 0x31000, count=30000)
            self.assertEqual(mu.reg_read(x86.UC_X86_REG_CS), 0x3000)
            if label == "acid_use":
                return mu.reg_read(x86.UC_X86_REG_IP) == 0x100  # no jump past the spender
            if label == spell:
                return bool(mu.reg_read(x86.UC_X86_REG_EFLAGS) & 0x80)  # 25 below 75

        self.assertTrue(call(spell))
        call(blow)
        self.assertTrue(call("acid_use"))
        self.assertFalse(call("acid_use"))
        self.assertFalse(call(spell))
        self.assertTrue(call(spell, 6))
        call("acid_round", 6)
        with self.subTest(check="independent spell"):
            self.assertTrue(call(spell))
        with self.subTest(check="fresh charge"):
            self.assertTrue(call("acid_use"))

    def test_shattered_lands(self):
        self.check_round("dsclog", "ns_blow", "ns_image", 0x4979, 0x494A, 48)

    def test_ravager(self):
        self.check_round("dsclog2", "image_blow", "image_spell", 0x426D, 0x4206, 96)
