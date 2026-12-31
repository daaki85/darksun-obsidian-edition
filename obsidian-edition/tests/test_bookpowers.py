"""The attacks that the monster books give the mod's creatures (dsloader/bookpowers.py): kinds, powers and the
game's pick of a special action, run on its own code."""
import os
import struct
import unittest

try:
    import unicorn
    from unicorn import x86_const as x86
except ImportError:
    unicorn = None

from dsloader import acidbreath, bookpowers, gamepatch, gff, islesrules, monsters

SL = os.environ.get("DSUN_SL")
PATCHES = {p.name: p for p in gamepatch.PATCHES}


def table(exe):
    """The kinds' table of the game with every patch in."""
    exe = bytearray(exe)
    for p in gamepatch.PATCHES:
        exe[p.offset:p.offset + len(p.replacement)] = p.replacement
    return monsters.MonsterTables(lambda at, n: bytes(exe[0x5400 + at:0x5400 + at + n]), 0)


class DataTests(unittest.TestCase):
    def test_profiles(self):
        """One save a round: the blow that paralyses is a set of its own, the first, with a single attack."""
        for rules, kind in ((islesrules.FLOATER, bookpowers.FLOATER), (islesrules.WALL_WALKER, bookpowers.WALL_WALKER)):
            self.assertEqual(rules.sl_kind, kind)
            self.assertEqual(rules.strikes[0][0], 1)
        self.assertEqual(sum(n for n, *_ in islesrules.FLOATER.strikes), 6)
        self.assertEqual(sum(n for n, *_ in islesrules.WALL_WALKER.strikes), 3)
        self.assertEqual(islesrules.GIANT.sl_kind, bookpowers.GIANT)
        self.assertEqual(islesrules.OBSIDIAN_GOLEM.sl_kind, bookpowers.OBSIDIAN)

    def test_records(self):
        """The paralyses last 1d6 and 2d6 rounds and are the same otherwise; the rock 2d10, the smash 4d8."""
        brief, hold = (bytes.fromhex(bookpowers.POWERS[n][1]) for n in (bookpowers.BRIEF, bookpowers.HOLD))
        self.assertEqual([k for k in range(32) if brief[k] != hold[k]], [4])
        self.assertEqual((brief[4], hold[4]), (6 << 4 | 1, 6 << 4 | 2))
        rock, smash = (bytes.fromhex(bookpowers.POWERS[n][1]) for n in (bookpowers.ROCK, bookpowers.SMASH))
        self.assertEqual((rock[0x1D] >> 3, rock[0x1E]), (2, 10))
        self.assertEqual((smash[0x1D] >> 3, smash[0x1E]), (4, 8))
        for game, ours in bookpowers.POWERS.values():
            self.assertEqual((len(bytes.fromhex(game)), len(bytes.fromhex(ours))), (32, 32))

    def test_body(self):
        """DSCLOG makes a dead golem of obsidian the rubble by the same kind."""
        with open(os.path.join(os.path.dirname(__file__), "..", "dos", "dsclog.asm"), encoding="cp437") as f:
            self.assertIn(f"OBSIDIAN_KIND equ {bookpowers.OBSIDIAN} ", f.read())


