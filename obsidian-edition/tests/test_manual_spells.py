"""The spells as the manual has them (gamepatch.SPELLS_MANUAL): the record patches, Stinking Cloud's
round more (DSCLOG's STINK_SITE, and the Loader's duration texts), Chaos's INT exception
(CHAOS_SITE), Free Action's loop over the effects it removes, a classless creature's hit dice as
its level for saves (HD_SAVE_SITE), Color Spray and Hold Undead by level (SPRAY_SITE, HOLD_HD_SITE;
their handlers' tests in test_dsclog's NewSpellTests)."""
import os
import struct
import unittest

from dsloader import game, gamepatch, ravager

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None


class DurationBonusTests(unittest.TestCase):
    def test_stinking_cloud_round_more(self):
        manual = bytes(4) + bytes((0x41,)) + bytes(27)
        plain = bytes(4) + bytes((0x61,)) + bytes(27)
        self.assertEqual(game.duration_bonus(game.STINKING_CLOUD, manual), 1)
        self.assertEqual(game.duration_bonus(game.STINKING_CLOUD, plain), 0)
        self.assertEqual(game.duration_bonus(21, manual), 0)

    def test_the_patches_are_the_switchs(self):
        names = {p.name for p in gamepatch.PATCHES}
        self.assertTrue(set(gamepatch.SPELLS_MANUAL) <= names)

    def test_level_sites(self):
        """The three level patches: the switch's, each its own site at the bytes the game has."""
        by_name = {p.name: p for p in gamepatch.PATCHES}
        for name, offset, original, site in (
                ("classless_save_level", 0x79D8C, "8946fa", gamepatch.HD_SAVE_SITE),
                ("color_spray_level", 0x79F83, "837e143c750c", gamepatch.SPRAY_SITE),
                ("hold_undead_level", 0x7A345, "f7460e0001", gamepatch.HOLD_HD_SITE)):
            p = by_name[name]
            self.assertIn(name, gamepatch.SPELLS_MANUAL)
            self.assertEqual((p.offset, p.original.hex()), (offset, original))
            self.assertEqual(p.replacement, bytes((0xCD, gamepatch.VEC_CR_SPELLS, site)) + b"\x90" * (len(original) // 2 - 3))
        self.assertEqual(len({gamepatch.HD_SAVE_SITE, gamepatch.SPRAY_SITE, gamepatch.HOLD_HD_SITE,
                              gamepatch.CHAOS_SITE}), 4)

    def test_records(self):
        """Minute Meteors' five globes of 1d4 and Flame Arrow's 5d6 a bolt: the switch's record bytes."""
        by_name = {p.name: p for p in gamepatch.PATCHES}
        for name, offset, original, replacement in (
                ("meteors_count", 0x41F70 + 33 * 32, "06", "16"),
                ("meteors_damage", 0x41F70 + 33 * 32 + 0x1C, "200104", "000904"),
                ("flame_arrow_damage", 0x41F70 + 28 * 32 + 0x1C, "a00506", "002906")):
            p = by_name[name]
            self.assertIn(name, gamepatch.SPELLS_MANUAL)
            self.assertEqual((p.offset, p.original.hex(), p.replacement.hex()), (offset, original, replacement))
        self.assertEqual(by_name["meteors_count"].replacement[0] >> 2, 5)

    def test_dsclog_knows_the_sites(self):
        """DSCLOG's numbers for the three sites are gamepatch's."""
        asm = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog.asm")
        with open(asm, encoding="latin-1") as f:
            text = f.read()
        for name, number in (("HD_SAVE_SITE", 71), ("SPRAY_SITE", 72), ("HOLD_HD_SITE", 73), ("TURN_SITE", 76),
                             ("FLAME_SITE", 77)):
            self.assertIn(f"{name} equ NS_IMAGE + {number}", text)
            self.assertEqual(getattr(gamepatch, name), gamepatch.NS_IMAGE + number)


@unittest.skipIf(Uc is None, "unicorn is not installed")
class FreeActionLoopTests(unittest.TestCase):
    """The patched handler (79406h-79432h) run with its far calls as stand-ins: the effects removed,
    in order, by spell and by whether the creature is Poisoned."""
    BASE = 0x79406

    def run_from(self, entry: int, poisoned: bool):
        code = bytearray(0x2D)
        for p in gamepatch.PATCHES:
            if p.offset >= self.BASE and p.offset + len(p.replacement) <= self.BASE + len(code) and p.name.startswith("free_action"):
                code[p.offset - self.BASE:p.offset - self.BASE + len(p.replacement)] = p.replacement
        # (the two far calls made near calls to a stand-in at +100h, which notes [sp+4], the
        # effect's id, in a list at 0:5000h, its count at 0:4FFEh; the end, 79430h, an HLT)
        code += bytes(0x100 - len(code))
        for at in (0x79409, 0x79425):
            o = at - self.BASE
            code[o:o + 5] = bytes((0xE8,)) + struct.pack("<H", 0x100 - (o + 3)) + b"\x90\x90"
        code[0x79430 - self.BASE] = 0xF4
        code += bytes.fromhex("5589e58b46068b1efe4f88870050ff06fe4f5dc3")
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        cs = 0x1000
        mu.mem_write(cs * 16, bytes(code))
        # the effect bitset: a far pointer at [bp+0Ah] (bp 0x7F00), its +4 bit 8 Poisoned
        mu.mem_write(0x7F0A, struct.pack("<HH", 0x7E00, 0))
        mu.mem_write(0x7E04, bytes((0x08 if poisoned else 0,)))
        for name, value in dict(cs=cs, ds=0, es=0, ss=0, esp=0x7000, ebp=0x7F00, edi=5).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(cs * 16 + entry - self.BASE, cs * 16 + 0x79430 - self.BASE, count=500)
        n = struct.unpack("<H", mu.mem_read(0x4FFE, 2))[0]
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7000)
        return list(mu.mem_read(0x5000, n))

    def test_free_action(self):
        self.assertEqual(self.run_from(0x79422, False), [0x33, 0x2F, 0x22])
        self.assertEqual(self.run_from(0x79422, True), [0x33, 0x2F])

    def test_remove_paralysis(self):
        self.assertEqual(self.run_from(0x7942C, False), [0x2F, 0x22])
        self.assertEqual(self.run_from(0x7942C, True), [0x2F])


@unittest.skipIf(Uc is None, "unicorn is not installed")
class RemoveCurseTests(unittest.TestCase):
    """Remove Curse's patched handler in both games (gamepatch's remove_curse_ends_curse, ravager's
    remove_curse_ends_curse_rav) run with the end of the effects' loop it jumps into, the game's bytes
    written here, its far call to the routine that ends an effect a near call to a stand-in that notes the
    effect: a lowered STR is put back, Cursed is ended, and the handler leaves by its end."""
    # name, patches, the loop's end (its bytes, the far call at +2), the handler's end, the loop's start,
    # the sheet's and the creature's pointers ([bp-n]), the STR's offsets in them, Cursed, the success flag's byte
    GAMES = (("remove_curse_ends_curse", gamepatch.PATCHES, 0x793C0,
              "50579a4d00980583c404800c02ff46fe837efe4a72a9e95704", 0x79830, 0x7937F, 8, 0x0C, 0x1B, 0x22, 12, False),
             ("remove_curse_ends_curse_rav", ravager.PATCHES, 0x6615D,
              "50579a4d00080683c4048b5e12800f02ff46fe837efe7172a6e9b908", 0x66A32, 0x6611C, 6, 0x0A, 0x15, 0x19,
              0x16, True))

    def run_game(self, game_row, strength: int, score: int):
        name, patches, loop, tail, end, again, sheet, crt, s_str, c_str, cursed, flag_bp = game_row
        patch = next(p for p in patches if p.name == name)
        base = loop & ~0xFFF
        code = bytearray(0x2000)
        code[patch.offset - base:patch.offset - base + len(patch.replacement)] = patch.replacement
        tail = bytearray.fromhex(tail)
        tail[2:7] = bytes((0xE8,)) + struct.pack("<H", 0x1F00 - (loop - base + 5)) + b"\x90\x90"
        code[loop - base:loop - base + len(tail)] = tail
        code[end - base] = code[again - base] = 0xF4
        code[0x1F00:0x1F00 + 20] = bytes.fromhex("5589e58b46068b1efe4f88870050ff06fe4f5dc3")
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        cs = 0x1000
        mu.mem_write(cs * 16, bytes(code))
        bp = 0x7F00
        mu.mem_write(bp - sheet, struct.pack("<HH", 0x6000, 0))
        mu.mem_write(bp - crt, struct.pack("<HH", 0x6100, 0))
        mu.mem_write(0x6000 + s_str, bytes((score,)))
        mu.mem_write(0x6100 + c_str, bytes((strength,)))
        mu.mem_write(bp + 0x12, struct.pack("<H", 0x6200))  # (the sequel's flag byte's pointer)
        for reg, value in dict(cs=cs, ds=0, es=0, ss=0, esp=0x7000, ebp=bp, edi=5, esi=0x6200).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(cs * 16 + patch.offset - base, cs * 16 + end - base, count=200)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), end - base)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7000)
        n = struct.unpack("<H", mu.mem_read(0x4FFE, 2))[0]
        return (list(mu.mem_read(0x5000, n)), mu.mem_read(0x6100 + c_str, 1)[0], mu.mem_read(0x6200, 1)[0] & 2,
                cursed)

    def test_both_games(self):
        for row in self.GAMES:
            with self.subTest(row[0]):
                ended, strength, flag, cursed = self.run_game(row, 9, 16)  # STR lowered: put back
                self.assertEqual((ended, strength, flag), ([cursed], 16, 2))
                ended, strength, flag, cursed = self.run_game(row, 16, 16)  # STR as it is
                self.assertEqual((ended, strength), ([cursed], 16))
                ended, strength, flag, cursed = self.run_game(row, 18, 16)  # STR raised (Strength): kept
                self.assertEqual((ended, strength), ([cursed], 18))

    def test_the_switches(self):
        self.assertIn("remove_curse_ends_curse", gamepatch.SPELLS_MANUAL)
        self.assertIn("bestow_curse_until_removed", gamepatch.SPELLS_MANUAL)
        self.assertIn("remove_curse_ends_curse_rav", ravager.RAV_SPELLS_MANUAL)
        record = next(p for p in gamepatch.PATCHES if p.name == "bestow_curse_until_removed")
        self.assertEqual((record.offset, struct.unpack("<h", record.replacement)[0]),
                         (0x41F70 + 104 * 32 + 7, game.PERMANENT))
        spell, field, was, now = ravager.RAV_SPELL_FIXES["bestow_curse_lasting"]
        self.assertEqual((spell, struct.unpack_from("<h", now, 7 - field)[0]), (158, game.PERMANENT))

    def test_the_games_bytes(self):
        """The loop's end written above is each game's (with the games' files: DSUN_SL, DSUN_WOTR)."""
        for row, env in zip(self.GAMES, ("DSUN_SL", "DSUN_WOTR")):
            folder = os.environ.get(env)
            if not folder:
                continue
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                exe = f.read()
            tail = bytes.fromhex(row[3])
            self.assertEqual(exe[row[2]:row[2] + len(tail)], tail, row[0])


