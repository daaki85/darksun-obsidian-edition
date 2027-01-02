"""Weapon specialization's kinds (specialize.py)."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, kits, restrict, specialize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_restrict  # noqa: E402

# The game's weapon types (DSUN's IT1R: a weapon's flags at +0, 1 melee, 2 missile, 10h thrown),
# and the ones that are no kind: spell-made weapons, gloves, the broken weapon
WEAPON_TYPES = (0, 1, 2, 3, 17, 18, 19, 20, 21, 22, 28, 29, 30, 31, 32, 33, 37, 41, 44, 45, 46, 47, 48, 50,
                63, 64, 69, 80, 81, 84, 85, 93, 94, 97, 98, 107, 111, 112, 113)
NO_KIND = (28, 29, 30, 31, 32, 37, 93, 107, 113)


class KindTests(unittest.TestCase):
    def test_twenty_two_kinds(self):
        self.assertEqual(len(specialize.KINDS), 22)
        self.assertEqual(specialize.KINDS[specialize.DEFAULT], "long sword")

    def test_every_weapon_sorted(self):
        """Every weapon type is a kind, or one of the few that are none; every kind has a type."""
        for t in WEAPON_TYPES:
            self.assertEqual(specialize.kind_of(t) is None, t in NO_KIND, t)
        self.assertEqual(set(specialize.KIND_OF_TYPE.values()), set(range(22)))

    def test_some_kinds(self):
        name = lambda t: specialize.KINDS[specialize.kind_of(t)]
        self.assertEqual(name(98), "long sword")  # Bloodwrath
        self.assertEqual(name(game.GYTHKA_TYPE), "gythka")
        self.assertEqual(name(game.SHORT_SWORD_TYPE), "short sword")
        self.assertEqual(name(0), "staff sling")
        self.assertIsNone(specialize.kind_of(game.CLOAK_TYPE))


def sheet(chosen=(), classes=(9, 0, 0), levels=(4, 0, 0)):
    s = bytearray(game.SHEET_SIZE)
    for i, k in enumerate(chosen):
        s[game.SPEC_SLOTS + i] = k + 1
    s[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] = bytes(classes)
    s[game.SHEET_LEVELS:game.SHEET_LEVELS + 3] = bytes(levels)
    return bytes(s)


class SkillTests(unittest.TestCase):
    """specialize.skill: as DSCLOG's SPEC_OF (tests/test_dsclog.py SpecializeTests)."""
    LONG_SWORD, AXE = 45, 22

    def test_levels(self):
        S = specialize
        self.assertEqual(S.skill(sheet(), self.AXE), S.NONE)
        self.assertEqual(S.skill(sheet((0,)), self.AXE), S.PLAIN)
        self.assertEqual(S.skill(sheet((0,)), self.LONG_SWORD), S.SPECIAL)
        self.assertEqual(S.skill(sheet((0,), levels=(5, 0, 0)), self.LONG_SWORD), S.MASTER)
        self.assertEqual(S.skill(sheet((0,), levels=(9, 0, 0)), self.LONG_SWORD), S.GRAND)
        self.assertEqual(S.skill(sheet((0, 5), classes=(10, 0, 0), levels=(9, 0, 0)), self.AXE), S.SPECIAL)
        self.assertEqual(S.skill(sheet((0,), classes=(13, 0, 0)), self.LONG_SWORD), S.EXPERT)
        self.assertEqual(S.skill(sheet((0,), classes=(11, 17, 9), levels=(5, 5, 5)), self.LONG_SWORD), S.MASTER)

    def test_dual_class(self):
        """A human fighter turned preserver: no specialization until the new class's level passes
        the fighter's, then the fighter's again."""
        S = specialize
        s = bytearray(sheet((0,), classes=(11, 9, 0), levels=(3, 5, 0)))
        s[game.SHEET_RACE] = game.HUMAN
        self.assertEqual(S.skill(bytes(s), self.LONG_SWORD), S.PLAIN)
        s[game.SHEET_LEVELS] = 6
        self.assertEqual(S.skill(bytes(s), self.LONG_SWORD), S.MASTER)
        s[game.SHEET_RACE] = 2  # (an elf's are multiclass: all at once)
        s[game.SHEET_LEVELS] = 3
        self.assertEqual(S.skill(bytes(s), self.LONG_SWORD), S.MASTER)

    def test_bonuses(self):
        S = specialize
        self.assertEqual([(S.to_hit(l), S.damage(l)) for l in range(6)],
                         [(0, 0), (0, 0), (0, 0), (1, 2), (3, 3), (3, 3)])



class AttacksTests(unittest.TestCase):
    """specialize.attacks, as DSCLOG's PROBE_ATTACKS (the Characters tab's attacks line)."""

    def test_rates(self):
        from dsloader import specialize as sp
        self.assertEqual(sp.attacks(3, sp.PLAIN), 2)            # 3/2 to 1: a kind not chosen
        self.assertEqual(sp.attacks(4, sp.PLAIN), 3)            # 2 to 3/2
        self.assertEqual(sp.attacks(3, sp.SPECIAL), 3)
        self.assertEqual(sp.attacks(4, sp.GRAND), 6)            # one more
        self.assertEqual(sp.attacks(3, sp.EXPERT), 3)           # a ranger's: the game's
        self.assertEqual(sp.attacks(3, sp.NONE), 3)             # none chosen: the game's
        self.assertEqual(sp.attacks(3, sp.PLAIN, missile=True), 3)
        self.assertEqual(sp.attacks(2, sp.PLAIN), 2)            # not a warrior


class SpecializationsTests(unittest.TestCase):
    """GameData.specializations: the Characters tab's Weapons line."""

    def gd(self, s, rules=game.RULE_SPECIALIZE):
        gd = object.__new__(game.GameData)
        gd.rules = rules
        gd.sheet = lambda creature: s
        return gd

    def test_names(self):
        s = sheet((0, 5), classes=(10, 0, 0), levels=(9, 0, 0))
        self.assertEqual(self.gd(s).specializations(0), [("long sword", "specialized"), ("axe", "specialized")])
        self.assertEqual(self.gd(sheet((0,), classes=(13, 0, 0))).specializations(0),
                         [("long sword", "expertise"), ("bow", "expertise")])   # (a ranger's bow, unchosen)
        self.assertEqual(self.gd(sheet((0,), classes=(1, 13, 0), levels=(3, 3, 0))).specializations(0),
                         [("long sword", "expertise"), ("bow", "expertise")])   # a cleric/ranger too
        bow = specialize.KINDS.index("bow")
        self.assertEqual(self.gd(sheet((bow,), classes=(13, 0, 0))).specializations(0), [("bow", "expertise")])
        self.assertEqual(self.gd(sheet((0,), levels=(9, 0, 0))).specializations(0), [("long sword", "grand mastery")])
        self.assertEqual(self.gd(sheet((), classes=(1, 0, 0))).specializations(0), [])   # none chosen: no bow line
        self.assertEqual(self.gd(sheet((), classes=(9, 0, 0))).specializations(0), [])

    def test_each_kit_in_the_manual_s_words(self):
        """WEAPON-SPECS.md's first table, on the Characters tab and in the dice log's starting gear lines (term,
        weaponchoice.chosen_as): a Swashbuckler's weapon is its weapon of choice, not one that doesn't count yet."""
        from dsloader import weaponchoice
        spec, expert, choice = ("the weapon spec chosen", "the weapon expertise chosen", "the weapon of choice")
        for name, classes, kit, tab, log in (
                ("fighter", (9, 0, 0), 0, "specialized", spec), ("gladiator", (10, 0, 0), 0, "specialized", spec),
                ("ranger", (13, 0, 0), 0, "expertise", expert), ("Seeker", (14, 0, 0), 3, "expertise", expert),
                ("Justifier", (13, 0, 0), 2, "specialized", spec), ("Battle Mage", (11, 0, 0), 2, "expertise", expert),
                ("Crusader", (1, 0, 0), 3, "expertise", expert), ("Mind Warrior", (12, 0, 0), 2, "expertise", expert),
                ("Swashbuckler", (17, 0, 0), 1, "weapon of choice", choice)):
            with self.subTest(name=name), mock.patch.object(game, "RULES_IN_FORCE", game.RULE_KITS | game.RULE_SPECIALIZE):
                s = bytearray(sheet((0,), classes=classes))
                s[0x43] = kit
                self.assertEqual(self.gd(bytes(s)).specializations(0)[0], ("long sword", tab))
                self.assertEqual(weaponchoice.chosen_as(bytes(s), 0), log)

    def test_a_class_not_back_yet(self):
        """"Not yet" is for what doesn't count now: a human's fighter levels, or its Swashbuckler kit, until the new
        class's level has passed them."""
        from dsloader import kitpages
        for old, kit in ((9, 0), (17, 1)):
            for levels, there in (((3, 5, 0), False), ((6, 5, 0), True)):
                with self.subTest(old=old, there=there), \
                        mock.patch.object(game, "RULES_IN_FORCE", game.RULE_KITS | game.RULE_SPECIALIZE):
                    s = bytearray(sheet((0,), classes=(11, old, 0), levels=levels))
                    s[game.SHEET_RACE] = game.HUMAN
                    s[kitpages.KIT_BYTE] = kitpages.kit_byte(bytes(s), 1, kit)
                    want = "not yet" if not there else "weapon of choice" if kit else "mastery"
                    self.assertEqual(self.gd(bytes(s)).specializations(0), [("long sword", want)])


