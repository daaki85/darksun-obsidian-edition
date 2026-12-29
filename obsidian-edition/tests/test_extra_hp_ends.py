"""Extra Hit Points (Aid, Vampiric Touch) that end don't put themselves on again (gamepatch's extra_hp_ends; in the sequel
their case is Return to the Earth's: ravager's dust_case, dust_ends, tests/test_return_to_earth.py).
The game's own lines run in an emulated CPU (needs unicorn); the bytes come from DSUN_SL."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

CODE, STACK, FRAME = 0x1000, 0x3000, 0x800
# the renewal's lines, where they go on (as the game was, and as patched: an effect without a case of its own), the records' segment and the count's place in it, the record read
GAMES = {"DSUN_SL": (gamepatch.PATCHES, 0x7878C, 0x788BB, 0x78785, 0x390, 0x10F, 0x45)}


@unittest.skipIf(Uc is None, "needs unicorn")
class ExtraHitPointsEnd(unittest.TestCase):
    def renewals(self, folder, patched, amount):
        patches, start, end, no_case, records, count, record = GAMES[folder]
        with open(os.path.join(os.environ[folder], "DSUN.EXE"), "rb") as f:
            exe = bytearray(f.read())
        patch = next(p for p in patches if p.name == "extra_hp_ends")
        self.assertEqual(bytes(exe[patch.offset:patch.offset + 2]), patch.original)
        if patched:
            exe[patch.offset:patch.offset + 2] = patch.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        code = CODE * 16 + 0x100 + (start & 0xF)
        mu.mem_write(code + no_case - start, bytes(exe[no_case:end + 1]))
        mu.mem_write(records * 16 + count + 10 * record, bytes([amount]))
        mu.mem_write(STACK * 16 + FRAME + 8, struct.pack("<H", 0x45))
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_BP, FRAME),
                           (r.UC_X86_REG_SP, FRAME - 0x100), (r.UC_X86_REG_DX, record)):
            mu.reg_write(reg, value)
        calls = []

        def step(uc, address, size, _):
            if uc.mem_read(address, 1)[0] == 0x9A:
                calls.append(bytes(uc.mem_read(address + 1, 4)))
                uc.reg_write(r.UC_X86_REG_IP, uc.reg_read(r.UC_X86_REG_IP) + 5)

        mu.hook_add(UC_HOOK_CODE, step)
        mu.emu_start(code, code + (no_case if patched else end) - start, count=100)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_CS) * 16 + mu.reg_read(r.UC_X86_REG_IP)),
                         (FRAME - 0x100, code + (no_case if patched else end) - start))
        return len(calls)

    def test_no_renewal(self):
        for folder in GAMES:
            if not os.environ.get(folder):
                self.skipTest(folder + " names no game folder")
            for amount in (0, 1, 4, 18):
                with self.subTest(folder=folder, amount=amount):
                    self.assertEqual(self.renewals(folder, False, amount), int(amount > 0))
                    self.assertEqual(self.renewals(folder, True, amount), 0)


if __name__ == "__main__":
    unittest.main()
