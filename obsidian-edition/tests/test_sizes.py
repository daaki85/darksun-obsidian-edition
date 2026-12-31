"""The creature size rule (game.RULE_SIZE; DSCLOG's SIZE): AD&D's large weapon dice on a large target
(SIZE_DICE, from CAH_SWING), Hold Person and Charm Person sparing one (SIZE_SPARED, from SAVE_SUM), what
counts as large (IS_LARGE: Enlarged, the Loader's LARGE_BITS, a half-giant), and the Loader's side
(sizes.py)."""
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, gamepatch, sizes, specialize  # noqa: E402

import test_cahulaks as tc  # noqa: E402
import test_dsclog as td  # noqa: E402

SS, BP, GAME_DS = td.SS, td.BP, td.GAME_DS
RULE = 16384  # RULES_HI's RULE_HI_SIZE
LONG_SWORD, MACE, AXE, STAFF = 41, 20, 22, 3  # (types of those kinds: DSCLOG's KIND_OF_TYPE)
GYTHKA = game.GYTHKA_TYPE
MOONLIGHT = game.MOONLIGHT_TYPE  # (moonlight.py: one die by day, two at night)


def load_tests(loader, tests, pattern):
    suite = loader.loadTestsFromTestCase(LoaderTests)
    suite.addTests(SizeTests(name) for name in sorted(vars(SizeTests)) if name.startswith("test_"))
    return suite


class Gd:
    """A game for sizes.py: combatant N is creature N, NAMES and RACES by creature, EFFECTS (owner, id)."""
    def __init__(self, names, races, effects=()):
        self.names, self.races, self._effects = names, races, effects

    def combatants(self):
        return {n: n for n in range(len(self.names))}

    def combatant_creature(self, combatant):
        return combatant if 0 <= combatant < len(self.names) else None

    def creature_name(self, creature):
        return self.names[creature]

    def sheet(self, creature):
        return bytes(0x18) + bytes([self.races[creature]]) + bytes(0x2E)

    def effects(self):
        return [game.Effect(owner, owner, effect) for owner, effect in self._effects]