class SequelSpecializationsTests(unittest.TestCase):
    """The party card's Weapons line in Wake of the Ravager: each kind's rank by the kind, not by a Shattered
    Lands item type the sequel's table doesn't know (issue #567: every kind read "not yet" there)."""

    def gd(self, s):
        return SpecializationsTests.gd(self, s)

    @staticmethod
    def packed(chosen, classes=(9, 0, 0), levels=(9, 0, 0)):
        """sheet's, its specs packed as the game in force keeps them (the sequel's only there)."""
        return game.with_specs(sheet((), classes, levels), [k + 1 for k in chosen] + [0] * (4 - len(chosen)))

    def test_every_kind_in_both_games(self):
        from dsloader import ravlog
        expected = {}
        for k in range(len(specialize.KINDS)):
            expected[k] = self.gd(self.packed((k,))).specializations(0)
            self.assertEqual(expected[k], [(specialize.KINDS[k], "grand mastery")])
        ravlog.apply_layout()
        try:
            for k in range(len(specialize.KINDS)):
                self.assertEqual(self.gd(self.packed((k,))).specializations(0), expected[k], k)
            # (the same as the sequel's own weapon of the kind gives: its obsidian long sword, type 73)
            self.assertEqual(specialize.skill(self.packed((0,)), 73), specialize.GRAND)
            # a ranger's bow, unchosen: expertise in both games
            self.assertEqual(self.gd(self.packed((0,), classes=(13, 0, 0))).specializations(0),
                             [("long sword", "expertise"), ("bow", "expertise")])
        finally:
            ravlog.restore_layout()


