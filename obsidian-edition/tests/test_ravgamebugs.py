"""Shattered Lands' fixes of the game's own bugs carried to Wake of the Ravager (GAME-BUGS.md's sequel table):
DSCLOG2's GL_ARMOUR (site 242: the gladiator's armour optimisation only with armour on) run in an emulated CPU
on a party member's items in fake memory, its PSP_SCORES (site 198's: the most PSP from the member's own CON,
INT and WIS), its AI_WALL (site 243: the computer's wall across the line of fire), its KREEN_CLAWS (site 244: a party
thri-kreen's claws and bite edged), and the Loader's data fixes (an archer's pointer, the roster's
DELETE, Slay Living's description, CHOOSE A SPELL's grid) against the sequel's files (DSUN_WOTR). Needs nasm
and unicorn for the helper's part."""

import itertools
import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, gamepatch, gff, ravager, ravlog, spelltexts  # noqa: E402
from test_ravkits import ASM  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

TSR, GDS, SS = 0x1000, 0x6000, 0x7000
CREATURES, ITEMS, TYPES, SHEETS = 0x4800, 0x4900, 0x4A00, 0x4B00
FIGHTERS = GDS + 0x3F49 - 0x47E0  # (the combatants' segment: DSCLOG2's FIGHTERS_SEG)
HLT = 0xFFF0
SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class GladiatorArmourTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def setUp(self):
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(TSR * 16 + HLT, b"\xF4")
        mu.mem_write(GDS * 16 + 0x19C1, struct.pack("<HH", 0, ITEMS))
        mu.mem_write(GDS * 16 + 0x19C9, struct.pack("<HH", 0, CREATURES))
        mu.mem_write(GDS * 16 + 0x19CD, struct.pack("<HH", 0, TYPES))
        for c in range(4):  # (every creature's item lists empty: 9999)
            mu.mem_write(CREATURES * 16 + c * 0x31 + 8, struct.pack("<HHH", 9999, 9999, 9999))

    def wear(self, creature: int, slot: int, kind_flags: int = 0x80, worn: int = 2) -> None:
        """CREATURE's first list holding one item (thing 10, kind 1: an item), item 0 of type 5 in SLOT."""
        mu = self.mu
        mu.mem_write(CREATURES * 16 + creature * 0x31 + 8, struct.pack("<H", 10))
        mu.mem_write(FIGHTERS * 16 + 0xC33 + 10 * 3, struct.pack("<BH", 1, 0))
        rec = bytearray(0x17)
        struct.pack_into("<H", rec, 4, 9999)  # (no next)
        struct.pack_into("<H", rec, 0x0A, 5)
        rec[0x13] = slot
        mu.mem_write(ITEMS * 16, bytes(rec))
        typ = bytearray(15)
        typ[0x0B], typ[0x05], typ[0x04] = kind_flags, worn, 0x05  # (armour, worn on the chest, leather)
        mu.mem_write(TYPES * 16 + 5 * 15, bytes(typ))

    def ac_test(self, gladiator: bool, thing: int = 2) -> bool:
        """The AC routine's test at site 242 (ES:BX the sheet, SI the thing): True where it gives the bonus."""
        mu = self.mu
        mu.mem_write(SHEETS * 16 + 0x10, struct.pack("<H", 0x40 if gladiator else 0x01))
        mu.mem_write(FIGHTERS * 16 + 0xC33 + thing * 3, struct.pack("<BH", 2, thing))
        sp = 0x7F0  # (INT's frame, the game's flags in it: RETF 2 gives back GL_ARMOUR's own)
        mu.mem_write(SS * 16 + sp - 6, struct.pack("<HHH", HLT, TSR, 0x202))
        for reg, value in dict(cs=TSR, ds=GDS, es=SHEETS, ss=SS, esp=sp - 6, ebx=0, esi=thing, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["gl_armour"], TSR * 16 + HLT, count=100000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_ESP) & 0xFFFF, sp)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_ES), SHEETS)
        self.assertTrue(mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x200)  # (interrupts back on)
        return not mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40

    def test_a_gladiator_in_armour(self):
        self.wear(2, 9)  # (chest)
        self.assertTrue(self.ac_test(True))

    def test_a_gladiator_with_none(self):
        self.assertFalse(self.ac_test(True))
        self.assertEqual(struct.unpack_from("<H", self.mu.mem_read(TSR * 16 + self.sym["hdr"] + 2118, 2))[0], 1)

    def test_not_a_gladiator(self):
        self.wear(2, 9)
        self.assertFalse(self.ac_test(False))

    def test_a_shield_or_pack_is_none(self):
        self.wear(2, 1)  # (the off hand: a shield's place)
        self.assertFalse(self.ac_test(True))
        self.wear(2, 14)  # (the backpack)
        self.assertFalse(self.ac_test(True))
        self.wear(2, 9, worn=3)  # (bracers of no material: not armour)
        self.mu.mem_write(TYPES * 16 + 5 * 15 + 4, bytes((0x40,)))
        self.assertFalse(self.ac_test(True))

    def test_the_chitinwards_arm_piece_is_armour(self):
        """The Chitinward's arm piece (a type KREEN_DX names, worn on the arms, of no material) is armour, as
        in SL's DSCLOG (#528); the same type data under another type number stays bracers."""
        from dsloader import ravager
        for kind, armour in ((ravager.KREEN_OWN, True), (ravager.KREEN_OWN + 1, True), (5, False)):
            self.wear(2, 0, worn=3)  # (the arms)
            self.mu.mem_write(TYPES * 16 + 5 * 15 + 4, bytes((0x40,)))
            self.mu.mem_write(ITEMS * 16 + 0x0A, struct.pack("<H", kind))
            self.mu.mem_write(TYPES * 16 + kind * 15, bytes(self.mu.mem_read(TYPES * 16 + 5 * 15, 15)))
            self.assertEqual(self.ac_test(True), armour, kind)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class PspScoresTests(unittest.TestCase):
    """KIT_MAX_PSP's PSP_SCORES (site 198, 95172h): the game's CON, INT and WIS bonuses taken off SI and the
    member's own put in, as DSCLOG's (test_dsclog's test_max_psp_scores) with the sequel's places: the
    creature's scores at +1Bh, the tables' segment in the word 7Dh back from the INT's way back (the
    routine's "mov dx,seg" at 950F7h), CON's, INT's and WIS's tables at EFh, F7h, FFh + the score, the
    creation screen's record at DS:142Dh."""
    CODE, BACK, TABLES, MADE = 0x2000, 0x0200, 0x5000, 0x5800

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def run_scores(self, con, intel, wis, made_wis, si=200):
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(self.CODE * 16 + self.BACK, b"\xF4")
        mu.mem_write(self.CODE * 16 + self.BACK - (0x95175 - 0x950F8), struct.pack("<H", self.TABLES))
        tables = bytes(range(8)) + bytes(range(7)) + b"\0" + bytes(range(20, 35, 2)) + bytes(range(8)) + bytes((8, 8, 10))
        mu.mem_write(self.TABLES * 16 + 0xEF + 15, tables)
        mu.mem_write(self.TABLES * 16 + 0xFF + 183 - 256, struct.pack("b", -100))  # (a stray WIS of 183: signed)
        bp = 0x600
        mu.mem_write(SS * 16 + bp - 4, struct.pack("<HH", 5 * 0x31, CREATURES))
        mu.mem_write(SS * 16 + bp - 8, struct.pack("<HH", 0x40, SHEETS))
        mu.mem_write(CREATURES * 16 + 5 * 0x31 + 0x1B, bytes((con, intel, wis)))
        mu.mem_write(GDS * 16 + 0x142D, struct.pack("<HH", 0, self.MADE))
        mu.mem_write(self.MADE * 16 + 0x1D, bytes((made_wis,)))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp - 6, struct.pack("<HHH", self.BACK, self.CODE, 0x2))
        for reg, value in dict(cs=TSR, ds=GDS, es=0, ss=SS, esp=sp - 6, ebp=bp, ebx=0, esi=si, eax=0x1111,
                               ecx=0x3333, edx=0x4444, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["kit_max_psp"], self.CODE * 16 + self.BACK, count=100000)
        self.assertEqual([mu.reg_read(x) & 0xFFFF for x in (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX,
                                                             r.UC_X86_REG_DX, r.UC_X86_REG_ES, r.UC_X86_REG_SP)],
                         [0x1111, 0x40, 0x3333, 0x4444, SHEETS, sp])
        return (mu.reg_read(r.UC_X86_REG_SI) & 0xFFFF) - si

    def test_the_members_own_scores(self):
        whole = bytes(14) + bytes(range(8)) + bytes(range(7)) + b"\0" + bytes(range(20, 35, 2)) + bytes(range(8)) \
            + bytes((8, 8, 10)) + bytes(16)
        game_term = lambda off, score: struct.unpack("b", whole[off + score - 1:off + score])[0] if score >= 15 else 0
        own = lambda score: max(min(score, 25) - 15, 0) if score >= 15 else 0
        for con, intel, wis, made_wis in ((10, 10, 10, 18), (16, 16, 16, 16), (16, 16, 16, 22), (22, 22, 20, 14),
                                          (23, 23, 23, 15), (25, 25, 25, 25), (14, 15, 14, 25), (16, 16, 16, 183)):
            with self.subTest(con=con, intel=intel, wis=wis, made_wis=made_wis):
                made = -100 if made_wis == 183 else game_term(16, made_wis)
                game_sum = game_term(0, con) + game_term(8, intel) + (made if wis >= 15 else 0)
                own_sum = own(con) + own(intel) + (2 * min(wis, 25) - 10 if wis >= 15 else 0)
                self.assertEqual(self.run_scores(con, intel, wis, made_wis), own_sum - game_sum)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class AiWallTests(unittest.TestCase):
    """AI_WALL (site 243, 5EE6Bh: the computer's cast pushing its two points, the cell [BP-2], [BP-4]): a wall
    (WALL_SPELLS) across the line from the caster (DS:67C5h + SI x 25h, in sixteenths) WALL_HALF either way
    (23 each way on the slant); anything else both points at the cell's middle, as the game had them. Point 1
    on top: x, y, then point 2 (DSCLOG's NS_WALL, test_dsclog's test_ai_wall)."""
    CODE = 0x3000  # (past the helper at TSR: its image and tail run past 2000:0000)

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def cast(self, spell, caster_x, caster_y, cell=(10, 20)):
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        start, bp = self.CODE * 16 + 0x100, 0x600
        mu.mem_write(start, ravager._site(243, 0x28))
        mu.mem_write(0xF5 * 4, struct.pack("<HH", self.sym["site_int"], TSR))
        mu.mem_write(GDS * 16 + 0x67C5 + 5 * 0x25, struct.pack("<HH", caster_x, caster_y))
        mu.mem_write(SS * 16 + bp - 4, struct.pack("<HH", cell[1], cell[0]))
        for name, value in dict(cs=TSR, ds=GDS, ss=SS, esp=0x800, ebp=bp, eflags=0x202, esi=5, edi=spell,
                                eax=0x1111, ebx=0x2222, ecx=0x3333, edx=0x4444).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        # (unicorn runs no INT: the INT's frame pushed by hand, the way back past the site's byte)
        sp = 0x800 - 6
        mu.mem_write(SS * 16 + sp, struct.pack("<HHH", 0x102, self.CODE, 0x202))
        mu.reg_write(r.UC_X86_REG_ESP, sp)
        mu.emu_start(TSR * 16 + self.sym["site_int"], start + 0x28, count=100000)
        self.assertEqual([mu.reg_read(x) & 0xFFFF for x in (r.UC_X86_REG_SP, r.UC_X86_REG_SI, r.UC_X86_REG_DI,
                                                             r.UC_X86_REG_BP, r.UC_X86_REG_AX, r.UC_X86_REG_BX,
                                                             r.UC_X86_REG_CX, r.UC_X86_REG_DX, r.UC_X86_REG_DS)],
                         [0x7F8, 5, spell, bp, 0x1111, 0x2222, 0x3333, 0x4444, GDS])
        return struct.unpack("<4h", bytes(mu.mem_read(SS * 16 + 0x7F8, 8)))

    def test_walls_across_the_line(self):
        mid = (10 * 16 + 8, 20 * 16 + 8)
        self.assertEqual(self.cast(27, 0, 0), mid + mid)
        self.assertEqual(self.cast(54, mid[0] - 100, mid[1] + 10), (mid[0], mid[1] + 32, mid[0], mid[1] - 32))
        self.assertEqual(self.cast(208, mid[0] + 5, mid[1] - 90), (mid[0] + 32, mid[1], mid[0] - 32, mid[1]))
        self.assertEqual(self.cast(11, mid[0] - 50, mid[1] - 50), (mid[0] - 23, mid[1] + 23, mid[0] + 23, mid[1] - 23))
        self.assertEqual(self.cast(222, mid[0] - 50, mid[1] + 50), (mid[0] + 23, mid[1] + 23, mid[0] - 23, mid[1] - 23))

    def test_the_wall_spells_are_the_records_walls(self):
        """WALL_SPELLS is every record whose target (+0Ch) is 2, a wall (RESOURCE.GFF's: ravlog.spell_table)."""
        if not WOTR:
            self.skipTest("needs the sequel's files (DSUN_WOTR)")
        from dsloader import ravlog
        table, names = ravlog.spell_table(open(os.path.join(WOTR, "RESOURCE.GFF"), "rb").read())
        at, words = self.sym["wall_spells"], []
        while struct.unpack_from("<h", self.image, at)[0] != -1:
            words.append(struct.unpack_from("<H", self.image, at)[0])
            at += 2
        self.assertEqual(words, [s for s in range(len(names)) if table[s * 32 + 0x0C] == 2])


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class KreenClawsTests(unittest.TestCase):
    """KREEN_CLAWS (site 244, 5C86Dh): a party member's natural attack ([BP-2] -1, SI below 4) whose sheet
    ([BP-12h], 48h bytes) has race 8, a thri-kreen, slashing (10h) in place of crushing (8) in the damage
    kinds ([BP-14h]); a weapon's, a foe's or another race's kept. Then "cmp word [bp-0Ch],0", its flags."""

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def hit(self, race, si=1, item=-1, kinds=0x08, magic=0):
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(TSR * 16 + HLT, b"\xF4")
        mu.mem_write(GDS * 16 + 0x19C5, struct.pack("<HH", 0, SHEETS))
        mu.mem_write(SHEETS * 16 + 3 * 0x48 + 0x12, bytes((race,)))
        bp = 0x600
        mu.mem_write(SS * 16 + bp - 0x14, struct.pack("<HHHHHHHHHH", kinds, 3, 0, 0, magic & 0xFFFF, 0, 0, 0, 0, item & 0xFFFF))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp - 6, struct.pack("<HHH", HLT, TSR, 0x202))
        for reg, value in dict(cs=TSR, ds=GDS, es=0x1234, ss=SS, esp=sp - 6, ebp=bp, esi=si, eax=0x1111,
                               ebx=0x2222, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["kreen_claws"], TSR * 16 + HLT, count=100000)
        self.assertEqual([mu.reg_read(x) & 0xFFFF for x in (r.UC_X86_REG_SP, r.UC_X86_REG_ES, r.UC_X86_REG_AX,
                                                             r.UC_X86_REG_BX)], [sp, 0x1234, 0x1111, 0x2222])
        flags = mu.reg_read(r.UC_X86_REG_EFLAGS)
        self.assertEqual(bool(flags & 0x40), magic == 0)
        self.assertTrue(flags & 0x200)  # (interrupts back on)
        return struct.unpack("<H", bytes(mu.mem_read(SS * 16 + bp - 0x14, 2)))[0]

    def test_a_party_kreen_cuts(self):
        self.assertEqual(self.hit(8), 0x10)
        self.assertEqual(self.hit(8, kinds=0x1008, magic=1), 0x1010)

    def test_others_kept(self):
        self.assertEqual(self.hit(1), 0x08)           # (a human's fists)
        self.assertEqual(self.hit(8, si=5), 0x08)     # (a foe)
        self.assertEqual(self.hit(8, item=12), 0x08)  # (a weapon)
        self.assertEqual(self.hit(8, kinds=0x20), 0x20)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class BerserkTests(unittest.TestCase):
    """BERSERK (sites 245, 246): the add check's "no case" (822A1h, back to 0F1Eh) keeps a Berserk's (7) side in
    the far word [BP+0Ch] points at (the record's +9 to come: the thing SI's creature's +15h, or an older
    Berserk's kept side); the end's "no case" (827D6h, back to 12E9h) sends Berserk to Controlled's case (120Dh)."""
    CODE = 0x3000  # (past the helper; the effect routines' segment: HLT throughout, the way back read from IP)
    EFFECTS = GDS - (0x47E0 - 0x3E71)  # (DSCLOG2's EFFECTS_GAP)

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def add(self, effect, side=0, records=()):
        bp = 0x600
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(self.CODE * 16, b"\xF4" * 0x2000)
        mu.mem_write(GDS * 16 + 0x19C9, struct.pack("<HH", 0, CREATURES))
        mu.mem_write(FIGHTERS * 16 + 0xC33 + 6 * 3, struct.pack("<BH", 2, 5))  # (thing 6: creature 5)
        mu.mem_write(CREATURES * 16 + 5 * 0x31 + 0x15, bytes((side,)))
        mu.mem_write(SS * 16 + bp + 0x0A, struct.pack("<HHH", effect, 0x700, SS))  # (+9's word at SS:700h)
        mu.mem_write(SS * 16 + 0x700, struct.pack("<H", 0xEEEE))
        mu.mem_write(GDS * 16 + 0x2100, struct.pack("<H", len(records)))
        for k, (owner, eff, extra) in enumerate(records):
            rec = bytearray(10)
            struct.pack_into("<H", rec, 0, owner)
            rec[6], rec[9] = eff, extra
            mu.mem_write(self.EFFECTS * 16 + 0x24D + k * 10, bytes(rec))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp - 6, struct.pack("<HHH", 0x0B34, self.CODE, 0x2))
        for reg, value in dict(cs=TSR, ds=GDS, es=0x1234, ss=SS, esp=sp - 6, ebp=bp, esi=6, eax=0x1111,
                               ebx=0x2222, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["berserk_add_s"], self.CODE * 16 + 0x1FFF, count=100000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_EIP) & 0xFFFF) - 1, 0x0F1E)  # (on to the add's tail)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP) & 0xFFFF, sp)
        return struct.unpack("<H", bytes(mu.mem_read(SS * 16 + 0x700, 2)))[0]

    def test_the_side_kept(self):
        self.assertEqual(self.add(7, side=0), 0)
        self.assertEqual(self.add(7, side=9), 9)

    def test_an_older_berserks_side(self):
        self.assertEqual(self.add(7, side=2, records=((3, 7, 5), (6, 21, 1), (6, 7, 0))), 0)

    def test_other_effects_untouched(self):
        self.assertEqual(self.add(9, side=2), 0xEEEE)

    def end(self, effect):
        bp = 0x600
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(self.CODE * 16, b"\xF4" * 0x2000)
        mu.mem_write(SS * 16 + bp + 8, struct.pack("<H", effect))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp - 6, struct.pack("<HHH", 0x1069, self.CODE, 0x2))
        for reg, value in dict(cs=TSR, ds=GDS, es=0x1234, ss=SS, esp=sp - 6, ebp=bp, esi=6, edx=3, eax=0x1111,
                               ebx=0x2222, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["berserk_end_s"], self.CODE * 16 + 0x1FFF, count=100000)
        self.assertEqual([mu.reg_read(x) & 0xFFFF for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BX, r.UC_X86_REG_BP,
                                                             r.UC_X86_REG_DX)], [sp, 0x2222, bp, 3])
        return (mu.reg_read(r.UC_X86_REG_EIP) & 0xFFFF) - 1

    def test_berserk_given_back(self):
        self.assertEqual(self.end(7), 0x120D)

    def test_others_on(self):
        for effect in (102, 1, 35):
            self.assertEqual(self.end(effect), 0x12E9)