class LoaderTests(unittest.TestCase):
    def test_the_hammers_level(self):
        """Spiritual Hammer's caster level: the best of an elf's classes, a human's class now, not the fighter it
        was (#1473); in both games' sheets."""
        from dsloader import ravlog

        def bonus(race, *levels):
            sheet = bytearray(0x48)
            sheet[game.SHEET_RACE] = race
            sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 3] = bytes(levels)
            return sizes.blade_bonus(sizes.HAMMER_TYPE, bytes(sheet), b"")[0]
        self.addCleanup(ravlog.restore_layout)
        for layout in (ravlog.restore_layout, ravlog.apply_layout):
            layout()
            self.assertEqual([bonus(1, 6, 7, 0), bonus(1, 7, 6, 0), bonus(1, 13, 0, 0), bonus(3, 6, 7, 0)], [0, 1, 2, 1])

    def test_the_sequels_enlarged(self):
        """Wake of the Ravager's Enlarged is its effect 32 (SL's 16 another): Hold Person doesn't take on an
        Enlarged man-sized one there either (DSCLOG2's IS_LARGE), and the dice log says it is too big."""
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        gd = Gd(["Fermin", "Kovar"], [1, 1], effects=((0, 32), (1, 16)))
        self.assertEqual([sizes.spared(gd, 30, who) for who in (0, 1)], [True, False])

    def test_rule(self):
        self.assertEqual(game.RULE_SIZE >> 16, RULE)
        self.assertIn(("creature_size", game.RULE_SIZE), game.RULE_SETTINGS_GONE)  # (always on: game.RULES_ALWAYS)

    def test_large_dice(self):
        """One entry a weapon kind; AD&D's large dice where they differ from its small ones."""
        self.assertEqual(len(sizes.LARGE_DICE), len(specialize.KINDS))
        kinds = dict(zip(specialize.KINDS, sizes.LARGE_DICE))
        self.assertEqual(kinds["long sword"], (1, 12, 0))
        self.assertEqual(kinds["great axe"], (2, 8, 0))
        self.assertEqual(kinds["axe"], (1, 10, 0))  # (the battle axe's, Skills & Powers)
        self.assertEqual(kinds["pick"], (2, 4, -1))  # (the footman's pick's 2d4, its own +1 off)
        self.assertIsNone(kinds["quarterstaff"])
        self.assertEqual(sizes.dice_change(LONG_SWORD, True, 0), (1, 12, 0))
        self.assertIsNone(sizes.dice_change(LONG_SWORD, False, 0))
        self.assertEqual(sizes.dice_change(sizes.SHILLELAGH_TYPE, False, None), (1, 6, 1))
        self.assertIsNone(sizes.dice_change(sizes.SHILLELAGH_TYPE, True, None))
        self.assertEqual(sizes.dice_change(sizes.HAMMER_TYPE, True, None), (1, 4, -1))

    def test_large_table(self):
        gd = Gd(["Cermak", "Bulette", "Guard", "Guard", "Gerakis", "Silt Horror", "Slig"], [1, 12, 12, 1, 5, 12, 14])
        table = sizes.large_table(gd)
        self.assertEqual(len(table), sizes.LARGE_BYTES)
        bits = {n for n in range(sizes.MAP_COUNT) if table[n // 8] >> (n % 8) & 1}
        self.assertEqual(bits, {1, 2, 4, 5, 6})  # (the monster Guard, not the human one; the half-giant; the Slig)

    def test_a_member_named_as_a_kank(self):
        """The Isles' kanks have the thri-kreen's race and are beasts by name; a thri-kreen is a thri-kreen
        whatever its name: one of the party's named Kank or Jaguar, or another creature named Jaguar (Codex's
        review of #1651). All are large (the user's call on the thri-kreen, 2026-12-31)."""
        gd = Gd(["Kank", "Jaguar", "Soldier Kank", "Zik", "Kank", "Soldier Kank", "Jaguar"], [8] * 7)
        table = sizes.large_table(gd)
        self.assertEqual([n for n in range(7) if table[0] >> n & 1], list(range(7)))
        self.assertEqual([n for n in range(7) if sizes.is_large(gd, n)], list(range(7)))
        self.assertEqual([sizes.not_person(gd, 30, n) for n in range(7)],
                         ["a thri-kreen"] * 4 + ["a creature"] * 2 + ["a thri-kreen"])

    def test_the_books_sizes_that_change_a_fight(self):
        """The user's calls of 2026-12-31: some no longer large, others of the sequel's large now."""
        for name in ("Dark Spider", "Spider Mage", "Click-tunk!", "Daggoran", "Fire Eel", "Screamer Beetle"):
            self.assertFalse(sizes.large_by_table(name, 12), name)
        with mock.patch.object(sizes, "TABLE", sizes.RAV_NAMES):
            for name in ("Great Feyr", "Giant Snake"):
                self.assertFalse(sizes.large_by_table(name, 12), name)
            for name in ("Kartang", "Traxiss", "Garzak", "Ptar", "Ptar's Friend", "Gilad", "Danya", "Snappersaw"):
                self.assertTrue(sizes.large_by_table(name, 12), name)

    def test_spared(self):
        """Hold Person and Charm Person on a large one (or an Enlarged); Charm Person or Mammal only
        on a large person (a mammal monster is charmed whatever its size); other spells never."""
        gd = Gd(["Cermak", "Gerakis", "Bulette", "Tyr"], [1, 5, 12, 1], effects=((3, game.ENLARGE_EFFECT),))
        self.assertFalse(sizes.spared(gd, 30, 0))
        self.assertTrue(sizes.spared(gd, 30, 1))
        self.assertTrue(sizes.spared(gd, 86, 2))
        self.assertTrue(sizes.spared(gd, 2, 3))   # (Enlarged)
        self.assertTrue(sizes.spared(gd, 82, 1))
        self.assertFalse(sizes.spared(gd, 82, 2))  # (a beast: the mammal half)
        self.assertFalse(sizes.spared(gd, 63, 1))  # (Hold Monster)
        self.assertFalse(sizes.spared(gd, 30, 9))

    def test_not_person(self):
        """The game's own rule: Hold and Charm Person take only the peoples human to mul (races 1-7), Charm
        Person or Mammal a mammal (race 12) too; a thri-kreen never (the Tohr-kreen champion, 2026-12-07)."""
        gd = Gd(["Cermak", "Champion", "Bulette", "Gerakis", "Tusked"], [1, 8, 0, 5, 12])
        self.assertIsNone(sizes.not_person(gd, 30, 0))
        self.assertEqual(sizes.not_person(gd, 30, 1), "a thri-kreen")
        self.assertEqual(sizes.not_person(gd, 86, 1), "a thri-kreen")
        self.assertEqual(sizes.not_person(gd, 2, 2), "a creature")
        self.assertIsNone(sizes.not_person(gd, 86, 3))  # (a half-giant is a person: the size rule spares it)
        self.assertEqual(sizes.not_person(gd, 82, 1), "a thri-kreen")
        self.assertIsNone(sizes.not_person(gd, 82, 4))  # (a mammal)
        self.assertEqual(sizes.not_person(gd, 30, 4), "a creature")
        self.assertIsNone(sizes.not_person(gd, 63, 1))  # (Hold Monster)
        self.assertIsNone(sizes.not_person(gd, 30, 9))  # (no creature)


@unittest.skipIf(td.Uc is None, "unicorn not installed")
class SizeTests(tc.CahulaksTests):
    def large(self, thing, on=True):
        tail, = struct.unpack("<H", self.mu.mem_read(self.hdr + 1834, 2))
        off, = struct.unpack("<H", self.mu.mem_read(self.hdr + 1842, 2))
        at = tail * 16 + off + thing // 8
        byte = self.mu.mem_read(at, 1)[0]
        self.mu.mem_write(at, bytes([byte | 1 << (thing % 8) if on else byte & ~(1 << (thing % 8))]))

    def dice(self, kind, rules=RULE, index=0, made=0, item=3, count=2, sides=4, bonus=0):
        """CAH_SWING (with no cahulaks: SIZE_DICE alone) on the target set: [BP-0Eh..-12h] after."""
        self.rules_hi(rules)
        self.word("cah_who", -1)
        self.frame(m4=99, m14=index, mA=made, m8=2, p12=item, p14=kind, p16=1, p18=6, pA=12,
                   mE=count, m10=sides, m12=bonus)
        self.assertEqual(self.where("cahulaks_swing", ()), "end")
        return struct.unpack("<hhh", self.mu.mem_read(SS * 16 + BP - 0x12, 6))[::-1]

    def test_header(self):
        tail, = struct.unpack("<H", self.mu.mem_read(self.hdr + 1834, 2))
        off, = struct.unpack("<H", self.mu.mem_read(self.hdr + 1842, 2))
        self.assertTrue(tail and off)  # (LARGE_BITS: in the tail, not in the map's image section)
        self.assertEqual(bytes(self.mu.mem_read(tail * 16 + off, sizes.LARGE_BYTES)), bytes(sizes.LARGE_BYTES))

    def test_large_dice(self):
        """SIZE_DICE: a long sword's 1d12 on a large target (the Loader's bit), a mace's 1d6 (its +1 off),
        an axe as it was; on a smaller one as they were; Shillelagh 1d6+1 on a smaller one and its 2d4
        on a large one; the Spiritual Hammer 1d4 on a large one; only the call's first swing and an item
        (the rule always on: its bit clear the same)."""
        self.target(thing=20, race=1)
        self.large(20)
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8), (1, 12, 0))
        self.assertEqual(self.dice(MACE, count=1, sides=6, bonus=1), (1, 6, 0))
        self.assertEqual(self.dice(AXE, count=1, sides=8), (1, 10, 0))
        self.assertEqual(self.dice(STAFF, count=1, sides=6), (1, 6, 0))  # (no large dice of its own)
        self.assertEqual(self.dice(sizes.SHILLELAGH_TYPE), (2, 4, 0))
        self.assertEqual(self.dice(sizes.HAMMER_TYPE, count=1, sides=4, bonus=1), (1, 4, 0))
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8, rules=0), (1, 12, 0))
        for change in (dict(index=1), dict(item=-1)):
            self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8, **change), (1, 8, 0), change)
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8, index=2, made=2), (1, 12, 0))
        self.assertEqual([self.dice(MOONLIGHT, count=n, sides=8) for n in (1, 2)], [(1, 12, 0), (2, 12, 0)])
        self.large(20, False)
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8), (1, 8, 0))
        self.assertEqual(self.dice(MOONLIGHT, count=2, sides=8), (2, 8, 0))
        self.assertEqual(self.dice(sizes.SHILLELAGH_TYPE), (1, 6, 1))
        self.assertEqual(self.dice(sizes.HAMMER_TYPE, count=1, sides=4, bonus=1), (1, 4, 1))

    def test_grand_master_on_large(self):
        """A grand master's large dice a die larger too (Player's Option: Combat & Tactics: a long
        sword 1d20 against a large target): the attacker's sheet ([BP+10h]) a 9th-level fighter of
        the long sword; a master's (5th) as ever; and the rule's bit clear the same (always on)."""
        from dsloader import game as g
        self.target(thing=20, race=1)
        self.large(20)
        attacker = tc.tg.SHEETS * 16 + 3 * 0x47
        sheet = bytearray(0x47)
        sheet[0x14] = 1  # (the long sword, kind 0, chosen)
        sheet[0x21:0x24], sheet[0x24:0x27] = bytes((9, 0, 0)), bytes((9, 0, 0))
        self.mu.mem_write(attacker, bytes(sheet))
        self.mu.mem_write(self.hdr + 170, struct.pack("<H", g.RULE_SPECIALIZE))
        self.frame(p10=3)
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=10), (1, 20, 0))
        self.assertEqual(self.dice(MACE, count=1, sides=8, bonus=1), (1, 6, 0))  # (not its weapon spec)
        sheet[0x24] = 5
        self.mu.mem_write(attacker, bytes(sheet))
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8), (1, 12, 0))
        sheet[0x24] = 9
        self.mu.mem_write(attacker, bytes(sheet))
        self.mu.mem_write(self.hdr + 170, struct.pack("<H", 0))
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=10), (1, 20, 0))

    def test_what_is_large(self):
        """IS_LARGE: the Loader's bit, a half-giant (its race), or Enlarged (the game's effect 16)."""
        self.target(thing=21, race=game.RACE_HALF_GIANT, creature=8)
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8), (1, 12, 0))
        self.target(thing=22, race=1)
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8), (1, 8, 0))
        self.effects((22, game.ENLARGE_EFFECT))
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8), (1, 12, 0))
        self.effects((23, game.ENLARGE_EFFECT), (22, 3))
        self.assertEqual(self.dice(LONG_SWORD, count=1, sides=8), (1, 8, 0))

    def save(self, spell, thing, rules=RULE, mods=2):
        """SAVE_SUM with a d20 of 10 and MODS on SPELL at THING: the sum."""
        self.rules_hi(rules)
        self.frame(m2=10 | 14 << 8, m20=0, p6=thing, p8=6, pA=spell)
        self.where("save_sum", (8,), eax=mods & 0xFF)
        got = self.mu.mem_read(SS * 16 + BP - 2, 1)[0]
        return got - 256 if got >= 128 else got

    def test_spared(self):
        """SIZE_SPARED: Hold Person (both) and Charm Person on a large target, Charm Person or Mammal on
        a large person, saved (SAVE_MOST, 110); a man-sized one, a beast for Charm Person or Mammal,
        another spell or the rule off: the sum as it was."""
        self.effects()
        self.target(thing=30, race=game.RACE_HALF_GIANT, creature=8)
        self.target(thing=31, race=1, creature=9)
        self.target(thing=32, race=12, creature=10)
        self.large(32)
        for spell in (2, 30, 86, 82):
            self.assertEqual(self.save(spell, 30), 110, spell)
            self.assertEqual(self.save(spell, 31), 12, spell)
        self.assertEqual(self.save(30, 32), 110)
        self.assertEqual(self.save(82, 32), 12)
        self.assertEqual(self.save(63, 30), 12)
        self.assertEqual(self.save(30, 30, rules=0), 110)  # (the rule's bit clear: as on)

    def pre(self, text, kind, box=False, rules=RULE, x=0xEC, y=28):
        """SIZE_PRE on a damage line TEXT about to be drawn at X, Y: (the line, [BP+10h] its colour, the
        word it pushed, SP after)."""
        self.rules_hi(rules)
        self.mu.mem_write(SS * 16 + BP - 0x2E, text.encode() + bytes(40 - len(text)))
        self.frame(m6=0 if box else 0x30, m4=0 if box else 0x1000, pC=x, pE=y, p10=0x2F, p12=0x1234)
        p = tc.tg.patch("size_pre")
        mu = self.mu
        self.at += 0x100
        start = td.CALLER * 16 + self.at
        mu.mem_write(start, p.replacement + b"\xf4")
        for reg, value in dict(cs=td.CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=td.IF | 2, esi=kind).items():
            mu.reg_write(getattr(tc.r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(start, 0, count=200000)
        self.assertEqual(mu.reg_read(tc.r.UC_X86_REG_IP), self.at + len(p.replacement) + 1)
        self.assertEqual((mu.reg_read(tc.r.UC_X86_REG_BP), mu.reg_read(tc.r.UC_X86_REG_SI)), (BP, kind))
        got = bytes(mu.mem_read(SS * 16 + BP - 0x2E, 40)).split(b"\0")[0].decode()
        ink, = struct.unpack("<H", mu.mem_read(SS * 16 + BP + 0x10, 2))
        pushed, = struct.unpack("<H", mu.mem_read(SS * 16 + mu.reg_read(tc.r.UC_X86_REG_SP), 2))
        return got, ink, pushed, mu.reg_read(tc.r.UC_X86_REG_SP)

    def test_wide_inventory_large_damage(self):
        from unicorn import UC_HOOK_CODE
        from test_cahulaks import TSR, r
        lines = []
        def observe(mu, address, size, data):
            if address == TSR * 16 + self.sym["wide_damage_begin"]:
                mu.reg_write(r.UC_X86_REG_AX, 1)
            else:
                p = mu.reg_read(r.UC_X86_REG_ES) * 16 + mu.reg_read(r.UC_X86_REG_DI)
                lines.append(bytes(mu.mem_read(p, 32)).split(b"\0")[0].decode())
        for label in ("wide_damage_begin", "wide_damage_emit"):
            at = TSR * 16 + self.sym[label]
            self.mu.hook_add(UC_HOOK_CODE, observe, begin=at, end=at)
        self.assertEqual(self.pre("1.5x1D8+13", LONG_SWORD),
                         ("1.5x1D8+13", 0x2F, 0x1234, 0x7FE))
        self.assertEqual(lines, ["1D12+13"])

    def test_line_before(self):
        """SIZE_PRE: the push made ([BP+12h]); Shillelagh's 2D4 made 1D6+1 (the rate kept) in the
        box, the inventory and the Look box; another weapon's line as it was; the rule's bit clear as
        on."""
        self.assertEqual(self.pre("1D8+7", LONG_SWORD), ("1D8+7", 0x2F, 0x1234, 0x7FE))
        self.assertEqual(self.pre("2D4", sizes.SHILLELAGH_TYPE, box=True)[:2], ("1D6+1/2D4", 0x2F))
        self.assertEqual(self.pre("1.5x2D4+2", sizes.SHILLELAGH_TYPE)[:2], ("1.5x1D6+3", 0x2F))
        self.assertEqual(self.pre("2D4", sizes.SHILLELAGH_TYPE, x=0x50)[0], "1D6+1")
        self.assertEqual(self.pre("2D4", sizes.SHILLELAGH_TYPE, rules=0)[:2], ("1D6+1", 0x2F))

    def test_damage_lines(self):
        """SIZE_PRE: an item box's damage line given the large dice after a slash before it is drawn
        (Shillelagh's 2D4 after its 1D6+1); nothing on the inventory screen or in the Look box, or for a
        weapon whose large dice are its own; the rule's bit clear as on."""
        box = lambda text, kind, **kw: self.pre(text, kind, box=True, x=13, **kw)[0]
        self.assertEqual(self.pre("1D8-1", LONG_SWORD, box=True, x=13), ("1D8-1/1D12-1", 0x2F, 0x1234, 0x7FE))
        self.assertEqual(box("1D8+2", MOONLIGHT), "1D8+2/1D12+2")
        self.assertEqual(box("2D8+4", MOONLIGHT), "2D8+4/2D12+4")
        self.assertEqual(box("1D6+1", MACE), "1D6+1/1D6")
        self.assertEqual(box("1D4+1", sizes.HAMMER_TYPE), "1D4+1/1D4")
        self.assertEqual(box("1D6+12", MACE), "1D6+12/1D6+11")
        self.assertEqual(box("2D4", sizes.SHILLELAGH_TYPE), "1D6+1/2D4")
        self.assertEqual(self.pre("1D8+7", LONG_SWORD)[0], "1D8+7")
        self.assertEqual(box("1D6", STAFF), "1D6")
        self.assertEqual(box("1D8", LONG_SWORD, rules=0), "1D8/1D12")

    def test_box_fit(self):
        """BOX_FIT: on the box's last row (y 46 on, the one INFO's button shares, at x 73: ten characters
        from the text's 13) a line too long is cut to the game's own (its first dice:
        "2D4/1D10+1" would misstate the small dice); on a row above it, or one that fits, as it is (Daaki's Bone +1
        Gythka, 2026-11-29)."""
        box = lambda text, kind, y=49, x=13: self.pre(text, kind, box=True, x=x, y=y)[0]
        self.assertEqual(box("2D4+1", GYTHKA), "2D4+1")
        self.assertEqual(box("2D4+1", GYTHKA, y=46), "2D4+1")
        self.assertEqual(box("2D4+1", GYTHKA, y=45), "2D4+1/1D10+1")
        self.assertEqual(box("2D4+1", GYTHKA, y=42), "2D4+1/1D10+1")
        self.assertEqual(box("1D8-1", LONG_SWORD), "1D8-1")
        self.assertEqual(box("1D8-1", LONG_SWORD, x=1), "1D8-1/1D12-1")  # (twelve fit from x 1)
        self.assertEqual(box("1D8", LONG_SWORD), "1D8/1D12")
        self.assertEqual(box("2D4", GYTHKA), "2D4/1D10")
        self.assertEqual(box("1D4+1", sizes.HAMMER_TYPE), "1D4+1/1D4")
        self.assertEqual(box("1D6+12", MACE), "1D6+12")  # (cut: its large dice too)
        self.assertEqual(box("2D4", sizes.SHILLELAGH_TYPE), "1D6+1/2D4")
        self.assertEqual(box("2D4+1", GYTHKA, x=80), "2D4+1/1D10+1")  # (past the button: none of its)

    def test_line_patch(self):
        """SIZE_PRE is patched; SIZE_LINE's site (the line drawn again after) is not any more."""
        p = tc.tg.patch("size_pre")
        self.assertEqual((p.offset, p.original.hex()), (0x72A8A, "ff7612"))
        self.assertEqual(p.replacement[:3], bytes((0xCD, 0x98, gamepatch.SIZE_PRE_SITE)))
        self.assertNotIn("size_line", [q.name for q in gamepatch.PATCHES])


if __name__ == "__main__":
    unittest.main()


class SourceDiceTests(unittest.TestCase):
    def test_dark_sun_weapons(self):
        """The Dark Sun weapons guide's dice against large: the gythka 2d4/1d10, the chatkcha thrown
        1d6+2/1d4+2, the cahulaks 1d6/1d6 (as small)."""
        from dsloader import sizes, specialize
        kind = specialize.KINDS.index
        self.assertEqual(sizes.LARGE_DICE[kind("gythka")], (1, 10, 0))
        self.assertEqual(sizes.LARGE_DICE[kind("chatkcha")], (1, 4, 0))
        self.assertIsNone(sizes.LARGE_DICE[kind("cahulaks")])