class PickerTests(unittest.TestCase):
    def test_picker_clear_of_the_game(self):
        """The weapon window's slots come after the game's own buttons and pictures (to 833h; the
        dialogue window's replies are 81Ch-821h), and its id is none of the game's windows
        (3000-3013, 3020, 3024...) nor the kit panel's."""
        from dsloader import kitpages, weaponpages
        from dsloader import rollstore
        rows = [weaponpages.PICK_FIRST + k for k in range(22)]
        self.assertTrue(all(0x834 <= i < 0xBB8 and i != kitpages.KIT_BACK for i in rows))
        # (and clear of the kit pages' rows, 870h to 8A8h and so on, and STORE and RECALL: the 17th
        # to 22nd slots at 870h-875h were the kit rows' buttons, and the window left them out)
        self.assertFalse(set(rows) & set(range(kitpages.KIT_ROW, max(rollstore.STORE, rollstore.RECALL) + 1)))
        self.assertNotIn(weaponpages.PICKER, set(range(3000, 3014)) | {3020, 3024, kitpages.KIT_DISCIPLINES,
                                                                       kitpages.KIT_SPHERES})
        # (six slots across, four rows, inside the 214 by 182 window and above its title)
        w = weaponpages
        left = (w.PICK_WIDTH - w.PICK_COLUMNS * w.PICK_PITCH + (w.PICK_PITCH - w.PICK_SLOT)) // 2
        xs = [left + w.PICK_PITCH * (k % w.PICK_COLUMNS) for k in range(22)]
        ys = [w.PICK_TOP + w.PICK_PITCH * (k // w.PICK_COLUMNS) for k in range(22)]
        self.assertGreaterEqual(min(xs), 4)
        self.assertLessEqual(max(xs) + w.PICK_SLOT, w.PICK_WIDTH - 4)
        self.assertLess(max(ys) + w.PICK_SLOT, w.PICK_TITLE_Y)

    def test_picker_matches_dsclog(self):
        """DSCLOG's PK_HOVER finds the slot under the pointer, and PROBE_PK_TITLE and PROBE_PK_WIN
        place the lines and the window, from numbers of its own: weaponpages' layout."""
        import os
        import re
        from dsloader import weaponpages as w
        with open(os.path.join(os.path.dirname(__file__), "..", "dos", "dsclog.asm")) as f:
            source = f.read()
        equ = {m.group(1): m.group(2).split(";")[0].strip()
               for m in re.finditer(r"^(\w+)\s+equ\s+(.+)$", source, re.M)}

        def value(name):
            expr = equ[name]
            for other in sorted(equ, key=len, reverse=True):
                if other in expr and other != name:
                    expr = re.sub(r"\b%s\b" % other, str(value(other)), expr)
            return eval(expr.replace("/", "//"))

        left = (w.PICK_WIDTH - w.PICK_COLUMNS * w.PICK_PITCH + (w.PICK_PITCH - w.PICK_SLOT)) // 2
        self.assertEqual((value("PK_PICK_WIDTH"), value("PK_PICK_Y")), (w.PICK_WIDTH, w.PICK_TITLE_Y))
        self.assertEqual((value("PK_PICK_X"), value("PK_PICK_TOP")),
                         ((320 - w.PICK_WIDTH) // 2, (200 - w.PICK_HEIGHT) // 2))
        self.assertEqual((value("PK_SLOTS_X"), value("PK_SLOTS_Y")),
                         (value("PK_PICK_X") + left, value("PK_PICK_TOP") + w.PICK_TOP))
        self.assertEqual((value("PK_PITCH"), value("PK_SLOT")), (w.PICK_PITCH, w.PICK_SLOT))



class NewCharacterTests(unittest.TestCase):
    """weaponchoice: a new character's kinds made whole, and its starting weapon."""

    def kinds(self, chosen, classes):
        from dsloader import weaponchoice
        return weaponchoice.kinds_for(sheet(chosen, classes=classes))

    def test_defaults(self):
        self.assertEqual(self.kinds((), (10, 0, 0)), [1, 2, 0, 0])  # a gladiator: long sword, club
        self.assertEqual(self.kinds((), (9, 0, 0)), [1, 0, 0, 0])
        self.assertEqual(self.kinds((), (15, 0, 0)), [1, 0, 0, 0])  # a ranger
        self.assertEqual(self.kinds((2,), (10, 0, 0)), [3, 2, 0, 0])  # (kinds + 1 in the sheet)
        self.assertEqual(self.kinds((1,), (10, 0, 0)), [2, 1, 0, 0])

    def test_allowed_kinds(self):
        """A fighter/psionicist's choice kept to what the psionicist may use: its long sword
        default becomes the club, the first allowed."""
        from dsloader import weaponchoice
        psi_kinds = sorted(restrict.PSIONICIST_KINDS)
        s = sheet((0,), classes=(9, 12, 0))
        self.assertEqual(weaponchoice.kinds_for(s, psi_kinds), [2, 0, 0, 0])
        s = sheet((2,), classes=(9, 12, 0))  # (the dagger: allowed)
        self.assertEqual(weaponchoice.kinds_for(s, psi_kinds), [3, 0, 0, 0])

    def test_mind_warrior_exit(self):
        """A Mind Warrior who picks nothing (EXIT): a thri-kreen the chatkcha, as other thri-kreen
        (it may take it: restrict.allowed_kinds), another race the club, its first melee kind."""
        from dsloader import weaponchoice
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = game.RULE_KITS | game.RULE_SPECIALIZE
            melee = sorted(k for k in restrict.PSIONICIST_KINDS if k in kits.MELEE_KINDS)
            for race, allowed, want in ((8, melee + [kits.CHATKCHA], kits.CHATKCHA), (1, melee, 1)):
                s = bytearray(sheet((), classes=(12, 0, 0)))
                s[game.SHEET_RACE], s[0x43] = race, 2
                with self.subTest(race=race):
                    self.assertEqual(weaponchoice.kinds_for(bytes(s), allowed), [want + 1, 0, 0, 0])
        finally:
            game.RULES_IN_FORCE = old

    def test_myrmidon_polearm_second(self):
        """A Myrmidon (kits on): its first kind its own pick (the long sword for none), its second
        the polearm whatever was marked; another fighter one kind alone."""
        from dsloader import kits, weaponchoice
        s = bytearray(sheet((0, 5), classes=(9, 0, 0)))
        s[0x43] = 1
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = game.RULE_KITS
            self.assertEqual(weaponchoice.kinds_for(bytes(s)), [1, kits.POLEARM + 1, 0, 0])
            self.assertEqual(weaponchoice.kinds_for(bytes(sheet((13,), classes=(9, 0, 0)))[:0x43] + b"\x01"
                                                    + bytes(sheet((13,), classes=(9, 0, 0)))[0x44:]),
                             [14, kits.POLEARM + 1, 0, 0])  # (the bow, as any fighter may)
            self.assertEqual(weaponchoice.kinds_for(bytes(sheet((), classes=(9, 0, 0)))[:0x43] + b"\x01"
                                                    + bytes(sheet((), classes=(9, 0, 0)))[0x44:]),
                             [1, kits.POLEARM + 1, 0, 0])  # (none picked: the long sword)
            s[0x43] = 2
            self.assertEqual(weaponchoice.kinds_for(bytes(s)), [1, 0, 0, 0])
        finally:
            game.RULES_IN_FORCE = old

    def test_battle_mage_keeps_its_own(self):
        """A Battle Mage (kits on) keeps its one weapon spec, the long sword if none was marked, of
        its own kinds (restrict.allowed_kinds); another preserver none."""
        from dsloader import kits, weaponchoice
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = game.RULE_KITS | game.RULE_SPECIALIZE
            for chosen, want in (((5,), [6, 0, 0, 0]), ((), [1, 0, 0, 0]), ((5, 2), [6, 0, 0, 0])):
                s = bytearray(sheet(chosen, classes=(11, 0, 0)))
                s[0x43] = 2
                allowed = restrict.allowed_kinds(bytes(s), lambda t: bytes(game.ITEM_TYPE_SIZE))
                self.assertEqual(allowed, sorted(kits.BATTLE_MAGE_KINDS))
                self.assertEqual(weaponchoice.kinds_for(bytes(s), allowed), want)
            s[0x43] = 1
            self.assertEqual(weaponchoice.kinds_for(bytes(s)), [0, 0, 0, 0])
        finally:
            game.RULES_IN_FORCE = old

    def test_war_kits_pick_one(self):
        """A Crusader or Mind Warrior (kits on) keeps one weapon spec (its kinds: DSCLOG's
        KindsAllowedTests); a cleric of another kit none."""
        from dsloader import weaponchoice
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = game.RULE_KITS | game.RULE_SPECIALIZE
            for cls, kit in ((1, 3), (12, 2)):
                s = bytearray(sheet((5, 2), classes=(cls, 0, 0)))
                s[0x43] = kit
                with self.subTest(cls=cls, kit=kit):
                    self.assertEqual(weaponchoice.kinds_for(bytes(s)), [6, 0, 0, 0])
                    s[0x43] = 1
                    self.assertEqual(weaponchoice.kinds_for(bytes(s)), [0, 0, 0, 0])
        finally:
            game.RULES_IN_FORCE = old

    def test_own_defaults(self):
        """Picks left unmade on the weapon window: a Ghetto Fighter's dagger (kits on), a
        thri-kreen's chatkcha; kept to what's allowed."""
        from dsloader import kits, weaponchoice
        s = bytearray(sheet((), classes=(9, 17, 0)))
        s[0x18], s[0x43] = 2, 1  # (a dwarf fighter/thief, its first kit: the Ghetto Fighter)
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = game.RULE_KITS
            self.assertEqual(weaponchoice.kinds_for(bytes(s)), [kits.DAGGER + 1, 0, 0, 0])
            self.assertEqual(weaponchoice.kinds_for(bytes(s), [0, 4]), [1, 0, 0, 0])
            game.RULES_IN_FORCE = game.RULES_ALWAYS
            self.assertEqual(weaponchoice.kinds_for(bytes(s)), [1, 0, 0, 0])
        finally:
            game.RULES_IN_FORCE = old
        s = bytearray(sheet((), classes=(10, 0, 0)))
        s[0x18] = kits.THRI_KREEN
        self.assertEqual(weaponchoice.kinds_for(bytes(s)), [kits.CHATKCHA + 1, 2, 0, 0])
        self.assertEqual(weaponchoice.kinds_for(bytes(s), [0, 1]), [1, 2, 0, 0])

    def test_extra_kinds_cleared(self):
        self.assertEqual(self.kinds((2, 5), (9, 0, 0)), [3, 0, 0, 0])
        self.assertEqual(self.kinds((2,), (11, 0, 0)), [0, 0, 0, 0])

    def test_plain_weapon(self):
        from dsloader import weaponchoice
        start = bytes.fromhex("0cfc00001f002d000f27510000000000040a1c0000")
        new, slot = weaponchoice.plain_weapon(start, specialize.KINDS.index("dagger"))
        self.assertEqual(new.hex(), "60fb00001f0002000f271100000000000403100000"[:6] + new.hex()[6:])
        self.assertEqual((struct.unpack_from("<H", new, 0x0A)[0], struct.unpack_from("<H", new, 0x12)[0], slot), (17, 0x10, None))
        self.assertEqual(struct.unpack_from("<H", new, 0x0C)[0], 0)
        _, slot = weaponchoice.plain_weapon(start, specialize.KINDS.index("bow"))
        self.assertEqual(slot, game.EQUIP_SLOTS.index("missile"))
        self.assertEqual(len(weaponchoice.PLAIN), len(specialize.KINDS))



class StartWeaponTests(unittest.TestCase):
    """weaponchoice.start_weapon: in a material the character can use (the game's weapon types,
    as tests/test_dsclog.py's KindsAllowedTests has them)."""

    def start(self, kind, classes):
        from dsloader import weaponchoice
        from test_dsclog import KindsAllowedTests
        s = test_restrict.sheet(*classes)
        record = KindsAllowedTests.record.__get__(KindsAllowedTests("test_as_the_python"))
        got = weaponchoice.start_weapon(s, [specialize.KINDS.index(kind) + 1, 0, 0, 0], record)
        return (specialize.KINDS[got[0]], got[1][0]) if got else None

    def test_materials(self):
        self.assertEqual(self.start("long sword", (9,)), ("long sword", 81))  # the game's bone one
        self.assertEqual(self.start("long sword", (9, 3)), ("long sword", 45))  # fire: obsidian
        self.assertEqual(self.start("long sword", (9, 2)), ("long sword", 45))  # earth: obsidian
        self.assertEqual(self.start("dagger", (9, 2)), ("dagger", 17))
        self.assertEqual(self.start("mace", (9, 3)), ("mace", 46))  # a plain obsidian mace, the Loader's
        # the cahulaks: the game's bone ones (water's); the Loader's obsidian ones for earth and fire
        obsidian = game.OBSIDIAN_CAHULAKS_TYPE
        self.assertEqual(self.start("cahulaks", (9,)), ("cahulaks", 21))
        self.assertEqual(self.start("cahulaks", (9, 4)), ("cahulaks", 21))
        self.assertEqual(self.start("cahulaks", (9, 2)), ("cahulaks", obsidian))
        self.assertEqual(self.start("cahulaks", (9, 3)), ("cahulaks", obsidian))


class FinishNewTests(unittest.TestCase):
    """weaponchoice.finish_new on a party of one New character (a fake of the game's memory)."""
    DS, SHEETS, ITEMS, TYPES = 0x100, 0x2000, 0x3000, 0x4000

    def setUp(self):
        from unittest import mock
        self.mem = bytearray(0x10000)
        for ptr, at in ((game.SHEETS_PTR, self.SHEETS), (game.ITEMS_PTR, self.ITEMS), (game.ITEM_TYPES_PTR, self.TYPES)):
            struct.pack_into("<HH", self.mem, self.DS * 16 + ptr, at, 0)
        test = self

        class Guest:
            def read(self, at, n):
                return bytes(test.mem[at:at + n])

            def write(self, at, data):
                test.mem[at:at + len(data)] = data

        class Gd:
            guest, ds, rules = Guest(), self.DS, 0

            def creature(self, i):
                rec = bytearray(game.CREATURE_SIZE)
                if i == 0:
                    rec[game.CREATURE_NAME] = ord("G")
                    rec[game.CREATURE_STATUS] = game.STATUS_NEW
                return bytes(rec)

            def creature_name(self, i):
                return "Grog"

            def item_name(self, n):
                return "Leather Shield"

            def _worn(self, i):
                for n in range(test.items):
                    item = test.mem[test.ITEMS + n * game.ITEM_SIZE:test.ITEMS + (n + 1) * game.ITEM_SIZE]
                    yield n, bytes(item), b""
        self.gd = Gd()
        self.items = 0
        for patch in (mock.patch("dsloader.pickpocket.free_cell", lambda gd, it, m: 30),
                      mock.patch("dsloader.ring.Items", lambda gd: None),
                      mock.patch("dsloader.restrict.allowed_kinds", lambda sheet, read: list(range(22))),
                      mock.patch("dsloader.pickpocket.place", self.place)):
            patch.start()
            self.addCleanup(patch.stop)

    def place(self, gd, member, item, slot):  # (the harness has no lists: the slot byte alone)
        self.mem[self.ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = slot
        return True

    def give(self, type_, name, slot):
        rec = bytearray(game.ITEM_SIZE)
        struct.pack_into("<H", rec, game.ITEM_TYPE, type_)
        struct.pack_into("<H", rec, game.ITEM_NAME, name)
        rec[game.ITEM_SLOT] = slot
        at = self.ITEMS + self.items * game.ITEM_SIZE
        self.mem[at:at + game.ITEM_SIZE] = rec
        self.items += 1

    def item(self, n):
        at = self.ITEMS + n * game.ITEM_SIZE
        return (struct.unpack_from("<H", self.mem, at + game.ITEM_TYPE)[0], self.mem[at + game.ITEM_SLOT])

    def setup_character(self, kind, classes=(9, 0, 0), race=7):
        from dsloader import weaponchoice
        s = bytearray(sheet((specialize.KINDS.index(kind),), classes=classes))
        s[game.SHEET_RACE] = race
        s[game.SHEET_FLAGS:game.SHEET_FLAGS + 2] = b"\xff\xff"
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        right, left = game.WEAPON_HANDS
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.give(36, 0x40, left)  # (a shield)
        for t in range(game.GAME_TYPES + 25):  # (every class may use every type, as far as the game's lists go)
            self.mem[self.TYPES + t * game.ITEM_TYPE_SIZE + 0x10:self.TYPES + t * game.ITEM_TYPE_SIZE + 0x12] = b"\xff\xff"
        great_axe = weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0]
        self.mem[self.TYPES + great_axe * game.ITEM_TYPE_SIZE + 0x0F] = weaponchoice.TWO_HANDED
        return right, left

    def test_two_handed_takes_the_shield_off(self):
        from dsloader import weaponchoice
        right, left = self.setup_character("great axe")
        out = weaponchoice.finish_new(self.gd)
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0], right))
        self.assertEqual(self.item(1), (36, 30))  # (into a backpack cell)
        self.assertIn("goes into the backpack", out[0])
        self.assertIn("for the weapon spec chosen, in place of the bone long sword", out[1])

    def test_a_ranger_s_line_says_expertise(self):
        """The line names what the pick is (weaponchoice.chosen_as)."""
        from dsloader import weaponchoice
        self.setup_character("great axe", classes=(13, 0, 0))
        self.assertIn("for the weapon expertise chosen, in place", weaponchoice.finish_new(self.gd)[1])

    def test_shield_that_cant_move_keeps_the_long_sword(self):
        """The shield can't go into the backpack (no list to be had past the game's reserve): the
        long sword stays, nothing told, and a later pass makes the weapon once it can (#852)."""
        from dsloader import weaponchoice
        right, left = self.setup_character("great axe")
        moves = []
        self.place = lambda gd, member, item, slot: moves.append(slot) and False
        from unittest import mock
        with mock.patch("dsloader.pickpocket.place", lambda *a: self.place(*a)):
            self.assertEqual(weaponchoice.finish_new(self.gd), [])
            self.assertEqual(moves, [30])
            self.assertEqual(self.item(0), (weaponchoice.START_TYPE, right))
            self.assertEqual(self.item(1), (36, left))
            self.place = FinishNewTests.place.__get__(self)
            out = weaponchoice.finish_new(self.gd)
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0], right))
        self.assertEqual(self.item(1), (36, 30))
        self.assertIn("goes into the backpack", out[0])

    def test_the_weapons_link_kept_after_the_shield_moves(self):
        """The shield taken out of the list the long sword shares changes the sword's link: the weapon is made
        from the record as it is then, not as read before (Codex's review of #857)."""
        from dsloader import weaponchoice
        right, left = self.setup_character("great axe")
        next_at = self.ITEMS + game.ITEM_NEXT
        struct.pack_into("<h", self.mem, next_at, 1)

        def place(gd, member, item, slot):
            self.mem[self.ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = slot
            struct.pack_into("<h", self.mem, next_at, -1)
            return True
        from unittest import mock
        with mock.patch("dsloader.pickpocket.place", place):
            weaponchoice.finish_new(self.gd)
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0], right))
        self.assertEqual(struct.unpack_from("<h", self.mem, next_at)[0], -1)

    def test_one_hand_keeps_the_shield(self):
        from dsloader import weaponchoice
        right, left = self.setup_character("axe")
        weaponchoice.finish_new(self.gd)
        self.assertEqual(self.item(1), (36, left))

    def test_missile_slot_keeps_the_shield(self):
        """A staff sling (two-handed, as the bow) goes in the missile slot, not a hand: the game asks
        nothing of the hands for it, so the shield stays."""
        from dsloader import weaponchoice
        right, left = self.setup_character("staff sling")
        staff_sling = weaponchoice.PLAIN[specialize.KINDS.index("staff sling")][0]
        self.mem[self.TYPES + staff_sling * game.ITEM_TYPE_SIZE + 0x0F] = weaponchoice.TWO_HANDED
        weaponchoice.finish_new(self.gd)
        self.assertEqual(self.item(0), (staff_sling, weaponchoice.MISSILE_SLOT))
        self.assertEqual(self.item(1), (36, left))

    def test_a_missile_weapon_made_of_a_packed_sword_leaves_the_pack(self):
        """A missile weapon made of the long sword the game put in the backpack are moved to the missile place's list, not only
        given its number (left in the backpack's, the computer's turn with them never ended)."""
        from unittest import mock
        from dsloader import weaponchoice
        self.setup_character("staff sling")
        self.mem[self.ITEMS + game.ITEM_SLOT] = 14
        placed = []
        with mock.patch("dsloader.weaponchoice._packed_start", lambda item, owned: item[game.ITEM_SLOT] == 14), \
                mock.patch("dsloader.pickpocket.place", lambda gd, m, i, slot: placed.append((i, slot)) or True):
            weaponchoice.finish_new(self.gd)
        self.assertEqual(placed, [(0, weaponchoice.MISSILE_SLOT)])

    def test_a_half_giant_keeps_the_shield(self):
        from dsloader import weaponchoice
        right, left = self.setup_character("great axe", race=game.RACE_HALF_GIANT)
        self.gd.rules = game.RULE_HALF_GIANT
        weaponchoice.finish_new(self.gd)
        self.assertEqual(self.item(1), (36, left))

    def test_made_once(self):
        """A long sword handed over later stays one: the character has its kind's weapon."""
        from dsloader import weaponchoice
        right, left = self.setup_character("club", classes=(10, 0, 0))
        weaponchoice.finish_new(self.gd)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, left)
        self.assertEqual(weaponchoice.finish_new(self.gd), [])
        self.assertEqual(self.item(2)[0], weaponchoice.START_TYPE)

    def kreen(self, kind, room=True):
        """A New thri-kreen of weapon kind KIND with the game's chatkcha alone, through two passes: the first's lines
        and every item's (type, slot)."""
        from dsloader import kits, weaponchoice
        self.setUp()
        self.setup_character(kind, race=kits.THRI_KREEN)
        self.mem[self.ITEMS:self.TYPES] = bytes(self.TYPES - self.ITEMS)
        self.items = 0
        chatkcha = weaponchoice.PLAIN[kits.CHATKCHA]
        self.give(chatkcha[0], chatkcha[1], weaponchoice.MISSILE_SLOT)

        def add_to(gd, creature, rec, slot=None):
            if room:
                rec = bytearray(rec)
                rec[game.ITEM_SLOT] = slot
                at = self.ITEMS + self.items * game.ITEM_SIZE
                self.mem[at:at + game.ITEM_SIZE] = rec
                self.items += 1
            return room
        with mock.patch("dsloader.npcitems.add_to", add_to), mock.patch("dsloader.weaponchoice.bow_ahead"):
            out = weaponchoice.finish_new(self.gd)
            if room:
                self.assertEqual(weaponchoice.finish_new(self.gd), [])  # (made once)
        return out, [self.item(i) for i in range(self.items)]

    def test_a_thri_kreen_keeps_the_chatkcha_beside_its_weapon(self):
        """The game gives a thri-kreen the chatkcha alone: the weapon chosen comes beside it, the long sword too, and a
        missile weapon takes its place, the chatkcha in the backpack (Daaki's card, 2027-01-02)."""
        from dsloader import weaponchoice
        type_of = lambda kind: weaponchoice.PLAIN[specialize.KINDS.index(kind)][0]
        missile, right = weaponchoice.MISSILE_SLOT, game.WEAPON_HANDS[0]
        for kind in ("long sword", "pick", "gythka", "great axe"):
            with self.subTest(kind=kind):
                out, items = self.kreen(kind)
                self.assertEqual(items, [(type_of("chatkcha"), missile), (type_of(kind), right)])
                self.assertIn("beside the chatkcha", out[0])
        out, items = self.kreen("bow")
        self.assertEqual(items, [(type_of("chatkcha"), 30), (type_of("bow"), missile), (weaponchoice.ARROWS[1], weaponchoice.AMMO_SLOT)])
        self.assertIn("goes into the backpack", out[1])
        self.assertEqual(self.kreen("chatkcha"), ([], [(type_of("chatkcha"), missile)]))
        for kind in ("pick", "bow"):  # (no item to be had: as it was, for a later pass)
            self.assertEqual(self.kreen(kind, room=False), ([], [(type_of("chatkcha"), missile)]))