@unittest.skipUnless(WOTR, "needs the sequel's files (DSUN_WOTR)")
class FileTests(unittest.TestCase):
    def test_the_patches_find_the_sequels_bytes(self):
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        for name in ("shots_left", "roster_delete", "gladiator_armour", "lock_site", "ai_wall", "kreen_claws",
                     "berserk_add", "berserk_end", "cannot_move_name", "raise_fails_spelling"):
            p = next(p for p in ravager.PATCHES if p.name == name)
            self.assertEqual(exe[p.offset:p.offset + len(p.original)], p.original, name)
        # (the roster's "mov ax,2F8h" where the game's were: the loader fixes their segment up)
        p = next(p for p in ravager.PATCHES if p.name == "roster_delete")
        self.assertEqual([p.replacement[i:i + 3] for i in (7, 30)], [bytes.fromhex("b8f802")] * 2)

    def test_the_most_psp_routine_is_as_psp_scores_takes_it(self):
        """PSP_SCORES' places in the sequel's routine: the tables' "mov dx,seg" (950F7h), the creature's CON,
        INT, WIS read at +1Bh-1Dh from their tables at EFh, F7h, FFh + the score, WIS from DS:142Dh's record."""
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        self.assertEqual(exe[0x950F7], 0xBA)
        for at, code in ((0x950D2, "268a471b"), (0x950DF, "268a87ef00"), (0x950F1, "268a471c"),
                         (0x950FE, "268a87f700"), (0x95110, "c41e2d14268a471d"), (0x95121, "268a87ff00")):
            self.assertEqual(exe[at:at + len(code) // 2].hex(), code, hex(at))

    def test_slay_living_and_the_grid(self):
        with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
            data = f.read()
        self.assertEqual(gff.read_gff(data)[("SPIN", 205)], ravager.SLAY_TEXT_OLD)
        out, done = ravager.resources_fixed(data)
        chunks = gff.read_gff(out)
        self.assertIn(ravager.SLAY_TEXT, done)
        self.assertEqual(chunks[("SPIN", 205)], spelltexts.TEXTS[137].encode() + b"\r\n")
        self.assertIn(ravager.SPELL_GRID, done)
        from dsloader import spellgrid
        self.assertEqual(chunks[("WIND", spellgrid.WINDOW)], spellgrid.relaid(gff.read_gff(data)[("WIND", spellgrid.WINDOW)]))
        out, done = ravager.resources_fixed(data, skip={ravager.SLAY_TEXT, ravager.SPELL_GRID})
        self.assertEqual(gff.read_gff(out)[("SPIN", 205)], ravager.SLAY_TEXT_OLD)


@unittest.skipIf(Uc is None or not WOTR, "needs unicorn and the sequel's files")
class ShotFacingTests(unittest.TestCase):
    """The picture of eight a missile in flight is drawn with (file 8FD43h: 0 up the screen, 2 right, 4 down, 6 left,
    the odd ones between), the game's own routine and the Loader's (shot_facing)."""
    START, END = 0x8FD43, 0x8FE6E

    def facing(self, dx: int, dy: int, patched: bool) -> int:
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            f.seek(self.START)
            code = bytearray(f.read(self.END - self.START))
        if patched:
            patch = next(p for p in ravager.PATCHES if p.name == "shot_facing")
            at = patch.offset - self.START
            self.assertEqual(bytes(code[at:at + len(patch.original)]), patch.original)
            code[at:at + len(patch.original)] = patch.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, bytes(code))
        mu.reg_write(r.UC_X86_REG_SS, SS)
        mu.reg_write(r.UC_X86_REG_SP, 0x800)
        mu.mem_write(SS * 16 + 0x800, struct.pack("<HHhhhh", HLT, TSR, 100, 100, 100 + dx, 100 + dy))
        mu.reg_write(r.UC_X86_REG_CS, TSR)
        mu.emu_start(TSR * 16, TSR * 16 + HLT)
        return mu.reg_read(r.UC_X86_REG_AX)

    def test_a_missile_lies_along_its_path(self):
        for dx, dy, way in ((0, -80, 0), (80, -80, 1), (80, 0, 2), (80, 80, 3), (0, 80, 4), (-80, 80, 5), (-80, 0, 6),
                            (-80, -80, 7), (10, -80, 0), (80, -10, 2), (80, 10, 2), (10, 80, 4), (-10, 80, 4),
                            (-80, 10, 6), (-80, -10, 6), (-10, -80, 0), (60, -50, 1), (-50, 60, 5)):
            with self.subTest(dx=dx, dy=dy):
                self.assertEqual(self.facing(dx, dy, True), way)

    def test_the_game_s_own_lies_across_it(self):
        self.assertEqual([self.facing(*way, False) for way in ((10, -80), (80, -10), (10, 80), (-80, 10))], [2, 0, 2, 4])


@unittest.skipIf(Uc is None or not (WOTR or SL), "needs unicorn and the games' files")
class WardsFaultsTests(unittest.TestCase):
    """ElWardoLoco's findings of 2026-12-27: the games' own routines, as they are and with the Loader's patches."""

    def code(self, folder: str, patches, start: int, end: int, patched: bool) -> bytes:
        if not folder:
            self.skipTest("needs this game's files")
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            f.seek(start)
            code = bytearray(f.read(end - start))
        for p in patches if patched else ():
            if start <= p.offset and p.offset + len(p.original) <= end:
                at = p.offset - start
                self.assertEqual(bytes(code[at:at + len(p.original)]), p.original, p.name)
                code[at:at + len(p.original)] = p.replacement
        return bytes(code)

    def run_code(self, code: bytes, at: int, end: int, stack=(), **regs):
        """CODE, its first byte at offset AT, run from there until END; BP and SP over the words of STACK."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16 + at, code)
        mu.mem_write(SS * 16 + 0x800, struct.pack("<%dH" % len(stack), *stack))
        for reg, value in dict(dict(cs=TSR, ds=GDS, es=0, ss=SS, esp=0x7C0, ebp=0x800), **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + at, TSR * 16 + end, count=1000)
        return mu

    def test_the_gravest_condition_weighs_most(self):
        """The weights' routine with each of its 99 ways in: the game's all 1, the Loader's 1 to 99."""
        for patched, want in ((False, {1}), (True, set(range(1, 100)))):
            code = self.code(WOTR, ravager.PATCHES, 0x7A5AF, 0x7A6AE, patched)
            starts, at = [0x7A5BE], 0x7A5C2
            while at < 0x7A6AA:
                starts.append(at)
                at += 2 if at < 0x7A63E else 3
            got = set()
            for start in starts:
                mu = Uc(UC_ARCH_X86, UC_MODE_16)
                mu.mem_map(0, 0x100000)
                mu.mem_write(TSR * 16, code)
                mu.reg_write(r.UC_X86_REG_CS, TSR)
                mu.reg_write(r.UC_X86_REG_DX, 0)
                mu.emu_start(TSR * 16 + start - 0x7A5AF, TSR * 16 + 0x7A6AA - 0x7A5AF)
                got.add(mu.reg_read(r.UC_X86_REG_DX))
            self.assertEqual(len(starts), 99)
            self.assertEqual(got, want)

    def bar(self, folder, patches, start, number, most, patched):
        code = self.code(folder, patches, start, start + 33, patched)
        stack = [0] * 7 + [most, number & 0xFFFF]
        return self.run_code(code, 0x100, 0x100 + 33, stack).reg_read(r.UC_X86_REG_CX)

    def test_a_bar_below_nothing_is_empty(self):
        for folder, patches, start in ((WOTR, ravager.PATCHES, 0x7AD17), (SL, gamepatch.PATCHES, 0x725EC)):
            if not folder:
                continue
            for number, most in ((0, 50), (1, 50), (25, 50), (49, 50), (50, 50), (300, 300), (7, 0), (3, 7), (333, 399)):
                with self.subTest(start=hex(start), number=number, most=most):
                    self.assertEqual(self.bar(folder, patches, start, number, most, True),
                                     self.bar(folder, patches, start, number, most, False))
            self.assertGreater(self.bar(folder, patches, start, -3, 50, False), 82)
            self.assertEqual(self.bar(folder, patches, start, -3, 50, True), 0)

    def test_a_copy_empties_nothing_it_has_no_source_for(self):
        """The file copy, its calls answered here: the opens asked for, its answer, and SI, DI and SP as they were."""
        for folder, patches, start, less in ((WOTR, ravager.PATCHES, 0x3A640, 0), (SL, gamepatch.PATCHES, 0x35E2A, 10)):
            if not folder:
                continue
            for patched in (False, True):
                for source in (5, 0xFFFF):
                    with self.subTest(start=hex(start), patched=patched, source=source):
                        code = self.code(folder, patches, start, start + 0x171, patched)
                        opens, left = [], [300]
                        near = lambda uc, n: struct.unpack("<%dH" % n, uc.mem_read(SS * 16 + uc.reg_read(r.UC_X86_REG_SP), 2 * n))

                        def step(uc, at, size, _):
                            offset = at - TSR * 16
                            if offset >= len(code) or code[offset] != 0x9A or size != 5:
                                return
                            routine = struct.unpack_from("<H", code, offset + 1)[0] - less  # (SL's routines 10 bytes on)
                            ax = dx = 0
                            if routine == 0x86:  # open: the path, the mode
                                opens.append(near(uc, 3)[2])
                                ax = source if opens[-1] == 1 else 6
                            elif routine == 0x127:  # the length
                                ax = left[0]
                            elif routine in (0x1AF, 0x22C):  # read, write: the count
                                ax = near(uc, 5)[3]
                            uc.reg_write(r.UC_X86_REG_AX, ax)
                            uc.reg_write(r.UC_X86_REG_DX, dx)
                            uc.reg_write(r.UC_X86_REG_IP, offset + 5)
                        mu = Uc(UC_ARCH_X86, UC_MODE_16)
                        mu.mem_map(0, 0x100000)
                        mu.mem_write(TSR * 16, code)
                        mu.mem_write(TSR * 16 + 0x800, b"\xf4")
                        mu.mem_write(SS * 16 + 0x7C0, struct.pack("<10H", 0x800, TSR, 0, 0, 0, 0, 0, 0, 0, 0))
                        for reg, value in dict(cs=TSR, ds=GDS, ss=SS, esp=0x7C0, ebp=0x1234, esi=0x111, edi=0x222).items():
                            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
                        mu.hook_add(UC_HOOK_CODE, step)
                        mu.emu_start(TSR * 16, TSR * 16 + 0x800, count=2000)
                        self.assertEqual(opens, [1] if patched and source == 0xFFFF else [1, 0x3002])
                        self.assertEqual(mu.reg_read(r.UC_X86_REG_AX), 0 if source == 0xFFFF else 1)
                        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_BP, r.UC_X86_REG_SP)],
                                         [0x111, 0x222, 0x1234, 0x7C4])

    def test_an_answer_is_added_up(self):
        """The end of the wait for a talk's answer: its number, from 1, given back as before, the row and the list cleared,
        and the number added to the byte the Loader reads (game.REPLY_SUM), the list scrolled or not."""
        for folder, patches, start, row_at, first_at, count_at, sum_at in (
                (SL, gamepatch.PATCHES, 0x7D9A2, game.REPLY_CHOSEN, game.REPLY_SCROLL, game.REPLY_SCROLL + 1, game.REPLY_SUM),
                (WOTR, ravager.PATCHES, 0x88914, 0x25BA, 0x6321, 0x6322, ravlog.layout()["REPLY_SUM"])):
            if not folder:
                continue
            for patched, row, first, before in itertools.product((False, True), (0, 4), (0, 5), (0, 250)):
                with self.subTest(start=hex(start), patched=patched, row=row, first=first, before=before):
                    mu = Uc(UC_ARCH_X86, UC_MODE_16)
                    mu.mem_map(0, 0x100000)
                    mu.mem_write(TSR * 16, self.code(folder, patches, start, start + 22, patched))
                    for at, value in ((row_at, row), (first_at, first), (count_at, 10), (sum_at, before)):
                        mu.mem_write(GDS * 16 + at, bytes((value,)))
                    for reg, value in dict(cs=TSR, ds=GDS, ss=SS, esp=0x600, ebp=0x700, eax=0).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
                    mu.emu_start(TSR * 16, TSR * 16 + 22, count=20)
                    self.assertEqual(mu.reg_read(r.UC_X86_REG_AX) & 0xFF, row + first + 1)
                    self.assertEqual([mu.mem_read(GDS * 16 + at, 1)[0] for at in (row_at, count_at, sum_at)],
                                     [0xFF, 0, before + (row + first + 1) * patched & 0xFF])

    def test_a_failed_save_leaves_nothing_open(self):
        """The save's end, from its pieces' answer on: the working file closed whatever they said and whoever opened it, and
        the copy to the slot made only when both went well."""
        for folder, patches, start, end, copy, close in ((WOTR, ravager.PATCHES, 0x70C8D, 0x70CEC, 0x70CA5, 0x71A56),
                                                         (SL, gamepatch.PATCHES, 0x691BD, 0x69215, 0x691D2, 0x69F8B)):
            if not folder:
                continue
            for patched in (False, True):
                for pieces, ours, closed in itertools.product((0, 1), repeat=3):
                    with self.subTest(start=hex(start), patched=patched, pieces=pieces, ours=ours, closed=closed):
                        code, calls = self.code(folder, patches, start, end, patched), []

                        def step(uc, at, size, _):
                            offset = at - TSR * 16
                            if offset == copy - start:
                                calls.append("copy")
                                uc.emu_stop()
                            elif offset == close - start & 0xFFFF:  # (a near call after "push cs": a far one's return)
                                calls.append("close")
                                sp = uc.reg_read(r.UC_X86_REG_SP)
                                uc.reg_write(r.UC_X86_REG_AX, closed)
                                uc.reg_write(r.UC_X86_REG_IP, struct.unpack("<H", uc.mem_read(SS * 16 + sp, 2))[0])
                                uc.reg_write(r.UC_X86_REG_SP, sp + 4)
                        mu = Uc(UC_ARCH_X86, UC_MODE_16)
                        mu.mem_map(0, 0x100000)
                        mu.mem_write(TSR * 16, code)
                        mu.mem_write(SS * 16 + 0x6FE, bytes((1, ours)) if folder == WOTR else struct.pack("<H", ours))
                        for reg, value in dict(cs=TSR, ds=GDS, ss=SS, esp=0x600, ebp=0x700, esi=1, eax=pieces).items():
                            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
                        mu.hook_add(UC_HOOK_CODE, step)
                        mu.emu_start(TSR * 16, TSR * 16 + end - start, count=200)
                        if patched:
                            self.assertEqual(calls, ["close", "copy"] if pieces and closed else ["close"])
                        elif not pieces:
                            self.assertEqual(calls, [])  # (the bug)
                        if "copy" not in calls:
                            self.assertEqual(mu.reg_read(r.UC_X86_REG_AX) & 0xFF, 0)

    def test_a_click_ends_a_power_and_the_shell(self):
        """The Effects screen's click from the entry found (CX) on: a power (EBh to 10Ch) ends as before, Anti-Magic Shell
        (68) too; any other spell stays, a new one whose low byte is 68's (144h) among them."""
        code = self.code(WOTR, ravager.PATCHES, 0x8B07E, 0x8B106, True)
        code = bytearray(code)
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:  # (the two compares ravspells' sites take, as the game's)
            f.seek(0x8B088)
            code[0x0A:0x11] = f.read(7)
            f.seek(0x8B098)
            code[0x1A:0x21] = f.read(7)
        ends = {68, *range(0xEB, 0x10D)}
        for spell in (1, 67, 68, 69, 234, *range(0xEB, 0x10D), 0x10D, 0x12A, 0x140, 0x144, 0x145):
            with self.subTest(spell=spell):
                mu = Uc(UC_ARCH_X86, UC_MODE_16)
                mu.mem_map(0, 0x100000)
                mu.mem_write(TSR * 16, bytes(code))
                mu.mem_write(0x3700 + 0x24F + 30, struct.pack("<HHBB", 2, spell, 0, 9))
                mu.mem_write(0x3700 + 0xB44, struct.pack("<H", 2))
                marks = 0x3700 + 0x8E2
                mu.mem_write(marks, b"\x01" * 0x200)
                for reg, value in dict(cs=TSR, ds=GDS, ss=SS, esp=0x7C0, ecx=3).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
                hit = []  # the effect's end (8B0E2h) or the way out (8B104h, its jump)

                def step(uc, at, size, _):
                    if at - TSR * 16 in (0x64, 0x86):
                        hit.append(at - TSR * 16)
                        uc.emu_stop()
                mu.hook_add(UC_HOOK_CODE, step)
                mu.emu_start(TSR * 16, TSR * 16 + len(code), count=100)
                self.assertEqual(hit, [0x64 if spell in ends else 0x86])
                cleared = [i for i, b in enumerate(mu.mem_read(marks, 0x200)) if b != 1 and i != 0x262]
                self.assertEqual(cleared, [2 * 0x22 + spell] if 0xEB <= spell < 0x10D else [])

    def test_the_radius_asks_for_the_holder_s_side(self):
        """The words pushed for the search (568h:D4h), the last the mask of sides."""
        for side, was in ((0, 0), (1, 1), (2, 2)):
            for patched, mask in ((False, was), (True, 1 << side)):
                code = self.code(WOTR, ravager.PATCHES, 0x8202D, 0x82048, patched)
                mu = Uc(UC_ARCH_X86, UC_MODE_16)
                mu.mem_map(0, 0x100000)
                mu.mem_write(TSR * 16, code)
                mu.mem_write(CREATURES * 16 + 0x15, bytes((side,)))
                mu.mem_write(GDS * 16 + 0x67C5 + 3 * 0x25, struct.pack("<HH", 0x1234, 0x5678))
                for reg, value in dict(cs=TSR, ds=GDS, es=CREATURES, ss=SS, esp=0x7C0, ebx=0, esi=3).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
                mu.emu_start(TSR * 16, TSR * 16 + len(code))
                self.assertEqual(struct.unpack("<4H", mu.mem_read(SS * 16 + 0x7C0 - 8, 8)), (0x1234, 0x5678, 0x28, mask))

    def test_power_word_stun_lasts_the_dice_s_rounds(self):
        def seconds(dice, patched):
            code = self.code(WOTR, ravager.PATCHES, 0x65A0D, 0x65A1F, patched)
            mu = self.run_code(code, 0x100, 0x112, eax=dice)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7C0 - 6)
            return struct.unpack("<iH", mu.mem_read(SS * 16 + 0x7C0 - 6, 6))
        for dice in range(1, 17):
            self.assertEqual(seconds(dice, True), (dice * 60, 0))
        self.assertEqual([seconds(dice, False)[0] for dice in (2, 4, 16)], [120, -16, -64])

    def test_power_word_stun_leaves_the_strong_alone(self):
        """From the test for 91 hit points: its jump lands on the "jmp" to the handler's way out (66A32h)."""
        code = self.code(WOTR, ravager.PATCHES, 0x659FD, 0x65A1F, True)
        at = 2 + code[1]
        self.assertEqual(code[at], 0xE9)
        self.assertEqual(0x659FD + at + 3 + struct.unpack_from("<h", code, at + 1)[0], 0x66A32)

    def test_the_shell_ends_the_spells_and_stands(self):
        """The sweep's step for one kind of effect ([bp-2]) whose entry is AX: whether it goes on to end the kind."""
        spells = {3: 60, 5: 0xEB, 60: 0xEB}  # (entry: its spell; a power, 0EBh on, stays)
        for kind, entry, ends, was in ((52, 3, True, False), (13, 5, False, True), (13, -1, False, False),
                                       (4, 3, False, True), (60, 3, True, False)):
            for patched, want in ((True, ends), (False, was)):
                code = self.code(WOTR, ravager.PATCHES, 0x65DEC, 0x65E20, patched)
                code = code[:20] + bytes.fromhex("2681bf5102eb00") + code[27:]  # (the mod's own site there: its compare)
                code = code.replace(bytes.fromhex("b87003"), b"\xB8" + struct.pack("<H", TYPES))
                mu = Uc(UC_ARCH_X86, UC_MODE_16)
                mu.mem_map(0, 0x100000)
                mu.mem_write(TSR * 16, code)
                for n in range(113):
                    mu.mem_write(TYPES * 16 + 0x251 + 10 * n, struct.pack("<H", spells.get(n, 0xEB if n in (52,) else 0)))
                mu.mem_write(SS * 16 + 0x800 - 2, struct.pack("<H", kind))
                for reg, value in dict(cs=TSR, ds=GDS, ss=SS, esp=0x7C0, ebp=0x800, eax=entry & 0xFFFF).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
                mu.hook_add(4, lambda uc, at, size, _: uc.emu_stop() if at - TSR * 16 in (0x1D, 0x34) else None)
                mu.emu_start(TSR * 16, TSR * 16 + 0x34)
                with self.subTest(kind=kind, entry=entry, patched=patched):
                    self.assertEqual(mu.reg_read(r.UC_X86_REG_IP) == 0x1D, want)

    def test_joined_texts_end_where_they_are_cut(self):
        """26410h: the text's end is written at the place the copy's answer (DX:AX) and what is left (SI) say."""
        code = self.code(WOTR, ravager.PATCHES, 0x26410, 0x26418, True)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, code)
        mu.mem_write(SHEETS * 16, b"x" * 32)
        for reg, value in dict(cs=TSR, ds=GDS, es=0, ss=SS, esp=0x7C0, ebp=0x800, edx=SHEETS, eax=5, esi=4).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16, TSR * 16 + len(code))
        self.assertEqual(bytes(mu.mem_read(SHEETS * 16, 12)), b"xxxxxxxxx\0xx")


