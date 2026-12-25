"""Fast-talking: The Complete Thief's Handbook's roll, the kits and the words (fasttalk.py)."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import fasttalk as ft
from dsloader import game, kits


class FakeGame:
    """Party member 0 (CHA, KITS) and person 5 (NAME, INT, WIS, RACE)."""

    def __init__(self, cha=12, kids=(), name="Kurzak", intelligence=12, wisdom=12, race=1):
        self.cha, self.kids, self.name, self.scores, self.race = cha, kids, name, (intelligence, wisdom), race

    def creature_name(self, n):
        return self.name if n else "Cilla"

    def creature(self, n):
        abilities = (12, 12, 12, *self.scores, 12) if n else (12, 12, 12, 12, 12, self.cha)
        return bytes(game.CREATURE_ABILITIES) + bytes(abilities)

    def sheet(self, _):
        return bytes(game.SHEET_RACE) + bytes((self.race,))

    def kit_ids(self, _):
        return list(self.kids)


def need(**kw):
    return ft.chance(FakeGame(**kw), 0, 5).need


class ChanceTests(unittest.TestCase):
    def test_table_3(self):
        """PHBR2 p. 17, Table 3."""
        intelligence = {3: None, 4: -3, 5: -3, 6: -1, 8: -1, 9: 0, 12: 0, 13: 1, 15: 1, 16: 2, 17: 2, 18: 3, 19: 5, 20: None, 25: None}
        wisdom = {3: -5, 4: -3, 5: -3, 6: -1, 8: -1, 9: 0, 12: 0, 13: 1, 15: 1, 16: 3, 17: 3, 18: 5, 19: None, 25: None}
        self.assertEqual({n: ft.modifier(ft.INTELLIGENCE, n) for n in intelligence}, intelligence)
        self.assertEqual({n: ft.modifier(ft.WISDOM, n) for n in wisdom}, wisdom)

    def test_need(self):
        self.assertEqual(need(), 12)
        self.assertEqual(need(intelligence=17, wisdom=17), 7)
        self.assertEqual(need(intelligence=8, wisdom=5), 16)
        self.assertEqual(need(cha=18, intelligence=5, wisdom=3), 19)  # (a natural 20 always fails)
        self.assertEqual(need(cha=3, intelligence=19, wisdom=18), 0)
        for listener in ({"intelligence": 3}, {"intelligence": 20}, {"wisdom": 19}, {"name": "Mastyrial"}):
            self.assertIsNone(need(**listener), listener)

    def test_kits(self):
        for kid, name, race, more in (
                (kits.SWASHBUCKLER, "Kurzak", 1, 2), (kits.ASSASSIN, "Kurzak", 1, 0), (kits.SHINOBI, "Kurzak", 1, 0),
                (kits.SHADOWBLADE, "Kurzak", 1, 1), (kits.SCOUT, "Kurzak", 1, 0),
                (kits.GHETTO, "Kurzak", 1, 0), (kits.GHETTO, "Arena Guard", 1, -3), (kits.GHETTO, "Templar", 1, -3),
                (kits.WAYFINDER, "Miner", game.DWARF, -2), (kits.WAYFINDER, "Miner", 1, 0),
                (kits.POISONER, "Kurzak", 1, -2), (kits.POISONER, "Donno", game.HALFLING, 0)):
            with self.subTest(kit=kits.name(kid), name=name):
                self.assertEqual(need(kids=(kid,), name=name, race=race), 12 + more)
        self.assertEqual(ft.chance(FakeGame(kids=(kits.SWASHBUCKLER,), wisdom=17), 0, 5).why,
                         "CHA 12, Kurzak's WIS 17 -3, Swashbuckler +2")


class WordsTests(unittest.TestCase):
    def test_one_box(self):
        """Every excuse with its answers in the talk box's 170 characters or so, for long names."""
        for said, believed in ft.EXCUSES:
            for answer in (believed, ft.NOT_BELIEVED, ft.SEEN_THROUGH):
                text = f"Caravan Master catches K'ratchek's hand in the dark! '{said}' {answer}".format(npc="Caravan Master")
                self.assertLessEqual(len(text), 180, text)
                self.assertTrue(re.fullmatch(r"[ -~]+", text) and "--" not in text)

    def test_talk(self):
        first = lambda excuses: excuses[0]
        out = ft.talk(FakeGame(), 0, 5, lambda: 12, first)
        self.assertTrue(out.out)
        self.assertEqual(out.words, "'A beetle was crawling into your purse!' Kurzak looks for more beetles, and keeps a close hand on the purse.")
        self.assertFalse(ft.talk(FakeGame(), 0, 5, lambda: 13, first).out)
        wise = ft.talk(FakeGame(wisdom=21), 0, 5, lambda: 1, first)
        self.assertEqual((wise.out, wise.log), (False, "Cilla can't fast-talk Kurzak (Kurzak's WIS is 21: too clever to be fooled)"))
        self.assertEqual(ft.talk(FakeGame(name="Mastyrial"), 0, 5, lambda: 1, first).words, "")


if __name__ == "__main__":
    unittest.main()
