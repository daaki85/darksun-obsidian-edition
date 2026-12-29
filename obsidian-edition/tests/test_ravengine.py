"""Shattered Lands' engine fixes found missing in Wake of the Ravager by the engine fixes' audit (2026-11-28,
GAME-BUGS.md): the Loader's patches at the sequel's addresses (with DSUN_WOTR, its DSUN.EXE's bytes) and
DSCLOG2's sites run in an emulated CPU (needs nasm and unicorn, else skipped): a natural 20 and "can't save"
(SAVE_SUM, SAVE_NAT, sites 220-221), the quiver's last arrow (AMMO_CAP, AMMO_TURN, AMMO_OKAY, 217-219) and Hasted
and Slowed in the DAM lines (SPEED_HALVES: the sequel's speed routine's effects, as ravlog's SPEED_EFFECTS)."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import gamepatch, ravager, ravlog  # noqa: E402
import test_ravkits  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

WOTR = os.environ.get("DSUN_WOTR")
TSR, SS = 0x1000, 0x4000
HALT = 0xFFF0
BP = 0x7F0  # (the game's frame in SS: its locals under, its arguments over)
ZF, CF, SF, OF = 0x40, 0x01, 0x80, 0x800
FIXES = ("scare_elves", "save_natural", "save_sum", "save_nat", "ammo_cap", "ammo_turn", "ammo_okay_1",
         "ammo_okay_2", "ammo_okay_3", "script_buffer")


class PatchTests(unittest.TestCase):
    def test_new_as_okay(self):
        """23 of SL's 24 tests for Okay, each a jz made jbe or a jnz ja; the attack command's three AMMO_OKAY's."""
        patches = {p.name: p for p in ravager.PATCHES}
        okay = [p for p in ravager.PATCHES if p.name.startswith(("new_okay_", "ammo_okay_", "area_struck"))]
        self.assertEqual(len(okay), 23)
        for p in okay:
            self.assertEqual(p.original[:5], bytes.fromhex("26807f1401"), p.name)
            self.assertEqual(p.replacement[-1], {0x74: 0x76, 0x75: 0x77}[p.original[-1]], p.name)
        for name in FIXES:
            self.assertIn(name, patches)
        self.assertEqual(patches["script_buffer"].replacement[2:], struct.pack("<I", gamepatch.SCRIPT_BUFFER))

    @unittest.skipUnless(WOTR, "needs DSUN_WOTR (Wake of the Ravager's folder)")
    def test_the_sequels_bytes(self):
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        for p in ravager.PATCHES:
            if p.name in FIXES or p.name.startswith("new_okay_"):
                self.assertEqual(exe[p.offset:p.offset + len(p.original)], p.original, p.name)


