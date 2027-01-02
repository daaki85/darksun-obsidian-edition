"""Cloudkill's saves by level and Blade Barrier's save for those in it as it appears, as the Player's Handbook has
them (premium edition, pp. 212 and 288; Daaki's choice, 2027-01-02), in both games' helpers: CLOUD_SAVE, CLOUD_KILL, the
lasting areas' gate, the cast and a round's start, run in an emulated CPU. Needs nasm and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

TSR, GDS, SS, BACK = 0x1000, 0x6000, 0x7000, 0x5555
BP, SP, WAY = 0x900, 0x800, 0x1000
AREA, WRAP = 0xA00, 0x980  # the frames of the routine that works an area on a creature and of its wrapper
CLOUDKILL = 57


class Helper:
    """One game's helper: its source, its Blade Barrier, the register a save's modifiers are added up in, how far past a
    lasting area's harm is, and its routines' names."""
    def __init__(self, asm, blade, sum_reg, skip, whose, gate, turn, cast):
        self.asm, self.blade, self.sum_reg, self.skip = asm, blade, sum_reg, skip
        self.whose, self.gate, self.turn, self.cast = whose, gate, turn, cast


SL = Helper("dsclog.asm", game.BLADE_SPELL, "si", 0x761FC - (0x7617D + 3), 0x4979, "ww_gate", "probe_move", "cast_site")
WAKE = Helper("dsclog2.asm", 208, "di", 0x7F77A - (0x7F6E4 + 3), 0x426D, "ww_gate_s", "cah_move", "probe_cast")


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class BookSpellTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_room import DOS, build_map
        cls.built = {}
        for helper in (SL, WAKE):
            labels = {}
            for part, found in build_map(helper.asm)[0].items():
                if part not in ("tail", "tailz", "install"):
                    labels.update(found)
            with open(os.path.join(DOS, helper.asm.upper().replace(".ASM", ".EXE")), "rb") as f:
                exe = f.read()
            cls.built[helper.asm] = exe[struct.unpack_from("<H", exe, 8)[0] * 16:], labels

    def start(self, helper):
        self.helper = helper
        image, self.labels = self.built[helper.asm]
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, image)
        mu.mem_write(TSR * 16 + self.labels["far_seg"], struct.pack("<H", 0xA000))
        if helper is SL:  # (the tail's segment, as its install sets it)
            at = TSR * 16 + 1834
            mu.mem_write(at, struct.pack("<H", TSR + struct.unpack("<H", mu.mem_read(at + 2, 2))[0]))
        mu.mem_write(BACK * 16 + WAY, b"\xf4" * 0x200)

    def call(self, name, frame=(), **regs):
        """The routine NAME run as an INT calls it, FRAME the game's words {offset from BP: word}: how far past the way
        back it went."""
        mu = self.mu
        for at, value in dict(frame).items():
            mu.mem_write(SS * 16 + BP + at, struct.pack("<H", value & 0xFFFF))
        mu.mem_write(SS * 16 + SP, struct.pack("<3H", WAY, BACK, 2))
        for reg, value in dict(dict(cs=TSR, ds=GDS, es=GDS, ss=SS, esp=SP, ebp=BP, eflags=2, eax=0, ebx=0, esi=0, edi=0), **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.labels[name], 0, count=200000)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_CS, r.UC_X86_REG_SP, r.UC_X86_REG_BP)], [BACK, SP + 6, BP], name)
        return mu.reg_read(r.UC_X86_REG_IP) - WAY - 1

    def modifier(self, spell, level=9):
        self.call("cloud_save", {0x14: spell, -6: level})
        value = self.mu.reg_read(getattr(r, "UC_X86_REG_" + self.helper.sum_reg.upper()))
        return value - 0x10000 if value & 0x8000 else value

    def saved(self, who, spell, answer=1):
        self.call("cloud_kill", eax=answer, esi=spell, edi=who)

    def hurt(self, who, mode, turn_start, spell=None):
        """Whether an area (the blades, or SPELL's) harms WHO as the game does it (MODE 0 new in it, by a direct call; 1
        still in it, by the wrapper; TURN_START the game's flag), and the modifier of its save."""
        spell = self.helper.blade if spell is None else spell
        frame = {0: WRAP if mode else AREA, 6: who, 8: spell, WRAP - BP: AREA, WRAP - BP + 6: who, WRAP - BP + 8: spell,
                 AREA - BP + 6: who, AREA - BP + 8: 12, AREA - BP + 0x0E: mode, AREA - BP + 0x10: turn_start}
        past = self.call(self.helper.gate, frame)
        self.assertIn(past, (0, self.helper.skip))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), who)  # (the displaced read)
        return past == 0 and self.modifier(spell)

    def rises(self, *saves):
        """The blades appear on creatures SAVES, (who, whether its save is made): all have one."""
        for who, made in saves:
            self.assertEqual(self.hurt(who, 0, 0), 0)
            self.saved(who, self.helper.blade, int(made))

    def round(self, order, harmed):
        """A round: every creature's movement first, then the turns in ORDER, each with the areas' harm before the game
        notes whose turn it is. Those of HARMED are hurt, with no save."""
        for who in range(12):
            self.call(self.helper.turn, eax=12, ebx=2 * who, edi=who)
        for who in order:
            self.turn(who, who in harmed)

    def turn(self, who, harmed):
        self.assertEqual(self.hurt(who, 1, 1), -100 if harmed else False, who)
        self.mu.mem_write(GDS * 16 + self.helper.whose, struct.pack("<H", who))

    def cast(self, who, spell):
        self.call(self.helper.cast, {6: who, 8: 0, 0x0A: spell, 0x0C: 11})

    def test_cloudkill_by_level(self):
        """No save below 5 levels (4+1 hit dice), 4 worse at 5, as it is at 6, and none above, where its damage is done."""
        for helper in (SL, WAKE):
            with self.subTest(helper.asm):
                self.start(helper)
                self.assertEqual([self.modifier(CLOUDKILL, n) for n in (0, 3, 4, 5, 6, 7, 12)], [-100] * 3 + [-4, 0, -100, -100])
                self.assertEqual(self.modifier(56, 1), 0)

    def test_blade_barrier(self):
        """Those where the blades appear save, and who makes it takes no harm at its next turn either, the caster and the
        next in the order too; afterwards, and for who walks in, there is no save."""
        for helper in (SL, WAKE):
            with self.subTest(helper.asm):
                self.start(helper)
                self.round((3,), (3,))
                self.turn(1, True)
                self.cast(1, 27)
                self.assertEqual(self.hurt(6, 0, 0), -100)  # (another spell's cast)
                self.cast(1, helper.blade)
                self.rises((1, True), (5, True), (6, False), (3, True))
                self.saved(7, 27)
                self.assertEqual(self.hurt(5, 1, 0, 27), 0)  # (the blades alone)
                self.turn(5, False)
                self.assertEqual(self.hurt(5, 1, 0), False)  # (its way out)
                self.turn(6, True)
                self.assertEqual(self.hurt(7, 1, 0), -100)
                self.turn(8, True)
                self.assertEqual(self.hurt(8, 0, 0), -100)  # (walking in)
                self.round((3, 1, 5, 6), (5, 6))
                self.round((3, 1, 5, 6), (1, 3, 5, 6))

    def test_records(self):
        """Both games' records: a save stops all the harm, and adds nothing of its own."""
        patches = {p.name: p for p in gamepatch.PATCHES}
        for name in ("cloudkill_negates", "cloudkill_save_plain"):
            self.assertIn(name, gamepatch.SPELLS_MANUAL)
        self.assertEqual((patches["cloudkill_negates"].offset, patches["cloudkill_save_plain"].offset), (0x426A2, 0x426AF))
        for name, spell, field, value in (("cloudkill_negates_rav", CLOUDKILL, 0x12, 0xC0), ("cloudkill_save_plain_rav", CLOUDKILL, 0x1F, 0x21),
                                          ("blade_barrier_negates", 208, 0x12, 0xC0)):
            self.assertIn(name, ravager.RAV_SPELLS_MANUAL)
            self.assertEqual(ravager.RAV_SPELL_FIXES[name][:2] + (ravager.RAV_SPELL_FIXES[name][3],), (spell, field, bytes((value,))))


if __name__ == "__main__":
    unittest.main()