@unittest.skipUnless(SL and os.path.isfile(os.path.join(SL, "DSUN.EXE")), "needs the game's folder (DSUN_SL)")
class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(SL, "DSUN.EXE"), "rb") as f:
            cls.exe = f.read()
        with open(os.path.join(SL, "SEGOBJEX.GFF"), "rb") as f:
            cls.objects = gff.read_gff(f.read())

    def test_originals(self):
        for name, p in PATCHES.items():
            if name.startswith(("book_", "floater_fire", "special_actions")):
                self.assertEqual(self.exe[p.offset:p.offset + len(p.original)], p.original, name)

    def test_free(self):
        """No creature of the game's has our kinds, and no item or trap casts our two new powers."""
        at = monsters.RDFF_CREATURE + monsters.CREATURE_KIND
        used = {struct.unpack_from("<H", c, at)[0] for (kind, _), c in self.objects.items()
                if kind == "RDFF" and len(c) >= monsters.RDFF_SHEET}
        used = {k for k in used if k < monsters.KIND_COUNT}  # (the rest are items)
        self.assertFalse(used & set(bookpowers.PROPERTIES))
        kinds = struct.unpack_from(f"<{monsters.KIND_COUNT}I", self.exe, gamepatch.KINDS_FILE)
        self.assertFalse([k for k in used if kinds[k] >> bookpowers.SMASH_BIT & 1 or kinds[k] >> bookpowers.ROCK_BIT & 1])

    def test_words(self):
        said = {kind: monsters.describe(table(self.exe).defences(kind, False)) for kind in bookpowers.PROPERTIES}
        self.assertEqual(said[bookpowers.FLOATER], ["Takes 2.5 times the damage from fire.",
                                                    "Its hits also bring paralysis (2d6 rounds)."])
        self.assertIn("Its hits also bring paralysis (1d6 rounds).", said[bookpowers.WALL_WALKER])
        self.assertEqual(said[bookpowers.GIANT], ["Throws a rock for 2d10 one turn in four."])
        self.assertEqual(said[bookpowers.OBSIDIAN][0], "Only +1 or better weapons hurt it.")
        self.assertIn("Smashes its fists together for 4d8 one turn in four (a save halves).", said[bookpowers.OBSIDIAN])

    @unittest.skipUnless(unicorn, "needs unicorn")
    def test_special_actions(self):
        """The routine as the game's, for every bit and roll, and the smash's: run beside the game's."""
        ours = PATCHES["special_actions"].replacement
        games = self.exe[bookpowers.ROUTINE:bookpowers.ROUTINE + len(ours)]
        tables = self.exe[0x48F30:0x48F30 + 22]
        for bit in range(32):
            for roll in (0, 0x1FFF, 0x2000, 0x7FFF):
                for kind in (0, 1):
                    new, old = (self.run_pick(code, tables, 1 << bit, roll, kind) for code in (ours, games))
                    if bit == bookpowers.SMASH_BIT:
                        old = bookpowers.SMASH if kind and roll < 0x2000 else 0xFFFF
                    elif bit == acidbreath.SPECIAL_BIT and old != 0xFFFF:
                        old = acidbreath.POWER
                    self.assertEqual(new, old, (bit, roll, kind))

    def run_pick(self, code, tables, bits, roll, kind):
        CODE, DATA, STACK, STUBS = 0x10000, 0x30000, 0x50000, 0x60000
        mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        mu.mem_map(0, 0x100000)
        code = bytearray(code)
        # the segments the game puts into the far calls: a stub each
        for at in range(len(code) - 4):
            if code[at] == 0x9A and code[at + 1:at + 5] in (b"\x52\x04\0\0", b"\x22\x08\0\0", b"\x20\0\xC0\x05"):
                code[at + 3:at + 5] = struct.pack("<H", STUBS >> 4)
        base = bookpowers.ROUTINE - bookpowers.OVERLAY
        mu.mem_write(CODE + base, bytes(code))
        # 0452h: CX bytes from DS:arg to SS:arg; 0822h: rand(); 0020h: has the creature the bit AL?
        mu.mem_write(STUBS + 0x452, bytes.fromhex("558bec1e0656578cd88ed8" "8b7606" "8b7e0a" "8e460c" "fcf3a4" "5f5e071f5dca0800"))
        mu.mem_write(STUBS + 0x822, b"\xB8" + struct.pack("<H", roll) + b"\xCB")
        mu.mem_write(STUBS + 0x20, bytes.fromhex("558bec5153") + b"\x8A\x4E\x08" + b"\x66\xB8" + struct.pack("<I", bits)
                     + bytes.fromhex("66d3e8" "2401" "5b595dcb"))
        mu.mem_write(DATA + 0x5D0, tables)
        mu.mem_write(DATA + 0x1665, struct.pack("<HH", 0x3000, DATA >> 4))
        mu.mem_write(DATA + 0x3000 + 0x16, struct.pack("<H", kind))
        for reg, value in ((x86.UC_X86_REG_CS, CODE >> 4), (x86.UC_X86_REG_DS, DATA >> 4), (x86.UC_X86_REG_SS, STACK >> 4)):
            mu.reg_write(reg, value)
        mu.mem_write(STACK + 0x1000, struct.pack("<HHH", 0xFFF0, 0, 0))
        mu.reg_write(x86.UC_X86_REG_SP, 0x1000)
        mu.emu_start(CODE + base, 0xFFF0, count=2000)
        self.assertEqual(mu.reg_read(x86.UC_X86_REG_SP), 0x1004)
        return mu.reg_read(x86.UC_X86_REG_AX)


if __name__ == "__main__":
    unittest.main()
