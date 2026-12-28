"""A weapon's harmful spell leaves the script of the one struck to the attack's end (gamepatch's and ravager's
weapon_cast_script). The game's own lines and the patched ones run in an emulated CPU (needs unicorn) and must do the
same but for that call; the bytes come from DSUN_SL and DSUN_WOTR, each game skipped without its folder."""

import itertools
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

CODE, STACK, DATA, SHEETS = 0x1000, 0x3000, 0x4000, 0x5000
FRAME = 0x800
# start and end of the lines, the target's local, the mark's size, the fight's segment, the calls' numbers (segment, offset)
GAMES = {"DSUN_SL": (gamepatch.PATCHES, 0x75542, 0x755AA, -0x18, 0x2B8, (8, 0x2CD)),
         "DSUN_WOTR": (ravager.PATCHES, 0x7E7E6, 0x7E83B, -0x1A, 0x2E0, (0x28, 0x2AD))}


@unittest.skipIf(Uc is None, "needs unicorn")
class WeaponCastScript(unittest.TestCase):
    def run_lines(self, folder, patched, mark, target, caster, fight):
        """The calls made (segment, offset, their two words) and the fight's word and creatures' sides afterwards."""
        patches, start, end, local, fight_at, _ = GAMES[folder]
        with open(os.path.join(os.environ[folder], "DSUN.EXE"), "rb") as f:
            exe = bytearray(f.read())
        patch = next(p for p in patches if p.name == "weapon_cast_script")
        self.assertEqual(bytes(exe[patch.offset:patch.offset + len(patch.original)]), patch.original)
        if patched:
            exe[patch.offset:patch.offset + len(patch.original)] = patch.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        code = CODE * 16 + (start & 0xF)
        if folder == "DSUN_SL":
            start = 0x75545  # (past the jump that brings it here)
            code = CODE * 16 + (start & 0xF)
        mu.mem_write(code, bytes(exe[start:end]))
        mu.mem_write(fight_at * 16 + 0x19, struct.pack("<H", fight))
        for n in range(8):  # (creature N is thing N's; the sheets' far pointer)
            mu.mem_write(0x360 * 16 + 0xC37 + 3 * n, struct.pack("<H", n))
        mu.mem_write(DATA * 16 + 0x1665, struct.pack("<HH", 0, SHEETS))
        mu.mem_write(STACK * 16 + FRAME + local, struct.pack("<H", target))
        mu.mem_write(STACK * 16 + FRAME + 0x1A, struct.pack("<H", mark))
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_DS, DATA),
                           (r.UC_X86_REG_BP, FRAME), (r.UC_X86_REG_SP, FRAME - 0x100), (r.UC_X86_REG_SI, caster & 0xFFFF)):
            mu.reg_write(reg, value)
        calls = []

        def step(uc, address, size, _):
            if uc.mem_read(address, 1)[0] == 0x9A:
                offset, segment = struct.unpack("<HH", uc.mem_read(address + 1, 4))
                sp = uc.reg_read(r.UC_X86_REG_SP)
                calls.append((segment, offset, *struct.unpack("<HH", uc.mem_read(STACK * 16 + sp, 4))))
                uc.reg_write(r.UC_X86_REG_IP, uc.reg_read(r.UC_X86_REG_IP) + 5)

        mu.hook_add(UC_HOOK_CODE, step)
        mu.emu_start(code, code + end - start, count=200)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), FRAME - 0x100)
        return calls, bytes(mu.mem_read(fight_at * 16 + 0x19, 2)), bytes(mu.mem_read(SHEETS * 16, 0x3A * 8))

    def test_only_the_script_is_left_out(self):
        for folder in GAMES:
            if not os.environ.get(folder):
                self.skipTest(folder + " names no game folder")
            script = GAMES[folder][5]
            for case in itertools.product((1, 2), (0, 4, 5, 7), (0, 3, 4, 6, -1), (0, 1, 2)):
                with self.subTest(folder=folder, mark_target_caster_fight=case):
                    calls, *state = self.run_lines(folder, False, *case)
                    if case[0] == 2:
                        calls = [c for c in calls if c[:2] != script]
                    self.assertEqual(self.run_lines(folder, True, *case), (calls, *state))


if __name__ == "__main__":
    unittest.main()
