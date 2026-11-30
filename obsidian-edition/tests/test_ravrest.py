"""The priests' spells at a rest in Wake of the Ravager: DSCLOG2's REST_PRE (site 18, "rest_spells"), run in an
emulated CPU through SITE's INT F5h way in, with stand-ins for the two routines of the game it calls (62C00h,
"does a class of the member cast the spell", and the rest's own cast, 4787h:25h): who casts what on whom and
at which level, the slots taken and the ring's entry. A ranger's cures (RP_PRIEST's AH, Shattered Lands'
RP_RANGER: test_group4's test_rest_ranger): its casting level against the Loader's rule
(kits.spell_class_level) on the transferred party's sheets (test_ravkits.wotr_sheet), each ranger class at
each level with each kit, a human's earlier ranger class asleep and awake, the kits' rule on and off; and the
rest's own free Cure Disease still by a cleric's or druid's level. Needs nasm and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import dicelog, game, kitpages, kits, ravager, ravlog  # noqa: E402
from test_ravkits import ASM, wotr_sheet  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

TSR, GDS, SS, RING = 0x1000, 0x6000, 0x7000, 0xC000
SHEETS, CREATURES = 0x4800, 0x4900  # (segments of the test's sheets and creatures)
EFFECTS = (GDS - (0x47E0 - 0x3E71)) * 16  # (DSCLOG2's EFFECTS_GAP: the active effects from +24Dh, 10 bytes each)
HP_TABLE = (GDS - (0x47E0 - 0x45BE)) * 16  # (LEVEL_HP_GAP: +10h a class's group, +52h CON's hit points)
KNOWS_STUB = ((GDS + 0x4699 - 0x47E0) & 0xFFFF) * 16 + 0x25  # (62C00h's stub: spell, member)
CAST_STUB = ((GDS + 0x4787 - 0x47E0) & 0xFFFF) * 16 + 0x25  # (the rest's cast: spell, target, caster, level)
GAME_CS, GAME_IP, BP = 0x5555, 0x1233, 0x900
RULES, RULES_HI = 170, 270
RULE_LEVEL_10, RULE_HI_KITS, RULE_HI_RANGER, RULE_HI_REST = 128, 1, 2, 4096
SITE = 18
KNOWN_AT, HEALS_AT, CASTS_AT, CAST_COUNT = 0x8000, 0x9000, 0xA000, 0x9FFE  # (the stand-ins' tables, in the game's DS)
SLOTS, SLOTS_STRIDE, SPELL_LEVELS = 0x4474, 0x22, 0x0656 + 11
CURE_LIGHT, CURE_BLINDNESS, CURE_DISEASE, CURE_SERIOUS, NEUTRALIZE_POISON, CURE_CRITICAL = 117, 146, 148, 170, 178, 194
DISEASED, POISONED = 27, 71
FIRST_OF_LEVEL = (115, 130, 140, 160, 190, 205, 220, 255, 255, 255)  # (a stand-in for the game's table: the
# cures at their levels, 1st, 3rd, 4th and 5th)
HEALS = {CURE_LIGHT: 4, CURE_SERIOUS: 10, CURE_CRITICAL: 16}
CLERIC, FIGHTER, PRESERVER, RANGER, THIEF = 1, 9, 11, 13, 17
STUBS = """bits 16
knows:  push bp                 ; (spell [bp+6], member [bp+8]): AL the byte at DS:KNOWN_AT + 256 x the member
        mov bp, sp              ;   + the spell
        push bx
        mov bh, [bp + 8]
        mov bl, [bp + 6]
        mov al, [bx + %d]
        pop bx
        pop bp
        retf
        align 64
cast:   push bp                 ; (spell [bp+6], target, caster, level): the four words kept at DS:CASTS_AT +
        mov bp, sp              ;   8 x the calls before, counted at CAST_COUNT; the target's hit points more
        pusha                   ;   by the spell's word at HEALS_AT
        push es
        mov di, [%d]
        shl di, 3
        mov ax, [bp + 6]
        mov [di + %d], ax
        mov ax, [bp + 8]
        mov [di + %d + 2], ax
        mov ax, [bp + 10]
        mov [di + %d + 4], ax
        mov ax, [bp + 12]
        mov [di + %d + 6], ax
        inc word [%d]
        mov bx, [bp + 6]
        shl bx, 1
        mov ax, [bx + %d]
        imul si, [bp + 8], 0x31
        les bx, [0x19C9]
        add [es:bx + si], ax
        pop es
        popa
        pop bp
        retf