class SlipBytesTests(unittest.TestCase):
    def test_a_two_class_member_s_second_pass_asks_the_first_s_bits(self):
        """The game's first pass over the classes asks 4 >> n (6C387h); the second asked 1 << n."""
        patches = {p.name: p for p in ravager.PATCHES}
        self.assertEqual(patches["two_class_level_bit"].replacement, bytes.fromhex("ba0400"))  # mov dx,4
        self.assertEqual(patches["two_class_level_shift"].replacement, bytes.fromhex("d3fa"))  # sar dx,cl

    def test_split_widens_no_room_with_its_sign(self):
        patches = {p.name: p for p in ravager.PATCHES}
        self.assertEqual(patches["split_no_room"].replacement, bytes.fromhex("9890"))  # cbw / nop

    def test_a_character_brought_over_leaves_the_difficulty_alone(self):
        """The jump over "mov word [143Ah],3" (Hideous) is taken for every member, not only the game's own."""
        patch = next(p for p in ravager.PATCHES if p.name == "import_keeps_difficulty")
        self.assertEqual((patch.offset, patch.replacement), (0x58F16, bytes.fromhex("eb06")))  # jmp short, the same place
        self.assertEqual(patch.offset + 2 + patch.replacement[1], 0x58F18 + len(bytes.fromhex("c7063a140300")))


if __name__ == "__main__":
    unittest.main()
