"""THAC0 with each weapon and the saves as they stand now (the game's screens and the Loader's)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, game
from test_dicelog import CREATURES, DS, ITEM_TYPES, ITEMS, LOAD_SEG, SHEETS, make_game, set_effects

THINGS = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF


def dag():
    """Dag (THAC0 16, STR 24, DEX 16, CON 21): a metal long sword +1 in his right hand (item 5)
    and a wooden bow (item 6, type 11) ready as his missile weapon; saves 13 14 12 15 16."""
    log = make_game()
    m = log.guest.mem
    rec = CREATURES
    m[rec + game.CREATURE_ABILITIES:rec + game.CREATURE_ABILITIES + 3] = bytes((24, 16, 21))
    struct.pack_into("<hhh", m, rec + 8, 40, game.NO_ITEM, game.NO_ITEM)
    struct.pack_into("<Bh", m, THINGS + 40 * 3, game.THING_ITEM, 5)
    struct.pack_into("<h", m, ITEMS + 5 * game.ITEM_SIZE + game.ITEM_NEXT, 6)
    struct.pack_into("<h", m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)
    struct.pack_into("<H", m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_TYPE, 11)
    m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = game.WEAPON_HANDS[0]
    m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = game.MISSILE_SLOT
    bow = ITEM_TYPES + 11 * game.ITEM_TYPE_SIZE
    m[bow + 0x08], m[bow + 0x0C], m[bow + 0x0D] = 0, 6, 1  # wooden, 1d6
    ds = DS * 16
    m[ds + game.STR_TO_HIT + 24], m[ds + game.DEX_MISSILE + 16] = 6, 1
    m[ds + game.SAVE_CON + 21] = 2
    m[SHEETS + game.SHEET_SAVES:SHEETS + game.SHEET_SAVES + 5] = bytes((13, 14, 12, 15, 16))
    return log


class HitTests(unittest.TestCase):
    def test_each_weapon(self):
        g = dag().game
        self.assertEqual([(h.item, h.thac0, h.parts) for h in g.weapon_hits(0)], [
            (5, 9, [("STR", 6), ("weapon", 1)]),  # 16 - 6 - 1
            (6, 18, [("DEX", 1), ("wooden", -3)])])  # 16 - 1 + 3

    def test_natural_attack_with_weapons_equipped(self):
        log = dag()
        set_effects(log, [(0, 0, 7)])  # Bless affects the bite, the sword bonus does not.
        hits = log.game.weapon_hits(0, include_natural=True)
        self.assertEqual([(h.item, h.thac0) for h in hits], [(5, 8), (6, 17), (-1, 9)])

    def test_talons_only_modify_first_natural_attack(self):
        log = dag()
        log.game.rules |= game.RULE_NEW_SPELLS
        set_effects(log, [(0, 0, game.CLAW_EFFECT)])
        natural = log.game.weapon_hits(0, include_natural=True)[-1]
        self.assertEqual((natural.thac0, natural.bite_thac0()), (9, 10))

    def test_blessed_and_cursed(self):
        log = dag()
        set_effects(log, [(0, 0, 7)])
        self.assertEqual(log.game.weapon_hits(0)[0].thac0, 8)
        set_effects(log, [(0, 0, 7), (0, 0, 12)])  # +1, -1
        self.assertEqual(log.game.weapon_hits(0)[0].thac0, 9)

    def test_hasted_and_slowed(self):
        """Hasted: each weapon's attacks a round twice; Slowed: half, rounded down (the game's
        attack, after the rest: 5883Ah). Dag's long sword 3/2 (the sheet's), his bow 1 (its own)."""
        log = dag()
        g = log.game
        log.guest.mem[SHEETS + game.SHEET_ATTACKS] = 3
        log.guest.mem[ITEM_TYPES + 11 * game.ITEM_TYPE_SIZE + 0x0B] = 2
        self.assertEqual([h.halves for h in g.weapon_hits(0)], [None, 2])
        set_effects(log, [(0, 0, game.HASTED_EFFECT)])
        self.assertEqual([h.halves for h in g.weapon_hits(0)], [6, 4])
        set_effects(log, [(0, 0, game.SLOWED_EFFECT)])
        self.assertEqual([h.halves for h in g.weapon_hits(0)], [1, 1])
        set_effects(log, [(1, 1, game.HASTED_EFFECT)])  # (someone else's)
        self.assertEqual([h.halves for h in g.weapon_hits(0)], [None, 2])

    def test_relentless_attack(self):
        """One attack a round more with a weapon it specializes in (proficiencies.py), Haste after it; the off hand
        stays at one a round (its limit comes after), 3/2 with Off-hand Expertise."""
        from unittest import mock
        from dsloader import proficiencies, specialize
        works = proficiencies.PF_MORE
        for hand, skill, flags, hasted, want in (
                (0, specialize.SPECIAL, works, False, 5), (0, specialize.SPECIAL, works, True, 10),
                (0, specialize.PLAIN, works, False, None), (1, specialize.SPECIAL, works, False, 2),
                (1, specialize.SPECIAL, works, True, 4), (1, specialize.EXPERT, proficiencies.PF_OFF_HAND, False, 3)):
            log = dag()
            log.guest.mem[SHEETS + game.SHEET_ATTACKS] = 3
            log.guest.mem[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = game.WEAPON_HANDS[hand]
            log.game.proficient = log.proficient
            set_effects(log, [(0, 0, game.HASTED_EFFECT)] if hasted else [])
            with mock.patch.object(log.proficient, "of", lambda member: proficiencies.Effects(flags=flags)), \
                    mock.patch.object(specialize, "skill", lambda *a: skill), self.subTest(hand=hand, skill=skill, hasted=hasted):
                self.assertEqual(log.game.weapon_hits(0)[0].halves, want)

    def test_a_missile_at_least_one_a_round(self):
        """A missile weapon of half a shot a round (the sequel's darts: its type's 1) shoots once a round,
        as DSCLOG's MISSILE_LEAST makes it (the game's (halves + an odd round) / 2 gave none in even
        rounds); Slowed halves that, after."""
        log = dag()
        g = log.game
        log.guest.mem[ITEM_TYPES + 11 * game.ITEM_TYPE_SIZE + 0x0B] = 1
        self.assertEqual(g.weapon_hits(0)[-1].halves, game.MISSILE_LEAST)
        set_effects(log, [(0, 0, game.SLOWED_EFFECT)])
        self.assertEqual(g.weapon_hits(0)[-1].halves, 1)

    def test_to_hit_effects(self):
        """Dag's THAC0 with his long sword (9: +6 STR, +1 weapon) under each effect the game's
        attack counts (HIT_EFFECTS, Prayer by its caster's side), named in the breakdown; another
        creature's effects change nothing."""
        log = dag()
        g = log.game
        for effects, thac0, part in (
                ([], 9, None),
                ([(0, 0, 7)], 8, ("Blessed", 1)),
                ([(0, 0, 12)], 10, ("Cursed", -1)),
                ([(0, 0, 7), (0, 0, 12)], 9, ("Cursed", -1)),
                ([(0, 0, game.SLOWED_EFFECT)], 13, ("Slowed", -4)),
                ([(0, 0, 49)], 8, ("Graft Weapon", 1)),
                ([(0, 0, game.FOG_EFFECT)], 12, ("Fogbolt", -3)),
                ([(0, 0, game.STINK_EFFECT)], 11, ("Nauseated", -2)),  # (a stinkpot's)
                ([(0, 0, game.EFFECT_PRAYER)], 8, ("Prayer", 1)),  # (his own side's)
                ([(0, 0x29, game.EFFECT_PRAYER)], 10, ("Prayer", -1)),  # (the Mountain Stalker's)
                ([(1, 1, 7), (1, 1, 12)], 9, None)):  # (on someone else)
            with self.subTest(effects=effects):
                set_effects(log, effects)
                sword = g.weapon_hits(0)[0]
                self.assertEqual(sword.thac0, thac0)
                if part:
                    self.assertIn(part, sword.parts)
                else:
                    self.assertEqual(sword.parts, [("STR", 6), ("weapon", 1)])
        set_effects(log, [(0, 0, 7)])
        self.assertEqual([h.thac0 for h in g.weapon_hits(0)], [8, 17])  # (the bow too)
        self.assertEqual(log.stats_entry(0)[1], 16)  # (the screens' top line: the base THAC0, the weapons' on their lines)

    def test_thri_kreen_chatkcha_two_a_round(self):
        """Any thri-kreen (not K'ratchek alone, as before 2026-11-10) throws a chatkcha once more a
        round (AD&D's 2/1), whatever the rules; anyone else at the weapon's own rate."""
        from dsloader import kits
        log = dag()
        g = log.game
        m = log.guest.mem
        struct.pack_into("<H", m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_TYPE, 48)  # (a chatkcha)
        chatkcha = ITEM_TYPES + 48 * game.ITEM_TYPE_SIZE
        m[chatkcha + 0x0B], m[chatkcha], m[chatkcha + 0x0C], m[chatkcha + 0x0D] = 2, 2, 6, 1  # (1d6)
        m[SHEETS + 0x43] = 0  # (no kit, not the game's own party)
        for rules in (0, game.RULE_KITS | game.RULE_SPECIALIZE):
            with self.subTest(rules=rules):
                g.rules = rules
                m[SHEETS + game.SHEET_RACE] = 1  # (a human)
                plain = g.weapon_hits(0)[-1].halves
                m[SHEETS + game.SHEET_RACE] = kits.THRI_KREEN
                self.assertEqual(g.weapon_hits(0)[-1].halves, (plain or 2) + kits.OWN_THROWS_MORE)

    def test_two_weapon_rule_needs_two_weapons(self):
        """Dag's long sword and his bow (the missile slot): one melee weapon, so no penalty with
        the AD&D rule on; a second melee weapon in the left hand brings -2 and -4; a ranger never."""
        g = dag().game
        g.rules = game.RULE_TWO_WEAPONS
        m = g.guest.mem
        self.assertEqual([h.parts for h in g.weapon_hits(0)][0], [("STR", 6), ("weapon", 1)])
        m[ITEM_TYPES + 11 * game.ITEM_TYPE_SIZE + 0x0A] = 1  # the bow's type as a melee weapon...
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 10  # ... in the left hand
        m[ITEM_TYPES + 10 * game.ITEM_TYPE_SIZE + 0x0A] = 1
        m[ITEM_TYPES + 9 * game.ITEM_TYPE_SIZE + 0x0A] = 1
        dex = g.creature(0)[game.CREATURE_ABILITIES + 1]
        parts = {h.slot: h.parts[-1] for h in g.weapon_hits(0)}
        self.assertEqual(parts[3], (f"two weapons, main hand at DEX {dex}", -2 + g.dex_initiative(dex)))
        self.assertEqual(parts[10][1], min(0, -4 + g.dex_initiative(dex)))
        struct.pack_into("<H", m, SHEETS + game.SHEET_FLAGS, game.SHEET_FLAG_RANGER)
        self.assertFalse(any("two weapons" in why for h in g.weapon_hits(0) for why, _ in h.parts))

    def test_unarmed(self):
        log = dag()
        struct.pack_into("<h", log.guest.mem, CREATURES + 8, game.NO_ITEM)
        self.assertEqual([(h.item, h.name, h.thac0) for h in log.game.weapon_hits(0)], [(-1, "unarmed", 10)])

    def test_unarmed_kits(self):
        """The kits' to-hit unarmed too, as DSCLOG's KIT_TO_HIT and WILD_TO_HIT: a Poisoner's none, a
        Ghetto Fighter's -1 (no dagger), a Wild Fury's -3 fighting wild, its check passed or failed."""
        from dsloader import kits
        log = dag()
        struct.pack_into("<h", log.guest.mem, CREATURES + 8, game.NO_ITEM)
        g = log.game
        for kid, wild, thac0 in ((kits.POISONER, None, 10), (kits.GHETTO, None, 11),
                                 (kits.WILD_FURY, False, 13), (kits.WILD_FURY, True, 13),
                                 (kits.RAVAGER, None, 9), (kits.SENTINEL, None, 11), (kits.CHAMPION, None, 11),
                                 (kits.AVENGER, None, 9), (kits.BRUTE, None, 10)):
            g.kit_ids = lambda creature, kid=kid: [kid]
            g.wild = {} if wild is None else {0: wild}
            self.assertEqual([(h.name, h.thac0) for h in g.weapon_hits(0)], [("unarmed", thac0)], kits.name(kid))


class StrengthDamageTests(unittest.TestCase):
    def test_the_games_table(self):
        g = dag().game
        m, ds = g.guest.mem, DS * 16
        table = [game.STR_DAMAGE.get(n, 0) for n in range(1, 26)]
        table[17] = 5  # (STR 18, as the game's table might have it)
        m[ds + game.STR_DAMAGE_TABLE + 1:ds + game.STR_DAMAGE_TABLE + 26] = struct.pack("25b", *table)
        self.assertEqual((g.str_damage(18), g.str_damage(1), g.str_damage(24)), (5, -4, 12))

    def test_unread_table(self):  # (not the game's: the AD&D table, STR 18 as the game has it)
        g = dag().game
        self.assertEqual((g.str_damage(17), g.str_damage(18), g.str_damage(10)), (1, 4, 0))


class SaveTests(unittest.TestCase):
    def test_con_on_paralysis_poison_death(self):
        """Dag, a half-giant: CON 21 is +2 on his first save only."""
        self.assertEqual([s.needs for s in dag().game.saves_now(0)], [11, 14, 12, 15, 16])

    def test_blessed_and_spirit_armor(self):
        log = dag()
        set_effects(log, [(0, 0, 7), (0, 0, game.EFFECT_SPIRIT_ARMOR)])
        saves = log.game.saves_now(0)
        self.assertEqual([s.needs for s in saves], [10, 10, 8, 11, 12])  # Spirit Armor: not the first
        self.assertEqual(saves[0].parts, [(1, "Blessed"), (2, "CON 21")])

    def test_never_below_2(self):
        log = dag()
        log.guest.mem[SHEETS + game.SHEET_SAVES] = 3
        self.assertEqual(log.game.saves_now(0)[0].needs, 2)  # a 1 always fails


class RuleTests(unittest.TestCase):
    def test_boots(self):
        log = dag()
        self.assertFalse(log.game.wears_boots(0))
        log.guest.mem[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 12  # the cloak's
        self.assertFalse(log.game.wears_boots(0))
        log.guest.mem[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 13  # the feet, as the inventory screen shows
        self.assertTrue(log.game.wears_boots(0))

    def test_rules_for_dsclog(self):
        log = dag()
        self.addCleanup(setattr, game, "RULES_IN_FORCE", game.RULES_IN_FORCE)
        self.addCleanup(setattr, game, "BELT_IN_FORCE", game.BELT_IN_FORCE)
        log.set_rules(dicelog.RULE_HELMS | game.RULE_TWO_WEAPONS)
        self.assertEqual(struct.unpack_from("<H", log.guest.mem, log.tsr_hdr + dicelog.TSR_RULES)[0], 5)


class ThiefTests(unittest.TestCase):
    def setUp(self):
        """Dag as a 4th level thief (DEX 16), his long sword in his right hand: AD&D's table for
        the level (Thieves as in AD&D: pick pockets 45, open locks 37 and +5 for DEX 16, traps 35,
        move silently 33, hide in shadows 25, hear noise 15, climbing 88); the game's equipment
        penalty, 5 on picking pockets and 10 on climbing."""
        self.log = log = dag()
        m = log.guest.mem
        table = (LOAD_SEG + game.THIEF_TABLE_SEG) * 16
        m[table + game.THIEF_ARMOUR + 0], m[table + game.THIEF_ARMOUR + 6] = 5, 10
        m[SHEETS + game.SHEET_CLASSES + 1], m[SHEETS + game.SHEET_LEVELS + 1] = game.THIEF, 4
        m[CREATURES + game.CREATURE_STATUS] = game.STATUS_OKAY

    def now(self):
        return [n for _, n in self.log.game.thief_skills_now(0)]

    def test_equipment(self):
        self.assertEqual(self.now(), [40, 42, 35, 33, 15, 78])  # move silently 4th
        self.log.guest.mem[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 0xFF  # put away
        self.log.guest.mem[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 0xFF
        self.assertEqual(self.now(), [45, 42, 35, 33, 15, 88])

    def test_new_counts_as_okay(self):
        """A character not yet played (New) has its skills as when Okay; one Out Cold has 0."""
        m = self.log.guest.mem
        m[CREATURES + game.CREATURE_STATUS] = game.STATUS_NEW
        self.assertEqual(self.now(), [40, 42, 35, 33, 15, 78])
        m[CREATURES + game.CREATURE_STATUS] = game.OUT_COLD
        self.assertEqual(self.now(), [0] * 6)

    def test_belt(self):
        """A worn belt (the waist slot) adds BELT_BONUS to picking pockets and opening locks, with
        its switch on (BELT_IN_FORCE); nothing else, and nothing carried in the pack."""
        m, gd = self.log.guest.mem, self.log.game
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 0xFF  # (no equipment penalty)
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = game.WAIST
        plain = [45, 42, 35, 33, 15, 88]
        gd.belt = False
        self.assertEqual(self.now(), plain)
        gd.belt = True
        self.assertEqual(self.now(), [50, 47, 35, 33, 15, 88])
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 20  # (in the pack)
        self.assertEqual(self.now(), plain)

    def test_cloak_and_boots(self):
        """With the cloak, boots and belt (BELT_IN_FORCE): a worn cloak adds 10 to hiding in
        shadows, boots 10 to moving silently (no more than 95); the Cloak and Boots of Elvenkind
        their 95. Without it, nothing; nor for the rolls' own chance (gear=False)."""
        m, gd = self.log.guest.mem, self.log.game
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = game.CLOAK_SLOT  # (no equipment penalty)
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = game.FOOT
        plain = [45, 42, 35, 33, 25, 88]
        gd.belt = True
        skills = lambda **kw: [n for _, n in gd.thief_skills_now(0, game.PANEL_SKILLS, **kw)]
        self.assertEqual(skills(), [45, 42, 35, 43, 35, 88])  # (pick, lock, traps, move, hide, climb)
        self.assertEqual(skills(gear=False), plain)
        gd.belt = False
        self.assertEqual(skills(), plain)
        gd.belt = True
        struct.pack_into("<H", m, ITEMS + 5 * game.ITEM_SIZE + game.ITEM_TYPE, game.ELVEN_CLOAK_TYPE)
        struct.pack_into("<H", m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_TYPE, game.ELVEN_BOOTS_TYPE)
        self.assertEqual(skills(), [45, 42, 35, 95, 95, 88])

    def test_a_rangers_cloak_and_boots(self):
        """A ranger's move silently and hide in shadows in the panel count a worn cloak and boots."""
        m = self.log.guest.mem
        m[SHEETS + game.SHEET_CLASSES + 1], m[SHEETS + game.SHEET_LEVELS + 1] = 13, 10
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = game.CLOAK_SLOT
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = game.FOOT
        self.log.game.belt = True
        self.assertEqual(list(self.log.stats_entry(0)[17:24]), [dicelog.STATS_RANGER, 0, 0, 0, 88, 73, 0])
        self.assertEqual(self.log.game.ranger_skill_now(0, 4, gear=False), 63)

    def test_panel_shows_a_rangers(self):
        """A ranger (10th, no thief levels): move silently and hide in shadows in a thief's places
        (AD&D's 78 and 63: the stealth rule), the rest 0."""
        self.log.guest.mem[SHEETS + game.SHEET_CLASSES + 1] = 13
        self.log.guest.mem[SHEETS + game.SHEET_LEVELS + 1] = 10
        entry = self.log.stats_entry(0)
        self.assertEqual(list(entry[17:24]), [dicelog.STATS_RANGER, 0, 0, 0, 78, 63, 0])

    def test_penalty_slots_from_the_game(self):
        """The slots come from the game's list in memory: the game's own (the sword in Dag's
        right hand counts) or the dice log's copy (empty: nothing does)."""
        m = self.log.guest.mem
        at = (LOAD_SEG + game.THIEF_TABLE_SEG) * 16 + game.THIEF_PENALTY_LIST
        m[at:at + 10] = struct.pack("<5H", 6, 1, 10, 3, 13)
        self.assertEqual(self.log.game.thief_penalty_slots(), (6, 1, 10, 3))
        self.assertEqual(self.now(), [40, 42, 35, 33, 15, 78])
        m[at:at + 10] = struct.pack("<5H", 13, 13, 13, 13, 13)
        self.assertEqual(self.log.game.thief_penalty_slots(), ())
        self.assertEqual(self.now(), [45, 42, 35, 33, 15, 88])

    def test_ad_d_table(self):
        """RULE_THIEF_TABLE: AD&D's average for the level (4th here) and Dark Sun's DEX
        adjustment (17: +5 pick, +10 open, +5 move and hide), the race's as the game's."""
        m = self.log.guest.mem
        m[CREATURES + game.CREATURE_ABILITIES + 1] = 17
        m[CREATURES + game.CREATURE_ABILITIES + 3] = 12  # (INT: no read languages adjustment)
        total = lambda skill: sum(n for _, n in self.log.game.thief_skill_parts(0, skill))
        self.assertEqual([total(s) for s in range(8)], [50, 47, 35, 38, 30, 15, 88, 20])
        self.assertEqual(self.log.game.thief_skill_parts(0, 0), [("thief level 4", 45), ("DEX 17", 5)])

    def test_ad_d_table_most(self):
        """RULE_THIEF_TABLE: no skill comes out above AD&D's 95 (a 13th level thief with DEX 22:
        pick pockets 99 + 27, move silently 99 + 30, climbing 99)."""
        m = self.log.guest.mem
        m[SHEETS + game.SHEET_LEVELS + 1], m[CREATURES + game.CREATURE_ABILITIES + 1] = 13, 22
        m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 0xFF  # (no equipment penalty)
        m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 0xFF
        self.assertEqual(self.now(), [95, 95, 95, 95, 40, 95])
        self.assertEqual(sum(n for _, n in self.log.game.thief_skill_parts(0, 3)), 129)

    def test_int_read_languages(self):
        """The mod's INT table adds to read languages alone (the owner's, 2026-11-30: -15 at INT 8 and
        below, 0 for 11-17, +17 at 22 and above, find/remove traps' top)."""
        self.assertEqual([game.int_read_adjustment(i) for i in (3, 8, 9, 10, 11, 17, 18, 19, 20, 21, 22, 25)],
                         [-15, -15, -10, -5, 0, 0, 5, 10, 12, 15, 17, 17])
        m = self.log.guest.mem
        m[CREATURES + game.CREATURE_ABILITIES + 3] = 19
        self.assertEqual(self.log.game.thief_skill_parts(0, game.READ_LANGUAGES)[-1], ("INT 19", 10))
        self.assertNotIn("INT 19", [w for w, _ in self.log.game.thief_skill_parts(0, 0)])
        self.assertEqual(self.log.read_languages(0), sum(n for _, n in self.log.game.thief_skill_parts(0, 7)))

    def test_dex_adjustment(self):
        self.assertEqual([game.dex_adjustment(d, 3) for d in (5, 9, 12, 16, 18, 22, 24)], [-20, -20, -5, 0, 10, 30, 30])
        self.assertEqual(game.dex_adjustment(22, 6), 0)  # climb walls: none

    def test_panel_shows_hiding(self):
        """The inventory screen's six (DSCLOG's STATS): hide in shadows (25) in hear noise's place."""
        entry = self.log.stats_entry(0)
        self.assertEqual(list(entry[17:24]), [1, 40, 42, 35, 33, 25, 78])

    def test_effects(self):
        set_effects(self.log, [(0, 0, 47)])  # Slowed: picking pockets alone (DSUN.EXE 80425h)
        self.assertEqual(self.now(), [0, 42, 35, 33, 15, 78])
        set_effects(self.log, [(0, 0, 14)])  # Detect Traps
        self.assertEqual(self.now()[2], 100)

    def test_in_stats(self):
        self.assertEqual(struct.unpack_from("<B6B", self.log.stats_entry(0), 17), (1, 40, 42, 35, 33, 25, 78))


class SettingsTests(unittest.TestCase):

    def test_every_rule_has_its_box(self):
        """Each of game.RULE_SETTINGS has a box with its text on the Options tab (viewer.py's
        list, read without Tk), and each its own bit; the rule changes always on now
        (RULE_SETTINGS_GONE) have none, and their bits are all in RULES_ALWAYS."""
        import re
        with open(os.path.join(os.path.dirname(game.__file__), "viewer.py"), encoding="utf-8") as f:
            source = f.read()
        for key, _ in game.RULE_SETTINGS:
            self.assertRegex(source, r'\(\s*"' + re.escape(key) + r'",\s*"', key)  # (its key, then its text)
        for key, bit in game.RULE_SETTINGS_GONE:
            self.assertNotRegex(source, r'\(\s*"' + re.escape(key) + r'",\s*"', key)
            self.assertTrue(game.RULES_ALWAYS & bit, key)
            self.assertIn(key, game.ALWAYS_ON)
        bits = [bit for _, bit in game.RULE_SETTINGS + game.RULE_SETTINGS_GONE]
        self.assertEqual(len(set(bits)), len(bits))
        self.assertFalse(set(dict(game.RULE_SETTINGS)) & game.ALWAYS_ON)

    def test_merged_switches(self):
        """A 2.15.0 settings file's merged-away halves (no_doubled_save, buyback, backstab_dice), and
        the switches they joined, unticked: all passed over now, the switches always on."""
        old = {"spell_save": False, "no_doubled_save": False, "cha_prices": False, "buyback": False,
               "thief_table": False, "backstab_dice": False}
        for key in ("spell_save", "cha_prices", "thief_table"):
            self.assertTrue(game.setting_on(old, key), key)
        rules = game.rules_from_settings(old)
        for bit in (game.RULE_SPELL_SAVE, game.RULE_BUYBACK, game.RULE_BACKSTAB):
            self.assertTrue(rules & bit, bit)
        self.assertEqual(game.drop_always_on(dict(old)), {})

    def test_saved_options(self):
        log = dag()
        log.use_settings({"helm_ac": False, "new_items": False, "arena_ring": True, "spell_save": False})
        self.assertEqual((log.rules, log.arena_ring, log.monster_info),
                         (game.RULES_ALWAYS | game.RULE_NEW_SPELLS | game.RULE_HALF_GIANT | game.RULE_HP_BEST
                          | game.RULE_KITS | game.RULE_TRAVEL, False, True))
        self.assertTrue(log.rules & (game.RULE_TWO_WEAPONS | game.RULE_SPELL_SAVE | game.RULE_STEALTH
                                     | game.RULE_STINKPOTS | game.RULE_HELD))
        self.assertFalse(log.rules & game.RULE_HELMS)


class SpeakerTests(unittest.TestCase):
    def test_announcer_not_relearned(self):
        """A name learned for the Announcer mid-fight (from a Slig) doesn't stick."""
        log = dag()
        log.learned_speakers = {119: "Slig"}
        self.assertEqual(log.speaker(119), "The Announcer")

    def _talk(self, log, target, replies, far=None, face=190):
        from types import SimpleNamespace as R
        from unittest import mock
        from dsloader import textlog
        with mock.patch.object(log.game, "talk_target", return_value=target), \
                mock.patch.object(log.game, "talk_target_distance", return_value=far):
            log._follow_talk(R(kind=textlog.KIND_PORTRAIT, value=face, text=""))
            log._follow_talk(R(kind=textlog.KIND_TEXT, value=0, text="Gerakis! Get up here!"))
            if replies:
                log._follow_talk(R(kind=textlog.KIND_SHOW_REPLIES, value=0, text=""))
            log._follow_talk(R(kind=textlog.KIND_TEXT, value=0, text="CLOSE"))

    def test_a_scripts_speech_teaches_no_name(self):
        """One face but no replies (Kurzak's call, while the Trustee's rounds script is the one
        running, far from the party): not learned; beside the party (Legcrusher fetching it),
        learned; a talk with replies teaches its speaker's name, and puts a wrong one right. (Face 190, one of ours
        that two people share: Kurzak's own, 5, is his alone, speakers.SL_NAMED, and learns nothing, nor does 6,
        a guard's that the game gives several people.)"""
        log = dag()
        self._talk(log, "Trustee", replies=False, far=400)
        self.assertNotIn(190, log.learned_speakers)
        self._talk(log, "Trustee", replies=False)  # (not on the map at all)
        self.assertNotIn(190, log.learned_speakers)
        self._talk(log, "Legcrusher", replies=False, far=32)
        self.assertEqual(log.learned_speakers[190], "Legcrusher")
        log.learned_speakers = {190: "Trustee"}  # (learned so by an earlier version)
        self._talk(log, "Kurzak", replies=True)
        self.assertEqual(log.learned_speakers[190], "Kurzak")
        self._talk(log, "Trustee", replies=True, face=5)  # (a named face: nothing learned over it)
        self._talk(log, "Lazy guard", replies=True, face=6)
        self.assertEqual(set(log.learned_speakers), {190})
        self.assertEqual(log.speaker(5), "Kurzak")


class StatsTests(unittest.TestCase):
    def test_entry_for_dsclog(self):
        log = dag()
        entry = log.stats_entry(0)
        self.assertEqual(len(entry), dicelog.STATS_SIZE)
        self.assertEqual(struct.unpack_from("<Bb5B", entry), (1, 16, 11, 14, 12, 15, 16))  # (+1 the base THAC0)
        self.assertEqual(struct.unpack_from("<3H3b", entry, 8), (5, 6, game.NO_ITEM, 9, 18, 0))

    def test_empty_slot(self):
        self.assertEqual(dag().stats_entry(3), bytes(dicelog.STATS_SIZE))

    def test_enlarge_level(self):
        """The Effects screen's ENLARGED (+90% DAMAGE): the level of the Enlarge on a member, at its
        caster's level, in the last byte (DSCLOG's STATS_ENLARGE); none on someone else's."""
        log = dag()
        g = log.game
        self.assertEqual(log.stats_entry(0)[24], 0)
        g.effect_spells = lambda: [(game.Effect(0, 5, game.ENLARGE_EFFECT), 5),
                                   (game.Effect(1, 5, game.ENLARGE_EFFECT), 5)]
        creature_of = g.combatant_creature
        g.combatant_creature = lambda combatant: 2 if combatant == 5 else creature_of(combatant)
        g.effect_caster_level = lambda creature, spell: {2: 9}[creature]
        self.assertEqual(g.enlarge_level(0), 9)
        self.assertEqual(log.stats_entry(0)[24], 9)
        g.effect_spells = lambda: [(game.Effect(1, 5, game.ENLARGE_EFFECT), 5)]
        self.assertEqual(log.stats_entry(0)[24], 0)

    def test_armour_spells_ac(self):
        """The Effects screen's BARKSKIN (AC 4): the AC each armour spell on a member gives, as the
        game's AC routine (7C557h) has it from the effect's level (81B16h's: a spell's caster level,
        a psionic power's psionicist level), in bytes 25-27 (DSCLOG's STATS_ARMOUR; -128 none)."""
        log = dag()
        g = log.game
        self.assertEqual(struct.unpack_from("<3b", log.stats_entry(0), 25), (-128, -128, -128))
        g.effect_spells = lambda: [(game.Effect(0, 5, game.EFFECT_BARKSKIN), 81),
                                   (game.Effect(0, 5, game.EFFECT_FLESH_ARMOR), 154),
                                   (game.Effect(0, 5, game.EFFECT_VESTMENTS), 99)]
        creature_of = g.combatant_creature
        g.combatant_creature = lambda combatant: 2 if combatant == 5 else creature_of(combatant)
        g.effect_caster_level = lambda creature, spell: {81: 9, 99: 11}.get(spell)  # (None: a power)
        g.class_level = lambda creature, cls: 7 if cls == game.PSIONICIST else 0
        self.assertEqual(g.armour_spells_ac(0), {game.EFFECT_BARKSKIN: 4,  # 6 - 9 // 4
                                                 game.EFFECT_FLESH_ARMOR: 3,  # 10 - 7
                                                 game.EFFECT_VESTMENTS: 3})  # 5 - (11 - 5) // 3
        self.assertEqual(struct.unpack_from("<3b", log.stats_entry(0), 25), (4, 3, 3))
        g.effect_caster_level = lambda creature, spell: 4
        self.assertEqual(g.armour_spells_ac(0)[game.EFFECT_VESTMENTS], 5)  # (none better below 6th)

    def test_flesh_armor_by_the_power_check(self):
        """The power check picks it: the strength the helpers keep in the effect's record (+9)."""
        log = dag()
        g = log.game
        flesh = game.Effect(0, 0, game.EFFECT_FLESH_ARMOR)
        g.effect_spells = lambda: [(flesh, 154)]
        g.effect_caster_level = lambda creature, spell: None
        for level, amount, ac in ((0, 7, 3), (0, 8, 2), (0, 1, 9), (0, 0, 10), (0, 77, 10), (9, 7, 3), (9, 1, 9), (9, 0, 1)):
            with self.subTest(level=level, amount=amount):
                g.class_level = lambda creature, cls: level if cls == game.PSIONICIST else 0
                g.effect_amounts = lambda: [(game.Effect(1, 1, game.EFFECT_FLESH_ARMOR), 5), (flesh, amount)]
                self.assertEqual(g.armour_spells_ac(0), {game.EFFECT_FLESH_ARMOR: ac})


if __name__ == "__main__":
    unittest.main()
