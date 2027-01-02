"""Decoding dice log entries into text, against a fake game memory."""

import os
import struct
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import tracker as tracker_module
from dsloader import combatlog, dance, dicelog, fighttally, game, gamepatch, gff, itemgate, monsters, resistance, names, prismatic, ravpriest, textlog, wild
from dsloader.dicelog import AcDetail, DiceLog, Entry, KIND_AC, KIND_ROLL, KIND_SAVE
from dsloader.textlog import KIND_MESSAGE, KIND_PORTRAIT, KIND_TEXT, TextBuffer
from dsloader.tracker import PartyTracker

LOAD_SEG = 0x1A2
DS = LOAD_SEG + game.DGROUP
CREATURES, SHEETS, ITEMS, ITEM_TYPES, NAMES = 0x71000, 0x70000, 0x6E000, 0x6D000, 0x72600
TSR_SEG, HDR = 0xD000, 0xD0000
STALKER = 7
FIREBALL, HOLD_PERSON = 27, 30


class FakeGuest:
    def __init__(self):
        self.mem = bytearray(0x110000)
        self.size = len(self.mem)
        self.proc = types.SimpleNamespace(pid=0)  # (no game that a Loader started)

    def read(self, addr, size):
        return bytes(self.mem[addr:addr + size])

    def write(self, addr, data):
        self.mem[addr:addr + len(data)] = data


def set_rules(test, log, rules):
    """LOG's set_rules(RULES) for TEST, the module's globals it sets (game.RULES_IN_FORCE,
    game.BELT_IN_FORCE) put back after the test, so no later test runs under its rules."""
    test.addCleanup(setattr, game, "RULES_IN_FORCE", game.RULES_IN_FORCE)
    test.addCleanup(setattr, game, "BELT_IN_FORCE", game.BELT_IN_FORCE)
    log.set_rules(rules)


def far(addr):
    return struct.pack("<HH", addr & 0xF, addr >> 4)


def make_game():
    guest = FakeGuest()
    m = guest.mem
    for offset, addr in ((game.CREATURES_PTR, CREATURES), (game.SHEETS_PTR, SHEETS),
                         (game.ITEMS_PTR, ITEMS), (game.ITEM_TYPES_PTR, ITEM_TYPES),
                         (game.ITEM_NAMES_PTR, NAMES + 3)):
        m[DS * 16 + offset:DS * 16 + offset + 4] = far(addr)
    struct.pack_into("<h", m, DS * 16 + game.DIFFICULTY, 1)
    creatures = [("Dag", 16, 24, 1), ("Daaki", 16, 20, 1), ("Jellybelly", 15, 20, 1)] + [("", 20, 12, 0)] * 4 \
        + [("Mountain Stalker", 11, 12, 2)]
    for index, (name, thac0, strength, side) in enumerate(creatures):
        rec = CREATURES + index * game.CREATURE_SIZE
        struct.pack_into("<H", m, rec + game.CREATURE_SHEET_INDEX, index)
        m[rec + game.CREATURE_THAC0] = thac0
        m[rec + game.CREATURE_SIDE] = side
        m[rec + game.CREATURE_ABILITIES] = strength
        m[rec + game.CREATURE_NAME:rec + game.CREATURE_NAME + len(name)] = name.encode()
    table = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
    for combatant, creature in ((0, 0), (1, 1), (2, 2), (0x29, STALKER)):
        struct.pack_into("<Bh", m, table + combatant * 3, 2, creature)
    # item names (GPLDATA's NAME list: 25 bytes each)
    for i, name in enumerate(["Sling", "Staff Sling"] + ["x"] * 26 + ["Long Sword"]):
        m[NAMES + i * 25 + 3:NAMES + i * 25 + 3 + len(name)] = name.encode()
    # items 5 (metal long sword +1) and 6 (wooden long sword, plain); item type 9 = 1d8
    for item, plus, item_type in ((5, 1, 9), (6, 0, 10)):
        rec = ITEMS + item * game.ITEM_SIZE
        struct.pack_into("<H", m, rec + 0x0A, item_type)
        m[rec + 0x12], m[rec + 0x14] = 28, plus
    for item_type, material in ((9, 4), (10, 0)):
        typ = ITEM_TYPES + item_type * game.ITEM_TYPE_SIZE
        m[typ + 0x08], m[typ + 0x0C], m[typ + 0x0D] = material, 8, 1
    # spells: names, and the rules the saving throw reads (Fireball doubles the d20)
    name = game.SPELL_NAMES
    for spell, text, flags in ((FIREBALL, b"FIREBALL", 0x0202), (HOLD_PERSON, b"HOLD PERSON", 0)):
        m[DS * 16 + name:DS * 16 + name + len(text)] = text
        info = LOAD_SEG * 16 + game.SPELL_INFO_OFF + (spell - 1) * game.SPELL_INFO_SIZE
        struct.pack_into("<BxxxxH", m, info, 3, name)
        rules = (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF + spell * game.SPELL_SIZE
        struct.pack_into("<H", m, rules + 0x0A, flags)
        name += len(text) + 1
    # character sheets: Dag a half-giant fighter (CON 21), the stalker worth 500 XP
    for index, race, cls, level, con, base_ac in ((0, 5, 9, 4, 21, 10), (STALKER, 0, 0, 0, 12, 10)):
        sheet = SHEETS + index * game.SHEET_SIZE
        m[sheet + game.SHEET_RACE], m[sheet + game.SHEET_ABILITIES + 2] = race, con
        m[sheet + game.SHEET_CLASSES], m[sheet + game.SHEET_LEVELS] = cls, level
        m[sheet + game.SHEET_BASE_AC] = base_ac
    struct.pack_into("<I", m, SHEETS + STALKER * game.SHEET_SIZE + game.SHEET_XP_VALUE, 500)
    m[CREATURES + STALKER * game.CREATURE_SIZE + game.CREATURE_ABILITIES + 1] = 16  # DEX
    m[DS * 16 + game.DEX_AC + 16] = 0xFE  # DEX 16: AC -2
    hp = (LOAD_SEG + game.LEVEL_HP_SEG) * 16  # fighters roll d10 up to level 9; CON 21: at least 3
    m[hp + 0x10 + 9], m[hp + 4:hp + 7], m[hp + 0x38 + 21] = 1, bytes((10, 9, 3)), 3
    # DSCLOG's header: its signature, and its ring (seq 0, slot 0, 4 entries at 0x100 in segment 0)
    m[HDR:HDR + 8] = dicelog.HDR_SIG
    struct.pack_into("<5H", m, HDR + 8, 0, 0, 4, Entry.SIZE, 0x100)
    struct.pack_into("<H", m, HDR + dicelog.TSR_SLOTS_OFF, 0x1800)  # (the spell slots' copy past the header)
    # DSCLOG's text buffer
    struct.pack_into("<HHHH", m, HDR + 126, 0, 0x800, 256, 0)
    # DSCLOG's names after the game's own, in the table it noted
    m[HDR + names.TSR_NAMES_PTR:HDR + names.TSR_NAMES_PTR + 4] = far(NAMES + 3)
    for entry, name in names.NAMES.items():
        m[NAMES + 3 + entry * 25:NAMES + 3 + entry * 25 + len(name)] = name
    log = DiceLog(guest)
    log.rand_addr = LOAD_SEG * 16 + dicelog.RAND_IP
    # (the patched game, as still_patched looks for it before every pass)
    m[log.rand_addr:log.rand_addr + 2] = dicelog.RAND_PATCHED
    m[DS * 16 + game.BORLAND_SIG_OFFSET:DS * 16 + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = game.BORLAND_SIG
    log.tsr_hdr = HDR
    log.last_seq = 0
    log.game = game.GameData(guest, DS)
    log.tracker = PartyTracker(log.game)
    log.text = TextBuffer(guest.read, HDR)
    return log


def set_effects(log, effects):
    m = log.guest.mem
    struct.pack_into("<h", m, DS * 16 + game.EFFECT_COUNT, len(effects))
    base = (LOAD_SEG + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
    for i, (owner, caster, eid, *rest) in enumerate(effects):  # (rest: the spell and the handle)
        spell, handle = (list(rest) + [0, 0])[:2]
        struct.pack_into("<hhhBB", m, base + i * 10, owner, caster, spell, eid, handle)


def set_effect_deadlines(log, events):
    queue = 0x6F100
    m = log.guest.mem
    m[DS * 16 + game.EVENT_QUEUE:DS * 16 + game.EVENT_QUEUE + 4] = far(queue)
    struct.pack_into("<h", m, DS * 16 + game.EVENT_COUNT, len(events))
    for i, (at, owner, handle) in enumerate(events):
        struct.pack_into("<iBhB", m, queue + i * game.EVENT_SIZE, at, game.EVENT_EFFECT_ENDS, owner, handle)


def words(*values):
    return struct.pack(f"<{len(values)}h", *values)


def entry(raw=0, code=b"", frame=b"", parent=b"", glob=(0, 0, 0, 0), locals_=b"", parent_code=b"",
          parent_locals=b"", kind=KIND_ROLL, bp=0xFE00, parent_bp=0xFE40, target_state=0,
          initiative=None):
    data = bytearray(Entry.SIZE)
    struct.pack_into("<8H", data, 0, 1, 0x10, 0x5000, raw & 0xFFFF, bp, DS, DS, parent_bp)
    data[16:16 + len(frame)] = frame
    data[48:48 + len(parent)] = parent
    struct.pack_into("<4H", data, 80, *glob)
    data[88:88 + len(locals_)] = locals_
    data[104:104 + len(code)] = code
    data[128:128 + len(parent_code)] = parent_code
    data[144:144 + len(parent_locals)] = parent_locals
    struct.pack_into("<H", data, 184, kind)
    struct.pack_into("<H", data, 188, target_state)
    if initiative is not None:
        struct.pack_into("<3H", data, 186, *initiative)  # combatant, fight, round
    return Entry.parse(bytes(data))


def locals_at(size, **at):
    """`size` bytes of locals ending at BP, with words at the given negative offsets (e.g. m20=9 for [bp-20h])."""
    data = bytearray(size)
    for name, value in at.items():
        struct.pack_into("<h", data, size - int(name[1:], 16), value)
    return bytes(data)


def raw_for(face, sides):
    """A rand() result that gives `face` (1-based) on a die with `sides` sides."""
    return (face - 1) * 0x8000 // sides + 1


def two_hands(m):
    """Dag's items 5 (type 9) and 6 (type 11) as melee weapons (class 1), the long sword in
    the right hand and item 6 in the left."""
    for typ in (9, 11):
        m[ITEM_TYPES + typ * game.ITEM_TYPE_SIZE + 0x0A] = 1
    m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 3
    m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 10
    struct.pack_into("<H", m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_TYPE, 11)
    # in Dag's first list (object 400): item 5, then 6
    things = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
    struct.pack_into("<Bh", m, things + 400 * 3, game.THING_ITEM, 5)
    struct.pack_into("<h", m, CREATURES + 8, 400)
    struct.pack_into("<h", m, ITEMS + 5 * game.ITEM_SIZE + game.ITEM_NEXT, 6)
    struct.pack_into("<H", m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)


class AttackTests(unittest.TestCase):
    def attack(self, d20, thac0, ac, item, item_type, after_f1, hit_bonus, attacker=0, combatant=0, mode=1, **flags):
        # attack(): [BP+6] dword, THAC0, AC, attacker, sheet, item, item type, mode 1, attacker combatant,
        # two more, backstab, from behind
        frame = words(0, 0, 0, 0, thac0, ac, attacker, 0, item, item_type, mode, combatant, 0, 0,
                      1 if flags.get("m24") else 0, 1 if flags.get("m1a") else 0)
        parent_locals = locals_at(0x28, m20=after_f1, m8=hit_bonus, **flags)
        return entry(raw_for(d20, 20), dicelog.ATTACK_SITE, frame, glob=(0x29, 0, 0, 0), parent_locals=parent_locals)

    def test_attack_with_weapon_and_breakdown(self):
        log = make_game()
        set_effects(log, [(0, 2, 7)])  # Dag is Blessed
        lines = log.describe(self.attack(18, 8, 4, 5, 9, after_f1=9, hit_bonus=1))
        self.assertEqual(lines, [
            "Dag attacks Mountain Stalker with Long Sword +1 (1d8+1): d20 = 18, needs 4+ (85%), hits AC -10, target AC 4 -> HIT",
            "    THAC0 16, +1 Blessed, +6 STR, +1 weapon = 8"])
        self.assertEqual(log.last_ac, {STALKER: 4})  # the target's AC, for the viewer

    def test_night_to_hit(self):
        """At night (the Loader's KIT_OUTDOORS bits, DSCLOG's NIGHT_HIT) a human's attack in the dark is 1 worse
        (moonlight), 3 in starlight, and an undead 1 better, named in the breakdown; by day nothing."""
        from dsloader import daynight
        log = make_game()
        m = log.guest.mem
        m[SHEETS + game.SHEET_RACE] = 1  # (Dag a human)
        shot = lambda thac0: log.describe(self.attack(18, thac0, 4, 5, 9, after_f1=10, hit_bonus=0, mode=4))[1]
        self.assertNotIn("dark", shot(10))
        log.day_night = daynight.DN_NIGHT | daynight.DN_DARK
        self.assertIn(", -1 moonlight", shot(11))
        self.assertIn(", -1 moonlight", log.describe(self.attack(18, 11, 4, 5, 9, after_f1=10, hit_bonus=0))[1])
        log.day_night |= daynight.DN_STARLIGHT
        self.assertIn(", -3 starlight", shot(13))
        m[SHEETS + game.SHEET_RACE] = game.UNDEAD
        self.assertIn(", +1 undead at night", shot(9))

    def test_night_to_hit_with_no_weapon(self):
        """An attack with no weapon (a thri-kreen's bite after its gythka) names the night's penalty too: the weapon
        type left in the frame lends it no specialization's to hit, and the kits are asked for no weapon."""
        from dsloader import daynight, specialize
        log = make_game()
        log.guest.mem[SHEETS + game.SHEET_RACE] = 8
        log.day_night = daynight.DN_NIGHT | daynight.DN_DARK | daynight.DN_STARLIGHT
        with mock.patch.object(log, "weapon_skill", return_value=specialize.MASTER), \
                mock.patch.object(log, "_kit_attack", return_value=("Ravager", 1, 1)) as kit:
            line = log.describe(self.attack(18, 12, 4, -1, 9, after_f1=10, hit_bonus=0))[1]
            self.assertEqual(line, "    THAC0 16, +6 STR, +1 Ravager, -3 starlight = 12")
            self.assertIsNone(kit.call_args.args[1])
            self.assertIn("mastery, +1 Ravager, -3 starlight", log.describe(
                self.attack(18, 9, 4, 6, 9, after_f1=10, hit_bonus=0))[1])

    def test_spiritual_hammers_level(self):
        """A Spiritual Hammer from 7th level: the 1 or 2 to hit the helpers add to its own +1 (SPELL_BLADES) named
        in the THAC0 line, both games' item types; none at 6th level, nor for another weapon."""
        from dsloader import sizes
        for kind in (sizes.HAMMER_TYPE, sizes.RAV_HAMMER_TYPE):
            for level, more in ((6, 0), (7, 1), (13, 2), (20, 2)):
                log = make_game()
                log.guest.mem[SHEETS + game.SHEET_LEVELS:SHEETS + game.SHEET_LEVELS + 3] = bytes((level, 0, 0))
                with mock.patch.object(sizes, "HAMMER_TYPE", kind):
                    line = log.describe(self.attack(18, 9 - more, 4, 5, kind, after_f1=10, hit_bonus=1))[1]
                named = f", +{more} Spiritual Hammer (level {level})" if more else ""
                self.assertEqual(line, f"    THAC0 16, +6 STR, +1 weapon{named} = {9 - more}")

    def test_material_penalty_rear_attack_and_miss(self):
        log = make_game()
        # base 16 - 2 (rear) - 6 (STR) = 8; wooden -3 -> 11
        lines = log.describe(self.attack(5, 11, 2, 6, 10, after_f1=8, hit_bonus=-3, m1a=1))
        self.assertEqual(lines, [
            "Dag attacks Mountain Stalker from behind with Wooden Long Sword (1d8): d20 = 5, needs 9+ (60%), hits AC 6, target AC 2 -> miss",
            "    THAC0 16, +2 from behind, +6 STR, -3 wooden = 11"])

    def test_unseen_shot(self):
        """A missile from behind is a hidden archer's shot (DSCLOG's MISSILE_REAR takes the game's
        from behind back for missiles): "unseen", not "from behind"."""
        log = make_game()
        lines = log.describe(self.attack(5, 11, 2, 6, 10, after_f1=8, hit_bonus=-3, m1a=1, mode=2))
        self.assertIn(" unseen with ", lines[0])
        self.assertIn("+2 unseen", lines[1])

    def test_miss_floats_over_the_target(self):
        """A miss floats "Miss" over its target (labels.py); a hit floats nothing."""
        log = make_game()
        floated = []
        log._float = lambda thing, text, colour, now: floated.append((thing, text))
        log.describe(self.attack(5, 11, 2, 6, 10, after_f1=8, hit_bonus=-3, m1a=1))
        log.describe(self.attack(18, 8, 4, 5, 9, after_f1=9, hit_bonus=1))
        self.assertEqual(floated, [(0x29, "Miss")])

    def test_a_thing_that_any_attack_breaks(self):
        from unittest import mock
        from dsloader import combatlog
        log = make_game()
        with mock.patch.object(log.game, "breaks_at_once", return_value="the Elder Brain's tank"), \
                mock.patch.object(log.game, "combatant_name", return_value="?"):
            line = log.describe(self.attack(5, 11, 2, 6, 10, after_f1=8, hit_bonus=-3))[0]
        self.assertTrue(line.endswith("-> HIT (it breaks)"), line)
        self.assertTrue(combatlog.shorten(line, combatlog.SHORT).endswith(" hits the Elder Brain's tank (it breaks)"))

    def test_a_miss_told_with_a_doubled_blow_floats(self):
        """The line on the check it brings comes after the attack's two: the miss floats all the same."""
        log, floated = make_game(), []
        log._float = lambda thing, text, colour, now: floated.append((thing, text))
        attack = log._attack
        log._attack = lambda e: attack(e) + ["Dag's Identify Weakness"]
        log.describe(self.attack(5, 11, 2, 6, 10, after_f1=8, hit_bonus=-3, m1a=1))
        self.assertEqual(floated, [(0x29, "Miss")])

    def test_backstab_is_named(self):
        log = make_game()
        lines = log.describe(self.attack(12, 11, 4, 6, 10, after_f1=8, hit_bonus=-3, m1a=1, m24=1))
        self.assertTrue(lines[0].startswith("Dag attacks Mountain Stalker BACKSTAB with Wooden Long Sword"))
        self.assertEqual(lines[1], "    THAC0 16, +2 from behind, +2 backstab, +4 STR, -3 wooden = 11")

    def test_girdle_of_urnst(self):
        """A sword's attack on a target wearing the Golden Girdle of Urnst: its 3 in the THAC0 line
        (DSCLOG's ITEM_REAR), not a club's."""
        from dsloader import specialize
        log = make_game()
        log.game.wears_type = lambda creature, item_type, slot: item_type == game.URNST_GIRDLE_TYPE
        sword = next(t for t, k in specialize.KIND_OF_TYPE.items() if k == specialize.KINDS.index("long sword"))
        club = next(t for t, k in specialize.KIND_OF_TYPE.items() if k == specialize.KINDS.index("club"))
        lines = log.describe(self.attack(18, 12, 4, 5, sword, after_f1=13, hit_bonus=1))
        self.assertEqual(lines[1], "    THAC0 16, -3 target's Girdle of Urnst, +6 STR, +1 weapon = 12")
        lines = log.describe(self.attack(18, 9, 4, 5, club, after_f1=10, hit_bonus=1))
        self.assertNotIn("Urnst", lines[1])

    def test_two_weapons_always_on(self):
        """The two-weapons rule has no switch (2.18): on whatever the settings, an old False too."""
        self.assertNotIn("two_weapons", dict(game.RULE_SETTINGS))
        for settings in ({}, {"two_weapons": False}, {key: False for key, _ in game.RULE_SETTINGS}):
            self.assertTrue(game.rules_from_settings(settings) & game.RULE_TWO_WEAPONS)

    def test_two_weapons_adnd(self):
        """With the Loader's rule: -2 main hand, -4 off hand, the DEX reaction adjustment
        (the game's initiative table) added, never above 0."""
        log = make_game()
        set_rules(self, log, game.RULE_TWO_WEAPONS)
        m = log.guest.mem
        dex = CREATURES + game.CREATURE_ABILITIES + 1
        m[dex], m[DS * 16 + game.DEX_INITIATIVE + 17] = 17, 2
        two_hands(m)
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 3  # the right hand: no penalty at DEX 17
        lines = log.describe(self.attack(18, 9, 4, 5, 9, after_f1=10, hit_bonus=1, m16=2))
        self.assertEqual(lines[1], "    THAC0 16, +6 STR, +1 weapon = 9")
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 10  # the left hand: -4 + 2
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 3
        lines = log.describe(self.attack(18, 11, 4, 5, 9, after_f1=10, hit_bonus=-1, m16=2))
        self.assertEqual(lines[1], "    THAC0 16, +6 STR, +1 weapon, -2 two weapons, off hand at DEX 17 = 11")
        m[dex], m[DS * 16 + game.DEX_INITIATIVE + 4] = 4, 0xFE  # DEX 4: -2 makes it worse
        lines = log.describe(self.attack(18, 15, 4, 5, 9, after_f1=10, hit_bonus=-5, m16=2))
        self.assertEqual(lines[1], "    THAC0 16, +6 STR, +1 weapon, -6 two weapons, off hand at DEX 4 = 15")
        # a shield in the other hand: no penalty (whatever the game's count said)
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 3
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 10
        m[ITEM_TYPES + 11 * game.ITEM_TYPE_SIZE + 0x0A] = 0
        lines = log.describe(self.attack(18, 9, 4, 5, 9, after_f1=10, hit_bonus=1, m16=2))
        self.assertEqual(lines[1], "    THAC0 16, +6 STR, +1 weapon = 9")

    def test_two_weapons_ranger_light_armour(self):
        """With the rule a ranger has no penalty only in light armour (DSCLOG's RG_TWO): a metal
        chest piece (item 7, type 12) brings AD&D's; leather takes it away again."""
        log = make_game()
        set_rules(self, log, game.RULE_TWO_WEAPONS)
        m = log.guest.mem
        dex = CREATURES + game.CREATURE_ABILITIES + 1
        m[dex], m[DS * 16 + game.DEX_INITIATIVE + 17] = 17, 2
        two_hands(m)
        struct.pack_into("<H", m, SHEETS + game.SHEET_FLAGS, game.SHEET_FLAG_RANGER)
        struct.pack_into("<h", m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_NEXT, 7)
        struct.pack_into("<H", m, ITEMS + 7 * game.ITEM_SIZE + game.ITEM_TYPE, 12)
        struct.pack_into("<H", m, ITEMS + 7 * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)
        m[ITEMS + 7 * game.ITEM_SIZE + game.ITEM_SLOT] = game.EQUIP_SLOTS.index("chest")
        typ = ITEM_TYPES + 12 * game.ITEM_TYPE_SIZE
        m[typ + 0x0F], m[typ], m[typ + 9] = 0x80, 0, game.EQUIP_SLOTS.index("chest")
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 10  # the left hand
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 3
        for material, thac0, bonus, want in (
                (4, 11, -1, "    THAC0 16, +6 STR, +1 weapon, -2 two weapons, off hand at DEX 17 = 11"),
                (5, 9, 1, "    THAC0 16, +6 STR, +1 weapon = 9"),
                (0x40, 9, 1, "    THAC0 16, +6 STR, +1 weapon = 9")):
            with self.subTest(material=material):
                m[typ + 8] = material
                lines = log.describe(self.attack(18, thac0, 4, 5, 9, after_f1=10, hit_bonus=bonus, m16=2))
                self.assertEqual(lines[1], want)
        # a Justifier (the ranger's second kit, kits on) in metal: none still
        m[typ + 8] = 4
        set_rules(self, log, game.RULE_TWO_WEAPONS | game.RULE_KITS)
        m[SHEETS + game.SHEET_CLASSES], m[SHEETS + 0x43] = 13, 2
        lines = log.describe(self.attack(18, 9, 4, 5, 9, after_f1=10, hit_bonus=1, m16=2))
        self.assertEqual(lines[1], "    THAC0 16, +6 STR, +1 weapon = 9")
        self.assertEqual(log.game.two_weapons(0, 10), ("two weapons, off hand (Justifier)", 0))

    def test_a_brutes_two_weapons(self):
        """A half-giant Brute's two greatweapons: AD&D's penalty and 3 more, its +2 to hit and damage gone; with
        the second put in the backpack the +2 is back and the penalty gone."""
        log = make_game()
        set_rules(self, log, game.RULE_TWO_WEAPONS | game.RULE_KITS)
        m = log.guest.mem
        two_hands(m)
        m[CREATURES + game.CREATURE_ABILITIES + 1] = 10
        m[SHEETS + game.SHEET_RACE], m[SHEETS + game.SHEET_CLASSES], m[SHEETS + 0x43] = game.RACE_HALF_GIANT, 10, 3
        g = log.game
        item_type = struct.unpack_from("<H", m, ITEMS + 5 * game.ITEM_SIZE + game.ITEM_TYPE)[0]
        m[ITEM_TYPES + item_type * game.ITEM_TYPE_SIZE + 0x0F] |= 0x40
        self.assertEqual(g.two_weapons(0, 3), ("two weapons, main hand, Brute at DEX 10", -5))
        self.assertEqual(g.two_weapons(0, 10), ("two weapons, off hand, Brute at DEX 10", -7))
        self.assertEqual(log._kit_attack(0, item_type, 1)[1:], (0, 0))
        parts = [part for hit in g.weapon_hits(0) for part in hit.parts if "Brute" in part[0]]
        self.assertEqual([n for _, n in parts], [-5])  # (the right hand's alone: the left one here has no dice)
        off = next(i for i in (5, 6) if m[ITEMS + i * game.ITEM_SIZE + game.ITEM_SLOT] == 10)
        m[ITEMS + off * game.ITEM_SIZE + game.ITEM_SLOT] = 14
        self.assertEqual(log._kit_attack(0, item_type, 1)[1:], (2, 2))

    def test_monster_natural_attack(self):
        log = make_game()
        lines = log.describe(self.attack(20, 11, 1, -1, -1, after_f1=11, hit_bonus=0, attacker=STALKER,
                                         combatant=0x29))
        self.assertEqual(lines[0], "Mountain Stalker attacks Mountain Stalker: d20 = 20 (natural 20), needs 10+ (55%), "
                                   "hits AC -9, target AC 1 -> HIT")
        self.assertEqual(lines[1], "    THAC0 11 = 11")

    def test_thri_kreen_claw_and_bite(self):
        """A party thri-kreen with nothing in hand attacks with a claw (the natural attacks' set 0,
        the melee routine's [BP-22h]) or its bite (set 2), their dice from its sheet; the bite's +1
        is named on its damage line. Another creature's natural attack is named as before."""
        log = make_game()
        m = log.guest.mem
        sheet = SHEETS
        m[sheet + game.SHEET_RACE] = 8  # Dag a thri-kreen: claws 1d4 (set 0), bite 1d4+1 (set 2)
        m[sheet + game.SHEET_NATURAL_COUNT], m[sheet + game.SHEET_NATURAL_SIDES] = 1, 4
        m[sheet + game.SHEET_NATURAL_COUNT + 2], m[sheet + game.SHEET_NATURAL_SIDES + 2] = 1, 4
        m[sheet + game.SHEET_NATURAL_BONUS + 2] = 1
        claw = log.describe(self.attack(18, 8, 4, -1, -1, after_f1=8, hit_bonus=0, m22=0))
        self.assertEqual(claw[0], "Dag attacks Mountain Stalker with a claw (1d4): d20 = 18, needs 4+ (85%), "
                                  "hits AC -10, target AC 4 -> HIT")
        bite = log.describe(self.attack(18, 8, 4, -1, -1, after_f1=8, hit_bonus=0, m22=2))
        self.assertTrue(bite[0].startswith("Dag attacks Mountain Stalker with its bite (1d4+1): d20 = 18"))
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, -1, -1, 1)  # (unarmed: item -1)
        die = entry(raw_for(2, 4), dicelog.DICE_SITE, words(0, 0, 1, 4, 1), parent, (0x29, 0, 0, 0),
                    parent_code=dicelog.WEAPON_DAMAGE_RETURN)
        self.assertEqual(log.describe(die), ["  Dag hits Mountain Stalker for 15: 1d4 = [2] +1 bite +12 STR 24"])
        log.game.rules |= game.RULE_NEW_SPELLS  # Erdlu Claw on Dag: its claws +1 to hit, not its bite
        set_effects(log, [(0, 2, game.CLAW_EFFECT)])
        claw = log.describe(self.attack(18, 7, 4, -1, -1, after_f1=8, hit_bonus=1, m22=0))
        self.assertIn("+1 Erdlu Claw", claw[1])
        self.assertIn("with a claw (1d6+1)", claw[0])  # (the talons' dice)
        bite = log.describe(self.attack(18, 8, 4, -1, -1, after_f1=8, hit_bonus=0, m22=2))
        self.assertNotIn("Erdlu Claw", bite[1])
        self.assertIn("with its bite (1d4+1)", bite[0])
        set_effects(log, [(0, 2, game.CLAW_EFFECT), (0, 0, game.AFFINITY_EFFECT)])  # (Animal Affinity too)
        claw = log.describe(self.attack(18, 7, 4, -1, -1, after_f1=8, hit_bonus=1, m22=0))
        self.assertIn("with a claw (1d10+1)", claw[0])
        set_effects(log, [(0, 0, game.BODY_WEAPONRY_EFFECT)])  # (Body Weaponry: 2d4)
        claw = log.describe(self.attack(18, 8, 4, -1, -1, after_f1=8, hit_bonus=0, m22=0))
        self.assertIn("with a claw (2d4)", claw[0])
        # (on a large target its claw is a broadsword's 1d6+1; a later attack that is a d6 of its own isn't: a wyvern's sting)
        for place, says in ((0, True), (2, False)):
            log.describe(self.attack(18, 8, 4, -1, -1, after_f1=8, hit_bonus=0, m22=place))
            die = entry(raw_for(3, 6), dicelog.DICE_SITE, words(0, 0, 1, 6, 1), parent, (0x29, 0, 0, 0),
                        parent_code=dicelog.WEAPON_DAMAGE_RETURN)
            self.assertEqual("Body Weaponry on a large target" in log.describe(die)[0], says)
        set_effects(log, [])
        m[sheet + game.SHEET_RACE] = 5  # (a half-giant's fists: no name)
        fist = log.describe(self.attack(18, 8, 4, -1, -1, after_f1=8, hit_bonus=0, m22=0))
        self.assertTrue(fist[0].startswith("Dag attacks Mountain Stalker: d20 = 18"))

    def test_weapon_damage(self):
        log = make_game()
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, 0, 0, 1)  # the attack's frame: ... [BP+0Eh] attacker, [BP+16h] mode
        dice = [entry(raw_for(face, 8), dicelog.DICE_SITE, words(0, 0, 2, 8, 1), parent, (0x29, 0, 0, 0),
                      parent_code=dicelog.WEAPON_DAMAGE_RETURN) for face in (2, 5)]
        self.assertEqual(log.describe(dice[0]), [])  # waits for the second die
        self.assertEqual(log.describe(dice[1]),
                         ["  Dag hits Mountain Stalker for 20: 2d8 = [2 + 5] +1 weapon +12 STR 24"])

    def test_weapon_damage_weak_material(self):
        """A non-magical bone weapon does 1 less (game.MATERIAL_DAMAGE): its damage line names it,
        not as the weapon's own; with a plus, none."""
        log = make_game()
        m = log.guest.mem
        typ = ITEM_TYPES + 7 * game.ITEM_TYPE_SIZE
        m[typ + 8], m[typ + 0x0C], m[typ + 0x0D] = 1, 8, 1  # (bone, 1d8)
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_PLUS] = 0
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, 5, 7, 1)  # (item 5 of type 7 at [BP+12h], [BP+14h])
        die = lambda bonus: entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, bonus), parent,
                                  (0x29, 0, 0, 0), parent_code=dicelog.WEAPON_DAMAGE_RETURN)
        self.assertEqual(log.describe(die(-1)), ["  Dag hits Mountain Stalker for 16: 1d8 = [5] -1 bone +12 STR 24"])
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_PLUS] = 1
        self.assertEqual(log.describe(die(1)), ["  Dag hits Mountain Stalker for 18: 1d8 = [5] +1 weapon +12 STR 24"])

    # The shared sheet must stay unchanged.
    def test_tanelyv_shares_a_shadow_sheet(self):
        log = make_game()
        m = log.guest.mem
        rec = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<H", m, rec + game.CREATURE_SHEET_INDEX, STALKER)
        sheet = SHEETS + STALKER * game.SHEET_SIZE
        m[sheet + monsters.SHEET_ALIGNMENT] = 9
        tables = monsters.MonsterTables(log.guest.read, LOAD_SEG)
        for name, expected in ((b"Tanelyv", "lawful good"), (b"Shadow", "chaotic evil")):
            at = rec + game.CREATURE_NAME
            m[at:at+16] = name.ljust(16, b"\0")
            full = monsters.monster_lines(log.game, tables, STALKER, 4, 0)[1]
            self.assertIn(expected, full[0])
            self.assertEqual(m[sheet + monsters.SHEET_ALIGNMENT], 9)

    def test_look_box_describes_the_monster(self):
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<hH", m, stalker, 38, STALKER)  # 38 HP now
        struct.pack_into("<H", m, stalker + monsters.CREATURE_KIND, 3)
        sheet = SHEETS + STALKER * game.SHEET_SIZE
        struct.pack_into("<h", m, sheet + game.SHEET_MAX_HP, 60)
        m[sheet + game.SHEET_MAGIC_RESISTANCE] = 30
        m[sheet + monsters.SHEET_ALIGNMENT] = 9  # chaotic evil
        kinds = (LOAD_SEG + monsters.MONSTER_KINDS_SEG) * 16  # kind 3: resistance class 11
        m[kinds + monsters.KIND_CLASS_OFF + 3] = 11
        struct.pack_into("<2H", m, kinds + monsters.CLASS_MASKS_OFF + 11 * monsters.CLASS_SIZE, 0x38, 0xB200)
        m[kinds + monsters.CLASS_PERCENTS_OFF + 11 * monsters.CLASS_SIZE + 1] = 100
        log.last_ac[STALKER], log._ac_whose[STALKER] = 4, "Mountain Stalker"
        struct.pack_into("<H", m, HDR + dicelog.TSR_HDR_OFF, 0)
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_OFF, 0x300, 0x500)
        tail = (HDR + 0x2000) // 16  # (LOOK_FULL is the tail's: at the header's +1834's segment)
        struct.pack_into("<H", m, HDR + dicelog.TSR_TAIL_SEG, tail)
        full = tail * 16 + 0x500
        log.set_monster_info(True)
        self.assertEqual(struct.unpack_from("<H", m, HDR + dicelog.TSR_LOOK_ON)[0], 1)
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_SEQ, 1, 0)
        struct.pack_into("<H", m, HDR + dicelog.TSR_LOOK_WHO, 0x29)
        lines = log._answer_look()
        self.assertEqual(struct.unpack_from("<H", m, HDR + dicelog.TSR_LOOK_REPLY)[0], 1)
        self.assertEqual(bytes(m[HDR + 0x300:HDR + 0x340]).split(b"\0")[0],
                         b"\x01MR 30|HP 38/60 AC 4|THAC0 11 AL CE|NEEDS +1 WEAPON")
        whole = bytes(m[full:full + 0x100]).split(b"\0")[0].decode()
        self.assertIn("magic resistance 30 pct", whole)
        self.assertIn("Only +1 or better weapons hurt it.", whole)
        self.assertEqual(lines[0], "Look: Mountain Stalker: HP 38/60, AC 4, THAC0 11, magic resistance 30%, "
                                   "chaotic evil.")
        self.assertEqual(log._answer_look(), [])  # asked once
        # nothing special about it: the box's lines, but no window
        m[kinds + monsters.KIND_CLASS_OFF + 3] = 0
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_SEQ, 5, 4)
        struct.pack_into("<H", m, HDR + dicelog.TSR_LOOK_WHO, 0x29)
        log._look_seq = 4
        self.assertEqual(len(log._answer_look()), 1)
        self.assertEqual(bytes(m[HDR + 0x300:HDR + 0x340]).split(b"\0")[0], b"\x01MR 30|HP 38/60 AC 4|THAC0 11 AL CE")
        self.assertEqual(m[full], 0)
        # no magic resistance: nothing beside LEVEL
        m[sheet + game.SHEET_MAGIC_RESISTANCE] = 0
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_SEQ, 6, 5)
        log._look_seq = 5
        self.assertEqual(log._answer_look(), ["Look: Mountain Stalker: HP 38/60, AC 4, THAC0 11, chaotic evil."])
        self.assertEqual(bytes(m[HDR + 0x300:HDR + 0x340]).split(b"\0")[0], b"HP 38/60 AC 4|THAC0 11 AL CE")
        m[sheet + monsters.SHEET_ALIGNMENT] = 0  # (none set: nothing said)
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_SEQ, 7, 6)
        log._look_seq = 6
        log._answer_look()
        self.assertEqual(bytes(m[HDR + 0x300:HDR + 0x340]).split(b"\0")[0], b"HP 38/60 AC 4|THAC0 11")
        # an AC worked out for another creature in the record (an earlier fight's): counted as
        # the game counts it, the sheet's 10 and DEX 16's -2 (it wears nothing)
        log._ac_whose[STALKER] = "Defiler"
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_SEQ, 8, 7)
        log._look_seq = 7
        self.assertEqual(log._answer_look()[0][:40], "Look: Mountain Stalker: HP 38/60, AC 8, ")
        # a party member: nothing to add (the game shows the View Character screen)
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_SEQ, 2, 1)
        struct.pack_into("<H", m, HDR + dicelog.TSR_LOOK_WHO, 0)
        self.assertEqual(log._answer_look(), [])
        self.assertEqual(struct.unpack_from("<H", m, HDR + dicelog.TSR_LOOK_REPLY)[0], 2)
        self.assertEqual(m[HDR + 0x300], 0)


class SlotsForTheGameTests(unittest.TestCase):
    def test_slot_lines(self):
        """For each kind of spells a heading, then each spell level's slots, each line keyed by
        the list and level (DSCLOG shows the ones the USE screen is on, and puts the casts left before the /)."""
        log = make_game()
        key = lambda lst, level: chr(dicelog.SLOT_KEY | lst << 4 | level)
        log.game.spell_slots = lambda member: {
            0: [("Wizard", [(1, 2, 2), (2, 1, 1)]), ("Priest", [(1, 5, 8), (6, 2, 1)])]}.get(member, [])
        self.assertEqual(log.slots_lines(0).split("|"),
                         [key(1, 0) + "SPELLS LEFT", key(1, 1) + "WIZ /2", key(1, 2) + "WIZ /1",
                          key(2, 0) + "SPELLS LEFT", key(2, 1) + "PRI /8", key(2, 6) + "PRI /1"])
        self.assertEqual(log.slots_lines(1), "")
        # a multiclass preserver in armour: no wizard spells, its priest spells as ever
        log.game.no_spells = lambda member: True
        lines = log.slots_lines(0).split("|")
        self.assertEqual((lines[0], lines[3]), (key(1, 0) + "NO SPELLS IN ARMOR", key(2, 0) + "SPELLS LEFT"))
        # the longest a member can have (a cleric/preserver: six priest levels, five wizard) fits
        log.game.no_spells = lambda member: False
        log.game.spell_slots = lambda member: [("Wizard", [(n, 9, 9) for n in range(1, 6)]),
                                               ("Priest", [(n, 9, 9) for n in range(1, 7)])]
        self.assertLess(len(log.slots_lines(0)), dicelog.SLOTS_SIZE)


class BackstabTests(unittest.TestCase):
    def test_enlarge_before_the_backstab(self):
        log = make_game()
        sheet = SHEETS + 0 * game.SHEET_SIZE
        log.guest.mem[sheet + game.SHEET_CLASSES + 1], log.guest.mem[sheet + game.SHEET_LEVELS + 1] = 17, 6
        # Dag (combatant 0, [BP+18h]) under two Enlarges, cast at levels 3 and 1 (one on someone else)
        log.game.effect_spells = lambda: [(game.Effect(0, 5, game.ENLARGE_EFFECT), 30),
                                          (game.Effect(0, 6, game.ENLARGE_EFFECT), 30),
                                          (game.Effect(7, 5, game.ENLARGE_EFFECT), 30),
                                          (game.Effect(0, 5, game.MIRROR_EFFECT), 31)]
        creature_of = log.game.combatant_creature
        log.game.combatant_creature = lambda combatant: combatant if combatant in (5, 6) else creature_of(combatant)
        log.game.effect_caster_level = lambda creature, spell: {5: 3, 6: 1}[creature]
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1)
        e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 0), parent, (0x29, 0, 0, 0),
                  parent_code=dicelog.WEAPON_DAMAGE_RETURN, parent_locals=locals_at(0x28, ma=1))
        # the levels added up (4): the dice 5 x140% = 7, rounded up; x3 backstab, then STR once
        self.assertEqual(log.describe(e), ["  Dag hits Mountain Stalker for 33: 1d8 = [5] +12 STR 24 +2 Enlarge (the "
                                           "dice 5 x140% = 7, level 4) +14 backstab (the dice 7 x3 = 21)"])

    def test_enlarge_dice_only(self):
        """RULE_ENLARGE (DSCLOG's ENL_SITE): the dice x140%, rounded up, STR added once; the
        backstab (RULE_BACKSTAB) multiplies the enlarged dice; with no backstab, the Enlarge alone."""
        def hit(stab=1):
            log = make_game()
            sheet = SHEETS + 0 * game.SHEET_SIZE
            log.guest.mem[sheet + game.SHEET_CLASSES + 1], log.guest.mem[sheet + game.SHEET_LEVELS + 1] = 17, 6
            log.game.effect_spells = lambda: [(game.Effect(0, 5, game.ENLARGE_EFFECT), 30)]
            creature_of = log.game.combatant_creature
            log.game.combatant_creature = lambda c: c if c == 5 else creature_of(c)
            log.game.effect_caster_level = lambda creature, spell: 4
            parent = words(0, 0, 0, 0, 10, 4, 0, 0, 0, 0, 1, 0, 0, 0, stab, stab)
            e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 0), parent, (0x29, 0, 0, 0),
                      parent_code=dicelog.WEAPON_DAMAGE_RETURN, parent_locals=locals_at(0x28, ma=1))
            return log.describe(e)
        # 5 x 140% = 7, + 12 STR = 19
        self.assertEqual(hit(0), ["  Dag hits Mountain Stalker for 19: 1d8 = [5] +12 STR 24 "
                                  "+2 Enlarge (the dice 5 x140% = 7, level 4)"])
        # the enlarged 7 x3 = 21, + 12 STR = 33
        self.assertEqual(hit(),
                         ["  Dag hits Mountain Stalker for 33: 1d8 = [5] +12 STR 24 +2 Enlarge (the dice 5 x140% = 7, "
                          "level 4) +14 backstab (the dice 7 x3 = 21)"])

    def backstab(self, level, made=0, rules=None, local="m14"):
        log = make_game()
        if rules is not None:
            log.game.rules = rules
        sheet = SHEETS + 0 * game.SHEET_SIZE
        log.guest.mem[sheet + game.SHEET_CLASSES + 1], log.guest.mem[sheet + game.SHEET_LEVELS + 1] = 17, level
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1)
        e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 0), parent, (0x29, 0, 0, 0),
                  parent_code=dicelog.WEAPON_DAMAGE_RETURN, parent_locals=locals_at(0x28, **{local: made}))
        return log.describe(e)

    def test_rule_off(self):
        """Without RULE_BACKSTAB (the sequel's helper with the rule off: DSCLOG2's STAB_TIMES) the game's:
        all of the damage multiplied, on the round's first two attacks."""
        off = game.RULES_ALWAYS & ~game.RULE_BACKSTAB
        self.assertEqual(self.backstab(6, rules=off), ["  Dag hits Mountain Stalker for 51: (1d8 = [5] +12 STR 24) x3 backstab"])
        self.assertEqual(self.backstab(6, made=1, rules=off),
                         ["  Dag hits Mountain Stalker for 51: (1d8 = [5] +12 STR 24) x3 backstab"])
        self.assertEqual(self.backstab(6, made=2, rules=off), ["  Dag hits Mountain Stalker for 17: 1d8 = [5] +12 STR 24"])

    def test_attacks_made_local(self):
        """The count of the round's attacks is game.ATTACKS_MADE_LOCAL (the sequel's [BP-16h], its [BP-14h]
        the roll's bonus: ravlog's layout)."""
        old = game.ATTACKS_MADE_LOCAL
        try:
            game.ATTACKS_MADE_LOCAL = -0x16
            self.assertEqual(self.backstab(6, made=1, local="m16"), ["  Dag hits Mountain Stalker for 17: 1d8 = [5] +12 STR 24"])
            self.assertEqual(self.backstab(6, made=0, local="m16"),
                             ["  Dag hits Mountain Stalker for 27: 1d8 = [5] +12 STR 24 +10 backstab (the dice 5 x3 = 15)"])
        finally:
            game.ATTACKS_MADE_LOCAL = old

    def test_the_rounds_second_attack(self):
        """Only the round's first attack ([BP-14h] 0) is multiplied, as in AD&D (RULE_BACKSTAB,
        DSCLOG's STAB_TIMES; the game's took the first two)."""
        self.assertEqual(self.backstab(6, made=1), ["  Dag hits Mountain Stalker for 17: 1d8 = [5] +12 STR 24"])
        self.assertEqual(self.backstab(6, made=2), ["  Dag hits Mountain Stalker for 17: 1d8 = [5] +12 STR 24"])

    def test_dice_only(self):
        """RULE_BACKSTAB (DSCLOG's STAB_TIMES): the dice multiplied, STR added once."""
        self.assertEqual(self.backstab(6),
                         ["  Dag hits Mountain Stalker for 27: 1d8 = [5] +12 STR 24 +10 backstab (the dice 5 x3 = 15)"])

    def test_times_by_level(self):
        """x4 at thief levels 9 to 12, x5 from 13 (the game's 595C4h, as AD&D's table)."""
        self.assertIn("+15 backstab (the dice 5 x4 = 20)", self.backstab(12)[0])
        self.assertIn("+20 backstab (the dice 5 x5 = 25)", self.backstab(13)[0])
        self.assertIn("+20 backstab (the dice 5 x5 = 25)", self.backstab(14)[0])


class PsionicBookTests(unittest.TestCase):
    """The powers by the Complete Psionics Handbook (psionicbook)."""

    def test_graft_weapon(self):
        log = make_game()
        set_effects(log, [(0, 0, game.GRAFT_EFFECT, 155), (0x29, 0, game.GRAFT_EFFECT, 155)])
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0)
        e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 0), parent, (0x29, 0, 0, 0),
                  parent_code=dicelog.WEAPON_DAMAGE_RETURN, parent_locals=locals_at(0x28, ma=1))
        self.assertEqual(log.describe(e), ["  Dag hits Mountain Stalker for 18: 1d8 = [5] +12 STR 24 +1 Graft Weapon"])

    def test_prayer_adds_to_a_blow(self):
        """The games add a Prayer's 1 to a blow's damage as it lands, or take 1 off: 18 HP went at a hit "for 17" (#1955)."""
        log = make_game()
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0)
        e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 0), parent, (0x29, 0, 0, 0),
                  parent_code=dicelog.WEAPON_DAMAGE_RETURN, parent_locals=locals_at(0x28, ma=1))
        for caster, line in ((0, "for 18: 1d8 = [5] +12 STR 24 +1 Prayer"), (0x29, "for 16: 1d8 = [5] +12 STR 24 -1 Prayer")):
            set_effects(log, [(0, caster, game.EFFECT_PRAYER)])
            self.assertEqual(log.describe(e), ["  Dag hits Mountain Stalker " + line])

    def test_two_blows_under_prayer_none_resisted(self):
        """Issue 1956: both swords' damage is rolled before the first blow's HP is seen gone. Without Prayer's 1 in the
        rolls the first blow's loss was the second's roll exactly, and the first was "none of the 15 damage"."""
        for start, dice, losses in ((31, (2, 3), (16, 15)), (25, (4, 5), (18, 7))):
            with self.subTest(start=start):
                log = make_game()
                set_effects(log, [(0, 0, game.EFFECT_PRAYER)])
                stalker = CREATURES + STALKER * game.CREATURE_SIZE
                struct.pack_into("<h", log.guest.mem, stalker, start)
                log.hp_changes(0.0)
                parent = words(0, 0, 0, 0, 10, 4, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0)
                for i, die in enumerate(dice):
                    # (+12 STR, +1 Prayer: the first roll comes to the first loss)
                    e = entry(raw_for(die + 1, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 0), parent, (0x29, 0, 0, 0),
                              parent_code=dicelog.WEAPON_DAMAGE_RETURN, parent_locals=locals_at(0x28, ma=1))
                    self.assertIn(f"for {losses[0] + i}: ", log.describe(e, now=1.0 + i / 10)[0])
                said, hp = [], start
                for i, loss in enumerate(losses):
                    hp -= loss
                    struct.pack_into("<h", log.guest.mem, stalker, hp)
                    said += log.hp_changes(1.2 + i / 10)
                self.assertEqual([line.split(" HP ")[-1] for line in said], [f"(-{loss})" for loss in losses])

    def test_inertial_barrier(self):
        """The barrier's roll of the attacker's dice, against a shot and against a spell; the spell's own roll as ever."""
        log = make_game()
        line = ["    Inertial Barrier around Dag: 1d6 = [4] = 4 off the damage"]
        shot = words(0, 0, 0, 0, 0, 0, 0, 0)
        for code in (dicelog.BARRIER_SHOT_RETURN, *dicelog.BARRIER_SHOT_STUBS):
            self.assertEqual(log.describe(entry(raw_for(4, 6), dicelog.DICE_SITE, words(0, 0, 1, 6, 0), shot,
                                                parent_code=code)), line)
        for back in dicelog.BARRIER_BACK:
            spell = words(0, 0, FIREBALL, 5, 0, 0, back)
            self.assertEqual(log.describe(entry(raw_for(4, 6), dicelog.DICE_SITE, words(0, 0, 1, 6, 0), spell,
                                                parent_code=dicelog.SPELL_DAMAGE_RETURN)), line)
        own = log.describe(entry(raw_for(4, 6), dicelog.DICE_SITE, words(0, 0, 1, 6, 0),
                                 words(0, 0, FIREBALL, 5, 0, 0, 0), parent_code=dicelog.SPELL_DAMAGE_RETURN))
        self.assertNotIn("Inertial", " ".join(own))

    def test_barrier_named(self):
        """Its effect is Protection from Normal Missiles': its spell tells which."""
        log = make_game()
        struct.pack_into("<H", log.guest.mem, DS * 16 + dicelog.quicksave.SCREEN_IS, dicelog.quicksave.ON_MAP)
        for now in (0.0, 20.0):  # (the party as it loads, then its start)
            log.effect_changes(now)
        set_effects(log, [(0, 0, game.MISSILES_EFFECT, game.BARRIER_SPELL), (1, 0, game.MISSILES_EFFECT, 29)])
        self.assertEqual(sorted(log.effect_changes(40.0)), [
            "Dag gives Prot Missile to Daaki: missile attacks miss it",
            "Inertial Barrier on Dag: " + game.BARRIER_RULE])
        set_effects(log, [(1, 0, game.MISSILES_EFFECT, 29)])
        self.assertEqual(log.effect_changes(60.0), ["Inertial Barrier ends on Dag"])

    def test_mind_bar_against_domination(self):
        for face, end in ((20, "stopped"), (75, "stopped"), (76, "not stopped"), (80, "not stopped")):
            log = make_game()
            set_effects(log, [(0x29, 0x29, game.MIND_BAR_EFFECT, 167)])
            log.game.spell_name = lambda spell: "Domination"
            e = entry(raw_for(face, 100), dicelog.DICE_SITE, words(0, 0, 1, 100), words(0, 0, 0x29, 158, 9),
                      parent_code=dicelog.RESISTANCE_ROLL_RETURN)
            line = log.describe(e)[0]
            self.assertTrue(line.startswith("Mountain Stalker's Mind Bar stops 75 in 100 against Domination: d100 = "), line)
            self.assertTrue(line.endswith("-> " + end), line)

    def test_mind_bar_with_an_amulet(self):
        """Against Domination the Amulet of Magic Resistance's 15 adds to Mind Bar's 75, as in the games."""
        for roll, end in ((90, "stopped"), (91, "not stopped")):
            log = make_game()
            set_effects(log, [(0x29, 0x29, game.MIND_BAR_EFFECT, 167)])
            log.game.spell_name = lambda spell: "Domination"
            log.game.wears_type = lambda creature, item_type, slot: item_type == game.MR_AMULET_TYPE
            self.assertEqual(log._magic_resistance(0x29, 158, roll, 9),
                             ["Mountain Stalker's Mind Bar stops 90 in 100 (+15 Amulet of Magic Resistance) against "
                              f"Domination: d100 = {roll} -> {end}"])

    def test_a_save_that_leaves_the_damage_whole(self):
        """The sequel's Spike Growth: "half damage, 3 of 7", and 7 came off (2026-12-31)."""
        from dsloader import ravager, ravlog
        log = make_game()
        log._last_damage = (FIREBALL, 7)
        log.game.spell_damage = lambda spell: types.SimpleNamespace(sides=4)
        log.game.save_keeps_damage = lambda spell: ravlog.RavGameData.save_keeps_damage(log.game, ravager.SPIKE_GROWTH)
        self.assertIn("-> saved: full damage all the same, 7", log._save_line(0, 0x29, FIREBALL, 5, 19, 19, 13))
        self.assertIn("-> failed: full damage, 7", log._save_line(0, 0x29, FIREBALL, 5, 4, 4, 13))
        self.assertFalse(ravlog.RavGameData.save_keeps_damage(log.game, FIREBALL))

    def test_energy_containment(self):
        log = make_game()
        set_effects(log, [(0x29, 0x29, game.ENERGY_EFFECT, 145)])
        log._last_damage = (FIREBALL, 30)
        log.game.spell_damage = lambda spell: types.SimpleNamespace(sides=6)
        self.assertIn("needs 14 (70% to save) -> saved: no damage (not 30)", log._save_line(0x29, 0, FIREBALL, 5, 10, 20, 14))
        self.assertIn("d20 = 10 +10 Energy Containment (the d20 doubled) = 20", log._save_line(0x29, 0, FIREBALL, 5, 10, 20, 14))
        self.assertIn("-> failed: half damage, 15 of 30", log._save_line(0x29, 0, FIREBALL, 5, 3, 6, 14))
        self.assertIn("-> failed: full damage", log._save_line(0, 0x29, FIREBALL, 5, 3, 3, 14))

    def test_control_body(self):
        """-6 for a creature under Control Body, none for one charmed by a spell."""
        for spell, want in ((game.CONTROL_BODY_SPELL, True), (HOLD_PERSON, False)):
            log = make_game()
            set_effects(log, [(0, 1, game.CONTROLLED_EFFECT, spell)])
            self.assertEqual(log.game.effect_from(0, game.CONTROLLED_EFFECT, game.CONTROL_BODY_SPELL), want)
            self.assertFalse(log.game.effect_from(1, game.CONTROLLED_EFFECT, game.CONTROL_BODY_SPELL))


class HelplessTests(unittest.TestCase):
    """A weapon's blow on a held (Paralyzed) or Out Cold target (the effects' bitset's bit 34, or the
    creature's +1Ch 3): hit whatever the d20, for normal damage, AD&D's held target (RULE_HELD,
    DSCLOG's HELD_HIT and HELD_DAMAGE; the game's attack routine doubles it, 58B0Dh: seen
    2026-11-10, a hit for 13 took 26)."""

    @staticmethod
    def blow(stab=False, state=0):
        parent = words(0, 0, 0, 0, 10, 4, 0, 0, 5, 7, 1, 0, 0, 0, int(stab), int(stab))
        return entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 1), parent, (0x29, 0, 0, 0),
                     parent_code=dicelog.WEAPON_DAMAGE_RETURN, parent_locals=locals_at(0x28, m14=0), target_state=state)

    def hit(self, log, stab=False, now=0.0, state=0):
        if stab:
            sheet = SHEETS + 0 * game.SHEET_SIZE  # (Dag a 6th-level thief: x3)
            log.guest.mem[sheet + game.SHEET_CLASSES + 1], log.guest.mem[sheet + game.SHEET_LEVELS + 1] = 17, 6
        return log.describe(self.blow(stab, state), now=now)

    def test_power_loss_read_before_the_next_attack(self):
        """A power's loss in the pass's records, read before the next attack's roll in the same pass,
        is still the power's: once the rampager's acid read "Defiler now 15/45 HP (-20)", its second
        claw read first (the attack shuts the spell's window for what comes after it)."""
        log = make_game()
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", log.guest.mem, stalker, 100)
        log.hp_changes(0.5)
        acid = game.SpellDamage(0, 0, 20, 7, 0, 0)
        with mock.patch.object(log.game, "spell_damage", lambda spell: acid):
            log._spell_cast(game.ACID, 1.0)  # (the acid's save)
            struct.pack_into("<h", log.guest.mem, stalker, 80)  # (its 20 in)
            log._snapshot = log._records_now()  # (the pass's records, before its entries)
            miss = AttackTests.attack(None, 2, 20, 0, 0, 0, 0, 0)  # (the next claw's attack roll: a miss)
            log.describe(miss, now=1.1)
            self.assertEqual(log._spell_until, 0.0)  # (shut for what comes after it)
            self.assertEqual(log.hp_changes(1.2), ["  Mountain Stalker takes 20 from Acid, now 80 HP"])
            struct.pack_into("<h", log.guest.mem, stalker, 70)  # (a later loss: the window is shut)
            self.assertEqual(log.hp_changes(1.3)[0][:27], "  Mountain Stalker now 70 H")

    def test_as_it_was_at_the_roll(self):
        """DSCLOG writes the target's state into the entry as the dice are rolled (+188, HELPLESS_OF):
        that is what counts, not the game's state when the entry is read (a blow that killed an Out Cold
        target, a Hold ended, or one begun since: the audit). An entry without it (an older DSCLOG):
        the game's state now."""
        mark = dicelog.Entry.HELD_MARK
        log = make_game()  # (nothing on the target now)
        self.assertEqual(log._helpless(self.blow(state=mark | 1)), "Paralyzed")
        self.assertEqual(log._helpless(self.blow(state=mark | 2)), "Out Cold")
        set_effects(log, [(0x29, 2, game.PARALYZED_EFFECT)])  # (held only after the roll)
        self.assertIsNone(log._helpless(self.blow(state=mark)))
        self.assertEqual(log._helpless(self.blow(state=0)), "Paralyzed")  # (no word from DSCLOG: as now)

    def test_out_cold(self):
        log = make_game()
        log.guest.mem[CREATURES + STALKER * game.CREATURE_SIZE + game.CREATURE_STATUS] = game.OUT_COLD
        self.assertEqual(log.game.helpless(0x29), "Out Cold")
        self.assertEqual(self.hit(log), ["  Dag hits Mountain Stalker for 18: 1d8 = [5] +1 weapon +12 STR 24"])

    def test_after_the_backstab_before_biofeedback(self):
        """A held target's backstab: the dice multiplied, no x2; Biofeedback's 2 comes off after
        (79C83h, on what 79BF9h took)."""
        log = make_game()
        set_effects(log, [(0x29, 2, game.PARALYZED_EFFECT), (0x29, 0x29, game.BIOFEEDBACK_EFFECT)])
        self.assertEqual(self.hit(log, stab=True),
                         ["  Dag hits Mountain Stalker for 26: 1d8 = [5] +1 weapon +12 STR 24 +10 backstab "
                          "(the dice 5 x3 = 15) -2 Biofeedback"])

    def test_a_fall_before_its_roll_is_read(self):
        """A hit's damage applied between a pass's reading of the ring and of HP: the pass's records
        are read before the ring (_records_now, as _lines does), so the fall is seen with its roll in
        the next pass, not unattributed now and "takes none of the 9 damage" later (the audit)."""
        log = make_game()
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", log.guest.mem, stalker, 30)
        log.hp_changes(0.5)
        log._snapshot = log._records_now()  # (pass k: the records read, then the ring: nothing yet)
        struct.pack_into("<h", log.guest.mem, stalker, 21)  # (the game rolls 9 and takes it)
        self.assertEqual(log.hp_changes(1.0), [])  # (not seen yet: its roll is read next pass)
        log._snapshot = log._records_now()  # (pass k+1: the records, then the roll read)
        log._hit(STALKER, 9, 1.02)
        self.assertEqual(log.hp_changes(1.02), ["  Mountain Stalker now 21 HP (-9)"])
        self.assertEqual(log.hp_changes(1.2 + dicelog.HIT_WAIT), [])  # (no "none of the damage")

    def test_a_kill_off_the_table(self):
        """A creature killed leaves the fight's table, often before a look saw its last fall: one seen at the
        last look, gone from the table with its record still its own (the name), is looked at once more and its
        fall said if it died (the sequel's last blows went unlogged); not if it lives, nor a record reused."""
        def gone_with(hp, name=None):
            log = make_game()
            stalker = CREATURES + STALKER * game.CREATURE_SIZE
            struct.pack_into("<h", log.guest.mem, stalker, 30)
            log.hp_changes(0.5)
            struct.pack_into("<h", log.guest.mem, stalker, hp)
            if name is not None:
                log.guest.mem[stalker + game.CREATURE_NAME:stalker + game.CREATURE_NAME + 16] = name.ljust(16, b"\0")
            table = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
            struct.pack_into("<Bh", log.guest.mem, table + 0x29 * 3, 0, -1)  # (off the table)
            first = log.hp_changes(1.0)
            return first, log.hp_changes(1.5)
        self.assertEqual(gone_with(-3), (["  Mountain Stalker now -3 HP (-33)"], []))  # (said once)
        self.assertEqual(gone_with(0), (["  Mountain Stalker now 0 HP (-30)"], []))
        self.assertEqual(gone_with(12), ([], []))  # (alive: gone for another reason)
        self.assertEqual(gone_with(-3, b"Thug"), ([], []))  # (the record another's)

    def test_the_hp_fall_matches(self):
        """A held target's damage, as it is, is what its HP is matched against: no "resisted" note."""
        log = make_game()
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", log.guest.mem, stalker, 50)
        log.hp_changes(0.5)
        set_effects(log, [(0x29, 2, game.PARALYZED_EFFECT)])
        self.hit(log, now=1.0)
        struct.pack_into("<h", log.guest.mem, stalker, 32)
        self.assertEqual(log.hp_changes(1.2), ["  Mountain Stalker now 32 HP (-18)"])

    def test_held_rule_normal_damage(self):
        """RULE_HELD (DSCLOG's HELD_DAMAGE): the damage as rolled, no x2."""
        log = make_game()
        set_effects(log, [(0x29, 2, game.PARALYZED_EFFECT)])
        self.assertEqual(self.hit(log), ["  Dag hits Mountain Stalker for 18: 1d8 = [5] +1 weapon +12 STR 24"])

    def test_held_rule_hits_automatically(self):
        """RULE_HELD (DSCLOG's HELD_HIT): a helpless target is hit whatever the d20, said under the
        attack; on a target not helpless, the d20 as ever."""
        attack = AttackTests.attack
        for effects, d20, want in (([(0x29, 2, game.PARALYZED_EFFECT)], 1, "HIT (Paralyzed)"),
                                   ([(0x29, 2, game.PARALYZED_EFFECT)], 18, "HIT"),
                                   ([], 1, "miss")):
            log = make_game()
            set_effects(log, effects)
            lines = log.describe(attack(self, d20, 8, 4, 5, 9, after_f1=9, hit_bonus=1))
            self.assertTrue(lines[0].endswith(f"target AC 4 -> {want}"), (effects, d20, lines[0]))
            held = bool(effects)
            self.assertEqual(lines[2:], ["    Paralyzed: the attack hits automatically, for normal damage (AD&D's rule for a held target)"]
                             if held else [])

    def test_poisoner_hit_as_big_as_the_poison(self):
        """A hit as big as the poison lands before its own poison (seen 2026-11-10, the rule on: falls of
        7, 10 the first poison, 10 the off hand's hit, 10 its poison): the hit's, then the poison's. (The
        poison made 18 here, DSCLOG's hit.)"""
        from dsloader import kits
        log = make_game()
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", log.guest.mem, stalker, 100)
        log.hp_changes(0.1)
        set_effects(log, [(0x29, 2, game.PARALYZED_EFFECT)])
        with mock.patch.object(log.game, "kit_ids", lambda m: [kits.POISONER] if m == 0 else []), \
                mock.patch.dict(game.POISON_DAMAGE, {kits.POISON_POWER: 18}):
            falls = []
            for now, hp in ((0.0, None), (0.05, 82), (0.45, 64), (0.9, None), (0.95, 46), (1.4, 28)):
                if hp is None:
                    log._poison_doses.clear()  # (each hit the other hand's weapon: its own dose)
                    self.hit(log, now=now)  # (for 18: 1d8 = [5] +1 weapon +12 STR 24)
                else:
                    struct.pack_into("<h", log.guest.mem, stalker, hp)
                    falls += log.hp_changes(now)
        poison = "  Mountain Stalker takes 18 from Poison (10 damage), now {} HP"
        self.assertEqual(falls, ["  Mountain Stalker now 82 HP (-18)", poison.format(64),
                                 "  Mountain Stalker now 46 HP (-18)", poison.format(28)])

    def test_poisoner_on_a_helpless_target(self):
        """A Poisoner's melee hit poisons (DSCLOG's PROBE_POISON: each hand's weapon's first hit in a
        fight); a helpless target rolls no save (79B0Ch), so the poison is named with the hit and its
        10 put down to it, though it lands after the round's next swing (seen 2026-11-10: -18, then
        -10, then the second hit). The same weapon's next hit that fight names none."""
        from dsloader import kits
        log = make_game()
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", log.guest.mem, stalker, 100)
        log.hp_changes(0.5)
        with mock.patch.object(log.game, "kit_ids", lambda m: [kits.POISONER] if m == 0 else []):
            self.assertEqual(len(self.hit(log, now=1.0)), 1)  # (not helpless: the game rolls the save)
            set_effects(log, [(0x29, 2, game.PARALYZED_EFFECT)])
            # (that hit used the weapon's dose, as DSCLOG counts it: held now, no poison named; up to
            # 2.17 the dice log counted only a helpless target's hits and named one here)
            self.assertEqual(len(self.hit(log, now=1.5)), 1)
            struct.pack_into("<h", log.guest.mem, stalker, 100)
            log.hp_changes(1.6)
            log._poison_doses.clear()  # (a new fight)
            lines = self.hit(log, now=2.0)
            self.assertEqual(lines[1], "  Mountain Stalker is poisoned by the hit: Poison (10 damage), no saving throw "
                                       "(Paralyzed)")
            hp = 100 - 18 - 18
            struct.pack_into("<h", log.guest.mem, stalker, hp)
            self.assertEqual(log.hp_changes(2.1), ["  Mountain Stalker now 64 HP (-36)"])
            log._poison_doses.clear()  # (the next swing the off hand's: its own dose)
            self.hit(log, now=2.2)  # (the next swing, logged before the first poison lands)
            struct.pack_into("<h", log.guest.mem, stalker, hp - 10)
            self.assertEqual(log.hp_changes(2.4), ["  Mountain Stalker takes 10 from Poison (10 damage), now 54 HP"])
            struct.pack_into("<h", log.guest.mem, stalker, hp - 10 - 18 - 10)  # (the hit and its poison at once)
            self.assertEqual(log.hp_changes(2.8),
                             ["  Mountain Stalker takes 10 from Poison (10 damage) and 18 from the hit, now 26 HP"])
            self.hit(log, now=3.0)
            struct.pack_into("<h", log.guest.mem, stalker, hp - 10 - 18 - 10 - 18)
            self.assertEqual(log.hp_changes(3.2), ["  Mountain Stalker now 8 HP (-18)"])  # (the poison not yet)
            struct.pack_into("<h", log.guest.mem, stalker, -6)
            self.assertEqual(log.hp_changes(9.0), ["  Mountain Stalker now -6 HP (-14)"])  # (too late: not the poison)
            self.assertEqual(len(self.hit(log, now=9.5)), 1)  # (that weapon's dose used this fight: no poison)


class ThingNameTests(unittest.TestCase):
    def test_a_target_that_is_no_creature(self):
        """The Bowyer's archery target is an item on the map: "Rick attacks ? with Wooden Bow" (2026-12-27)."""
        log = make_game()
        m, thing, item, name = log.guest.mem, 60, 7, 3
        struct.pack_into("<Bh", m, (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF + thing * 3, 1, item)
        at = game.far_pointer(log.game.guest, DS, game.ITEMS_PTR) + item * game.ITEM_SIZE
        struct.pack_into("<H", m, at + game.ITEM_NAME, name)
        text = game.far_pointer(log.game.guest, DS, game.ITEM_NAMES_PTR) + name * game.ITEM_NAME_SIZE
        m[text:text + 15] = b"Archery Target\0"
        self.assertEqual(log._name(thing), "Archery Target")
        struct.pack_into("<H", m, at + game.ITEM_NAME, 9999)  # (no name of its own)
        self.assertEqual(log.game.combatant_name(thing), "?")


class StruckTests(unittest.TestCase):
    def test_what_a_blow_meets(self):
        """A thing on the map that is no creature and no item (the arena's bone fence was "Varesh attacks ?"), one who
        fell in this fight and is gone, and nothing at all."""
        log = make_game()
        m = log.guest.mem
        struct.pack_into("<h", m, DS * 16 + game.THING_OBJECT + 0x50 * 32, 9651)
        self.assertEqual(log._struck(0x50), "something in the way")
        log.round_order = [(0x50, "Slig", 25)]
        self.assertEqual(log._struck(0x50), "Slig")
        self.assertEqual(log._struck(0x51), "?")
        self.assertEqual(log._struck(0x29), "Mountain Stalker")


class SaveTests(unittest.TestCase):
    def save_roll(self, log, natural, target=0x29, caster=0, spell=HOLD_PERSON):
        # the saving throw's frame: [BP+6] target, [BP+8] caster, [BP+0Ah] spell;
        # locals: far pointer to the target at [BP-1Eh], save value at [BP-1], save index at [BP-6]
        rec = CREATURES + STALKER * game.CREATURE_SIZE
        parent_locals = bytearray(locals_at(0x28, m1e=rec & 0xF, m1c=rec >> 4, m6=5))
        parent_locals[0x27] = 14
        return entry(raw_for(natural, 20), dicelog.DICE_SITE, words(0, 0, 1, 20),
                     words(0, 0, target, caster, spell), parent_locals=bytes(parent_locals), parent_bp=0xFD00)

    def probe(self, total, needed=14, target=0x29, caster=0, spell=HOLD_PERSON):
        return entry((needed << 8) | total, frame=words(0, 0, target, caster, spell),
                     locals_=locals_at(0x10, m6=5), kind=KIND_SAVE, bp=0xFD00)

    def magic_resistance(self, roll, target=0x29, spell=FIREBALL):
        # its caller: (target, spell, caster level); the return address is the overlay manager's
        return entry(raw_for(roll, 100), dicelog.DICE_SITE, words(0, 0, 1, 100), words(0, 0, target, spell, 9),
                     parent_code=bytes.fromhex("cd3f3310"))

    def test_spell_damage_then_save_with_probe(self):
        log = make_game()
        damage = [entry(raw_for(f, 6), dicelog.DICE_SITE, words(0, 0, 2, 6), words(0, 0, HOLD_PERSON),
                        parent_code=dicelog.SPELL_DAMAGE_RETURN) for f in (6, 4)]
        # the damage routine's arguments name the spell, so the line needn't wait for the save
        self.assertEqual(log.describe(damage[0], now=1.0) + log.describe(damage[1], now=1.0),
                         ["Hold Person damage: 2d6 = [6 + 4] = 10"])
        self.assertEqual(log.describe(self.save_roll(log, 13), now=1.1), [])
        self.assertEqual(log.describe(self.probe(15)),
                         ["Mountain Stalker's saving throw vs Hold Person from Dag (spell): d20 = 13 +2 other = 15, "
                          "needs 14 (45% to save) -> saved"])

    def test_a_result_floats_with_its_spells_name(self):
        """What came of a spell floats over its target, named: saved, resisted; nothing for a failed save."""
        def floated(entries, results=True):
            log, out = make_game(), []
            log.floating_results = results
            log._labels.font, log._labels_font_tried = mock.Mock(glyph=lambda c: (3, b"")), True
            log._float = lambda thing, text, colour, now, *more, **kind: out.append((thing, text, now))
            for e in entries:
                log.describe(e, now=1.0)
            return out
        log = make_game()
        self.assertEqual(floated([self.save_roll(log, 13), self.probe(15)]), [(0x29, "Hold Person: saved", 1.0)])
        self.assertEqual(floated([self.save_roll(log, 13), self.probe(15)], results=False), [])
        self.assertEqual(floated([self.save_roll(log, 2), self.probe(4)]), [])
        self.assertEqual(floated([self.save_roll(log, 1)]), [])

    def test_hit_points_float(self):
        """Damage on Recompiled alone, where the number outlasts the game's burst; a spell's healing in both."""
        for recomp, results, expect in ((True, True, ["7", "+5"]), (False, True, ["+5"]), (True, False, ["7"])):
            log, out = make_game(), []
            log.floating_results = results
            log._float = lambda thing, text, *more, **kind: out.append(text)
            with mock.patch.object(dicelog, "recompiled", return_value=recomp):
                log._float_hp(0x29, -7, False, 1.0)
                log._float_hp(0, 5, True, 1.0)
                log._float_hp(0, 5, False, 1.0)  # (rest, a druid's change of shape)
            self.assertEqual(out, expect)

    def test_a_last_blow_floats_whole(self):
        """The game's burst said 16 and the number after it 6, the hit points the Templar had left."""
        log = make_game()
        log._hits = {STALKER: {"hits": [9, 7]}}
        self.assertEqual(log._last_blow(STALKER, 6), 16)
        log._hits, log._last_damage = {}, (FIREBALL, 22)
        self.assertEqual((log._last_blow(STALKER, 6), log._last_blow(STALKER, 22)), (0, 22))

    def test_a_trap_s_spell_is_from_a_trap(self):
        line = make_game()._save_line(0x29, 0x3F, FIREBALL, 5, 13, 15, 14)
        self.assertTrue(line.startswith("Mountain Stalker's saving throw vs Fireball from a trap (spell): d20 = 13"), line)

    def test_one_who_just_fell_is_named(self):
        """The golem's blow killed them, and its burning's save said "?'s saving throw"."""
        log = make_game()
        log.round_order = [(0x50, "Slig", 25)]
        self.assertTrue(log._save_line(0x50, 0x3F, FIREBALL, 5, 13, 15, 14).startswith("Slig's saving throw vs "))

    def test_power_duration_named(self):
        """A monster's power the game names none of (the Red Slaad's 182): named by its effect, and
        the dice rolled before the save said to be how long it would last."""
        log = make_game()
        log.game.spell_name = lambda spell: "Paralyzing attack"
        log.game.power_effect = lambda spell: 34  # (Paralyzed)
        log.game.spell_duration = lambda spell, level, roll: (roll * 60, f"{roll} from the dice")
        log.game.spell_record = lambda spell: bytes((0, 0, 0, 0, 0x42)) + bytes(27)  # (2d4)
        for count, faces in ((2, (4, 3)), (1, (2,))):  # (the 1d4 is no time of its: issue #2065)
            for f in faces:
                log.describe(entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, count, 4), words(0, 0, 0x29, 182)),
                             now=1.0)
        self.assertEqual(log.describe(self.save_roll(log, 13, spell=182), now=1.1),
                         ["Paralyzing attack: lasts 7 rounds unless saved against (2d4 = [4 + 3] = 7)"])

    def test_save_shows_what_it_leaves(self):
        """Fireball's damage for this target, then its save: the save line says what's left."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0x20, 0x01, 0x06)  # 1d6 a caster level
        dice = [entry(raw_for(f, 6), dicelog.DICE_SITE, words(0, 0, 3, 6), words(0, 0, FIREBALL, 3),
                      parent_code=dicelog.SPELL_DAMAGE_RETURN) for f in (6, 5, 4)]
        for d in dice:
            log.describe(d, now=1.0)
        log.describe(self.save_roll(log, 14, spell=FIREBALL), now=1.1)
        self.assertEqual(log.describe(self.probe(14, needed=14, spell=FIREBALL)),
                         ["Mountain Stalker's saving throw vs Fireball from Dag (spell): d20 = 14, "
                          "needs 14 (35% to save) -> saved: half damage, 7 of 15"])

    def test_save_not_doubled_with_the_rule(self):
        """With the Loader's rule (always on) the game doesn't double the d20, and neither does the
        log; the target's DEX defensive adjustment counts instead (DEX 16: +2)."""
        log = make_game()
        set_rules(self, log, game.RULE_NO_DOUBLE)
        self.damage_formula(log, FIREBALL, 0x20, 0x01, 0x06)
        for f in (6, 5, 4):
            log.describe(entry(raw_for(f, 6), dicelog.DICE_SITE, words(0, 0, 3, 6), words(0, 0, FIREBALL, 3),
                               parent_code=dicelog.SPELL_DAMAGE_RETURN), now=1.0)
        log.describe(self.save_roll(log, 9, spell=FIREBALL), now=1.1)
        self.assertEqual(log.describe(self.probe(11, needed=14, spell=FIREBALL)),
                         ["Mountain Stalker's saving throw vs Fireball from Dag (spell): d20 = 9 +2 DEX 16 dodging = 11, "
                          "needs 14 (45% to save) -> failed: full damage, 15"])
        set_rules(self, log, 0)  # (the rule's bit clear: the mark stays, the rule always on)
        rules = (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF + FIREBALL * game.SPELL_SIZE
        self.assertTrue(log.guest.mem[rules + 1] & game.CATEGORY_DODGE)

    def damage_formula(self, log, spell, b0, b1, b2):
        rules = (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF + spell * game.SPELL_SIZE
        log.guest.mem[rules + 0x0C:rules + 0x0F] = bytes((b0, b1, b2))

    def test_damage_formula(self):
        log = make_game()
        self.damage_formula(log, FIREBALL, 0x20, 0x01, 0x06)  # 1d6 a caster level
        dice = [entry(raw_for(f, 6), dicelog.DICE_SITE, words(0, 0, 3, 6), words(0, 0, FIREBALL, 3),
                      parent_code=dicelog.SPELL_DAMAGE_RETURN) for f in (1, 2, 3)]
        lines = sum((log.describe(d) for d in dice), [])
        self.assertEqual(lines, ["Fireball damage: 3d6 = [1 + 2 + 3] = 6 (1d6 for each caster level: 3 at caster "
                                 "level 3)"])
        # 1d3 + 2 a level (Burning Hands' numbers), from a 20th level caster: counted as 10
        self.damage_formula(log, HOLD_PERSON, 0x02, 0x09, 0x03)
        e = entry(raw_for(2, 3), dicelog.DICE_SITE, words(0, 0, 1, 3), words(0, 0, HOLD_PERSON, 20),
                  parent_code=dicelog.SPELL_DAMAGE_RETURN)
        self.assertEqual(log.describe(e), ["Hold Person damage: 1d3 = [2] +20 = 22 (1d3 + 2 for each caster level: "
                                           "10 at caster level 20, which counts as 10)"])

    def test_flat_bonus_damage(self):
        """A flat bonus that comes once whatever the level (the patched Cause Serious Wounds:
        2d8+1): added, without a per-level explanation."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0x01, 0x17, 0x08)
        dice = [entry(raw_for(f, 8), dicelog.DICE_SITE, words(0, 0, 2, 8), words(0, 0, FIREBALL, 9),
                      parent_code=dicelog.SPELL_DAMAGE_RETURN) for f in (3, 5)]
        lines = sum((log.describe(d) for d in dice), [])
        self.assertEqual(lines, ["Fireball damage: 2d8 = [3 + 5] +1 = 9"])

    def test_avenger_cause_wounds(self):
        """A Wilderness Avenger's Cause Serious Wounds (it cast it last: KIND_CAST): 1 more a die,
        +2 (DSCLOG's AV_CAUSE), named; cast by another, the game's."""
        from dsloader import kits
        log = make_game()
        self.damage_formula(log, kits.CAUSE_SERIOUS, 0x01, 0x17, 0x08)
        name = log.game.spell_name(kits.CAUSE_SERIOUS)
        for kid, want in ((kits.AVENGER, f"{name} damage: 2d8 = [3 + 5] +1 +2 Wilderness Avenger = 11"),
                          (kits.HEALER, f"{name} damage: 2d8 = [3 + 5] +1 = 9")):
            with mock.patch.object(log.game, "combatant_creature", lambda c: 0 if c == 2 else None), \
                    mock.patch.object(log.game, "kit_ids", lambda m, kid=kid: [kid] if m == 0 else []):
                log.describe(entry(kits.CAUSE_SERIOUS, frame=words(0, 0, 2, 0x29, kits.CAUSE_SERIOUS), kind=dicelog.KIND_CAST))
                dice = [entry(raw_for(f, 8), dicelog.DICE_SITE, words(0, 0, 2, 8), words(0, 0, kits.CAUSE_SERIOUS, 9),
                              parent_code=dicelog.SPELL_DAMAGE_RETURN) for f in (3, 5)]
                self.assertEqual(sum((log.describe(d) for d in dice), []), [want])

    def test_prayer_on_a_spells_caster(self):
        """A Prayer on the caster is in a spell's damage, before a save halves it (a Fireball "27" took 14 saved, a
        Lightning Bolt "22" took 23): the caster's, not the target's; none known without the cast seen."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0x01, 0x17, 0x08)
        dice = [entry(raw_for(f, 8), dicelog.DICE_SITE, words(0, 0, 2, 8), words(0, 0, FIREBALL, 9),
                      parent_code=dicelog.SPELL_DAMAGE_RETURN) for f in (3, 5)]
        cast = entry(FIREBALL, frame=words(0, 0, 0, 0x29, FIREBALL), kind=dicelog.KIND_CAST)
        for seen, owner, caster, want in ((True, 0, 0, "+1 +1 Prayer = 10"), (True, 0, 0x29, "+1 -1 Prayer = 8"),
                                          (True, 0x29, 0, "+1 = 9"), (False, 0, 0, "+1 = 9")):
            with self.subTest(seen=seen, owner=owner, caster=caster):
                set_effects(log, [(owner, caster, game.EFFECT_PRAYER)])
                log._cast = (None, None)
                if seen:
                    log.describe(cast)
                self.assertEqual(sum((log.describe(d) for d in dice), []), [f"Fireball damage: 2d8 = [3 + 5] {want}"])

    def test_missile_damage(self):
        """Flame Arrow, Minute Meteors, Magic Missile: rolled behind the overlay manager, with
        the spell in the dice routine's own arguments; the steps come from the dice."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0x20, 0x01, 0x06)  # 1d6 a caster level
        dice = [entry(raw_for(f, 6), dicelog.DICE_SITE, words(0, 0, 3, 6, 0, FIREBALL), words(0, 0, FIREBALL, -748),
                      parent_code=dicelog.OVERLAY_TRAP + bytes(8)) for f in (1, 2, 3)]
        lines = sum((log.describe(d) for d in dice), [])
        self.assertEqual(lines, ["Fireball damage: 3d6 = [1 + 2 + 3] = 6 (1d6 for each caster level, counted up "
                                 "to level 10: 3)"])

    def test_missile_fixed_dice(self):
        log = make_game()
        self.damage_formula(log, FIREBALL, 0, 0x20, 0x08)  # 4d8, nothing more for levels
        dice = [entry(raw_for(f, 8), dicelog.DICE_SITE, words(0, 0, 4, 8, 0, FIREBALL), words(0, 0, FIREBALL, -748),
                      parent_code=dicelog.OVERLAY_TRAP + bytes(8)) for f in (1, 7, 5, 1)]
        self.assertEqual(sum((log.describe(d) for d in dice), []), ["Fireball damage: 4d8 = [1 + 7 + 5 + 1] = 14"])

    def test_dispel_and_abjure(self):
        log = make_game()
        # Dispel Magic at level 7 on the stalker's Blessed (an effect of no level: nothing to weigh)
        def dispel(chance):  # (the chance the game worked out, under the d100's arguments)
            return log.describe(entry(raw_for(60, 100), dicelog.DICE_SITE, words(0, 0, 1, 100, chance),
                                      words(0, 0, 0x29, 0, 0, 0, 0, 0, 0, 7), parent_locals=locals_at(0x28, m2=7),
                                      parent_code=dicelog.DISPEL_ROLL_RETURN))
        self.assertEqual(dispel(85), ["    Dispel Magic on Mountain Stalker's Blessed: d100 = 60, needs 85 or "
                                      "less (50 + 5 x caster level 7) -> dispelled"])
        # ... cast at the 7th level: weighed as the game weighed it, a spell's or Turn Undead's fear alike
        self.assertEqual(dispel(50), ["    Dispel Magic on Mountain Stalker's Blessed: d100 = 60, needs 50 or "
                                      "less (50 + 5 x caster level 7 - 5 x the effect's caster level 7) -> stays"])
        # Abjure at level 5 against the stalker (level 0 on its sheet): needs 6
        e = entry(raw_for(4, 20), dicelog.DICE_SITE, words(0, 0, 1, 20), words(0, 0, 0x29, 0, 0, 0, 0, 0, 0, 5),
                  parent_code=dicelog.ABJURE_ROLL_RETURN)
        self.assertEqual(log.describe(e), ["    Abjure on Mountain Stalker: d20 = 4, needs 6 or more (11 - caster "
                                           "level 5 + its level 0) -> fails"])

    def test_item_save_against_acid_told_once(self):
        """The acid's d20 against a weapon (7AABCh) and armour (7AC59h): DSCLOG's PROBE_ITEM_WEAPON and
        PROBE_ITEM_ARMOUR (INT D6h, INT D4h) stand right after the dice call, and their record (KIND_ITEM) says
        the roll with the item and the number. The roll itself was told too ("Dice: 1d20 = [7] = 7")."""
        log = make_game()
        for vec in (0xD6, 0xD4):
            code = bytes.fromhex("83c404") + bytes((0xCD, vec)) + b"\x90" * 4 + bytes.fromhex("3bc2")
            e = entry(raw_for(7, 20), dicelog.DICE_SITE, words(0, 0, 1, 20), parent_code=code)
            self.assertEqual(log.describe(e, show_all=True) + log.flush(10 ** 9, force=True), [], hex(vec))

    def test_summoning_pick(self):
        """A summoning spell's 1d3 picks which of its three creatures comes: the game has three such picks,
        two with long jumps under the tests of the roll (a 1 jumps 0Dh on) and one with short ones (0Ch)."""
        log = make_game()
        for after in ("83c4043d0100740d3d02", "83c4043d0100740c3d02"):
            e = entry(raw_for(2, 3), dicelog.DICE_SITE, words(0, 0, 1, 3), parent_code=bytes.fromhex(after))
            self.assertEqual(log.describe(e), ["    Summoning: 1d3 = 2 picks which of its 3 creatures comes"], after)

    def test_conjure_elemental_pick(self):
        """Conjure Elemental's 1d4 picks which of its four elementals comes through a jump table (7B2D4h: "dec
        ax", then a jump by the number), where the Monster Summonings test their 1d3: the same line, not dice
        with no name (or the name of whatever spell's saving throw came next)."""
        log = make_game()
        after = bytes.fromhex("83c404488bd883fb037772d1e32effa7")  # (the 16 bytes DSCLOG copies)
        e = entry(raw_for(3, 4), dicelog.DICE_SITE, words(0, 0, 1, 4), words(0, 0, 59), parent_code=after)
        self.assertEqual(log.describe(e), ["    Summoning: 1d4 = 3 picks which of its 4 creatures comes"])
        self.assertEqual(log.flush(60.0, force=True), [])
        folder = os.environ.get("DSUN_SL")
        if folder:  # (with the game's files: that code is its program's, once)
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                exe = f.read()
            self.assertEqual([exe.count(code) for code in dicelog.SUMMON_ROLL_RETURN], [2, 1, 1])

    def turn(self, log, roll, level, need, overlay=False):
        """Turn Undead's d20 (7AE4Dh) from Jellybelly (combatant 2) on the stalker (0x29), the
        routine's frame (target, caster, &flags, level) and [BP-6] the number needed."""
        code = dicelog.OVERLAY_TRAP + bytes(8) if overlay else dicelog.TURN_ROLL_RETURN
        return entry(raw_for(roll, 20), dicelog.DICE_SITE, words(0, 0, 1, 20), words(0, 0, 0x29, 2, 0x7F00, level),
                     parent_locals=locals_at(0x28, m6=need), parent_code=code)

    def make_undead(self, log, hd):
        sheet = SHEETS + STALKER * game.SHEET_SIZE
        log.guest.mem[sheet + game.SHEET_RACE], log.guest.mem[sheet + game.SHEET_LEVELS] = game.UNDEAD, hd

    def test_turn_undead_needed(self):
        """The game's number: 10 + 3 x (HD column - level row), the columns and rows as 7AE01h has them."""
        need = dicelog.DiceLog.turn_needed
        self.assertEqual([need(2, n) for n in range(1, 7)], [13, 10, 7, 4, 1, -2])
        self.assertEqual([need(hd, 1) for hd in (1, 2, 3, 4, 5, 6)], [10, 13, 16, 19, 25, 28])  # (HD 5 is column 6)
        self.assertEqual(need(5, 2), 20)  # (22 made 20)
        self.assertEqual([need(6, n) for n in (3, 9, 10, 11, 12, 13, 14, 20)], [20, 4, 1, 1, -2, -5, -5, -5])
        self.assertEqual(need(20, 1), need(12, 1))  # (the column stops at 13)

    def test_turn_undead(self):
        log = make_game()
        m = log.guest.mem
        self.make_undead(log, 2)
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 13)
        self.assertEqual(log.hp_changes(0.5), [])  # the first look
        self.assertEqual(log.describe(self.turn(log, 3, 4, 4), now=1.0),
                         ["Jellybelly turns Mountain Stalker: d20 = 3, needs 4+ (priest level 4 vs 2 HD) -> not turned"])
        self.assertEqual(log.describe(self.turn(log, 12, 4, 4), now=2.0),
                         ["Jellybelly turns Mountain Stalker: d20 = 12, needs 4+ (priest level 4 vs 2 HD) -> destroyed"])
        struct.pack_into("<h", m, stalker, 13 - 1000)  # (79A01h's 1000 damage)
        self.assertEqual(log.hp_changes(2.5), ["  Mountain Stalker is destroyed by Turn Undead"])
        struct.pack_into("<h", m, stalker, 5)  # (a later fall is said as ever)
        log.hp_changes(30.0)
        struct.pack_into("<h", m, stalker, 1)
        self.assertEqual(log.hp_changes(31.0), ["  Mountain Stalker now 1 HP (-4)"])

    def test_turn_undead_beyond_a_d20(self):
        log = make_game()
        self.make_undead(log, 6)
        self.assertEqual(log.describe(self.turn(log, 20, 1, 28)),
                         ["Jellybelly turns Mountain Stalker: d20 = 20, needs 28+, more than a d20 can roll "
                          "(priest level 1 vs 6 HD) -> not turned"])
        self.assertEqual(log.describe(self.turn(log, 1, 12, -2)),
                         ["Jellybelly turns Mountain Stalker: d20 = 1, needs -2+, any roll (priest level 12 vs 6 HD) "
                          "-> destroyed"])

    def test_turn_undead_behind_the_overlay_stub(self):
        """With the INT 3Fh stub in the way back: known by the last cast (190), the undead target and
        [BP-6] matching the game's number for its HD and the level; else not Turn Undead's."""
        log = make_game()
        self.make_undead(log, 2)
        with mock.patch.object(log, "_float") as floats:  # (the button's cast: named, not "special attack 190")
            log.describe(entry(game.TURN_UNDEAD, frame=words(0, 0, 2, 0x29, game.TURN_UNDEAD),
                               kind=dicelog.KIND_CAST))
        self.assertEqual(floats.call_args[0][:2], (2, "Turn Undead"))
        self.assertEqual(log._cast, (2, game.TURN_UNDEAD))
        self.assertEqual(log.describe(self.turn(log, 9, 3, 7, overlay=True)),
                         ["Jellybelly turns Mountain Stalker: d20 = 9, needs 7+ (priest level 3 vs 2 HD) -> destroyed"])
        self.assertFalse(log._overlay_turn(self.turn(log, 9, 3, 8, overlay=True)))  # (not its number)
        self.make_undead(log, 4)  # (level 0, a sheet with the button and no priest class: 22, made 20)
        self.assertEqual(log.describe(self.turn(log, 4, 0, 20, overlay=True)),
                         ["Jellybelly turns Mountain Stalker: d20 = 4, needs 20+ (priest level 0 vs 4 HD) -> not turned"])
        log._cast = (2, HOLD_PERSON)
        self.assertFalse(log._overlay_turn(self.turn(log, 9, 3, 7, overlay=True)))

    def test_turn_undead_manual(self):
        """Turn Undead the AD&D way (DSCLOG's TURN_SITE, KIND_TURN: the d20, then the priest, target,
        the table's cell, level, HD, outcome, rounds, D*'s more): each outcome's line, a destruction
        said by hp_changes as Turn Undead's."""
        log = make_game()
        m = log.guest.mem
        self.make_undead(log, 2)
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 13)
        self.assertEqual(log.hp_changes(0.5), [])
        who = (log.game.combatant_creature(2), log.game.combatant_creature(0x29))
        turn = lambda d20, *frame: log.describe(entry(d20, frame=words(0, 0, 2, 0x29, *frame, *who), kind=dicelog.KIND_TURN))
        about = "(priest level 3 vs 2 HD, AD&D's table)"
        self.assertEqual(turn(14, 16, 3, 2, dicelog.TURN_TURNED, 7, 0),
                         [f"Jellybelly turns Mountain Stalker: d20 = 14, needs 16+ {about} -> turned: flees 3d4 = 7 "
                          "rounds (Afraid)"])
        self.assertEqual(turn(5, 16, 3, 2, dicelog.TURN_NOT, 0, 0),
                         [f"Jellybelly turns Mountain Stalker: d20 = 5, needs 16+ {about} -> not turned: can't try "
                          "again on it this fight"])
        self.assertEqual(turn(0, 0, 3, 2, dicelog.TURN_AGAIN, 0, 0),
                         ["Jellybelly can't turn Mountain Stalker again: failed against it this fight"])
        self.assertEqual(turn(0, dicelog.TURN_T, 3, 2, dicelog.TURN_TURNED, 9, 0),
                         [f"Jellybelly turns Mountain Stalker: turned: flees 3d4 = 9 rounds (Afraid), automatically "
                          f"(T) {about}"])
        self.assertEqual(turn(0, 0, 3, 2, dicelog.TURN_NONE, 0, 0),
                         [f"Jellybelly turns Mountain Stalker: no chance {about}"])
        self.assertEqual(turn(0, dicelog.TURN_DSTAR, 3, 2, dicelog.TURN_DSTARRED, 0, 5),
                         [f"Jellybelly turns Mountain Stalker: destroyed automatically (D*), and up to 2d4 = 5 more "
                          f"of its kind this turning {about}"])
        self.assertEqual(turn(0, 0, 3, 2, dicelog.TURN_MORE_ONE, 0, 4),
                         ["Jellybelly turns Mountain Stalker: destroyed, along with the first of its kind (up to 4 more can be)"])
        self.assertEqual(turn(0, dicelog.TURN_D, 3, 2, dicelog.TURN_DESTROYED, 0, 0),
                         [f"Jellybelly turns Mountain Stalker: destroyed automatically (D) {about}"])
        self.assertEqual(turn(5, 13, 3, 0x103, dicelog.TURN_NOT, 0, 0),  # (at night: DSCLOG's NIGHT_HD)
                         ["Jellybelly turns Mountain Stalker: d20 = 5, needs 13+ (priest level 3 vs 3 HD, 1 more at "
                          "night, AD&D's table) -> not turned: can't try again on it this fight"])
        struct.pack_into("<h", m, stalker, 13 - 1000)
        self.assertEqual(log.hp_changes(2.5), ["  Mountain Stalker is destroyed by Turn Undead"])

    def test_turn_undead_renumbered(self):
        """A turning out of a fight starts one, which numbers the combatants afresh before the record
        is read: the names (and the destruction) come from the creatures recorded with it."""
        log = make_game()
        self.make_undead(log, 2)
        who = (log.game.combatant_creature(2), log.game.combatant_creature(0x29))
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", log.guest.mem, stalker, 13)
        self.assertEqual(log.hp_changes(0.5), [])
        # (the old numbers name nothing now: 0x30 and 0x31 are no creatures')
        rec = entry(0, frame=words(0, 0, 0x30, 0x31, dicelog.TURN_D, 3, 2, dicelog.TURN_DESTROYED, 0, 0, *who),
                    kind=dicelog.KIND_TURN)
        self.assertEqual(log.describe(rec), ["Jellybelly turns Mountain Stalker: destroyed automatically (D) "
                                             "(priest level 3 vs 2 HD, AD&D's table)"])
        struct.pack_into("<h", log.guest.mem, stalker, 13 - 1000)
        self.assertEqual(log.hp_changes(2.5), ["  Mountain Stalker is destroyed by Turn Undead"])

    def test_effects_of_the_last_map_s_people(self):
        """A way out: what the last map's people had is no news, and the party's own still is
        ("Mind Bar ends on Drajian Guard" on leaving the villa in Draj, 2026-12-24)."""
        log = make_game()
        screen = DS * 16 + dicelog.quicksave.SCREEN_IS
        struct.pack_into("<H", log.guest.mem, screen, dicelog.quicksave.ON_MAP)
        set_effects(log, [])
        log.effect_changes(10.0)
        set_effects(log, [(0x29, 0x29, game.AFRAID_EFFECT), (0, 0, game.AFRAID_EFFECT)])
        log.effect_changes(11.0)
        struct.pack_into("<H", log.guest.mem, screen, dicelog.quicksave.MAP_LOADS)
        set_effects(log, [])
        self.assertEqual(log.effect_changes(12.0), [])
        struct.pack_into("<H", log.guest.mem, screen, dicelog.quicksave.ON_MAP)
        out = log.effect_changes(18.0)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].startswith("Afraid ends on "), out)
        self.assertNotIn("Stalker", out[0])

    def test_a_bystander_s_own_ring_is_no_news(self):
        """A trader's ring of fire resistance was told each time he was spoken to (2026-12-28)."""
        for fight in (False, True):
            log = make_game()
            log.game.in_combat = lambda fight=fight: fight
            set_effects(log, [])
            log.effect_changes(10.0)
            set_effects(log, [(0x29, 0x29, 40), (0, 0, 40)])
            out = log.effect_changes(20.0)
            told = [line for line in out if "Stalker" in line]
            self.assertEqual((len(out), bool(told)), (2, True) if fight else (1, False), out)
            set_effects(log, [(0x29, 0x29, 40), (0, 0, 40), (0x29, 0, game.AFRAID_EFFECT)])
            self.assertIn("gives Afraid to Mountain Stalker", log.effect_changes(30.0)[0])  # (the party's doing is)

    def test_turned_undead_flee(self):
        """Afraid on an undead (TURN_SITE's turning, Chill Touch's) is said as fleeing, not with fear's immunity."""
        log = make_game()
        set_effects(log, [])
        log.effect_changes(10.0)
        set_effects(log, [(0x29, 2, game.AFRAID_EFFECT)])
        self.assertIn("immune", log.effect_changes(20.0)[0])  # (a living one: the game's words)
        set_effects(log, [])
        log.effect_changes(21.0)
        self.make_undead(log, 2)
        set_effects(log, [(0x29, 2, game.AFRAID_EFFECT)])
        self.assertEqual(log.effect_changes(30.0), ["Jellybelly gives Afraid to Mountain Stalker: it flees "
                                                    "(the computer controls it; can't attack or cast spells)"])

    def test_turn_cells(self):
        """AD&D's turning table (the cells DSCLOG's TU_CELL gives): rows by HD, columns by level."""
        cell = dicelog.DiceLog.turn_cell
        T, D, DS = dicelog.TURN_T, dicelog.TURN_D, dicelog.TURN_DSTAR
        levels = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14)
        rows = {1: (10, 7, 4, T, T, D, D, DS, DS, DS, DS, DS), 2: (16, 13, 10, 7, 4, T, T, D, D, DS, DS, DS),
                3: (19, 16, 13, 10, 7, 4, T, T, D, D, DS, DS), 5: (20, 19, 16, 13, 10, 7, 4, T, T, D, D, DS),
                6: (0, 0, 20, 19, 16, 13, 10, 7, 4, T, T, D), 9: (0, 0, 0, 0, 0, 20, 19, 16, 13, 10, 7, 4),
                11: (0, 0, 0, 0, 0, 0, 0, 20, 19, 16, 13, 10)}
        for hd, row in rows.items():
            self.assertEqual(tuple(cell(hd, lv) for lv in levels), row, hd)
        self.assertEqual((cell(4, 1), cell(0, 1), cell(30, 14), cell(2, 11), cell(2, 13), cell(2, 40)), (19, 10, 10, DS, DS, DS))

    def test_meteors_to_hit(self):
        """Minute Meteors' own +2 named apart from the game's adjustments."""
        log = make_game()
        e = entry(8, frame=words(0, 0, 2, 40, dicelog.MINUTE_METEORS_SPELL, 16, 4, 1, 0, 4, 8, 2, 1), kind=dicelog.KIND_TOHIT)
        line, = log.describe(e)
        self.assertIn(f"needs 8+ (65%) (THAC0 16, +1 DEX, +2 {log.game.spell_name(33)}, +1 spells; target AC 4) -> HIT", line)

    def test_psp(self):
        log = make_game()
        dag = CREATURES + game.CREATURE_PSP
        struct.pack_into("<h", log.guest.mem, dag, 52)
        self.assertEqual(log.psp_changes(), [])  # the first look
        struct.pack_into("<h", log.guest.mem, dag, 34)
        self.assertEqual(log.psp_changes(), ["    Dag spends 18 PSP (52 -> 34)"])

    def test_creation_quiet(self):
        """On the creation screen and at the first look after it, HP and PSP are only recorded: a member made or
        edited there has them set from nothing ("now 155/84 HP", "0 HP (-72)" read as a death, 2026-11-29)."""
        log = make_game()
        m = log.guest.mem
        stalker, dag = CREATURES + STALKER * game.CREATURE_SIZE, CREATURES + game.CREATURE_PSP
        struct.pack_into("<h", m, stalker, 13)
        struct.pack_into("<h", m, dag, 52)
        self.assertEqual(log.hp_changes(0.5) + log.psp_changes(), [])
        up = [True]
        log.game.creation_up = lambda: up[0]
        struct.pack_into("<h", m, stalker, 155)
        struct.pack_into("<h", m, dag, 3)
        self.assertEqual(log.hp_changes(1.0) + log.psp_changes(), [])
        up[0] = False
        struct.pack_into("<h", m, stalker, 84)
        struct.pack_into("<h", m, dag, 30)
        self.assertEqual(log.hp_changes(2.0) + log.psp_changes(), [])  # (the first look after it)
        struct.pack_into("<h", m, stalker, 80)
        struct.pack_into("<h", m, dag, 28)
        self.assertEqual(log.hp_changes(3.0) + log.psp_changes(),
                         ["  Mountain Stalker now 80 HP (-4)", "    Dag spends 2 PSP (30 -> 28)"])

    def test_hp_record_given_to_another(self):
        """A record seen under another name (a member made in its slot) is a first look, not a change."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 72)
        log.hp_changes(0.5)
        name = stalker + game.CREATURE_NAME
        m[name:name + 4] = b"Zed\0"
        struct.pack_into("<h", m, stalker, 0)
        self.assertEqual(log.hp_changes(1.0), [])
        struct.pack_into("<h", m, stalker, -3)
        self.assertEqual(log.hp_changes(2.0), ["  Zed now -3 HP (-3)"])

    def test_script_request(self):
        """A script's REQUEST (DSCLOG's REQ_SITE), named: with all rolls shown only, a maker's line."""
        log = make_game()
        e = entry(8, frame=words(0, 0, 8, 0x7FFE, 1, 0), kind=dicelog.KIND_REQUEST)
        self.assertEqual(log.describe(e), [])
        self.assertEqual(log.describe(e, show_all=True), ["Script: random monsters come (request 8: 32766, 1, 0)"])
        e = entry(10, frame=words(0, 0, 10, 3, 40, 12), kind=dicelog.KIND_REQUEST)
        self.assertEqual(log.describe(e), [])
        self.assertEqual(log.describe(e, show_all=True), ["Script: a map cell blocked (request 10: 3, 40, 12)"])

    def test_games_rest_leaves_the_arrows(self):
        """The game's own rest (DSCLOG's REST_SITE: request 0, each member's turn): no line, and the
        spell arrows stay (they last until shot)."""
        log = make_game()
        e = entry(0, frame=words(0, 0, 1, 0, 0, 0), kind=dicelog.KIND_REQUEST)
        self.assertEqual(log.describe(e), [])
        self.assertFalse(hasattr(log, "_rest_due"))

    def test_spell_cast_floats_its_name(self):
        """A spell cast (DSCLOG's CAST_SITE: the caster at [BP+6], the spell its value): its name
        floats over the caster (labels.py), and no line."""
        log = make_game()
        floated = []
        log._float = lambda thing, text, colour, now: floated.append((thing, text))
        e = entry(game.FRIENDS_SPELL, frame=words(0, 0, 2, 0x29, game.FRIENDS_SPELL), kind=dicelog.KIND_CAST)
        self.assertEqual(log.describe(e), [])
        self.assertEqual(floated, [(2, log.game.spell_name(game.FRIENDS_SPELL))])

    def test_spell_cast_names_its_caster_to_the_tally(self):
        """A cast's record tells the fight's tally who cast the spell: its damage, said later, theirs."""
        log = make_game()
        log._float = lambda *a: None
        spell = log.game.spell_name(game.FRIENDS_SPELL)
        log._tally.feed(["Round 1: Jellybelly 20"])
        log.describe(entry(game.FRIENDS_SPELL, frame=words(0, 0, 2, 0x29, game.FRIENDS_SPELL), kind=dicelog.KIND_CAST))
        log._tally.feed([f"  Guard takes 6 from {spell}, now 4/10 HP"])
        self.assertEqual(log._tally.members["Jellybelly"].dealt, 6)  # (a party member's)

    def test_aim_refused(self):
        """A spell cast with a click that the game refused (DSCLOG's AIM_SITE), with the reason."""
        log = make_game()
        e = entry(0xFC | 27 << 8, kind=dicelog.KIND_AIM)
        e.extra = 0
        line = log.describe(e)
        self.assertEqual(len(line), 1)
        self.assertIn("there: no line of sight", line[0])

    def test_spell_to_hit(self):
        """A missile or touch spell's attack roll (DSCLOG's SPELL_HIT, KIND_TOHIT: the d20, the frame's
        caster, target, spell, THAC0, adjustments, their STR/DEX part, difficulty, AC, kind, hit): the
        number needed and its parts; on a miss the damage rolled for it just before is lost, and
        "Miss" floats over the target."""
        log = make_game()
        floated = []
        log._float = lambda thing, text, colour, now: floated.append((thing, text))
        frame = lambda *args: words(0, 0, *args)
        e = entry(12, frame=frame(2, 40, 75, 16, 2, 1, 0, 4, 12, 2, 1), kind=dicelog.KIND_TOHIT)
        line, = log.describe(e)
        self.assertTrue(line.endswith(": attack d20 = 12, needs 10+ (55%) (THAC0 16, +1 DEX, +1 spells; "
                                      "target AC 4) -> HIT"), line)
        self.assertIn(f"'s {log.game.spell_name(75)} at ", line)
        self.assertEqual(floated, [])
        log._recent_damage.append((75, 7))
        log._last_damage = (75, 7)
        e = entry(1, frame=frame(2, 40, 75, 16, 2, 1, 0, 4, 1, 2, 0), kind=dicelog.KIND_TOHIT)
        line, = log.describe(e)
        self.assertTrue(line.endswith("attack d20 = 1 (natural 1), needs 10+ (55%) (THAC0 16, +1 DEX, +1 spells; "
                                      "target AC 4) -> MISS: the spell does nothing and the 7 damage rolled is lost"), line)
        self.assertEqual((list(log._recent_damage), log._last_damage), ([], None))
        self.assertEqual(floated, [(40, dicelog.labels.MISS)])
        e = entry(9, frame=frame(40, 2, 3, 13, 3, 3, 2, -2, 9, 1, 0), kind=dicelog.KIND_TOHIT)
        line, = log.describe(e)
        self.assertIn(f"'s {log.game.spell_name(3)} at ", line)
        self.assertTrue(line.endswith("touch attack d20 = 9, needs 10+ (55%) (THAC0 13, +3 STR, +2 difficulty; "
                                      "target AC -2) -> MISS: the spell does nothing"), line)
        e = entry(3, frame=frame(2, 40, dicelog.ACID_ARROW_SPELL, 14, 0, 0, 0, 12, 3, 2, 1), kind=dicelog.KIND_TOHIT)
        self.assertIn("(THAC0 14 (a fighter's at the caster's level); target AC 12) -> HIT", log.describe(e)[0])
        self.assertIn("hits on anything but a 1", log.describe(e)[0])
        from unittest import mock
        from dsloader import kits
        with mock.patch.object(log.game, "kit_ids", lambda creature: [kits.SCHOLAR]):  # (a Scholar: DSCLOG's 1 worse)
            e = entry(3, frame=frame(2, 40, dicelog.ACID_ARROW_SPELL, 15, 0, 0, 0, 12, 3, 2, 1), kind=dicelog.KIND_TOHIT)
            self.assertIn("(THAC0 15 (a fighter's at the caster's level, 1 worse for a Scholar); target AC 12)",
                          log.describe(e)[0])

    def test_wall_instead(self):
        """Wall of Thorns' damage (DSCLOG's THORNS_DAMAGE: the damage | the spell << 8, the
        creature's AC + 80h in the extra's high byte): 8 + AC, the HP lost after it put down to it."""
        log = make_game()
        e = entry(13 | game.THORNS_SPELL << 8, kind=dicelog.KIND_WALL)
        e.extra = 40 | (5 + 0x80) << 8  # (the creature's AC + 80h in the high byte)
        self.assertEqual(log.describe(e), ["  Wall of Thorns' damage goes by AC, not by the dice: 8 + AC 5 = 13"])
        self.assertEqual((log._spell_name, log._last_damage), ("Wall of Thorns", (game.THORNS_SPELL, 13)))
        e = entry(1 | game.THORNS_SPELL << 8, kind=dicelog.KIND_WALL)
        e.extra = 40 | (-9 + 0x80) << 8
        self.assertEqual(log.describe(e), ["  Wall of Thorns' damage goes by AC, not by the dice: 8 + AC -9 = 1 (at least 1)"])

    def test_damage_source(self):
        """Two walls hurting the same creature before its HP is seen: each loss put down to the
        spell whose roll it matches (whole, or halved by a save), else the spell being cast."""
        log = make_game()
        e = entry(18 | game.THORNS_SPELL << 8, kind=dicelog.KIND_WALL)
        e.extra = 40 | (10 + 0x80) << 8
        log.describe(e)
        log._recent_damage.append((game.BLADE_SPELL, 34))
        log._spell_cast(game.BLADE_SPELL, 0.0)
        self.assertEqual(log._damage_source(18), (game.THORNS_SPELL, "Wall of Thorns"))
        self.assertEqual(log._damage_source(17), (game.BLADE_SPELL, "Blade Barrier"))  # (34 halved)
        self.assertEqual(log._damage_source(18), (game.BLADE_SPELL, "Blade Barrier"))  # (taken off: the spell cast)

    def test_damage_source_kill(self):
        """A kill's loss is the HP that was left, less than the roll: put down to the spell being
        cast, not an earlier round's unmatched roll of the same ("Rampager takes 21 from Ice Storm"
        after a Fireball's 38 on its 21 HP, 2026-12-07)."""
        log = make_game()
        ice, fire = 11, 12  # (two spells: an earlier one's roll of 21 never matched)
        log._recent_damage.append((ice, 21))
        log._recent_damage.append((fire, 38))
        log._spell_cast(fire, 0.0)
        self.assertEqual(log._damage_source(21, killed=True)[0], fire)
        self.assertEqual(log._source_rolled, 38)
        self.assertEqual(list(log._recent_damage), [(ice, 21)])
        log._recent_damage.append((fire, 30))
        self.assertEqual(log._damage_source(15)[0], fire)  # (a save's half, as before)
        self.assertEqual(log._damage_source(21)[0], ice)  # (not killed: only a match; the other's)

    def test_damage_source_doubled(self):
        """Magical Stone's roll doubled on an undead (3 rolled, 6 taken) is the stone's, before an
        older spell's unmatched roll of 6, which stays waiting (Codex's review of PR 1212)."""
        log = make_game()
        stone, older = game.MAGICAL_STONE_SPELL, 11
        log.game.damage_doubled_by = lambda target, spell: \
            "Magical Stone against an undead" if target == 4 and spell == stone else None
        log._recent_damage.append((older, 6))
        log._recent_damage.append((stone, 3))
        log._spell_cast(stone, 0.0)
        self.assertEqual(log._damage_source(6, target=4)[0], stone)
        self.assertEqual(log._source_rolled, 3)
        self.assertEqual(list(log._recent_damage), [(older, 6)])
        log._recent_damage.append((stone, 3))
        self.assertEqual(log._damage_source(6, target=5)[0], older)  # (a living target: no doubling)
        self.assertEqual(list(log._recent_damage), [(stone, 3)])

    def test_abilities(self):
        """An ability score's change is told once it holds at two looks (Remove Curse's STR back)."""
        log = make_game()
        at = CREATURES + game.CREATURE_ABILITIES
        log.guest.mem[at:at + 6] = bytes((12, 14, 15, 10, 16, 9))
        self.assertEqual(log.ability_changes(), [])  # the first look
        log.guest.mem[at] = 16
        self.assertEqual(log.ability_changes(), [])  # once: it must hold
        self.assertEqual(log.ability_changes(), ["    Dag's STR 12 -> 16"])
        self.assertEqual(log.ability_changes(), [])
        log.guest.mem[at + 2] = 14
        log.ability_changes()
        log.guest.mem[at + 2] = 15  # (back before it held: nothing)
        self.assertEqual(log.ability_changes(), [])

    def test_a_name_with_its_plus_has_it_once(self):  # (#1987)
        for name, plus, want in (("Gythka +3", 3, "Bone Gythka +3"), ("Gythka", 3, "Bone Gythka +3"), ("Gythka", 0, "Bone Gythka"),
                                 ("Gythka +3", 1, "Bone Gythka +3 +1"), ("Gythka", -1, "Bone Gythka -1")):
            weapon = game.Weapon(name, 2, 4, 0, plus, game.MATERIALS.index("Bone"), False)
            self.assertEqual(game.GameData.weapon_name(None, weapon), want)

    def test_psionic_names(self):
        log = make_game()
        m = log.guest.mem
        m[DS * 16 + game.SPELL_NAMES:DS * 16 + game.SPELL_NAMES + 30] = b"DETONATE\0DISINTEGRATE\0" + bytes(7)
        self.assertEqual(game.GameData(log.guest, DS).spell_name(139), "Disintegrate")

    def power_check_game(self):
        """Dag (combatant 0) knowing Graft Weapon (power 17: CON - 5) at 2, the Mountain
        Stalker's Synaptic Static about."""
        log = make_game()
        m = log.guest.mem
        m[(LOAD_SEG + game.POWERS_SEG) * 16 + 17 * game.POWER_SIZE] = (-5 & 0x1F) << 3 | 2
        own_seg = 0x6A00
        struct.pack_into("<H", m, (LOAD_SEG + game.SEGMENT_TABLE) * 16 + game.POWER_OWN_SELECTOR, own_seg)
        m[own_seg * 16 + game.POWER_OWN_OFF + 17] = 2 << 3
        log.game.spell_name = lambda spell: "Graft Weapon" if spell == game.PSIONIC_FIRST + 17 else "?"
        return log

    def test_power_check(self):
        """The d20 at or under the power's score ([BP-2]): CON 16 - 5 Graft Weapon + 1 practised = 12."""
        log = self.power_check_game()
        score = locals_at(0x28, m2=12)  # (the score is the byte at [BP-2])
        e = entry(raw_for(9, 20), dicelog.RANGE_SITE, words(0, 0, 1, 20), words(0, 0, 0, 17, 0),
                  parent_code=dicelog.POWER_CHECK_RETURN, parent_locals=score)
        self.assertEqual(log.describe(e), ["Dag uses Graft Weapon: power check d20 = 9, needs 12 or less -> it works",
                                           "    power score 12 = 16 CON - 5 Graft Weapon + 1 practiced"])
        e = entry(raw_for(20, 20), dicelog.RANGE_SITE, words(0, 0, 1, 20), words(0, 0, 0, 17, 0),
                  parent_code=dicelog.POWER_CHECK_RETURN, parent_locals=score)
        self.assertEqual(log.describe(e)[0], "Dag uses Graft Weapon: power check d20 = 20, needs 12 or less "
                                             "(a 20 always fails) -> it fails")

    def test_flesh_armor_check(self):
        """The check gives Flesh Armor's AC (The Complete Psionics Handbook, p. 60), a psionicist's too."""
        log = self.power_check_game()
        log.game.spell_name = lambda spell: "Flesh Armor"
        log.game.class_level = lambda creature, cls: 0
        def line(roll):
            e = entry(raw_for(roll, 20), dicelog.RANGE_SITE, words(0, 0, 1, 20), words(0, 0, 0, 16, 0),
                      parent_code=dicelog.POWER_CHECK_RETURN, parent_locals=locals_at(0x28, m2=12))
            return log.describe(e)[-1]
        self.assertEqual(line(5), "    Flesh Armor gives AC 6 by the roll")
        self.assertEqual(line(12), "    Flesh Armor gives AC 2 by the roll, "
                                   "1 better for rolling the power score itself")
        self.assertNotIn("gives AC", line(13))
        log.game.class_level = lambda creature, cls: 9  # (a psionicist's level counts for nothing)
        self.assertEqual(line(5), "    Flesh Armor gives AC 6 by the roll")

    def test_other_ranges_left_out(self):
        """random(low, high) also makes points of some spells' pictures: no line for those."""
        log = self.power_check_game()
        e = entry(raw_for(3, 40), dicelog.RANGE_SITE, words(0, 0, 0, 40), parent_code=bytes(12))
        self.assertEqual(log.describe(e), [])
        self.assertTrue(any(dicelog.RANGE_SITE.startswith(f) for f in dicelog.FILTERS))

    def test_psionic_defence(self):
        """Two rolls of 1 to the defence (here 6), both over the attacker's d20 (4) to resist; a party member's
        defence mode, as PSI_DEFEND left it at [BP-2] (the mode, the payer above) and [BP-4] (its PSP), named,
        in either game's code."""
        log = self.power_check_game()
        log.game.spell_name = lambda spell: {game.PSIONIC_FIRST + 28: "Mental Barrier",
                                             game.PSIONIC_FIRST + 27: "Intellect Fortress"}.get(spell, "?")
        log.game.combatant_name = lambda c: ["Dag", "Kael"][c] if c < 2 else "?"
        for first_code, second_code in zip(dicelog.DEFENCE_FIRST_RETURN, dicelog.DEFENCE_SECOND_RETURN):
            for frame, mode in ((locals_at(0x28, m2=-1), " (WIS - 7)"),
                                (locals_at(0x28, m2=28, m4=3), " (Mental Barrier, 3 PSP)"),
                                (locals_at(0x28, m2=27 | 1 << 8, m4=4), " (Intellect Fortress from Kael, 4 PSP)")):
                with self.subTest(code=first_code.hex(), mode=mode):
                    first = entry(raw_for(5, 6), dicelog.RANGE_SITE, words(0, 0, 1, 6, 4), words(0, 0, 0),
                                  parent_code=first_code, parent_locals=frame)
                    self.assertEqual(log.describe(first), [])
                    second = entry(raw_for(6, 6), dicelog.RANGE_SITE, words(0, 0, 1, 6, 4), words(0, 0, 0),
                                   parent_code=second_code, parent_locals=frame)
                    self.assertEqual(log.describe(second), [f"  Dag's psionic defense{mode}: d6 = 5 and 6, both need "
                                                            "over 4 (the attacker's power check d20) -> resisted"])
                    fail = entry(raw_for(2, 6), dicelog.RANGE_SITE, words(0, 0, 1, 6, 4), words(0, 0, 0),
                                 parent_code=first_code, parent_locals=frame)
                    self.assertEqual(log.describe(fail), [f"  Dag's psionic defense{mode}: d6 = 2, needs over 4 "
                                                          "(the attacker's power check d20) -> not resisted"])

    def test_static_contest(self):
        """With the Stalker's Synaptic Static about: Dag's d20 over [BP-8] disrupts the power; else the
        Stalker's at or under its Static score [BP-6] and no lower than Dag's."""
        log = self.power_check_game()
        frame = locals_at(0x28, m4=0x29, m6=11, m8=2)
        for first, second, verdict in ((5, 3, "disrupted by the static"), (2, 8, "disrupted by the static"),
                                       (2, 15, "not disrupted: the power check follows")):
            e = entry(raw_for(first, 20), dicelog.RANGE_SITE, words(0, 0, 1, 20), words(0, 0, 0, 17, 0),
                      parent_code=dicelog.STATIC_FIRST_RETURN, parent_locals=frame)
            self.assertEqual(log.describe(e), [])
            e = entry(raw_for(second, 20), dicelog.RANGE_SITE, words(0, 0, 1, 20), words(0, 0, 0, 17, 0),
                      parent_code=dicelog.STATIC_SECOND_RETURN, parent_locals=frame)
            self.assertEqual(log.describe(e), [
                f"Dag uses Graft Weapon within Mountain Stalker's Synaptic Static: d20 = {first}, needs 2 or less; "
                f"Mountain Stalker's d20 = {second}, needs {first} or more, but no more than 11 -> {verdict}"])

    def test_out_cold_takes_the_most(self):
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        m[stalker + game.CREATURE_STATUS] = game.OUT_COLD
        log.hp_changes(0.5)
        e = entry(raw_for(3, 6), dicelog.DICE_SITE, words(0, 0, 1, 6), words(0, 0, FIREBALL, 3),
                  parent_code=dicelog.SPELL_DAMAGE_RETURN)
        log.describe(e, now=1.0)
        struct.pack_into("<h", m, stalker, 24)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker takes 6 from Fireball "
                                               "(Out Cold: the most the dice can do), now 24 HP"])

    def test_paralyzed_takes_the_most(self):
        """A Paralyzed target's spell damage: the most the dice can do, said as for one Out Cold
        (a held Arena Guard's 15 from Magic Missile, 9 rolled, 2026-11-16)."""
        from unittest import mock
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        with mock.patch.object(log.game, "helpless", return_value="Paralyzed"):
            log.hp_changes(0.5)
            e = entry(raw_for(3, 6), dicelog.DICE_SITE, words(0, 0, 1, 6), words(0, 0, FIREBALL, 3),
                      parent_code=dicelog.SPELL_DAMAGE_RETURN)
            log.describe(e, now=1.0)
            struct.pack_into("<h", m, stalker, 24)
            self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker takes 6 from Fireball "
                                                   "(Paralyzed: the most the dice can do), now 24 HP"])
        with mock.patch.object(log.game, "helpless", return_value="Out Cold"):  # (knocked out by it: not before)
            e = entry(raw_for(3, 6), dicelog.DICE_SITE, words(0, 0, 1, 6), words(0, 0, FIREBALL, 3),
                      parent_code=dicelog.SPELL_DAMAGE_RETURN)
            log.describe(e, now=2.0)
            struct.pack_into("<h", m, stalker, 21)
            self.assertEqual(log.hp_changes(2.5), ["  Mountain Stalker takes 3 from Fireball, now 21 HP"])

    def test_confusion(self):
        log = make_game()
        e = entry(raw_for(8, 10), dicelog.DICE_SITE, words(0, 0, 1, 10), words(0, 0, 0x29),
                  parent_code=dicelog.CONFUSION_ROLL_RETURN)
        self.assertEqual(log.describe(e), ["Mountain Stalker is confused: d10 = 8 -> fights for a side picked at random"])
        e = entry(raw_for(1, 2), dicelog.DICE_SITE, words(0, 0, 1, 2), words(0, 0, 0x29),
                  parent_code=dicelog.RANDOM_SIDE_RETURN)
        self.assertEqual(log.describe(e), ["    Mountain Stalker fights on the party's side this turn (d2 = 1)"])

    def test_thri_kreen_dodge(self):
        """A thri-kreen of the 7th level or more dodges a missile on a d20 over 8 (SL 7A9FDh): the roll's
        line, and no "takes none of the damage" after a dodge."""
        log = make_game()
        e = entry(raw_for(11, 20), dicelog.DICE_SITE, words(0, 0, 1, 20), words(0, 0, 0x29),
                  parent_code=dicelog.DiceLog.DODGE_RETURN)
        self.assertEqual(log.describe(e), ["    Mountain Stalker (a thri-kreen of the 7th level or higher) tries to dodge a missile: "
                                           "d20 = 11, needs 9+ -> dodged: no damage"])
        e = entry(raw_for(8, 20), dicelog.DICE_SITE, words(0, 0, 1, 20), words(0, 0, 0x29),
                  parent_code=dicelog.DiceLog.DODGE_RETURN)
        self.assertEqual(log.describe(e), ["    Mountain Stalker (a thri-kreen of the 7th level or higher) tries to dodge a missile: "
                                           "d20 = 8, needs 9+ -> not dodged"])
        from dsloader import ravlog
        self.assertNotEqual(ravlog.RavDiceLog.DODGE_RETURN, dicelog.DiceLog.DODGE_RETURN)

    def test_a_dodge_keeps_the_earlier_hits(self):
        """Codex #700: a hit of 10 that took 5, then a missile of 6 the thri-kreen dodges, before its HP is
        seen: the fall of 5 is still the first hit's."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        log._hit(STALKER, 10, 1.0)
        log._hit(STALKER, 6, 1.1)
        e = entry(raw_for(9, 20), dicelog.DICE_SITE, words(0, 0, 1, 20), words(0, 0, 0x29),
                  parent_code=dicelog.DiceLog.DODGE_RETURN)
        self.assertEqual(log.describe(e, now=1.2)[-1], "    Mountain Stalker (a thri-kreen of the 7th level or higher) "
                                                       "tries to dodge a missile: d20 = 9, needs 9+ -> dodged: no damage")
        struct.pack_into("<h", m, stalker, 25)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker now 25 HP (-5: 5 of the 10 rolled)"])
        log._hit(STALKER, 7, 2.0)  # (a lone hit dodged: nothing left to see)
        log.describe(e, now=2.1)
        self.assertNotIn(STALKER, log._hits)

    def test_dodges_keep_the_earlier_hits_wait(self):
        """Codex #706: a hit of 10 at second 0 that took nothing, then two missiles dodged at seconds 1 and 2:
        "takes none" still comes HIT_WAIT after the first hit, not after the last dodge."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.0)
        log._hit(STALKER, 10, 0.0)
        e = entry(raw_for(12, 20), dicelog.DICE_SITE, words(0, 0, 1, 20), words(0, 0, 0x29),
                  parent_code=dicelog.DiceLog.DODGE_RETURN)
        for t in (1.0, 2.0):
            log._hit(STALKER, 6, t)
            log.describe(e, now=t + 0.05)
        self.assertEqual(log._hits[STALKER]["hits"], [10])
        log.game.whose_turn = lambda: STALKER
        out = log.unhurt(dicelog.HIT_WAIT + 0.01)
        self.assertEqual(len(out), 1)
        self.assertIn("takes none of the 10 damage", out[0])

    def test_a_hits_hp_taken_late(self):
        """A busy machine: the game takes a hit's HP off later than HIT_WAIT, the turn still the
        attacker's. No "takes none of the 17 damage" before its "(-17)" (seen twice, 2026-12-24). One
        that never takes any is said once the turn has passed, or after HIT_WAIT_UNKNOWN (HIT_WAIT_MOST when it is known why)."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        turn = [1]
        log.game.whose_turn = lambda: turn[0]
        struct.pack_into("<h", m, stalker, 100)
        log.hp_changes(0.5)
        log._hit(STALKER, 17, 1.0)
        self.assertEqual(log.hp_changes(2.0 + dicelog.HIT_WAIT), [])
        struct.pack_into("<h", m, stalker, 83)
        self.assertEqual(log.hp_changes(2.5 + dicelog.HIT_WAIT), ["  Mountain Stalker now 83 HP (-17)"])
        turn[0] = 2
        self.assertEqual(log.hp_changes(60.0), [])
        none = ["  Mountain Stalker takes none of the 9 damage: a protection or resistance took it"]
        log._hit(STALKER, 9, 70.0)
        self.assertEqual(log.hp_changes(69.9 + dicelog.HIT_WAIT_UNKNOWN), [])
        self.assertEqual(log.hp_changes(70.0 + dicelog.HIT_WAIT_UNKNOWN), none)
        log._hit(STALKER, 9, 170.0)  # (the turn passed)
        turn[0] = 3
        self.assertEqual(log.hp_changes(170.0 + dicelog.HIT_WAIT), none)
        log._weapon_reason = lambda index: "immune to crushing"
        log._hit(STALKER, 9, 270.0)
        self.assertEqual(log.hp_changes(269.9 + dicelog.HIT_WAIT_MOST), [])
        self.assertEqual(log.hp_changes(270.0 + dicelog.HIT_WAIT_MOST),
                         ["  Mountain Stalker takes none of the 9 damage: immune to crushing"])

    def test_charges(self):
        """A negative duration unit: the effect lasts that many uses (Stoneskin: 1 a level + 1d4)."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0, 0x01, 0)  # divisor 1, no level adjustment
        record = (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF - 0x10 + FIREBALL * game.SPELL_SIZE
        struct.pack_into("<Hh", log.guest.mem, record + 5, 1, -1)
        e = entry(raw_for(3, 4), dicelog.DICE_SITE, words(0, 0, 1, 4), words(0, 0, FIREBALL, 5),
                  parent_code=dicelog.SPELL_DURATION_RETURN)
        self.assertEqual(log.describe(e), ["    Fireball has 8 charges (caster level 5: 1 for each caster level "
                                           "= 5 + 3 from the dice; dice 1d4 = [3])"])
        # the same roll with its return address taken by the overlay manager: known by the
        # spell record's duration dice (1d4 here) and the (spell, level) arguments
        log.guest.mem[record + 4] = 0x41
        e = entry(raw_for(2, 4), dicelog.DICE_SITE, words(0, 0, 1, 4), words(0, 0, FIREBALL, 5),
                  parent_code=dicelog.OVERLAY_TRAP + bytes(8))
        self.assertEqual(log.describe(e), ["    Fireball has 7 charges (caster level 5: 1 for each caster level "
                                           "= 5 + 2 from the dice; dice 1d4 = [2])"])

    def test_duration_in_turns(self):
        """A record whose unit is a turn: the sum says so ("1 + 1" made 20 rounds, 2026-12-27); a monster's own
        power has no caster level."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0, 0x01, 0)
        record = (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF - 0x10 + FIREBALL * game.SPELL_SIZE
        struct.pack_into("<Hh", log.guest.mem, record + 5, 1, 600)
        e = entry(raw_for(3, 4), dicelog.DICE_SITE, words(0, 0, 1, 4), words(0, 0, FIREBALL, 5),
                  parent_code=dicelog.SPELL_DURATION_RETURN)
        self.assertEqual(log.describe(e), ["    Fireball lasts 80 rounds (caster level 5: 1 for each caster level "
                                           "= 5 + 3 from the dice, times 10 rounds; dice 1d4 = [3])"])
        with mock.patch.object(game, "cast_spell", lambda spell: False):
            self.assertEqual(log.describe(e), ["    Fireball lasts 80 rounds (dice 1d4 = [3])"])

    def test_a_fixed_duration_said_once(self):
        """Bless's 6 rounds are a number of its record, made for each one it lands on: said once a cast, with no
        "dice 6d1", and not again under the next one's turn (the playtest of 2026-12-27)."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0, 0x01, 0)
        record = (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF - 0x10 + FIREBALL * game.SPELL_SIZE
        struct.pack_into("<Hh", log.guest.mem, record + 5, 0, 60)
        e = entry(raw_for(1, 1), dicelog.DICE_SITE, words(0, 0, 6, 1), words(0, 0, FIREBALL, 3),
                  parent_code=dicelog.SPELL_DURATION_RETURN)
        lasts = lambda: [line for _ in range(6) for line in log.describe(e)]  # (an entry a die)
        said = ["    Fireball lasts 6 rounds (at any caster level)"]
        self.assertEqual(lasts(), said)
        log._cast = (0, FIREBALL)
        self.assertEqual(lasts() + lasts(), said)
        log._fixed_time = None  # (another cast)
        self.assertEqual(lasts(), said)
        struct.pack_into("<H", log.guest.mem, record + 5, 1)
        log._cast = (None, None)
        self.assertEqual(lasts(), ["    Fireball lasts 9 rounds (caster level 3: 1 for each caster level = 3 + 6)"])

    def test_project_force_names_the_ac(self):
        """Project Force is 1d6 and the target's AC, which the game adds where the damage lands."""
        log = make_game()
        e = entry(raw_for(6, 6), dicelog.DICE_SITE, words(0, 0, 1, 6), words(0, 0, game.PSIONIC_FIRST + 2, 3),
                  parent_code=dicelog.SPELL_DAMAGE_RETURN)
        for rule in (None, game.SpellDamage(1, 0, 0, 1, 0, 6)):     # (the game's own record: a die, whatever the level)
            log.game.spell_damage = lambda spell, rule=rule: rule
            self.assertTrue(log.describe(e)[0].endswith("damage: 1d6 = [6] = 6, plus the target's AC"), log.describe(e))

    def force(self, die, total, needed=14, natural=None):
        """A log with a Project Force's DIE at the stalker told, then its save (a natural 1's has no probe)."""
        log, spell = make_game(), game.PSIONIC_FIRST + game.PROJECT_FORCE_POWER
        self.damage_formula(log, spell, 0x01, 0x01, 0x06)
        log.game.spell_damage = lambda spell: game.SpellDamage(1, 0, 0, 1, 0, 6)
        log.describe(entry(raw_for(die, 6), dicelog.DICE_SITE, words(0, 0, 1, 6), words(0, 0, spell, 3),
                           parent_code=dicelog.SPELL_DAMAGE_RETURN), now=1.0)
        self.assertEqual(log.describe(self.save_roll(log, natural or total, spell=spell), now=1.0), [])
        if natural != 1:
            self.assertEqual(log.describe(self.probe(total, needed=needed, spell=spell), now=1.0), [])
        return log

    def test_project_force_save_counts_the_ac(self):
        """The save's line has the damage as it lands, with the AC the game adds after the save (issue 1976)."""
        ac = lambda value, who=0x29: entry(value, frame=words(0, 0, who, who, 1), kind=KIND_AC)
        for die, total, natural, value, said in (
                (4, 9, None, 10, "failed: full damage, 14 (4 rolled, AC 10)"),
                (5, 15, None, 10, "saved: half damage, 7 of 15 (5 rolled, AC 10)"),
                (4, 1, 1, 10, "failed: full damage, 14 (4 rolled, AC 10)"),
                (4, 9, None, -3, "failed: full damage, 1 (4 rolled, AC -3)"),
                (2, 9, None, -3, "failed: full damage, 0 (2 rolled, AC -3)")):
            log = self.force(die, total, natural=natural)
            lines = log.describe(ac(value & 0xFFFF), now=1.0)
            self.assertEqual([line.split(" -> ")[1] for line in lines], [said])
            self.assertEqual(log._recent_damage[-1][1], max(die + value, 0))  # (what the HP loss is looked for by)

    def test_project_force_save_without_the_ac(self):
        """No AC after the save (the ring lost it): the line still comes, before the next record's or in a while."""
        log = self.force(4, 9)
        self.assertEqual(log.flush(1.5), [])
        self.assertTrue(log.flush(3.0)[0].endswith("failed: full damage, 4"))
        log = self.force(4, 9)
        self.assertTrue(log.describe(entry(5, frame=words(0, 0, 1, 1, 1), kind=KIND_AC), now=1.0)[0].endswith("full damage, 4"))
        self.assertEqual(log.flush(9.0), [])

    def test_acid_each_round(self):
        log = make_game()
        e = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, 0x29, 1),
                   parent_code=dicelog.CHARGE_USED_RETURN) for f in (3, 1)]
        self.assertEqual(log.describe(e[0]) + log.describe(e[1]),
                         ["    Acid on Mountain Stalker: 2d4 = [3 + 1] = 4 acid damage"])
        # the same routine for any other effect using a charge (Ironskin stopping a blow)
        e = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, 0x29, 53),
                   parent_code=dicelog.CHARGE_USED_RETURN) for f in (3, 1)]
        self.assertEqual(log.describe(e[0]) + log.describe(e[1]),
                         ["    Ironskin on Mountain Stalker: one charge used, none left: it ends"])

    def test_charges_left(self):
        """Each charge used says how many are left: the record's count once the poll's charges
        are all used, with those still to be told of in the same poll added back."""
        log = make_game()
        set_effects(log, [(0x29, 0x29, 2)])  # Armor (effect 2) on combatant 29h, 3 charges left
        log.guest.mem[(LOAD_SEG + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF + 8] = 3
        e = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, 0x29, 2),
                   parent_code=dicelog.CHARGE_USED_RETURN) for f in (3, 1, 2, 2)]
        log.count_charges(e)
        lines = [line for x in e for line in log.describe(x)]
        self.assertEqual(lines, ["    Improved AC on Mountain Stalker: one charge used, 4 left",
                                 "    Improved AC on Mountain Stalker: one charge used, 3 left"])
        # each floats over the creature, the spell's name and what is left (labels.py)
        shown = []
        log._float = lambda thing, text, colour, now, priority=0: shown.append((thing, text))
        log._charge_spells[(0x29, 2)] = 0  # (Armor, spell 0)
        log.count_charges(e[:2])
        log.describe(e[0]); log.describe(e[1])
        self.assertEqual(shown, [(0x29, f"{log.game.spell_name(0)}: 3 left")])  # (the spell's name: Armor)

    def test_charge_behind_overlay_trap(self):
        """The charge routine's 2d4 whose return the overlay manager made an INT 3Fh stub is still
        a charge when its (creature, effect) has charges; a duration roll's (spell, level) isn't."""
        log = make_game()
        set_effects(log, [(0x29, 0x29, 2)])
        log.guest.mem[(LOAD_SEG + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF + 8] = 5
        trap = dicelog.OVERLAY_TRAP + bytes(8)
        e = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, 0x29, 2), parent_code=trap)
             for f in (3, 1)]
        log.count_charges(e)
        self.assertEqual(log.describe(e[0]) + log.describe(e[1]),
                         ["    Improved AC on Mountain Stalker: one charge used, 5 left"])
        other = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, 0x29, 7), parent_code=trap)
                 for f in (3, 1)]
        self.assertFalse(log._overlay_charge(other[0], 2, 4))

    def test_acid_rounds(self):
        """An Acid's time (Acid Arrow's: 20 seconds a level) is rounds of burning (DSCLOG's
        ACID_ROUNDS: 1 a started minute); after a round's burn, its damage's own duration roll
        (the effect it no longer puts on) says nothing."""
        log = make_game()
        self.damage_formula(log, FIREBALL, 0, 0x01, 0)
        record = (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF - 0x10 + FIREBALL * game.SPELL_SIZE
        struct.pack_into("<Hh", log.guest.mem, record + 5, 20, 1)
        log.guest.mem[record + 0x19] = dicelog.ACID
        duration = entry(raw_for(1, 1), dicelog.DICE_SITE, words(0, 0, 1, 1), words(0, 0, FIREBALL, 11),
                         parent_code=dicelog.SPELL_DURATION_RETURN)
        line = log.describe(duration)
        self.assertEqual(len(line), 1)
        self.assertTrue(line[0].startswith("    Fireball burns 4 rounds more, 2d4 at the start of each ("), line)
        burn = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, 0x29, 1),
                      parent_code=dicelog.CHARGE_USED_RETURN) for f in (3, 1)]
        self.assertEqual(log.describe(burn[0]) + log.describe(burn[1]),
                         ["    Acid on Mountain Stalker: 2d4 = [3 + 1] = 4 acid damage"])
        self.assertEqual(log.describe(duration), [])
        self.assertEqual(len(log.describe(duration)), 1)  # (only the one after a burn)

    def test_sunstroke_heat(self):
        """Sunstroke's heat (DSCLOG's BURN_PASS through Acid's burn, its 1d4; HEAT_SITE's record:
        the damage | the spell << 8, the creature the extra): one line, the roll's own hidden line
        dropped, the HP lost after it put down to Sunstroke; its damage's duration roll says
        nothing."""
        log = make_game()
        roll = entry(raw_for(3, 4), dicelog.DICE_SITE, words(0, 0, 1, 4), words(0, 0, 0x29, 1),
                     parent_code=dicelog.CHARGE_USED_RETURN)
        self.assertEqual(log.describe(roll), [])
        log._pending.append(dicelog.PendingDice("1d4 = [3] = 3", 0.0))
        e = entry(3 | game.SUNSTROKE_SPELL << 8, kind=dicelog.KIND_HEAT)
        e.extra = 0x29
        self.assertEqual(log.describe(e), ["    Sunstroke's heat on Mountain Stalker: 1d4 = 3 fire damage"])
        self.assertEqual((log._pending, log._last_damage), ([], (game.SUNSTROKE_SPELL, 3)))
        duration = entry(raw_for(2, 4), dicelog.DICE_SITE, words(0, 0, 1, 4), words(0, 0, game.SUNSTROKE_SPELL, 11),
                         parent_code=dicelog.SPELL_DURATION_RETURN)
        self.assertEqual(log.describe(duration), [])
        self.assertFalse(log._sun_burn)

    def test_swept(self):
        """Whirlwind's damage after a failed save (DSCLOG's SWEPT_MARK: the combatant): its next turn lost."""
        log = make_game()
        self.assertEqual(log.describe(entry(0x29, kind=dicelog.KIND_SWEPT)),
                         ["    Mountain Stalker is swept off its feet: loses its next turn"])

    def test_mirror_images(self):
        """Mirror Images' d100: on a foe's spell (7A5BFh's 1d100, NS_IMAGE: the spell routine's
        target and caster), none from the target's own side; on an attack's hit (DSCLOG's NS_BLOW:
        the game's rand() from its code marked IMAGE, in a frame of target, attacker, chance); and
        the image used up."""
        log = make_game()
        spell = lambda roll, caster: entry(raw_for(roll, 100), dicelog.DICE_SITE, words(0, 0, 1, 100),
                                           words(0, 0, 0x29, caster), parent_code=dicelog.IMAGE_SPELL_RETURN)
        head = "    Mirror Images on Mountain Stalker: d100 = "
        self.assertEqual(log.describe(spell(30, 0)), [head + "30, 75 or less strikes an image -> an image is "
                                                      "struck instead and the spell is lost"])
        self.assertEqual(log.describe(spell(76, 1)), [head + "76, 75 or less strikes an image -> the spell gets through"])
        self.assertEqual(log.describe(spell(5, 0x2A)), [head + "5, but the caster is on the same side -> the images don't stop the spell"])
        # the same with its return address taken by the overlay manager: the routine's arguments
        # (target, caster, ..., spell at +12h) and Mirror Images on the target tell it
        trapped = entry(raw_for(40, 100), dicelog.DICE_SITE, words(0, 0, 1, 100),
                        words(0, 0, 0x29, 0, 0, 0, 0, 0, 8), parent_code=dicelog.OVERLAY_TRAP + bytes(8))
        self.assertEqual(log.describe(trapped), [])
        set_effects(log, [(0x29, 0, game.MIRROR_EFFECT)])
        self.assertEqual(log.describe(trapped), [head + "40, 75 or less strikes an image -> an image is "
                                                 "struck instead and the spell is lost"])
        # Reflected Image's images take a foe's spell on 50 or less, with the new spells on; turned off,
        # the helpers' 75 like any other (#547)
        set_effects(log, [(0x29, 0, game.MIRROR_EFFECT, game.REFLECT_SPELL)])
        set_rules(self, log, game.RULE_NEW_SPELLS)
        self.assertEqual(log.describe(spell(60, 0)), [head + "60, 50 or less strikes an image -> the spell gets through"])
        set_rules(self, log, 0)
        self.assertEqual(log.describe(spell(60, 0)), [head + "60, 75 or less strikes an image -> an image is "
                                                      "struck instead and the spell is lost"])
        set_effects(log, [(0x29, 0, game.MIRROR_EFFECT)])
        # (and none for the game's sight of an image vanishing, cast by the creature on itself)
        vanish = entry(raw_for(40, 100), dicelog.DICE_SITE, words(0, 0, 1, 100),
                       words(0, 0, 0x29, 0x29, 0, 0, 0, 0, 0xBF), parent_code=dicelog.IMAGE_SPELL_RETURN)
        self.assertEqual(log.describe(vanish), [])
        blow = lambda roll, chance: entry(raw_for(roll, 100), dicelog.IMAGE_BLOW_SITE + bytes(8),
                                          words(0, 0, 0x29, 0, chance))
        self.assertEqual(log.describe(blow(50, 50)), [head + "50, 50 or less strikes an image -> an image is "
                                                      "struck instead and the blow is lost"])
        self.assertEqual(log.describe(blow(76, 75)), [head + "76, 75 or less strikes an image -> the blow gets through"])
        e = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, 0x29, 25),
                   parent_code=dicelog.CHARGE_USED_RETURN) for f in (3, 1)]
        self.assertEqual(log.describe(e[0]) + log.describe(e[1]), ["    Mirror Images on Mountain Stalker: an image vanishes, "
                                                                   "none left: it ends"])

    def test_strength_roll(self):
        log = make_game()
        e = entry(raw_for(6, 6), dicelog.DICE_SITE, words(0, 0, 1, 6), words(0, 0, 1, 0, 0, 0, HOLD_PERSON),
                  parent_code=dicelog.STRENGTH_ROLL_RETURN)
        self.assertEqual(log.describe(e), ["Hold Person: 1d6 = 6 -> Daaki's STR +6 while it lasts (at most 24)"])

    def test_spell_handler_dice(self):
        log = make_game()
        e = [entry(raw_for(f, 8), dicelog.DICE_SITE, words(0, 0, 2, 8), words(0, 0, 0, 0x29, 0, 0, HOLD_PERSON),
                   parent_code=dicelog.SPELL_HANDLER_RETURNS[0][0]) for f in (3, 5)]
        self.assertEqual(log.describe(e[0]) + log.describe(e[1]), ["Hold Person: 2d8 = [3 + 5] +1 = 9"])
        self.assertEqual(log._cure_due, (9, 0.0))  # (what someone's HP should now show)

    def test_heal_is_told_without_the_dice_it_runs(self):
        """Issue #2055: Heal goes through Cure Critical Wounds' code, whose 3d8 + 3 it throws away."""
        log = make_game()
        e = [entry(raw_for(f, 8), dicelog.DICE_SITE, words(0, 0, 3, 8), words(0, 0, 0, 0x29, 0, 0, game.HEAL_SPELL),
                   parent_code=dicelog.SPELL_HANDLER_RETURNS[1][0]) for f in (3, 5, 1)]
        self.assertEqual(sum((log.describe(x) for x in e), []), ["Heal: all hit points restored"])
        self.assertTrue(log._cured(82, 82, 0.0))

    def test_a_cure_cast_on_the_dead(self):
        """Issue #2054: no cure for the dead, and the log says so."""
        log = make_game()
        log._lies_dead = lambda combatant: combatant == 0
        for target, told in ((0, "Cure Critical Wounds: Dag is dead -> unaffected"), (1, "Cure Critical Wounds: 3d8 = [3 + 5 + 1] +3 = 12")):
            e = [entry(raw_for(f, 8), dicelog.DICE_SITE, words(0, 0, 3, 8), words(0, 0, target, 0x29, 0, 0, 127),
                       parent_code=dicelog.SPELL_HANDLER_RETURNS[1][0]) for f in (3, 5, 1)]
            with unittest.mock.patch.object(log.game, "spell_name", lambda n: "Cure Critical Wounds"):
                self.assertEqual(sum((log.describe(x) for x in e), []), [told])

    def test_a_cure_without_a_bonus_cast_on_the_dead(self):
        """Issue #2063: Cure Light Wounds adds nothing to its die, and showed the die alone. Aid is no cure."""
        log = make_game()
        log._lies_dead = lambda combatant: combatant == 0
        for spell, told in ((dicelog.kits.CURE_LIGHT, "Spell: Dag is dead -> unaffected"), (HOLD_PERSON, "Spell: 1d8 = [5] = 5")):
            e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8), words(0, 0, 0, 0x29, 0, 0, spell),
                      parent_code=dicelog.SPELL_HANDLER_RETURNS[2][0])
            with unittest.mock.patch.object(log.game, "spell_name", lambda n: "Spell"):
                self.assertEqual(log.describe(e), [told])
        self.assertEqual(log._cure_due, (5, 0.0))

    def test_the_sequels_heal_cast_on_the_dead(self):
        """Issue #2064: "healed to all but 3 of its hit points", and they lay there with 0."""
        log = make_game()
        log._lies_dead = lambda combatant: combatant == 0
        for target, told in ((0, "Heal: Dag is dead -> unaffected"), (1, "    Heal: 1d4 = 3: healed to all but 3 of its hit points")):
            e = entry(raw_for(3, 4), dicelog.DICE_SITE, words(0, 0, 1, 4), words(0, 0, target, 0x29),
                      parent_code=dicelog.HEAL_ROLL_RETURN)
            self.assertEqual(log.describe(e), [told])

    def test_the_partys_summons_are_not_foes(self):
        """A creature on the party's side, or the sequel's summons' (4), isn't coloured as a foe (2026-12-28)."""
        log = object.__new__(dicelog.DiceLog)
        sides = {0: 0, 5: 7, 6: 4, 7: 0}

        class Game:
            @staticmethod
            def creature(index):
                rec = bytearray(dicelog.game.CREATURE_SIZE)
                rec[dicelog.game.CREATURE_SIDE] = sides[index]
                return bytes(rec)
        log.game = Game()
        self.assertEqual([log._with_party(i) for i in (5, 6, 7)], [False, True, True])

    def test_a_roll_that_never_ended_leaves_no_dice_to_the_next(self):
        """"Condense damage: 3d6 = [5 + 4 + 8 + ... + 6] = 75": ten d10s of a roll that never ended, then its own three."""
        log = make_game()

        def die(face, count, sides, now):
            return log.describe(entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, count, sides),
                                      words(0, 0, FIREBALL, 3), parent_code=dicelog.SPELL_DAMAGE_RETURN), now=now)
        self.assertEqual([die(f, 20, 10, 1.0) for f in (9, 8)], [[], []])
        self.assertEqual([die(f, 2, 6, 1.5) for f in (3, 4)][0], [])
        self.assertEqual(log._last_damage, (FIREBALL, 7))
        self.assertEqual(die(5, 2, 6, 5.0), [])  # one of two...
        self.assertEqual(die(1, 2, 6, 60.0), [])  # ... and long after a roll of its own
        self.assertIn("[1 + 2]", die(2, 2, 6, 60.0)[0])

    def test_hp_after_a_spell(self):
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        self.assertEqual(log.hp_changes(0.5), [])  # the first look
        e = entry(raw_for(3, 6), dicelog.DICE_SITE, words(0, 0, 1, 6), words(0, 0, FIREBALL, 3),
                  parent_code=dicelog.SPELL_DAMAGE_RETURN)
        log.describe(e, now=1.0)
        struct.pack_into("<h", m, stalker, 27)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker takes 3 from Fireball, now 27 HP"])
        struct.pack_into("<h", m, stalker, 20)  # long after: not the spell's doing
        self.assertEqual(log.hp_changes(30.0), ["  Mountain Stalker now 20 HP (-7)"])
        struct.pack_into("<h", m, stalker, 25)
        self.assertEqual(log.hp_changes(31.0), ["  Mountain Stalker now 25 HP (+5)"])

    def test_a_fights_end_puts_the_fallen_at_1(self):
        """The game gives each who is down 1 hit point as a fight ends: not the last spell's healing ("Lanthazar
        regains 1 HP from Psychic Crush", 2026-12-27); with the whole party down (lost) nothing is told."""
        log = make_game()
        m = log.guest.mem

        def party(*hp):
            for member, points in enumerate(hp):
                struct.pack_into("<h", m, CREATURES + member * game.CREATURE_SIZE, points)
        party(20, 0, -3)
        log.hp_changes(0.5)
        log._spell_until, log._spell_name = 9.0, "Psychic Crush"
        party(20, 1, 1)
        self.assertEqual(log.hp_changes(1.0), ["  Daaki now 1 HP (+1)", "  Jellybelly now 1 HP (+4)"])
        party(0, 0, 0)
        log.hp_changes(1.5)
        party(1, 1, 1)
        self.assertEqual(log.hp_changes(2.0), [])
        party(1, 1, 9)
        self.assertEqual(log.hp_changes(2.5), ["  Jellybelly regains 8 HP from Psychic Crush, now 9 HP"])

    def test_a_point_that_is_no_regeneration(self):
        """Raised from 0 to 1, or cured of the one point missing at rest: neither is the CON's doing."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        m[stalker + game.CREATURE_ABILITIES + 2] = 20
        struct.pack_into("<h", m, stalker, 0)
        log.hp_changes(0.5)
        struct.pack_into("<h", m, stalker, 1)
        self.assertEqual(log.hp_changes(1.0), ["  Mountain Stalker now 1 HP (+1)"])
        log._spell_until, log._spell_name = 5.0, "Cure Light Wounds"
        combatant = next(c for c, i in log.game.combatants().items() if i == STALKER)
        log._rest_cures[combatant] = ["Cure Light Wounds"]
        struct.pack_into("<h", m, stalker, 2)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker regains 1 HP from Cure Light Wounds, now 2 HP"])

    def test_the_dead_lose_a_rests_points_in_silence(self):
        """An older save's dead companion with 8 HP goes back to 0 (gamepatch.regen_dead, issue 2049): no wound."""
        log = make_game()
        m, dag = log.guest.mem, CREATURES
        struct.pack_into("<h", m, dag, 8)
        m[dag + game.CREATURE_STATUS] = 5
        log.hp_changes(0.5)
        struct.pack_into("<h", m, dag, 0)
        self.assertEqual(log.hp_changes(1.0), [])

    def test_regeneration_over_a_rest(self):
        """The hours of a rest give a CON of 20 its hit points at once, after the sleep's: said as regeneration, and no
        more of them than those hours give (Ulf's "+8", 2026-12-30)."""
        log = make_game()
        m, stalker, clock = log.guest.mem, CREATURES + STALKER * game.CREATURE_SIZE, [600]
        log.game.game_time = lambda: clock[0]
        struct.pack_into("<h", m, stalker, 12)
        m[stalker + game.CREATURE_ABILITIES + 2] = 20
        log.hp_changes(0.5)
        clock[0] += 8 * 3600
        log.hp_changes(1.0)
        struct.pack_into("<h", m, stalker, 20)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker regenerates 8 HP (CON 20), now 20 HP"])
        struct.pack_into("<h", m, stalker, 32)
        self.assertEqual(log.hp_changes(2.0), ["  Mountain Stalker now 32 HP (+12)"])
        struct.pack_into("<h", m, stalker, 36)
        self.assertEqual(log.hp_changes(60.0), ["  Mountain Stalker now 36 HP (+4)"])

    def test_a_cure_of_one_point_is_the_cure_s(self):
        """A Cure Light Wounds that rolls 1, or mends the last point missing, on a CON of 20 or more: the cure's, not
        "regenerates 1 HP (CON 22)" (issue 2015); a tick right after it is the CON's still."""
        log = make_game()
        m, hp = log.guest.mem, 20
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        m[stalker + game.CREATURE_ABILITIES + 2] = 22
        struct.pack_into("<h", m, stalker, hp)
        most = 60
        struct.pack_into("<h", m, SHEETS + STALKER * game.SHEET_SIZE + game.SHEET_MAX_HP, most)
        log.hp_changes(0.5)

        def heals(rolled, now, to):
            if rolled:
                log._cure_due = rolled, now
                log._spell_until, log._spell_name = now + dicelog.SPELL_WINDOW, "Cure Light Wounds"
            struct.pack_into("<h", m, stalker, to)
            return log.hp_changes(now)

        mends, ticks = "regains 1 HP from Cure Light Wounds", "regenerates 1 HP (CON 22)"
        self.assertIn(mends, heals(1, 1.0, 21)[0])
        self.assertIn(ticks, heals(None, 1.5, 22)[0])  # (the cure seen already)
        self.assertIn(ticks, heals(5, 10.0, 23)[0])  # (a cure of 5 not there yet)
        heals(None, 10.5, most - 1)
        self.assertIn(mends, heals(7, 30.0, most)[0])  # (all that was missing)

    def test_regeneration(self):
        """A hit point back by itself, CON 20 or more (the game's own rule): said so."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 20)
        m[stalker + game.CREATURE_ABILITIES + 2] = 22
        log.hp_changes(0.5)
        struct.pack_into("<h", m, stalker, 21)
        self.assertEqual(log.hp_changes(1.0), ["  Mountain Stalker regenerates 1 HP (CON 22), now 21 HP"])
        log._spell_until, log._spell_name = 5.0, "Fire attack (6d6 fire)"  # (just after an attack:
        struct.pack_into("<h", m, stalker, 22)                            #  still the CON's doing)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker regenerates 1 HP (CON 22), now 22 HP"])
        log._spell_until = 0.0
        for hp in (0, 1):  # (from 0 it is Raise Dead, or the waking after a fight)
            struct.pack_into("<h", m, stalker, hp)
            back = log.hp_changes(1.55)
        self.assertEqual(back, ["  Mountain Stalker now 1 HP (+1)"])
        struct.pack_into("<h", m, stalker, 21)
        log.hp_changes(1.6)
        m[stalker + game.CREATURE_ABILITIES + 2] = 19
        struct.pack_into("<h", m, stalker, 22)
        self.assertEqual(log.hp_changes(2.0), ["  Mountain Stalker now 22 HP (+1)"])

    def test_a_hit_during_a_spell_is_not_the_spells(self):
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        log._spell_cast(FIREBALL, 1.0)
        log._hit(STALKER, 12, 1.0)  # a weapon hit logged just before
        struct.pack_into("<h", m, stalker, 12)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker takes 6 from Fireball and 12 from the hit, now 12 HP"])
        log._hit(STALKER, 5, 2.0)
        struct.pack_into("<h", m, stalker, 7)
        self.assertEqual(log.hp_changes(2.0), ["  Mountain Stalker now 7 HP (-5)"])

    def test_a_weapons_power_before_the_other_hands_hit(self):
        """Seen in Wake of the Ravager (2026-12-24): a sword's hit, its Shocking Grasp, then the other hand's hit."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        log._hit(STALKER, 11, 1.0)
        struct.pack_into("<h", m, stalker, 19)
        self.assertEqual(log.hp_changes(1.1), ["  Mountain Stalker now 19 HP (-11)"])
        log._spell_cast(FIREBALL, 1.2)
        log._last_damage = (FIREBALL, 5)
        log._recent_damage.append(log._last_damage)
        log._hit(STALKER, 12, 1.3)
        struct.pack_into("<h", m, stalker, 14)
        self.assertEqual(log.hp_changes(1.4), ["  Mountain Stalker takes 5 from Fireball, now 14 HP"])
        struct.pack_into("<h", m, stalker, 2)
        self.assertEqual(log.hp_changes(1.5), ["  Mountain Stalker now 2 HP (-12)"])

    def test_a_hit_that_takes_no_hp(self):
        """A weapon hit whose target loses no HP (HIT_WAIT on, or at the next round): said so;
        one that takes less than was rolled: how much."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        log._hit(STALKER, 9, 1.0)
        self.assertEqual(log.hp_changes(2.0), [])  # (not yet: the game may not have taken it off)
        self.assertEqual(log.hp_changes(1.0 + dicelog.HIT_WAIT), [])  # (nor now, the same one's turn still)
        log.game.whose_turn = lambda: STALKER
        self.assertEqual(log.hp_changes(1.0 + dicelog.HIT_WAIT),
                         ["  Mountain Stalker takes none of the 9 damage: a protection or resistance took it"])
        log._hit(STALKER, 10, 5.0)
        struct.pack_into("<h", m, stalker, 25)
        self.assertEqual(log.hp_changes(5.5), ["  Mountain Stalker now 25 HP (-5: 5 of the 10 rolled)"])
        log._hit(STALKER, 9, 7.0)  # two hits before the HP is seen: taken one at a time
        log._hit(STALKER, 10, 7.1)
        struct.pack_into("<h", m, stalker, 16)
        self.assertEqual(log.hp_changes(7.2), ["  Mountain Stalker now 16 HP (-9)"])
        struct.pack_into("<h", m, stalker, 6)
        self.assertEqual(log.hp_changes(7.3), ["  Mountain Stalker now 6 HP (-10)"])
        struct.pack_into("<h", m, stalker, 0)
        log._hit(STALKER, 9, 8.0)  # (more than its HP: not resisted)
        self.assertEqual(log.hp_changes(8.1), ["  Mountain Stalker now 0 HP (-6)"])
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(8.2)
        log._hit(STALKER, 4, 9.0)
        self.assertEqual(log.unhurt(6.1, force=True),
                         ["  Mountain Stalker takes none of the 4 damage: a protection or resistance took it"])

    def test_a_hit_passed_over(self):
        """Hits on a creature immune to the first weapon, its HP falling by the second's only: the
        first took none (said, with the reason), the second all of it, the third still to come."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 25)
        log.hp_changes(0.5)
        log._weapon_reason = lambda index: "crushing and pointed weapons can't hurt it"
        for damage in (19, 22, 19):
            log._hit(STALKER, damage, 1.0)
        struct.pack_into("<h", m, stalker, 3)
        self.assertEqual(log.hp_changes(1.2),
                         ["  Mountain Stalker takes none of the 19 damage: crushing and pointed weapons can't hurt it",
                          "  Mountain Stalker now 3 HP (-22)"])
        struct.pack_into("<h", m, stalker, -16)
        self.assertEqual(log.hp_changes(1.3), ["  Mountain Stalker now -16 HP (-19)"])
        self.assertEqual(log.unhurt(1.3 + dicelog.HIT_WAIT, force=True), [])

    def resisted(self, now=1.0):
        """A log in which one member's punch for 8 took none of a creature's 1 HP and the next one's turn has come."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 1)
        log.hp_changes(0.5)
        turn = [1]
        log.game.whose_turn = lambda: turn[0]
        log._hit(STALKER, 8, now)
        self.assertEqual(log.hp_changes(now + 0.02), [])
        turn[0] = 3
        self.assertEqual(log.hp_changes(now + 0.5), [])
        return log, m, stalker

    def test_a_kill_after_a_resisted_hit(self):
        """Issue 2097: a punch that took nothing, then the next member's killing blow within HIT_WAIT: the punch is told
        as that first, so the damage and the kill are the second one's."""
        log, m, stalker = self.resisted()
        log._hit(STALKER, 28, 2.0)
        self.assertEqual(log._last_blow(STALKER, 1), 28)  # (the number over the map: the last blow's alone)
        struct.pack_into("<h", m, stalker, 0)
        told = log.hp_changes(2.1)
        self.assertEqual(told, ["  Mountain Stalker takes none of the 8 damage: a protection or resistance took it",
                                "  Mountain Stalker now 0 HP (-1)"])
        self.assertNotIn(STALKER, log._hits)
        tally = fighttally.FightTally({"Terrannus", "Gerakis"}.__contains__)
        tally.feed(["Round 1: Terrannus 31", "  Terrannus hits Mountain Stalker for 8: 1d1 = [1]",
                    "  Gerakis hits Mountain Stalker for 28: 1d12 = [7]", *told, "Mountain Stalker is killed"])
        self.assertEqual(tally.end()[1:], ["    Gerakis: 1 dealt, 1 kill"])

    def test_a_spells_kill_after_a_resisted_hit(self):
        log, m, stalker = self.resisted()
        log._spell_cast(FIREBALL, 2.0)
        struct.pack_into("<h", m, stalker, 0)
        told = log.hp_changes(2.1)
        self.assertIn("takes none of the 8 damage", told[0])
        self.assertIn("takes 1 from Fireball", told[1])

    def test_an_earlier_hit_taken_late(self):
        """With no later hit, a fall is the waiting hit's, its turn passed or not (a slow game); nor are two hits seen in
        one fall, with no look between them, the last one's alone."""
        log, m, stalker = self.resisted()
        struct.pack_into("<h", m, stalker, 0)
        self.assertEqual(log.hp_changes(2.1), ["  Mountain Stalker now 0 HP (-1)"])
        struct.pack_into("<h", m, stalker, 20)
        log.hp_changes(3.0)
        log._hit(STALKER, 8, 4.0)
        log.game.whose_turn = lambda: 5
        log._hit(STALKER, 28, 4.0)
        struct.pack_into("<h", m, stalker, 0)
        self.assertEqual(log.hp_changes(4.1), ["  Mountain Stalker now 0 HP (-20)"])

    def test_stoneskin_stopped_blow(self):
        """A Stoneskin charge used just after a hit: the blow stopped, its roll taken off the hits, so
        a riding power's damage (the Rampager's 20 acid) is not read as so much from the hit; no
        "takes none" later for it. A charge with no hit just before is the plain line."""
        log = make_game()
        log.game.combatant_creature = lambda c: STALKER
        log._hit(STALKER, 8, 1.0)
        self.assertTrue(log._stoneskin_stopped(5, 1.1))
        self.assertNotIn(STALKER, log._hits)
        self.assertEqual(log.unhurt(1.1 + dicelog.HIT_WAIT, force=True), [])
        self.assertFalse(log._stoneskin_stopped(5, 1.2))
        log._hit(STALKER, 8, 2.0)
        self.assertFalse(log._stoneskin_stopped(5, 2.0 + dicelog.HIT_WAIT))

    def test_reduced_hits_with_the_smaller_roll_first(self):
        log = make_game()
        log._weapon_reason = lambda index: "non-magical weapons do half"
        log._hit(STALKER, 6, 1.0)
        log._hit(STALKER, 8, 1.1)
        self.assertEqual(log._hits_seen(STALKER, 7, 4),
                         (7, ": 7 of the 14 rolled, non-magical weapons do half", []))
        self.assertNotIn(STALKER, log._hits)

    def test_reduced_hits_seen_together(self):
        """Two hits on a creature that halves weapons, seen as one fall of HP: both of them, and
        no "takes none" later for the second."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        log._weapon_reason = lambda index: "non-magical weapons do half"
        log._hit(STALKER, 8, 1.0)
        log._hit(STALKER, 6, 1.1)
        struct.pack_into("<h", m, stalker, 23)
        self.assertEqual(log.hp_changes(1.2),
                         ["  Mountain Stalker now 23 HP (-7: 7 of the 14 rolled, non-magical weapons do half)"])
        self.assertEqual(log.unhurt(1.2 + dicelog.HIT_WAIT, force=True), [])

    def test_modifiers_name_the_effects_that_count(self):
        log = make_game()
        set_effects(log, [(0x29, 0, 7), (0x29, 0, 58)])  # Blessed (saves), Displacement (AC only)
        log.describe(self.save_roll(log, 7))
        self.assertTrue(log.describe(self.probe(8))[0].endswith(
            "d20 = 7 +1 Blessed = 8, needs 14 (40% to save) -> failed"))
        log.describe(self.save_roll(log, 7))  # something the log can't account for
        self.assertTrue(log.describe(self.probe(10))[0].endswith(
            "d20 = 7 +1 Blessed +2 other = 10, needs 14 (50% to save) -> failed"))

    def test_modifiers_by_damage_kind_and_con(self):
        log = make_game()
        set_effects(log, [(0x29, 0, 40), (0x29, 0, 7)])  # Prot Fire, Blessed
        log.describe(self.save_roll(log, 7, spell=FIREBALL))
        self.assertEqual(log.describe(self.probe(11, needed=15, spell=FIREBALL)),
                         ["Mountain Stalker's saving throw vs Fireball from Dag (spell): d20 = 7 +1 Blessed +3 Prot Fire "
                          "= 11, needs 15 (50% to save) -> failed"])
        # paralysis/poison/death: a dwarf's CON, the racial bonus only (AD&D's, RULE_CON: not the
        # game's CON table on top of it)
        m = log.guest.mem
        m[SHEETS + STALKER * game.SHEET_SIZE + game.SHEET_RACE] = game.DWARF
        m[CREATURES + STALKER * game.CREATURE_SIZE + game.CREATURE_ABILITIES + 2] = 19
        m[DS * 16 + game.SAVE_CON + 19] = 1
        self.assertEqual(log.game.save_modifiers(0x29, 0, HOLD_PERSON, game.PPD_SAVE),
                         [(1, "Blessed"), (5, "dwarf CON 19")])

    def test_npp_save_named(self):
        """Negative Plane Protection's save, which DSCLOG makes (NS_NPP) as against Vampiric Touch's
        record (27h) with a save allowed: named the protection's when the save's way back is in
        DSCLOG's segment, its d20 and its probe both; one against 27h from the game's code isn't."""
        log = make_game()
        log.game.spell_name = lambda spell: {game.NPP_SAVE_RECORD: "Negative Plane Protection"}.get(spell, f"spell {spell}")
        ours = TSR_SEG - 0x10000  # (DSCLOG's segment, as words() packs it: signed)
        roll = self.save_roll(log, 13, spell=game.NPP_TOUCH)
        roll.parent = words(0x1234, ours, 0x29, 0, game.NPP_TOUCH)
        self.assertEqual(log.describe(roll, now=1.0), [])
        probe = entry((14 << 8) | 15, frame=words(0x1234, ours, 0x29, 0, game.NPP_TOUCH),
                      locals_=locals_at(0x10, m6=5), kind=KIND_SAVE, bp=0xFD00)
        line, = log.describe(probe)
        self.assertIn("saving throw vs Negative Plane Protection from Dag", line)
        probe = entry((14 << 8) | 15, frame=words(0x1234, 0x0598, 0x29, 0, game.NPP_TOUCH),
                      locals_=locals_at(0x10, m6=5), kind=KIND_SAVE, bp=0xFD00)
        line, = log.describe(probe)
        self.assertIn("saving throw vs spell 39 from Dag", line)

    def test_natural_20(self):
        """A natural 20 goes on to the probe (gamepatch's save_natural): it saves (DSCLOG's SAVE_SUM made
        the total the number needed), unless the save can't be made (the -100's)."""
        log = make_game()
        self.assertEqual(log.describe(self.save_roll(log, 20)), [])
        self.assertEqual(log.describe(self.probe(14)),
                         ["Mountain Stalker's saving throw vs Hold Person from Dag (spell): d20 = 20 (natural 20) -> saved"])
        self.assertEqual(log.describe(self.save_roll(log, 20)), [])
        self.assertEqual(log.describe(self.probe(-79 & 0xFF)),
                         ["Mountain Stalker's saving throw vs Hold Person from Dag (spell): none allowed (cannot "
                          "save, even on a natural 20) -> failed"])

    def test_magic_resistance(self):
        log = make_game()
        log.describe(self.magic_resistance(40))
        self.assertEqual(log.describe(self.save_roll(log, 20, spell=FIREBALL))[:-1], [])  # none: no line
        sheet = SHEETS + 3 * game.SHEET_SIZE
        struct.pack_into("<H", log.guest.mem, CREATURES + STALKER * game.CREATURE_SIZE + game.CREATURE_SHEET_INDEX, 3)
        log.guest.mem[sheet + game.SHEET_MAGIC_RESISTANCE] = 50
        self.assertEqual(log.describe(self.magic_resistance(60)), [])
        self.assertEqual(log.describe(self.save_roll(log, 20, spell=FIREBALL))[0],
                         "Mountain Stalker magic resistance 50% vs Fireball: d100 = 60 -> not resisted")
        log.describe(self.magic_resistance(40), now=1.0)  # resisted: no saving throw follows
        self.assertEqual(log.flush(2.5),
                         ["Mountain Stalker magic resistance 50% vs Fireball: d100 = 40 -> resisted"])

    def test_magic_resistance_names_the_barrier(self):
        """Prismatic Sphere casts Prismatic Wall's spell: the resistance line said Wall and the save after it Sphere (#1939)."""
        log = make_game()
        log.game.magic_resistance = lambda target: 25
        log.game.barrier = lambda spell, target: 109 if (spell, target) == (100, 0x29) else spell
        log.game.spell_name = {100: "Prismatic Wall", 109: "Prismatic Sphere"}.get
        self.assertIn("magic resistance 25% vs Prismatic Sphere: d100 = 51 -> not resisted", log._magic_resistance(0x29, 100, 51)[0])
        self.assertIn("vs Prismatic Wall:", log._magic_resistance(0x2A, 100, 51)[0])

    def test_magic_resistance_at_its_number(self):
        """A roll equal to the number resists, as in the games (gamepatch and ravager "resist_equal")."""
        for percent, roll, end in ((50, 50, "resisted"), (50, 51, "not resisted"), (100, 100, "resisted")):
            log = make_game()
            log.game.magic_resistance = lambda target: percent
            self.assertIn(f": d100 = {roll} -> {end}", log._magic_resistance(0x29, FIREBALL, roll)[0])

    def test_amulet_of_magic_resistance(self):
        """The Amulet of Magic Resistance at the target's neck: its 15% in the line (AMULET_MR)."""
        log = make_game()
        log.game.wears_type = lambda creature, item_type, slot: item_type == game.MR_AMULET_TYPE \
            and slot == game.EQUIP_SLOTS.index("neck")
        log.describe(self.magic_resistance(10), now=1.0)
        self.assertEqual(log.flush(2.5), ["Mountain Stalker magic resistance 15% (+15 Amulet of Magic Resistance) "
                                          "vs Fireball: d100 = 10 -> resisted"])

    def test_look_shows_the_resistance_spells_meet(self):
        """Look said the sheet's 25% while spells met 40%, the amulet's 15 counted (issue 1961); Lower Resistance's too. Mind
        Bar's 75 is against some spells alone, so Look's number leaves it out."""
        log = make_game()
        log.game.magic_resistance = lambda target: 25
        self.assertEqual(resistance.against(log.game, 0x29)[0], 25)
        log.game.wears_type = lambda creature, item_type, slot: item_type == game.MR_AMULET_TYPE \
            and slot == game.EQUIP_SLOTS.index("neck")
        self.assertEqual(resistance.against(log.game, 0x29)[0], 40)
        self.assertIn("magic resistance 40% (+15 Amulet", log._magic_resistance(0x29, FIREBALL, 22)[0])
        log.game.spells_manual = lambda: True
        log.game.effect_amount = lambda owner, effect: 5
        set_effects(log, [(0x29, 0, game.LOW_RESISTANCE_EFFECT), (0x29, 0, game.MIND_BAR_EFFECT)])
        self.assertEqual(resistance.against(log.game, 0x29)[0], 5)
        m = log.guest.mem  # (and the box itself, asked for as the game does)
        struct.pack_into("<hH", m, CREATURES + STALKER * game.CREATURE_SIZE, 38, STALKER)
        struct.pack_into("<H", m, HDR + dicelog.TSR_HDR_OFF, 0)
        struct.pack_into("<HH", m, HDR + dicelog.TSR_LOOK_OFF, 0x300, 0x500)
        struct.pack_into("<H", m, HDR + dicelog.TSR_TAIL_SEG, (HDR + 0x2000) // 16)
        struct.pack_into("<H", m, HDR + dicelog.TSR_LOOK_SEQ, 1)
        struct.pack_into("<H", m, HDR + dicelog.TSR_LOOK_WHO, 0x29)
        self.assertIn("magic resistance 5%", log._answer_look()[0])
        self.assertTrue(bytes(m[HDR + 0x300:HDR + 0x340]).startswith(b"\x01MR 5|"))

    def test_dice_without_a_spell_are_shown_after_a_while(self):
        log = make_game()
        log.describe(entry(raw_for(3, 8), dicelog.DICE_SITE, words(0, 0, 1, 8)), now=5.0)
        log.describe(entry(raw_for(1, 1), dicelog.DICE_SITE, words(0, 0, 1, 1)), now=5.0)  # 1d1: not a roll
        self.assertEqual(log.flush(5.5), [])
        self.assertEqual(log.flush(6.1), ["Dice: 1d8 = [3] = 3"])


class OtherTests(unittest.TestCase):
    def test_items_still(self):
        """The item lists are changed only while the game's free lists stay as they are (not as
        START GAME builds them afresh)."""
        from unittest import mock
        from dsloader import ring
        log = make_game()
        m = log.guest.mem
        self.assertTrue(log._items_still())

        def sleep(seconds):  # (the game takes an item record meanwhile)
            at = DS * 16 + ring.FREE_ITEMS
            struct.pack_into("<H", m, at, struct.unpack_from("<H", m, at)[0] + 1)
        with mock.patch("dsloader.dicelog.time.sleep", sleep):
            self.assertFalse(log._items_still())
            with mock.patch("dsloader.weaponchoice.class_gear") as gear, \
                    mock.patch("dsloader.names.update", lambda *a: True):
                log.rules |= game.RULE_RESTRICT
                log._arena_ring(1e9)
                gear.assert_not_called()

    def test_ac_probe_remembers_the_ac(self):
        log = make_game()
        self.assertEqual(log.describe(entry(-2, frame=words(0, 0, 0x29, 0), kind=KIND_AC)), [])
        self.assertEqual(log.last_ac, {STALKER: -2})

    def test_effects_that_start_and_end(self):
        log = make_game()
        set_effects(log, [(0, 0, 46)])
        self.assertEqual(log.effect_changes(10.0), [])  # what was active before is not news
        set_effects(log, [(0, 0, 46), (0, 2, 7), (1, 2, 7)])
        self.assertEqual(log.effect_changes(20.0),
                         ["Jellybelly gives Blessed to Dag, Daaki: +1 to hit, +1 on saves"])
        set_effects(log, [(0, 0, 46)])
        self.assertEqual(log.effect_changes(21.0), ["Blessed ends on Dag, Daaki"])

    def test_flesh_armor_names_its_ac(self):
        log = make_game()
        set_effects(log, [])
        log.effect_changes(10.0)
        log.game.flesh_armor_strength = lambda creature: 7
        set_effects(log, [(0, 0, game.EFFECT_FLESH_ARMOR)])
        self.assertEqual(log.effect_changes(20.0), ["Flesh Armor on Dag: AC 3, unless the armor is better"])

    def test_a_scripts_effect_has_no_giver(self):
        """A script's own effect (Matthias's tome: no spell, -1, and the number 0 as its caster) isn't put down to
        the first member, as a spell's of that member's is (2026-12-27)."""
        log = make_game()
        set_effects(log, [])
        log.effect_changes(10.0)
        set_effects(log, [(1, 0, 34, -1, 0), (2, 0, 34, HOLD_PERSON, 0)])
        rule = ": loses its turns, can't move, fails every saving throw"
        self.assertEqual(log.effect_changes(20.0), [f"Paralyzed on Daaki{rule}", f"Dag gives Paralyzed to Jellybelly{rule}"])

    def test_a_scripts_other_number_is_no_giver(self):
        """The scripts also hand the number 1 (Matthias's Blinking and his missile immunity in Wake), the second
        member's; that member's own spell still names them (issue 2004)."""
        log = make_game()
        set_effects(log, [])
        log.effect_changes(10.0)
        set_effects(log, [(2, 1, 34, -1, 0), (0, 1, 34, HOLD_PERSON, 0)])
        rule = ": loses its turns, can't move, fails every saving throw"
        self.assertEqual(log.effect_changes(20.0), [f"Paralyzed on Jellybelly{rule}", f"Daaki gives Paralyzed to Dag{rule}"])

    def test_healing_at_rest_named_by_whom_it_was_cast_on(self):
        """Several cures cast at a rest before the hit points are read: each one's healing by the spells cast on
        them, not by the last one cast (2026-12-27)."""
        log = make_game()
        log.hp_changes(0.0)
        cast = lambda target, spell: log.describe(entry(dicelog.REST_CAST, frame=words(0, 0, 0, target, spell, 1, 2, 0),
                                                        kind=dicelog.KIND_REST), 1.0)
        spells = [log.game.spell_name(s) for s in (71, 72, 73)]
        cast(1, 73), cast(2, 72), cast(2, 71)
        for member in (1, 2):
            at = CREATURES + member * game.CREATURE_SIZE
            struct.pack_into("<h", log.guest.mem, at, struct.unpack_from("<h", log.guest.mem, at)[0] + 5)
        lines = log.hp_changes(2.0)
        self.assertEqual(len(lines), 2)
        self.assertIn(f"regains 5 HP from {spells[2]}, ", lines[0])
        self.assertIn(f"regains 5 HP from {spells[1]} and {spells[0]}, ", lines[1])
        cast(1, 73)
        log.hp_changes(60.0)
        self.assertEqual(log._rest_cures, {})  # (none left for a later healing)
        # ... nor by the last one whose dice are seen (2026-12-28: a Heal's 57 points "from Cure Light Wounds")
        cast(1, 73), cast(2, 71)
        log._spell_cast(71, 1.5)
        for member in (1, 2):
            at = CREATURES + member * game.CREATURE_SIZE
            struct.pack_into("<h", log.guest.mem, at, struct.unpack_from("<h", log.guest.mem, at)[0] + 5)
        lines = log.hp_changes(2.0)
        self.assertIn(f"regains 5 HP from {spells[2]}, ", lines[0])
        self.assertIn(f"regains 5 HP from {spells[0]}, ", lines[1])
        cast(1, 73)
        log._spell_cast(72, 3.0)  # (another spell, not the rest's)
        self.assertEqual(log._rest_cures, {})

    def test_an_effect_put_on_again_takes_the_old_ones_place(self):
        """The game puts an effect on a creature that has it by taking the old record out and adding
        a new one (a new handle, the new spell's time): said as the new one in the old one's place,
        not as an end (logs/2026-11-20-paralyzed-ends-oddity.md: Rainbow Pattern over a hold)."""
        log = make_game()
        set_effects(log, [(0, 0, 46), (1, 1, 34, 0, 200), (2, 2, 7)])
        self.assertEqual(log.effect_changes(10.0), [])
        set_effects(log, [(0, 0, 46), (1, 1, 34, 50, 0), (2, 2, 7), (2, 2, 34, 50, 0)])  # (Rainbow Pattern)
        self.assertEqual(log.effect_changes(20.0), [
            "Paralyzed on Daaki, in place of the one it had: loses its turns, can't move, fails every saving throw",
            "Paralyzed on Jellybelly: loses its turns, can't move, fails every saving throw"])
        set_effects(log, [(0, 0, 46), (1, 0, 34, 31, 0), (2, 2, 7), (2, 0, 34, 31, 1)])  # (Hold Person by Dag)
        self.assertEqual(log.effect_changes(30.0), [
            "Dag gives Paralyzed to Daaki, Jellybelly, in place of the ones they had: loses its turns, "
            "can't move, fails every saving throw"])
        set_effects(log, [(0, 0, 46), (2, 2, 7)])  # (the time up: a real end)
        self.assertEqual(log.effect_changes(40.0), ["Paralyzed ends on Daaki, Jellybelly"])

    def test_recast_detected_when_the_effect_record_is_reused(self):
        log = make_game()
        set_clock(log, 600)
        set_effects(log, [(1, 0, 34, HOLD_PERSON, 0)])
        set_effect_deadlines(log, [(1200, 1, 0), (900, 2, 0)])
        self.assertEqual(log.effect_changes(10.0), [])

        set_clock(log, 660)
        set_effect_deadlines(log, [(1200, 1, 0), (960, 2, 0)])
        self.assertEqual(log.effect_changes(11.0), [])
        replacement = ["Dag gives Paralyzed to Daaki, in place of the one it had: "
                       "loses its turns, can't move, fails every saving throw"]
        for now, due in ((20.0, 1500), (22.0, 1080)):
            set_effect_deadlines(log, [(due, 1, 0)])
            self.assertEqual(log.effect_changes(now), replacement)
            self.assertEqual(log.effect_changes(now + 1), [])

        set_effects(log, [])
        set_effect_deadlines(log, [])
        self.assertEqual(log.effect_changes(24.0), ["Paralyzed ends on Daaki"])

    def test_timer_appearing_or_temporarily_missing_does_not_repeat_an_effect(self):
        log = make_game()
        set_clock(log, 600)
        set_effects(log, [(1, 0, game.HASTED_EFFECT, 45, 0)])
        self.assertEqual(log.effect_changes(10.0), [])
        with mock.patch.object(dicelog.aging, "hasted") as hasted:
            for now, events in ((11.0, [(1200, 1, 0)]), (12.0, []), (13.0, [(1200, 1, 0)])):
                set_effect_deadlines(log, events)
                self.assertEqual(log.effect_changes(now), [])
            set_effect_deadlines(log, [])
            self.assertEqual(log.effect_changes(14.0), [])
            set_effect_deadlines(log, [(1500, 1, 0)])
            self.assertIn("in place of the one it had", log.effect_changes(15.0)[0])
            hasted.assert_not_called()

    def test_timer_read_during_record_replacement_waits_for_the_new_record(self):
        log = make_game()
        set_clock(log, 600)
        set_effects(log, [(1, 0, 34, HOLD_PERSON, 0)])
        set_effect_deadlines(log, [(1200, 1, 0)])
        self.assertEqual(log.effect_changes(10.0), [])
        read_deadlines = log.game.effect_deadlines

        def replace():
            set_effects(log, [(1, 2, 34, HOLD_PERSON, 0)])
            set_effect_deadlines(log, [(1500, 1, 0)])
            return read_deadlines()

        with mock.patch.object(log.game, "effect_deadlines", side_effect=replace):
            self.assertEqual(log.effect_changes(20.0), [])
        self.assertEqual(log.effect_changes(21.0), [
            "Jellybelly gives Paralyzed to Daaki, in place of the one it had: "
            "loses its turns, can't move, fails every saving throw"])

    def test_loading_reestablishes_the_effect_deadline(self):
        log = make_game()
        set_clock(log, 660)
        set_effects(log, [(1, 0, 34, HOLD_PERSON, 0)])
        set_effect_deadlines(log, [(1260, 1, 0)])
        self.assertEqual(log.effect_changes(10.0), [])

        set_clock(log, 600)
        set_effect_deadlines(log, [(1200, 1, 0)])
        self.assertEqual(log.effect_changes(11.0), [])
        self.assertEqual(log.effect_changes(12.0 + dicelog.LOAD_SETTLE), [])

    def test_effects_of_a_loaded_game_are_not_news(self):
        log = make_game()
        self.assertEqual(log.effect_changes(10.0), [])
        name = CREATURES + game.CREATURE_NAME
        log.guest.mem[name:name + 3] = b"Tom"  # another party: a game was loaded
        set_effects(log, [(0, 0, 63)])
        self.assertEqual(log.effect_changes(20.0), [])
        set_effects(log, [(0, 0, 63), (1, 0, 63)])  # the load settles over a moment
        self.assertEqual(log.effect_changes(20.0 + dicelog.LOAD_SETTLE / 2), [])
        set_effects(log, [(0, 0, 63), (1, 0, 63), (2, 0, 7)])
        self.assertEqual(log.effect_changes(30.0), ["Tom gives Blessed to Jellybelly: +1 to hit, +1 on saves"])

    def test_stats_answered_in_background(self):
        """DSCLOG's request for fresh STATS (the game stands still till it's answered) is answered
        by the stats thread, without the main loop's pass; closing the log stops the thread."""
        log = make_game()
        m = log.guest.mem
        struct.pack_into("<HH", m, HDR + dicelog.TSR_STATS_REQ, 5, 4)
        answered = threading.Event()
        answer = log._answer_stats

        def answer_and_tell():  # (the thread looks the method up on each pass: this one tells the test)
            answer()
            if struct.unpack_from("<H", m, HDR + dicelog.TSR_STATS_REPLY)[0] == 5:
                answered.set()
        log._answer_stats = answer_and_tell
        log.answer_stats_in_background()
        self.addCleanup(log.close)
        self.assertTrue(answered.wait(30))  # (30 s only a guard against a hang)
        self.assertEqual(struct.unpack_from("<H", m, HDR + dicelog.TSR_STATS_REPLY)[0], 5)
        log.close()
        log._stats_thread.join(30)
        self.assertFalse(log._stats_thread.is_alive())

    def test_stats_thread_idles_while_unattached(self):
        """No game attached (no DSCLOG header): the stats thread takes its idle step between looks,
        not one every millisecond (_answer_stats returned without raising, so the idle step, only
        for an error, never applied)."""
        from unittest import mock
        log = make_game()
        log.tsr_hdr = None
        self.assertFalse(log._answer_stats())
        steps = []
        looked = threading.Event()

        def wait(step):  # (the stop event's wait: the step asked for noted, two looks then stop)
            steps.append(step)
            if len(steps) >= 3:
                looked.set()
                return True
            return False
        with mock.patch.object(log._stats_stop, "wait", side_effect=wait):
            log.answer_stats_in_background()
            self.assertTrue(looked.wait(30))
            log._stats_thread.join(30)
        self.assertEqual(steps, [dicelog.STATS_ANSWER_STEP, dicelog.STATS_ANSWER_IDLE, dicelog.STATS_ANSWER_IDLE])
        log = make_game()  # (attached: a look every millisecond)
        self.assertTrue(log._answer_stats())

    def test_attach_needs_the_patched_game(self):
        log = make_game()
        m = log.guest.mem
        m[HDR:HDR + 8] = dicelog.HDR_SIG
        m[DS * 16 + game.BORLAND_SIG_OFFSET:DS * 16 + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = \
            game.BORLAND_SIG
        m[log.rand_addr:log.rand_addr + 2] = b"\x8b\xec"  # (the plain game's rand())
        fresh = DiceLog(log.guest)
        with self.assertRaisesRegex(dicelog.DiceLogError, "without the dice log"):
            fresh.attach()
        m[log.rand_addr:log.rand_addr + 2] = dicelog.RAND_PATCHED
        self.assertEqual(fresh.attach(), "Dice log attached.")
        self.assertTrue(fresh.still_patched())
        m[log.rand_addr] = 0x8B  # the game was restarted without it
        self.assertFalse(fresh.still_patched())

    def test_each_step_lets_the_game_go(self):
        """Each step of a pass a block of writes: the item gate let go after it (itemgate.release),
        whatever it gave or raised, not held (DOSBox paused) to the pass's end."""
        from unittest import mock
        log = make_game()
        with mock.patch.object(dicelog.itemgate, "release") as release:
            log._step(lambda: ["a line"])
            log._step(lambda: (_ for _ in ()).throw(dicelog.itemgate.ItemsBusy("busy")))
            log._step(lambda: (_ for _ in ()).throw(KeyError("x")))
        self.assertEqual(release.call_count, 3)

    def test_no_pass_after_the_game_restarts(self):
        """The game restarted inside the same DOSBox (its rand() plain, or DSCLOG's header gone):
        no pass, and the stats thread writes nothing, before the callers attach again (passes
        through the old data segment and header went on for a couple of seconds)."""
        log = make_game()
        m = log.guest.mem
        m[log.rand_addr] = 0x8B
        log._records_now = lambda: self.fail("a pass made")
        self.assertEqual(log.lines(), [])
        m[log.rand_addr] = 0xCD
        m[HDR] = 0
        self.assertEqual(log.lines(), [])
        log._beat_at, beat = 0.0, bytes(m[HDR + dicelog.TSR_LOADER_BEAT:HDR + dicelog.TSR_LOADER_BEAT + 2])
        m[0x46C:0x46E] = b"\x34\x12"
        log._answer_stats()
        self.assertEqual(bytes(m[HDR + dicelog.TSR_LOADER_BEAT:HDR + dicelog.TSR_LOADER_BEAT + 2]), beat)

    def test_ability_check(self):
        log = make_game()
        rec = CREATURES + 1 * game.CREATURE_SIZE  # Daaki
        log.guest.mem[rec + game.CREATURE_ABILITIES + 1] = 16  # DEX
        seg, off = dicelog.CHECK_MODS
        log.guest.mem[(LOAD_SEG + seg) * 16 + off + 3] = 0xFE  # -2
        e = entry(raw_for(14, 20), dicelog.CHECK_SITE, words(0, 0, 1, 3, 1))
        self.assertEqual(log.describe(e), ["Daaki DEX check: d20 = 14, needs 14 or less (DEX 16 -2) -> success"])

    def test_thief_skill(self):
        """Dag as a 4th level half-giant thief with DEX 16 opening a lock with a -10 for this lock
        (AD&D's 37 for the level, +5 for DEX): the chance was 24, so 8 went on armour."""
        log = make_game()
        m = log.guest.mem
        sheet = SHEETS
        m[sheet + game.SHEET_CLASSES + 1], m[sheet + game.SHEET_LEVELS + 1] = game.THIEF, 4
        m[CREATURES + game.CREATURE_ABILITIES + 1] = 16
        e = entry(1223, dicelog.PERCENT_SITE, words(0, 0, 0, 1, 0, -10), locals_=locals_at(0x10, m2=24))
        self.assertEqual(log.describe(e), ["Dag tries to open locks: d100 = 24, needs 24 or less -> success",
                                           "    open locks 24 = 37 thief level 4 + 5 DEX 16 - 10 this attempt "
                                           "- 8 equipment"])
        # an effect (Blind, Afraid...) takes 1000 off
        e = entry(1223, dicelog.PERCENT_SITE, words(0, 0, 0, 1, 0, 0), locals_=locals_at(0x10, m2=-961))
        self.assertEqual(log.describe(e), ["Dag tries to open locks: d100 = 24 -> failure (an effect stops it)"])

    def test_thief_skill_at_most(self):
        """With RULE_THIEF_TABLE DSCLOG keeps the chance to 95: the parts above it are shown
        with "(at most 95)", not as an equipment penalty."""
        log = make_game()
        m = log.guest.mem
        m[SHEETS + game.SHEET_CLASSES + 1], m[SHEETS + game.SHEET_LEVELS + 1] = game.THIEF, 13
        m[CREATURES + game.CREATURE_ABILITIES + 1] = 22
        log.game.rules = game.RULE_THIEF_TABLE
        e = entry(1223, dicelog.PERCENT_SITE, words(0, 0, 0, 3, 0, 0), locals_=locals_at(0x10, m2=95))
        self.assertEqual(log.describe(e), ["Dag tries to move silently: d100 = 24, needs 95 or less -> success",
                                           "    move silently 95 = 99 thief level 13 + 30 DEX 22 (at most 95)"])

    def test_generic_shapes_when_showing_everything(self):
        log = make_game()
        d10 = bytes.fromhex("660fbfc0666bc00a66bb00800000669966f7fb40")
        range200 = bytes.fromhex("660fbfc06669c0c800000066bb00800000669966f7fb")
        self.assertEqual(log.describe(entry(raw_for(7, 10), d10)), [])
        self.assertEqual(log.describe(entry(raw_for(7, 10), d10), show_all=True), ["d10 = 7  (at 5000:0010)"])
        self.assertEqual(log.describe(entry(100 * 0x8000 // 200 + 1, range200), show_all=True),
                         ["0-199 = 100  (at 5000:0010)"])

    def test_generic_pick_sized_by_a_local_when_showing_everything(self):
        """A pick among N where N is a local of the caller (movsx edx, word [bp-2]; the displacement
        is a signed byte): Shattered Lands has one such site (file 57FC6h), the sequel two (5C507h
        with [bp-2], 5F489h with [bp-4]). The line read "rand() = raw"; an argument ([bp+6]) reads
        as before ([bp+8] is the general dice routine's own site, DICE_SITE)."""
        log = make_game()

        def pick(displacement):
            return (bytes.fromhex("660fbfc0660fbf56") + bytes([displacement])
                    + bytes.fromhex("660fafc266bb00800000669966f7fb"))
        raw = raw_for(4, 6)  # (the fourth of six: index 3)
        self.assertEqual(log.describe(entry(raw, pick(0xFE), locals_=locals_at(0x10, m2=6)), show_all=True),
                         ["0-5 = 3  (at 5000:0010)"])
        self.assertEqual(log.describe(entry(raw, pick(0xFC), locals_=locals_at(0x10, m2=99, m4=6)), show_all=True),
                         ["0-5 = 3  (at 5000:0010)"])
        self.assertEqual(log.describe(entry(raw, pick(0x06), words(0, 0, 6), locals_=locals_at(0x10, m2=99)),
                                      show_all=True), ["0-5 = 3  (at 5000:0010)"])
        # (a local the entry does not carry, [bp-12h], or an empty list: the raw number, as before)
        self.assertEqual(log.describe(entry(raw, pick(0xEE), locals_=locals_at(0x10, m2=6)), show_all=True),
                         [f"rand() = {raw}  (at 5000:0010)"])
        self.assertEqual(log.describe(entry(raw, pick(0xFE), locals_=locals_at(0x10, m2=0)), show_all=True),
                         [f"rand() = {raw}  (at 5000:0010)"])

    def test_poll_returns_new_entries_in_order_and_counts_missed_ones(self):
        log = make_game()
        nent, esize, ring = 4, Entry.SIZE, 0x100
        log.last_seq = 0
        struct.pack_into("<5H", log.guest.mem, HDR + 8, 6, 2, nent, esize, ring)
        struct.pack_into("<H", log.guest.mem, HDR + 20, 0)
        struct.pack_into("<H", log.guest.mem, HDR + dicelog.TSR_RING_SEG, HDR // 16)  # (the ring's segment)
        for seq in (3, 4, 5, 6):  # 1 and 2 were overwritten
            struct.pack_into("<H", log.guest.mem, HDR + ring + ((seq - 1) % nent) * esize, seq)
        # (3 is in slot 2, the one DSCLOG writes next: it may be being written over as the ring is
        # read, so it is lost with 1 and 2)
        self.assertEqual([e.seq for e in log.poll()], [4, 5, 6])
        self.assertEqual(log.missed, 3)
        self.assertEqual(log.poll(), [])


class ManualGroup3Tests(unittest.TestCase):
    """Group 3 of the spells and psionics as the manual describes them (gamepatch.SPELLS_MANUAL; told
    by Stinking Cloud's record's dice, game.spells_manual): the dice log's lines."""

    def make(self, manual=True):
        log = make_game()
        record = lambda spell: (LOAD_SEG + game.SPELLS_SEG) * 16 + game.SPELLS_OFF - 0x10 + spell * game.SPELL_SIZE
        log.guest.mem[record(game.STINKING_CLOUD) + 4] = 0x41 if manual else 0x61
        self.record = record
        return log

    def amount(self, log, index, value):
        base = (LOAD_SEG + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
        struct.pack_into("<b", log.guest.mem, base + index * 10 + 9, value)

    def test_strength_by_class(self):
        """STRENGTH_SITE's dice: the class named when the die is the one it gives (Dag a fighter: 1d8)."""
        for manual, sides, want in ((True, 8, " (fighter)"), (True, 6, ""), (False, 8, "")):
            log = self.make(manual)
            e = entry(raw_for(6, sides), dicelog.DICE_SITE, words(0, 0, 1, sides), words(0, 0, 0, 0, 0, 0, 23),
                      parent_code=dicelog.STRENGTH_ROLL_RETURN)
            self.assertEqual(log.describe(e)[0].split(": ", 1)[1],
                             f"1d{sides} = 6{want} -> Dag's STR +6 while it lasts (at most 24)")

    def test_lower_resistance(self):
        """Low Resistance on the target: 30 + its amount (the cast's level) off, not halved; a Lower
        Resistance being cast: 30 + its level, the bigger of the two; without the switch, halved, and
        the cast's own 30 + level (the game's 7A518h)."""
        sheet = SHEETS + 3 * game.SHEET_SIZE
        def line(manual, effect, spell, level=9):
            log = self.make(manual)
            struct.pack_into("<H", log.guest.mem, CREATURES + STALKER * game.CREATURE_SIZE + game.CREATURE_SHEET_INDEX, 3)
            log.guest.mem[sheet + game.SHEET_MAGIC_RESISTANCE] = 80
            set_effects(log, [(0x29, 0, game.LOW_RESISTANCE_EFFECT)] if effect else [])
            self.amount(log, 0, 12)
            e = entry(raw_for(20, 100), dicelog.DICE_SITE, words(0, 0, 1, 100), words(0, 0, 0x29, spell, level),
                      parent_code=dicelog.RESISTANCE_ROLL_RETURN)
            return log.describe(e)[0].split(" vs ")[0]
        self.assertEqual(line(True, True, FIREBALL), "Mountain Stalker magic resistance 38% (-42 Lower Resistance on it, level 12)")
        self.assertEqual(line(True, True, 64, 15), "Mountain Stalker magic resistance 35% (-45 this Lower Resistance, level 15)")
        self.assertEqual(line(True, False, FIREBALL), "Mountain Stalker magic resistance 80%")
        self.assertEqual(line(False, True, FIREBALL), "Mountain Stalker magic resistance 40% (halved by Lower Resistance)")
        self.assertEqual(line(False, False, 64), "Mountain Stalker magic resistance 41% (-39 this Lower Resistance, level 9)")

    def test_manual_lines(self):
        """KIND_MANUAL's lines: raw what, the frame the creature and three words."""
        log = self.make()
        say = lambda what, *frame: log.describe(entry(what, frame=words(0, 0, 0x29, *frame), kind=dicelog.KIND_MANUAL))
        self.assertEqual(say(dicelog.MANUAL_CHILL, 2, 3, 0),
                         ["Chill Touch on Mountain Stalker, undead: no damage, no STR lost; Afraid 1d4 = 3 rounds instead"])
        self.assertEqual(say(dicelog.MANUAL_CLOUD, 3, 0, 0),
                         ["Cloudkill: Mountain Stalker dies (under 4 HD: no save; it counts as level 3 for saves)"])
        self.assertEqual(say(dicelog.MANUAL_CLOUD, 5, 0, 0),
                         ["Cloudkill: Mountain Stalker dies (4 to 5 HD: the save failed; it counts as level 5 for saves)"])
        self.assertEqual(say(dicelog.MANUAL_CELL, 2, 3, 1),
                         ["Cell Adjustment: 1d4 = 3 -> Mountain Stalker healed 3 HP, and Mountain Stalker is cured of disease"])
        self.assertEqual(say(dicelog.MANUAL_CELL, 2, 4, 0), ["Cell Adjustment: 1d4 = 4 -> Mountain Stalker healed 4 HP"])
        from unittest import mock
        from dsloader import kits
        with mock.patch.object(log.game, "kit_ids", lambda creature: [kits.LIFEBINDER]):
            self.assertEqual(say(dicelog.MANUAL_CELL, 2, 7, 0x0301),  # (a Lifebinder's d4 more, 3, above the cure's byte)
                             ["Cell Adjustment: 1d4 = 4, +1d4 = 3 (Lifebinder) -> Mountain Stalker healed 7 HP, and "
                              "Mountain Stalker is cured of disease"])
        with mock.patch.object(log.game, "kit_ids", lambda creature: [kits.HEALER]):
            self.assertEqual(say(dicelog.MANUAL_CELL, 2, 4, 0x0100),  # (a Healer's 1 more)
                             ["Cell Adjustment: 1d4 = 3, +1 (Healer) -> Mountain Stalker healed 4 HP"])
        self.assertEqual(say(dicelog.MANUAL_RAINBOW, 6, 0, 0),
                         ["    Mountain Stalker takes 6 damage: Rainbow Pattern's hold on it ends"])
        self.assertEqual(say(dicelog.MANUAL_FEEBLE, 2, 0, 0),
                         ["Heal cures Mountain Stalker's Feeblemind: INT and WIS as they were"])
        self.assertIn("is feebleminded", say(dicelog.MANUAL_PSIONIC, 11, 0, 0)[0])
        # Cloudkill's death said as such by hp_changes, not as a wound
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", log.guest.mem, stalker, 13)
        log.hp_changes(0.5)
        say(dicelog.MANUAL_CLOUD, 3, 0, 0)
        struct.pack_into("<h", log.guest.mem, stalker, 13 - 1004)
        self.assertEqual(log.hp_changes(2.5), ["  Mountain Stalker is slain by Cloudkill"])

    def test_group4_lines(self):
        """Group 4's lines: the monsters (KIND_MANUAL 7-9) and the rest (KIND_REST 1-2)."""
        log = self.make()
        say = lambda what, *frame: log.describe(entry(what, frame=words(0, 0, *frame), kind=dicelog.KIND_MANUAL))
        self.assertEqual(say(dicelog.MANUAL_DRAIN, 0, 0x29, 5, 172),
                         ["Mountain Stalker drains 1 STR from Dag: Weakened for 2d4 = 5 turns (no save)"])
        self.assertEqual(say(dicelog.MANUAL_TARI, 1, 0x29, 2, 0),
                         ["Mountain Stalker's bite on Daaki, second roll for the disease: d2 = 2, works on a 1 -> no disease"])
        self.assertIn("-> a save against poison comes next", say(dicelog.MANUAL_TARI, 1, 0x29, 1, 0)[0])
        self.assertEqual(say(dicelog.MANUAL_DJINN, 0x29, 6, 14, 0),
                         ["Mountain Stalker turns invisible (14 rounds) and makes 6 mirror images of itself"])
        rest = lambda what, *frame: log.describe(entry(what, frame=words(0, 0, *frame), kind=dicelog.KIND_REST))
        self.assertEqual(rest(dicelog.REST_CAST, 0, 1, 71, 1, 2, 0),
                         [f"At rest: Dag casts {log.game.spell_name(71)} on Daaki (1st-level slots: 2 left)"])
        self.assertTrue(rest(dicelog.REST_CAST, 2, 1, 151, 0, 7, 0)[0].endswith(" on Daaki (7 PSP left)"))
        self.assertEqual(log._spell_name, log.game.spell_name(151))  # (its healing named Cell Adjustment, not the cure before it)
        self.assertEqual(rest(dicelog.REST_HEAL, 0, 30, 2, 35, 40, 16),
                         ["Dag rests 8 hours: +3, +2 (CON 16) = +5, now 35/40 HP"])
        self.assertEqual(rest(dicelog.REST_HEAL, 0, 38, 2, 40, 40, 16),
                         ["Dag rests 8 hours: +3, +2 (CON 16) = +5 (+2 was enough for full health), now 40/40 HP"])
        self.assertEqual(rest(dicelog.REST_HEAL, 0, 40, 2, 40, 40, 16),
                         ["Dag rests 8 hours: already at full health, now 40/40 HP"])
        self.assertEqual(rest(dicelog.REST_HEAL, 0, 48, 2, 40, 40, 16),
                         ["Dag rests 8 hours: the 8 HP above the maximum are gone, now 40/40 HP"])

    def test_aid_ends(self):
        """What Aid's end takes off (AID_ENDS) is said as Aid's, not as a wound; a wound while Aid lasts is a wound."""
        from unittest import mock
        log = self.make()
        g = log.game
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        combatant = next(c for c, i in g.combatants().items() if i == STALKER)
        sheet = bytearray(game.SHEET_SIZE)
        struct.pack_into("<h", sheet, game.SHEET_MAX_HP, 48)
        def look(hp, aided, now):
            struct.pack_into("<h", log.guest.mem, stalker, hp)
            records = [(game.Effect(combatant, 1, 69), 80, 4)] if aided else [(game.Effect(combatant, 1, 69), 39, 5)]
            with mock.patch.object(g, "effect_records", lambda: records), \
                    mock.patch.object(g, "sheet", lambda index: bytes(sheet)):
                return log.hp_changes(now)
        look(56, True, 0.5)
        self.assertEqual(look(52, True, 1.0), ["  Mountain Stalker now 52/48 HP (-4)"])
        self.assertEqual(look(48, False, 1.5), ["  Mountain Stalker's 4 extra HP from Aid are gone, now 48/48 HP"])
        self.assertEqual(look(40, False, 2.0), ["  Mountain Stalker now 40/48 HP (-8)"])
        look(50, True, 2.5)
        look(44, True, 3.0)  # (wounded under the most: its end takes nothing more)
        self.assertEqual(look(41, False, 3.5), ["  Mountain Stalker now 41/48 HP (-3)"])
        look(55, True, 4.0)
        self.assertEqual(look(55, False, 4.5), [])  # (a Vampiric Touch covers them: Aid's end takes nothing)
        self.assertEqual(look(51, False, 5.0), ["  Mountain Stalker now 51/48 HP (-4)"])
        look(52, True, 5.5)
        self.assertEqual(look(40, False, 6.0), ["  Mountain Stalker's 4 extra HP from Aid are gone, now 48/48 HP",
                                                "  Mountain Stalker now 40/48 HP (-8)"])  # (a wound with its end)

    def test_a_second_aid_with_a_lower_roll(self):
        """It takes the first one's place: fewer hit points, and no damage (issue 1931)."""
        from unittest import mock
        log = self.make()
        g = log.game
        combatant = next(c for c, i in g.combatants().items() if i == STALKER)
        sheet = bytearray(game.SHEET_SIZE)
        struct.pack_into("<h", sheet, game.SHEET_MAX_HP, 37)
        def look(hp, now):
            struct.pack_into("<h", log.guest.mem, CREATURES + STALKER * game.CREATURE_SIZE, hp)
            with mock.patch.object(g, "effect_records", lambda: [(game.Effect(combatant, 1, 69), 80, 4)]), \
                    mock.patch.object(g, "sheet", lambda index: bytes(sheet)):
                return log.hp_changes(now)
        look(45, 0.5)
        log._spell_cast(g.AID[1], 1.0)
        name = g.spell_name(g.AID[1])
        self.assertEqual(look(42, 1.2), [f"  The new {name} gives Mountain Stalker 5 extra HP in place of 8, now 42/37 HP"])
        self.assertEqual(look(30, 60.0), ["  Mountain Stalker now 30/37 HP (-12)"])  # (a wound is a wound)

    def test_ravager_weapon_lines(self):
        """The trikal's trip and the lotulis' and double spear's second foe (KIND_MANUAL 13, 14)."""
        log = self.make()
        say = lambda what, *frame: log.describe(entry(what, frame=words(0, 0, *frame), kind=dicelog.KIND_MANUAL))
        self.assertEqual(say(dicelog.MANUAL_TRIP, 0x29, 0, 7, 12),
                         ["    Dag's trikal trips Mountain Stalker? Save against paralysis: d20 = 7, needs 12+ -> "
                          "tripped: loses its next turn"])
        self.assertTrue(say(dicelog.MANUAL_TRIP, 0x29, 0, 20, 21)[0].endswith("-> saved"))
        self.assertEqual(say(dicelog.MANUAL_SECOND, 0x29, 0, 1, 0),
                         ["    Dag's last attack with the lotulis goes to Mountain Stalker, beside Daaki "
                          "(weapon spec: the last attack goes to a second enemy)"])
        self.assertEqual(say(dicelog.MANUAL_SECOND, 0x29, 0, 1, 1),
                         ["    Dag makes an extra attack with the double spear on Mountain Stalker, beside Daaki "
                          "(weapon spec: for 1 less damage)"])
        self.assertEqual(say(dicelog.MANUAL_TWIRL, 0x29, 0, STALKER, 3),
                         ["    Dag twirls the double spear: Mountain Stalker is at -1 to hit and damage this round and the next"])
        self.assertEqual([bool(log.two_heads.confused(STALKER, n)) for n in range(2, 6)], [False, True, True, False])
        log.two_heads.fight(1)
        log.two_heads.fight(2)  # (another fight)
        self.assertFalse(log.two_heads.confused(STALKER, 3))
        log._last_attacker = "Gladiator"  # (whose swing came before: the number in the record may be another's by now)
        self.assertTrue(say(dicelog.MANUAL_SECOND, 0x29, 0, 1, 0)[0].startswith("    Gladiator's last attack"))

    def test_piercing_line(self):
        """The gythka's piercing attack's wound (KIND_MANUAL 18: target, attacker, wounds, the AC now)."""
        log = self.make()
        say = lambda *frame: log.describe(entry(dicelog.MANUAL_PIERCE, frame=words(0, 0, *frame), kind=dicelog.KIND_MANUAL))
        self.assertEqual(say(0x29, 0, 1, 5), ["    Dag's gythka makes Mountain Stalker's AC worse: AC 5 until the fight ends (1 hit so far)"])
        self.assertTrue(say(0x29, 0, 3, 10)[0].endswith("AC 10 until the fight ends (3 hits so far)"))

    def test_devourer_lines(self):
        """Death Spell on an intellect devourer and Protection from Evil keeping one off (KIND_MANUAL 15, 16)."""
        log = self.make()
        say = lambda what, *frame: log.describe(entry(what, frame=words(0, 0, *frame), kind=dicelog.KIND_MANUAL))
        self.assertEqual(say(dicelog.MANUAL_DEVOURER, 0x29, 25, 1, 0),
                         ["    Death Spell on Mountain Stalker, an intellect devourer: d100 = 25, works on 25 or less "
                          "-> it works"])
        self.assertTrue(say(dicelog.MANUAL_DEVOURER, 0x29, 26, 0, 0)[0].endswith("-> no effect"))
        self.assertEqual(say(dicelog.MANUAL_BAY, 0, 0x29, 0, 0),
                         ["    Mountain Stalker can't touch Dag: Protection from Evil keeps an intellect devourer at bay"])

    def test_prismatic_spray_lines(self):
        """Wake of the Ravager's Prismatic Spray, a ray a creature (KIND_MANUAL 19: the creature, the ray, which of
        two, its hit dice): the ray said, its saving throw's line and the damage the ray's, till the next cast."""
        log = self.make()
        say = lambda *frame: log.describe(entry(prismatic.MANUAL_RAY, frame=words(0, 0, *frame), kind=dicelog.KIND_MANUAL))
        self.assertEqual(log._save_result(prismatic.SPELL, True), "saved")
        self.assertEqual(say(0x29, 2, 0, 9),
                         ["Prismatic Spray strikes Mountain Stalker: 1d8 = 3, a yellow ray: 80 damage, half on a save"])
        self.assertEqual((log.game.ray, log._last_damage, log._recent_damage[-1]), (2, (90, 80), (90, 80)))
        self.assertEqual(log._save_result(prismatic.SPELL, True), "saved: half damage, 40")
        self.assertEqual(log._damage_source(40)[0], prismatic.SPELL)
        self.assertEqual(say(0x29, 4, 1, 9),
                         ["Prismatic Spray strikes Mountain Stalker: 1d8 = 8, two rays, a blue ray: turned to stone, "
                          "unless it saves"])
        self.assertEqual(log._save_result(prismatic.SPELL, False), "failed: turned to stone")
        self.assertEqual(say(0x29, 8, 0, 9), [])
        log.describe(entry(26, frame=words(0, 0, 0, 0x29), kind=dicelog.KIND_CAST))
        self.assertIsNone(log.game.ray)

    def test_high_priest_lines(self):
        """Wake of the Ravager's Shooting Stars and Storm of Vengeance by the same entry, past the rays: a star told at
        the roll the game makes for it, in the roll's place, once; and the storm's stage."""
        log = self.make()
        say = lambda *frame: log.describe(entry(prismatic.MANUAL_RAY, frame=words(0, 0, *frame), kind=dicelog.KIND_MANUAL))
        rain = lambda: log._spell_damage(entry(5, dicelog.DICE_SITE, words(0, 0, 6, 10), words(0, 0, ravpriest.STARS, 10)),
                                         6, 10, [1, 2, 3, 4, 5, 6])
        self.assertEqual(say(0x29, ravpriest.STAR_ROW, 0, 9), [])
        self.assertEqual(rain(), "A star strikes Mountain Stalker: 48 damage, no save")
        self.assertEqual((log._last_damage, log._star), ((ravpriest.STARS, 48), None))
        self.assertIn("6d10 = [1 + 2 + 3 + 4 + 5 + 6]", rain())
        self.assertEqual(say(-1, ravpriest.STAGE_ROW + 1, 0, 0),
                         ["Storm of Vengeance: lightning, 8d8 damage, half on a save, to up to 6 foes"])
        self.assertEqual(log.game.storm_stage, 1)
        self.assertEqual(say(-1, ravpriest.STAGE_ROW + 4, 0, 0), [])
        log.describe(entry(26, frame=words(0, 0, 0, 0x29), kind=dicelog.KIND_CAST))
        self.assertIsNone(log.game.storm_stage)

    def test_attack_of_opportunity_line(self):
        """A walk out of an enemy's reach, its blow (KIND_MANUAL 17: the mover, the striker, the blows left)."""
        log = self.make()
        say = lambda *frame: log.describe(entry(dicelog.MANUAL_AOO, frame=words(0, 0, *frame), kind=dicelog.KIND_MANUAL))
        self.assertEqual(say(0, 0x29, 2, 0),
                         ["Dag walks out of Mountain Stalker's reach: an attack of opportunity (2 more this round)"])
        self.assertTrue(say(0, 0x29, 0, 0)[0].endswith("(no more this round)"))
        self.assertEqual(say(0, 0x29, 1, 1), ["Dag shoots in Mountain Stalker's reach: an attack of opportunity (1 more this round)"])
        self.assertEqual(say(0, 0x29, 0, 2),
                         ["Dag fights bare-handed in Mountain Stalker's reach: an attack of opportunity (no more this round)"])

    def test_second_head_damage(self):
        """The double spear's hit on the second foe shows SF_LESS's 1 less; the lotulis' none, nor a hit
        on another foe."""
        for spear, target, want in ((1, 0x29, "for 17: 1d8 = [5] +1 weapon +12 STR 24 -1 second foe"),
                                    (0, 0x29, "for 18: 1d8 = [5] +1 weapon +12 STR 24"),
                                    (1, 0x2A, "for 18: 1d8 = [5] +1 weapon +12 STR 24")):
            log = self.make()
            log.describe(entry(dicelog.MANUAL_SECOND, frame=words(0, 0, target, 0, 1, spear), kind=dicelog.KIND_MANUAL))
            parent = words(0, 0, 0, 0, 10, 4, 0, 0, 5, game.DOUBLE_SPEAR_TYPE, 1)
            e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 1), parent, (0x29, 0, 0, 0),
                      parent_code=dicelog.WEAPON_DAMAGE_RETURN)
            with self.subTest(spear=spear, target=target):
                self.assertTrue(log.describe(e)[0].endswith(want), log.describe(e))

    def test_second_head_doubled(self):
        """A gladiator's double damage (proficiencies.py) doubles the blow with the 1 already off it, of 1 at the least."""
        for face, strength, want in ((5, 24, "for 34: (1d8 = [5] +1 weapon +12 STR 24) x2 Identify Weakness -2 second foe"),
                                     (1, 3, "for 2: ")):
            log = self.make()
            log.guest.mem[CREATURES + game.CREATURE_ABILITIES] = strength
            log.proficient.doubles = lambda member, number: "Identify Weakness"
            log.describe(entry(dicelog.MANUAL_SECOND, frame=words(0, 0, 0x29, 0, 1, 1), kind=dicelog.KIND_MANUAL))
            parent = words(0, 0, 0, 0, 10, 4, 0, 0, 5, game.DOUBLE_SPEAR_TYPE, 1)
            line = log.describe(entry(raw_for(face, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 1), parent, (0x29, 0, 0, 0),
                                      parent_code=dicelog.WEAPON_DAMAGE_RETURN))[0]
            with self.subTest(strength=strength):
                self.assertIn(want, line)
                self.assertEqual("second foe" in line, strength == 24)

    def test_second_head_ends_with_its_swing(self):
        """The swing turned to a second foe misses, and DSCLOG's 1 less ends with that round (SF_BACK): the
        wielder's next hit on the same foe (its first swing of the next round, the foe now its target) is
        a whole one, as the game deals it."""
        log = self.make()
        frame = words(0, 0, 0, 0, 10, 4, 0, 0, 5, game.DOUBLE_SPEAR_TYPE, 1, 0, 0, 0, 0, 0)

        def attack(d20):
            return entry(raw_for(d20, 20), dicelog.ATTACK_SITE, frame, glob=(0x29, 0, 0, 0),
                         parent_locals=locals_at(0x28, m20=9, m8=1))
        damage = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 1), frame[:22], (0x29, 0, 0, 0),
                       parent_code=dicelog.WEAPON_DAMAGE_RETURN)
        log.describe(entry(dicelog.MANUAL_SECOND, frame=words(0, 0, 0x29, 0, 1, 1), kind=dicelog.KIND_MANUAL))
        self.assertTrue(log.describe(attack(2))[0].endswith("-> miss"))  # (the turned swing)
        self.assertTrue(log.describe(attack(18))[0].endswith("-> HIT"))  # (the next round's first)
        self.assertEqual(log.describe(damage), ["  Dag hits Mountain Stalker for 18: 1d8 = [5] +1 weapon +12 STR 24"])
        # (and the turned swing's own hit still shows it, its attack roll between the note and the damage)
        log.describe(entry(dicelog.MANUAL_SECOND, frame=words(0, 0, 0x29, 0, 1, 1), kind=dicelog.KIND_MANUAL))
        self.assertTrue(log.describe(attack(18))[0].endswith("-> HIT"))
        self.assertEqual(log.describe(damage),
                         ["  Dag hits Mountain Stalker for 17: 1d8 = [5] +1 weapon +12 STR 24 -1 second foe"])
        # (a note whose swing was lost from the ring, or was another game's, is not the next hit's either)
        log.describe(entry(dicelog.MANUAL_SECOND, frame=words(0, 0, 0x29, 0, 1, 1), kind=dicelog.KIND_MANUAL))
        log._forget_partial_rolls()
        self.assertTrue(log.describe(attack(18))[0].endswith("-> HIT"))
        self.assertEqual(log.describe(damage), ["  Dag hits Mountain Stalker for 18: 1d8 = [5] +1 weapon +12 STR 24"])

    def test_biofeedback_hit(self):
        """The game's 2 less from a blow on a creature with Biofeedback (79BF9h; at least 1 with BIO_SITE)."""
        for manual, effect, want in ((True, True, "for 16: 1d8 = [5] +1 weapon +12 STR 24 -2 Biofeedback"),
                                     (True, False, "for 18: 1d8 = [5] +1 weapon +12 STR 24"),
                                     (False, True, "for 16: 1d8 = [5] +1 weapon +12 STR 24 -2 Biofeedback")):
            log = self.make(manual)
            set_effects(log, [(0x29, 0x29, game.BIOFEEDBACK_EFFECT)] if effect else [])
            parent = words(0, 0, 0, 0, 10, 4, 0, 0, 5, 7, 1)
            e = entry(raw_for(5, 8), dicelog.DICE_SITE, words(0, 0, 1, 8, 1), parent, (0x29, 0, 0, 0),
                      parent_code=dicelog.WEAPON_DAMAGE_RETURN)
            self.assertEqual(log.describe(e), [f"  Dag hits Mountain Stalker {want}"])

    def test_cannot_save(self):
        """The save modifiers' -100: with the compare made signed (save_signed, always applied) none is
        allowed, with the manual's spells or without."""
        for manual in (True, False):
            want = "none allowed (cannot save) -> failed"
            log = self.make(manual)
            e = entry((14 << 8) | 0xA8, frame=words(0, 0, 0x29, 0, HOLD_PERSON), locals_=locals_at(0x10, m6=5),
                      kind=KIND_SAVE, bp=0xFD00)
            self.assertEqual(log.describe(e)[-1].split(": ", 1)[1], want)

    def test_save_modifiers(self):
        """Fire Shield's +2 against fire or cold and Blur's +1 (FSHIELD_SITE, BLUR_SITE)."""
        for manual in (True, False):
            log = self.make(manual)
            struct.pack_into("<H", log.guest.mem, self.record(FIREBALL) + 0x1A, 0x02)
            set_effects(log, [(0x29, 0x29, game.FIRE_SHIELD_EFFECT), (0x29, 0x29, game.BLUR_EFFECT)])
            got = [why for _, why in log.game.save_modifiers(0x29, 0, FIREBALL, 4)]
            self.assertEqual(("Fire Shield" in got, "Blur" in got), (manual, manual))
            struct.pack_into("<H", log.guest.mem, self.record(FIREBALL) + 0x1A, 0x80)
            got = dict((why, amount) for amount, why in log.game.save_modifiers(0x29, 0, FIREBALL, 4))
            self.assertNotIn("Fire Shield", got)


class NewLinesTests(unittest.TestCase):
    def test_weapon_break_check(self):
        log = make_game()
        log._last_attacker = "Dag"
        wooden = words(0, 0, 6, 10)  # item 6, type 10: plain wood, can break
        self.assertEqual(log.describe(entry(raw_for(3, 8), dicelog.BREAK_ROLL_1, wooden)), [])  # 2 on 0-7: fine
        self.assertEqual(log.describe(entry(raw_for(1, 8), dicelog.BREAK_ROLL_1, wooden)), [])  # 0: one more roll
        self.assertEqual(log.describe(entry(raw_for(6, 20), dicelog.BREAK_ROLL_2, wooden)),
                         ["    Dag's Wooden Long Sword nearly broke: rolled 0 on 0-7, then 5 on 0-19 (two 0s break it)"])
        log.describe(entry(raw_for(1, 8), dicelog.BREAK_ROLL_1, wooden))
        self.assertEqual(log.describe(entry(raw_for(1, 20), dicelog.BREAK_ROLL_2, wooden)),
                         ["    Dag's Wooden Long Sword BREAKS: rolled 0 on 0-7, then 0 on 0-19 (1 in 160 after each hit)"])
        # (the game has put its Broken Weapon there by the time the roll is read: "Bone Broken Weapon BREAKS")
        log._struck_with = (6, "Bone Great Axe")
        log.describe(entry(raw_for(1, 8), dicelog.BREAK_ROLL_1, wooden))
        self.assertEqual(log.describe(entry(raw_for(1, 20), dicelog.BREAK_ROLL_2, wooden)),
                         ["    Dag's Bone Great Axe BREAKS: rolled 0 on 0-7, then 0 on 0-19 (1 in 160 after each hit)"])
        # a magical metal sword never breaks
        self.assertEqual(log.describe(entry(raw_for(1, 8), dicelog.BREAK_ROLL_1, words(0, 0, 5, 9))), [])

    def test_level_up_hit_points(self):
        log = make_game()
        # the caller's arguments: party member 0, class 9 (fighter), new level 4
        e = entry(raw_for(2, 10), dicelog.DICE_SITE, words(0, 0, 1, 10), words(0, 0, 0, 9, 4))
        self.assertEqual(log.describe(e), ["Dag's 4th Fighter level: hit points d10 = 2, raised to 3 for CON 21, "
                                           "doubled for a half-giant = 6"])

    def test_level_up_hit_points_best_of_two(self):
        """RULE_HP_BEST: the game rolls the die twice (DSCLOG's PROBE_HP_BEST); the line comes with
        the second, the better kept."""
        log = make_game()
        set_rules(self, log, game.RULE_HP_BEST)
        first = entry(raw_for(2, 10), dicelog.DICE_SITE, words(0, 0, 1, 10), words(0, 0, 0, 9, 4))
        second = entry(raw_for(7, 10), dicelog.DICE_SITE, words(0, 0, 1, 10), words(0, 0, 0, 9, 4))
        self.assertEqual(log.describe(first), [])
        self.assertEqual(log.describe(second), ["Dag's 4th Fighter level: hit points d10 = 2 and 7, the better 7, "
                                                "doubled for a half-giant = 14"])

    SLAAD_KIND = 17  # (the game's Blue Slaad: its kind has bit 25, disease)

    def hit_effect_log(self, kind):
        """A log where Dag is a creature of KIND, in a kinds' table with disease for the slaad's and the Tari's."""
        log = make_game()
        m = log.guest.mem
        struct.pack_into("<H", m, CREATURES + dicelog.CREATURE_KIND, kind)
        for sick in (self.SLAAD_KIND, dicelog.TARI_KIND):
            struct.pack_into("<I", m, (LOAD_SEG + monsters.MONSTER_KINDS_SEG) * 16 + sick * 4, 1 << monsters.DISEASE_BIT)
        return log

    @staticmethod
    def hit_effect_roll(face, code=dicelog.SPECIAL_EFFECT_RETURN):
        return entry(raw_for(face, 10), dicelog.DICE_SITE, words(0, 0, 1, 10), words(0, 0, 0x29, 0), parent_code=code)

    def test_special_effect_roll(self):
        log = self.hit_effect_log(self.SLAAD_KIND)
        self.assertEqual(log.describe(self.hit_effect_roll(1)),
                         ["    Dag's special effect on Mountain Stalker: d10 = 1, works on a 1 -> it works"])

    def test_special_effect_roll_patched_game(self):
        # (the Loader's copy has DSCLOG's TARI_BITE in place of the "cmp ax,1": the roll is still the
        # special effect's, not "Dice: 1d10" put down to the next spell's save, "Acid: 1d10", 2.20.3)
        log = self.hit_effect_log(self.SLAAD_KIND)
        e = self.hit_effect_roll(9, dicelog.SPECIAL_EFFECT_RETURNS[1] + bytes(4))
        self.assertEqual(log.describe(e),
                         ["    Dag's special effect on Mountain Stalker: d10 = 9, works on a 1 -> no effect"])

    def test_special_effect_of_a_kind_without_one(self):
        # (the game rolls the d10 for creatures of every kind: the undead's kind 19 has no disease, so its 1 does
        # nothing, and up to 2.21.7 the log said "it works")
        for kind in (0, 19, 0xFFFF):  # (people, the undead's, no kind of the table's)
            for code in dicelog.SPECIAL_EFFECT_RETURNS:
                for face in (1, 9):
                    with self.subTest(kind=kind, face=face, patched=code != dicelog.SPECIAL_EFFECT_RETURN):
                        log = self.hit_effect_log(kind)
                        self.assertEqual(log.describe(self.hit_effect_roll(face, code + bytes(4))), [])
                        self.assertEqual(log.flush(1e9, force=True), [])  # (nor kept for the next spell's line)

    def test_special_effect_tari_waits_for_its_d2(self):
        # (a Tari's 1 on the d10 in the patched game: TARI_BITE's d2 decides, its own line after; issue #558)
        log = self.hit_effect_log(dicelog.TARI_KIND)
        e = self.hit_effect_roll(1, dicelog.SPECIAL_EFFECT_RETURNS[1] + bytes(4))
        self.assertEqual(log.describe(e), ["    Dag's special effect on Mountain Stalker: d10 = 1, works on a 1 "
                                           "-> a d2 decides next (the manual's chance is 1 in 20)"])
        self.assertEqual(log.describe(self.hit_effect_roll(1))[0][-8:], "it works")  # (the game's own: no d2)

    def test_special_effect_return_is_the_patch(self):
        # (the patched form follows gamepatch's own tari_bite patch)
        patch = next(p for p in gamepatch.PATCHES if p.name == "tari_bite")
        self.assertTrue(dicelog.SPECIAL_EFFECT_RETURNS[1].startswith(bytes.fromhex("83c404") + patch.replacement))

    def test_ac_breakdown(self):
        log = make_game()
        # AC 4 = armour AC 7 (base 10, armour -3) + DEX -2 + spells -1
        log.describe(entry(4, frame=words(0, 0, 0x29, 0, 0), locals_=locals_at(0x10, m6=7), kind=KIND_AC))
        self.assertEqual(log.ac_detail[STALKER], AcDetail(10, -3, -2, -1, 4))

    def test_kill_and_experience(self):
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, 20)
        self.assertEqual(tracker.check(1.0), [])
        struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, -3)
        self.assertEqual(tracker.check(2.0), ["Mountain Stalker is killed"])
        struct.pack_into("<I", m, SHEETS, 125)  # Dag's XP
        self.assertEqual(tracker.check(2.2), [])  # waits for the others' XP
        self.assertEqual(tracker.check(3.0), ["XP for Mountain Stalker (worth 500):", "  Dag +125 XP"])

    def test_a_reused_slot_in_a_new_area_has_its_own_name(self):
        """A combatant slot the last area's monster had, taken in the next area by someone else (the same
        creature record): its kill there is said by its own name, not the old monster's (issue #565)."""
        from unittest import mock
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, 20)
        self.assertEqual(tracker.check(1.0), [])
        region = log.game.region()
        with mock.patch.object(log.game, "region", return_value=(region or 0) + 1), \
                mock.patch.object(log.game, "creature_name",
                                  side_effect=lambda i: "Defiler" if i == STALKER else "?"):
            self.assertEqual(tracker.check(2.0), [])  # (a new area: its people, no deaths)
            struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, -3)
            self.assertEqual(tracker.check(3.0), ["Defiler is killed"])

    def test_kill_waits_for_the_hp_line_and_survives_an_area_change(self):
        """A fall the dice log hasn't yet said in an HP line waits for it (up to tracker.KILL_WAIT), and a
        new area meanwhile still says the kill, once (issue #558), with its XP value as it fell, not that
        of the next area's monster on its sheet (issue #562)."""
        from unittest import mock
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, 20)
        self.assertEqual(tracker.check(1.0), [])
        tracker.said_hp = lambda index: log._hp.get(index)  # (as DiceLog makes it; make_game's has none)
        log._hp[STALKER] = 20  # (the log's last word on its HP: alive)
        struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, -3)
        self.assertEqual(tracker.check(2.0), [])  # (waits)
        region = log.game.region()
        struct.pack_into("<I", m, SHEETS + STALKER * game.SHEET_SIZE + game.SHEET_XP_VALUE, 9000)  # (reused)
        with mock.patch.object(log.game, "region", return_value=(region or 0) + 1):
            self.assertEqual(tracker.check(2.1), ["Mountain Stalker is killed"])
            self.assertEqual(tracker.check(4.0), [])
        self.assertEqual([(k.name, k.xp) for k in tracker.kills], [("Mountain Stalker", 500)])

    def test_two_kills_in_one_slot(self):
        """A kill waits for its HP line while another creature takes its combatant slot and is killed there: both are
        said, and both count for the XP line (issue #1676)."""
        from unittest import mock
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        slot = next(c for c, i in log.game.combatants().items() if i == STALKER)
        holder = [STALKER]

        def set_hp(index, value):
            struct.pack_into("<h", m, CREATURES + index * game.CREATURE_SIZE, value)
        tracker.said_hp = lambda index: log._hp.get(index)
        log._hp[STALKER] = 20
        # (the newcomer's record after the first one's, or before it: then nobody in a slot reaches the first one's)
        for came_back, other in ((False, STALKER + 1), (True, STALKER + 1), (False, STALKER - 1), (True, STALKER - 1)):
            struct.pack_into("<I", m, SHEETS + other * game.SHEET_SIZE + game.SHEET_XP_VALUE, 800)
            m[CREATURES + other * game.CREATURE_SIZE + game.CREATURE_SIDE] = game.SIDE_FOES
            tracker.monsters, tracker.kills, tracker.held = {}, [], {}
            holder[0] = STALKER
            with self.subTest(came_back=came_back, other=other), \
                    mock.patch.object(log.game, "combatants", side_effect=lambda: {slot: holder[0]}), \
                    mock.patch.object(log.game, "sheet", side_effect=lambda i: bytes(
                        m[SHEETS + i * game.SHEET_SIZE:][:game.SHEET_SIZE])), \
                    mock.patch.object(log.game, "creature_name", side_effect={STALKER: "Stalker", other: "Defiler"}.get):
                log._hp[STALKER] = 20
                set_hp(STALKER, 20)
                self.assertEqual(tracker._check_monsters(1.0), [])
                set_hp(STALKER, -1)
                set_hp(other, 10)
                holder[0] = other
                self.assertEqual(tracker._check_monsters(1.01), [])  # (the Stalker's waits)
                if came_back:  # (healed before it was said: no kill)
                    set_hp(STALKER, 5)
                else:
                    log._hp[STALKER] = None
                set_hp(other, -1)
                said = [line for now in (1.02, 1.03, 2.5) for line in tracker._check_monsters(now)]
                self.assertEqual(said, ["Defiler is killed"] if came_back else ["Stalker is killed", "Defiler is killed"])
                self.assertEqual([(k.name, k.xp) for k in tracker.kills],
                                 [("Defiler", 800)] if came_back else [("Stalker", 500), ("Defiler", 800)])

    def test_a_fallen_ally_is_no_kill(self):
        """One who fought beside the party (a summoned elemental, House Gazit's Butler) falls: said, but no kill in the
        fight's summary or the XP line. A foe charmed to the party's side before it fell is a kill."""
        for side, was, kills in ((1, None, 0), (2, None, 1), (1, 2, 1)):
            with self.subTest(side=side, was=was):
                log = make_game()
                tracker, record = log.tracker, CREATURES + STALKER * game.CREATURE_SIZE
                struct.pack_into("<h", log.guest.mem, record, 20)
                log._tally.feed(["Round 1: Dag 25"])
                for each in (was or side, side):
                    log.guest.mem[record + game.CREATURE_SIDE] = each
                    self.assertEqual(tracker._check_monsters(1.0), [])
                struct.pack_into("<h", log.guest.mem, record, -1)
                said = tracker._check_monsters(2.0)
                self.assertEqual(said, ["Mountain Stalker is killed"])
                log._tally.feed(said)
                self.assertEqual((log._tally.kills, len(tracker.kills)), (kills, kills))

    def lost_fight(self, seen, clock=lambda t: 1000):
        """The summary's first line, and when, with the game's flag for a lost fight as SEEN (time: up or not), and its fight
        flag up all along, as the games leave it."""
        log, said = make_game(), []
        log._round_time = 990
        log._tally.feed(["Round 1: Dag 25"])
        for now, lost in seen:
            with mock.patch.object(log.game, "in_combat", return_value=True), mock.patch.object(log.game, "party_lost", return_value=lost), \
                    mock.patch.object(log.game, "game_time", return_value=clock(now)):
                said += [(now, line.split(":")[0]) for line in log._tally_end(now)]
        return said

    def test_a_lost_fight_is_told_by_the_games_own_flag(self):
        """Codex's 3.0.4 playtest: no summary after a defeat, or "Fight over". The game stands everybody Out Cold up with 1 HP
        before the defeat window, so a look at the party saw it standing."""
        lost = "Fight lost, with the whole party down"
        self.assertEqual(self.lost_fight([(0.0, False), (0.5, True), (1.0, True), (1.6, True), (9.0, True), (9.5, False)]), [(1.6, lost)])
        # (the window closed at once: the main menu's clock is a new game's)
        self.assertEqual(self.lost_fight([(0.5, True), (0.7, True), (0.9, False), (5.0, False)], lambda t: 0 if t > 0.8 else 1000), [(0.9, lost)])
        # (a fight won: the flag up for a moment only)
        self.assertEqual(self.lost_fight([(0.5, False), (0.6, True), (0.7, False), (5.0, False)]), [])

    def test_a_kill_in_a_record_used_again_has_its_own_name(self):
        """Another creature in the same slot and the same record, in the same area: its kill by its own name (issue #1690)."""
        from unittest import mock
        log = make_game()
        tracker, m, name = log.tracker, log.guest.mem, ["Stalker"]

        def set_hp(value):
            struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, value)
        with mock.patch.object(log.game, "creature_name", side_effect=lambda i: name[0]):
            set_hp(20)
            self.assertEqual(tracker._check_monsters(1.0), [])
            name[0] = "Defiler"
            set_hp(10)
            self.assertEqual(tracker._check_monsters(1.01), [])
            set_hp(-1)
            self.assertEqual(tracker._check_monsters(1.02), ["Defiler is killed"])
            # (renamed only as it lies dead: the name it fell with, once)
            set_hp(10)
            self.assertEqual(tracker._check_monsters(2.0), [])
            name[0] = "Remains"
            set_hp(-1)
            self.assertEqual(tracker._check_monsters(2.1) + tracker._check_monsters(9.0), ["Defiler is killed"])

    def test_gear_due(self):
        """DSCLOG's GEAR_DUE (a new member's DONE): the gear pass at once, the members whose items it
        changed in GEAR_GIVEN, then GEAR_DUE cleared, for VIEW CHARACTER to be drawn again with them;
        the game's item lists moving, both left for the next pass."""
        from unittest import mock
        from dsloader.game import ItemSeen
        log = make_game()
        m = log.guest.mem
        seen = lambda typ: [ItemSeen(5, 0, "Dag", "right hand", "x", typ, bytes([typ]) * game.ITEM_SIZE, b"")]
        lists = iter([seen(1), seen(2)])
        m[HDR + dicelog.TSR_GEAR_DUE] = 1
        with mock.patch.object(dicelog.names, "update", return_value=True), \
                mock.patch.object(log.game, "party_items", side_effect=lambda: next(lists)), \
                mock.patch.object(log, "_new_gear", return_value=True):
            log._gear_due()
        self.assertEqual((m[HDR + dicelog.TSR_GEAR_DUE], m[HDR + dicelog.TSR_GEAR_GIVEN]), (0, 1))
        m[HDR + dicelog.TSR_GEAR_DUE], m[HDR + dicelog.TSR_GEAR_GIVEN] = 1, 0
        with mock.patch.object(dicelog.names, "update", return_value=True), \
                mock.patch.object(log.game, "party_items", return_value=seen(1)), \
                mock.patch.object(log, "_new_gear", return_value=False):
            log._gear_due()
        self.assertEqual((m[HDR + dicelog.TSR_GEAR_DUE], m[HDR + dicelog.TSR_GEAR_GIVEN]), (1, 0))
        # (the weapon window up: what changed kept in GEAR_GIVEN, GEAR_DUE left set for the pass after it)
        m[HDR + dicelog.TSR_CREATING] = 1
        lists = iter([seen(1), seen(2), seen(2), seen(2)])
        with mock.patch.object(dicelog.names, "update", return_value=True), \
                mock.patch.object(log.game, "party_items", side_effect=lambda: next(lists)), \
                mock.patch.object(log, "_new_gear", return_value=True):
            log._gear_due()
            self.assertEqual((m[HDR + dicelog.TSR_GEAR_DUE], m[HDR + dicelog.TSR_GEAR_GIVEN]), (1, 1))
            m[HDR + dicelog.TSR_CREATING] = 0
            log._gear_due()  # (the window gone: nothing more changed, the earlier change still told)
        self.assertEqual((m[HDR + dicelog.TSR_GEAR_DUE], m[HDR + dicelog.TSR_GEAR_GIVEN]), (0, 1))

    def test_gear_due_another_made_meanwhile(self):
        """GEAR_DUE cleared only if GEAR_WHO still names the character the pass worked on: another
        DONE meanwhile (GEAR_WHO changed) leaves it set, that one's gear given in the next pass."""
        from unittest import mock
        log = make_game()
        m = log.guest.mem
        m[HDR + dicelog.TSR_GEAR_DUE], m[HDR + dicelog.TSR_GEAR_WHO] = 1, 2

        def gear(out):
            m[HDR + dicelog.TSR_GEAR_WHO] = 3  # (the game's DONE for the next one, as the pass ran)
            return True
        with mock.patch.object(dicelog.names, "update", return_value=True), \
                mock.patch.object(log.game, "party_items", return_value=[]), \
                mock.patch.object(log, "_new_gear", side_effect=gear):
            log._gear_due()
            self.assertEqual(m[HDR + dicelog.TSR_GEAR_DUE], 1)
            log._gear_due()  # (the next pass: GEAR_WHO 3 as it read it)
        self.assertEqual(m[HDR + dicelog.TSR_GEAR_DUE], 0)

    def test_being_new(self):
        """game.being_new: status New, or the sheet index DSCLOG's GEAR_WHO names (the character DONE
        just made, still Okay to the game); _gear_due sets it for its pass only."""
        from types import SimpleNamespace
        from unittest import mock
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_STATUS] = game.STATUS_OKAY
        struct.pack_into("<H", rec, game.CREATURE_SHEET_INDEX, 2)
        self.assertFalse(game.being_new(SimpleNamespace(), bytes(rec)))
        self.assertFalse(game.being_new(SimpleNamespace(making=1), bytes(rec)))
        self.assertTrue(game.being_new(SimpleNamespace(making=2), bytes(rec)))
        rec[game.CREATURE_STATUS] = game.STATUS_NEW
        self.assertTrue(game.being_new(SimpleNamespace(making=None), bytes(rec)))
        # the creation screen up: its New stand-in isn't, the one DONE made is
        self.assertFalse(game.being_new(SimpleNamespace(making=None, creating=lambda: True), bytes(rec)))
        self.assertTrue(game.being_new(SimpleNamespace(making=None, creating=lambda: False), bytes(rec)))
        self.assertTrue(game.being_new(SimpleNamespace(making=2, creating=lambda: True), bytes(rec)))
        log = make_game()
        m = log.guest.mem
        m[HDR + dicelog.TSR_GEAR_DUE], m[HDR + dicelog.TSR_GEAR_WHO] = 1, 2
        seen = []
        with mock.patch.object(dicelog.names, "update", return_value=True), \
                mock.patch.object(log.game, "party_items", return_value=[]), \
                mock.patch.object(log, "_new_gear", side_effect=lambda out: seen.append(log.game.making) or True):
            log._gear_due()
        self.assertEqual((seen, log.game.making), ([2], None))

    def test_needle_avoided(self):
        """Pehtucl's chest's needle sprung (its narration) and a find/remove traps success within
        NEEDLE_WINDOW, either first: its flag set (DISARMED), for the chest's script to tell after
        its click; the narration alone, or a roll alone, sets nothing."""
        from unittest import mock
        from dsloader.textlog import DialogueEntry
        from dsloader import pehtuclchest
        log = make_game()
        sprung = DialogueEntry(0, text="Lex smashes at the lock, breaking it open, and a poisoned needle springs from it!")
        with mock.patch.object(log.game, "flags_ready", return_value=True), \
                mock.patch.object(log.game, "set_flag") as set_flag, mock.patch.object(dicelog.time, "monotonic") as clock:
            clock.return_value = 100.0
            log._dialogue = [sprung]
            log.take_dialogue()
            set_flag.assert_not_called()
            clock.return_value = 101.0
            log._avoided_at = 101.0  # (as _thief_skill notes a find/remove traps success)
            log._needle_check()
            set_flag.assert_called_once_with(pehtuclchest.DISARMED)
            set_flag.reset_mock()
            clock.return_value = 200.0  # (the roll first, a needle long after: nothing)
            log._avoided_at = 150.0
            log._dialogue = [sprung]
            log.take_dialogue()
            set_flag.assert_not_called()

    def test_poison_damage_named(self):
        """A poison's fixed 10 (a Poisoner's hit, a monster's) is the poison's, not an earlier
        spell's roll of the same: once "takes 10 from Shocking Grasp". A new fight forgets the
        last one's rolls."""
        log = make_game()
        log._recent_damage.append((10, 10))  # (spell 10's roll of 10, earlier)
        log._spell_cast(176, 1.0)  # (the poison's save)
        self.assertEqual(log._damage_source(10)[0], 176)
        self.assertEqual(log._damage_source(10)[0], 176)
        self.assertEqual(list(log._recent_damage), [(10, 10)])  # (left for its own damage)
        dicelog._new_fight(log)
        self.assertEqual(list(log._recent_damage), [])

    def test_fixed_power_damage_named(self):
        """A power's flat damage (the rampager's acid: no dice, 20, halved on a save) is the power's,
        not an earlier spell's unmatched roll: once "takes 20 from Fireball" after Celgor's Fireball
        rolled 40, and "takes 5 from Fireball (all it had: 28 rolled)" for the acid that killed him."""
        log = make_game()
        acid = game.SpellDamage(0, 0, 20, 7, 0, 0)
        fireball = game.SpellDamage(5, 1, 0, 1, 0, 6)
        log.game.spell_damage = lambda spell: acid if spell == game.ACID else fireball
        log._recent_damage.extend([(41, 40), (41, 28)])  # (Fireball's rolls, unmatched)
        log._spell_cast(game.ACID, 1.0)  # (the acid's save)
        self.assertEqual(log._damage_source(20)[0], game.ACID)  # (failed: whole)
        self.assertEqual(log._damage_source(10)[0], game.ACID)  # (saved: half)
        self.assertEqual(log._damage_source(5, killed=True)[0], game.ACID)  # (all he had)
        self.assertEqual(list(log._recent_damage), [(41, 40), (41, 28)])  # (left for their own damage)
        self.assertEqual(log._damage_source(28)[0], 41)  # (a loss the acid can't make: a roll's)

    def test_prime_requisite_bonus(self):
        """10% more XP for a class whose prime requisites are all 16 or more (the manual's; the
        game gives none), added to the sheet, on the XP line, and not counted as a gain again."""
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        m[SHEETS + game.SHEET_CLASSES] = 9  # a Fighter
        m[SHEETS + game.SHEET_ABILITIES:SHEETS + game.SHEET_ABILITIES + 6] = bytes((17, 10, 21, 8, 9, 6))
        struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, 20)
        tracker.check(1.0)
        struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, -3)
        tracker.check(2.0)
        struct.pack_into("<I", m, SHEETS, 125)
        self.assertEqual(tracker.check(2.2), [])
        self.assertEqual(tracker.check(3.0), ["XP for Mountain Stalker (worth 500):",
                                             "  Dag +137 XP (+12 bonus: Fighter, STR 17)"])
        self.assertEqual(struct.unpack_from("<I", m, SHEETS)[0], 137)
        self.assertEqual(tracker.check(4.0) + tracker.check(5.0), [])  # (the bonus is no gain of its own)
        # STR 15: none
        m[SHEETS + game.SHEET_ABILITIES] = 15
        struct.pack_into("<I", m, SHEETS, 237)
        self.assertEqual(tracker.check(6.0) + tracker.check(7.0), ["XP gained:", "  Dag +100 XP"])

    def test_the_class_that_earned_the_bonus(self):
        """The bonus names the class where another of the character's classes earned none, and not where all did."""
        for dex, said in ((12, "  Dag +105 XP (+5 bonus, Fighter: STR 18)"),
                          (17, "  Dag +110 XP (+10 bonus: Fighter, STR 18; Thief, DEX 17)")):
            log = make_game()
            tracker, m = log.tracker, log.guest.mem
            m[SHEETS + game.SHEET_RACE] = 2
            m[SHEETS + game.SHEET_CLASSES:SHEETS + game.SHEET_CLASSES + 3] = bytes((9, 17, 0))
            m[SHEETS + game.SHEET_ABILITIES:SHEETS + game.SHEET_ABILITIES + 6] = bytes((18, dex, 10, 10, 10, 10))
            tracker.check(1.0)
            struct.pack_into("<I", m, SHEETS, 100)
            self.assertEqual(tracker.check(2.0) + tracker.check(3.0), ["XP gained:", said])

    def test_prime_bonus_given_again_after_an_area_change(self):
        """An area change puts back the XP the party left with: a bonus written in between is
        given again (no loss of 12 told), within REGRANT_WAIT only, and not over a new gain."""
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        m[SHEETS + game.SHEET_CLASSES] = 9  # a Fighter, STR 17
        m[SHEETS + game.SHEET_ABILITIES:SHEETS + game.SHEET_ABILITIES + 6] = bytes((17, 10, 21, 8, 9, 6))
        tracker.check(1.0)
        struct.pack_into("<I", m, SHEETS, 125)
        tracker.check(2.0)
        self.assertEqual(tracker.check(3.0), ["XP gained:", "  Dag +137 XP (+12 bonus: Fighter, STR 17)"])
        struct.pack_into("<I", m, SHEETS, 125)  # (the area change's copy, from before the bonus)
        self.assertEqual(tracker.check(4.0) + tracker.check(5.0) + tracker.check(70.0), [])
        self.assertEqual(struct.unpack_from("<I", m, SHEETS)[0], 137)
        struct.pack_into("<I", m, SHEETS, 125)  # (past REGRANT_WAIT: a loss like any other)
        tracker.check(70.0 + tracker_module.REGRANT_WAIT)
        self.assertEqual(struct.unpack_from("<I", m, SHEETS)[0], 125)

    def test_no_xp_on_the_creation_screen(self):
        """On the creation screen the party's first slot carries the character being made, on a
        stand-in sheet whose XP moves with the class chosen: no XP line and no bonus there, and
        afresh once it is gone."""
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        m[SHEETS + game.SHEET_CLASSES] = 9
        m[SHEETS + game.SHEET_ABILITIES] = 17
        tracker.check(1.0)
        def pointers(sheet, creature):
            m[DS * 16 + game.CREATION_SHEET_PTR:DS * 16 + game.CREATION_SHEET_PTR + 4] = far(sheet)
            m[DS * 16 + game.CREATION_CREATURE_PTR:DS * 16 + game.CREATION_CREATURE_PTR + 4] = far(creature)
        pointers(CREATION, CREATION + game.SHEET_SIZE)
        struct.pack_into("<I", m, SHEETS, 4000)  # (a fighter's 3rd level, as the screen sets it)
        self.assertEqual(tracker.check(2.0) + tracker.check(3.0), [])
        self.assertEqual(struct.unpack_from("<I", m, SHEETS)[0], 4000)
        pointers(SHEETS, CREATURES)  # (left: the party's first sheet, the creature table)
        self.assertEqual(tracker.check(4.0) + tracker.check(5.0), [])  # (what's there then is no gain)
        struct.pack_into("<I", m, SHEETS, 5000)
        self.assertEqual(tracker.check(6.0) + tracker.check(7.0),
                         ["XP gained:", "  Dag +1,100 XP (+100 bonus: Fighter, STR 17)"])

    def test_prime_bonus_classes(self):
        """A sheet's one XP for all its classes: 10% of the gain for each class whose prime
        requisites are all 16 or more, divided by the classes; a human counts only the class
        followed now (slot 0); every prime requisite counts (a ranger's STR, DEX and WIS)."""
        def sheet(race, classes, scores):
            out = bytearray(game.SHEET_SIZE)
            out[game.SHEET_RACE] = race
            out[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] = bytes(classes + [0] * (3 - len(classes)))
            out[game.SHEET_ABILITIES:game.SHEET_ABILITIES + 6] = bytes(scores)
            return bytes(out)
        bonus = tracker_module.prime_bonus
        dwarf, elf = 2, 3
        # a fighter/thief, both prime requisites 16 or more: 10%
        self.assertEqual(bonus(sheet(dwarf, [9, 17], [16, 16, 10, 10, 10, 10]), 1000),
                         (100, ["Fighter, STR 16", "Thief, DEX 16"]))
        # only the fighter's: half of that
        self.assertEqual(bonus(sheet(dwarf, [9, 17], [16, 15, 10, 10, 10, 10]), 1000), (50, ["Fighter, STR 16"]))
        # a fighter/preserver/thief with the preserver's alone: a third
        self.assertEqual(bonus(sheet(elf, [9, 11, 17], [10, 10, 10, 18, 10, 10]), 900), (30, ["Preserver, INT 18"]))
        # a ranger needs STR, DEX and WIS
        self.assertEqual(bonus(sheet(elf, [13], [16, 16, 10, 10, 15, 10]), 1000), (0, []))
        self.assertEqual(bonus(sheet(elf, [14], [16, 17, 10, 10, 16, 10]), 1000),
                         (100, ["Ranger, STR 16 DEX 17 WIS 16"]))
        # a druid WIS and CHA; a psionicist CON and WIS
        self.assertEqual(bonus(sheet(elf, [6], [10, 10, 10, 10, 16, 15]), 1000), (0, []))
        self.assertEqual(bonus(sheet(elf, [12], [10, 10, 16, 10, 16, 10]), 1000),
                         (100, ["Psionicist, CON 16 WIS 16"]))
        # a human once a fighter, now a thief: the thief's DEX only
        self.assertEqual(bonus(sheet(game.HUMAN, [17, 9], [18, 12, 10, 10, 10, 10]), 1000), (0, []))
        self.assertEqual(bonus(sheet(game.HUMAN, [17, 9], [12, 16, 10, 10, 10, 10]), 1000), (100, ["Thief, DEX 16"]))
        # no gain, no bonus
        self.assertEqual(bonus(sheet(dwarf, [9], [18, 10, 10, 10, 10, 10]), -50), (0, []))

    def test_xp_held_at_the_cap(self):
        """A party member's XP above its share of the XP cap (game.xp_share: 749,999 for one class)
        is held there on the sheet as soon as it is seen, with a line; the XP line then shows the
        gain that counted, and the prime requisite bonus stops at the share too."""
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        struct.pack_into("<I", m, SHEETS, 749_000)
        self.assertEqual(tracker.check(1.0), [])
        struct.pack_into("<I", m, SHEETS, 761_345)  # (an award of 12,345)
        self.assertEqual(tracker.check(2.0), ["Dag's XP held at the cap: 749,999; 11,346 not counted"])
        self.assertEqual(struct.unpack_from("<I", m, SHEETS)[0], 749_999)
        self.assertEqual(tracker.check(3.0), ["XP gained:", "  Dag +999 XP"])
        struct.pack_into("<I", m, SHEETS, 750_100)  # (another: all of it held)
        self.assertEqual(tracker.check(4.0) + tracker.check(5.0), ["Dag's XP held at the cap: 749,999; 101 not counted"])
        # the prime requisite bonus: what passes the share held
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        m[SHEETS + game.SHEET_ABILITIES] = 17
        struct.pack_into("<I", m, SHEETS, 749_000)
        tracker.check(6.0)
        struct.pack_into("<I", m, SHEETS, 749_950)
        self.assertEqual(tracker.check(8.0) + tracker.check(9.0),
                         ["XP gained:", "  Dag +999 XP (+49 bonus: Fighter, STR 17; 46 more held at the cap)"])
        self.assertEqual(struct.unpack_from("<I", m, SHEETS)[0], 749_999)
        # a fighter/thief: half the cap each; a save from before, over it, held at the first look
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        m[SHEETS + game.SHEET_CLASSES:SHEETS + game.SHEET_CLASSES + 3] = bytes((9, 17, 0))
        struct.pack_into("<I", m, SHEETS, 400_000)
        self.assertEqual(tracker.check(1.0), ["Dag's XP held at the cap: 374,999 (749,999 shared by 2 classes); "
                                              "25,001 not counted"])
        self.assertEqual(tracker.check(2.0) + tracker.check(3.0), [])
        # a human once a 7th level fighter, now a thief: the cap less the 64,000 the fighter's levels needed
        m[SHEETS + game.SHEET_RACE] = game.HUMAN
        m[SHEETS + game.SHEET_CLASSES:SHEETS + game.SHEET_LEVELS + 3] = bytes((17, 9, 0, 10, 7, 0))
        struct.pack_into("<I", m, SHEETS, 700_000)
        self.assertEqual(tracker.check(4.0)[0], "Dag's XP held at the cap: 685,999 (749,999 less the 64,000 that the old "
                                                "class needed); 14,001 not counted")  # (then its levels, new to it)
        self.assertEqual(struct.unpack_from("<I", m, SHEETS)[0], 685_999)

    def test_leaving_an_area_kills_no_one(self):
        """Going to another area the game drops the old area's people and clears or reuses their
        records: no deaths logged (once every guard of the arena was "killed" on leaving the pens).
        One creature gone from the fight with its own record dead is still a kill."""
        def setup(extra):
            log = make_game()
            m = log.guest.mem
            table = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
            for k, creature in enumerate(extra):
                rec = CREATURES + creature * game.CREATURE_SIZE
                m[rec + game.CREATURE_NAME:rec + game.CREATURE_NAME + 5] = b"Guard"
                struct.pack_into("<h", m, rec, 30)
                struct.pack_into("<Bh", m, table + (0x30 + k) * 3, 2, creature)
            struct.pack_into("<h", m, CREATURES + STALKER * game.CREATURE_SIZE, 20)
            log.tracker.check(1.0)
            return log, m, table

        def drop(m, table, combatants):
            for c in combatants:
                struct.pack_into("<Bh", m, table + c * 3, 0, 0)

        # a new area: the table emptied, the records zeroed
        log, m, table = setup([4, 5])
        struct.pack_into("<H", m, DS * 16 + game.REGION, 0x2A)
        drop(m, table, (0x29, 0x30, 0x31))
        for creature in (4, 5, STALKER):
            rec = CREATURES + creature * game.CREATURE_SIZE
            m[rec:rec + game.CREATURE_SIZE] = bytes(game.CREATURE_SIZE)
        self.assertEqual(log.tracker.check(2.0), [])
        # the area number not yet changed: all of them gone at once, their records cleared of HP
        log, m, table = setup([4, 5])
        drop(m, table, (0x29, 0x30, 0x31))
        for creature in (4, 5, STALKER):
            struct.pack_into("<h", m, CREATURES + creature * game.CREATURE_SIZE, 0)
        self.assertEqual(log.tracker.check(2.0), [])
        # one gone with its record reused by someone else
        log, m, table = setup([4])
        drop(m, table, (0x30,))
        rec = CREATURES + 4 * game.CREATURE_SIZE
        m[rec + game.CREATURE_NAME:rec + game.CREATURE_NAME + 5] = b"Slave"
        struct.pack_into("<h", m, rec, 0)
        self.assertEqual(log.tracker.check(2.0), [])
        # one gone, its own record dead: killed
        log, m, table = setup([4])
        drop(m, table, (0x30,))
        struct.pack_into("<h", m, CREATURES + 4 * game.CREATURE_SIZE, -2)
        self.assertEqual([l.split(" (")[0] for l in log.tracker.check(2.0)], ["Guard is killed"])

    def test_pockets_tried_after_a_save_forgotten_on_loading_it(self):
        """A pocket tried (and the thief caught) after the game was saved can be tried again once
        that save is loaded: the game's clock goes back past the try."""
        log = make_game()
        log.load_picked(["Dag|41|7|Trader@500", "Dag|41|8|Guard"])  # (the second from an older version)
        set_clock(log, 1000)
        log.lines(now=1.0)
        self.assertIsNone(log.take_picked())
        log._remember_pick("Dag|41|9|Slave")
        self.assertEqual(log.take_picked(), ["Dag|41|7|Trader@500", "Dag|41|8|Guard", "Dag|41|9|Slave@1000"])
        set_clock(log, 1300)
        log.lines(now=2.0)
        self.assertIsNone(log.take_picked())  # time moving on forgets nothing
        set_clock(log, 800)  # the game saved at 800, loaded
        log.lines(now=3.0)
        self.assertEqual(log.take_picked(), ["Dag|41|7|Trader@500"])
        self.assertEqual(log.picked, {"Dag|41|7|Trader"})

    def test_pockets_of_another_game_forgotten_in_a_new_one(self):
        """The Loader started with a new game under way (same party names): the tries of the
        last game, later than this game's clock, are forgotten at once; earlier ones stay."""
        log = make_game()
        log.load_picked(["Dag|41|7|Kurzak@5000", "Dag|41|8|Guard@100"])
        set_clock(log, 300)  # a new game, 300 seconds in
        log.lines(now=1.0)
        self.assertEqual(log.picked, {"Dag|41|8|Guard"})
        self.assertEqual(log.take_picked(), ["Dag|41|8|Guard@100"])

    def test_xp_taken_and_given_back(self):
        """Going between areas the game takes the XP away and gives it back: nothing logged. A
        loss that stays is logged once LOSS_WAIT has passed; a gain after a loss, as the net."""
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        struct.pack_into("<I", m, SHEETS, 1000)
        self.assertEqual(tracker.check(1.0), [])
        struct.pack_into("<I", m, SHEETS, 443)  # -557
        self.assertEqual(tracker.check(2.0) + tracker.check(3.0), [])
        struct.pack_into("<I", m, SHEETS, 1000)  # back
        self.assertEqual(tracker.check(4.0) + tracker.check(5.0) + tracker.check(200.0), [])
        struct.pack_into("<I", m, SHEETS, 900)  # a loss that stays
        self.assertEqual(tracker.check(201.0) + tracker.check(202.0), [])
        self.assertEqual(tracker.check(202.0 + tracker_module.LOSS_WAIT), ["XP lost:", "  Dag -100 XP"])
        struct.pack_into("<I", m, SHEETS, 800)
        tracker.check(300.0), tracker.check(301.0)
        struct.pack_into("<I", m, SHEETS, 1050)  # back, and 150 more
        self.assertEqual(tracker.check(302.0) + tracker.check(303.0), ["XP gained:", "  Dag +150 XP"])

    def test_a_level_takes_the_article_it_is_said_with(self):
        self.assertEqual([n for n in range(1, 101) if game.an_ordinal(n).startswith("an ")], [8, 11, 18, *range(80, 90)])
        self.assertEqual([game.an_ordinal(n) for n in (1, 8, 11, 12, 18)], ["a 1st", "an 8th", "an 11th", "a 12th", "an 18th"])
        log = make_game()
        log.guest.mem[SHEETS + game.SHEET_LEVELS] = 7
        log.tracker.check(1.0)
        log.guest.mem[SHEETS + game.SHEET_LEVELS] = 8
        self.assertIn(" is now an 8th level ", log.tracker.check(2.0)[0])

    def test_level_up_without_hit_points(self):
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        m[SHEETS + game.SHEET_CLASSES:SHEETS + game.SHEET_CLASSES + 3] = bytes((10, 11, 0))
        m[SHEETS + game.SHEET_LEVELS:SHEETS + game.SHEET_LEVELS + 3] = bytes((3, 1, 0))
        self.assertEqual(tracker.check(1.0), [])
        m[SHEETS + game.SHEET_LEVELS + 1] = 2  # Preserver 2nd, still a 3rd level Gladiator
        self.assertEqual(tracker.check(2.0), ["Dag is now a 2nd level Preserver",
                                              "    max HP unchanged: the game divides the hit point total by "
                                              "the classes, and this level's roll left a fraction, which counts "
                                              "at a later level"])
        m[SHEETS + game.SHEET_LEVELS] = 4
        struct.pack_into("<h", m, SHEETS + game.SHEET_MAX_HP, struct.unpack_from("<h", m, SHEETS + 8)[0] + 5)
        self.assertEqual(tracker.check(3.0)[0], "Dag is now a 4th level Gladiator")

    def test_a_dual_says_the_new_class(self):
        log = make_game()
        tracker, m = log.tracker, log.guest.mem
        m[SHEETS + game.SHEET_RACE] = game.HUMAN
        m[SHEETS + game.SHEET_CLASSES:SHEETS + game.SHEET_CLASSES + 3] = bytes((10, 0, 0))
        m[SHEETS + game.SHEET_LEVELS:SHEETS + game.SHEET_LEVELS + 3] = bytes((7, 0, 0))
        struct.pack_into("<I", m, SHEETS + game.SHEET_XP, 14937)
        tracker.check(1.0)
        struct.pack_into("<I", m, SHEETS + game.SHEET_XP, 0)
        m[SHEETS + game.SHEET_CLASSES:SHEETS + game.SHEET_CLASSES + 3] = bytes((11, 10, 0))
        m[SHEETS + game.SHEET_LEVELS:SHEETS + game.SHEET_LEVELS + 3] = bytes((1, 7, 0))
        self.assertEqual(tracker.check(2.0), ["Dag changes class from Gladiator to Preserver (1st level)"])
        self.assertEqual([line for t in (3.0, 63.0, 64.0, 65.0) for line in tracker.check(t)], [])  # (no loss of 14,937 told)

    def test_dual_change_at_third_level_then_a_real_gain(self):
        log = make_game()
        before = tracker_module.Member("Dag", 0, 30, (7, 0, 0), (17, 0, 0), game.HUMAN)
        after = before._replace(levels=(3, 7, 0), classes=(9, 17, 0))
        self.assertEqual(log.tracker._level_changes(before, after),
                         ["Dag changes class from Thief to Fighter (3rd level)"])
        later = after._replace(levels=(4, 7, 0))
        self.assertEqual(log.tracker._level_changes(after, later)[0], "Dag is now a 4th level Fighter")

    def test_safe_bash(self):
        log = make_game()
        log.game.whose_turn = lambda: 1  # Daaki, STR 20
        roll = entry(kind=dicelog.KIND_SCRIPT, raw=(99 << 8) + 14)
        roll.extra = 6165
        self.assertEqual(log.describe(roll), ["Daaki bashes the safe: d100 = 15, needs 15 or less -> opens"])
        roll.raw += 1
        self.assertEqual(log.describe(roll, True), ["Daaki bashes the safe: d100 = 16, needs 15 or less -> holds"])
        roll.extra += 1
        self.assertEqual(log.describe(roll), [])
        roll.extra = 6165
        roll.raw = (98 << 8) + 14
        self.assertEqual(log.describe(roll), [])

    def test_talk_receipt_after_close(self):
        log = make_game()
        items = []
        log.game.party_items = lambda: list(items)
        self.assertEqual(log._items_pass(10), [])
        log.text = mock.Mock()
        log.text.poll.return_value = [textlog.TextRecord(KIND_TEXT, 0, 98, piece)
                                      for piece in ("Here is the key.", "END", "CLOSE")]
        self.assertEqual(log._take_text(11), [])
        self.assertEqual(log._items_pass(11), [])  # nothing in the pack yet
        items.append(game.ItemSeen(7, 1, "Daaki", None, "Iron Key", 61, bytes(game.ITEM_SIZE), b""))
        self.assertEqual(log._items_pass(12), ["Daaki receives Iron Key"])
        self.assertEqual(log._items_pass(13), [])

    def test_haystack_finder_and_later_pickup(self):
        log = make_game()
        log.game.whose_turn = lambda: 0
        items = []
        log.game.party_items = lambda: list(items)
        self.assertEqual(log._items_pass(10), [])
        roll = entry(kind=dicelog.KIND_SCRIPT, raw=(10 << 8) + 10)
        roll.extra = 2116
        self.assertEqual(log.describe(roll),
                         ["Dag searches the haystack: 0-10 = 10, a small gem (the party's 1st find of 6 in this haystack)"])
        self.assertEqual(log._items_pass(11), [])
        gem = struct.pack("<h", -1500) + bytes(game.ITEM_SIZE - 2)
        items.append(game.ItemSeen(7, 1, "Daaki", None, "Gem", 60, gem, b""))
        self.assertEqual(log._items_pass(30), ["Daaki receives Gem"])
        self.assertEqual(log._items_pass(31), [])
        roll.frame = struct.pack("<3H", 0, 6, 0)
        self.assertIn("nothing", log.describe(roll)[0])

    def test_messages_and_dialogue_from_the_text_buffer(self):
        log = make_game()
        data = b""
        for kind, value, text in ((KIND_MESSAGE, 0, b"Long Sword is broken !"), (KIND_MESSAGE, 0, b""),
                                  (KIND_PORTRAIT, 119, b""),
                                  (KIND_TEXT, 115, b"Watch and enjoy! "), (KIND_TEXT, 115, b"END")):
            data += bytes((0xFE, kind)) + struct.pack("<IHH", 0, value, len(text)) + text
        log.guest.mem[HDR + 0x800:HDR + 0x800 + len(data)] = data
        struct.pack_into("<H", log.guest.mem, HDR + 126, len(data))
        messages = [line for line in log.lines(now=100.0) if line.startswith("Message:")]
        self.assertEqual(messages, ["Message: Long Sword is broken !"])  # an empty box is left out
        (said,) = log.take_dialogue()
        self.assertEqual((log.speaker(said.portrait), said.text), ("The Announcer", "Watch and enjoy!"))
        self.assertEqual(log.speaker(0), "Narration")
        self.assertEqual(log.speaker(34), "Portrait 34")  # (a face no script shows: no name for it)
        self.assertEqual((log.speaker(5), log.speaker(57)), ("Kurzak", "Alhena / Azami"))  # (speakers' tables)
        log.speaker_names = {34: "Tithian", 119: "Herald"}  # names the player gave
        self.assertEqual((log.speaker(34), log.speaker(119)), ("Tithian", "Herald"))

    def test_round_status_keeps_the_order_in_view(self):
        log = make_game()
        log.game.game_time = lambda: 600
        log.game.whose_turn = lambda: 1
        log._round_time, log.round_number = 600, 3
        log.round_order = [(0, "Dag", 25), (1, "Daaki", 22), (2, "Jellybelly", 20), (0x29, "Mountain Stalker", 18)]
        log._acted = {0}
        struct.pack_into("<h", log.guest.mem, CREATURES + 2 * game.CREATURE_SIZE, 0)  # Jellybelly is down
        struct.pack_into("<h", log.guest.mem, CREATURES + 0 * game.CREATURE_SIZE, 30)
        struct.pack_into("<h", log.guest.mem, CREATURES + 1 * game.CREATURE_SIZE, 30)
        struct.pack_into("<h", log.guest.mem, CREATURES + STALKER * game.CREATURE_SIZE, 30)
        status = log.round_status()
        self.assertEqual(status["round"], 3)
        self.assertEqual(status["now"], ("Daaki", 22))
        self.assertEqual(status["next"], [("Mountain Stalker", 18)])
        self.assertEqual(status["done"], [("Dag", 25)])
        self.assertEqual(status["down"], [("Jellybelly", 20)])
        table = log.game.combatant_creature  # killed: the creature has left the fight's table
        log.game.combatant_creature = lambda c: None if c == 0x29 else table(c)
        self.assertEqual(log.round_status()["down"], [("Jellybelly", 20), ("Mountain Stalker", 18)])
        log.game.combatant_creature = table
        log.game.game_time = lambda: 600 + dicelog.FIGHT_GAP + 1  # the fight is over
        self.assertIsNone(log.round_status())

    def test_round_status_gone_with_a_game_loaded(self):
        """An earlier save loaded in the middle of a fight (_party_check: the game's clock gone back): the
        round left behind isn't the loaded game's (the window's round line, the panel's header), nor is
        it back when the clock comes round to its time again with no round rolled."""
        log = make_game()
        clock = [600]
        log.game.game_time = lambda: clock[0]
        log.game.whose_turn = lambda: 1
        log._party_check(now=100.0)  # (the party and its clock seen)
        log._round_time, log.round_number = 600, 3
        log.round_order = [(0, "Dag", 25), (1, "Daaki", 22), (0x29, "Mountain Stalker", 18)]
        for index in (0, 1, STALKER):
            struct.pack_into("<h", log.guest.mem, CREATURES + index * game.CREATURE_SIZE, 30)
        self.assertEqual(log.round_status()["now"], ("Daaki", 22))
        clock[0] = 300  # (a save from before the fight)
        log._party_check(now=200.0)
        self.assertIsNone(log.round_status())
        clock[0] = 610
        log._party_check(now=300.0)
        self.assertIsNone(log.round_status())

    def test_a_spells_hp_lines_end_with_a_game_loaded(self):
        """A spell rolled shortly before an earlier save is loaded (_party_check: the clock gone back) is
        not the loaded game's: once the load has settled, hit points changed with no roll of their own
        (a power's healing, a script's wound) are not put down to it ("regains 5 HP from Fireball")."""
        log = make_game()
        clock = [600]
        log.game.game_time = lambda: clock[0]
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)  # the first look
        log._party_check(now=0.5)  # (the party and its clock seen)
        log._spell_cast(FIREBALL, 1.0)
        clock[0] = 300  # (a save from before the spell)
        log.hp_changes(2.0)
        self.assertTrue(log._party_check(now=2.0))  # (the load: what is there is not news)
        after = 2.0 + dicelog.LOAD_SETTLE
        self.assertFalse(log._party_check(now=after))
        struct.pack_into("<h", m, stalker, 35)
        self.assertEqual(log.hp_changes(after), ["  Mountain Stalker now 35 HP (+5)"])
        struct.pack_into("<h", m, stalker, 28)
        self.assertEqual(log.hp_changes(after + 1.0), ["  Mountain Stalker now 28 HP (-7)"])

    def test_a_change_of_shape_heals_with_no_spell(self):
        """What a druid's change heals isn't put down to a spell or a poison rolled just before it."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        log._spell_cast(FIREBALL, 1.0)
        log._shape.healing[STALKER] = 5
        struct.pack_into("<h", m, stalker, 35)
        self.assertEqual(log.hp_changes(1.1), ["  Mountain Stalker now 35 HP (+5)"])
        struct.pack_into("<h", m, stalker, 38)
        self.assertEqual(log.hp_changes(1.2), ["  Mountain Stalker regains 3 HP from Fireball, now 38 HP"])

    def test_a_mastyrials_healing_hides_no_hit(self):
        """The 3 HP a round are told by themselves: a hit for 3 beside them isn't "none of the 3 damage" (2026-12-26)."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        for damage in (3, 5):
            log._hit(STALKER, damage, 1.0)
            log._shape.live[STALKER], log._shape.mended[STALKER] = "mastyrial", 3
            struct.pack_into("<h", m, stalker, 33 - damage)
            self.assertEqual(log.hp_changes(1.1), ["  Mountain Stalker regains 3 HP, as a mastyrial does each round, now 33 HP",
                                                   f"  Mountain Stalker now {33 - damage} HP (-{damage})"])
            self.assertEqual(log.unhurt(1.1 + dicelog.HIT_WAIT, force=True), [])
            struct.pack_into("<h", m, stalker, 30)
            log.hp_changes(1.2)
        log._weapon_reason = lambda index: "crushing weapons can't hurt a mastyrial"
        log._hit(STALKER, 9, 2.0)
        log._shape.mended[STALKER] = 3
        struct.pack_into("<h", m, stalker, 33)
        self.assertEqual(log.hp_changes(2.1), ["  Mountain Stalker regains 3 HP, as a mastyrial does each round, now 33 HP"])
        self.assertEqual(log.unhurt(2.1 + dicelog.HIT_WAIT, force=True),
                         ["  Mountain Stalker takes none of the 9 damage: crushing weapons can't hurt a mastyrial"])

    def test_a_poison_heals_nobody(self):
        """A mastyrial's 3 HP are its body's, not "from Poison (30 damage)" (issue 1949); others' HP aren't a poison's either."""
        log = make_game()
        m = log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        log.hp_changes(0.5)
        log._spell_cast(177, 1.0)
        struct.pack_into("<h", m, stalker, 33)
        self.assertEqual(log.hp_changes(1.1), ["  Mountain Stalker now 33 HP (+3)"])
        struct.pack_into("<H", m, stalker + dicelog.CREATURE_KIND, 11)
        log._tables = types.SimpleNamespace(properties=[1 << monsters.MENDS_BIT if k == 11 else 0 for k in range(monsters.KIND_COUNT)])
        struct.pack_into("<h", m, stalker, 36)
        self.assertEqual(log.hp_changes(1.2), ["  Mountain Stalker regenerates 3 HP, now 36 HP"])
        struct.pack_into("<h", m, stalker, 44)
        log._spell_cast(FIREBALL, 1.3)
        log.hp_changes(1.3)
        struct.pack_into("<h", m, stalker, 47)
        self.assertEqual(log.hp_changes(1.4), ["  Mountain Stalker regenerates 3 HP, now 47 HP"])  # (any spell on)
        struct.pack_into("<h", m, stalker, 28)
        log.hp_changes(1.5)
        struct.pack_into("<h", m, stalker, 36)
        self.assertEqual(log.hp_changes(1.6), ["  Mountain Stalker regains 8 HP from Fireball, now 36 HP"])  # (not its 3)

    def talks(self):
        """A log, who the game says is talked to ([name]), and a conversation with these portraits."""
        log = make_game()
        struct.pack_into("<H", log.guest.mem, HDR + dicelog.TSR_SLOTS_OFF, 0x1800)  # spell slots out of the way
        talking_to = [None]
        log.game.talk_target = lambda: talking_to[0]
        log.game.talk_target_distance = lambda: 16  # (beside the party: a speech without replies counts)
        def conversation(*portraits, replies=False):
            data = b""
            for p in portraits:
                for kind, value, text in ((KIND_PORTRAIT, p, b""), (KIND_TEXT, 0, b"Hello. "), (KIND_TEXT, 0, b"END")):
                    data += bytes((0xFE, kind)) + struct.pack("<IHH", 0, value, len(text)) + text
            if replies:
                data += bytes((0xFE, dicelog.KIND_SHOW_REPLIES)) + struct.pack("<IHH", 0, 0, 0)
            data += bytes((0xFE, KIND_TEXT)) + struct.pack("<IHH", 0, 0, 5) + b"CLOSE"
            start = struct.unpack_from("<H", log.guest.mem, HDR + 126)[0]
            log.guest.mem[HDR + 0x800 + start:HDR + 0x800 + start + len(data)] = data
            struct.pack_into("<H", log.guest.mem, HDR + 126, start + len(data))
            log.lines(now=100.0)
            log.take_dialogue()
        return log, talking_to, conversation

    def test_speakers_learned_from_conversations(self):
        log, talking_to, conversation = self.talks()
        talking_to[0] = "Heir"
        self.assertEqual(log.speaker(190), "Portrait 190")  # (a face of ours that two people share)
        conversation(5, 190)  # two faces: a scene, can't tell who is who
        self.assertEqual(log.take_speakers(), {})
        conversation(0, 190)  # one face (and narration): that's the heir talking
        self.assertEqual(log.take_speakers(), {190: "Heir"})
        self.assertEqual(log.speaker(190), "Heir")
        talking_to[0] = "Dominy"
        conversation(26)  # a face the game gives several people: his name would be every serf's
        self.assertEqual(log.take_speakers(), {})
        log.learned_speakers[26] = "Dominy"  # (as an older Loader kept it)
        self.assertEqual(log.speaker(26), "Serf / Dominy")
        talking_to[0] = "Monster Trainer"
        conversation(100)  # Legcrusher's face is his alone: no name learned over it
        self.assertEqual(log.take_speakers(), {})
        self.assertEqual(log.speaker(100), "Legcrusher")
        talking_to[0] = None
        conversation(57)  # not started on anyone
        self.assertEqual(log.take_speakers(), {})
        log.speaker_names = {26: "Well master"}  # the player's name comes first
        self.assertEqual(log.speaker(26), "Well master")

    def test_no_speaker_learned_from_off_the_screen(self):
        log, talking_to, conversation = self.talks()
        talking_to[0] = "Silt Spawn"  # the giant chief speaks first: the last script's creature isn't on the screen
        log.game.talk_target_distance = lambda: 43 * 16
        conversation(188, replies=True)
        self.assertEqual(log.take_speakers(), {})
        talking_to[0] = "Giant Chief"
        log.game.talk_target_distance = lambda: 6 * 16
        conversation(188, replies=True)
        self.assertEqual(log.take_speakers(), {188: "Giant Chief"})

    def test_the_reply_chosen(self):
        log = make_game()
        m = log.guest.mem
        for n, text in enumerate((b"Yes", b"No", b"Maybe")):
            at = DS * 16 + game.REPLY_TEXTS + n * game.REPLY_SIZE
            m[at:at + len(text) + 1] = text + b"\0"
        m[DS * 16 + game.REPLY_CHOSEN] = 0xFF
        log.lines(now=1.0)
        self.assertEqual(log.take_dialogue(), [])
        m[DS * 16 + game.REPLY_CHOSEN] = 0  # the second row clicked, the list scrolled down one
        m[DS * 16 + game.REPLY_SCROLL] = 1
        log.lines(now=1.1)  # still flashing: told once it is over, with the answers' sum
        self.assertEqual(log.take_dialogue(), [])
        m[DS * 16 + game.REPLY_CHOSEN] = 0xFF
        log.lines(now=1.2)
        self.assertEqual([d.chosen for d in log.take_dialogue()], ["No"])
        log.lines(now=1.3)
        self.assertEqual(log.take_dialogue(), [])

    def test_a_reply_whose_flash_was_missed(self):
        # (playtest 2026-12-27: Uhubito's "Is there an inn where I can rest in town?" left out of the Journal)
        log = make_game()
        m, waiting = log.guest.mem, []
        m[DS * 16 + game.REPLY_CHOSEN] = 0xFF
        m[DS * 16 + game.REPLY_SUM] = 250
        log.text = type("Text", (), {"poll": staticmethod(lambda: [waiting.pop(0) for _ in waiting[:]])})()

        def text(words):
            waiting.append(textlog.TextRecord(textlog.KIND_TEXT, 0, 0, words))

        def ask(*replies):
            waiting.extend(textlog.TextRecord(textlog.KIND_REPLY, 0, 0, r) for r in ("What do you say?", *replies))
            waiting.append(textlog.TextRecord(textlog.KIND_SHOW_REPLIES, 0, 0, ""))

        def answer(row, flashed=False):
            m[DS * 16 + game.REPLY_SUM] = (m[DS * 16 + game.REPLY_SUM] + row + 1) & 0xFF
            if flashed:
                log._replies.append((row, "seen"))

        def told(now):
            log.lines(now=now)
            return [d.chosen or d.text or d.replies for d in log.take_dialogue()]
        log.lines(now=1.0)
        text("Tyr is a marvelous city.")
        ask("Is there an inn?", "Farewell.")
        self.assertEqual(told(1.1), ["Tyr is a marvelous city."])
        self.assertEqual(told(1.2), [])
        answer(0)  # its words and the next list come before the next look
        text("Yes, the Roost.")
        ask("Thanks.", "Where?", "Farewell.")
        self.assertEqual(told(1.3), ["Is there an inn?", "Yes, the Roost."])
        answer(2, flashed=True)  # (a flash seen: once)
        self.assertEqual(told(1.4), ["seen"])
        self.assertEqual(told(1.5), [])
        ask("Yes", "No")
        answer(1)  # a key pressed ahead: the list and its answer in one look (the sum past 255 here)
        self.assertEqual(told(1.6), [["Yes", "No"], "No"])

        # The Sage's item list and Notaku's question, both picked between
        # passes. The answer belongs to the old list even as the next opens.
        fruit = ["Guava", "Blue Pear", "Banana", "Apple", "Lemon", "Purple Grapes"]
        ask(*fruit)
        self.assertEqual(told(1.7), [fruit])
        answer(4)
        text("The sour taste of a lemon clears the mind.")
        ask("Where is Cedrilte?", "Goodbye.")
        self.assertEqual(told(1.8), ["Lemon", "The sour taste of a lemon clears the mind."])
        answer(0)
        self.assertEqual(told(1.9), ["Where is Cedrilte?"])
        self.assertEqual(told(2.0), [])

    def test_a_reply_flashed_between_two_passes(self):
        # Dark Sun Recompiled flashes a reply for about 7 ms: only the stats thread's millisecond
        # looks see it, and the next pass still tells it, each one once (the same row twice too).
        log = make_game()
        m = log.guest.mem
        for n, text in enumerate((b"Yes", b"No")):
            at = DS * 16 + game.REPLY_TEXTS + n * game.REPLY_SIZE
            m[at:at + len(text) + 1] = text + b"\0"
        m[DS * 16 + game.REPLY_CHOSEN] = 0xFF
        log.lines(now=1.0)
        log.take_dialogue()
        for row in (1, 1):
            m[DS * 16 + game.REPLY_CHOSEN] = row
            log._answer_stats()
            m[DS * 16 + game.REPLY_CHOSEN] = 0xFF
            log._answer_stats()
        log.lines(now=1.1)
        self.assertEqual([d.chosen for d in log.take_dialogue()], ["No", "No"])
        log.lines(now=1.2)
        self.assertEqual(log.take_dialogue(), [])

    def test_no_hp_or_psp_news_while_a_game_loads(self):
        log = make_game()
        m = log.guest.mem
        log.lines(now=10.0)
        m[CREATURES + game.CREATURE_NAME:CREATURES + game.CREATURE_NAME + 4] = b"Tavi"  # another game
        struct.pack_into("<h", m, CREATURES + game.CREATURE_PSP, 40)
        struct.pack_into("<h", m, CREATURES, 25)
        self.assertEqual([l for l in log.lines(now=10.5) if "HP" in l or "PSP" in l], [])
        struct.pack_into("<h", m, CREATURES + game.CREATURE_PSP, -4096)  # half-loaded, after the pause
        log.lines(now=20.0)
        struct.pack_into("<h", m, CREATURES + game.CREATURE_PSP, 418)
        self.assertEqual([l for l in log.lines(now=21.0) if "PSP" in l], [])


class InitiativeTests(unittest.TestCase):
    def setUp(self):
        self.log = log = make_game()
        m = log.guest.mem
        m[CREATURES + game.CREATURE_ABILITIES + 1] = 17  # Dag: DEX 17
        m[CREATURES + game.CREATURE_SIZE + game.CREATURE_ABILITIES + 1] = 12  # Daaki: DEX 12
        m[DS * 16 + game.DEX_INITIATIVE + 17] = 2
        m[DS * 16 + game.DEX_INITIATIVE + 16] = 1  # the stalker's DEX 16
        set_effects(log, [(0, 1, 22)])  # Dag is hasted
        self.table = (LOAD_SEG + game.INITIATIVE_SEG) * 16 + game.INITIATIVE_OFF

    def roll(self, creature, roll, tie, score):
        """The game's two rolls for a creature, and the score it keeps."""
        struct.pack_into("<hh", self.log.guest.mem, self.table + creature * 4, score, tie)
        out = self.log.describe(entry(raw_for(roll + 1, 10), dicelog.INITIATIVE_ROLL), now=1.0)
        return out + self.log.describe(entry(raw_for(tie + 1, 200), dicelog.INITIATIVE_TIE), now=1.0)

    def test_round_order(self):
        self.assertEqual(self.roll(0, 3, 50, 27), [])  # 20 + 3 + 2 DEX + 2 Hasted
        self.assertEqual(self.roll(1, 7, 120, 27), [])
        self.assertEqual(self.roll(STALKER, 9, 10, 30), [])
        self.assertEqual(self.log.lines(now=1.1), [])  # waits for the rest of the round's rolls
        self.assertEqual(self.log.lines(now=2.0), [
            "Initiative: Mountain Stalker 30, Daaki 27, Dag 27",
            "    Mountain Stalker 30 = 20 + 9 (0-9 roll) +1 DEX",
            "    Daaki 27 = 20 + 7 (0-9 roll), tie broken by 120 (0-199 roll)",
            "    Dag 27 = 20 + 3 (0-9 roll) +2 DEX +2 Hasted, tie broken by 50 (0-199 roll)"])

    def test_shown_before_the_rounds_first_attack(self):
        self.roll(0, 3, 50, -1)  # already acted: its score is gone, but the tie-break roll stays
        out = self.log.describe(entry(raw_for(14, 20), dicelog.ATTACK_SITE,
                                      words(0, 0, 0, 0, 0x29, 0, 0, 0, 0, 0, 0)), now=1.1)
        self.assertEqual(out[:2], ["Initiative: Dag 27",
                                   "    Dag 27 = 20 + 3 (0-9 roll) +2 DEX +2 Hasted"])

    def test_a_side_that_surprises_rolls_nothing(self):
        """Wake's fights begun by surprise (#1992): 30 and DEX, before the rolls that tie."""
        surprise = (LOAD_SEG + game.INITIATIVE_SEG) * 16 + 6
        with mock.patch.object(game, "SURPRISE_OFF", 6):
            struct.pack_into("<hh", self.log.guest.mem, self.table + STALKER * 4, 31, 200)
            self.log.guest.mem[surprise] = 0xFF  # (no side did: an old fight's numbers)
            self.assertEqual(self.log.game.surprisers(self.log.game.combatants(), self.log.game.initiative(32)), [])
            self.log.guest.mem[surprise] = 1
            self.roll(0, 7, 50, 31)
            self.assertEqual(self.log.lines(now=2.0)[:3], [
                "Initiative: Mountain Stalker 31, Dag 31",
                "    Mountain Stalker 31 = 30 for surprise, no roll +1 DEX",
                "    Dag 31 = 20 + 7 (0-9 roll) +2 DEX +2 Hasted, tie broken by 50 (0-199 roll)"])


CLOCK = 0x6F000  # where the fake game keeps its clock


def set_clock(log, seconds):
    m = log.guest.mem
    m[DS * 16 + game.GAME_TIME_PTR:DS * 16 + game.GAME_TIME_PTR + 4] = far(CLOCK)
    m[DS * 16 + game.GAME_TIME_SCALE] = 1
    struct.pack_into("<i", m, CLOCK, seconds)



def fight_on(log, on: bool = True) -> None:
    """The game's own "a fight is on" (game.fight_on: FIGHT_STATE_ON), as its rest and USE screen read it."""
    at = (log.game.ds - game.FIGHT_STATE_FROM_DS) * 16 + game.FIGHT_STATE_ON
    struct.pack_into("<H", log.guest.mem, at, int(on))

class RoundAndTurnTests(unittest.TestCase):
    def setUp(self):
        self.log = make_game()
        self.table = (LOAD_SEG + game.INITIATIVE_SEG) * 16 + game.INITIATIVE_OFF

    def round(self, seconds):
        set_clock(self.log, seconds)
        fight_on(self.log)
        struct.pack_into("<hh", self.log.guest.mem, self.table, 25, 50)
        self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=1.0)
        self.log.describe(entry(raw_for(51, 200), dicelog.INITIATIVE_TIE), now=1.0)
        return self.log.initiative_lines()[0]

    def test_rounds_count_up_and_restart_after_a_gap(self):
        self.assertEqual(self.round(600), "Round 1: Dag 25")
        self.assertEqual(self.round(660), "Round 2: Dag 25")
        self.assertEqual(self.round(5000), "Round 1: Dag 25")  # a new fight

    def test_a_caught_thiefs_mark_ends_with_the_first_round(self):
        """pickpocket.CAUGHT_NUMBER: 1 from the catch to the fight, so a later blow isn't answered as a theft."""
        from dsloader import pickpocket
        with mock.patch.object(game, "numbers_pointer", return_value=0x9F000):
            self.log._mark_caught(True)
            self.assertEqual(self.log.game.number(pickpocket.CAUGHT_NUMBER), 1)
            self.assertEqual(self.log.initiative_lines(), [])  # (no roll yet: the person hasn't spoken)
            self.assertEqual(self.log.game.number(pickpocket.CAUGHT_NUMBER), 1)
            self.round(600)
            self.assertEqual(self.log.game.number(pickpocket.CAUGHT_NUMBER), 0)

    def initiative(self, combatant, tie, fight, number):
        self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=1.0)
        self.log.describe(entry(raw_for(tie + 1, 200), dicelog.INITIATIVE_TIE,
                                initiative=(combatant, fight, number)), now=1.0)

    def test_round_context_ignores_stale_and_duplicate_ties(self):
        m = self.log.guest.mem
        things = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
        for combatant, creature in enumerate((2, 0, 1)):
            struct.pack_into("<Bh", m, things + combatant * 3, 2, creature)
        # Jellybelly didn't roll. His old tie could extend the apparent last round into round 3.
        for creature, tie in enumerate((50, 50, 40)):
            struct.pack_into("<hh", m, self.table + creature * 4, -1, tie)
        set_clock(self.log, 600)
        self.initiative(1, 50, 1, 1)
        self.assertEqual(self.log.initiative_lines()[0], "Round 1: Dag 25")
        self.log.last_ac[STALKER] = 3

        set_clock(self.log, 840)
        for number, ties in enumerate(((10, 20), (30, 40), (50, 50)), start=2):
            for combatant, tie in enumerate(ties, start=1):
                self.initiative(combatant, tie, 1, number)
        out = self.log.initiative_lines()
        self.assertEqual(out[:2], ["Rounds 2-3 go by at once: no one in the fight can act",
                                   "Round 4: Dag 25, Daaki 25"])
        self.assertEqual(self.log.round_order, [(1, "Dag", 25), (2, "Daaki", 25)])
        self.assertEqual(self.log.round_number, 4)
        self.assertTrue(combatlog.header(self.log.round_status()).startswith("Round 4"))
        self.assertEqual(self.log.last_ac[STALKER], 3)

    def test_a_dead_members_old_tie_break_is_not_taken_for_a_roll(self):
        """Wake's helper gives no combatant: a dead Clk'whrr stood in round 8's order with Meggyn's roll (Codex, 2027-01-01)."""
        m = self.log.guest.mem
        for creature, (score, hp) in enumerate(((-1, 0), (25, 34))):
            struct.pack_into("<hh", m, self.table + creature * 4, score, 50)
            struct.pack_into("<h", m, CREATURES + creature * game.CREATURE_SIZE, hp)
        set_clock(self.log, 600)
        self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=1.0)
        self.log.describe(entry(raw_for(51, 200), dicelog.INITIATIVE_TIE), now=1.0)
        self.assertEqual(self.log.initiative_lines()[0], "Round 1: Daaki 25")

    def test_a_round_whose_rolls_come_slowly_has_one_heading(self):
        """The game finds each foe's way to the party before its roll: on a busy computer every foe's came
        after INITIATIVE_WAIT, and each got a "Round 6" of its own and was the whole order (2026-12-26)."""
        m = self.log.guest.mem
        set_clock(self.log, 600)
        for creature, (score, tie) in enumerate(((25, 50), (25, 40))):
            struct.pack_into("<hh", m, self.table + creature * 4, score, tie)
        self.initiative(0, 50, 1, 6)
        self.assertEqual(self.log.initiative_lines()[0], "Round 6: Dag 25")
        self.initiative(1, 40, 1, 6)
        self.assertEqual(self.log.initiative_lines(), ["    Daaki 25 = 20 + 5 (0-9 roll), tie broken by 40 (0-199 roll)"])
        self.assertEqual(self.log.round_order, [(0, "Dag", 25), (1, "Daaki", 25)])
        self.assertEqual(self.log.round_number, 6)
        self.initiative(0, 50, 1, 7)  # the next round's, and another fight's, are their own
        self.assertEqual(self.log.initiative_lines()[0], "Round 7: Dag 25")
        self.assertEqual(self.log.round_order, [(0, "Dag", 25)])
        self.initiative(1, 40, 2, 1)
        self.assertEqual(self.log.initiative_lines()[0], "Round 1: Daaki 25")
        self.assertEqual(self.log.round_order, [(1, "Daaki", 25)])

    def test_round_context_counts_rounds_lost_from_the_ring(self):
        """A long burst of skipped rounds overruns the ring (2026-11-20: rounds 4-383 played in two
        seconds, "rolls came too fast to record"): the tie-breaks left are only the last rounds'. In
        the same fight the burst still starts after the last round shown, not at the oldest left."""
        set_clock(self.log, 600)
        struct.pack_into("<hh", self.log.guest.mem, self.table, 25, 50)
        self.initiative(0, 50, 1, 3)
        self.assertEqual(self.log.initiative_lines()[0], "Round 3: Dag 25")
        self.initiative(0, 50, 1, 232)  # (rounds 4-231's entries lost)
        self.initiative(0, 50, 1, 384)
        self.assertEqual(self.log.initiative_lines()[:2], [
            "Rounds 4-383 go by at once: no one in the fight can act", "Round 384: Dag 25"])
        self.assertEqual(self.log.round_number, 384)

    def test_round_context_counts_new_fights_and_midfight_attachment(self):
        set_clock(self.log, 600)
        struct.pack_into("<hh", self.log.guest.mem, self.table, 25, 50)
        self.initiative(0, 50, 9, 7)
        self.assertEqual(self.log.initiative_lines()[0], "Round 7: Dag 25")
        self.log.last_ac[STALKER] = 3
        # The first round of the next fight needn't advance the clock.
        self.initiative(0, 50, 10, 1)
        self.initiative(0, 50, 10, 2)
        self.assertEqual(self.log.initiative_lines()[:2], [
            "Round 1 goes by at once: no one in the fight can act", "Round 2: Dag 25"])
        self.assertNotIn(STALKER, self.log.last_ac)

    def fight_before(self):
        """Fight 9, round 1, shown: Dag stumbled (a dance of -1, 8 rounds) and fights wild."""
        set_clock(self.log, 600)
        struct.pack_into("<hh", self.log.guest.mem, self.table, 25, 50)
        self.initiative(0, 50, 9, 1)
        self.log.initiative_lines()
        self.log._dances.left[0] = 8
        self.log._dances._set(self.log.game, self.log.tsr_hdr, 0, -1)
        self.log._wild.fighting[0] = True
        self.log._wild._write(self.log.game, self.log.tsr_hdr)

    def kit_bytes(self):
        return self.log.guest.mem[HDR + dance.TSR_DANCE], self.log.guest.mem[HDR + wild.TSR_WILD]

    def test_dance_and_wild_fighting_end_with_a_fight_whose_end_went_unseen(self):
        """The next fight's first rounds lost from the ring: the last one's dance and Wild Fighting are
        over all the same (#1333)."""
        self.fight_before()
        self.assertEqual(self.kit_bytes(), (0xFF, 0x11))
        self.log._forget_partial_rolls()
        self.initiative(0, 50, 10, 20)
        self.assertEqual(self.log.initiative_lines()[0], "Round 20: Dag 25")
        self.assertEqual((self.log._dances.left, self.log.game.dance, self.log.game.wild), ({}, {}, {}))
        self.assertEqual(self.kit_bytes(), (0, 0))

    def test_dance_and_wild_fighting_kept_in_the_same_fight(self):
        """Rounds lost within one fight: the dance has run on by as many, Wild Fighting is kept."""
        self.fight_before()
        self.log._forget_partial_rolls()
        self.initiative(0, 50, 9, 4)
        self.log.initiative_lines()
        self.assertEqual((self.log._dances.left, self.kit_bytes()), ({0: 5}, (0xFF, 0x11)))
        self.initiative(0, 50, 9, 20)
        self.log.initiative_lines()
        self.assertEqual((self.log._dances.left, self.kit_bytes()), ({}, (0, 0x11)))

    def test_dance_and_wild_fighting_kept_as_the_log_attaches_midfight(self):
        """No fight known yet: what is on is this fight's."""
        self.fight_before()
        self.log._initiative_fight = None
        self.initiative(0, 50, 9, 3)
        self.log.initiative_lines()
        self.assertEqual(self.kit_bytes(), (0xFF, 0x11))

    def test_rounds_played_through_at_once(self):
        """With no one able to act (2026-11-20: the whole party Paralyzed, the foes held) the game
        plays round after round in a blink, nothing rolled but initiative: the log gets several
        rounds' rolls at once. Not a new fight's "Round 1" listing them all, most as "?" (the table
        keeps only the last round's tie-breaks): the rounds passed, then the last one's order."""
        m = self.log.guest.mem
        self.assertEqual(self.round(600), "Round 1: Dag 25")
        set_clock(self.log, 840)  # three rounds, each rolled for Dag (combatant 0), then Daaki (1)
        for tie_dag, tie_daaki in ((10, 20), (30, 40), (50, 60)):
            for creature, tie in ((0, tie_dag), (1, tie_daaki)):
                struct.pack_into("<hh", m, self.table + creature * 4, -1, tie)  # (turns passed: no score)
                self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=1.0)
                self.log.describe(entry(raw_for(tie + 1, 200), dicelog.INITIATIVE_TIE), now=1.0)
        out = self.log.initiative_lines()
        self.assertEqual(out[:2], ["Rounds 2-3 go by at once: no one in the fight can act",
                                   "Round 4: Daaki 25, Dag 25"])
        self.assertNotIn("?", " ".join(out))
        self.assertEqual(self.log.round_number, 4)
        self.assertEqual(self.round(900), "Round 5: Dag 25")  # the same fight
        set_clock(self.log, 960)  # one round passed, and the last heading's time a round ahead
        #                           (2026-11-20: read once the next round's 60 seconds were on)
        for _ in range(2):
            self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=1.0)
            self.log.describe(entry(raw_for(51, 200), dicelog.INITIATIVE_TIE), now=1.0)
        self.assertEqual(self.log.initiative_lines()[:2], [
            "Round 6 goes by at once: no one in the fight can act", "Round 7: Dag 25"])

    def test_rolls_that_dont_make_whole_rounds_stay_one(self):
        """Rolls the table can't account for in rounds (a log started mid-round, a roll matching
        no one): one heading, as before, and no rounds counted as passed."""
        m = self.log.guest.mem
        self.assertEqual(self.round(600), "Round 1: Dag 25")
        set_clock(self.log, 660)
        for creature, tie in ((0, 10), (1, 20), (0, 30)):  # three rolls: not whole rounds of two
            struct.pack_into("<hh", m, self.table + creature * 4, 25, tie)
            self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=1.0)
            self.log.describe(entry(raw_for(tie + 1, 200), dicelog.INITIATIVE_TIE), now=1.0)
        self.assertEqual(self.log.initiative_lines()[0], "Round 2: Dag 25, Daaki 25")  # (nobody known by the third)
        # (the pair's rolls twice, the clock not on a round since the last heading: no round passed)
        for creature, tie in ((0, 70), (1, 80)):
            struct.pack_into("<hh", m, self.table + creature * 4, 25, tie)
        for tie in (70, 80, 70, 80):
            self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=1.0)
            self.log.describe(entry(raw_for(tie + 1, 200), dicelog.INITIATIVE_TIE), now=1.0)
        self.assertTrue(self.log.initiative_lines()[0].startswith("Round 3: "))

    def test_monsters_acs_forgotten_in_a_new_fight(self):
        """The game reuses creature records: an AC from an earlier fight (the opening fight's
        Defiler, AC -9) isn't the new monster's in its Look box; the party's are kept."""
        self.round(600)
        self.log.last_ac.update({0: 4, 7: -9})
        self.assertEqual(self.round(660), "Round 2: Dag 25")
        self.assertEqual(self.log.last_ac, {0: 4, 7: -9})  # the same fight
        self.round(5000)
        self.assertEqual(self.log.last_ac, {0: 4})

    def test_whose_turn(self):
        m = self.log.guest.mem
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 0x29)
        set_clock(self.log, 600)
        self.assertEqual(self.log.turn_lines(), [])  # no fight yet
        self.round(600)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 1)
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])
        self.assertEqual(self.log.turn_lines(), [])  # still Daaki's
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 0x29)
        self.assertEqual(self.log.turn_lines(), ["Mountain Stalker's turn"])

    def test_no_turn_before_the_first_round(self):
        """The next fight on, its first round not rolled yet: whoever the game has there takes no turn (the log had
        "C'lex'at's turn", then "Round 1", then the turn again, 2026-12-27)."""
        m = self.log.guest.mem
        self.round(600)
        self.log._kits_due = True  # (the last fight seen over)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 1)
        self.assertEqual(self.log.turn_lines(), [])
        self.log._kits_due = False  # (as the round is rolled)
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])

    def test_no_turn_out_of_a_fight(self):
        """Just after a fight (game time barely moves out of one) the leader changed: whose turn
        changes, but the game's own test says no fight is on: no turn line, and so no thief's hiding
        rolled."""
        m = self.log.guest.mem
        self.round(600)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 1)
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])
        fight_on(self.log, False)  # (the fight over)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 0)
        self.assertEqual(self.log.turn_lines(), [])

    def test_hiding_ends_with_the_fight(self):
        """A thief still hidden when the fight ends (no turn after hers) comes out of hiding: no
        longer drawn see-through after the fight (Daaki, 2026-12-06); while the fight is on, kept."""
        from dsloader import stealth
        m = self.log.guest.mem
        word = HDR + stealth.TSR_STEALTH
        self.round(600)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 1)
        self.log.turn_lines()
        struct.pack_into("<H", m, word, 1 << 1)  # (she hid on her turn)
        self.assertEqual(self.log.turn_lines(), [])
        self.assertEqual(struct.unpack_from("<H", m, word)[0], 2)  # (the fight on: still hidden)
        fight_on(self.log, False)  # (the last foe down in her turn: the turn word stays hers)
        self.assertEqual(self.log.turn_lines(), [])
        self.assertEqual(struct.unpack_from("<H", m, word)[0], 0)

    def test_last_turn_then_first_turn(self):
        """Last in one round and first in the next: a new turn (a thief hides again); someone
        else first: the last round's last turn isn't taken for a new one meanwhile; one first
        who can't act (out cold) passed over."""
        m = self.log.guest.mem
        stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", m, stalker, 30)
        m[stalker + game.CREATURE_STATUS] = game.STATUS_OKAY
        self.round(600)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 1)
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])
        self.log._hide_tried, self.log._hidden_since = {1}, {1: (12, 5)}
        self.round(660)
        self.assertEqual((self.log._hide_tried, self.log._hidden_since), (set(), {}))  # (a try a round)
        self.log.round_order = [(1, "Daaki", 25)]
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])
        self.round(720)
        self.log.round_order = [(0x29, "Mountain Stalker", 25), (1, "Daaki", 20)]
        self.assertEqual(self.log.turn_lines(), [])  # (still showing Daaki's last)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 0x29)
        self.assertEqual(self.log.turn_lines(), ["Mountain Stalker's turn"])
        # (the Stalker first in the next order but out cold: Daaki, last now, goes next)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 1)
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])
        self.round(780)
        m[stalker + game.CREATURE_STATUS] = game.OUT_COLD
        self.log.round_order = [(0x29, "Mountain Stalker", 25), (1, "Daaki", 20)]
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])
        # (a name in the order matched to no one, as in the arena's opening show: passed over)
        self.round(840)
        self.log.round_order = [(None, "Defiler", 29), (1, "Daaki", 20)]
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])

    def test_the_rounds_order_comes_before_its_first_turn(self):
        m = self.log.guest.mem
        self.round(600)
        set_clock(self.log, 660)  # the next round's rolls are in, but its order isn't shown yet
        self.log.describe(entry(raw_for(6, 10), dicelog.INITIATIVE_ROLL), now=5.0)
        self.log.describe(entry(raw_for(51, 200), dicelog.INITIATIVE_TIE), now=5.0)
        struct.pack_into("<h", m, DS * 16 + game.WHOSE_TURN, 1)
        self.assertEqual(self.log.turn_lines(), [])
        self.assertEqual(self.log.initiative_lines()[0], "Round 2: Dag 25")
        self.assertEqual(self.log.turn_lines(), ["Daaki's turn"])


class HitChanceTests(unittest.TestCase):
    def test_hit_chance(self):
        self.assertEqual(dicelog.hit_chance(4), 85)
        self.assertEqual(dicelog.hit_chance(1), 95)  # a 1 always misses
        self.assertEqual(dicelog.hit_chance(25), 5)  # a 20 always hits


CREATION = 0x6C000  # the character being made


def make_creation():
    """A dwarf Fighter/Thief on the creation screen; sheet 1 holds a Fighter/Thief whose hit points roll."""
    log = make_game()
    m = log.guest.mem
    m[DS * 16 + game.CREATION_SHEET_PTR:DS * 16 + game.CREATION_SHEET_PTR + 4] = far(CREATION)
    m[DS * 16 + game.CREATION_CREATURE_PTR:DS * 16 + game.CREATION_CREATURE_PTR + 4] = \
        far(CREATION + game.SHEET_SIZE)  # (the screen up: its creature straight after its sheet, game.creating)
    m[CREATION + game.SHEET_RACE] = 2
    m[CREATION + game.SHEET_CLASSES:CREATION + game.SHEET_CLASSES + 2] = bytes((3, 8))  # creation numbering
    tables = (LOAD_SEG + game.CREATION_SEG) * 16
    m[tables + game.CREATION_RACE_OFF + 2 * 6:tables + game.CREATION_RACE_OFF + 3 * 6] = \
        struct.pack("6b", 1, -1, 2, 0, 0, -2)
    sheet = SHEETS + 1 * game.SHEET_SIZE
    m[sheet + game.SHEET_RACE], m[sheet + game.SHEET_ABILITIES + 2] = 2, 10
    m[sheet + game.SHEET_CLASSES:sheet + game.SHEET_CLASSES + 2] = bytes((9, 17))
    hp = (LOAD_SEG + game.LEVEL_HP_SEG) * 16  # thieves roll d6; CON 17: +3 a level
    m[hp + 0x10 + 17], m[hp + 12:hp + 15], m[hp + game.LEVEL_HP_CON_BONUS + 17] = 3, bytes((6, 9, 2)), 3
    m[CREATURES + 1 * game.CREATURE_SIZE + game.CREATURE_ABILITIES + 2] = 17
    return log


def ability_rolls(log, ability, tries):
    """The four 4d4 rolls for an ability; returns the lines from the last die."""
    out = []
    parent = words(0x04BB, 0x54FA, 3, ability, 1, 10, 2)
    for faces in tries:
        for face in faces:
            out = log.describe(entry(raw_for(face, 4), dicelog.DICE_SITE, words(0, 0, 4, 4), parent,
                                     parent_code=dicelog.CREATION_ABILITY_RETURN[0]))
    return out


class CreationTests(unittest.TestCase):
    def test_abilities(self):
        log = make_creation()
        # best of 7, 11, 9, 10 = 11, +4, +1 dwarf = 16: above a Fighter's STR 9
        self.assertEqual(ability_rolls(log, 0, [(1, 2, 2, 2), (4, 4, 2, 1), (3, 3, 2, 1), (4, 3, 2, 1)]), [])
        # DEX: 4 + 4 - 1 dwarf = 7, raised to the Thief's 9
        ability_rolls(log, 1, [(1, 1, 1, 1)] * 4)
        # CON: +2 dwarf
        ability_rolls(log, 2, [(4, 4, 4, 1), (1, 1, 1, 1), (2, 2, 2, 2), (3, 3, 3, 3)])
        # CHA: 4 + 4 - 2 dwarf = 6, kept: neither class asks for CHA
        ability_rolls(log, 5, [(1, 1, 1, 1)] * 4)
        # (the lines come when the die stops)
        self.assertEqual(log.creation_lines(),
                         ["Character creation, STR 16: best of four 4d4 (7, 11, 9, 10) = 11, +4, +1 dwarf = 16",
                          "Character creation, DEX 9: best of four 4d4 (4, 4, 4, 4) = 4, +4, -1 dwarf = 7, "
                          "raised to 9 (the Thief's minimum)",
                          "Character creation, CON 19: best of four 4d4 (13, 4, 8, 12) = 13, +4, +2 dwarf = 19",
                          "Character creation, CHA 6: best of four 4d4 (4, 4, 4, 4) = 4, +4, -2 dwarf = 6"])

    def test_only_the_character_the_die_stops_on(self):
        """The die rolls whole characters while it tumbles: only the last is logged, each ability
        checked against the one the game shows (one whose rolls were missed, the game's)."""
        log = make_creation()
        ability_rolls(log, 0, [(4, 4, 4, 4)] * 4)  # a first character's STR 21...
        ability_rolls(log, 2, [(4, 4, 4, 4)] * 4)  # ... and CON 22
        ability_rolls(log, 0, [(1, 2, 2, 2), (4, 4, 2, 1), (3, 3, 2, 1), (4, 3, 2, 1)])  # the next: STR 16
        shown = CREATION + game.SHEET_SIZE + game.CREATURE_ABILITIES
        log.guest.mem[shown:shown + 6] = bytes((16, 12, 18, 10, 11, 6))  # its CON's rolls missed
        lines = log.creation_lines()
        self.assertEqual(lines[:3],
                         ["Character creation, STR 16: best of four 4d4 (7, 11, 9, 10) = 11, +4, +1 dwarf = 16",
                          "Character creation, DEX 12 (its rolls came too fast to record)",
                          "Character creation, CON 18 (its rolls came too fast to record)"])
        self.assertIn("Character creation: the six scores add up to 73", lines)  # (as the game shows them)

    def test_rolls_too_fast_for_the_ring(self):
        """The die tumbles faster than the ring is read: DSCLOG's own count and copy of each
        ability's four 4d4 (RL_TRY) give the lines for the character it stops on, and the rolls
        missed meanwhile go unmentioned."""
        log = make_creation()
        m = log.guest.mem
        log.lines(now=1.0)  # (the count as it was)
        shown = CREATION + game.SHEET_SIZE + game.CREATURE_ABILITIES
        m[shown:shown + 6] = bytes((16, 12, 18, 10, 11, 6))
        m[HDR + dicelog.TSR_TRIES:HDR + dicelog.TSR_TRIES + 24] = bytes(
            (7, 11, 9, 10, 8, 4, 5, 6, 12, 4, 4, 4, 6, 5, 5, 4, 7, 7, 6, 5, 4, 4, 4, 4))
        struct.pack_into("<H", m, HDR + dicelog.TSR_TRIES_SEQ, 24)
        log.missed = 40
        out = log.lines(now=2.0)
        self.assertNotIn("(40 rolls came too fast to record)", out)
        out = log.lines(now=2.5)
        self.assertEqual(out[:7], [
            "Character creation, STR 16: best of four 4d4 (7, 11, 9, 10) = 11, +4, +1 dwarf = 16",
            "Character creation, DEX 12 (its rolls came too fast to record)",  # (not the 11 they'd give)
            "Character creation, CON 18: best of four 4d4 (12, 4, 4, 4) = 12, +4, +2 dwarf = 18",
            "Character creation, INT 10: best of four 4d4 (6, 5, 5, 4) = 6, +4 = 10",
            "Character creation, WIS 11: best of four 4d4 (7, 7, 6, 5) = 7, +4 = 11",
            "Character creation, CHA 6: best of four 4d4 (4, 4, 4, 4) = 4, +4, -2 dwarf = 6",
            "Character creation: the six scores add up to 73"])
        self.assertEqual(log.lines(now=3.0), [])  # (once)

    def test_hit_points_against_the_game(self):
        """A hit point roll missed: the game's own total, with the rolls that were caught."""
        log = make_creation()
        for cls, sides, level, face in ((9, 10, 1, 10), (17, 6, 1, 3), (17, 6, 2, 6)):
            e = entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, 1, sides),
                      words(dicelog.CREATION_HP_CALLER, 0x54FA, 1, cls, level), parent_code=dicelog.LEVEL_HP_RETURN)
            log.describe(e)
        struct.pack_into("<h", log.guest.mem, CREATION + game.SHEET_MAX_HP, 21)
        self.assertEqual(log.creation_hp_lines(),
                         ["Character creation, hit points 21 (some of its rolls came too fast to record; those "
                          "caught: Fighter d10 per level: 10; Thief d6 per level: 3 + 6 = 19, +3 CON 17 on each of "
                          "3 dice = 28, / 2 classes = 14)"])

    def test_screen_left_before_the_lines(self):
        """Codex's #840: DONE or EXIT before the die's lines come moves the creation pointers to the party's
        first sheet and creature; its numbers are no missed roll's, and the lines are the rolls' own."""
        log = make_creation()
        set_rules(self, log, game.RULE_MULTI_HP)
        for cls, sides, level, face in ((9, 10, 1, 10), (9, 10, 2, 5), (17, 6, 1, 1), (17, 6, 2, 6)):
            e = entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, 1, sides),
                      words(dicelog.CREATION_HP_CALLER, 0x54FA, 1, cls, level), parent_code=dicelog.LEVEL_HP_RETURN)
            log.describe(e)
        m = log.guest.mem
        struct.pack_into("<h", m, SHEETS + game.SHEET_MAX_HP, 42)  # (the party's first: not the roll's)
        m[CREATURES + game.CREATURE_ABILITIES:CREATURES + game.CREATURE_ABILITIES + 6] = bytes((9, 9, 9, 9, 9, 9))
        m[DS * 16 + game.CREATION_SHEET_PTR:DS * 16 + game.CREATION_SHEET_PTR + 4] = far(SHEETS)
        m[DS * 16 + game.CREATION_CREATURE_PTR:DS * 16 + game.CREATION_CREATURE_PTR + 4] = far(CREATURES)
        lines = log.creation_lines()
        self.assertIn("Character creation, hit points 17: Fighter d10 per level: 10 + 5; Thief d6 per level: "
                      "1 + 6 = 22, +3 CON 17 on each of 4 dice = 34, / 2 classes = 17", lines)
        self.assertFalse([line for line in lines if "42" in line or "too fast" in line], lines)

    def test_screen_left_with_the_last_roll_still_queued(self):
        """Codex's review of the #840 fix: the screen left before the last roll's entry is read; the pointers
        then already on the party's, at the roll as at the lines."""
        for before in (3, 0):  # (moved before the last roll, or before them all)
            with self.subTest(moved_before_roll=before):
                log = make_creation()
                set_rules(self, log, game.RULE_MULTI_HP)
                m = log.guest.mem
                struct.pack_into("<h", m, SHEETS + game.SHEET_MAX_HP, 42)
                rolls = ((9, 10, 1, 10), (9, 10, 2, 5), (17, 6, 1, 1), (17, 6, 2, 6))
                for n, (cls, sides, level, face) in enumerate(rolls):
                    if n == before:
                        m[DS * 16 + game.CREATION_SHEET_PTR:DS * 16 + game.CREATION_SHEET_PTR + 4] = far(SHEETS)
                        m[DS * 16 + game.CREATION_CREATURE_PTR:DS * 16 + game.CREATION_CREATURE_PTR + 4] = \
                            far(CREATURES)
                    e = entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, 1, sides),
                              words(dicelog.CREATION_HP_CALLER, 0x54FA, 1, cls, level),
                              parent_code=dicelog.LEVEL_HP_RETURN)
                    log.describe(e)
                lines = log.creation_lines()
                self.assertFalse([line for line in lines if "42" in line or "too fast" in line], lines)
                self.assertTrue([line for line in lines if line.endswith("/ 2 classes = 17")], lines)

    def test_screen_left_with_null_pointers(self):
        """#840 too: a game loaded first leaves both pointers null; low memory is no missed roll either."""
        log = make_creation()
        set_rules(self, log, game.RULE_MULTI_HP)
        for cls, sides, level, face in ((9, 10, 1, 10), (9, 10, 2, 5), (17, 6, 1, 1), (17, 6, 2, 6)):
            e = entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, 1, sides),
                      words(dicelog.CREATION_HP_CALLER, 0x54FA, 1, cls, level), parent_code=dicelog.LEVEL_HP_RETURN)
            log.describe(e)
        m = log.guest.mem
        struct.pack_into("<h", m, game.SHEET_MAX_HP, 777)
        m[DS * 16 + game.CREATION_SHEET_PTR:DS * 16 + game.CREATION_SHEET_PTR + 8] = bytes(8)
        lines = log.creation_lines()
        self.assertIn("Character creation, hit points 17: Fighter d10 per level: 10 + 5; Thief d6 per level: "
                      "1 + 6 = 22, +3 CON 17 on each of 4 dice = 34, / 2 classes = 17", lines)
        self.assertFalse([line for line in lines if "777" in line or "too fast" in line], lines)

    def test_hit_points_shared(self):
        """RULE_MULTI_HP: as Demihuman Deities, CON's bonus (a warrior's, the character having a warrior
        class) on each die, the total shared between the classes."""
        log = make_creation()
        set_rules(self, log, game.RULE_MULTI_HP)
        for cls, sides, level, face in ((9, 10, 1, 10), (9, 10, 2, 5), (17, 6, 1, 1), (17, 6, 2, 6)):
            e = entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, 1, sides),
                      words(dicelog.CREATION_HP_CALLER, 0x54FA, 1, cls, level), parent_code=dicelog.LEVEL_HP_RETURN)
            self.assertEqual(log.describe(e), [])
        # (22 + CON 17's +3 on each of the 4 dice) / 2
        self.assertEqual(log.creation_hp_lines(),
                         ["Character creation, hit points 17: Fighter d10 per level: 10 + 5; Thief d6 per level: "
                          "1 + 6 = 22, +3 CON 17 on each of 4 dice = 34, / 2 classes = 17"])

    def test_hit_points_best_of_two(self):
        """RULE_HP_BEST: each level's die rolled twice, the better kept."""
        log = make_creation()
        set_rules(self, log, game.RULE_HP_BEST)
        for cls, sides, level, faces in ((9, 10, 1, (2, 10)), (9, 10, 2, (5, 1)), (17, 6, 1, (3, 3)), (17, 6, 2, (1, 6))):
            for face in faces:
                e = entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, 1, sides),
                          words(dicelog.CREATION_HP_CALLER, 0x54FA, 1, cls, level),
                          parent_code=dicelog.LEVEL_HP_RETURNS[1])
                self.assertEqual(log.describe(e), [])
        self.assertEqual(log.creation_hp_lines(),
                         ["Character creation, hit points 18: Fighter d10 per level: 10 (the better of 2 and 10) + "
                          "5 (the better of 5 and 1); Thief d6 per level: 3 (the better of 3 and 3) + "
                          "6 (the better of 1 and 6) = 24, +3 CON 17 on each of 4 dice = 36, / 2 classes = 18"])

    def test_recall(self):
        """RECALL (rollstore.py) puts a stored roll back with no die: its lines again, once the screen is still;
        not for a click on a score or the hit points, nor a new class."""
        log = make_creation()
        m = log.guest.mem
        m[DS * 16 + game.CREATION_CREATURE_PTR:DS * 16 + game.CREATION_CREATURE_PTR + 4] = \
            far(CREATION + game.SHEET_SIZE)  # (the screen up: game.creating)
        scores_at = CREATION + game.SHEET_SIZE + game.CREATURE_ABILITIES

        def roll(faces, scores, hp, now):
            for (cls, sides, level), face in zip(((9, 10, 1), (17, 6, 1), (17, 6, 2)), faces):
                log.describe(entry(raw_for(face, sides), dicelog.DICE_SITE, words(0, 0, 1, sides),
                                   words(dicelog.CREATION_HP_CALLER, 0x54FA, 1, cls, level),
                                   parent_code=dicelog.LEVEL_HP_RETURN), now)
            show(scores, hp)
            return log._creation_due(now + 1)

        def show(scores, hp):
            m[scores_at:scores_at + 6] = bytes(scores)
            struct.pack_into("<h", m, CREATION + game.SHEET_MAX_HP, hp)

        stored = roll((10, 3, 6), (16, 12, 17, 10, 11, 6), 14, 0.0)
        self.assertEqual(stored, ["Character creation, hit points 14: Fighter d10 per level: 10; Thief d6 per "
                                  "level: 3 + 6 = 19, +3 CON 17 on each of 3 dice = 28, / 2 classes = 14"])
        self.assertTrue(roll((2, 1, 1), (9, 13, 17, 8, 9, 10), 6, 2.0))  # (rolled again)
        show((16, 12, 17, 10, 11, 6), 14)  # (RECALL)
        self.assertEqual(log._creation_due(4.0), [])  # (not yet still)
        self.assertEqual(log._creation_due(4.1), [])
        self.assertEqual(log._creation_due(4.5),
                         ["Character creation: RECALL puts back the stored roll, as it was rolled:"] + stored)
        self.assertEqual(log._creation_due(5.0), [])  # (once)
        show((16, 12, 17, 10, 11, 7), 14)  # a click on CHA, then back: no recall
        show((16, 12, 17, 10, 11, 6), 14)
        self.assertEqual([log._creation_due(t) for t in (6.0, 7.0)], [[], []])
        show((16, 12, 17, 10, 11, 6), 15)  # the hit points clicked
        self.assertEqual([log._creation_due(t) for t in (8.0, 9.0)], [[], []])
        show((17, 12, 16, 10, 11, 6), 20)  # a roll changed by clicks before STORE, RECALLed
        self.assertEqual([log._creation_due(t) for t in (10.0, 11.0)],
                         [[], ["Character creation: RECALL puts back the stored roll: STR 17, DEX 12, CON 16, INT 10, "
                               "WIS 11, CHA 6; the six add up to 72; hit points 20"]])
        m[CREATION + game.SHEET_CLASSES] = 4  # a new class: no recall
        show((16, 12, 17, 10, 11, 6), 14)
        self.assertEqual([log._creation_due(t) for t in (12.0, 13.0)], [[], []])
        m[DS * 16 + game.CREATION_CREATURE_PTR:DS * 16 + game.CREATION_CREATURE_PTR + 4] = far(0)  # (the screen left)
        self.assertEqual(log._creation_due(14.0), [])
        self.assertFalse(log._creation_rolls)

    def test_hit_points_shown_without_creation_dice(self):
        """Scores rolled with no hit die seen as the creation screen's (the sequel's come as level lines): the
        hit points the screen shows follow them, so a RECALL gives them too."""
        log = make_creation()
        m = log.guest.mem
        m[DS * 16 + game.CREATION_CREATURE_PTR:DS * 16 + game.CREATION_CREATURE_PTR + 4] = far(CREATION + game.SHEET_SIZE)
        at = CREATION + game.SHEET_SIZE + game.CREATURE_ABILITIES
        m[at:at + 6] = bytes((16, 9, 19, 10, 11, 6))
        struct.pack_into("<h", m, CREATION + game.SHEET_MAX_HP, 54)
        ability_rolls(log, 0, [(1, 2, 2, 2), (4, 4, 2, 1), (3, 3, 2, 1), (4, 3, 2, 1)])
        self.assertEqual(log.creation_lines()[-1], "Character creation, hit points 54")

    def test_random_name(self):
        log = make_creation()
        e = entry(raw_for(16, 33), dicelog.DICE_SITE, words(0, 0, 1, 33), parent_code=dicelog.RANDOM_NAME_RETURNS[0])
        self.assertEqual(log.describe(e), ["Character creation: a name picked at random, 1d33 = 16"])

    def test_ravager_sound_picks_named_among_all_rolls_only(self):
        """Wake of the Ravager's combat sounds (by kind and sex: 1d12, 1d8, 1d5, 1d4): not bare "Dice:" lines."""
        for ret, sides in zip(dicelog.SOUND_PICK_RETURNS, (12, 8, 5, 4)):
            for show_all, want in ((False, []), (True, [f"    A fighter's sound picked at random: 1d{sides} = 2"])):
                log = make_creation()
                e = entry(raw_for(2, sides), dicelog.DICE_SITE, words(0, 0, 1, sides), parent_code=ret)
                self.assertEqual(log.describe(e, show_all), want)


if __name__ == "__main__":
    unittest.main()


class PassTests(unittest.TestCase):
    """A pass of the dice log (DiceLog.lines) keeps what it has read whatever fails after it."""

    def test_rolls_kept_when_a_later_step_fails(self):
        """An error after the rolls are described (hit points, effects, turns): the rolls' lines
        are returned all the same, with one line saying so; the same error again is not said
        again."""
        from unittest import mock
        log = make_game()
        log._panel_lines = log._panel_input = lambda *a: None  # (the combat log's panel out of it)
        with mock.patch.object(log, "poll", return_value=["e"]), \
                mock.patch.object(log, "count_charges"), \
                mock.patch.object(log, "describe", return_value=["Dag attacks: HIT"]), \
                mock.patch.object(log, "_after_rolls", side_effect=KeyError("gone")):
            first = log.lines(now=1.0)
            second = log.lines(now=2.0)
        self.assertEqual(first[0], "Dag attacks: HIT")
        self.assertTrue(first[1].startswith("Loader error in the dice log: KeyError"))
        self.assertEqual(second, ["Dag attacks: HIT"])

    def test_each_step_on_its_own(self):
        """A step of the pass failing leaves the steps after it to run (one failing once stopped
        every one after it, silently): said once; the game busy with its lists, nothing said;
        DOSBox gone (ProcessError) passed on."""
        from unittest import mock
        from dsloader.process import ProcessError
        log = make_game()
        log._panel_lines = log._panel_input = lambda *a: None  # (the combat log's panel out of it)
        with mock.patch.object(log, "_answer_look", side_effect=KeyError("new")), \
                mock.patch.object(log, "turn_lines", return_value=["Dag's turn"]):
            out = log._after_rolls(False, 1.0)
            again = log._after_rolls(False, 2.0)
        self.assertIn("Dag's turn", out)
        self.assertEqual(sum(line.startswith("Loader error in the dice log: KeyError") for line in out), 1)
        self.assertNotIn("KeyError", " ".join(again))  # (said once)
        self.assertIn("Dag's turn", again)
        self.assertEqual(log._step(mock.Mock(side_effect=itemgate.ItemsBusy("busy"))), [])
        self.assertEqual(log._step(mock.Mock(side_effect=struct.error("half made")), quiet=True), [])
        with self.assertRaises(ProcessError):
            log._step(mock.Mock(side_effect=ProcessError("gone")))

    def test_watches_go_on_past_a_failing_one(self):
        """The people's watches each on their own: Kalzith's stock busy, Semyon and Kurzak still
        watched in the same pass."""
        from unittest import mock
        log = make_game()
        with mock.patch.object(dicelog.kalzith, "stock", side_effect=itemgate.ItemsBusy("busy")), \
                mock.patch.object(dicelog.semyon, "watch") as semyon, \
                mock.patch.object(dicelog.kurzak, "watch") as kurzak:
            log._watches()
        semyon.assert_called_once()
        kurzak.assert_called_once()

    def test_the_pens_defiler_leaves_by_his_name(self):
        """What the pens' defiler leaves when killed is told by his name: Celgor's, the only defiler
        the pens have now (Daaki's, 2026-12-15: no Kalzith anywhere)."""
        from unittest import mock
        for result, who in ((dicelog.celgor.GONE, "Celgor"), (0, "Celgor")):
            log = make_game()
            with mock.patch.object(dicelog.kalzith, "loot", return_value=["Scroll of Blur"]), \
                    mock.patch.object(dicelog.celgor, "result", return_value=result):
                out = log._watches()
            self.assertIn(f"{who} leaves: Scroll of Blur", out)

    def test_monsters_mended_either_way(self):
        """Each pass mends the running game's manual monsters to the game's copy: the manual's with
        the spells as the manual has them (the copy's Stinking Cloud), the game's own without (the
        switch turned off after a game was saved with it on: monsters.mend's way back)."""
        from unittest import mock
        log = make_game()
        for manual in (True, False):
            with mock.patch.object(log.game, "spells_manual", return_value=manual), \
                    mock.patch.object(dicelog.monsters, "mend", return_value=[]) as mend:
                log._watches()
            mend.assert_called_once_with(log.game, manual)

    def test_error_key_by_where(self):
        """Errors told apart by kind and where they were raised, not their text: the same failure
        with another address in it each pass is one error (the window's and play.log's keys)."""
        def fail(addr):
            raise ValueError(f"write at {addr:#x} is outside guest RAM")
        keys = set()
        for addr in (0x10, 0x20, 0x30):
            try:
                fail(addr)
            except ValueError as e:
                keys.add(dicelog.error_key(e))
        self.assertEqual(len(keys), 1)
        try:
            raise KeyError("x")
        except KeyError as e:
            self.assertNotIn(dicelog.error_key(e), keys)
        self.assertEqual(dicelog.error_key(ValueError("never raised"))[0], "ValueError")

    def test_learned_kept_when_not_saved(self):
        """A pocket tried and a name learned that settings.json refused (held by an antivirus) are
        saved at the next call, not lost (the pocket could have been picked again)."""
        log = make_game()
        log.picked, log._picked_changed = {"Kurzak"}, True
        log._new_speakers = {5: "Kurzak"}

        def held(*_):
            raise OSError("in use")
        self.assertEqual(log.save_learned(held, held), ({}, True))
        saved = {}
        learned, failed = log.save_learned(lambda names: saved.update(names=names),
                                           lambda picked, known: saved.update(picked=picked))
        self.assertEqual((learned, failed), ({5: "Kurzak"}, False))
        self.assertEqual(saved, {"names": {5: "Kurzak"}, "picked": ["Kurzak"]})
        self.assertEqual(log.save_learned(held, held), ({}, False))  # (nothing new: nothing tried)

    def test_refused_write_said_once(self):
        """A write the Loader stopped (GuestMemory.refused, a deque) is said in the pass's lines
        once (slicing the deque raised TypeError, every pass from then on), and kept in the record
        for a crash report (it was cleared, and the report's list always empty)."""
        from collections import deque
        from unittest import mock
        log = make_game()
        log._panel_lines = log._panel_input = lambda *a: None  # (the combat log's panel out of it)
        log.guest.refused = deque(["2 bytes at 0x10 (low memory), from test"], maxlen=200)
        log.guest.refused_total = 1
        with mock.patch.object(log, "poll", return_value=[]), \
                mock.patch.object(log, "_after_rolls", return_value=[]):
            first = log.lines(now=1.0)
            second = log.lines(now=2.0)
            kept = len(log.guest.refused)
            log.guest.refused.extend(f"{n} bytes at 0x20 (low memory), from test" for n in range(5))
            log.guest.refused_total += 5
            third = log.lines(now=3.0)
        self.assertTrue(any("2 bytes at 0x10" in line for line in first), first)
        self.assertEqual((kept, second), (1, []))
        self.assertEqual(sum("bytes at 0x20" in line for line in third), 3)
        self.assertIn("(... and 2 more like it: all in a crash report.)", third)

    def test_half_seen_rolls_dropped_when_rolls_are_missed(self):
        """Dice of an NdS roll collected so far, and a save's natural d20, dropped when the ring
        overran (rolls missed): the next roll from that place starts afresh."""
        from unittest import mock
        log = make_game()
        log._panel_lines = log._panel_input = lambda *a: None  # (the combat log's panel out of it)
        log._dice[(1, 2, 3, 4)] = [5]
        log._save_rolls[(1, 2)] = 17

        def missed():
            log.missed += 3
            return []
        with mock.patch.object(log, "poll", side_effect=missed), \
                mock.patch.object(log, "_after_rolls", return_value=[]):
            out = log.lines(now=100.0)
        self.assertEqual((log._dice, log._save_rolls), ({}, {}))
        self.assertIn("(3 rolls came too fast to record)", out)

    def test_a_break_checks_first_roll_dropped_when_rolls_are_missed(self):
        """A break check's first roll kept (a 3: the game rolls no second), then a second roll read whose
        own first was among rolls missed: the game only rolls it after a 0, and the line says so, not the 3."""
        from unittest import mock
        log = make_game()
        log._panel_lines = log._panel_input = lambda *a: None  # (the combat log's panel out of it)
        log._last_attacker = "Dag"
        wooden = words(0, 0, 6, 10)  # (item 6, type 10: plain wood)
        self.assertEqual(log.describe(entry(raw_for(4, 8), dicelog.BREAK_ROLL_1, wooden)), [])

        def missed():
            log.missed += 3
            return [entry(raw_for(6, 20), dicelog.BREAK_ROLL_2, wooden)]
        with mock.patch.object(log, "poll", side_effect=missed), \
                mock.patch.object(log, "_after_rolls", return_value=[]):
            out = log.lines(now=100.0)
        self.assertIn("    Dag's Wooden Long Sword nearly broke: rolled 0 on 0-7, then 5 on 0-19 (two 0s break it)", out)

    def test_a_hit_dies_first_roll_dropped_when_rolls_are_missed(self):
        """RULE_HP_BEST's first of a level's two hit dice kept, its second among rolls missed: the level's
        next two rolls (gained again from a save loaded) are a pair of their own, not the first with the
        one kept and the second left for the pair after."""
        from unittest import mock
        log = make_game()
        log._panel_lines = log._panel_input = lambda *a: None
        set_rules(self, log, game.RULE_HP_BEST)

        def die(face):  # (party member 0, class 9 (fighter), new level 4)
            return entry(raw_for(face, 10), dicelog.DICE_SITE, words(0, 0, 1, 10), words(0, 0, 0, 9, 4))
        self.assertEqual(log.describe(die(9)), [])

        def missed():
            log.missed += 3
            return [die(3), die(5)]
        with mock.patch.object(log, "poll", side_effect=missed), \
                mock.patch.object(log, "_after_rolls", return_value=[]):
            out = log.lines(now=100.0)
        self.assertIn("Dag's 4th Fighter level: hit points d10 = 3 and 5, the better 5, doubled for a half-giant = 10",
                      out)
        self.assertIsNone(log._hp_first)


class LoadSeenTests(unittest.TestCase):
    """A save of the same party loaded: its clock goes back, and _party_check holds the news back
    (it once shared the clock _forget_undone_picks had just set, and saw no going back)."""

    def test_same_party_clock_back(self):
        from unittest import mock
        log = make_game()
        clock = [5000]
        with mock.patch.object(log.game, "game_time", side_effect=lambda: clock[0]), \
                mock.patch.object(log.game, "party_signature", return_value=b"party"):
            log._forget_undone_picks()
            log._party_check(now=100.0)
            self.assertFalse(log._party_check(now=200.0))  # (settled)
            log.game._light_region = (False, 41)
            clock[0] = 3000  # (an earlier save of the same party)
            log._forget_undone_picks()  # (as in a pass: it reads the clock first)
            self.assertTrue(log._party_check(now=300.0))
            self.assertIsNone(log.game._light_region)

    def test_a_members_fall(self):
        """A member who begins to die, then dies, is told after the wound's own line, once (2026-12-27: "Sarthana now 0/20
        HP (-1)" and no more)."""
        log, clock = make_game(), [5000]
        look = self._watched(log, clock)
        status = CREATURES + game.CREATURE_STATUS
        log.guest.mem[status] = 1
        said = {0: 5}
        log.tracker.said_hp = said.get
        self.assertEqual(look(5, 1), [])
        log.guest.mem[status] = 4
        self.assertEqual(look(0.5, 1), [])  # (its HP line not said yet)
        said[0] = -1
        self.assertEqual(look(5, 1), ["Dag is dying"])
        log.guest.mem[status] = 5
        self.assertEqual(look(5, 1), ["Dag has died"])
        log.guest.mem[status] = 1  # (raised)
        self.assertEqual(look(5, 1), [])

    def test_loaded_from_the_title_menu(self):
        """After a lost fight or RESTART the title menu's clock is 0, so the save's own is no going back; the names are the
        same (2026-12-27: Tezral -550 XP, and the area the save was made in autosaved again)."""
        log, clock = make_game(), [5000]
        look = self._watched(log, clock)
        self._xp(log, 8038, 6, 100)
        self.assertEqual(look(5, 1), [])
        clock[0] = 0
        self.assertEqual(look(20, dicelog.quicksave.AT_TITLE), [])
        self._xp(log, 7433, 6, 100)
        clock[0] = 4900
        self.assertEqual(look(2, dicelog.quicksave.AT_TITLE), [])
        self.assertEqual(look(20, dicelog.quicksave.ON_MAP), [])
        self.assertTrue(log._party_changed_at > 100.0 + 5 + 20)  # (a load, so no autosave: quicksave.tick's LOADING)

    def _xp(self, log, xp, level, max_hp):
        m = log.guest.mem
        struct.pack_into("<I", m, SHEETS, xp)
        m[SHEETS + game.SHEET_CLASSES], m[SHEETS + game.SHEET_LEVELS] = 10, level
        struct.pack_into("<h", m, SHEETS + game.SHEET_MAX_HP, max_hp)

    def _watched(self, log, clock):
        """A look at the party and its tracker, as a pass does it."""
        from unittest import mock
        at = [100.0]

        def look(seconds, screen):
            struct.pack_into("<H", log.guest.mem, DS * 16 + dicelog.quicksave.SCREEN_IS, screen)
            out = []
            for _ in range(int(seconds * 4)):
                at[0] += 0.25
                with mock.patch.object(log.game, "game_time", side_effect=lambda: clock[0]):
                    if not log._party_check(now=at[0]):
                        out += log.tracker.check(at[0])
            return out
        look.at = at
        return look

    def test_levels_not_told_again_after_a_way_out(self):
        """While a map is read (DS:0BC9h 4, some 6 s) the party's sheets are an older copy: neither its
        lower level nor the party's own coming back is news (2026-12-24: "Gerakis is now a 7th level
        Gladiator" after every way out). An award of the click that took the way out is still told."""
        log, clock = make_game(), [5000]
        here = [2]  # (the region)
        log.game.region = lambda: here[0]
        look = self._watched(log, clock)
        self._xp(log, 80486, 7, 138)
        self.assertEqual(look(5, 1), [])
        self._xp(log, 53863, 6, 120)
        self.assertEqual(look(6, 4), [])
        self._xp(log, 80486, 7, 138)
        clock[0], here[0] = 5010, 3
        self.assertEqual(look(70, 1), [])
        here[0] = 4
        self._xp(log, 53863, 6, 120)
        self.assertEqual(look(6, 4), [])
        self._xp(log, 80586, 7, 138)
        self.assertEqual(look(5, 1), ["XP gained:", "  Dag +100 XP"])

    def test_a_later_save_of_the_same_party(self):
        """The same party's save with a later clock loaded: its XP and levels are the save's, no gain (with
        a prime requisites' bonus written on the sheet) nor a loss told with the next kill
        (2026-12-24: Gerakis -39542 for a Druid's 2000)."""
        for xp, level in ((39878, 6), (91000, 8)):
            log, clock = make_game(), [5000]
            log.guest.mem[SHEETS + game.SHEET_ABILITIES] = 18
            look = self._watched(log, clock)
            self._xp(log, 80486, 7, 138)
            self.assertEqual(look(5, 1) + look(2, dicelog.quicksave.WINDOW_UP), [])
            self._xp(log, xp, level, 120)
            self.assertEqual(look(6, 4), [])
            clock[0] = 9000
            self.assertEqual(look(70, 1), [])
            self.assertEqual(struct.unpack_from("<I", log.guest.mem, SHEETS)[0], xp)
            self._xp(log, xp + 500, level, 120)
            self.assertEqual(look(2, 1), ["XP gained:", "  Dag +550 XP (+50 bonus: Gladiator, STR 18)"])

    def test_another_save_with_the_same_xp(self):
        """The same party's save with the same XP and a later clock is a load all the same: its other gear was "gone"
        and the last game's lines stayed on the panel (2026-12-27). A road's whole hours, asked for in a window too,
        are none, and what is gone there is still told."""
        up, on = dicelog.quicksave.WINDOW_UP, dicelog.quicksave.ON_MAP  # (F9's LOAD window leaves SCREEN_IS at 1)
        for later, load, before, region in ((9000, True, up, 3), (9000, True, on, 3), (4 * 3600 + 5, False, up, 3),
                                            (8 * 3600, False, up, 2), (30, False, on, 3), (10, True, on, 2)):
            log, clock = make_game(), [5000]
            here = [2]
            log.game.region = lambda here=here: here[0]
            look = self._watched(log, clock)
            log._items_pass(100.0)
            look(5, 1), look(2, before)
            log._panel.log.add(["Ulf now 4/35 HP (-3)"])
            at = log._party_changed_at
            log.itemwatch._started = True
            look(3, 4)
            clock[0], here[0] = 5000 + later, region
            look(1, 4), look(2, 1)
            self.assertEqual(log._party_changed_at > at, load, later)
            self.assertEqual(not log._panel.log.lines, load, later)
            self.assertEqual(not log.itemwatch._started, load, later)

    def test_a_load_whose_map_no_look_saw(self):
        """The Loader held up while a later save of the same party was loaded: no look saw its map read, and its XP was paid
        as a gain with the prime requisites' bonus, which the next save kept (issue 2122: Ashara +95,614). The clock tells,
        in the save's area or another. What play, a fight, a road, a rest and a wait put on the clock meanwhile is no
        load, and XP earned by then has its bonus."""
        hour = 3600
        for what, gone, region, held, fight, load in (
                ("a later save", 9000, 3, 1, False, True), ("one in the same area", 9000, 2, 1, False, True),
                ("one made soon after", 200, 2, 6, False, True), ("one from days later", 90 * hour + 700, 3, 6, False, True),
                ("one loaded in a fight", 9000, 2, 6, True, True),
                ("play", 9, 2, 6, False, False), ("a long hold", 90, 2, 60, False, False), ("a way out", 9, 3, 6, False, False),
                ("a road", 4 * hour + 9, 3, 6, False, False), ("a rest", 8 * hour + 9, 2, 1, False, False),
                ("a wait until dusk", hour + 2200, 2, 1, False, False), ("rounds of a fight", 240, 2, 3, True, False)):
            with self.subTest(what):
                log, clock, here = make_game(), [5000], [2]
                log.guest.mem[SHEETS + game.SHEET_ABILITIES] = 18
                log.game.region = lambda here=here: here[0]
                log.game.in_combat = lambda fight=fight: fight
                look = self._watched(log, clock)
                self._xp(log, 264566, 9, 100)
                self.assertEqual(look(5, 1), [])
                look.at[0] += held
                clock[0], here[0] = 5000 + gone, region
                self._xp(log, 265566, 9, 100)
                lines = look(10, 1)
                self.assertEqual(lines, [] if load else ["XP gained:", "  Dag +1,100 XP (+100 bonus: Gladiator, STR 18)"])
                self.assertEqual(struct.unpack_from("<I", log.guest.mem, SHEETS)[0], 265566 if load else 265666)
                self._xp(log, 266666, 9, 100)  # (and what is earned after it)
                self.assertTrue(look(2, 1)[1].endswith("bonus: Gladiator, STR 18)"))

    def test_a_missed_load_told_by_its_file(self):
        """A save with a clock on the hour, or whole hours ahead, looks like a wait or a road (Codex's review of #2110): its
        file, older than the last look, has the party and the clock of now. Not one made since, one of another clock or
        XP, nor one that can't be read: then it is a road with XP earned on it, and its bonus is paid. The same with the
        map's reading seen, and in a fight."""
        hour = 3600
        stock = (Path(__file__).parents[2] / "playtest" / "saves" / "pens-after-arena" / "SAVE01.SAV").read_bytes()
        for what, gone, region, fight, seen, save, load in (
                ("on the hour", 24 * hour + 2200, 3, False, False, {}, True),
                ("a day and 45 seconds ahead", 24 * hour + 45, 3, False, False, {}, True),
                ("its map's reading seen", 24 * hour + 2, 3, False, True, {}, True),
                ("a few seconds ahead", 60, 2, False, False, {}, True),
                ("some rounds ahead", 300, 2, True, False, {}, True),
                ("a road", 24 * hour + 45, 3, False, False, None, False),
                ("a save made since", 24 * hour + 45, 3, False, False, {"age": -1}, False),
                ("another clock", 24 * hour + 45, 3, False, False, {"clock": 300}, False),
                ("a later clock", 24 * hour + 45, 3, False, False, {"clock": -5}, False),
                ("other XP", 24 * hour + 45, 3, False, False, {"xp": 1}, False),
                ("no save", 24 * hour + 45, 3, False, False, {"data": b"GFFI"}, False)):
            with self.subTest(what), tempfile.TemporaryDirectory() as folder:
                log, clock, here = make_game(), [5000], [2]
                log.guest.mem[SHEETS + game.SHEET_ABILITIES] = 18
                log.game.region = lambda here=here: here[0]
                log.game.in_combat = lambda fight=fight: fight
                log._quick_dir = folder
                look = self._watched(log, clock)
                self._xp(log, 264566, 9, 100)
                self.assertEqual(look(5, 1), [])
                if seen:
                    look(1, 4)
                look.at[0] += 3
                clock[0], here[0] = 5000 + gone, region
                if save is not None:
                    self._xp(log, 265566 + save.get("xp", 0), 9, 100)
                    creatures = b"".join(log.game.creature(m).ljust(game.CREATURE_SIZE, b"\0") for m in range(game.PARTY_SIZE))
                    sheets = bytes(log.guest.mem[SHEETS:SHEETS + 8 * game.SHEET_SIZE])
                    data = save.get("data") or gff.write_gff(stock, {
                        **gff.read_gff(stock), ("SAVE", 5): creatures, ("SAVE", 6): sheets, ("SAVE", 39): struct.pack("<i", clock[0] - save.get("clock", 4))})
                    path = Path(folder, "SAVB03.SAV")
                    path.write_bytes(data)
                    written = time.time() - 60 * save.get("age", 1)
                    os.utime(path, (written, written))
                self._xp(log, 265566, 9, 100)
                lines = look(10, 1)
                self.assertEqual(lines, [] if load else ["XP gained:", "  Dag +1,100 XP (+100 bonus: Gladiator, STR 18)"])
                self.assertEqual(struct.unpack_from("<I", log.guest.mem, SHEETS)[0], 265566 if load else 265666)

    def test_a_pass_held_up_as_a_save_loads_still_lets_it_settle(self):
        """The pass that sees the load may have begun before it: the next one, LOAD_SETTLE later, tells nothing yet (played,
        2027-01-02: "Ashara now 74/74 HP, was 80/80")."""
        log, clock = make_game(), [5000]
        look = self._watched(log, clock)
        look(5, 1)
        clock[0] = 9000
        from unittest import mock
        with mock.patch.object(log.game, "game_time", side_effect=lambda: clock[0]):
            at = look.at[0]
            self.assertTrue(log._party_check(at))
            self.assertTrue(log._party_check(at + 6))
            self.assertTrue(log._party_check(at + 8))
            self.assertFalse(log._party_check(at + 6 + dicelog.LOAD_SETTLE))

    def test_someone_who_joins_keeps_the_panels_lines(self):
        log, clock = make_game(), [5000]
        look = self._watched(log, clock)
        look(5, 1)
        log._panel.log.add(["Ulf now 4/35 HP (-3)"])
        log._party = b"others"
        look(1, 1)
        self.assertEqual(len(log._panel.log.lines), 1)

    def test_an_earlier_save_loads_longer_than_it_settles(self):
        """An earlier save, known by its clock as its map begins to be read: still a load once the map is
        there, LOAD_SETTLE past."""
        log, clock = make_game(), [5000]
        look = self._watched(log, clock)
        self._xp(log, 39878, 6, 120)
        look(5, 1), look(2, dicelog.quicksave.WINDOW_UP)
        clock[0] = 3000
        self.assertEqual(look(7, 4), [])
        self._xp(log, 80486, 7, 138)
        self.assertEqual(look(70, 1), [])

    def test_default_party_again_in_a_new_game(self):
        """The game's own party's changes, once a session, are made again once the clock goes back
        (a new game from the menu, after the first one's party was made ready)."""
        from unittest import mock
        log = make_game()
        clock = [3000]
        with mock.patch.object(log.game, "game_time", side_effect=lambda: clock[0]):
            log._forget_undone_picks()
            log._party_done.add(("Gerakis", "kinds"))
            log._forget_undone_picks()
            self.assertEqual(log._party_done, {("Gerakis", "kinds")})  # (the same game)
            clock[0] = 100  # (a new game)
            log._forget_undone_picks()
            self.assertEqual(log._party_done, set())


class PanelLevelTests(unittest.TestCase):
    """The Options tab's combat log level, chosen while the panel shows, is kept: the panel takes
    it (it once put its own back, and saved that)."""

    def test_options_level_kept(self):
        from unittest import mock
        from dsloader import combatlog
        log = make_game()
        log._wheel = mock.Mock(take=mock.Mock(return_value=0))
        panel = log._panel
        panel.level = combatlog.SHORT
        log.combat_log_level = combatlog.DETAIL  # (the Options tab's radio)
        with mock.patch.object(type(panel), "shown", new_callable=mock.PropertyMock, return_value=True), \
                mock.patch.object(panel, "mouse"), mock.patch.object(log, "_update_panel") as update, \
                mock.patch.object(dicelog, "_remember") as remember:
            log._panel_input(1.0)
        self.assertEqual((log.combat_log_level, panel.level), (combatlog.DETAIL, combatlog.DETAIL))
        remember.assert_not_called()
        update.assert_called_once()


class RingAndAttachTests(unittest.TestCase):
    """The ring read robustly (a header or ring reading wrong said once, the log going on), the
    in-progress marker 0xFFFF told from the real seq 0xFFFF, and a re-attach starting afresh."""

    NENT, RING = 4, 0x100

    def ring(self, log, seq, widx, slots, nent=NENT, esize=Entry.SIZE):
        """The header at SEQ, slot WIDX next; SLOTS {slot: (seq, raw)}."""
        m = log.guest.mem
        struct.pack_into("<5H", m, HDR + 8, seq, widx, nent, esize, self.RING)
        struct.pack_into("<H", m, HDR + dicelog.TSR_RING_SEG, HDR // 16)
        for slot, (s, raw) in slots.items():
            at = HDR + self.RING + slot * Entry.SIZE
            struct.pack_into("<HHHH", m, at, s, 0, 0, raw)

    def test_bad_header_said_once_and_the_log_goes_on(self):
        log = make_game()
        self.ring(log, 2, 2, {0: (1, 10), 1: (2, 20)}, esize=100)  # (an entry size too small to parse)
        out = log.lines(now=1.0)
        self.assertEqual(len([l for l in out if "Loader error in the dice log" in l]), 1, out)
        self.assertEqual(log.last_seq, 0)  # (nothing taken)
        self.assertFalse([l for l in log.lines(now=1.1) if "Loader error" in l])  # (said once)
        self.ring(log, 2, 2, {0: (1, 10), 1: (2, 20)})  # (the header reads right again)
        self.assertEqual([e.raw for e in log.poll()], [10, 20])
        self.assertEqual(log.last_seq, 2)

    def test_short_ring_read(self):
        log = make_game()
        self.ring(log, 1, 1, {0: (1, 10)})
        real = log.guest.read
        log.guest.read = lambda addr, size: real(addr, size)[:size // 2] if size == self.NENT * Entry.SIZE \
            else real(addr, size)
        with self.assertRaises(dicelog.DiceLogError):
            log.poll()
        self.assertEqual(log.last_seq, 0)

    def test_still_patched_checks_the_header(self):
        log = make_game()
        m = log.guest.mem
        m[log.rand_addr:log.rand_addr + 2] = dicelog.RAND_PATCHED
        m[DS * 16 + game.BORLAND_SIG_OFFSET:DS * 16 + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = \
            game.BORLAND_SIG
        self.assertTrue(log.still_patched())
        m[HDR:HDR + 8] = bytes(8)  # (DSCLOG's memory reused)
        self.assertFalse(log.still_patched())
        m[HDR:HDR + 8] = dicelog.HDR_SIG
        self.ring(log, 1, 1, {0: (1, 10)}, nent=0)  # (reads wrong, pass after pass: attach again)
        for n in range(dicelog.POLL_FAILS):
            self.assertTrue(log.still_patched(), n)
            log.lines(now=1.0 + n / 100)
        self.assertFalse(log.still_patched())

    def test_marker_at_the_write_slot_is_not_seq_ffff(self):
        """The real 0xFFFF entry kept; the slot DSCLOG is writing (its seq the marker) skipped."""
        log = make_game()
        log.last_seq = 0xFFFD
        self.ring(log, 0xFFFF, 3, {0: (0xFFFC, 1), 1: (0xFFFE, 2), 2: (0xFFFF, 3), 3: (0xFFFF, 999)})
        self.assertEqual([(e.seq, e.raw) for e in log.poll()], [(0xFFFE, 2), (0xFFFF, 3)])
        self.assertEqual(log.missed, 0)

    def test_seq_ffff_just_published(self):
        """The header's seq 0xFFFF published, the slot number not yet moved on: that slot's entry is real."""
        log = make_game()
        log.last_seq = 0xFFFD
        self.ring(log, 0xFFFF, 2, {0: (0xFFFC, 1), 1: (0xFFFE, 2), 2: (0xFFFF, 3), 3: (0xFFFB, 4)})
        self.assertEqual([(e.seq, e.raw) for e in log.poll()], [(0xFFFE, 2), (0xFFFF, 3)])

    def test_marker_in_a_slot_written_during_the_read(self):
        """DSCLOG wrote on while the ring was read: the slot it then began is half-written too."""
        log = make_game()
        log.last_seq = 0xFFFD
        self.ring(log, 0xFFFF, 2, {0: (0xFFFE, 2), 1: (0xFFFF, 3), 2: (0, 5), 3: (0xFFFF, 999)})
        real, reads = log.guest.read, []

        def read(addr, size):
            got = real(addr, size)
            if addr == HDR and size == 24:
                reads.append(1)
                if len(reads) == 2:  # (the header as it is after the ring: seq 0 written, slot 3 begun)
                    got = got[:8] + struct.pack("<HH", 0, 3) + got[12:]
            return got
        log.guest.read = read
        self.assertEqual([(e.seq, e.raw) for e in log.poll()], [(0xFFFE, 2), (0xFFFF, 3)])

    def test_attach_starts_the_dresser_and_gate_afresh(self):
        log = make_game()
        m = log.guest.mem
        m[log.rand_addr:log.rand_addr + 2] = dicelog.RAND_PATCHED
        m[DS * 16 + game.BORLAND_SIG_OFFSET:DS * 16 + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = \
            game.BORLAND_SIG
        log.guest.item_gate = None
        first = game.GameData(log.guest, DS).guest.item_gate
        self.assertIsNotNone(first)
        game.GameData(log.guest, DS + 0x100)  # (the viewer's, each tick: the gate kept)
        self.assertIs(log.guest.item_gate, first)
        log._dresser, log._dresser_at = object(), 99.0
        log._quick_dir, log._quick_look = "another copy's", (1.0, 3.0)
        log._destroyed[STALKER] = "destroyed by Turn Undead"
        self.assertEqual(log.attach(), "Dice log attached.")
        self.assertEqual((log._dresser, log._dresser_at), (None, 0.0))
        self.assertEqual((log._quick_dir, log._quick_look), (None, (None, 0.0)))
        self.assertIsNot(log.guest.item_gate, first)  # (the new game's own)
        self.assertIs(log.guest.item_gate.gd, log.game)
        self.assertEqual(log._destroyed, {})

    def test_attach_drops_the_first_of_two_rolls(self):
        """A game started again in the same DOSBox (the log attached anew): a break check's first roll and
        the first of a hit die's two (RULE_HP_BEST) kept from the game before are not the new game's."""
        log = make_game()
        m = log.guest.mem
        m[log.rand_addr:log.rand_addr + 2] = dicelog.RAND_PATCHED
        m[DS * 16 + game.BORLAND_SIG_OFFSET:DS * 16 + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = \
            game.BORLAND_SIG
        set_rules(self, log, game.RULE_HP_BEST)
        log._last_attacker = "Dag"
        wooden = words(0, 0, 6, 10)  # (item 6, type 10: plain wood)

        def die(face):  # (party member 0, class 9 (fighter), new level 4)
            return entry(raw_for(face, 10), dicelog.DICE_SITE, words(0, 0, 1, 10), words(0, 0, 0, 9, 4))
        self.assertEqual(log.describe(entry(raw_for(4, 8), dicelog.BREAK_ROLL_1, wooden)), [])  # (a 3: kept)
        self.assertEqual(log.describe(die(9)), [])  # (the first of two: kept)
        self.assertEqual(log.attach(), "Dice log attached.")
        self.assertEqual(log.describe(entry(raw_for(6, 20), dicelog.BREAK_ROLL_2, wooden)),
                         ["    Dag's Wooden Long Sword nearly broke: rolled 0 on 0-7, then 5 on 0-19 (two 0s break it)"])
        self.assertEqual(log.describe(die(3)), [])
        self.assertEqual(log.describe(die(5)), ["Dag's 4th Fighter level: hit points d10 = 3 and 5, the better 5, "
                                                "doubled for a half-giant = 10"])

    def test_attach_forgets_the_round_in_view(self):
        """A game started again in the same DOSBox while a fight was on: the round it was in is not the new
        game's, whatever its clock (a save of a little later loaded: the same party, the clock not back)."""
        log = make_game()
        m = log.guest.mem
        m[log.rand_addr:log.rand_addr + 2] = dicelog.RAND_PATCHED
        m[DS * 16 + game.BORLAND_SIG_OFFSET:DS * 16 + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = \
            game.BORLAND_SIG
        log._round_time, log.round_number = 600, 3
        log.round_order = [(0, "Dag", 25), (1, "Daaki", 22), (0x29, "Mountain Stalker", 18)]
        self.assertEqual(log.attach(), "Dice log attached.")
        log.game.game_time = lambda: 630
        log.game.whose_turn = lambda: 1
        self.assertIsNone(log.round_status())


class DestroyedTests(unittest.TestCase):
    """A creature destroyed outright whose HP fall is never seen is forgotten (DESTROYED_WAIT, a
    fight's end, a game loaded): a later monster in its record has its wounds said as wounds."""

    def setUp(self):
        self.log = make_game()
        self.stalker = CREATURES + STALKER * game.CREATURE_SIZE
        struct.pack_into("<h", self.log.guest.mem, self.stalker, 13)
        self.assertEqual(self.log.hp_changes(0.5), [])

    def test_expires(self):
        log = self.log
        log._destroyed[STALKER] = "destroyed by Turn Undead"
        self.assertEqual(log.hp_changes(1.0), [])  # (no fall yet)
        struct.pack_into("<h", log.guest.mem, self.stalker, 9)  # (another monster's wound, much later)
        self.assertEqual(log.hp_changes(1.0 + dicelog.DESTROYED_WAIT + 1), ["  Mountain Stalker now 9 HP (-4)"])

    def test_fall_in_time(self):
        log = self.log
        log._destroyed[STALKER] = "destroyed by Turn Undead"
        self.assertEqual(log.hp_changes(1.0), [])
        struct.pack_into("<h", log.guest.mem, self.stalker, 13 - 1000)
        self.assertEqual(log.hp_changes(1.0 + dicelog.DESTROYED_WAIT / 2), ["  Mountain Stalker is destroyed by Turn Undead"])

    def test_cleared_at_a_load_and_a_fights_end(self):
        log = self.log
        log._destroyed[STALKER] = "slain by Cloudkill"
        log._party_check(1.0)
        log._party = b"another"  # (a game loaded: another party)
        log._party_check(2.0)
        self.assertEqual(log._destroyed, {})
        log._tally.feed(["Round 1: Dag 25", "Guard is killed"])
        log._tally_seen = True
        log._party = b"a third"  # (another, in the middle of a fight: nothing is told of the fight left)
        log._party_check(3.0)
        self.assertEqual((log._tally.started, log._tally_seen), (False, False))
        log._destroyed[STALKER] = "slain by Cloudkill"
        log._tally = mock.Mock(started=True, end=mock.Mock(return_value=[]))
        log._tally_seen, log._tally_out = True, 0.0
        with mock.patch.object(log.game, "in_combat", return_value=False):
            log._tally_end(dicelog.FIGHT_OVER + 1)
        log._tally.end.assert_called_once()
        self.assertEqual(log._destroyed, {})


class Audit2Tests(unittest.TestCase):
    """The second audit's fixes in the dice log: the pockets list never saved before the saved one
    was read; a torn ring slot not taken; the size tables kept up whatever the cosmetic steps do;
    a use answer DSCLOG gave up waiting for not carried out."""

    def test_pockets_not_saved_until_the_saved_list_is_read(self):
        """settings.json held at the start: this session's tries are kept, not saved over the
        file's list; once the list can be read it is joined with them and saved whole."""
        log = make_game()
        log.load_picked([], known=False)
        set_clock(log, 1000)
        log.lines(now=1.0)  # (the game's clock seen)
        log._remember_pick("Dag|41|9|Slave")
        saved = []
        self.assertEqual(log.save_learned(lambda names: None, lambda picked, known: saved.append(picked)), ({}, False))
        self.assertEqual(saved, [])  # (no way to read the list given: nothing saved)

        def held():
            raise OSError("in use")
        log.save_learned(lambda names: None, lambda picked, known: saved.append(picked), held)
        self.assertEqual(saved, [])
        log._picked_retry = 0.0
        log.save_learned(lambda names: None, lambda picked, known: saved.append(picked), lambda: ["Dag|41|7|Trader@500", "Dag|41|8|Guard@5000"])
        # (the file's Guard tried at 5000, later than this game's clock: another game's, forgotten)
        self.assertEqual(saved, [["Dag|41|7|Trader@500", "Dag|41|9|Slave@1000"]])
        self.assertEqual(log.picked, {"Dag|41|7|Trader", "Dag|41|9|Slave"})
        log._remember_pick("Dag|41|8|Guard")
        log.save_learned(lambda names: None, lambda picked, known: saved.append(picked), lambda: self.fail("read again"))
        self.assertEqual(saved[-1], ["Dag|41|7|Trader@500", "Dag|41|8|Guard@1000", "Dag|41|9|Slave@1000"])

    def test_combat_log_shown_at_first(self):
        """The combat log's panel is shown with no choice saved (Daaki, 2026-12-06); L's choice stays."""
        log = make_game()
        log.use_settings({})
        self.assertTrue(log._panel.open)
        log.use_settings({"combat_log_open": False})
        self.assertFalse(log._panel.open)
        log.use_settings({"combat_log_open": True})
        self.assertTrue(log._panel.open)

    def test_use_settings_from_an_unread_file(self):
        log = make_game()
        log.use_settings({}, picked_known=False)
        log._remember_pick("Dag|41|9|Slave")
        self.assertIsNone(log.take_picked())
        log.use_settings({"pickpocketed": ["Dag|41|7|Trader@500"]})
        self.assertEqual(log.picked, {"Dag|41|7|Trader"})

    def test_the_quick_save_switches_follow_the_settings_file(self):
        """With no Loader window, a change to settings.json (autosave turned off by hand) is taken
        at the next look, a second at most after the last, with no restart."""
        import json
        import tempfile
        from dsloader import launch
        log = make_game()
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "settings.json")
            with open(path, "w") as f:
                json.dump({"autosave": True}, f)
            with mock.patch.object(launch, "SETTINGS", path):
                log.use_settings({"autosave": True})
                self.assertFalse(log.follow_switches(now=100.0))  # (the first look: the file as read)
                with open(path, "w") as f:
                    json.dump({"autosave": False, "quick_save": False}, f)
                os.utime(path, ns=(1, os.stat(path).st_mtime_ns + 10**9))
                self.assertFalse(log.follow_switches(now=100.5))  # (under a second since)
                self.assertTrue(log.quicksave.auto)
                self.assertTrue(log.follow_switches(now=101.0))
                self.assertFalse(log.quicksave.auto)
                self.assertFalse(log.quicksave.keys)
                self.assertFalse(log.follow_switches(now=102.0))  # (unchanged since)

    def test_a_slot_written_during_the_read_is_not_taken(self):
        """DSCLOG wrote slot 0 while the ring was read: the old entry 5 the read found there may be
        torn (its seq old, its body new), so it isn't taken, nor 6 in the slot after (being
        written next): both counted as missed."""
        log = make_game()
        log.last_seq = 4
        m, nent, ring = log.guest.mem, 4, 0x100
        struct.pack_into("<5H", m, HDR + 8, 8, 0, nent, Entry.SIZE, ring)
        struct.pack_into("<H", m, HDR + dicelog.TSR_RING_SEG, HDR // 16)
        for slot, seq in enumerate((5, 6, 7, 8)):
            struct.pack_into("<HHHH", m, HDR + ring + slot * Entry.SIZE, seq, 0, 0, seq * 10)
        real, reads = log.guest.read, []

        def read(addr, size):
            got = real(addr, size)
            if addr == HDR and size == 24:
                reads.append(1)
                if len(reads) == 2:  # (after the ring: seq 9 written in slot 0, slot 1 next)
                    got = got[:8] + struct.pack("<HH", 9, 1) + got[12:]
            return got
        log.guest.read = read
        self.assertEqual([(e.seq, e.raw) for e in log.poll()], [(7, 70), (8, 80)])
        self.assertEqual(log.missed, 2)

    def test_size_tables_kept_up_when_a_cosmetic_step_fails(self):
        log = make_game()
        log._shadows = mock.Mock()
        log._shadows.update.side_effect = IndexError("a half-made palette")
        log._big, log._large = mock.Mock(), mock.Mock()
        self.assertEqual(log._drawn(1.0), [])
        log._big.update.assert_called_once_with(log.game, HDR)
        log._large.update.assert_called_once_with(log.game, HDR)
        log._big.update.side_effect = ValueError("short read")  # (one table failing: the other still made)
        log._drawn(2.0)
        self.assertEqual(log._large.update.call_count, 2)

    def test_a_pick_given_up_on_is_not_carried_out(self):
        """DSCLOG gave up waiting (its PICK_WAIT) while the Loader held the item gate: nothing is
        tried, moved or written, and no pocket marked tried."""
        from dsloader import pickpocket
        log = make_game()
        m = log.guest.mem
        struct.pack_into("<H", m, HDR + dicelog.TSR_USE_ITEM, dicelog.PICKED_BY)
        struct.pack_into("<H", m, HDR + dicelog.TSR_USE_WHO, 0x30)
        struct.pack_into("<H", m, HDR + dicelog.TSR_USE_SEQ, 1)
        struct.pack_into("<H", m, HDR + dicelog.TSR_USE_TAKEN, 7)

        def give_up(gd):  # (the gate's wait: DSCLOG's time ran out meanwhile)
            struct.pack_into("<H", m, HDR + dicelog.TSR_USE_REPLY, 1)
        items = mock.Mock()
        items.return_value.thing.return_value = (2, 5)
        with mock.patch.object(dicelog.itemgate, "hold", give_up), mock.patch.object(dicelog.ring, "Items", items), \
                mock.patch.object(log, "_fighting", return_value=False), \
                mock.patch.object(pickpocket, "attempt") as attempt:
            self.assertEqual(log._answer_use(), [])
        attempt.assert_not_called()
        self.assertEqual(struct.unpack_from("<H", m, HDR + dicelog.TSR_USE_TAKEN)[0], 7)
        self.assertEqual(log.picked, set())
        struct.pack_into("<H", m, HDR + dicelog.TSR_USE_SEQ, 2)  # (asked again, and answered in time)
        with mock.patch.object(dicelog.itemgate, "hold"), mock.patch.object(dicelog.ring, "Items", items), \
                mock.patch.object(log, "_fighting", return_value=False), \
                mock.patch.object(pickpocket, "attempt", return_value=pickpocket.Attempt("Dag fumbles.", [])) as attempt:
            log._answer_use()
        attempt.assert_called_once()
        self.assertEqual(struct.unpack_from("<H", m, HDR + dicelog.TSR_USE_REPLY)[0], 2)

