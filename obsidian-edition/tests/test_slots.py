"""Spell slots: what's left, and the most the game gives (its tables, as the game holds them)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game
from test_dicelog import DS, LOAD_SEG, SHEETS, make_game

# The game's own tables (read from a running game): the rule numbers for each class number
# (clerics and druids 1-8: rules 3 then 4, preserver 11: rule 1, rangers 13-16: rule 2) and the
# rule words, and which classes cast which magic (bit 1 wizard, bit 2 priest)
CLASS_RULES = bytes([0] + [0x43] * 8 + [0, 0, 0x01, 0, 0x02, 0x02, 0x02, 0x02, 0])
RULES = (0x0000, 0x0500, 0x0331, 0x0900, 0x0360)
MAGIC = {c: 2 for c in list(range(1, 9)) + [13, 14, 15, 16]}
MAGIC[11] = 1
DRUID, FIGHTER, PRESERVER, PSIONICIST = 5, 9, 11, 12


def with_tables():
    log = make_game()
    m = log.guest.mem
    m[DS * 16 + game.SLOT_CLASS_RULES:DS * 16 + game.SLOT_CLASS_RULES + len(CLASS_RULES)] = CLASS_RULES
    struct.pack_into(f"<{len(RULES)}H", m, DS * 16 + game.SLOT_RULES, *RULES)
    magic = (LOAD_SEG + game.CLASS_MAGIC_SEG) * 16 + game.CLASS_MAGIC_OFF
    for cls, bits in MAGIC.items():
        m[magic + cls * 4] = bits
    return log


def set_character(log, member, classes, levels, wis, race=2, intel=10):
    m = log.guest.mem
    sheet = SHEETS + member * game.SHEET_SIZE
    m[sheet + game.SHEET_CLASSES:sheet + game.SHEET_CLASSES + 3] = bytes(classes)
    m[sheet + game.SHEET_LEVELS:sheet + game.SHEET_LEVELS + 3] = bytes(levels)
    m[sheet + game.SHEET_RACE] = race
    creature = game.far_pointer(log.guest, DS, game.CREATURES_PTR) + member * game.CREATURE_SIZE
    m[creature + game.CREATURE_ABILITIES + 4] = wis
    m[creature + game.CREATURE_ABILITIES + 3] = intel


class SlotTests(unittest.TestCase):
    def test_seen_in_play(self):
        """Two characters fresh from the start of a game: the game had filled their slots
        with exactly these."""
        log = with_tables()
        g = game.GameData(log.guest, DS)
        # K'ratchek, thri-kreen fighter/druid/psionicist 2/2/2 with WIS 19: druid's 1 first-level
        # slot plus WIS 19's bonus, which counts at spell levels the druid can't cast yet
        set_character(log, 1, (FIGHTER, DRUID, PSIONICIST), (2, 2, 2), 19, race=8)
        self.assertEqual([g.max_spell_slots(1, 2, level) for level in range(1, 6)], [5, 3, 2, 1, 0])
        self.assertEqual([g.max_spell_slots(1, 1, level) for level in range(1, 3)], [0, 0])
        # ... but the druid casts only first-level spells yet: only those are shown
        self.assertEqual([g.max_spell_slots(1, 2, level, wis=False) for level in range(1, 3)], [2, 0])
        self.assertEqual(g.spell_slots(1), [("Priest", [(1, 0, 5)])])
        # Cermak, preserver/gladiator 1/3: one first-level wizard slot (WIS doesn't count)
        set_character(log, 2, (PRESERVER, 10, 0), (1, 3, 0), 17)
        self.assertEqual([g.max_spell_slots(2, 1, level) for level in range(1, 3)], [1, 0])

    def test_left_and_most(self):
        log = with_tables()
        g = game.GameData(log.guest, DS)
        set_character(log, 2, (PRESERVER, 10, 0), (1, 3, 0), 17)
        log.guest.mem[DS * 16 + game.SLOTS_LEFT["Wizard"] + 2 * game.SLOTS_STRIDE + 1] = 0  # cast it
        self.assertEqual(g.spell_slots(2), [("Wizard", [(1, 0, 1)])])
        set_character(log, 0, (FIGHTER, 0, 0), (5, 0, 0), 18)
        self.assertEqual(g.spell_slots(0), [])

    def test_a_thief_past_20th(self):
        """A thief's illusions (Wake of the Ravager, Dragon Kings: kits.ROGUE_SLOTS): the USE screen had no SPELLS LEFT for
        a plain thief (playtest 2026-12-28), a Shinobi's row being its kit's. None at 20th, with a preserver's class, or
        without AD&D's tables."""
        log = with_tables()
        g = game.GameData(log.guest, DS)
        g.rules |= game.RULE_ADND_TABLES
        set_character(log, 1, (game.THIEF, 0, 0), (27, 0, 0), 12)
        self.assertEqual([(kind, [(level, most) for level, _, most in levels]) for kind, levels in g.spell_slots(1)],
                         [("Wizard", [(1, 5), (2, 5), (3, 5), (4, 4), (5, 3), (6, 1)])])
        self.assertEqual(log.slots_lines(1).count("WIZ /"), 6)
        g.rules &= ~game.RULE_ADND_TABLES
        self.assertEqual(g.spell_slots(1), [])
        g.rules |= game.RULE_ADND_TABLES
        set_character(log, 1, (game.THIEF, 0, 0), (20, 0, 0), 12)
        self.assertEqual(g.spell_slots(1), [])
        set_character(log, 1, (game.THIEF, PRESERVER, 0), (27, 1, 0), 12)
        self.assertEqual([most for _, _, most in g.spell_slots(1)[0][1]], [1])

    def test_human_dual_class(self):
        """A human's second class counts only while its level is below the first's."""
        log = with_tables()
        g = game.GameData(log.guest, DS)
        set_character(log, 0, (FIGHTER, PRESERVER, 0), (5, 3, 0), 10, race=game.HUMAN)
        self.assertEqual(g.max_spell_slots(0, 1, 1), 2)
        set_character(log, 0, (FIGHTER, PRESERVER, 0), (5, 5, 0), 10, race=game.HUMAN)
        self.assertEqual(g.max_spell_slots(0, 1, 1), 0)

    def test_levels_reached(self):
        """A 7th level cleric with WIS 18 casts spells up to the 4th level: the game's 5th-level
        bonus slot isn't shown."""
        log = with_tables()
        g = game.GameData(log.guest, DS)
        set_character(log, 0, (1, 0, 0), (7, 0, 0), 18)
        self.assertEqual([level for level, _, _ in g.spell_slots(0)[0][1]],
                         [n for n in range(1, 8) if g.max_spell_slots(0, 2, n, wis=False)])
        self.assertEqual(max(level for level, _, _ in g.spell_slots(0)[0][1]), 4)

    def test_text(self):
        self.assertEqual(game.slots_text([(1, 3, 5), (2, 0, 2)]), "1st 3/5, 2nd 0/2")


    def test_kits(self):
        """The kits' slots (kits.slots, kits.slot_level), as DSCLOG's PROBE_SLOTS and
        PROBE_SLOT_LEVEL: a Crusader's 1 fewer, an Elementalist's a level
        behind, a Seeker's own table; and only with the rule."""
        log = with_tables()
        g = game.GameData(log.guest, DS, rules=game.RULE_KITS)
        sheet = SHEETS
        kit = lambda k: log.guest.mem.__setitem__(sheet + 0x43, k)
        set_character(log, 0, (PRESERVER, 0, 0), (5, 0, 0), 10, intel=19)
        plain = [g.max_spell_slots(0, 1, n) for n in range(1, 5)]
        kit(1)  # a Scholar: as it is (its gift spells more, not slots), whatever its INT
        self.assertEqual([g.max_spell_slots(0, 1, n) for n in range(1, 5)], plain)
        kit(3)  # an Arcanist: as it is
        self.assertEqual([g.max_spell_slots(0, 1, n) for n in range(1, 5)], plain)
        set_character(log, 0, (1, 0, 0), (7, 0, 0), 18)
        kit(0)
        cleric = [g.max_spell_slots(0, 2, n) for n in range(1, 6)]
        kit(3)  # a Crusader
        self.assertEqual([g.max_spell_slots(0, 2, n) for n in range(1, 6)], [max(0, n - 1) for n in cleric])
        set_character(log, 0, (1, 0, 0), (6, 0, 0), 18)
        kit(0)
        sixth = [g.max_spell_slots(0, 2, n) for n in range(1, 6)]
        set_character(log, 0, (1, 0, 0), (7, 0, 0), 18)
        kit(1)  # an Elementalist at 7th level: a 6th level cleric's, but 1 at the 4th level its own level reaches
        self.assertEqual([g.max_spell_slots(0, 2, n) for n in range(1, 6)], sixth[:3] + [max(1, sixth[3]), 0])
        set_character(log, 0, (13, 0, 0), (8, 0, 0), 18)
        kit(3)  # a Seeker
        self.assertEqual([g.max_spell_slots(0, 2, n) for n in range(1, 5)], [2, 1, 0, 0])
        self.assertEqual(g.spell_slots(0), [("Priest", [(1, 0, 2), (2, 0, 1)])])
        g.rules = 0  # (without kits an 8th-level ranger's own: AD&D's one 1st-level slot)
        self.assertEqual([g.max_spell_slots(0, 2, n) for n in range(1, 5)], [1, 0, 0, 0])

    def test_crusader_wis_level(self):
        """A Crusader cleric of 7th level with WIS 19 (the sequel's Terrannus): its 1 fewer leaves the class
        no 4th-level slot of its own, but WIS's is cast there, so the 4th level's line is shown (USE showed
        SPELLS LEFT and nothing under it, 2026-11-29)."""
        log = with_tables()
        g = game.GameData(log.guest, DS, rules=game.RULE_KITS)
        set_character(log, 0, (1, 0, 0), (7, 0, 0), 19)
        log.guest.mem[SHEETS + 0x43] = 3  # a Crusader
        most = [g.max_spell_slots(0, 2, n) for n in range(1, 5)]
        self.assertEqual(g.max_spell_slots(0, 2, 4, wis=False), 0)
        self.assertGreater(most[3], 0)
        self.assertEqual([level for level, _, _ in g.spell_slots(0)[0][1]], [1, 2, 3, 4])


if __name__ == "__main__":
    unittest.main()
