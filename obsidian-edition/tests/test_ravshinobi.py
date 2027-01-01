"""The Shinobi's wizard spells in Wake of the Ravager: DSCLOG2's THE SHINOBI'S SPELLS (sites 209 and 210, and
the Shinobi's parts of EL_SPHERE's sites 90-92, RANGER_LEVEL, PICK_ANY, PICK_LIST, PICK_PAGE, PICK_TOP,
SCROLL_LEARN and CR_PICKS' SH_FILL), run in an emulated CPU, against Shattered Lands' rules (kits.shinobi_cast,
kits.shinobi_pick_level, kits.rav_pick_top on kits.RAV_SHINOBI_SPELLS) on the transferred party's sheets
(test_ravkits.wotr_sheet): a Shinobi thief at each level, the kit asleep after DUAL, other thieves and
classes as controls, the kits' rule on and off. And RAV_SHINOBI_SPELLS against Shattered Lands' list by the
spells' names (with both games' files: DSUN_SL, DSUN_WOTR). Needs nasm and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, intlearn, kitpages, kits, ravager, ravlog, ravspells  # noqa: E402
from test_ravkits import ASM, wotr_sheet  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

TSR, GDS, SS = 0x1000, 0x6000, 0x7000
SHEETS, CREATURES = 0x4800, 0x4900  # (segments of the test's sheets and creatures)
FIGHTERS_SEG, KNOWN_SEG, USE_WHO_SEG = 0x3F49 - 0x47E0, 0x3D62 - 0x47E0, 0x3E71 - 0x47E0  # (DSCLOG2's, less DS's)
THIEF_TABLE = 0x449B - 0x47E0
GAME_CS, GAME_IP = 0x5555, 0x1233  # (a site's byte there, the way back after it)
HLT = 0xFFF0  # (a HLT in the helper's segment: the way back of a near call or an IRET the test makes)
RULES, RULES_HI = 170, 270
RULE_NEW_SPELLS, RULE_HI_KITS, RULE_HI_INT, RULE_THIEF_TABLE, RULE_HI_TABLES = 32, 1, 4, 256, 8
SEED = 0x384A
THIEF, PRESERVER = 17, 11
SHINOBI_BYTE = 3  # (a thief's third kit: kitpages.kit_ids gives kits.SHINOBI)
NEW_KNOWN = {322: (0x3F, 0x40), 323: (0x3F, 0x08), 324: (0x3F, 0x80), 325: (0x3D, 0x80),
             337: (0x36, 0x80)}  # (NS_KNOWN_AT, _BIT)
OWN = dict(kits.RAV_SHINOBI_SPELLS)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class ShinobiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
        assert not cls.sym["tail_tables"] <= HLT < cls.sym["tail_mid"]  # (the HLT in none of the tail's tables: test_dsclog2_room)

    def setUp(self):
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(TSR * 16 + HLT, b"\xF4")
        mu.mem_write(0xF5 * 4, struct.pack("<HH", self.sym["site_int"], TSR))
        mu.mem_write(GDS * 16 + 0x19C5, struct.pack("<HHHH", 0, SHEETS, 0, CREATURES))
        for member in range(4):  # (combatant N, creature N, sheet N)
            mu.mem_write((GDS + FIGHTERS_SEG) * 16 + 0xC33 + 3 * member, struct.pack("<BH", 2, member))
            mu.mem_write(CREATURES * 16 + member * 0x31 + 4, struct.pack("<H", member))
        self.rules(0, RULE_HI_KITS)
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)

    # ---- the set-up
    def rules(self, lo: int, hi: int) -> None:
        self.mu.mem_write(TSR * 16 + self.sym["hdr"] + RULES, struct.pack("<H", lo))
        self.mu.mem_write(TSR * 16 + self.sym["hdr"] + RULES_HI, struct.pack("<H", hi))

    def member(self, n: int, sheet: bytes, known=(), intelligence: int = 18) -> None:
        """Party member N with SHEET, knowing the spells KNOWN (wizard spells' bits, the new ones' sheet bits)."""
        sheet = bytearray(sheet)
        bits = bytearray(15)
        for spell in known:
            if spell in NEW_KNOWN:
                at, bit = NEW_KNOWN[spell]
                sheet[at] |= bit
            else:
                bits[spell // 8] |= 1 << (spell % 8)
        self.mu.mem_write(SHEETS * 16 + n * ravager.SHEET_SIZE, bytes(sheet))
        self.mu.mem_write((GDS + KNOWN_SEG) * 16 + 0x39C + 15 * n, bytes(bits))
        self.mu.mem_write(CREATURES * 16 + n * 0x31 + 0x1C, bytes((intelligence,)))

    def known(self, n: int):
        bits = self.mu.mem_read((GDS + KNOWN_SEG) * 16 + 0x39C + 15 * n, 15)
        sheet = self.mu.mem_read(SHEETS * 16 + n * ravager.SHEET_SIZE, ravager.SHEET_SIZE)
        out = {s for s in range(115) if bits[s // 8] >> (s % 8) & 1}
        return out | {s for s, (at, bit) in NEW_KNOWN.items() if sheet[at] & bit}

    def reader(self, n: int) -> None:
        self.mu.mem_write((GDS + USE_WHO_SEG) * 16 + 0xB44, struct.pack("<H", n))

    def header(self, at: int, size: int = 1) -> int:
        return int.from_bytes(self.mu.mem_read(TSR * 16 + self.sym["hdr"] + at, size), "little")

    def var(self, name: str, size: int = 1) -> int:
        return int.from_bytes(self.mu.mem_read(TSR * 16 + self.sym[name], size), "little")

    def regs(self, **values) -> None:
        base = dict(cs=TSR, ds=GDS, es=0x1234, ss=SS, esp=0x7F0, ebp=0x900, eflags=0x2)
        for reg, value in dict(base, **values).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)

    def reg(self, name: str) -> int:
        return self.mu.reg_read(getattr(r, "UC_X86_REG_" + name.upper())) & 0xFFFF

    def call(self, label: str, **values) -> None:
        """Near call LABEL (back to a HLT)."""
        sp = values.pop("esp", 0x7F0)
        self.mu.mem_write(SS * 16 + sp - 2, struct.pack("<H", HLT))
        self.regs(esp=sp - 2, **values)
        self.mu.emu_start(TSR * 16 + self.sym[label], TSR * 16 + HLT, count=200000)

    def interrupt(self, label: str, flags: int = 0x2, **values) -> int:
        """LABEL as INT's handler (its frame back to a HLT); the flags IRET gives back."""
        sp = values.pop("esp", 0x7F0)
        self.mu.mem_write(SS * 16 + sp - 6, struct.pack("<HHH", HLT, TSR, flags))
        self.regs(esp=sp - 6, **values)
        self.mu.emu_start(TSR * 16 + self.sym[label], TSR * 16 + HLT, count=200000)
        self.assertEqual(self.reg("esp"), sp)
        return self.mu.reg_read(r.UC_X86_REG_EFLAGS)

    def site(self, number: int, words=(), **values) -> int:
        """Site NUMBER as the game reaches it (INT F5h, SITE's way in reading its byte), WORDS on the stack
        under the INT's frame; the way back past the byte checked. Returns the flags IRET gave back."""
        mu = self.mu
        mu.mem_write(GAME_CS * 16 + GAME_IP, bytes((0xCD, 0xF5, number, 0xF4)))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp - 6 - 2 * len(words), struct.pack("<HHH", GAME_IP + 2, GAME_CS, 0x2)
                     + b"".join(struct.pack("<H", w) for w in words))
        self.regs(esp=sp - 6 - 2 * len(words), **values)
        mu.emu_start(TSR * 16 + self.sym["site_int"], GAME_CS * 16 + GAME_IP + 3, count=200000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), GAME_IP + 3)
        return mu.reg_read(r.UC_X86_REG_EFLAGS)

    @staticmethod
    def thieves():
        """(sheet, a Shinobi's thief level or 0): a Shinobi thief at levels 1-20, the other thief kits and a
        thief with none; a Shinobi turned fighter (its kit asleep, then awake again); a preserver and a
        fighter."""
        out = [(wotr_sheet((THIEF,), (level,), 1, SHINOBI_BYTE), level) for level in range(1, 21)]
        out += [(wotr_sheet((THIEF,), (9,), 1, byte), 0) for byte in (0, 1, 2)]
        out += [(wotr_sheet((9, THIEF), (3, 8), 1, SHINOBI_BYTE), 0), (wotr_sheet((9, THIEF), (9, 8), 1, SHINOBI_BYTE), 8)]
        out += [(wotr_sheet((PRESERVER,), (9,), 1, 1), 0), (wotr_sheet((9,), (9,), 1, 1), 0)]
        for sheet, level in out:
            assert (kits.SHINOBI in kitpages.kit_ids(sheet)) == bool(level), (sheet.hex(), level)
        return out

    # ---- casting
    def test_sphere_yes(self):
        """EL_SPHERE's three sites (SH_SPHERE_DI, SH_SPHERE_BP): the game's no made yes for a Shinobi's thief
        class and a wizard spell (a new one with its rule), the game's answer kept for every other class, spell
        and character, and with the kits' rule off."""
        made = 0
        for n, (sheet, level) in enumerate(self.thieves()):
            member = n % 4
            self.member(member, sheet)
            for rules_lo, rules_hi in ((RULE_NEW_SPELLS, RULE_HI_KITS), (0, RULE_HI_KITS), (RULE_NEW_SPELLS, 0)):
                self.rules(rules_lo, rules_hi)
                for cls in (THIEF, PRESERVER, 9):
                    for spell in (0, 8, 0x40, 0x72, 0x73, 0x90, 322, 325):
                        for site in (90, 91, 92):
                            for answer in (0, 1):
                                new = spell >= 320
                                want = answer or int(bool(level) and bool(rules_hi) and cls == THIEF
                                                     and (spell < 0x73 or (new and bool(rules_lo))))
                                self.mu.mem_write(SS * 16 + 0x900 + 6, struct.pack("<H", member))
                                self.site(site, (spell, cls), eax=0xAB00 | answer, edi=member, esi=0x5555)
                                with self.subTest(n=n, rules=(rules_lo, rules_hi), cls=cls, spell=spell, site=site):
                                    self.assertEqual(self.reg("eax"), 0xAB00 | want)
                                    self.assertEqual(self.reg("esp"), 0x7F0)  # (the call's two words gone)
                                made += want and not answer
        self.assertGreater(made, 0)

    def test_cast_level(self):
        """SHINOBI_CAST_LEVEL (site 209): the caster level routine's class level, for a Shinobi's thief class
        kits.shinobi_cast's (its thief level less 5, 0 at least, 11 at most); any other class's, a thief's of
        no kit and with the rule off, kept; the call's two words taken off."""
        for n, (sheet, level) in enumerate(self.thieves()):
            member = n % 4
            self.member(member, sheet)
            for rules_hi in (RULE_HI_KITS, 0):
                self.rules(0, rules_hi)
                for cls in (THIEF, PRESERVER):
                    game_level = sheet[0x1E + 1] if len(set(sheet[0x1B:0x1E])) > 2 and cls == THIEF else 9
                    for got in (game_level, 0, 3, 14):
                        self.mu.mem_write(SS * 16 + 0x900 + 6, struct.pack("<H", member))
                        self.site(209, (member, cls), eax=got, esi=cls, ebx=0x2222)
                        want = kits.shinobi_cast(got) if level and rules_hi and cls == THIEF else got
                        with self.subTest(n=n, rules=rules_hi, cls=cls, got=got):
                            self.assertEqual(self.reg("eax"), want)
                            self.assertEqual(self.reg("esp"), 0x7F0)
                            self.assertEqual((self.reg("esi"), self.reg("ebx")), (cls, 0x2222))

    def test_duration_level(self):
        """RANGER_LEVEL (the cast's level for duration and damage, ES:BX the sheet + the class's place): a
        Shinobi's thief class's kits.shinobi_cast, a ranger's as before, any other class's whole."""
        for n, (sheet, level) in enumerate(self.thieves()):
            member = n % 4
            self.member(member, sheet)
            for place in range(3):
                cls, lvl = sheet[0x1B + place], sheet[0x1E + place]
                if not cls:
                    continue
                self.interrupt("ranger_level", es=SHEETS, ebx=member * ravager.SHEET_SIZE + place, eax=0xFFFF)
                own = level and cls == THIEF and kitpages.kit_class_of(sheet, kits.SHINOBI) == THIEF
                with self.subTest(n=n, place=place):
                    self.assertEqual(self.reg("eax"), kits.shinobi_cast(lvl) if own else lvl)

    def test_spook(self):
        """Spook's save (NS_SPOOK_SAVE): 1 worse for each 2 levels of a Shinobi's casting level too
        (kits.spook_penalty), none for a thief of no kit nor with the kits' rule off."""
        for n, (sheet, level) in enumerate(self.thieves()):
            for rules_hi in (RULE_HI_KITS, 0):
                self.rules(RULE_NEW_SPELLS, rules_hi)
                self.member(0, sheet)
                self.mu.mem_write(SS * 16 + 0x900 + 8, struct.pack("<H", 0))
                self.mu.mem_write(SS * 16 + 0x900 + 0x14, struct.pack("<H", ravspells.SPOOK))
                self.call("ns_spook_save", edi=100)
                pres = max([sheet[0x1E + i] for i in range(3) if sheet[0x1B + i] in (11, 18)], default=0)
                want = kits.spook_penalty(pres, level if rules_hi else 0)
                with self.subTest(n=n, rules=rules_hi):
                    self.assertEqual(self.reg("edi"), 100 + want)

    # ---- learning: the level up, CHOOSE A SPELL, creation
    def test_level_up(self):
        """SHINOBI_LEVEL_UP (site 210): ZF as "cmp word [bp+8],0Bh" (set for a preserver's level up), set too
        for a Shinobi's thief class from thief level 6 (the rule on), clear at 1st-5th and for others."""
        for n, (sheet, level) in enumerate(self.thieves()):
            member = n % 4
            self.member(member, sheet)
            for rules_hi in (RULE_HI_KITS, 0):
                self.rules(0, rules_hi)
                for cls in (THIEF, PRESERVER, 9, 12):
                    self.mu.mem_write(SS * 16 + 0x900 + 8, struct.pack("<H", cls))
                    flags = self.site(210, esi=member)
                    want = cls == PRESERVER or (cls == THIEF and level >= 6 and bool(rules_hi)
                                                and not (set(sheet[0x1B:0x1E]) & {11, 18}))
                    with self.subTest(n=n, rules=rules_hi, cls=cls):
                        self.assertEqual(bool(flags & 0x40), want)

    def test_scholar_pick(self):
        """SHINOBI_LEVEL_UP's way in (SCHOLAR_LEVEL_UP): a party member's new preserver level ([BP+8] 0Bh,
        [BP-6] not 0) with the Scholar kit awake (kits.SCHOLAR, the rule on) calls CHOOSE A SPELL (688h:66h
        through its stub, here a RETF) once more, SCHOLAR_PICKS counted, every register kept; ZF as the
        compare's for all (the game's own pick next); nobody else's calls it."""
        from dsloader import kitpages
        stub = (GDS + self.sym.get("CR_STUB", -0x30)) * 16 + 0x66
        self.mu.mem_write(stub, bytes((0xCB,)))  # (CHOOSE A SPELL: back at once)
        picks = TSR * 16 + self.sym["scholar_picks"]
        seen = 0
        sheets = [(wotr_sheet((PRESERVER,), (9,), 1, byte), byte) for byte in (0, 1, 2, 3)]
        sheets += [(wotr_sheet((9, PRESERVER), (5, 5), 3, byte), byte) for byte in (0, 1)]
        for sheet, byte in sheets:
            for rules_hi in (RULE_HI_KITS, 0):
                self.rules(0, rules_hi)
                for member in (0, 3, 5):
                    if member < 4:
                        self.member(member, sheet)
                    for cls, new in ((PRESERVER, 1), (PRESERVER, 0), (THIEF, 1), (9, 1)):
                        self.mu.mem_write(SS * 16 + 0x900 + 8, struct.pack("<H", cls))
                        self.mu.mem_write(SS * 16 + 0x900 - 6, bytes((new,)))
                        before = struct.unpack("<H", self.mu.mem_read(picks, 2))[0]
                        flags = self.site(210, esi=member, ebx=0x1234, edi=0x5678, eax=0x9ABC)
                        after = struct.unpack("<H", self.mu.mem_read(picks, 2))[0]
                        want = bool(rules_hi) and member < 4 and cls == PRESERVER and new \
                            and kits.SCHOLAR in kitpages.kit_ids(sheet)
                        with self.subTest(byte=byte, rules=rules_hi, member=member, cls=cls, new=new):
                            self.assertEqual(after - before, int(want))
                            self.assertEqual(bool(flags & 0x40), cls == PRESERVER)
                            for reg, value in (("EBX", 0x1234), ("EDI", 0x5678), ("EAX", 0x9ABC), ("ESI", member)):
                                self.assertEqual(self.mu.reg_read(getattr(r, "UC_X86_REG_" + reg)) & 0xFFFF, value)
                        seen += want
        self.assertTrue(seen)

    def known_sets(self, level: int):
        mine = [s for s, _ in kits.RAV_SHINOBI_SPELLS]
        return [(), tuple(mine[:5]), tuple(mine[:9]), tuple(mine[:14]), tuple(mine[:18]), tuple(mine), (3, 8, 20)]

    def test_pick_any(self):
        """PICK_ANY for a Shinobi (no preserver level, AX 0): AX and [BP-2] kits.rav_pick_top up to
        kits.shinobi_pick_level, 0 (the window not opened) with nothing left; a preserver's AX kept."""
        for level in range(1, 21):
            sheet = wotr_sheet((THIEF,), (level,), 1, SHINOBI_BYTE)
            for known in self.known_sets(level):
                for new_rule in (RULE_NEW_SPELLS, 0):
                    self.rules(new_rule, RULE_HI_KITS)
                    self.member(1, sheet, known)
                    self.mu.mem_write(SS * 16 + 0x900 - 2, struct.pack("<H", 0x7777))
                    flags = self.interrupt("pick_any", eax=0, esi=1)
                    want = kits.rav_pick_top(lambda s: s in known, kits.shinobi_pick_level(level), bool(new_rule))
                    with self.subTest(level=level, known=known, new=new_rule):
                        self.assertEqual(self.reg("eax"), want)
                        self.assertEqual(struct.unpack("<H", self.mu.mem_read(SS * 16 + 0x900 - 2, 2))[0], want)
                        self.assertEqual(bool(flags & 0x40), want == 0)
        self.member(1, wotr_sheet((PRESERVER,), (9,), 1, 1))
        self.interrupt("pick_any", eax=9, esi=1)
        self.assertEqual(self.reg("eax") and struct.unpack("<H", self.mu.mem_read(SS * 16 + 0x900 - 2, 2))[0] > 0, True)

    def test_page(self):
        """PICK_LIST: a Shinobi reader's page its own spells alone, in the game's order, DI their count; a
        preserver's page kept. PICK_PAGE: a Shinobi's first page kits.rav_pick_top (its own level if none
        left). PICK_TOP: the level button goes round the levels up to kits.shinobi_pick_level with one left."""
        page = [0, 2, 3, 6, 8, 9, 11, 17, 19, 12, 25, 35, 36, 44, 40, 50, 60]
        for level in (6, 9, 12, 13, 16):
            sheet = wotr_sheet((THIEF,), (level,), 1, SHINOBI_BYTE)
            most = kits.shinobi_pick_level(level)
            for known in self.known_sets(level):
                self.member(2, sheet, known)
                self.reader(2)
                self.rules(0, RULE_HI_KITS)
                self.mu.mem_write((GDS + USE_WHO_SEG) * 16 + 7, b"".join(struct.pack("<H", s) for s in page))
                self.interrupt("pick_list", eax=len(page), es=0x1234)
                got = [struct.unpack_from("<H", self.mu.mem_read((GDS + USE_WHO_SEG) * 16 + 7, 40), 2 * i)[0]
                       for i in range(self.reg("edi"))]
                with self.subTest(level=level, known=known):
                    self.assertEqual(got, [s for s in page if s in OWN])
                    self.interrupt("pick_page", eax=0x1105)
                    top = kits.rav_pick_top(lambda s: s in known, most, False)
                    self.assertEqual(self.reg("eax"), 0x1100 | (top or most))
                    left = [lvl for lvl in range(1, most + 1) if any(at == lvl and s not in known and s < 300 for s, at in OWN.items())]
                    for button in range(2, most + 2):
                        self.mu.mem_write(SS * 16 + 0x900 - 2, struct.pack("<H", 5))
                        self.assertTrue(self.interrupt("pick_top", eax=button) & 0x40)
                        want = min((lvl for lvl in left if lvl >= button), default=min(left, default=button - 1))
                        self.assertEqual(self.mu.mem_read(GDS * 16 + 0x43EC, 1)[0], want, button)
        self.member(2, wotr_sheet((PRESERVER,), (9,), 1, 1))
        self.mu.mem_write((GDS + USE_WHO_SEG) * 16 + 7, b"".join(struct.pack("<H", s) for s in page))
        self.interrupt("pick_list", eax=len(page))
        self.assertEqual(self.reg("edi"), len(page))

    def test_fill(self):
        """SH_FILL (creation's EXIT): CX more of the Shinobi's spells it doesn't know, the first in its list's
        order of a level up to kits.shinobi_pick_level; a new one only with its rule."""
        for level in (6, 10, 13):
            for new_rule in (RULE_NEW_SPELLS, 0):
                for count in (1, 3, 30):
                    self.rules(new_rule, RULE_HI_KITS)
                    self.member(0, wotr_sheet((THIEF,), (level,), 1, SHINOBI_BYTE), (6, 17))
                    self.call("sh_fill", ecx=count, esi=0)
                    most = kits.shinobi_pick_level(level)
                    want = [s for s, lvl in kits.RAV_SHINOBI_SPELLS if lvl <= most and s not in (6, 17)
                            and (new_rule or s < 320)][:count]
                    with self.subTest(level=level, new=new_rule, count=count):
                        self.assertEqual(self.known(0), {6, 17} | set(want))

    # ---- scrolls
    def scroll(self, reader: int, spell: int):
        """SCROLL_LEARN for READER and wizard spell SPELL (the game's ES:BX its known bits' byte, [BP-4] the
        spell, AX 0: not known): (AX, the message due, LEARN_RESULT)."""
        self.reader(reader)
        self.mu.mem_write(SS * 16 + 0x900 - 4, struct.pack("<H", spell))
        flags = self.interrupt("scroll_learn", eax=0, es=GDS + KNOWN_SEG, ebx=reader * 15 + spell // 8)
        ax = self.reg("eax")
        self.assertEqual(bool(flags & 0x40), ax == 0)
        return ax, self.var("learn_msg"), self.header(279)

    def test_scroll(self):
        """A Shinobi's scroll (SCROLL_LEARN's SH_SCROLL): another spell refused (AX 1, LEARN_NOT_ITS: the scroll
        kept); its own read against its read languages (LEARN_READ_CHANCE: AD&D's for its thief level and race,
        SH_READ_LANG), unread LEARN_UNREAD, then INT's chance (LEARN_FAILED), AX 0 (the game teaches it, the
        message then taking it back). The d100s from the game's seed, the dice log told (+2076, +2077)."""
        self.rules(RULE_THIEF_TABLE, RULE_HI_KITS | RULE_HI_INT)
        table = bytearray(8 + 8 * 8)
        for race in range(8):
            table[8 + 8 * race + 7] = (race * 5) & 0xFF
        self.mu.mem_write((GDS + THIEF_TABLE) * 16, bytes(table))
        results = set()
        for level in (6, 10, 13):
            for race in (1, 3):
                sheet = wotr_sheet((THIEF,), (level,), race, SHINOBI_BYTE)
                self.member(3, sheet, intelligence=12)
                ax, msg, result = self.scroll(3, 8)  # (Magic Missile: not its own)
                self.assertEqual((ax, msg, result), (1, 4, 4))
                self.mu.mem_write(TSR * 16 + self.sym["learn_msg"], b"\0")
                read = min(95, game.AD_D_THIEF[7][level - 1] + race * 5)  # (INT 12: no adjustment)
                for seed in range(0, 4000, 97):
                    self.mu.mem_write(GDS * 16 + SEED, struct.pack("<I", seed))
                    ax, msg, result = self.scroll(3, 17)  # (Invisibility)
                    roll = self.header(2076)
                    with self.subTest(level=level, race=race, seed=seed):
                        self.assertEqual(ax, 0)
                        self.assertEqual(self.header(2077), read)
                        self.assertEqual(result == 3, roll > read)  # (LEARN_UNREAD)
                        self.assertEqual(msg, result if result else 0)
                        if result != 3:
                            self.assertEqual(self.header(277), 50)  # (INT 12's chance)
                            self.assertEqual(result == 1, self.header(278) > 50)
                    results.add(result)
                    self.mu.mem_write(TSR * 16 + self.sym["learn_msg"], b"\0")
        self.assertEqual(results, {0, 1, 3})

    def test_scroll_int(self):
        """The read languages roll's chance has the mod's INT adjustment (RL_INT, game.int_read_adjustment):
        a 10th-level Shinobi of race 1 (+5) at INT 3 to 25, no more than THIEF_MOST."""
        self.rules(RULE_THIEF_TABLE, RULE_HI_KITS)
        table = bytearray(8 + 8 * 8)
        table[8 + 8 + 7] = 5  # (race 1: the tables' rows from race 0)
        self.mu.mem_write((GDS + THIEF_TABLE) * 16, bytes(table))
        for level in (2, 10, 17):
            for intelligence in (3, 8, 9, 10, 12, 17, 18, 19, 20, 21, 22, 25):
                self.member(2, wotr_sheet((THIEF,), (level,), 1, SHINOBI_BYTE), intelligence=intelligence)
                self.scroll(2, 17)
                with self.subTest(level=level, intelligence=intelligence):
                    want = game.AD_D_THIEF[7][level - 1] + 5 + game.int_read_adjustment(intelligence)
                    self.assertEqual(self.header(2077), max(0, min(95, want)))
                self.mu.mem_write(TSR * 16 + self.sym["learn_msg"], b"\0")

    def test_scroll_others(self):
        """A preserver's and a plain thief's scroll as before: no read roll, no refusal."""
        self.rules(0, RULE_HI_KITS | RULE_HI_INT)
        self.member(0, wotr_sheet((THIEF,), (9,), 1, 1))
        self.assertEqual(self.scroll(0, 8)[0], 0)
        self.assertEqual(self.header(2076, 2), 0)
        self.member(0, wotr_sheet((THIEF,), (9,), 1, SHINOBI_BYTE))
        self.rules(0, RULE_HI_INT)
        self.assertEqual(self.scroll(0, 8)[0], 0)  # (the kits' rule off: no Shinobi)

    def test_scroll_counts_the_new_spells(self):
        """INT 16's most is 11 a level: three of the mod's 1st-level spells and eight of the game's fill it, and a
        scroll of a ninth is kept (it was rolled for and learnt, 2026-12-27); a spell fewer, and it is rolled for."""
        at = {n: self.sym[n] for n in ("ns_levels", "ns_known_at", "ns_known_bit")}
        table = lambda n, i: self.image[at[n] + i]
        in_sheet = [i for i in range(17) if table("ns_levels", i) == 1
                    and table("ns_known_at", i) < ravager.SHEET_SIZE and table("ns_known_at", i) != 0x3D][:3]
        self.assertEqual(len(in_sheet), 3)
        self.mu.mem_write(GDS * 16 + ravlog.SPELL_STARTS, bytes([0] + [12] * 9 + [115]))  # (0-11 of 1st level)
        for rules in (RULE_NEW_SPELLS, 0):
            for old in (7, 8):
                sheet = bytearray(wotr_sheet((PRESERVER,), (9,), 1, 1))
                for i in in_sheet:
                    sheet[table("ns_known_at", i)] |= table("ns_known_bit", i)
                self.rules(rules, RULE_HI_KITS | RULE_HI_INT)
                self.member(1, bytes(sheet), tuple(range(old)), intelligence=16)
                ax, _, result = self.scroll(1, 8)
                full = bool(rules) and old == 8
                with self.subTest(rules=rules, old=old):
                    self.assertEqual((ax, result == 2), (int(full), full))
                    if full:
                        self.assertEqual(self.header(278), 11)  # (LEARN_ROLL: those known, for the log)
                self.mu.mem_write(TSR * 16 + self.sym["learn_msg"], b"\0")

    def test_patches(self):
        """The two sites' patches and table entries; EL_SPHERE's three entries the Shinobi's way in."""
        by_name = {p.name: p for p in ravager.PATCHES}
        for name, number, original in (("shinobi_cast_level", 209, "83c404"), ("shinobi_level_up", 210, "837e080b")):
            p = by_name[name]
            self.assertEqual(p.original, bytes.fromhex(original))
            self.assertEqual(p.replacement[:3], bytes((0xCD, 0xF5, number)))
            self.assertEqual(len(p.replacement), len(p.original))
            self.assertEqual(struct.unpack_from("<H", self.image, self.sym["site_table"] + 2 * number)[0],
                             self.sym[{209: "sh_cast_level", 210: "scholar_level_up"}[number]])
        for number, label in ((90, "sh_sphere_di"), (91, "sh_sphere_bp"), (92, "sh_sphere_bp")):
            self.assertEqual(struct.unpack_from("<H", self.image, self.sym["site_table"] + 2 * number)[0], self.sym[label])

    # ---- past 20th: any thief's illusions (Dragon Kings' rogues), the Shinobi's own table on
    @staticmethod
    def high_thieves():
        """(sheet, kind): thieves at 21st-30th, a Shinobi ("shinobi") and of no kit or another ("rogue"); a
        thief/preserver at 21st (none: a preserver's class casts) and a 20th-level thief (none)."""
        out = [(wotr_sheet((THIEF,), (level,), 1, SHINOBI_BYTE), "shinobi") for level in range(21, 31)]
        out += [(wotr_sheet((THIEF,), (level,), 1, byte), "rogue") for level in (21, 24, 28, 30) for byte in (0, 1)]
        out += [(wotr_sheet((PRESERVER, THIEF), (21, 21), 3, 0), None), (wotr_sheet((THIEF,), (20,), 1, 0), None)]
        return out

    def kind_with(self, kind, rules_hi):
        """Whose spells a sheet of KIND gets with RULES_HI: a Shinobi's with the kits' rule, else a thief's with
        AD&D's tables."""
        if kind == "shinobi" and rules_hi & RULE_HI_KITS:
            return "shinobi"
        return "rogue" if kind and rules_hi & RULE_HI_TABLES else None

    def test_high_cast(self):
        """SHINOBI_CAST_LEVEL past 20th: a Shinobi's kits.shinobi_cast (no most), a thief's kits.rogue_cast (AD&D's
        tables on: a Shinobi with the kits' rule off too); kept without the rule, for a thief/preserver and at 20th."""
        for n, (sheet, kind) in enumerate(self.high_thieves()):
            member = n % 4
            self.member(member, sheet)
            level = sheet[0x1E + list(sheet[0x1B:0x1E]).index(THIEF)]
            for rules_hi in (RULE_HI_KITS | RULE_HI_TABLES, RULE_HI_TABLES, RULE_HI_KITS, 0):
                self.rules(0, rules_hi)
                self.mu.mem_write(SS * 16 + 0x900 + 6, struct.pack("<H", member))
                self.site(209, (member, THIEF), eax=level, esi=THIEF, ebx=0x2222)
                whose = self.kind_with(kind, rules_hi)
                want = {"shinobi": kits.shinobi_cast, "rogue": kits.rogue_cast}.get(whose, lambda x: x)(level)
                with self.subTest(n=n, rules=rules_hi):
                    self.assertEqual(self.reg("eax"), want)

    def test_high_spook(self):
        """Spook's save (NS_SPOOK_SAVE) past 20th: a Shinobi's or another thief's casting level, as
        kits.spook_penalty has it with kits.rogue_casts (AD&D's tables on), nothing more otherwise."""
        for n, (sheet, kind) in enumerate(self.high_thieves()):
            level = sheet[0x1E + list(sheet[0x1B:0x1E]).index(THIEF)]
            pres = max([sheet[0x1E + i] for i in range(3) if sheet[0x1B + i] in (11, 18)], default=0)
            for rules_hi in (RULE_HI_KITS | RULE_HI_TABLES, RULE_HI_TABLES, RULE_HI_KITS, 0):
                self.rules(RULE_NEW_SPELLS, rules_hi)
                self.member(0, sheet)
                self.mu.mem_write(SS * 16 + 0x900 + 8, struct.pack("<H", 0))
                self.mu.mem_write(SS * 16 + 0x900 + 0x14, struct.pack("<H", ravspells.SPOOK))
                self.call("ns_spook_save", edi=100)
                whose = self.kind_with(kind, rules_hi)
                rogue = whose == "rogue" and kits.rogue_casts(level, True, pres)
                want = kits.spook_penalty(pres, level if whose == "shinobi" else 0, level if rogue else 0)
                with self.subTest(n=n, rules=rules_hi):
                    self.assertEqual(self.reg("edi"), 100 + want)

    def test_high_slots(self):
        """KIT_TABLE past 20th: a thief's class (no kit's table) its ROGUE_SLOTS row with AD&D's tables, a Shinobi's
        (SBT_SHINOBI) its SHINOBI_HIGH row, spell levels 1-7 (none past), the 30th's on; the game's kept before
        21st and for any other class."""
        frame = SS * 16 + 0x900
        for level in (20, 21, 23, 25, 28, 30, 33):
            for spell_level in range(1, 10):
                self.mu.mem_write(frame + 0x0C, struct.pack("<H", spell_level))
                for table, cls, rules_hi in ((0, THIEF, RULE_HI_TABLES), (0, THIEF, 0), (3, THIEF, RULE_HI_KITS),
                                             (0, PRESERVER, RULE_HI_TABLES)):
                    self.rules(0, rules_hi)
                    self.mu.mem_write(TSR * 16 + self.sym["sb_table"], bytes((table,)))
                    self.mu.mem_write(frame + 8, struct.pack("<H", cls))
                    self.call("kit_table", eax=0x55, ecx=level, ebp=0x900)
                    if table == 3:
                        want = kits.high_row(level, True)[spell_level - 1] if level >= 21 and spell_level <= 7 else \
                            (kits.SEEKER_SLOTS[min(level, 16) - 6][spell_level - 1] if spell_level <= 4 else 0)
                    elif cls == THIEF and rules_hi and level >= 21:
                        want = kits.high_row(level, False)[spell_level - 1] if spell_level <= 7 else 0
                    else:
                        want = 0x55
                    with self.subTest(level=level, spell_level=spell_level, table=table, cls=cls, rules=rules_hi):
                        self.assertEqual(self.reg("eax"), want)
                        self.assertEqual(self.reg("ecx") & 0xFF, level)

    def test_high_level_up(self):
        """SHINOBI_LEVEL_UP past 20th: ZF set (the pick) for a thief's level up from 21st with AD&D's tables, as for
        a Shinobi's; clear for a thief/preserver and at 20th."""
        for n, (sheet, kind) in enumerate(self.high_thieves()):
            member = n % 4
            self.member(member, sheet)
            for rules_hi in (RULE_HI_TABLES, RULE_HI_KITS, 0):
                self.rules(0, rules_hi)
                self.mu.mem_write(SS * 16 + 0x900 + 8, struct.pack("<H", THIEF))
                flags = self.site(210, esi=member)
                with self.subTest(n=n, rules=rules_hi):
                    self.assertEqual(bool(flags & 0x40), self.kind_with(kind, rules_hi) is not None)

    def test_high_pick_any(self):
        """PICK_ANY past 20th: a thief's (AD&D's tables) highest level up to its row's (kits.rogue_pick_level) with
        one of RAV_ROGUE_SPELLS it doesn't know; a Shinobi's from its own list up to its SHINOBI_HIGH row's."""
        rogue = [s for s, _ in kits.RAV_ROGUE_SPELLS]
        for level in (21, 22, 24, 25, 27, 28, 30):
            for byte, rules_hi, mine in ((0, RULE_HI_TABLES, kits.RAV_ROGUE_SPELLS),
                                         (SHINOBI_BYTE, RULE_HI_KITS, kits.RAV_SHINOBI_SPELLS)):
                shinobi = mine is kits.RAV_SHINOBI_SPELLS
                sheet = wotr_sheet((THIEF,), (level,), 1, byte)
                for known in ((), tuple(rogue[:9]), tuple(rogue), tuple(s for s, _ in mine)):
                    self.rules(RULE_NEW_SPELLS, rules_hi)
                    self.member(1, sheet, known)
                    self.interrupt("pick_any", eax=0, esi=1)
                    most = kits.rogue_pick_level(level, shinobi)
                    want = max((lvl for s, lvl in mine if lvl <= most and s not in known), default=0)
                    with self.subTest(level=level, shinobi=shinobi, known=len(known)):
                        self.assertEqual(self.reg("eax"), want)

    def test_high_page(self):
        """PICK_LIST at 6th level: Mislead (337) on the page of a preserver, a thief past 20th and a Shinobi who doesn't
        know it, off it once known, with the new spells' rule alone; the game's own spells of the page kept for the
        preserver, the thieves' cut to their own (Improved Haste, 74, the Shinobi's)."""
        page_at = (GDS + USE_WHO_SEG) * 16 + 7
        mislead, page = 337, [69, 70, 74, 76]
        for who, sheet, rules_hi, own in (
                ("preserver", wotr_sheet((PRESERVER,), (12,), 1, 1), RULE_HI_KITS, page),
                ("thief", wotr_sheet((THIEF,), (27,), 1, 0), RULE_HI_TABLES, []),
                ("Shinobi", wotr_sheet((THIEF,), (23,), 1, SHINOBI_BYTE), RULE_HI_KITS, [74])):
            for known in ((), (mislead,)):
                for new_rule in (RULE_NEW_SPELLS, 0):
                    self.rules(new_rule, rules_hi)
                    self.member(2, sheet, known)
                    self.reader(2)
                    self.mu.mem_write(GDS * 16 + 0x43EC, struct.pack("<H", 6))
                    self.mu.mem_write(page_at, struct.pack("<4H", *page))
                    self.interrupt("pick_list", eax=len(page))
                    got = list(struct.unpack(f"<{self.reg('edi')}H", self.mu.mem_read(page_at, 2 * self.reg("edi"))))
                    with self.subTest(who=who, known=known, new=new_rule):
                        self.assertEqual(got, own + ([mislead] if new_rule and not known else []))

    def test_pages_with_spells(self):
        """CHOOSE A SPELL never shows an empty page while another has a spell (Daaki, 2026-12-28): a preserver, a
        thief past 20th and a Shinobi open it on the highest level with one left (PICK_PAGE) and LEVEL (PICK_TOP)
        goes to the next such level, round from the highest to the lowest, or stays. The wizards' Rift (113) is on
        no page, so it doesn't make one. With nothing left PICK_ANY's 0 keeps the window shut."""
        starts = (0, 12, 26, 41, 56, 69, 80, 90, 101, 109, 115)  # (each level's first spell: Rift on the 10th)
        self.mu.mem_write(GDS * 16 + ravlog.SPELL_STARTS, bytes(starts))
        game_own = {lvl: [s for s in range(starts[lvl - 1], starts[lvl]) if s != 113] for lvl in range(1, 11)}
        at, bit, of = (self.image[self.sym[name]:][:18] for name in ("ns_known_at", "ns_known_bit", "ns_levels"))
        new = {bit[i] if at[i] == 0xFF else 320 + i: of[i] for i in range(18) if of[i]}  # (0FFh: one of the list's own bits)
        self.enterContext(unittest.mock.patch.dict(NEW_KNOWN, {320 + i: (at[i], bit[i]) for i in range(18) if of[i] and at[i] < 0xFF}))
        everyone = {lvl: game_own[lvl] + [s for s in new if new[s] == lvl] for lvl in game_own}
        for who, sheet, top, rules_hi, pages in (
                ("preserver", wotr_sheet((PRESERVER,), (21,), 1, 1), 10, RULE_HI_INT, everyone),
                ("preserver of 9th", wotr_sheet((PRESERVER,), (9,), 1, 1), 5, RULE_HI_INT, everyone),
                ("Shinobi", wotr_sheet((THIEF,), (16,), 1, SHINOBI_BYTE), 4, RULE_HI_KITS, None),
                ("Shinobi of 27th", wotr_sheet((THIEF,), (27,), 1, SHINOBI_BYTE), kits.rogue_pick_level(27, True), RULE_HI_KITS, None),
                ("thief", wotr_sheet((THIEF,), (27,), 1, 0), kits.rogue_pick_level(27), RULE_HI_TABLES, None)):
            if pages is None:
                mine = kits.RAV_ROGUE_SPELLS if who == "thief" else kits.RAV_SHINOBI_SPELLS
                pages = {lvl: [s for s, at in mine if at == lvl] for lvl in range(1, top + 1)}
            for gone in ((), (1,), (top,), (2, 3), (1, top), tuple(range(2, 11)), tuple(range(1, top)), tuple(range(1, 11))):
                known = {s for lvl in gone for s in pages.get(lvl, ())}
                left = [lvl for lvl in range(1, top + 1) if lvl not in gone and pages[lvl]]
                self.rules(RULE_NEW_SPELLS | 128, rules_hi)  # (128: the 10th-level slots)
                self.member(2, sheet, known, 25)
                self.reader(2)
                with self.subTest(who=who, gone=gone):
                    self.interrupt("pick_any", eax=21 if top == 10 else 9 if pages is everyone else 0, esi=2)
                    self.assertEqual(self.reg("eax") & 0xFF, max(left, default=0))
                    if not left:
                        continue
                    self.interrupt("pick_page", eax=top)
                    self.assertEqual(self.mu.mem_read(GDS * 16 + 0x43EC, 1)[0], max(left))
                    for page in left:
                        self.mu.mem_write(GDS * 16 + 0x43EC, bytes((page + 1,)))  # (the button's own inc)
                        self.mu.mem_write(SS * 16 + 0x900 - 2, struct.pack("<H", top))
                        flags = self.interrupt("pick_top", eax=page + 1, ecx=0x3333)
                        self.assertTrue(flags & 0x40)
                        self.assertEqual(self.mu.mem_read(GDS * 16 + 0x43EC, 1)[0],
                                         min((lvl for lvl in left if lvl > page), default=min(left)))
                        self.assertEqual(self.reg("ecx"), 0x3333)

    def test_high_own(self):
        """SH_OWN by whose: a thief's own list (RAV_ROGUE_SPELLS) alone, at their levels; the Shinobi's its own."""
        for byte, rules_hi, mine in ((0, RULE_HI_TABLES, dict(kits.RAV_ROGUE_SPELLS)),
                                     (SHINOBI_BYTE, RULE_HI_KITS, dict(kits.RAV_SHINOBI_SPELLS))):
            self.rules(RULE_NEW_SPELLS, rules_hi)
            self.member(0, wotr_sheet((THIEF,), (25,), 1, byte))
            self.call("sh_member", esi=0)
            for spell in sorted(set(dict(kits.RAV_SHINOBI_SPELLS)) | {0, 8, 27}):
                self.call("sh_own", eax=spell, ecx=0)
                with self.subTest(byte=byte, spell=spell):
                    self.assertEqual(bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1), spell in mine)
                    if spell in mine:
                        self.assertEqual(self.reg("ecx") & 0xFF, mine[spell])

    def test_high_refused(self):
        """A spell not its own from a spellbook: LEARN_NO_ROGUE for a thief past 20th (Charm Person, a Shinobi's),
        LEARN_NOT_ITS for a Shinobi (Magic Missile); the book kept."""
        self.rules(RULE_NEW_SPELLS, RULE_HI_KITS | RULE_HI_TABLES | RULE_HI_INT)
        for byte, spell, result in ((0, 2, intlearn.NO_ROGUE), (1, 8, intlearn.NO_ROGUE), (SHINOBI_BYTE, 8, intlearn.NOT_ITS)):
            self.member(0, wotr_sheet((THIEF,), (21,), 1, byte))
            with self.subTest(byte=byte):
                self.assertEqual(self.scroll(0, spell), (1, result, result))
            self.mu.mem_write(TSR * 16 + self.sym["learn_msg"], b"\0")

    def book_use(self, sheet: bytes, obj: int, kind: int = 77, bits: int = 0x400) -> bool:
        """BOOK_USE (75BE6h) for member 1 with SHEET and the item 5, object OBJ of type KIND (its classes 0880h):
        whether the box's spell icon takes a click. Every register kept."""
        types, items = 0x9000, 0x9400
        self.mu.mem_write(GDS * 16 + 0x19CD, struct.pack("<HH", 0x20, types))
        self.mu.mem_write(GDS * 16 + 0x19C1, struct.pack("<HH", 0x10, items))
        self.mu.mem_write(types * 16 + 0x20 + 15 * kind + 0x0C, struct.pack("<H", 0x880))
        self.mu.mem_write(items * 16 + 0x10 + 5 * 0x17, struct.pack("<h", -obj))
        self.mu.mem_write(SS * 16 + 0x900 - 6, struct.pack("<H", 5))
        self.member(1, sheet)
        self.reader(1)
        self.mu.mem_write(GAME_CS * 16 + GAME_IP, bytes((0xCD, 0xF5, 48, 0x90, 0xF4)))
        self.mu.mem_write(SS * 16 + 0x7F0 - 6, struct.pack("<HHH", GAME_IP + 2, GAME_CS, 0x2))
        self.regs(esp=0x7F0 - 6, es=types, ebx=0x20 + 15 * kind, eax=bits, esi=0x1111, edi=0x2222)
        self.mu.emu_start(TSR * 16 + self.sym["site_int"], GAME_CS * 16 + GAME_IP + 3, count=200000)
        self.assertEqual(self.reg("ip"), GAME_IP + 3)
        self.assertEqual([self.reg(n) for n in ("eax", "ebx", "esi", "edi", "es", "esp", "ebp")],
                         [bits, 0x20 + 15 * kind, 0x1111, 0x2222, types, 0x7F0, 0x900])
        return not self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40

    def test_book_use(self):
        """A spellbook's icon: for the classes the game allows, a Shinobi and a thief past 20th; not for another
        thief, a one-use scroll (object 313xx) or another type."""
        self.rules(RULE_NEW_SPELLS, RULE_HI_KITS | RULE_HI_TABLES)
        shinobi = wotr_sheet((THIEF,), (6,), 1, SHINOBI_BYTE)
        rogue, multi = wotr_sheet((THIEF,), (21,), 1, 0), wotr_sheet((12, THIEF), (20, 21), 1, 0)
        for sheet in (shinobi, rogue, multi):
            for obj in (31000, 31033, 31199, 31400, 31499):
                self.assertTrue(self.book_use(sheet, obj), obj)
            for obj in (30999, 31200, 31303, 31399, 31500, 700):
                self.assertFalse(self.book_use(sheet, obj), obj)
            self.assertFalse(self.book_use(sheet, 31033, 76))
        for sheet in (wotr_sheet((THIEF,), (20,), 1, 0), wotr_sheet((9,), (21,), 1, 0)):
            self.assertFalse(self.book_use(sheet, 31033))
            self.assertTrue(self.book_use(sheet, 31033, bits=0x480))  # (the game's own yes)
            self.assertTrue(self.book_use(sheet, 31303, bits=0x80))
        patch = {p.name: p for p in ravager.PATCHES}["book_use"]
        self.assertEqual((patch.original, patch.replacement), (bytes.fromhex("2685470c"), bytes((0xCD, 0xF5, 48, 0x90))))


