"""Moonlight, the high templar's sword (moonlight.py): +2 and one die by day, +4 and two at night, in both games'
records; the coin's light and no hiding in its wielder's hand."""
import os
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, itemgate, moonlight, nighttint, npcitems, ravager, ravlog, specialize, stealth, worldlights  # noqa: E402

DS, TYPES, ITEMS = 0x5000, 0x60000, 0x70000
TYPE_ROWS = 200


class Guest:
    def __init__(self):
        self.ram, self.writes = bytearray(0x80000), 0

    def read(self, at, size):
        return bytes(self.ram[at:at + size])

    def write(self, at, data):
        self.writes += 1
        self.ram[at:at + len(data)] = data


class Gd:
    """A game of SEQUEL's records: ITEMS [(type, plus, slot)] in its item table, all of them creature 0's. The
    sequel's memory through the Loader's own view of it (its 15-byte types read in Shattered Lands' layout, and
    nothing written but where the pass says it writes)."""
    ds = DS

    def __init__(self, items, sequel=False):
        self.raw, self.sequel, self.count, self.held = Guest(), sequel, len(items), 0
        for pointer, at in ((game.ITEM_TYPES_PTR, TYPES), (ravlog.ADDRESSES["ITEM_TYPES_PTR"], TYPES),
                            (game.ITEMS_PTR, ITEMS)):
            struct.pack_into("<HH", self.raw.ram, DS * 16 + pointer, 0, at >> 4)
        self.dice_at = TYPES + (moonlight.type_number(True) * 15 + 9 if sequel
                                else moonlight.type_number(False) * 20 + 13)
        self.raw.ram[self.dice_at] = 1
        for i, (kind, plus, slot) in enumerate(items):
            at = ITEMS + i * game.ITEM_SIZE
            struct.pack_into("<H", self.raw.ram, at + game.ITEM_TYPE, kind)
            self.raw.ram[at + game.ITEM_PLUS], self.raw.ram[at + game.ITEM_SLOT] = plus, slot
        self.guest = self.raw
        if sequel:
            self.guest = ravlog.ReadOnlyGuest(self.raw)
            self.guest.ds = DS
            self.guest.allow(moonlight.Hours(True).ranges(self))

    item_type_record = game.GameData.item_type_record

    def item(self, i):
        return self.guest.read(ITEMS + i * game.ITEM_SIZE, game.ITEM_SIZE)

    def _worn(self, creature):
        return [(i, self.item(i), None) for i in range(self.count)]

    def pluses(self):
        return [self.item(i)[game.ITEM_PLUS] for i in range(self.count)]


class HoursTests(unittest.TestCase):
    def update(self, gd, night):
        with patch.object(stealth, "night", lambda _: night), patch.object(itemgate, "hold", lambda g: setattr(
                g, "held", g.held + 1)):
            moonlight.Hours(gd.sequel).update(gd)

    def test_the_hours_plus_and_dice(self):
        """Every one in the game has the hour's plus and its type the hour's dice; another item is left alone, and
        nothing is written, nor the game held, while the hour stays."""
        for sequel in (False, True):
            kind = moonlight.type_number(sequel)
            gd = Gd([(kind, 2, 1), (41, 2, 1), (kind, 2, 255)], sequel)
            for night, plus, dice in ((True, 4, 2), (False, 2, 1), (True, 4, 2)):
                with self.subTest(sequel=sequel, night=night):
                    self.update(gd, night)
                    self.assertEqual((gd.pluses(), gd.raw.ram[gd.dice_at]), ([plus, 2, plus], dice))
                    writes, held = gd.raw.writes, gd.held
                    self.update(gd, night)
                    self.assertEqual((gd.raw.writes, gd.held), (writes, held))

    def test_another_tables_byte(self):
        """A type table not loaded yet (or another program's bytes there) is left as it is."""
        gd = Gd([])
        gd.raw.ram[gd.dice_at] = 77
        self.update(gd, True)
        self.assertEqual(gd.raw.ram[gd.dice_at], 77)

    def test_the_passes_may_write_what_it_writes(self):
        gd = Gd([(moonlight.type_number(True), 2, 1)], sequel=True)
        (dice, one), (items, size) = moonlight.Hours(True).ranges(gd)
        self.assertEqual((dice, one, items), (gd.dice_at, 1, ITEMS))
        self.assertGreaterEqual(size, game.ITEM_SIZE)


class LightTests(unittest.TestCase):
    def test_the_coins_light_in_the_hand(self):
        """It sheds the Eternal Light Coin's light wielded, in either hand, and none packed; it spoils hiding."""
        for sequel, offset in ((False, 0), (True, 20000)):
            for slot in (*game.WEAPON_HANDS, 255):
                gd, lit = Gd([(moonlight.type_number(sequel), 2, slot)], sequel), slot in game.WEAPON_HANDS
                with self.subTest(sequel=sequel, slot=slot), patch.object(stealth, "LIGHT_OFFSET", offset):
                    self.assertEqual(nighttint.continual(gd, 0, offset), worldlights.CONTINUAL if lit else 0)
                    self.assertEqual(stealth.carried_light(gd, 0), "Moonlight" if lit else None)


class TypeTests(unittest.TestCase):
    def test_a_long_sword(self):
        """An obsidian long sword's record in both games, and a long sword to the classes and specialists."""
        kind = specialize.KINDS.index("long sword")
        self.assertEqual(specialize.KIND_OF_TYPE[game.MOONLIGHT_TYPE], kind)
        self.assertEqual(ravager.rav_kinds()[ravager.MOONLIGHT_OWN], kind)
        record = npcitems.TYPES[game.MOONLIGHT_TYPE - game.GAME_TYPES]
        self.assertEqual(record[moonlight.TYPE_DICE:moonlight.TYPE_DICE + 1], bytes([moonlight.DAY[1]]))
        self.assertEqual(ravager.wotr_type(record)[moonlight.TYPE_DICE - 4], moonlight.DAY[1])


if __name__ == "__main__":
    unittest.main()
