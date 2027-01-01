"""SHARED_flesh_armor, both helpers: the power check's d20 picks Flesh Armor's armour
by the book's table (The Complete Psionics Handbook, p. 60), the effect's record keeps it from round to round, and
a psionicist's goes by it too (the level counts only where the record holds nothing). The routines run in the emulator on the game's memory as both games lay
it out, checked against the table written out here and the Loader's own rule."""
import shutil
import struct
import unittest
from pathlib import Path

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from test_dsclog_drawing import DOS, build

from dsloader import game

TABLE = {1: 9, 2: 8, 3: 7, 4: 7, 5: 6, 6: 6, 7: 5, 8: 5, 9: 4, 10: 4, **{n: 3 for n in range(11, 20)}}
SS, BP, STOP, IMAGE = 0x9000, 0x600, 0xFFF0, 0x5800
# (the effects' records below DS, their offset, their count: EFFECTS_FROM_DS / EFFECTS_GAP and the rest)
SL_RECORDS, RAV_RECORDS = (0x4356 - 0x3BF6, 0x106, 0x1E24), (0x47E0 - 0x3E71, 0x24D, 0x2100)


class TableTests(unittest.TestCase):
    def test_the_loaders_rule_is_the_books(self):
        for roll, ac in TABLE.items():
            self.assertEqual(10 - game.flesh_armor_roll(roll, 25), ac)
            self.assertEqual(10 - game.flesh_armor_roll(roll, roll), ac - 1)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class FleshArmorTests(unittest.TestCase):
    # per game: the helper, the game's DS, the effects' records (below DS, their offset), their count, the effect,
    # the first power's spell number
    GAMES = {"sl": ("dsclog.asm", 0x4356, *SL_RECORDS, 59, 138), "rav": ("dsclog2.asm", 0x47E0, *RAV_RECORDS, 40, 0xEB)}
    USER, OTHER = 2, 5

    def setUp(self):
        self.made = {}

    def machine(self, name):
        asm, ds, gap, off, count, effect, first = self.GAMES[name]
        exe, sym = build(str(Path(DOS) / asm))
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        header = 16 * struct.unpack_from("<H", exe, 8)[0]
        cpu.mem_write(IMAGE * 16, bytes(exe[header:]))
        return dict(cpu=cpu, sym=sym, ds=ds, records=(ds - gap) * 16 + off, count=ds * 16 + count, effect=effect,
                    first=first, tail=struct.unpack_from("<H", exe, header + 1836)[0])

    def call(self, m, routine, ax=0, si=0, di=0, thing=0, roll=0, score=0):
        """Runs ROUTINE in the helper's tail; its AX and DX, the other registers checked kept."""
        cpu, cs = m["cpu"], IMAGE + m["tail"]
        cpu.mem_write(SS * 16 + BP - 2, bytes((score & 0xFF, roll)))
        cpu.mem_write(SS * 16 + BP + 6, struct.pack("<H", thing))
        cpu.mem_write(SS * 16 + 0x500, struct.pack("<H", STOP))
        kept = dict(BX=0x1111, CX=0x2222, SI=si, DI=di, BP=BP, DS=m["ds"], ES=0x3333)
        for name, value in dict(kept, CS=cs, SS=SS, SP=0x500, AX=ax, DX=0x4444, EFLAGS=2).items():
            cpu.reg_write(getattr(reg, f"UC_X86_REG_{name}"), value)
        cpu.emu_start(IMAGE * 16 + m["sym"][routine], cs * 16 + STOP, count=20000)
        self.assertEqual(cpu.reg_read(reg.UC_X86_REG_IP), STOP)
        for name, value in dict(kept, SP=0x502).items():
            self.assertEqual(cpu.reg_read(getattr(reg, f"UC_X86_REG_{name}")), value, name)
        return cpu.reg_read(reg.UC_X86_REG_AX), cpu.reg_read(reg.UC_X86_REG_DX)

    def records(self, m, *records):
        """The effects' records: (owner, effect, +9)."""
        data = b"".join(struct.pack("<hhhBBbB", owner, owner, 0, effect, 0, 0, amount) for owner, effect, amount in records)
        m["cpu"].mem_write(m["records"], data)
        m["cpu"].mem_write(m["count"], struct.pack("<H", len(records)))

    def next(self, m):
        return m["cpu"].mem_read(IMAGE * 16 + m["sym"]["flesh_next"], 1)[0]

    def test_the_roll_picks_the_armour(self):
        for name in self.GAMES:
            m = self.machine(name)
            for score in (-1, 0, 1, 7, 12, 25):
                for roll in range(1, 20):
                    with self.subTest(game=name, roll=roll, score=score):
                        ax, _ = self.call(m, "flesh_roll_t", ax=0x5500, di=game.FLESH_ARMOR_POWER, roll=roll, score=score)
                        self.assertEqual(ax & 0xFF, roll)  # (the game's own: the d20 in AL)
                        self.assertEqual(self.next(m), 10 - TABLE[roll] + (roll == score))
            self.call(m, "flesh_roll_t", di=17, roll=1, score=5)  # (another power's check leaves it)
            self.assertEqual(self.next(m), 7)

    def test_the_upkeep_keeps_it(self):
        for name in self.GAMES:
            with self.subTest(game=name):
                m = self.machine(name)
                self.records(m, (self.OTHER, m["effect"], 3), (self.USER, 1, 7), (self.USER, m["effect"], 6))
                ax, _ = self.call(m, "flesh_keep_t", si=self.USER, di=game.FLESH_ARMOR_POWER)
                self.assertEqual((ax, self.next(m)), (m["first"] + game.FLESH_ARMOR_POWER, 6))
                ax, _ = self.call(m, "flesh_keep_t", si=self.OTHER, di=17)
                self.assertEqual((ax, self.next(m)), (m["first"] + 17, 6))

    def test_the_ac(self):
        for name in self.GAMES:
            with self.subTest(game=name):
                m = self.machine(name)
                self.records(m, (self.OTHER, m["effect"], 3), (self.USER, m["effect"], 6))
                self.assertEqual(self.call(m, "flesh_level_t", ax=0, thing=self.USER), (10, 6))
                self.assertEqual(self.call(m, "flesh_level_t", ax=9, thing=self.USER), (10, 6))  # (a psionicist's too)
                self.records(m, (self.USER, m["effect"], 77))  # (nothing the power check gives)
                self.assertEqual(self.call(m, "flesh_level_t", ax=0, thing=self.USER), (10, 0))
                self.assertEqual(self.call(m, "flesh_level_t", ax=9, thing=self.USER), (10, 9))  # (then the level)
                self.records(m)
                self.assertEqual(self.call(m, "flesh_level_t", ax=0, thing=self.USER), (10, 0))


if __name__ == "__main__":
    unittest.main()