class ShinobiListTests(unittest.TestCase):
    def test_rav_list(self):
        """RAV_SHINOBI_SPELLS: SHINOBI_SPELLS' spells and levels, the new ones as ravspells numbers them, the
        sequel's others the same as Shattered Lands' but Protection from Normal Missiles, Improved
        Invisibility, Solid Fog, Confusion, Fear and Rainbow Pattern (the sequel's 35, 44, 50, 40, 41, 49), then
        the sequel's own past 20th; and, with both games' files, by
        their names (ravtransfer.spell_map)."""
        new = {game.FOG_SPELL: ravspells.FOG, game.REFLECT_SPELL: ravspells.REFLECT,
               game.SPOOK_SPELL: ravspells.SPOOK, game.FRIENDS_SPELL: ravspells.FRIENDS}
        moved = {36: 35, 46: 44, 51: 50, 41: 40, 43: 41, 50: 49}
        self.assertEqual(kits.RAV_SHINOBI_SPELLS[:len(kits.SHINOBI_SPELLS)],
                         tuple((new.get(s, moved.get(s, s)), lvl) for s, lvl in kits.SHINOBI_SPELLS))
        # (past 20th, the sequel's alone: Summon Shadow, Improved Haste, Mislead, Mass Invisibility)
        self.assertEqual(kits.RAV_SHINOBI_SPELLS[len(kits.SHINOBI_SPELLS):], ((65, 5), (74, 6), (337, 6), (86, 7)))
        # a thief's past 20th: its spells among the Shinobi's (the same routines know both), at the same levels
        self.assertLessEqual(set(kits.RAV_ROGUE_SPELLS), set(kits.RAV_SHINOBI_SPELLS))
        sl, wotr = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
        if not (sl and ravager.is_wotr_dir(wotr) and os.path.isfile(os.path.join(sl, "RESOURCE.GFF"))):
            self.skipTest("needs both games' files (DSUN_SL, DSUN_WOTR)")
        from dsloader import gff, ravtransfer
        sl_chunks = gff.read_gff(open(os.path.join(sl, "RESOURCE.GFF"), "rb").read())
        _, names = ravlog.spell_table(open(os.path.join(wotr, "RESOURCE.GFF"), "rb").read())
        for (sl_spell, _), (spell, _) in zip(kits.SHINOBI_SPELLS, kits.RAV_SHINOBI_SPELLS):
            if spell < 320:  # (by name: Hold Person is a priest spell too, 136, which spell_map would take)
                name = sl_chunks[("SPIN", sl_spell + 1)].split(b":", 1)[0].decode("latin1").strip().upper()
                self.assertEqual(names[spell].upper(), ravtransfer.SPELL_ALIASES.get(name, name), sl_spell)

if __name__ == "__main__":
    unittest.main()
