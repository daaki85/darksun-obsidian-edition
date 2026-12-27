"""Item prices set right (itemprices.py): the games' scale, both games alike, and what must keep its price."""

import struct
import unittest

from dsloader import game, icons, itemprices, ravgear, stealth, weaponchoice, worldgear


def record(kind, value, plus=0, name=0, picture=-1000):
    rec = bytearray(game.ITEM_SIZE)
    struct.pack_into("<h", rec, 0, picture)
    struct.pack_into("<H", rec, itemprices.VALUE, value)
    struct.pack_into("<H", rec, game.ITEM_TYPE, kind)
    struct.pack_into("<H", rec, game.ITEM_NAME, name)
    rec[game.ITEM_PLUS] = plus
    return bytes(rec)


class ItemPrices(unittest.TestCase):
    def test_given_items_are_at_their_price(self):
        """What the mod gives, new characters' weapons among them, is at its price now."""
        for weapon in (*weaponchoice.PLAIN, *(w for others in weaponchoice.OTHERS.values() for w in others),
                       worldgear.TWOHAND_SWORD, worldgear.DARTS, worldgear.METAL_TWOHAND_SWORD):
            self.assertIsNone(itemprices.sl_price(worldgear.weapon(weapon)), weapon)
        for key, gear in ravgear.PLAIN.items():
            self.assertNotIn(gear.value, itemprices.SEQUEL_PRICES.get((gear.type, 0), {}), key)

    def test_a_price_settles_at_once(self):
        """No price now is a price of before: an item is mended once."""
        for table in (itemprices.SL_PRICES, itemprices.SEQUEL_PRICES):
            for prices in table.values():
                self.assertFalse(set(prices) & set(prices.values()), prices)

    def test_both_games_agree(self):
        """A plain weapon of the mod's is the same price in both games."""
        for (kind, plus), prices in itemprices.SL_PRICES.items():
            if kind >= game.GAME_TYPES:
                self.assertEqual(itemprices.SEQUEL_PRICES[ravgear._mod(kind), plus], prices)

    def test_magic_kept(self):
        """An item with a plus, or at another price, keeps its price."""
        self.assertEqual(itemprices.sl_price(record(19, 7)), 30)
        self.assertIsNone(itemprices.sl_price(record(19, 7, plus=1)))
        self.assertIsNone(itemprices.sl_price(record(19, 20000)))

    def test_old_pick_kept(self):
        """A pick of before 2.21.7 on the broken weapon's object keeps the price Kurzak's script knows it by."""
        from dsloader import kurzakweapons
        self.assertEqual(itemprices.sl_price(record(icons.PICK_TYPE, 8, picture=-icons.STONE_PICK)), 35)
        self.assertIsNone(itemprices.sl_price(record(icons.PICK_TYPE, kurzakweapons.PICK_VALUE, picture=-icons.BROKEN_WEAPON)))

    def test_koeatls_cloak(self):
        """Koeatl's Cloak, made 24 as a plain cloak up to 3.0.0, is 100 again; a plain cloak isn't it."""
        cloak = record(itemprices.PLAIN_CLOAK, stealth.GEAR_VALUE, name=itemprices.KOEATLS_CLOAK)
        self.assertEqual(itemprices.sl_price(cloak), 100)
        self.assertIsNone(itemprices.sl_price(itemprices.repriced(cloak, 100)))
        self.assertIsNone(itemprices.sl_price(record(itemprices.PLAIN_CLOAK, stealth.GEAR_VALUE, name=0x15)))


if __name__ == "__main__":
    unittest.main()