class ClassGearTests(FinishNewTests):
    """weaponchoice.class_gear: a New character's starting gear its classes can't use left behind."""

    def test_druid_leaves_the_armour(self):
        from dsloader import restrict, weaponchoice
        s = bytearray(sheet((), classes=(9, 5, 17)))  # (fighter/druid/thief, a half-elf)
        s[game.SHEET_RACE] = 7
        s[game.SHEET_FLAGS:game.SHEET_FLAGS + 2] = b"\xff\xff"
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        for t in (12, 13):  # (12 leather armour, 13 a long sword: types the game lets every class use)
            at = self.TYPES + t * game.ITEM_TYPE_SIZE
            self.mem[at + 0x10:at + 0x12] = b"\xff\xff"
        armour, sword = 12, 13
        self.give(armour, 0x20, 30)  # (in the backpack)
        self.give(sword, 0x21, game.WEAPON_HANDS[0])
        taken = []

        def unlink(gd, it, item, what, empty=False):
            taken.append(item)
            return empty  # (as ring.unlink does for a list's only item: the character's may empty)
        kinds = {armour: "armour", sword: "weapon"}
        with mock.patch("dsloader.ring.unlink", unlink), \
                mock.patch.object(restrict, "is_weapon", lambda typ: kinds.get(typ[0]) == "weapon"), \
                mock.patch.object(restrict, "is_armour", lambda typ: kinds.get(typ[0]) == "armour"), \
                mock.patch.object(restrict, "is_shield", lambda typ: False):
            for t in kinds:
                self.mem[self.TYPES + t * game.ITEM_TYPE_SIZE] = t  # (each type known by its first byte)
            out = weaponchoice.class_gear(self.gd)
        self.assertEqual(taken, [0])  # (the armour: a druid wears none; the sword stays)
        self.assertIn("left behind", out[0])

    def test_druid_leaves_the_shield_the_last_of_its_list(self):
        """A half-elf fighter/druid's shield, alone in its list once the armour is gone, goes too
        (it stayed: the list's only item was kept, as a container's must be)."""
        from dsloader import restrict, weaponchoice
        s = bytearray(sheet((), classes=(9, 5, 0)))
        s[game.SHEET_RACE] = 7
        s[game.SHEET_FLAGS:game.SHEET_FLAGS + 2] = b"\xff\xff"
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        shield = 4
        at = self.TYPES + shield * game.ITEM_TYPE_SIZE
        self.mem[at + 0x10:at + 0x12] = b"\xff\xff"
        self.mem[at] = shield
        self.give(shield, 0x05, game.WEAPON_HANDS[1])
        asked = []

        def unlink(gd, it, item, what, empty=False):
            asked.append(empty)
            return empty
        with mock.patch("dsloader.ring.unlink", unlink), \
                mock.patch.object(restrict, "is_weapon", lambda typ: False), \
                mock.patch.object(restrict, "is_armour", lambda typ: False), \
                mock.patch.object(restrict, "is_shield", lambda typ: typ[0] == shield):
            out = weaponchoice.class_gear(self.gd)
        self.assertEqual(asked, [True])
        self.assertIn("Shield is left behind", out[0])


