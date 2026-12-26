"""Defilers' scrolls (defilerscrolls.py): a defiler in a fight carries a preserver scroll at CHANCE in
100, rolled once a fight; the scroll is the game's own kind, of its first scroll object."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import defilerscrolls as ds, game, kalzith


def creature(name: bytes, hp: int = 20, status: int = 1, obj: int = 0) -> bytes:
    rec = bytearray(game.CREATURE_SIZE)
    struct.pack_into("<h", rec, 0, hp)
    struct.pack_into("<h", rec, ds.CREATURE_OBJECT, -obj)
    rec[game.CREATURE_STATUS] = status
    rec[game.CREATURE_NAME:game.CREATURE_NAME + len(name) + 1] = name + b"\0"
    return bytes(rec)


class FakeGuest:
    """Memory for the writes a scroll's giving makes (undone_on_error puts them back on a refusal)."""

    def __init__(self):
        self.mem = bytearray(256)

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data


class FakeGame:
    """Creatures after the party: 4 a Defiler, 5 a Slig, 6 Kalzith, 7 a dead Dark Spider, 8 a Dark
    Spider, 9 one of Scar's henchmen; their sheets' classes (18 the defilers': the henchman's
    sheet a defiler's left to it)."""

    def __init__(self):
        self.fighting = True
        self.area = 0x2F
        recs = [creature(b"Party")] * game.PARTY_SIZE + [
            creature(b"Defiler", obj=296), creature(b"Slig", obj=269), creature(b"Kalzith", obj=kalzith.OBJECT),
            creature(b"Dark Spider", hp=0, status=5, obj=53), creature(b"Dark Spider", obj=53),
            creature(b"Henchman", obj=229)]
        self.table = b"".join(recs)
        self.classes = {4: 18, 5: 0, 6: 18, 7: 18, 8: 18, 9: 18}
        self.guest = FakeGuest()
        self.away = set()  # (creatures not on the map)

    def in_combat(self):
        return self.fighting

    def combatants(self):
        return {index: index for index in range(len(self.table) // game.CREATURE_SIZE) if index not in self.away}

    def region(self):
        return self.area

    def creatures(self, count):
        return self.table[:count * game.CREATURE_SIZE]

    def sheet(self, index):
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_CLASSES] = self.classes.get(index, 9)
        return bytes(sheet)

    def creature(self, index):
        return self.table[index * game.CREATURE_SIZE:(index + 1) * game.CREATURE_SIZE]

    def spell_level(self, spell):
        return {9: 1, 36: 3}.get(spell, 2) if spell < 69 else (1 if spell in (196, 197, 198) else 0)

    def spell_name(self, spell):
        return {9: "Shield", 36: "Hold Person"}.get(spell, f"spell {spell}")


class Watch(ds.DefilerScrolls):
    carrying = ()

    def _carries_one(self, gd, index):
        return index in self.carrying


class DefilerScrollTests(unittest.TestCase):
    def setUp(self):
        self.gd = FakeGame()
        self.given = []
        patch = mock.patch.object(ds.npcitems, "add_to", lambda gd, index, rec, slot=None: self.given.append((index, rec)) or True)
        patch.start()
        self.addCleanup(patch.stop)

    def test_scroll_item(self):
        """The game's scroll kind: its first scroll object (1400, which teaches), the spell one past
        its number, 3000 a level."""
        rec = ds.scroll(36, 3)
        self.assertEqual(struct.unpack_from("<h", rec, kalzith.ITEM_OBJECT)[0], -1400)
        self.assertEqual(struct.unpack_from("<H", rec, kalzith.ITEM_SPELL)[0], 37)
        self.assertEqual(struct.unpack_from("<H", rec, kalzith.ITEM_VALUE)[0], 9000)
        self.assertTrue(ds.is_ours(rec))
        self.assertFalse(ds.is_ours(kalzith.scroll(9, 3000, 0)))  # (Kalzith's own)

    def test_spells(self):
        """The game's 69 wizard spells, and the new ones the game has set up while their rule is on."""
        levels = self.gd.spell_level
        self.assertEqual(ds.spells(levels, False), list(range(69)))
        self.assertEqual(ds.spells(levels, True), list(range(69)) + [196, 197, 198])

    def test_roll_once_a_fight(self):
        """In a fight: the Defiler and the living Dark Spider rolled for, once; not the Slig, nor
        Kalzith, nor the dead one, nor the henchman with a defiler's sheet; a roll of 5 or less
        gives a scroll."""
        rolls = iter([5, 6])
        w = Watch()
        lines = w.watch(self.gd, False, roll=lambda: next(rolls), choose=lambda pool: 36)
        self.assertEqual(lines, [])  # (no spoiler in the log)
        self.assertEqual(w.given, [("Defiler", "Hold Person")])
        self.assertEqual([index for index, _ in self.given], [4])
        self.assertEqual(struct.unpack_from("<H", self.given[0][1], kalzith.ITEM_SPELL)[0], 37)
        w.watch(self.gd, False, roll=lambda: 1, choose=lambda pool: 9)  # (rolled: not again)
        self.assertEqual(w.given, [("Defiler", "Hold Person")])

    def test_a_refused_write_is_put_back_and_given_later(self):
        """#1136: the scroll's write refused part way: what was written before it put back (the free
        record not taken for nothing), and the same spell given on the next pass with no new roll;
        a fight's end forgets it."""
        from dsloader.guestmem import WriteRefused
        refuse = [True]

        def add_to(gd, index, rec, slot=None):
            gd.guest.write(0, b"\x3d\x00")  # (FREE_ITEMS moved on: 61)
            if refuse[0]:
                raise WriteRefused("refused")
            self.given.append((index, rec))
            return True
        rolls = []
        w = Watch()
        with mock.patch.object(ds.npcitems, "add_to", add_to):
            with self.assertRaises(WriteRefused):
                w.watch(self.gd, False, roll=lambda: rolls.append(1) or 1, choose=lambda pool: 36)
            self.assertEqual(bytes(self.gd.guest.mem[:2]), bytes(2))
            self.assertEqual(w.given, [])
            refuse[0] = False
            w.watch(self.gd, False, roll=lambda: rolls.append(1) or 1, choose=lambda pool: 9)
        self.assertEqual(w.given[0], ("Defiler", "Hold Person"))  # (the spell won first)
        self.assertEqual(len([g for g in w.given if g[0] == "Defiler"]), 1)
        self.assertEqual(len(rolls), 2)  # (Defiler once, then the Dark Spider: no second roll for it)
        self.assertEqual(w.pending, {})

    def test_one_who_left_the_map_gets_nothing(self):
        """#1550: gone before the roll, while the game is held for it, or before a refused scroll is given again."""
        w = Watch()
        self.gd.away = {4}
        w.watch(self.gd, False, roll=lambda: 1, choose=lambda pool: 9)
        self.assertEqual([index for index, _ in self.given], [8])
        self.given.clear()
        self.gd.away = set()
        with mock.patch.object(ds.itemgate, "hold", lambda gd: gd.away.update((4, 8))):
            Watch().watch(self.gd, False, roll=self.fail, choose=self.fail)
        w = Watch()
        w.pending = {(self.gd.area, 4, b"Defiler"): 9, (self.gd.area, 8, b"Dark Spider"): 9}
        w.rolled = set(w.pending)
        w.watch(self.gd, False, roll=self.fail, choose=self.fail)
        self.assertEqual((self.given, w.pending), ([], {}))

    def test_defilers_by_object(self):
        """Only the game's defiler objects: every roll a scroll, the henchman still none."""
        w = Watch()
        w.watch(self.gd, False, roll=lambda: 1, choose=lambda pool: 9)
        self.assertEqual([index for index, _ in self.given], [4, 8])

    def test_again_in_the_next_fight(self):
        """A fight over and another begun (the arena's next, its Defiler in the same place under the
        same name): rolled for again; one carrying a scroll already gets no second."""
        w = Watch()
        w.watch(self.gd, False, roll=lambda: 50)  # (no scroll)
        self.gd.fighting = False
        w.watch(self.gd, False)
        self.gd.fighting = True
        w.watch(self.gd, False, roll=lambda: 1, choose=lambda pool: 9)
        self.assertEqual(w.given, [("Defiler", "Shield"), ("Dark Spider", "Shield")])

    def test_not_out_of_a_fight(self):
        self.gd.fighting = False
        self.assertEqual(Watch().watch(self.gd, False, roll=lambda: 1), [])

    def test_again_after_a_load(self):
        """A game loaded: rolled again (a death played again)."""
        w = Watch()
        w.watch(self.gd, False, roll=lambda: 50)
        w.reset()
        w.watch(self.gd, False, roll=lambda: 1, choose=lambda pool: 9)
        self.assertEqual(w.given, [("Defiler", "Shield"), ("Dark Spider", "Shield")])

    def test_one_already(self):
        """One already carried (a save made mid-fight): no roll, no second."""
        w = Watch()
        w.carrying = (4,)
        w.watch(self.gd, False, roll=lambda: 1, choose=lambda pool: 9)
        self.assertEqual(w.given, [("Dark Spider", "Shield")])
        self.assertEqual([index for index, _ in self.given], [8])


if __name__ == "__main__":
    unittest.main()
