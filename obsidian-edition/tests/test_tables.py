"""AD&D's class tables (tables.py), as the Player's Handbook and Dark Sun have them."""

import os
import re
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, kits, ravager, ravlog, tables
from test_dicelog import DS
from test_slots import CLASS_RULES, RULES, set_character, with_tables


class TablesTests(unittest.TestCase):
    def test_xp(self):
        self.assertEqual(tables.xp_needed("gladiator", 1), 2250)
        self.assertEqual(tables.xp_needed("ranger", 1), 2250)
        self.assertEqual(tables.xp_needed("thief", 1), 1250)
        self.assertEqual(tables.xp_needed("preserver", 9), 250000)
        self.assertEqual(tables.xp_needed("cleric", 10), 675000)
        self.assertEqual(tables.xp_needed("thief", 12), 660000)
        self.assertEqual(tables.xp_needed("druid", 12), 750000)
        self.assertIsNone(tables.xp_needed("fighter", 14))
        for row in tables.ROWS:
            xp = tables.XP[row]
            self.assertEqual(len(xp), 14)
            self.assertEqual(list(xp), sorted(xp))

    def test_xp_share(self):
        """The XP cap's share (DSCLOG's LEVEL_ROOM; test_dsclog's test_level_room_is_the_xp_share
        runs both): all of it for one class, divided for several, less the old classes' for a human."""
        cap = 749_999
        self.assertEqual(tables.xp_share((9, 0, 0), (12, 0, 0), False, cap), cap)
        self.assertEqual(tables.xp_share((9, 17, 0), (8, 9, 0), False, cap), 374_999)
        self.assertEqual(tables.xp_share((9, 17, 11), (8, 9, 8), False, cap), 249_999)
        self.assertEqual(tables.xp_share((0, 0, 0), (0, 0, 0), False, cap), cap)
        self.assertEqual(tables.xp_share((9, 0, 0), (12, 0, 0), True, cap), cap)  # (never changed class)
        self.assertEqual(tables.xp_share((17, 9, 0), (1, 7, 0), True, cap), cap - 64_000)  # (fighter 7th)
        self.assertEqual(tables.xp_share((11, 17, 13), (1, 9, 5), True, cap), cap - 110_000 - 18_000)
        self.assertEqual(tables.xp_share((11, 1, 0), (1, 10, 0), True, cap), cap - 450_000)  # (cleric 10th)
        self.assertEqual(tables.xp_share((11, 5, 9), (1, 13, 12), True, cap), 0)  # (more than all of it)
        self.assertEqual(tables.xp_share((11, 9, 0), (1, 15, 0), True, cap), 0)  # (past the tables)
        self.assertEqual(sorted(tables.CLASS_ROWS), list(range(1, 18)))

    def test_slots(self):
        self.assertEqual([tables.slots(1, 5, s) for s in range(1, 6)], [3, 3, 1, 0, 0])  # cleric
        self.assertEqual([tables.slots(6, 9, s) for s in range(1, 6)], [4, 4, 3, 2, 1])  # druid
        self.assertEqual([tables.slots(11, 5, s) for s in range(1, 6)], [4, 2, 1, 0, 0])  # preserver
        self.assertEqual([tables.slots(5, 12, s) for s in range(1, 6)], [6, 5, 5, 3, 2])  # druid 12th
        self.assertEqual(tables.slots(11, 14, 5), 4)  # (12th's past it)
        self.assertEqual(tables.slots(1, 0, 1), 0)
        self.assertEqual(tables.slots(1, 3, 6), 0)
        for cls in (9, 13, 17):  # fighter, ranger, thief: the game's
            self.assertIsNone(tables.slots(cls, 9, 1))

    def test_priest_thac0(self):
        self.assertEqual([tables.priest_thac0(level) for level in range(1, 11)],
                         [20, 20, 20, 18, 18, 18, 16, 16, 16, 14])

    def test_ravager_xp(self):
        """The sequel's: SL's to 14th, then each level a step more, to 30th (the owner's AD&D tables past 20th,
        2026-11-25); DSCLOG2's XP_FIXES AD&D's."""
        for row in tables.ROWS:
            xp = tables.RAV_XP[row]
            self.assertEqual(len(xp), 30)
            self.assertEqual(xp[:14], tables.XP[row])
            self.assertEqual(list(xp), sorted(xp))
        self.assertEqual(tables.RAV_XP["druid"][19], 5500000)
        self.assertEqual(tables.RAV_XP["psionicist"][17], 2400000)
        self.assertEqual({row: (tables.RAV_XP[row][20], tables.RAV_XP[row][29]) for row in tables.ROWS},
                         {"cleric": (2925000, 4950000), "druid": (6000000, 10500000), "fighter": (3250000, 5500000),
                          "gladiator": (3900000, 6600000), "preserver": (4125000, 7500000),
                          "psionicist": (3300000, 7000000), "ranger": (3900000, 6600000),
                          "thief": (2500000, 6200000)})
        asm = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "dsclog2.asm")).read()
        fixes = re.findall(r"^\s+XP_FIX (\d+), (\d+), (\d+)", asm, re.M)
        self.assertEqual(len(fixes), 20)
        for row, index, xp in fixes:
            self.assertEqual(tables.RAV_XP[tables.ROWS[int(row)]][int(index)], int(xp))

    def test_ravager_slots(self):
        """The Player's Handbook's to 20th level, the owner's to 30th; DSCLOG2's RAV_SLOTS the same."""
        self.assertEqual([tables.rav_slots(11, 20, s) for s in range(1, 11)], [5, 5, 5, 5, 5, 4, 3, 3, 2, 1])
        self.assertEqual([tables.rav_slots(1, 20, s) for s in range(1, 11)], [9, 9, 9, 8, 7, 5, 2, 1, 0, 0])
        self.assertEqual([tables.rav_slots(11, 25, s) for s in range(1, 11)], [5] * 9 + [2])
        self.assertEqual([tables.rav_slots(11, 30, s) for s in range(1, 11)], [7, 7, 7, 7, 7, 7, 7, 6, 6, 4])
        # (Dragon Kings', the owner's 2026-12-17: a cleric's 8th-10th, a preserver's 10th from 20th)
        self.assertEqual([tables.rav_slots(1, 30, s) for s in (8, 9, 10)], [4, 3, 3])
        self.assertEqual([tables.rav_slots(1, 25, s) for s in (8, 9, 10)], [3, 2, 0])
        self.assertEqual([tables.rav_slots(5, 30, s) for s in (8, 9, 10)], [0, 0, 0])  # (a druid: none)
        self.assertEqual([tables.rav_slots(1, 21, s) for s in range(1, 8)], [9, 9, 9, 9, 8, 6, 2])
        self.assertEqual([tables.rav_slots(1, 30, s) for s in range(1, 8)], [9, 9, 9, 9, 9, 9, 8])
        self.assertEqual(tables.rav_slots(1, 35, 7), 8)
        self.assertEqual(tables.rav_slots(1, 0, 1), 0)
        self.assertIsNone(tables.rav_slots(12, 9, 1))  # (a psionicist)
        self.assertIsNone(tables.rav_slots(17, 9, 1))
        for level in range(1, 13):  # (SL's to 12th)
            for spell in range(1, 6):
                self.assertEqual(tables.rav_slots(1, level, spell), tables.slots(1, level, spell))
                self.assertEqual(tables.rav_slots(11, level, spell), tables.slots(11, level, spell))
        asm = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "dsclog2.asm")).read()
        body = asm[asm.index("\nrav_slots:"):]
        rows = [tuple(int(n) for n in line.split(";")[0].replace("db", "").split(","))
                for line in body.splitlines()[2:92]]
        want = [(r + (0,) * 10)[:10] for r in tables.RAV_PRIEST_SLOTS + tables.RAV_WIZARD_SLOTS
                + tables.RAV_RANGER_SLOTS]
        self.assertEqual(rows, want)
        self.assertIn("DRUID_SLOT_LEVELS equ 15", asm)  # (ADND_SLOTS: a druid's rows stop at 15th's)

    def test_ravager_druid_slots(self):
        """The owner's table (2026-11-25): a druid's slots the cleric's to 15th, then 15th's, 6 6 6 6 4 2 1."""
        for level in range(1, 16):
            for spell in range(1, 10):
                self.assertEqual(tables.rav_slots(5, level, spell), tables.rav_slots(1, level, spell))
        for cls in tables.DRUIDS:
            for level in range(15, 31):
                self.assertEqual([tables.rav_slots(cls, level, s) for s in range(1, 10)],
                                 [6, 6, 6, 6, 4, 2, 1, 0, 0])
        self.assertEqual([tables.rav_slots(1, 16, s) for s in range(1, 8)], [7, 7, 7, 6, 4, 3, 1])

    def test_ravager_ranger_slots(self):
        """A ranger's priest spells, the Player's Handbook's (the owner's table): none to 7th, 1 at 8th, 3 3 3
        from 16th; the game's formula gave more at 12th to 14th."""
        got = {level: tuple(tables.rav_slots(14, level, s) for s in (1, 2, 3)) for level in range(1, 31)}
        self.assertEqual(got[7], (0, 0, 0))
        self.assertEqual([got[level] for level in range(8, 17)],
                         [(1, 0, 0), (2, 0, 0), (2, 1, 0), (2, 2, 0), (2, 2, 1), (3, 2, 1), (3, 2, 2), (3, 3, 2),
                          (3, 3, 3)])
        self.assertEqual(got[20], (3, 3, 3))
        self.assertEqual(got[30], (3, 3, 3))
        self.assertEqual(tables.rav_slots(14, 20, 4), 0)

    def test_ravager_saves(self):
        """The Player's Handbook's Table 60 by group, the psionicists' Dark Sun's Table 8; save_bands.inc
        (DSCLOG's and DSCLOG2's SAVE_BANDS) the same bands, the psionicists' fifth."""
        self.assertEqual(tables.rav_saves(1, 9), (8, 10, 9, 9, 11))
        self.assertEqual(tables.rav_saves(1, 20), (3, 5, 4, 4, 6))
        self.assertEqual(tables.rav_saves(0, 19), (2, 6, 5, 8, 7))
        self.assertEqual(tables.rav_saves(2, 21), (8, 3, 5, 7, 4))
        self.assertEqual(tables.rav_saves(3, 13), (10, 8, 9, 13, 9))
        self.assertEqual(tables.rav_saves(3, 1, psionicist=True), (13, 15, 10, 16, 15))
        self.assertEqual(tables.rav_saves(3, 12, psionicist=True), (11, 11, 8, 13, 12))
        self.assertEqual(tables.rav_saves(3, 30, psionicist=True), (8, 5, 5, 9, 7))
        for group, psi in ((0, False), (1, False), (2, False), (3, False), (3, True)):
            for level in range(2, 30):
                self.assertTrue(all(a <= b for a, b in zip(tables.rav_saves(group, level, psi),
                                                          tables.rav_saves(group, level - 1, psi))))
        # a character's: the best of each class's (a psionicist/thief its thief's and its psionicist's)
        self.assertEqual(tables.class_saves([(12, 9), (17, 13)]), (10, 8, 8, 13, 9))
        self.assertEqual(tables.class_saves([(12, 9)]), (11, 11, 8, 13, 12))
        self.assertEqual(tables.class_saves([(9, 10), (11, 6)]), (8, 9, 9, 9, 10))
        inc = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "save_bands.inc")).read()
        body = inc[inc.index("\nsave_bands:"):inc.index("\nsave_bands_end:")]
        numbers = [int(n) for line in body.splitlines()[2:]
                   for n in line.split(";")[0].replace("db", "").split(",") if n.strip()]
        self.assertEqual(numbers, [n for bands in tables.RAV_SAVE_BANDS for first, saves in bands
                                   for n in (first, *saves)])

    def test_ravager_thief_table(self):
        """DSCLOG2's THIEF_TABLE: game.AD_D_THIEF, 17 levels (the owner's table, SL's to 13th)."""
        asm = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                                "dsclog2.asm")).read()
        body = asm[asm.index("\nthief_table:"):]
        rows = [tuple(int(n) for n in line.split(";")[0].replace("db", "").split(","))
                for line in body.splitlines()[2:10]]
        self.assertEqual(rows, [tuple(r) for r in game.AD_D_THIEF])
        self.assertIn("THIEF_LEVELS equ 17", asm)
        sl = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos",
                               "dsclog.asm")).read()
        body = sl[sl.index("\nthief_table:"):]
        rows = [tuple(int(n) for n in line.split(";")[0].replace("db", "").split(","))
                for line in body.splitlines()[2:10]]
        self.assertEqual(rows, [tuple(r[:13]) for r in game.AD_D_THIEF])


