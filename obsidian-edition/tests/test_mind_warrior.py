"""The Mind Warrior's 1 power pick a level (Daaki, 2027-01-01), both helpers, run in the emulator: the count the
level up's PICK A PSIONIC POWER opens with (PROBE_PK_COUNT, PSI_COUNT), and the picks at creation (PSI_ASK), against
kits.power_picks and kits.mind_fewer. And its PSP, as any psionicist's: an older save's lost fifth comes back."""
import shutil
import struct
import unittest
from pathlib import Path

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from test_dsclog_drawing import DOS, build

from dsloader import kitpages, kits

SS, BP, STOP, IMAGE, SHEETS = 0x9000, 0x600, 0xFFF0, 0x5800, 0x9800
PSIONICIST, FIGHTER, MIND_BLANK = 12, 9, 30


class RuleTests(unittest.TestCase):
    def test_picks(self):
        """The game's 1 pick, 2 at 4th and each odd level; a Mind Warrior's always 1, and its fewer at creation."""
        self.assertEqual([kits.power_picks(n) for n in range(2, 12)], [1, 2, 2, 2, 1, 2, 1, 2, 1, 2])
        self.assertEqual({kits.power_picks(n, kits.MIND_WARRIOR) for n in range(1, 28)}, {1})
        self.assertEqual([kits.mind_fewer(n) for n in (1, 2, 3, 7, 9, 27)], [0, 0, 1, 4, 5, 14])


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(unittest.TestCase):
    # per game: the helper, the game's DS, the sheets' pointer, a sheet's size, its first class, its kit byte, the level
    # a new psionicist starts at, the powers the game gives one (Mind Blank among them), RULES_HI, the pop-up's stub
    # (below DS, its entry), the picks left, the powers (below DS, their offset)
    GAMES = {"sl": ("dsclog.asm", 0x4356, 0x1661, 0x47, 0x21, 0x43, 3, (0, 3, 4, 8, 11, 17, 23, 25, 31, 5, 30), 270,
                    (0x4356 - 0x430A, 0x57), 0x4AEC, (0x4356 - 0x37F0, 0x77)),
             "rav": ("dsclog2.asm", 0x47E0, 0x19C5, 0x48, 0x1B, 0x3D, 7, (*range(1, 18), 30), 270,
                     (0x47E0 - 0x47B0, 0x61), 0x43EC, (0x47E0 - 0x3E71, 0x9CD))}
    MEMBER = 2

    def machine(self, name, kit, cls=PSIONICIST, rules=1):
        """The helper of game NAME with party member MEMBER a human of class CLS and kit byte KIT."""
        asm, ds, sheets, size, class_at, kit_at, _, _, rules_hi, _, _, _ = self.GAMES[name]
        exe, sym = build(str(Path(DOS) / asm))
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(IMAGE * 16, bytes(exe[16 * struct.unpack_from("<H", exe, 8)[0]:]))
        cpu.mem_write(IMAGE * 16 + sym["hdr"] + rules_hi, struct.pack("<H", rules))
        paras, = struct.unpack("<H", cpu.mem_read(IMAGE * 16 + sym["tail_paras"], 2))
        cpu.mem_write(IMAGE * 16 + sym["tail_seg"], struct.pack("<H", IMAGE + paras))  # (as the helper's install sets it)
        cpu.mem_write(ds * 16 + sheets, struct.pack("<HH", 0, SHEETS))
        at = SHEETS * 16 + self.MEMBER * size
        cpu.mem_write(at + class_at, bytes((cls, 0, 0)))
        cpu.mem_write(at + kit_at, bytes((kit,)))
        return cpu, sym

    def run_at(self, cpu, ds, ip, sp=0x500, **regs):
        values = dict(CS=IMAGE, DS=ds, SS=SS, SP=sp, BP=BP, ES=0x3333, SI=self.MEMBER, EFLAGS=2)
        for name, value in dict(values, **regs).items():
            cpu.reg_write(getattr(reg, f"UC_X86_REG_{name}"), value)
        cpu.emu_start(IMAGE * 16 + ip, IMAGE * 16 + STOP, count=50000)
        self.assertEqual(cpu.reg_read(reg.UC_X86_REG_IP), STOP)

    def level_up(self, name, level, **member):
        """The picks the window opens with at a level up to LEVEL, None if it doesn't open."""
        cpu, sym = self.machine(name, **member)
        ds, shown = self.GAMES[name][1], self.GAMES[name][10]
        cpu.mem_write(SS * 16 + 0x500, struct.pack("<HHH", STOP, IMAGE, 2))
        if name == "sl":  # (the count from the DX it gives, as the game's code after it)
            self.run_at(cpu, ds, sym["probe_pk_count"], AX=level, DX=0x99)
            dx = cpu.reg_read(reg.UC_X86_REG_DX)
            self.assertEqual(bool(cpu.mem_read(SS * 16 + 0x504, 1)[0] & 0x40), dx == 0)
            self.assertEqual(cpu.reg_read(reg.UC_X86_REG_AX), level)
            return 1 + (dx == 4) + (dx & 1) if dx else None
        cpu.mem_write(ds * 16 + shown, bytes((1 + (level == 4) + (level & 1),)))  # (the game's count, made before the site)
        cpu.mem_write(SS * 16 + 0x500, struct.pack("<H", STOP - (0x93BD3 - 0x93B98 if not level else 0)))
        self.run_at(cpu, ds, sym["psi_count"], DX=level)
        return cpu.mem_read(ds * 16 + shown, 1)[0] if level else None

    def test_level_up(self):
        """1 pick at every level for a Mind Warrior (its kit asleep too), the game's for a Mind Bender, for one with no
        kit, for a fighter with the same kit bits and with the kits switched off; no window for no psionicist."""
        for name in self.GAMES:
            for level in (*range(1, 12), 20, 27):
                with self.subTest(game=name, level=level):
                    self.assertEqual(self.level_up(name, level, kit=2), kits.power_picks(level, kits.MIND_WARRIOR))
                    for other in (dict(kit=1), dict(kit=0), dict(kit=2, cls=FIGHTER), dict(kit=2, rules=0)):
                        self.assertEqual(self.level_up(name, level, **other), kits.power_picks(level), other)
            self.assertIsNone(self.level_up(name, 0, kit=2))

    def created(self, name, kit, psionicist=True):
        """The powers a new member has when it leaves the window at once: as many as it was to pick, the game's."""
        _, ds, _, _, _, _, _, row, _, (stub, entry), shown, (powers, off) = self.GAMES[name]
        cpu, sym = self.machine(name, kit)
        at = lambda label: IMAGE * 16 + sym[label]
        given = [n for n in row if n != MIND_BLANK]
        cpu.mem_write((ds - stub) * 16 + entry, b"\xCB")  # (the pop-up: RETF)
        cpu.mem_write(at("psi_due"), bytes((len(given),)))
        cpu.mem_write(at("psi_defaults" if name == "sl" else "psi_defs"), bytes(given))
        cpu.mem_write(at("psi_psion" if name == "sl" else "psi_isp"), bytes((psionicist,)))
        cpu.mem_write(SS * 16 + 0x500, struct.pack("<H", STOP))
        had = []
        if name == "sl":
            cpu.mem_write(at("psi_member"), struct.pack("<H", self.MEMBER))
            cpu.mem_write(at("psi_call"), struct.pack("<HH", 0, 0x8800))  # (the game's grant: RETF, member and power kept)
            cpu.mem_write(0x88000, b"\xCB")
            cpu.hook_add(UC_HOOK_CODE, lambda mu, *_: had.append(struct.unpack("<HH", mu.mem_read(
                SS * 16 + mu.reg_read(reg.UC_X86_REG_SP) + 4, 4))), begin=0x88000, end=0x88000)
        else:
            cpu.mem_write(at("psi_n"), struct.pack("<H", len(given)))
            cpu.mem_write(ds * 16 + shown, b"\xFF")
        self.run_at(cpu, ds, sym["psi_ask"])
        if name == "sl":
            self.assertEqual({member for member, _ in had}, {self.MEMBER})
            return given, [power for _, power in had]
        known = cpu.mem_read((ds - powers) * 16 + off + self.MEMBER * 0x22, 34)
        return given, [n for n in range(34) if known[n] & 0xFE]

    def test_creation(self):
        for name, game in self.GAMES.items():
            with self.subTest(game=name):
                given, all_of_them = self.created(name, 1)
                self.assertEqual(all_of_them, given)
                self.assertEqual(self.created(name, 2)[1], given[:len(given) - kits.mind_fewer(game[6])])
                self.assertEqual(self.created(name, 2, psionicist=False)[1], given)

    def test_kit(self):
        self.assertEqual(kitpages.KIT_IDS["Mind Warrior"], 6 * 4 + 2)


if __name__ == "__main__":
    unittest.main()