class KitGearTests(FinishNewTests):
    """weaponchoice.kit_gear: a New character's starting gear fitted to its kit."""

    def setUp(self):
        super().setUp()
        rules = game.RULES_IN_FORCE
        game.RULES_IN_FORCE = game.RULE_KITS
        self.addCleanup(setattr, game, "RULES_IN_FORCE", rules)
        from dsloader import weaponchoice
        for t in range(game.GAME_TYPES + 25):
            self.mem[self.TYPES + t * game.ITEM_TYPE_SIZE + 0x10:self.TYPES + t * game.ITEM_TYPE_SIZE + 0x12] = b"\xff\xff"
        for kind, plain in enumerate(weaponchoice.PLAIN):  # (melee weapons, but the missile ones)
            self.mem[self.TYPES + plain[0] * game.ITEM_TYPE_SIZE] = 0x02 if kind in weaponchoice.MISSILE_KINDS else 0x01
        for shield in (4, 36):
            self.mem[self.TYPES + shield * game.ITEM_TYPE_SIZE] = 0x04
        great_axe = weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0]
        self.mem[self.TYPES + great_axe * game.ITEM_TYPE_SIZE + 0x0F] = weaponchoice.TWO_HANDED

    def character(self, cls, kit, chosen=()):
        s = bytearray(sheet(tuple(specialize.KINDS.index(k) for k in chosen), classes=(cls, 0, 0)))
        s[game.SHEET_FLAGS:game.SHEET_FLAGS + 2] = b"\xff\xff"
        s[0x43] = kit
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        return game.WEAPON_HANDS

    def test_shinobi_long_sword(self):
        from dsloader import weaponchoice
        right, left = self.character(17, 3)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        out = weaponchoice.kit_gear(self.gd)
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("short sword")][0], right))
        self.assertIn("a Shinobi can't use it", out[0])
        self.assertEqual(weaponchoice.kit_gear(self.gd), [])  # (once)

    def test_seeker_bow(self):
        """A Seeker's bow follows its ranger sphere (no bow kept whatever the sphere): a fire
        Seeker's wooden bow goes into the backpack; an earth one keeps it."""
        from dsloader import weaponchoice
        bow = weaponchoice.PLAIN[specialize.KINDS.index("bow")]
        for cls, kept in ((15, False), (14, True)):
            with self.subTest(cls=cls):
                self.setUp()
                self.character(cls, 3)
                self.give(bow[0], bow[1], weaponchoice.MISSILE_SLOT)
                out = weaponchoice.kit_gear(self.gd)
                self.assertEqual(self.item(0), (bow[0], weaponchoice.MISSILE_SLOT if kept else 30))
                self.assertEqual(bool(out), not kept)
                if out:
                    self.assertIn("a Seeker can't use it", out[0])

    def test_seeker_long_sword(self):
        """A Seeker whose weapon spec is the long sword starts with one its sphere allows, though it may use any: a
        fire or earth Seeker's obsidian; a water Seeker's stays the game's bone one."""
        from dsloader import weaponchoice
        obsidian = weaponchoice.OTHERS[specialize.KINDS.index("long sword")][0][0]
        materials = {weaponchoice.START_TYPE: restrict.BONE, obsidian: restrict.OBSIDIAN}
        for cls, type_ in ((15, obsidian), (14, obsidian), (16, weaponchoice.START_TYPE)):
            with self.subTest(cls=cls):
                self.setUp()
                right, _ = self.character(cls, 3, ("long sword",))
                for t, material in materials.items():
                    self.mem[self.TYPES + t * game.ITEM_TYPE_SIZE + restrict.TYPE_MATERIAL] = material
                    self.mem[self.TYPES + t * game.ITEM_TYPE_SIZE] = 0x01
                self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
                lines = weaponchoice.finish_new(self.gd)
                self.assertEqual(self.item(0), (type_, right))
                self.assertNotIn("can't use", " ".join(lines))

    def test_war_kits_start_with_their_spec(self):
        """A Crusader's club and a Mind Warrior's become the weapon chosen on the weapon window; once. One whose
        classes left the game's weapon behind is given it."""
        from dsloader import weaponchoice
        club = weaponchoice.PLAIN[specialize.KINDS.index("club")]
        for cls, kit, kind in ((4, "Crusader", "mace"), (12, "Mind Warrior", "dagger")):
            for held in (True, False):
                with self.subTest(kit=kit, held=held):
                    self.setUp()
                    number = next(i for i in range(1, 9) if self.kit_name(cls, i) == kit)
                    right, _ = self.character(cls, number, (kind,))
                    self.give(club[0], club[1], right if held else 0x20)

                    def add_to(gd, creature, rec, slot=None):
                        rec = bytearray(rec)
                        rec[game.ITEM_SLOT] = slot
                        at = self.ITEMS + self.items * game.ITEM_SIZE
                        self.mem[at:at + game.ITEM_SIZE] = rec
                        self.items += 1
                        return True
                    with mock.patch("dsloader.npcitems.add_to", add_to):
                        out = weaponchoice.kit_gear(self.gd)
                        self.assertEqual(weaponchoice.kit_gear(self.gd), [])
                    self.assertEqual(self.item(0 if held else 1),
                                     (weaponchoice.PLAIN[specialize.KINDS.index(kind)][0], right))
                    self.assertIn(f"{kind} for the {kit}'s weapon expertise", out[0])

    def kit_name(self, cls, number):
        from dsloader import kitpages
        self.character(cls, number)
        kid = kitpages.kit_at(bytes(self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE]), 0)
        return kitpages.name_of(kid) if kid else ""

    def test_poisoner_daggers(self):
        """A Poisoner (a halfling fighter/thief): a dagger in each hand, its long sword made one and
        its shield left behind; once. With the short sword its weapon spec, a short sword in each."""
        for chosen, kind in (((), "dagger"), (("dagger",), "dagger"), (("short sword",), "short sword")):
            with self.subTest(chosen=chosen):
                self.setUp()
                self.poisoner(chosen, kind)

    def test_poisoner_spec_changed(self):
        """A Poisoner given two daggers whose spec is now the short sword (still New): both made
        short swords."""
        from dsloader import weaponchoice
        right, left = self.character(9, 1, ("short sword",))
        s = bytearray(self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE])
        s[game.SHEET_RACE], s[game.SHEET_CLASSES + 1] = 6, 17
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        dagger = weaponchoice.PLAIN[specialize.KINDS.index("dagger")]
        self.give(dagger[0], dagger[1], right)
        self.give(dagger[0], dagger[1], left)
        out = weaponchoice.kit_gear(self.gd)
        sword = weaponchoice.PLAIN[specialize.KINDS.index("short sword")][0]
        self.assertEqual((self.item(0), self.item(1)), ((sword, right), (sword, left)))
        self.assertEqual(len(out), 2)
        self.assertEqual(weaponchoice.kit_gear(self.gd), [])

    def poisoner(self, chosen, kind):
        from dsloader import weaponchoice
        right, left = self.character(9, 1, chosen)
        s = bytearray(self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE])
        s[game.SHEET_RACE], s[game.SHEET_CLASSES + 1] = 6, 17
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.give(4, 0x05, left)
        taken = []

        def unlink(gd, it, item, what, empty=False):
            taken.append(item)
            at = self.ITEMS + item * game.ITEM_SIZE
            self.mem[at:at + game.ITEM_SIZE] = bytes(game.ITEM_SIZE)
            return True

        def add_to(gd, creature, rec, slot=None):
            at = self.ITEMS + self.items * game.ITEM_SIZE
            rec = bytearray(rec)
            rec[game.ITEM_SLOT] = slot
            self.mem[at:at + game.ITEM_SIZE] = rec
            self.items += 1
            return True
        with mock.patch("dsloader.ring.unlink", unlink), mock.patch("dsloader.npcitems.add_to", add_to):
            out = weaponchoice.kit_gear(self.gd)
            self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        blade = weaponchoice.PLAIN[specialize.KINDS.index(kind)][0]
        self.assertEqual(self.item(0), (blade, right))
        self.assertEqual(taken, [1])
        self.assertEqual(self.item(2), (blade, left))
        self.assertIn(f"{kind} in place of the", out[0])
        self.assertIn("second", out[1])

    def test_shadowblade_packed_shield(self):
        """A Shadowblade (a half-elf fighter/thief) fights without a shield: the game's starting
        one is left behind, in the backpack as in the left hand; once."""
        from dsloader import weaponchoice
        right, left = self.character(9, 1)
        s = bytearray(self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE])
        s[game.SHEET_RACE], s[game.SHEET_CLASSES + 1] = 4, 17
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        self.give(4, 0x05, 0x20)  # (a backpack cell)
        taken = []

        def unlink(gd, it, item, what, empty=False):
            taken.append(item)
            at = self.ITEMS + item * game.ITEM_SIZE
            self.mem[at:at + game.ITEM_SIZE] = bytes(game.ITEM_SIZE)
            return True
        with mock.patch("dsloader.ring.unlink", unlink):
            out = weaponchoice.kit_gear(self.gd)
            self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        self.assertEqual(taken, [0])
        self.assertIn("a Shadowblade fights without a shield", out[0])

    def test_ghetto_dagger(self):
        """A Ghetto Fighter (a dwarf fighter/thief): its long sword made a dagger, whatever its spec;
        once."""
        from dsloader import weaponchoice
        right, left = self.character(9, 1)
        s = bytearray(self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE])
        s[game.SHEET_RACE], s[game.SHEET_CLASSES + 1] = 2, 17
        self.mem[self.SHEETS:self.SHEETS + game.SHEET_SIZE] = s
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        out = weaponchoice.kit_gear(self.gd)
        self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        dagger = weaponchoice.PLAIN[specialize.KINDS.index("dagger")][0]
        self.assertEqual(self.item(0), (dagger, right))
        self.assertEqual(len(out), 1)
        self.assertIn("Ghetto Fighter fights best with one", out[0])

    def test_ravager_shield(self):
        from dsloader import weaponchoice
        right, left = self.character(9, 3)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.give(4, 0x05, left)
        taken = []

        def unlink(gd, it, item, what, empty=False):  # (the harness has no lists: the record emptied)
            taken.append(item)
            at = self.ITEMS + item * game.ITEM_SIZE
            self.mem[at:at + game.ITEM_SIZE] = bytes(game.ITEM_SIZE)
            return True
        given = []

        def add_to(gd, creature, rec, slot=None):  # (the harness has no lists: the next record)
            given.append((rec, slot))
            at = self.ITEMS + self.items * game.ITEM_SIZE
            rec = bytearray(rec)
            rec[game.ITEM_SLOT] = slot
            self.mem[at:at + game.ITEM_SIZE] = rec
            self.items += 1
            return True
        with mock.patch("dsloader.ring.unlink", unlink), mock.patch("dsloader.npcitems.add_to", add_to):
            out = weaponchoice.kit_gear(self.gd)
            self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        self.assertEqual(self.item(0), (weaponchoice.START_TYPE, right))
        self.assertEqual(taken, [1])  # (the shield taken away, not put in the backpack)
        self.assertIn("left behind", out[0])
        self.assertEqual(self.item(2), (weaponchoice.START_TYPE, left))  # (a second of its weapon, for the left hand)
        self.assertEqual(len(given), 1)
        self.assertIn("second", out[1])

    def test_myrmidon_two_weapons(self):
        """A Myrmidon with weapon specialization: a plain weapon of its second kind, the polearm, in the
        backpack."""
        from dsloader import weaponchoice
        right, left = self.character(9, 1, ("long sword", "polearm"))
        self.gd.rules = game.RULE_SPECIALIZE | game.RULE_KITS
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.give(4, 0x05, left)
        given = []

        def add_to(gd, creature, rec, slot=None):
            given.append((rec, slot))
            at = self.ITEMS + self.items * game.ITEM_SIZE
            rec = bytearray(rec)
            rec[game.ITEM_SLOT] = 20 if slot is None else slot
            self.mem[at:at + game.ITEM_SIZE] = rec
            self.items += 1
            return True
        with mock.patch("dsloader.npcitems.add_to", add_to):
            out = weaponchoice.kit_gear(self.gd)
            self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        self.assertEqual(self.item(2), (weaponchoice.PLAIN[specialize.KINDS.index("polearm")][0], 20))
        self.assertEqual(self.item(1), (4, left))  # (the shield kept)
        self.assertIn("Myrmidon", out[0])

    def test_brute_two_handed(self):
        """Without weapon specialization (its chosen kind would be one already): a great axe, and
        the off-hand club left behind (no use to a Brute)."""
        from dsloader import weaponchoice
        right, left = self.character(10, 3)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.give(18, 0x11, left)
        taken = []

        def unlink(gd, it, item, what, empty=False):
            taken.append(item)
            at = self.ITEMS + item * game.ITEM_SIZE
            self.mem[at:at + game.ITEM_SIZE] = bytes(game.ITEM_SIZE)
            return True
        with mock.patch("dsloader.ring.unlink", unlink):
            out = weaponchoice.kit_gear(self.gd)
            self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0], right))
        self.assertEqual(taken, [1])
        self.assertIn("left behind", out[-1])

    def test_brute_class_restrictions(self):
        """With class restrictions too: the long sword and club, which only the kit forbids, are
        kept for kit_gear (a great axe, the club left behind), not left behind as the classes'."""
        from dsloader import weaponchoice
        game.RULES_IN_FORCE |= game.RULE_RESTRICT
        right, left = self.character(10, 3)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.give(18, 0x11, left)

        def unlink(gd, it, item, what, empty=False):
            at = self.ITEMS + item * game.ITEM_SIZE
            self.mem[at:at + game.ITEM_SIZE] = bytes(game.ITEM_SIZE)
            return True
        with mock.patch("dsloader.ring.unlink", unlink):
            self.assertEqual(weaponchoice.class_gear(self.gd), [])
            weaponchoice.kit_gear(self.gd)
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0], right))

    def test_brute_packed_sword(self):
        """The game puts a Brute's long sword and club in the backpack (the kit forbids them in
        hand): the sword is made a great axe and put in the right hand, the club left behind."""
        from dsloader import weaponchoice
        right, left = self.character(10, 3)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, 15)
        self.give(18, 0x11, 14)

        def unlink(gd, it, item, what, empty=False):
            at = self.ITEMS + item * game.ITEM_SIZE
            self.mem[at:at + game.ITEM_SIZE] = bytes(game.ITEM_SIZE)
            return True
        with mock.patch("dsloader.ring.unlink", unlink):
            out = weaponchoice.kit_gear(self.gd)
            self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("great axe")][0], right))
        self.assertIn("left behind", out[-1])

    def test_arena_champion_shield(self):
        from dsloader import weaponchoice
        right, left = self.character(10, 1)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.give(18, 0x11, left)
        out = weaponchoice.kit_gear(self.gd)
        self.assertEqual(self.item(1), (4, left))
        self.assertIn("shield", out[0])
        self.assertEqual(weaponchoice.kit_gear(self.gd), [])

    def test_battle_mage_can_use_the_weapon_in_the_other_hand(self):
        from dsloader import weaponchoice
        right, left = self.character(11, 2, ("dagger",))
        self.give(17, 0x10, right)
        self.give(17, 0x10, left)
        lines = weaponchoice.kit_gear(self.gd)
        self.assertIn("off hand", lines[0])
        self.assertNotIn("can't use it", lines[0])

    def test_battle_mage_weapon(self):
        from dsloader import weaponchoice
        right, left = self.character(11, 2, ("axe",))
        self.give(3, 0x04, right)  # (the quarterstaff)
        weaponchoice.kit_gear(self.gd)
        self.assertEqual(self.item(0), (weaponchoice.PLAIN[specialize.KINDS.index("axe")][0], right))

    def test_no_kit(self):
        from dsloader import weaponchoice
        right, left = self.character(17, 0)
        self.give(weaponchoice.START_TYPE, weaponchoice.START_NAME, right)
        self.assertEqual(weaponchoice.kit_gear(self.gd), [])
        self.assertEqual(self.item(0), (weaponchoice.START_TYPE, right))

