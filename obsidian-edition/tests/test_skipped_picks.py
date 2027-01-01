"""Psionic picks skipped at a level up (Daaki, 2027-01-01): both helpers run in the emulator, the game's pop-up a stand-in
that leaves some. They are kept on the sheet (speciesenemy.later_of), and the Loader's request opens the pop-up with them."""
import shutil
import struct
import unittest

import test_mind_warrior
from test_mind_warrior import BP, IMAGE, PSIONICIST, SHEETS, SS, STOP, Uc, reg
from dsloader import speciesenemy as s

FRAME = 0x900  # (the level up routine's frame)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class SkippedTests(unittest.TestCase):
    (GAMES, MEMBER, machine) = (getattr(test_mind_warrior.HelperTests, n) for n in ("GAMES", "MEMBER", "machine"))

    def start(self, name, left, value=0, cls=PSIONICIST):
        """The helper of game NAME, its pop-up's stand-in leaving LEFT picks; the sheet's +4 VALUE."""
        cpu, sym = self.machine(name, 0, cls)
        ds, (stub, entry), shown = (self.GAMES[name][i] for i in (1, 9, 10))
        cpu.mem_write((ds - stub) * 16 + entry, b"\xC6\x06" + struct.pack("<HB", shown, left) + b"\xCB")  # (mov [shown], left / retf)
        self.at = SHEETS * 16 + self.MEMBER * self.GAMES[name][3] + s.SHEET_VALUE
        cpu.mem_write(self.at - 4, b"\xAA" * 12)
        cpu.mem_write(self.at, struct.pack("<I", value))
        return cpu, sym

    def value(self, cpu):
        around = bytes(cpu.mem_read(self.at - 4, 12))
        self.assertEqual(around[:4] + around[8:], b"\xAA" * 8)
        return struct.unpack("<I", around[4:8])[0]

    def go(self, cpu, name, ip, **regs):
        values = dict(CS=IMAGE, DS=self.GAMES[name][1], SS=SS, SP=0x500, BP=BP, ES=0x3333, SI=self.MEMBER, EFLAGS=2)
        for register, value in dict(values, **regs).items():
            cpu.reg_write(getattr(reg, f"UC_X86_REG_{register}"), value)
        cpu.emu_start(IMAGE * 16 + ip, IMAGE * 16 + STOP, count=50000)
        self.assertEqual(cpu.reg_read(reg.UC_X86_REG_IP), STOP)

    def test_what_is_left_is_kept(self):
        focus_and_enemy = s.with_enemy(0, s.GIANTS) | 1 << 27
        for name in self.GAMES:
            for before, left, after in ((88_000, 0, 88_000), (88_000, 2, 1 << 30 | 2 << 16), (focus_and_enemy, 1, focus_and_enemy | 1 << 16),
                                        (1 << 30 | 5 << 16, 2, 1 << 30 | 7 << 16)):
                with self.subTest(game=name, before=before, left=left):
                    cpu, sym = self.start(name, left, before)
                    cpu.mem_write(SS * 16 + 0x500, struct.pack("<H", STOP))
                    self.go(cpu, name, sym["psi_level"])
                    self.assertEqual(self.value(cpu), after)
                    self.assertEqual(s.later_of(after), s.later_of(before) + left)

    def test_asked_on_the_map(self):
        """All used, some left again, and more skipped than a request holds: the rest stays."""
        for name in self.GAMES:
            for had, asked, left in ((3, 3, 0), (3, 3, 2), (40, 31, 0), (40, 31, 31)):
                with self.subTest(game=name, had=had, left=left):
                    cpu, sym = self.start(name, left, s.with_enemy(0, s.GIANTS) | had << s.LATER_SHIFT)
                    cpu.mem_write(SS * 16 + 0x500, struct.pack("<H", STOP))
                    self.go(cpu, name, sym["ask_on_map"], AX=asked)
                    self.assertEqual(self.value(cpu), s.with_enemy(0, s.GIANTS) | had - asked + left << s.LATER_SHIFT)
                    self.assertEqual(cpu.mem_read(IMAGE * 16 + sym["psi_seed" if name == "sl" else "psi_more"], 1)[0], asked)

    def test_the_count_it_opens_with(self):
        cpu, sym = self.start("rav", 0)
        cpu.mem_write(IMAGE * 16 + sym["psi_more"], b"\x05")
        for picks in (5, 1):  # (once: then the level's)
            cpu.mem_write(self.GAMES["rav"][1] * 16 + self.GAMES["rav"][10], b"\x01")
            cpu.mem_write(SS * 16 + 0x500, struct.pack("<HHH", STOP, IMAGE, 2))
            self.go(cpu, "rav", sym["psi_count"], DX=6)
            self.assertEqual(cpu.mem_read(self.GAMES["rav"][1] * 16 + self.GAMES["rav"][10], 1)[0], picks)

    def level_up(self, name, cls, flag=1):
        """The level up's site for a member gaining a level in CLS: (the way on, the picks kept)."""
        cpu, sym = self.start(name, 2, cls=cls)
        cpu.mem_write(SS * 16 + FRAME + 8, struct.pack("<H", cls))
        cpu.mem_write(SS * 16 + FRAME - 6, bytes((flag,)))
        cpu.mem_write(SS * 16 + 0x500, struct.pack("<HHH", STOP - 0x40, IMAGE, 2))
        for register, value in dict(CS=IMAGE, DS=self.GAMES[name][1], SS=SS, SP=0x500, BP=FRAME, ES=0x3333, SI=self.MEMBER, EFLAGS=2).items():
            cpu.reg_write(getattr(reg, f"UC_X86_REG_{register}"), value)
        for stop in range(0x40):
            cpu.mem_write(IMAGE * 16 + STOP - 0x40 + stop, b"\xF4")  # (HLT: wherever it comes back)
        cpu.emu_start(IMAGE * 16 + sym["probe_lv_pick" if name == "sl" else "lv_weapons"], 0, count=50000)
        on = cpu.reg_read(reg.UC_X86_REG_IP) - (STOP - 0x40)
        self.assertEqual((cpu.reg_read(reg.UC_X86_REG_BP), cpu.reg_read(reg.UC_X86_REG_SI), cpu.reg_read(reg.UC_X86_REG_SP)),
                         (FRAME, self.MEMBER, 0x506))
        return on, s.later_of(self.value(cpu)), not cpu.reg_read(reg.UC_X86_REG_EFLAGS) & 0x40

    def test_the_level_up(self):
        """The pop-up is the helper's, the game's own passed over; no other class has one, nor one whose level the sequel
        doesn't count as gained. 8 a thief's sort, 11 a preserver."""
        sl = {cls: self.level_up("sl", cls)[:2] for cls in (PSIONICIST, 5, 11)}
        self.assertEqual({cls: kept for cls, (_, kept) in sl.items()}, {PSIONICIST: 2, 5: 0, 11: 0})
        self.assertEqual(sl[5][0] - sl[11][0], 0x87AA8 - 0x87AA1)
        self.assertEqual(sl[PSIONICIST][0] - sl[5][0], 0x87AB5 - 0x87AA8)
        for cls, flag, kept in ((PSIONICIST, 1, 2), (PSIONICIST, 0, 0), (5, 1, 0)):
            self.assertEqual(self.level_up("rav", cls, flag)[1:], (kept, True))  # (ZF clear: the JNZ past the game's)


if __name__ == "__main__":
    unittest.main()
