"""A party whose only member still standing fights for its foes has lost (gamepatch's and ravager's charmed_defeat): the
piece of a fight's end that gets each member up and asks whether anybody stood, run in the emulator for both games."""

import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, gamepatch, ravager  # noqa: E402

try:
    import unicorn
    from unicorn import x86_const as r
except ImportError:
    unicorn = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE, DS, SS, LIST, RECORDS, BP = 0x1000, 0x2000, 0x4000, 0x5000, 0x6000, 0x800
OKAY, STUNNED, OUT_COLD, DYING, DEAD = range(1, 6)
DOWN, NEXT = 0x59, 0x70  # where the piece goes on: for a member dying or dead, for everybody else


class Sl:
    patches, source, lost, order = gamepatch.PATCHES, "charmed_defeat.asm", 0x116A, 0xC37
    creatures, size, status, side = game.CREATURES_PTR, game.CREATURE_SIZE, game.CREATURE_STATUS, game.CREATURE_SIDE
    party, foe, other = 1, 2, 4


class Wake:
    patches, source, lost, order = ravager.PATCHES, "rav_charmed_defeat.asm", 0x13FB, 0xC34
    creatures, size = ravager.CREATURES_PTR, ravager.CREATURE_SIZE
    status, side = ravager.creature_field(game.CREATURE_STATUS), ravager.creature_field(game.CREATURE_SIDE)
    party, foe, other = 0, 7, 3


def patch(which):
    return next(p for p in which.patches if p.name == "charmed_defeat")


class SourceTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("nasm"), "needs nasm")
    def test_built_from_the_source(self):
        for which in (Sl, Wake):
            with self.subTest(which.source), tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "defeat.bin")
                subprocess.run(["nasm", "-f", "bin", "-o", out, which.source], check=True, cwd=os.path.join(HERE, "dos"))
                with open(out, "rb") as f:
                    self.assertEqual(f.read(), patch(which).replacement)


@unittest.skipIf(unicorn is None, "unicorn isn't installed")
class DefeatTests(unittest.TestCase):
    def ended(self, which, member, charmed, others, side="replacement"):
        """MEMBER 2 (hit points, status) at a fight's end with OTHERS (hit points, side) from record 4 on: whether the
        party still counts as lost, the member's hit points and status, and where the game goes on."""
        mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16, getattr(patch(which), side))
        mu.mem_write(DS * 16 + which.lost, b"\1")
        mu.mem_write(DS * 16 + which.creatures, struct.pack("<HH", 0x40, RECORDS))
        mu.mem_write(LIST * 16 + which.order + 2 * 3, struct.pack("<H", 2))
        records = {2: (*member, which.party), **{4 + i: (hp, OKAY, s) for i, (hp, s) in enumerate(others)}}
        for n, (hp, status, on) in records.items():
            at = RECORDS * 16 + 0x40 + n * which.size
            mu.mem_write(at, struct.pack("<h", hp))
            mu.mem_write(at + which.status, bytes((status,)))
            mu.mem_write(at + which.side, bytes((on,)))
        mu.mem_write(SS * 16 + BP - 2, struct.pack("<H", charmed))
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_BP, BP),
                           (r.UC_X86_REG_SP, BP - 0x20), (r.UC_X86_REG_ES, LIST), (r.UC_X86_REG_BX, 2 * 3),
                           (r.UC_X86_REG_SI, 2)):
            mu.reg_write(reg, value)
        mu.hook_add(unicorn.UC_HOOK_CODE, lambda m, at, *_: at - CODE * 16 in (DOWN, NEXT) and m.emu_stop())
        mu.emu_start(CODE * 16, 0, count=2000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SI), mu.reg_read(r.UC_X86_REG_SP)), (2, BP - 0x20))
        at = RECORDS * 16 + 0x40 + 2 * which.size
        return (mu.mem_read(DS * 16 + which.lost, 1)[0] == 1, struct.unpack("<h", mu.mem_read(at, 2))[0],
                mu.mem_read(at + which.status, 1)[0], mu.reg_read(r.UC_X86_REG_IP))

    def test_nobody_charmed_as_the_game_has_it(self):
        for which in (Sl, Wake):
            for hp in (20, 1, 0, -3):
                for status in range(0, 8):
                    with self.subTest(which=which.__name__, hp=hp, status=status):
                        ours = self.ended(which, (hp, status), 0, [(9, which.foe)])
                        self.assertEqual(ours, self.ended(which, (hp, status), 0, [(9, which.foe)], "original"))

    def test_the_charmed_dont_stand(self):
        for which in (Sl, Wake):
            for foes in ([(9, which.foe)], [(0, which.foe), (30, which.other), (1, which.foe)],
                         [(0, which.foe)] * 43 + [(5, which.foe)]):
                self.assertEqual(self.ended(which, (20, OKAY), 1, foes), (True, 20, OKAY, NEXT))

    def test_with_no_foe_left_they_do(self):
        for which in (Sl, Wake):
            for others in ([], [(0, which.foe), (-4, which.foe)], [(30, which.party), (30, which.other)]):
                self.assertEqual(self.ended(which, (20, STUNNED), 1, others), (False, 20, OKAY, NEXT))


if __name__ == "__main__":
    unittest.main()