class ConjuredTests(unittest.TestCase):
    def test_conjured_count_for_specialization_only(self):
        """Shillelagh a club, the Flame Blade a long sword, Spiritual Hammer a mace for weapon
        specialization; no kind for restrictions (kind_of), as the game has them."""
        for t, kind in ((28, "club"), (29, "long sword"), (30, "mace")):
            self.assertEqual(specialize.spec_kind_of(t), specialize.KINDS.index(kind))
            self.assertIsNone(specialize.kind_of(t))
        self.assertEqual(specialize.spec_kind_of(45), specialize.kind_of(45))



class NextDieTests(unittest.TestCase):
    def test_next_die(self):
        """Grand mastery's next greater die (Player's Option: Combat & Tactics), as DSCLOG's NEXT_DIE."""
        from dsloader import specialize as sp
        self.assertEqual([sp.next_die(d) for d in (2, 3, 4, 6, 8, 10, 12, 20)], [3, 4, 6, 8, 10, 12, 20, 20])



class GrandMasteryTableTests(unittest.TestCase):
    def test_kits_table(self):
        """WEAPON-SPECS.md's grand mastery table: a row for each weapon spec, in specialize.KINDS' order; its
        large dice sizes.LARGE_DICE's (the small ones where it has none), and both grand mastery
        columns those a die larger (specialize.next_die); the staff sling's the stinkpot's 1d3."""
        import re
        from dsloader import sizes, specialize as sp
        with open(os.path.join(os.path.dirname(__file__), "..", "WEAPON-SPECS.md"), encoding="utf-8") as f:
            text = f.read()
        block = text[text.index("## Grand mastery's damage"):text.index("## Choosing at creation")]
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in block.splitlines()
                if line.startswith("| ") and not line.startswith("| Weapon spec")]
        self.assertEqual([r[0] for r in rows], list(sp.KINDS))

        def dice(t):
            c, s, b = re.fullmatch(r"(\d+)d(\d+)([+-]\d+)?", t).groups()
            return int(c), int(s), int(b or 0)
        for kind, (name, small, large, grand, grand_large) in enumerate(rows):
            c, s, b = dice(small)
            want = sizes.LARGE_DICE[kind]
            lc, ls, lb = (want[0], want[1], b + want[2]) if want else (c, s, b)
            self.assertEqual(dice(large), (lc, ls, lb), name)
            self.assertEqual(dice(grand), (c, sp.next_die(s), b), name)
            self.assertEqual(dice(grand_large), (lc, sp.next_die(ls), lb), name)
        # (the staff sling's row its stinkpot's, game.RULE_STINKPOTS: the 1d3 DSCLOG's STINK_SIDES makes it)
        staff = rows[sp.KINDS.index("staff sling")]
        self.assertEqual(dice(staff[1])[:2], game.STINK_DICE)
        self.assertEqual(dice(staff[3])[:2], (1, 4))