@unittest.skipIf(Uc is None, "unicorn is not installed")
class DispelSkipsCurseTests(unittest.TestCase):
    """Dispel Magic's loop over the effects with dispel_skips_curse (each game's own copy patched, with the
    games' files: DSUN_SL, DSUN_WOTR): its table lookup run for an effect, which reaches the skip for Cursed
    and the ten the game already leaves alone, and the d100 for the others."""
    # the lookup's start (mov [bp-n],ax), its end (the roll), the skip, the module's CS base, Cursed, one
    # the game left alone, one it dispels
    GAMES = (("DSUN_SL", gamepatch.PATCHES, 0x79308, 0x79326, 0x79369, 0x78BA0, 12, 19, 7),
             ("DSUN_WOTR", ravager.PATCHES, 0x6609F + 3, 0x660C0, 0x66106, 0x642E0, 22, 27, 9))

    def reaches(self, row, exe: bytes, effect: int) -> int:
        _, patches, start, roll, skip, base, *_ = row
        image = bytearray(exe[base:base + 0x10000])
        for p in patches:
            if base <= p.offset < base + 0x10000 and p.name.startswith("dispel_skips_curse"):
                image[p.offset - base:p.offset - base + len(p.replacement)] = p.replacement
        image[roll - base] = image[skip - base] = 0xF4
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x200000)
        cs = 0x1000
        mu.mem_write(cs * 16, bytes(image))
        for reg, value in dict(cs=cs, ds=0, es=0, ss=0, esp=0x7000, ebp=0x7F00, eax=effect).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(cs * 16 + start - base, 0xFFFFF, count=100)
        return mu.reg_read(r.UC_X86_REG_IP) - 1 + base  # (the HLT's own address)

    def test_both_games(self):
        for row in self.GAMES:
            folder = os.environ.get(row[0])
            if not folder:
                continue
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                exe = f.read()
            with self.subTest(row[0]):
                cursed, kept, dispelled = row[6:]
                self.assertEqual(self.reaches(row, exe, cursed), row[4])
                self.assertEqual(self.reaches(row, exe, kept), row[4])
                self.assertEqual(self.reaches(row, exe, dispelled), row[3])


if __name__ == "__main__":
    unittest.main()