class GuideSlotTests(unittest.TestCase):
    """MAGIC.md's spell slot tables: every cell the tables' (tables.slots; Wake of the Ravager's
    tables.rav_slots), a ranger's in Shattered Lands and WIS's bonus slots the games' own rule as the Loader reads
    it (GameData.max_spell_slots on test_slots' tables), and those tables read in both programs."""
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    CLERIC, DRUID, PRESERVER, RANGER = 1, 5, 11, 14
    RANGERS = range(13, 17)
    NONE, SAME = "\u2013", "the same"
    # the games' slot routine, asked one class's slots at a spell level: the same code in both programs but for
    # the places of its two tables, the class rule bytes (read at +16h) and the rule words (at +26h)
    ROUTINE = {"Shattered Lands": 0x5E4C2, "Wake of the Ravager": 0x62A10}

    def section(self):
        """The spell slots section's tables: [(the header's cells, [each row's cells])]."""
        with open(os.path.join(self.HERE, "MAGIC.md"), encoding="utf-8") as f:
            page = f.read()
        body = page[page.index("\n### Spell slots\n"):page.index("\n### Learning preserver spells\n")]
        found, rows = [], None
        for line in body.splitlines():
            if not line.startswith("|"):
                rows = None
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if rows is None:
                rows = []
                found.append((cells, rows))
            elif set(line) - set("|-: "):
                rows.append(cells)
        return found

    def table(self, *first):
        """The one table of the section whose header starts with FIRST."""
        (header, rows), = [t for t in self.section() if tuple(t[0][:len(first)]) == first]
        return header, rows

    @classmethod
    def text(cls, counts):
        """A row of slots as the page writes it: "3 2 1", NONE for none."""
        counts = list(counts)
        while counts and not counts[-1]:
            counts.pop()
        return " ".join(map(str, counts)) or cls.NONE

    @staticmethod
    def own(cls, level, wis=10, with_wis=True):
        """The games' own rule for a character of one class at spell levels 1 to 7 (for a cleric, druid or
        preserver the level's part is AD&D's, the mod's)."""
        log = with_tables()
        g = game.GameData(log.guest, DS)
        g.rules = 0
        set_character(log, 1, (cls, 0, 0), (level, 0, 0), wis)
        return [g.max_spell_slots(1, 2, s, wis=with_wis) for s in range(1, 8)]

    def test_shattered_lands(self):
        """The first table: AD&D's for a cleric, druid and preserver, the game's own for a ranger, each to its
        highest level under the XP cap, NONE past it."""
        header, rows = self.table("Level", "Cleric, druid")
        self.assertEqual(header, ["Level", "Cleric, druid", "Preserver", "Ranger"])
        top = {row: sum(xp <= game.XP_CAP for xp in tables.XP[row])
               for row in ("cleric", "druid", "preserver", "ranger")}
        self.assertEqual(top, {"cleric": 11, "druid": 12, "preserver": 11, "ranger": 10})
        self.assertEqual([r[0] for r in rows], [str(n) for n in range(1, 12)] + ["12 (druid)"])
        for level, row in enumerate(rows, 1):
            with self.subTest(level=level):
                priest = [tables.slots(self.DRUID, level, s) for s in range(1, 7)]
                self.assertEqual(priest, [tables.slots(self.CLERIC, level, s) for s in range(1, 7)])
                self.assertEqual(row[1], self.text(priest))
                wizard = [tables.slots(self.PRESERVER, level, s) for s in range(1, 7)]
                self.assertEqual(row[2], self.text(wizard) if level <= top["preserver"] else self.NONE)
                self.assertEqual(row[3], self.text(self.own(self.RANGER, level)) if level <= top["ranger"]
                                 else self.NONE)

    def test_a_rangers_own(self):
        """What the page says of a ranger's slots: the game's own count for every ranger class, nothing for WIS,
        AD&D's to 11th level (the Player's Handbook's, the sequel's table), and more from 12th."""
        for level in range(1, 31):
            own = self.own(self.RANGER, level)
            for cls in self.RANGERS:
                self.assertEqual(self.own(cls, level, wis=25), own)
            handbook = [tables.rav_slots(self.RANGER, level, s) for s in range(1, 8)]
            if level <= 11:
                self.assertEqual(own, handbook)
            else:
                self.assertNotEqual(own, handbook)
        self.assertEqual([self.text(self.own(self.RANGER, level)) for level in (7, 8, 9, 10, 11, 12, 13, 14)],
                         [self.NONE, "1", "2", "2 1", "2 2", "3 2 1", "3 2 2", "3 3 2 1"])
        # "casts as a priest of its level less 7", in the sequel "no higher than 9th"
        self.assertEqual((kits.ranger_cast_drop(0), kits.ranger_cast_most(0)), (7, 9))

    def test_wake_of_the_ravager(self):
        """The sequel's table: from the level after a ranger's last in Shattered Lands to 30th, every cell
        tables.rav_slots' (SAME: the level before's; a dash past the class's last level); below it the two games' tables are one."""
        header, rows = self.table("Level", "Cleric")
        self.assertEqual(header, ["Level", "Cleric", "Druid", "Preserver", "Ranger"])
        self.assertEqual([r[0] for r in rows], [str(n) for n in range(11, tables.RAV_SLOT_LEVELS + 1)])
        classes = (self.CLERIC, self.DRUID, self.PRESERVER, self.RANGER)
        slots = lambda cls, level: [tables.rav_slots(cls, level, s) for s in range(1, 11)]
        for row in rows:
            level = int(row[0])
            for name, cell, cls in zip(header[1:], row[1:], classes):
                last = sum(xp <= 5625000 for xp in tables.RAV_XP[name.lower()])
                with self.subTest(level=level, column=name):
                    if level > last:
                        self.assertEqual(cell, "–")
                    elif cell == self.SAME:
                        self.assertEqual(slots(cls, level), slots(cls, level - 1))
                    else:
                        self.assertEqual(cell, self.text(slots(cls, level)))
        for level in range(1, 11):
            for cls in (self.CLERIC, self.DRUID, self.PRESERVER):
                self.assertEqual(slots(cls, level)[:6], [tables.slots(cls, level, s) for s in range(1, 7)])
            self.assertEqual(slots(self.RANGER, level)[:7], self.own(self.RANGER, level))
        # "a druid's stop growing at 15th, a ranger's at 16th"
        for cls, last in ((self.DRUID, 15), (self.RANGER, 16)):
            self.assertNotEqual(slots(cls, last), slots(cls, last - 1))
            self.assertEqual({tuple(slots(cls, level)) for level in range(last, 31)}, {tuple(slots(cls, last))})
        self.assertEqual(self.text(slots(self.RANGER, 30)), "3 3 3")

    def test_wis(self):
        """The bonus slots for WIS: the games' own rule for a cleric and a druid, and WIS 25's 7th-level slot."""
        header, rows = self.table("WIS")
        self.assertEqual(header, ["WIS", "1st", "2nd", "3rd", "4th", "5th", "6th"])
        self.assertEqual([r[0] for r in rows], [str(n) for n in range(13, 26)])
        bonus = lambda cls, wis: [a - b for a, b in zip(self.own(cls, 12, wis), self.own(cls, 12, wis, False))]
        for row in rows:
            wis = int(row[0])
            with self.subTest(wis=wis):
                self.assertEqual([int(c or 0) for c in row[1:]], bonus(self.CLERIC, wis)[:6])
                self.assertEqual(bonus(self.DRUID, wis), bonus(self.CLERIC, wis))
                self.assertEqual(bonus(self.CLERIC, wis)[6], int(wis == 25))
        self.assertEqual(bonus(self.CLERIC, 12), [0] * 7)

    def test_the_games_own_tables(self):
        """Both programs hold the rule's tables as test_slots has them (a ranger's rule 2 for its level and none
        for WIS; the rule words), where their slot routines read them. Skipped without the games' files
        (DSUN_EXE, DSUN_WOTR)."""
        self.assertEqual({CLASS_RULES[cls] for cls in self.RANGERS}, {0x02})
        self.assertEqual(RULES[2], 0x0331)
        places = {
            "Shattered Lands": (os.environ.get("DSUN_EXE") or "/tmp/playtest/inst/DSUN.EXE", game.DGROUP,
                                game.SLOT_CLASS_RULES, game.SLOT_RULES),
            "Wake of the Ravager": (os.path.join(os.environ.get("DSUN_WOTR") or "/tmp/playtest/rav", "DSUN.EXE"),
                                    ravager.DGROUP, ravlog.ADDRESSES["SLOT_CLASS_RULES"],
                                    ravlog.ADDRESSES["SLOT_RULES"])}
        for name, (path, dgroup, class_rules, rules) in places.items():
            if not os.path.isfile(path):
                self.skipTest(f"needs {name}'s DSUN.EXE")
            with open(path, "rb") as f:
                exe = f.read()
            data = struct.unpack_from("<H", exe, 8)[0] * 16 + dgroup * 16  # (the header, then DS's place)
            routine = self.ROUTINE[name]
            with self.subTest(game=name):
                self.assertEqual(exe[data + class_rules:data + class_rules + len(CLASS_RULES)], CLASS_RULES)
                self.assertEqual(struct.unpack_from(f"<{len(RULES)}H", exe, data + rules), RULES)
                self.assertEqual(exe[routine + 0x16:routine + 0x1A], b"\x8a\x87" + struct.pack("<H", class_rules))
                self.assertEqual(exe[routine + 0x26:routine + 0x2A], b"\x8b\x97" + struct.pack("<H", rules))


if __name__ == "__main__":
    unittest.main()