""" % (KNOWN_AT, CAST_COUNT, CASTS_AT, CASTS_AT, CASTS_AT, CASTS_AT, CAST_COUNT, HEALS_AT)


def ranger_level(sheet: bytes, kits_on: bool = True, capped: bool = True) -> int:
    """The level a sheet's ranger class casts its priest spells at (0 for none): kits.spell_class_level of
    the class awake (a human's earlier class asleep until the class it has now is of a higher level), its
    kit's with the kits' rule; CAPPED as with the level cap by XP (DSCLOG2's RANGER_MOST)."""
    classes = [c for c in sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]]
    levels = sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 3]
    best = 0
    for place, cls in enumerate(classes):
        if cls not in game.RANGER_CLASSES:
            continue
        if sheet[game.SHEET_RACE] == 1 and place and levels[0] <= levels[place]:
            continue
        kid = next((k for k in kitpages.kit_ids(sheet) if k in (kits.SEEKER, kits.JUSTIFIER)), 0) if kits_on else 0
        level = max(0, levels[place] - kits.ranger_cast_drop(kid))
        best = max(best, min(level, kits.ranger_cast_most(kid)) if capped else level)
    return best


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class RestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        from test_interrupt_hygiene import assemble
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
        cls.stubs = assemble(STUBS)

    def setUp(self):
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(TSR * 16 + self.sym["ring_seg"], struct.pack("<H", RING))
        mu.mem_write(0xF5 * 4, struct.pack("<HH", self.sym["site_int"], TSR))
        mu.mem_write(GDS * 16 + 0x19C5, struct.pack("<HHHH", 0, SHEETS, 0, CREATURES))
        mu.mem_write(GDS * 16 + SPELL_LEVELS, bytes(FIRST_OF_LEVEL))
        mu.mem_write(KNOWS_STUB, self.stubs[:64])
        mu.mem_write(CAST_STUB, self.stubs[64:])
        heals = bytearray(0x200)
        for spell, amount in HEALS.items():
            struct.pack_into("<H", heals, spell * 2, amount)
        mu.mem_write(GDS * 16 + HEALS_AT, bytes(heals))
        groups = bytearray(32)
        for cls in (9, 10, 13, 14, 15, 16):
            groups[cls] = 1  # (the warriors)
        mu.mem_write(HP_TABLE + 0x10, bytes(groups))
        mu.mem_write(HP_TABLE + 0x52, bytes((0,) * 15 + (1, 2, 2, 3, 4, 5, 5, 6, 6, 7, 7)))  # (CON 0-25)
        self.rules()
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)

    _sheets = {}

    def sheet(self, classes, levels, race: int = 2, kit: int = 0) -> bytes:
        """test_ravkits.wotr_sheet's, each made once."""
        key = (tuple(classes), tuple(levels), race, kit)
        if key not in self._sheets:
            self._sheets[key] = wotr_sheet(*key)
        return self._sheets[key]

    def rules(self, lo: int = RULE_LEVEL_10, hi: int = RULE_HI_REST | RULE_HI_RANGER | RULE_HI_KITS) -> None:
        self.mu.mem_write(TSR * 16 + self.sym["hdr"] + RULES, struct.pack("<H", lo))
        self.mu.mem_write(TSR * 16 + self.sym["hdr"] + RULES_HI, struct.pack("<H", hi))

    def member(self, n: int, sheet: bytes, hp: int = 30, most: int = 30, status: int = 1, con: int = 10,
               slots=(), casts=()) -> None:
        """Party member N (creature N, sheet N): SHEET with MOST hit points, HP of them now, its status and
        CON; its priest SLOTS left (from level 0) and the spells 62C00h says a class of it CASTS."""
        mu = self.mu
        sheet = bytearray(sheet)
        struct.pack_into("<h", sheet, 8, most)
        mu.mem_write(SHEETS * 16 + n * ravager.SHEET_SIZE, bytes(sheet))
        creature = bytearray(0x31)
        struct.pack_into("<hHH", creature, 0, hp, 0, n)
        creature[0x14], creature[0x15], creature[0x1B] = status, 1 + n, con
        mu.mem_write(CREATURES * 16 + n * 0x31, bytes(creature))
        mu.mem_write(GDS * 16 + SLOTS + SLOTS_STRIDE * n, bytes(slots).ljust(SLOTS_STRIDE, b"\0"))
        known = bytearray(256)
        for spell in casts:
            known[spell] = 1
        mu.mem_write(GDS * 16 + KNOWN_AT + 256 * n, bytes(known))

    def effects(self, *entries) -> None:
        """The active effects: (owner, effect)."""
        data = b"".join(struct.pack("<h4xB3x", owner, effect) for owner, effect in entries)
        self.mu.mem_write(EFFECTS + 0x24D, data + bytes(40))
        self.mu.mem_write(GDS * 16 + 0x2100, struct.pack("<H", len(entries)))

    def slots(self, n: int, count: int = 4):
        return tuple(self.mu.mem_read(GDS * 16 + SLOTS + SLOTS_STRIDE * n, count))

    def entry(self):
        """The ring's last entry: (kind, what, the frame's first five words)."""
        _, widx, size = struct.unpack("<HHH", self.mu.mem_read(TSR * 16 + self.sym["hdr"] + 8, 6))
        at = RING * 16 + self.sym["FAR_RING"] + (widx - 1) % size * dicelog.Entry.SIZE
        e = dicelog.Entry.parse(bytes(self.mu.mem_read(at, dicelog.Entry.SIZE)))
        return (e.kind, e.raw) + tuple(e.arg(at) for at in (6, 8, 0x0A, 0x0C, 0x0E))

    def rest(self, mode: int = 0):
        """REST_PRE as the game reaches it (INT F5h and the site's byte; [BP+6] the rest's MODE): the move it
        replaces made, the registers and the way back kept. The casts as (target, caster, spell, level)."""
        mu = self.mu
        mu.mem_write(GDS * 16 + CAST_COUNT, bytes(2))
        mu.mem_write(GAME_CS * 16 + GAME_IP, bytes((0xCD, 0xF5, SITE, 0xF4)))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp - 6, struct.pack("<HHH", GAME_IP + 2, GAME_CS, 0x2))
        mu.mem_write(SS * 16 + BP + 6, struct.pack("<H", mode))
        mu.mem_write(SS * 16 + BP - 6, struct.pack("<H", 0x5555))
        regs = dict(cs=TSR, ds=GDS, es=0x1234, ss=SS, esp=sp - 6, ebp=BP, eax=0x1111, ebx=0x2222, ecx=0x3333,
                    edx=0x4444, esi=0x5555, edi=0x6666, eflags=0x2)
        for reg, value in regs.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["site_int"], GAME_CS * 16 + GAME_IP + 3, count=2000000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_CS), mu.reg_read(r.UC_X86_REG_IP)), (GAME_CS, GAME_IP + 3))
        regs.update(cs=GAME_CS, esp=sp)
        for reg, value in regs.items():
            if reg != "eflags":
                self.assertEqual(mu.reg_read(getattr(r, "UC_X86_REG_" + reg.upper())) & 0xFFFF, value, reg)
        self.assertEqual(struct.unpack("<H", mu.mem_read(SS * 16 + BP - 6, 2))[0], 0)
        n, = struct.unpack("<H", mu.mem_read(GDS * 16 + CAST_COUNT, 2))
        casts = [struct.unpack("<4H", mu.mem_read(GDS * 16 + CASTS_AT + 8 * i, 8)) for i in range(n)]
        return [(target, caster, spell, level) for spell, target, caster, level in casts]

    def wounded(self) -> None:
        """Members 0, 2 and 3: a fighter unhurt, a thief with 2 of 40 hit points, a preserver out cold."""
        self.member(0, self.sheet((FIGHTER,), (9,)))
        self.member(2, self.sheet((THIEF,), (9,)), hp=2, most=40)
        self.member(3, self.sheet((PRESERVER,), (9,), 1), hp=-2, most=20, status=3)
        self.effects()

    def ranger_rest(self, sheet: bytes, slots=(0, 1), casts=(CURE_LIGHT,)):
        """A rest with member 1 of SHEET, a 1st-level slot left: the level it cast Cure Light Wounds at on
        the thief, 0 if it cast nothing."""
        self.wounded()
        self.member(1, sheet, slots=slots, casts=casts)
        made = self.rest()
        if not made:
            self.assertEqual(self.slots(1, len(slots)), tuple(slots))
            return 0
        self.assertEqual([c[:3] for c in made], [(2, 1, CURE_LIGHT)])
        self.assertEqual(self.slots(1, 2), (0, 0))
        self.assertEqual(self.entry(), (15, 1, 1, 2, CURE_LIGHT, 1, 0))  # (KIND_REST, RS_CAST: the caster, the
        return made[0][3]  # target, the spell, its slot's level, how many are left)

    def test_a_rangers_level(self):
        """Each ranger class at levels 1-30 with no kit and each of its three: a cure cast from 8th level (a
        Seeker's from 6th, a Justifier's from 10th), at its level less 7 (5, 9), no more than 9 (11, 7)."""
        cast = set()
        for cls in game.RANGER_CLASSES:
            for kit in range(4):
                for level in range(1, 31):
                    sheet = self.sheet((cls,), (level,), 2, kit)
                    want = ranger_level(sheet)
                    with self.subTest(cls=cls, kit=kit, level=level):
                        self.assertEqual(self.ranger_rest(sheet), want)
                    cast.add((kit, level, want))
        self.assertEqual({kit: min(level for k, level, want in cast if k == kit and want) for kit in range(4)},
                         {0: 8, 1: 8, 2: 10, 3: 6})  # (none, Stalker, Justifier, Seeker)
        self.assertEqual({kit: max(want for k, _, want in cast if k == kit) for kit in range(4)},
                         {0: 9, 1: 9, 2: 7, 3: 11})
        self.assertIn((0, 9, 2), cast)
        self.assertIn((3, 10, 5), cast)

    def test_rules(self):
        """Without the kits' rule a Seeker's and a Justifier's level is a ranger's; without the level cap by XP
        no level is the most (RANGER_MOST's test)."""
        for kit in (2, 3):
            for level in (6, 9, 12, 20, 30):
                sheet = self.sheet((RANGER,), (level,), 2, kit)
                self.rules(hi=RULE_HI_REST | RULE_HI_RANGER)
                self.assertEqual(self.ranger_rest(sheet), ranger_level(sheet, kits_on=False), (kit, level))
                self.assertEqual(ranger_level(sheet, kits_on=False), min(9, max(0, level - 7)))
                self.rules(lo=0)
                self.assertEqual(self.ranger_rest(sheet), ranger_level(sheet, capped=False), (kit, level))
                self.rules()
        self.rules(hi=RULE_HI_RANGER | RULE_HI_KITS)  # (the rest's rule off: nothing cast)
        self.wounded()
        self.member(1, self.sheet((RANGER,), (9,)), slots=(0, 1), casts=(CURE_LIGHT,))
        self.assertEqual(self.rest(), [])
        self.rules()
        self.assertEqual(self.rest(mode=1), [])  # (the rest's other mode)
        self.assertEqual(len(self.rest()), 1)

    def test_other_classes(self):
        """No casting level for a class that is no priest's or ranger's, whatever its slots and 62C00h say; a
        cleric and a druid at their own level, a ranger with a priest's class at the better of the two."""
        for classes, levels, want in (((FIGHTER,), (20,), 0), ((THIEF,), (12,), 0), ((PRESERVER,), (15,), 0),
                                      ((12,), (9,), 0), ((10,), (9,), 0), ((CLERIC,), (3,), 3), ((5,), (7,), 7),
                                      ((RANGER, CLERIC), (9, 5), 5), ((RANGER, CLERIC), (14, 5), 7),
                                      ((CLERIC, RANGER), (1, 9), 2), ((FIGHTER, RANGER), (5, 9), 2),
                                      ((FIGHTER, PRESERVER, RANGER), (5, 5, 8), 1)):
            with self.subTest(classes=classes, levels=levels):
                self.assertEqual(self.ranger_rest(self.sheet(classes, levels)), want)

    def test_a_humans_classes(self):
        """A human's classes one after another (DUAL): its earlier ranger class casts nothing while it sleeps
        (until the class it has now is of a higher level), its kit's level once awake; a ranger class it
        has now is awake."""
        for classes, levels, kit, want in (((FIGHTER, RANGER), (5, 9), 0, 0), ((FIGHTER, RANGER), (9, 9), 0, 0),
                                           ((FIGHTER, RANGER), (10, 9), 0, 2), ((FIGHTER, RANGER), (10, 9), 3, 4),
                                           ((FIGHTER, RANGER), (5, 9), 3, 0), ((FIGHTER, RANGER), (11, 10), 2, 1),
                                           ((RANGER, FIGHTER), (9, 12), 0, 2), ((RANGER, FIGHTER), (9, 3), 0, 2),
                                           ((THIEF, FIGHTER, RANGER), (10, 3, 9), 0, 2),
                                           ((THIEF, FIGHTER, RANGER), (9, 3, 9), 0, 0)):
            sheet = self.sheet(classes, levels, 1, kit)
            with self.subTest(classes=classes, levels=levels, kit=kit):
                self.assertEqual(ranger_level(sheet), want)
                self.assertEqual(self.ranger_rest(sheet), want)

    def test_the_order(self):
        """The rest's order with a ranger in it: the most wounded first, the biggest cure that fits by the
        first member who can cast it, a cleric and a ranger each at its own level; the caster's slots taken."""
        self.wounded()
        self.member(0, self.sheet((CLERIC,), (7,)), slots=(0, 1, 0, 0, 1), casts=(CURE_LIGHT, CURE_SERIOUS))
        self.member(1, self.sheet((RANGER,), (9,)), hp=20, slots=(0, 2), casts=(CURE_LIGHT,))
        # the thief has 38 of 40 missing, 35 after the night (+3): the cleric's Cure Serious Wounds (10: 25
        # missing), its Cure Light Wounds (21), then the ranger's (17); the preserver's 19 are now the most,
        # and the ranger's second is its
        self.assertEqual(self.rest(), [(2, 0, CURE_SERIOUS, 7), (2, 0, CURE_LIGHT, 7), (2, 1, CURE_LIGHT, 2),
                                       (3, 1, CURE_LIGHT, 2)])
        self.assertEqual((self.slots(0, 5), self.slots(1, 2)), ((0, 0, 0, 0, 0), (0, 0)))
        self.assertEqual(self.entry(), (15, 1, 1, 3, CURE_LIGHT, 1, 0))

    def test_cure_disease(self):
        """Cure Disease on the Diseased by a ranger's 3rd-level slot (a ranger of 12th casts at 5th, FREE_CURES):
        the rest's own free cure goes by a cleric's or druid's level, none here; with a cleric of 4th the first
        who can casts it; with a cleric of 5th nobody does (the rest's own pass cures it free)."""
        def rest(cleric=0):
            self.wounded()
            if cleric:
                self.member(0, self.sheet((CLERIC,), (cleric,)), slots=(0, 0, 0, 1), casts=(CURE_DISEASE,))
            self.member(1, self.sheet((RANGER,), (12,)), slots=(0, 0, 0, 1), casts=(CURE_DISEASE,))
            self.effects((2, DISEASED))
            return self.rest(), self.slots(0), self.slots(1)
        self.assertEqual(rest(), ([(2, 1, CURE_DISEASE, 5)], (0, 0, 0, 0), (0, 0, 0, 0)))
        self.assertEqual(rest(cleric=4), ([(2, 0, CURE_DISEASE, 4)], (0, 0, 0, 0), (0, 0, 0, 1)))
        self.assertEqual(rest(cleric=5), ([], (0, 0, 0, 1), (0, 0, 0, 1)))


if __name__ == "__main__":
    unittest.main()
