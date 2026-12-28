"""A web and Strength, and the areas that hold nobody out of a fight (gamepatch's and ravager's web_time and
area_holds_*). The routines run in the emulator, at both games' addresses."""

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
CODE, LOAD, SS, BP = 0x1000, 0x5000, 0xA000, 0x800  # (the code's segment, the program's, the stack's; where BP points)
WEB, NONE = 24, -9999


class Sl:
    patches, source, at, selector = gamepatch.PATCHES, "web_time.asm", 0x764BC, 0x390
    dgroup, effects, order, first = game.DGROUP, 0x3BF6, (0x3972, 0xC37), 0x106
    creatures, size, strength = game.CREATURES_PTR, game.CREATURE_SIZE, game.CREATURE_ABILITIES
    asks, fight = 0x760C4, 0x377E


class Wake:
    patches, source, at, selector = ravager.PATCHES, "rav_web_time.asm", 0x7FA3D, 0x370
    dgroup, effects, order, first = ravager.DGROUP, 0x3E71, (0x3F49, 0xC34), 0x24D
    creatures, size = ravager.CREATURES_PTR, ravager.CREATURE_SIZE
    strength = ravager.creature_field(game.CREATURE_ABILITIES)
    asks, fight = 0x7F5DB, 0x3C10


def patch(which, name):
    return next(p for p in which.patches if p.name == name)


def middle(which, side):
    """The routine's middle, the game's or ours: the two patches and the compare between them, the helper's."""
    first, last = patch(which, "web_time"), patch(which, "web_time_entry")
    return getattr(first, side) + patch(which, "acid_rounds").original + getattr(last, side)


class SourceTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("nasm"), "needs nasm")
    def test_built_from_the_source(self):
        for which in (Sl, Wake):
            with self.subTest(which.source), tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "web.bin")
                subprocess.run(["nasm", "-f", "bin", "-o", out, which.source], check=True, cwd=os.path.join(HERE, "dos"))
                with open(out, "rb") as f:
                    self.assertEqual(f.read(), middle(which, "replacement"))

    def test_the_fights_list_is_read_as_the_game_reads_it(self):
        """A creature's record there is a word behind a byte: read a byte early, half the webs in Wake had no time (seen in play)."""
        for which, variable in ((Sl, "DSUN_SL"), (Wake, "DSUN_WOTR")):
            exe = os.path.join(os.environ.get(variable, ""), "DSUN.EXE")
            if not os.path.isfile(exe):
                continue
            with open(exe, "rb") as f:
                code = f.read()
            word = struct.pack("<H", which.order[1])
            self.assertGreater(code.count(b"\x26\x8b\x87" + word), 10)  # (mov ax,[es:bx+...], where a byte's is 26 8A 87)
            self.assertIn(b"\x26\x8b\x9f" + word, middle(which, "replacement"))

    def test_the_overlay_managers_words_stay(self):
        for which in (Sl, Wake):
            theirs, ours = middle(which, "original"), middle(which, "replacement")
            mov = b"\xb8" + struct.pack("<H", which.selector)
            places = [i for i in range(len(theirs)) if theirs[i:i + 3] == mov]
            self.assertEqual(len(places), 8)
            for at in places:
                self.assertEqual(ours[at:at + 3], mov)


@unittest.skipIf(unicorn is None, "unicorn isn't installed")
class WebTests(unittest.TestCase):
    def machine(self, which):
        mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        mu.mem_map(0, 0x100000)
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_DS, LOAD + which.dgroup), (r.UC_X86_REG_SS, SS),
                           (r.UC_X86_REG_SP, BP - 0x40), (r.UC_X86_REG_BP, BP)):
            mu.reg_write(reg, value)
        return mu

    def given(self, which, strength, spell, seconds):
        """The entry made for creature 5, the fight's record 3, and the time the clock is then asked for."""
        mu = self.machine(which)
        code = middle(which, "replacement").replace(b"\xb8" + struct.pack("<H", which.selector),
                                                  b"\xb8" + struct.pack("<H", LOAD + which.effects))
        mu.mem_write(CODE * 16, code)
        seg, off = which.order
        mu.mem_write((LOAD + seg) * 16 + off + 5 * 3, struct.pack("<H", 3))
        mu.mem_write((LOAD + which.dgroup) * 16 + which.creatures, struct.pack("<HH", 0x20, 0x0800))
        mu.mem_write(0x8020 + 3 * which.size + which.strength, bytes((strength,)))
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<HHHBxiB", 5, 9, spell, 51, seconds, 7))
        mu.mem_write(SS * 16 + BP - 1, b"\x2a")
        mu.reg_write(r.UC_X86_REG_SI, 2)
        mu.reg_write(r.UC_X86_REG_DI, 5)
        ends = {0x9F, 0xCD}
        mu.hook_add(unicorn.UC_HOOK_CODE, lambda m, at, *_: at - CODE * 16 in ends and m.emu_stop())
        mu.emu_start(CODE * 16, 0, count=200)
        entry = mu.mem_read((LOAD + which.effects) * 16 + which.first + 2 * 10, 10)
        time, = struct.unpack("<i", mu.mem_read(SS * 16 + BP + 0x0E, 4))
        return struct.unpack("<HHHBBBB", entry), time, mu.reg_read(r.UC_X86_REG_IP)

    def test_strength_sets_a_webs_time(self):
        for which in (Sl, Wake):
            for strength, time in ((24, 180), (18, 180), (17, 300), (13, 300), (12, NONE), (3, NONE)):
                with self.subTest(which=which.__name__, strength=strength):
                    entry, got, ip = self.given(which, strength, WEB, NONE)
                    self.assertEqual(entry, (5, 9, WEB, 51, 0x2A, 0, 7))
                    self.assertEqual((got, ip), (time, 0xCD if time < 0 else 0x9F))

    def test_another_spells_time_stays(self):
        for which in (Sl, Wake):
            for seconds in (NONE, -3, 0, 60, 70000):
                entry, got, ip = self.given(which, 20, 73, seconds)
                self.assertEqual((entry[2], got, ip), (73, seconds, 0xCD if seconds < 0 else 0x9F))

    def test_areas_hold_only_in_a_fight(self):
        """The areas' routine: what it makes of the call (0 walked in, 1 a turn, 2 out) for each area, a fight on or not."""
        for which in (Sl, Wake):
            for area in range(40):
                for call in (0, 1, 2):
                    for fight in (0, 1):
                        mu = self.machine(which)
                        for p in which.patches:
                            if p.name.startswith("area_holds"):
                                mu.mem_write(CODE * 16 + p.offset - which.asks, p.replacement)
                        mu.mem_write((LOAD + which.fight) * 16 + 0x19, struct.pack("<H", fight))
                        mu.mem_write(SS * 16 + BP + 0x0E, bytes((call,)))
                        for reg, value in ((r.UC_X86_REG_SI, area), (r.UC_X86_REG_CX, 24), (r.UC_X86_REG_DX, 5)):
                            mu.reg_write(reg, value)
                        mu.emu_start(CODE * 16, CODE * 16 + 4, count=50)
                        held = area in (1, 9, 21, 31, 33) and call < 2 and not fight  # (33 is no area's: its kind is 0)
                        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 3 if held else call, (which, area, call, fight))
                        self.assertEqual((mu.reg_read(r.UC_X86_REG_CX), mu.reg_read(r.UC_X86_REG_DX),
                                          mu.reg_read(r.UC_X86_REG_SP)), (24, 5, BP - 0x40))


if __name__ == "__main__":
    unittest.main()
