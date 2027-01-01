"""CHARACTERS.md's tables of each class's levels, held against the mod's rules (tables.py, specialize.py)."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, ravager, specialize, tables

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WARRIORS = ("fighter", "gladiator", "ranger")
CLASSES = WARRIORS + ("thief", "preserver", "cleric", "druid", "psionicist")
SAVE_ROW = dict(fighter=1, gladiator=1, ranger=1, cleric=0, druid=0, preserver=2, thief=3, psionicist=4)
SLOTS = dict(ranger=tables.RAV_RANGER_SLOTS, preserver=tables.RAV_WIZARD_SLOTS,
             cleric=tables.RAV_PRIEST_SLOTS, druid=tables.RAV_DRUID_SLOTS)


def thac0(cls, level):
    if cls in WARRIORS:
        return max(21 - level, 1)
    if cls in ("cleric", "druid"):
        return max(20 - 2 * ((level - 1) // 3), 8)
    if cls == "preserver":
        return max(20 - (level - 1) // 3, 14)
    return max(20 - (level - 1) // 2, 11)


def highest(cls, cap):
    return sum(xp <= cap for xp in tables.RAV_XP[cls])


def number(text):
    return int(text.replace(",", ""))


class ClassLevelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
            cls.page = f.read()

    def section(self, cls):
        start = self.page.index(f"\n### {cls.capitalize()}\n")
        return self.page[start:self.page.index(" kits](KITS.md#", start)]

    def rows(self, cls):
        """Each level's row, as {column: text}. A row of several levels gives one for each."""
        found, head = {}, None
        for line in self.section(cls).splitlines():
            if not line.startswith("|"):
                head = None
                continue
            cells = [c.strip() for c in line.strip()[1:-1].split("|")]
            if cells[0] == "Level":
                head = cells
            elif head and not cells[0].startswith("-"):
                first, _, last = cells[0].partition("–")
                for level in range(int(first), int(last or first) + 1):
                    self.assertNotIn(level, found)
                    row = found[level] = dict(zip(head, cells))
                    more = re.fullmatch(r"([\d,]+) more for each", row["XP"])
                    row["XP"] = found[level - 1]["XP"] + number(more[1]) if more else number(row["XP"])
        return found

    def test_highest_levels(self):
        for cls in CLASSES:
            with self.subTest(cls=cls):
                sl, wake = highest(cls, game.XP_CAP), highest(cls, ravager.RAV_XP_CAP)
                text = self.section(cls)
                self.assertIn(f"level {sl} in Shattered Lands and level {wake} in Wake of the Ravager", text)
                self.assertEqual(sorted(self.rows(cls)), list(range(1, wake + 1)))
                self.assertRegex(text, rf"\n\| {sl} \|[^\n]*\n\nOnly Wake of the Ravager has these levels:\n")

    def test_xp_and_thac0(self):
        for cls in CLASSES:
            for level, row in self.rows(cls).items():
                with self.subTest(cls=cls, level=level):
                    self.assertEqual(row["XP"], tables.RAV_XP[cls][level - 1])
                    self.assertEqual(number(row["THAC0"]), thac0(cls, level))

    def test_better_saves(self):
        for cls in CLASSES:
            bands = [first for first, _ in tables.RAV_SAVE_BANDS[SAVE_ROW[cls]]][1:]
            rows = self.rows(cls)
            with self.subTest(cls=cls):
                self.assertEqual([n for n in rows if "Your saves get better" in rows[n]["What is new"]],
                                 [n for n in bands if n in rows])

    def test_new_spell_levels(self):
        for cls, slots in SLOTS.items():
            rows, known = self.rows(cls), 0
            for level, row in rows.items():
                now = sum(1 for n in slots[level - 1] if n) if level <= len(slots) else known
                new = re.search(r"spells of level (\d+)", row["What is new"])
                with self.subTest(cls=cls, level=level):
                    self.assertEqual(int(new[1]) if new else None, now if now > known else None)
                known = now

    def test_warriors_attacks(self):
        def text(halves):
            return f"{halves}/2" if halves % 2 else str(halves // 2)
        for cls in WARRIORS:
            for level, row in self.rows(cls).items():
                other = 2 + (level >= 7) + (level >= 13)
                chosen = other + 1 + (2 if cls == "fighter" and level >= specialize.GRAND_MASTERY else 0)
                with self.subTest(cls=cls, level=level):
                    self.assertEqual(row["Attacks, chosen weapon"], text(chosen))
                    self.assertEqual(row["Attacks, other weapons"], text(other))

    def test_a_fighters_second_weapon(self):
        """Its attacks from the 13th and the 21st level, as the text after the table tells."""
        with open(os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
            text = " ".join(f.read().split())
        m = re.search(r"you attack (\d)/2 times a round in melee from level (\d+), and (\d)/2 times from level (\d+)", text)
        self.assertEqual((int(m[1]), int(m[2])), (specialize.attacks(5, specialize.SPECIAL), specialize.SECOND_FROM))
        self.assertEqual((int(m[3]), int(m[4])), (specialize.attacks(5, specialize.GRAND),
                                                  specialize.SECOND_FROM + specialize.GRAND_MASTERY - 1))

    def test_a_rangers_bow(self):
        shots = {n: tuple(map(int, m.groups())) for n, row in self.rows("ranger").items()
                 if (m := re.search(r"bow (\d) times a round, instead of (\d)", row["What is new"]))}
        self.assertEqual(shots, {7: (3, 2), 13: (4, 3)})

    def test_whole_sentences(self):
        for cls in CLASSES:
            for level, row in self.rows(cls).items():
                with self.subTest(cls=cls, level=level):
                    self.assertRegex(row["What is new"], r"^$|^(You|Your|While you) .*\.$")

    def test_a_gladiators_armour(self):
        better = {n: int(m[1]) for n, row in self.rows("gladiator").items()
                  if (m := re.search(r"AC is (\d) better", row["What is new"]))}
        self.assertEqual(better, {n: n // 5 for n in range(5, 27, 5)})


if __name__ == "__main__":
    unittest.main()