@unittest.skipUnless(Uc and shutil.which("nasm"), "needs unicorn and nasm")
class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(test_ravkits.ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def setUp(self):
        self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.mu.mem_map(0, 0x100000)
        self.mu.mem_write(TSR * 16, self.image)
        self.mu.mem_write(TSR * 16 + HALT, b"\xf4" * 16)

    def frame(self, at, value, size=2):
        self.mu.mem_write(SS * 16 + BP + at, struct.pack("<h" if size == 2 else "<b", value))

    def local(self, at, size=2):
        data = bytes(self.mu.mem_read(SS * 16 + BP + at, size))
        return struct.unpack("<h" if size == 2 else "<b", data)[0]

    def word(self, name):
        return struct.unpack("<h", bytes(self.mu.mem_read(TSR * 16 + self.sym[name], 2)))[0]

    def site(self, routine, **regs):
        """ROUTINE entered as SITE leaves it (the INT's frame on the stack, the game's BP); its flags as it returns."""
        sp = BP - 0x40
        self.mu.mem_write(SS * 16 + sp, struct.pack("<HHH", HALT, TSR, 0x202))
        for name, value in dict(cs=TSR, ds=SS, es=SS, ss=SS, esp=sp, eflags=0x2, ebp=BP, **regs).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(TSR * 16 + self.sym[routine], TSR * 16 + HALT, count=2000)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_IP), HALT)
        return self.mu.reg_read(r.UC_X86_REG_EFLAGS)

    def save(self, d20, modifiers, bonus, needed):
        """A save's total as the sequel's routine leaves it: the d20 in [BP-2], SAVE_SUM with the modifiers,
        SAVE_NAT with the race's or CON's bonus; the number needed in [BP-1]."""
        self.frame(-2, d20, 1)
        self.frame(-1, needed, 1)
        self.site("save_sum", eax=modifiers & 0xFF)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DL), self.local(-2, 1) & 0xFF)
        self.site("save_nat", eax=bonus & 0xFF)
        return self.local(-2, 1)

    def test_a_natural_20_saves(self):
        self.assertEqual(self.save(20, -3, 0, 18), 18)  # (short of it: made the number needed)
        self.assertEqual(self.save(20, 2, 1, 18), 23)  # (over it: kept)
        self.assertEqual(self.save(19, -3, 0, 18), 16)  # (not a natural 20: as rolled)

    def test_cant_save_isnt_saved_on_a_20(self):
        self.assertEqual(self.save(20, -100, 0, 10), -80)
        self.assertEqual(self.save(20, -100, 7, 10), -73)

    def test_the_sum_stays_in_its_byte(self):
        self.assertEqual(self.save(19, 100, 7, 10), 117)  # (110 then the bonus: not 126 wrapped)
        self.assertEqual(self.save(1, -120, 0, 10), -110)
        self.assertEqual(self.word("sv_nat") & 0xFF, 0)

    def shot(self, attacker, attacks, arrows, made=0):
        """AMMO_CAP: a shot of ATTACKS a round by ATTACKER ([BP+0Eh]), MADE of them made ([BP-0Ch]), ARROWS left ([BP-8])."""
        self.frame(0x0E, attacker)
        self.frame(-0x0A, attacks)
        self.frame(-8, arrows)
        self.frame(-0x0C, made)
        self.site("ammo_cap")
        self.assertEqual(self.local(-0x0A), min(attacks, made + arrows))
        self.assertEqual(self.word("ammo_real"), attacks if made + arrows < attacks else -1)

    def turn(self, made):
        """AMMO_TURN with MADE attacks made: whether the game's "jl" (round not spent) is taken."""
        flags = self.site("ammo_turn", eax=made)
        self.assertTrue(flags & 0x200)  # (interrupts back on: off, the game stops answering)
        return bool(flags & SF) != bool(flags & OF)

    def okay(self, attacker, status):
        """AMMO_OKAY in the attack command (its attacker [BP-0Eh]) for a target of STATUS: whether the jbe
        (Okay, or New) is taken."""
        self.mu.mem_write(SS * 16 + 0x100 + 0x14, bytes((status,)))
        self.frame(-0x0E, attacker)
        flags = self.site("ammo_okay", ebx=0x100)
        self.assertTrue(flags & 0x200)  # (interrupts back on)
        return bool(flags & (ZF | CF))

    def test_a_party_archer_keeps_the_turn(self):
        self.shot(0, 2, 1)
        self.assertTrue(self.turn(1))  # (one of two made: not spent)
        self.assertEqual(self.word("ammo_out"), 0)
        self.assertFalse(self.okay(0, 1))  # (its target, Okay, answers as fallen: the turn goes on)
        self.assertTrue(self.okay(1, 1))  # (another's: the game's)
        self.assertEqual(self.word("ammo_real"), -1)

    def test_the_shots_made_count(self):
        """One of two made and an arrow left: it is shot, for a member, the computer's too, and a monster (#1686)."""
        for attacker, on in ((0, False), (3, True), (5, False)):
            if attacker < 4:
                self.computer(attacker, on)
            for attacks, arrows, made in ((2, 1, 1), (3, 1, 2), (4, 2, 2)):
                self.shot(attacker, attacks, arrows, made)
                self.assertTrue(self.turn(made))  # (none shot yet: the round goes on)
                self.shot(attacker, attacks, arrows, made)
                self.assertFalse(self.turn(attacks))
                self.assertEqual(self.word("ammo_out"), -1)
            self.shot(attacker, 4, 1, 2)
            self.assertEqual(self.turn(3), attacker == 0)  # (a shot due and no arrow: only a person's turn stays)

    def test_a_monster_and_a_shot_not_cut(self):
        self.shot(5, 2, 1)
        self.assertFalse(self.turn(1))  # (the game's way: against the cut)
        self.assertEqual(self.word("ammo_out"), -1)
        self.assertTrue(self.okay(5, 1))
        self.frame(0x0E, 0)
        self.frame(-0x0A, 2)
        self.assertTrue(self.turn(1))  # (no cut: against [BP-0Ah])
        self.assertFalse(self.turn(2))
        self.assertEqual(self.word("ammo_out"), -1)

    def test_a_round_spent(self):
        self.shot(1, 2, 1)
        self.assertFalse(self.turn(2))
        self.assertEqual(self.word("ammo_out"), -1)
        self.assertFalse(self.okay(1, 2))  # (a fallen target: the game's answer, fallen)
        self.assertTrue(self.okay(1, 0))  # (New counts as Okay)

    def computer(self, member, on):
        """MEMBER under Computer Control or not (its creature's record, at 9000:0)."""
        self.mu.mem_write(SS * 16 + 0x19C9, struct.pack("<HH", 0, 0x9000))
        self.mu.mem_write(0x90000 + member * 0x31 + 0x18, bytes((0x20 if on else 0xDF,)))

    def test_a_computers_empty_bow_ends_its_turn(self):
        """The computer shot an empty bow for ever, its turn kept (Draj's balance plays, 2026-12-22)."""
        for member in (0, 3):
            self.computer(member, True)
            self.shot(member, 2, 0)
            self.assertFalse(self.turn(0))  # (spent)
            self.assertEqual(self.word("ammo_out"), -1)
            self.assertTrue(self.okay(member, 1))  # (the target stands: the command ends the turn)
            for attacks, arrows, made in ((2, 1, 1), (3, 1, 2)):  # (or some shot, and arrows left: 2026-12-26)
                self.shot(member, attacks, arrows)
                self.assertFalse(self.turn(made))
                self.assertEqual(self.word("ammo_out"), -1)
            self.computer(member, False)
            self.shot(member, 2, 0)
            self.assertTrue(self.turn(0))  # (a person's: the turn stays, to ready arrows or draw a sword)
            self.assertEqual(self.word("ammo_out"), member)

    def speed(self, halves, *effects, who=2):
        """SPEED_HALVES for thing WHO with EFFECTS on it (and Bless on another): its halves."""
        base = (SS - (0x47E0 - 0x3E71)) * 16 + 0x24D
        records = [(who, e) for e in effects] + [(1, 42), (who + 1, 91)]
        for n, (owner, eid) in enumerate(records):
            self.mu.mem_write(base + n * 10, struct.pack("<H", owner) + bytes(4) + bytes((eid,)) + bytes(3))
        self.mu.mem_write(SS * 16 + 0x2100, struct.pack("<H", len(records)))
        sp = BP - 0x40
        self.mu.mem_write(SS * 16 + sp, struct.pack("<H", HALT))
        for name, value in dict(cs=TSR, ds=SS, es=SS, ss=SS, esp=sp, eax=halves, edx=who).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(TSR * 16 + self.sym["speed_halves"], TSR * 16 + HALT, count=2000)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DX), who)
        return self.mu.reg_read(r.UC_X86_REG_AX)

    def test_hasted_and_slowed(self):
        self.assertEqual(self.speed(3), 3)  # (neither: another's effects are not its own)
        self.assertEqual(self.speed(3, 42), 6)
        self.assertEqual(self.speed(3, 51), 6)
        self.assertEqual(self.speed(3, 91), 1)  # (rounded down, as the attack's)
        self.assertEqual(self.speed(4, 50), 2)  # (Impeded)
        self.assertEqual(self.speed(4, 52), 2)
        self.assertEqual(self.speed(4, 42, 91), 2)  # (Slowed before Hasted, as the speed routine asks)
        self.assertEqual(self.speed(4, 52, 42), 8)  # (Hasted before the other Slowed)
        self.assertEqual(self.speed(4, 69, 42), 4)  # (Paralyzed: a speed that changes nothing)

    def test_negative_plane_protections_save(self):
        """NPP_SAVE (84DDAh): the two words the effect's removal pushed (its target, effect 4Fh) left on the
        stack as the save's last two arguments: POISON's record (179, a save allowed) and level 6, where the
        game's "add sp,4 / push 6 / push 26h" asked Vampiric Touch's (38, no save). Nothing else moves."""
        sp = BP - 0x40
        self.mu.mem_write(SS * 16 + sp + 6, struct.pack("<HHH", 3, 0x4F, 0x1234))
        before = self.word("npp_count")
        self.site("npp_save", esi=3)
        self.assertEqual(struct.unpack("<HHH", bytes(self.mu.mem_read(SS * 16 + sp + 6, 6))), (179, 6, 0x1234))
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SP), sp + 6)  # (the INT's frame alone taken off)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_BP), BP)
        self.assertEqual(self.word("npp_count"), before + 1)

    @unittest.skipUnless(WOTR, "needs DSUN_WOTR (Wake of the Ravager's folder)")
    def test_negative_plane_protections_records(self):
        """The sequel's Vampiric Touch (38) allows no save (+1Fh bit 0 clear: the save routine answers "not
        saved"); POISON (179), which NPP_SAVE asks instead, allows one."""
        from dsloader import gff
        with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
            data = gff.read_gff(f.read())
        self.assertEqual(data[("DATA", 38)][0x1F] & 1, 0)
        self.assertEqual(data[("DATA", 179)][0x1F] & 1, 1)

    def test_the_logs_rule_is_the_helpers(self):
        """ravlog's SPEED_EFFECTS (the Characters tab's weapon_hits) and DSCLOG2's table: one order."""
        table = bytes(self.mu.mem_read(TSR * 16 + self.sym["speed_table"], 18))
        how = {0: None, 1: "/2", 2: "x2"}
        pairs = [(table[i], how[table[i + 1]]) for i in range(0, 16, 2)]
        self.assertEqual(table[16], 0xFF)
        self.assertEqual(pairs, [(e, h) for these, h in ravlog.EFFECTS["SPEED_EFFECTS"] for e in these])


if __name__ == "__main__":
    unittest.main()