class AttacksTableTests(unittest.TestCase):
    """WEAPON-SPECS.md's attacks a round table: every cell the rules' (specialize.attacks, expert_attacks,
    missile_attacks) on the games' own rate by level, and that rate's three steps read in both programs."""
    LONG_SWORD, AXE, BOW, SLING, STAFF_SLING, CHATKCHA = 45, 22, 1, 64, 0, 48
    LEVELS = ((1, 6), (7, 12), (13, 30))  # (the table's columns: Wake of the Ravager's levels end at 30th)
    # Both games set the sheet's melee attacks a round (in halves: +2Ah, the sequel's +24h) in one routine, at
    # creation and at each level gained (Shattered Lands' 875DFh, Wake of the Ravager's 952C5h): 2, and one
    # more for a warrior's level above 0, above 6 and above 12, then the store. No step after 13th.
    OWN_START, OWN_STEPS = bytes.fromhex("c746f60200"), bytes.fromhex(
        "807efa00" "7e15" "ff46f6" "807efa06" "7e0c" "ff46f6" "807efa0c" "7e03" "ff46f6")
    OWN_AT = {"Shattered Lands": 0x875FD, "Wake of the Ravager": 0x952E3}
    OWN_STORE = {"Shattered Lands": bytes.fromhex("2688472a"), "Wake of the Ravager": bytes.fromhex("26884724")}

    @staticmethod
    def own(level):
        """The games' own melee halves for a warrior of LEVEL (a non-warrior's level 0: 2)."""
        return 2 + (level > 0) + (level > 6) + (level > 12)

    @staticmethod
    def text(halves):
        return str(halves // 2) if halves % 2 == 0 else f"{halves}/2"

    def table(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "WEAPON-SPECS.md"), encoding="utf-8") as f:
            page = f.read()
        block = page[page.index("## Attacks a round"):page.index("## Grand mastery's damage")]
        sections, rows = {}, None
        for line in block.splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not line.startswith("| ") or cells[0] == "With the weapon":
                if cells[0] == "With the weapon":
                    self.assertEqual(cells[1:], ["Level 1–6", "Level 7–12", "Level 13+"])
                continue
            if cells[0].startswith("**"):
                rows = sections.setdefault(cells[0].strip("*"), {})
                self.assertEqual(cells[1:], ["", "", ""])
            else:
                rows[cells[0]] = cells[1:]
        return sections

    CHOSEN = ("a warrior with a chosen weapon", "a warrior who has chosen")  # (the second: a missile weapon's sections)

    def row(self, rows, starts):
        found = [cells for label, cells in rows.items() if label.startswith(starts)]
        self.assertEqual(len(found), 1, starts)
        return found[0]

    def melee(self, s, weapon, level):
        skill = specialize.skill(s, weapon)
        own = self.own(specialize.warrior_level(s) and level)
        return specialize.expert_attacks(own, skill, s) if skill == specialize.EXPERT and own <= 2 \
            else specialize.attacks(own, skill)

    def cells(self, how, grand=False):
        """A row's three cells: HOW(level)'s halves at both ends of each column's levels, which must agree
        (GRAND: none before the fighter's 9th level, and the middle column from 9th)."""
        out = []
        for low, high in self.LEVELS:
            if grand and high < specialize.GRAND_MASTERY:
                out.append("—")
                continue
            low = max(low, specialize.GRAND_MASTERY) if grand else low
            self.assertEqual(how(low), how(high), (low, high))
            out.append(self.text(how(low)))
        return out

    def test_the_page(self):
        sp = specialize
        sections = self.table()
        self.assertEqual(list(sections), ["In melee", "With a bow", "With darts",
                                          "With a sling, javelin or chatkcha (not a thri-kreen's)",
                                          "With a staff sling", "With a chatkcha, by a thri-kreen"])
        kind = lambda t: sp.spec_kind_of(t)
        fighter = lambda t: (lambda lv: sheet((kind(t),), levels=(lv, 0, 0)))                     # its one kind
        gladiator = lambda t: (lambda lv: sheet((kind(t),), classes=(10, 0, 0), levels=(lv, 0, 0)))
        ranger = lambda t: (lambda lv: sheet((kind(t),), classes=(13, 0, 0), levels=(lv, 0, 0)))
        cleric = lambda lv: sheet((), classes=(1, 0, 0), levels=(lv, 0, 0))
        missiles = {"With a bow": ((self.BOW, 4, False),), "With darts": ((game.DARTS_TYPE, 4, False),),
                    "With a sling, javelin or chatkcha (not a thri-kreen's)":
                        ((self.SLING, 2, False), (self.CHATKCHA, 2, False), (game.JAVELIN_TYPE, 2, False)),
                    "With a staff sling": ((self.STAFF_SLING, 2, False),),
                    "With a chatkcha, by a thri-kreen": ((self.CHATKCHA, 2, True),)}
        from dsloader import kits

        def kreened(s, yes):  # (a thri-kreen's sheet; its own throw more: game.py's, DSCLOG's OWN_THROWS)
            if not yes:
                return s
            s = bytearray(s)
            s[game.SHEET_RACE] = game.THRI_KREEN
            return bytes(s)
        # melee: the long sword chosen, the axe not
        rows = sections["In melee"]
        self.assertEqual(self.row(rows, "anyone else"),
                         self.cells(lambda lv: self.melee(cleric(lv), self.LONG_SWORD, lv)))
        self.assertEqual(self.row(rows, "a warrior with any other weapon"),
                         self.cells(lambda lv: self.melee(fighter(self.LONG_SWORD)(lv), self.AXE, lv)))
        for who in (gladiator, ranger):  # (specialized at every level; a ranger's expertise)
            self.assertEqual(self.row(rows, self.CHOSEN),
                             self.cells(lambda lv: self.melee(who(self.LONG_SWORD)(lv), self.LONG_SWORD, lv)))
        self.assertEqual(self.melee(fighter(self.LONG_SWORD)(8), self.LONG_SWORD, 8),  # (mastery, 5th to 8th)
                         self.melee(gladiator(self.LONG_SWORD)(8), self.LONG_SWORD, 8))
        self.assertEqual(self.row(rows, "a fighter with grand mastery"), self.cells(
            lambda lv: self.melee(fighter(self.LONG_SWORD)(lv), self.LONG_SWORD, lv), grand=True))
        # the missile weapons: each of a section's at the row's rate
        for section, weapons in missiles.items():
            rows = sections[section]
            for t, own, kreen in weapons:
                shot = lambda who, lv: sp.missile_attacks(own, sp.skill(kreened(who, kreen), t), t,
                                                          kreened(who, kreen)) + kits.OWN_THROWS_MORE * kreen
                with self.subTest(section=section, weapon=t):
                    self.assertEqual(self.row(rows, "anyone else"),
                                     self.cells(lambda lv: shot(cleric(lv), lv)))
                    self.assertEqual(self.row(rows, "anyone else"),  # (a warrior who hasn't chosen it)
                                     self.cells(lambda lv: shot(fighter(self.LONG_SWORD)(lv), lv)))
                    for who in (gladiator, ranger):
                        self.assertEqual(self.row(rows, self.CHOSEN),
                                         self.cells(lambda lv: shot(who(t)(lv), lv)))
                    self.assertEqual(self.row(rows, "a fighter with grand mastery"),
                                     self.cells(lambda lv: shot(fighter(t)(lv), lv), grand=True))
        # every ranger's bow, chosen or not (the bow section's row says so)
        self.assertEqual(self.row(sections["With a bow"], self.CHOSEN), self.cells(
            lambda lv: sp.missile_attacks(4, sp.skill(ranger(self.LONG_SWORD)(lv), self.BOW), self.BOW,
                                          ranger(self.LONG_SWORD)(lv))))

    def test_the_kits_rows(self):
        """The Battle Mage's, Crusader's and Mind Warrior's rows: expertise by the kit's class's level with the
        chosen weapon, the game's rate with any other weapon; a thri-kreen Mind Warrior's chatkcha at a
        specialist's first rate at every level (the kit goes with no other class: kitpages.kit_place)."""
        sp = specialize
        sections = self.table()
        old = game.RULES_IN_FORCE
        try:
            game.RULES_IN_FORCE = game.RULE_KITS | game.RULE_SPECIALIZE
            for cls, kit in ((11, 2), (1, 3), (12, 2)):  # (Battle Mage, Crusader, Mind Warrior: test_dsclog's)
                def kitted(lv, chosen=self.LONG_SWORD, cls=cls, kit=kit):
                    s = bytearray(sheet((sp.spec_kind_of(chosen),), classes=(cls, 0, 0), levels=(lv, 0, 0)))
                    s[0x43] = kit
                    return bytes(s)
                with self.subTest(cls=cls):
                    rows = sections["In melee"]
                    self.assertEqual(sp.skill(kitted(3), self.LONG_SWORD), sp.EXPERT)
                    self.assertEqual(self.row(rows, "a Battle Mage, Crusader or Mind Warrior with the chosen"),
                                     self.cells(lambda lv: self.melee(kitted(lv), self.LONG_SWORD, lv)))
                    self.assertEqual(self.row(rows, "anyone else"),
                                     self.cells(lambda lv: self.melee(kitted(lv), self.AXE, lv)))
                    for section, t, own in (("With a bow", self.BOW, 4),
                                            ("With a sling, javelin or chatkcha (not a thri-kreen's)", self.SLING, 2)):
                        self.assertEqual(self.row(sections[section], "anyone else"), self.cells(
                            lambda lv: sp.missile_attacks(own, sp.skill(kitted(lv), t), t, kitted(lv))))

            def kreen(lv):
                s = bytearray(sheet((sp.spec_kind_of(self.CHATKCHA),), classes=(12, 0, 0), levels=(lv, 0, 0)))
                s[game.SHEET_RACE], s[0x43] = game.THRI_KREEN, 2
                return bytes(s)
            from dsloader import kitpages, kits
            two = bytearray(sheet((), classes=(12, 13, 0), levels=(1, 1, 0)))
            two[game.SHEET_RACE] = game.THRI_KREEN
            self.assertIsNone(kitpages.kit_place(bytes(two)))
            throw = lambda s: sp.missile_attacks(2, sp.skill(s, self.CHATKCHA), self.CHATKCHA, s) + kits.OWN_THROWS_MORE
            row = self.row(sections["With a chatkcha, by a thri-kreen"], "a Mind Warrior who has chosen it")
            self.assertEqual(sp.skill(kreen(3), self.CHATKCHA), sp.EXPERT)
            self.assertEqual(row, self.cells(lambda lv: throw(kreen(lv))))
        finally:
            game.RULES_IN_FORCE = old

    def test_the_games_own_steps(self):
        """Both programs' routine for the sheet's attacks byte: it starts at 2, steps at a level above 0, 6
        and 12, and stores the byte: OWN's three steps, the last at 13th. Skipped without the games' files
        (DSUN_EXE, DSUN_WOTR)."""
        exes = {"Shattered Lands": os.environ.get("DSUN_EXE") or "/tmp/playtest/inst/DSUN.EXE",
                "Wake of the Ravager": os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE")}
        self.assertEqual([self.own(lv) for lv in (0, 1, 6, 7, 12, 13, 30)], [2, 3, 3, 4, 4, 5, 5])
        for name, path in exes.items():
            if not os.path.isfile(path):
                self.skipTest(f"needs {name}'s DSUN.EXE")
            with open(path, "rb") as f:
                exe = f.read()
            at = self.OWN_AT[name]
            with self.subTest(game=name):
                self.assertEqual(exe[at:at + len(self.OWN_STEPS)], self.OWN_STEPS)
                self.assertEqual(exe[at - 0x14:at - 0x14 + len(self.OWN_START)], self.OWN_START)
                self.assertEqual(exe[at + 0x29:at + 0x29 + 4], self.OWN_STORE[name])
                # the one store of that byte from a register in the program: no other routine works it out
                self.assertEqual(exe.count(self.OWN_STORE[name]), 1)


if __name__ == "__main__":
    unittest.main()
