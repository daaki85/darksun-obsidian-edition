"""The shop must not keep an unpaid item after a partial unlink."""
import struct
import unittest
from unittest.mock import patch

from dsloader import game, guestmem, pickpocket, ravlog, ring, sell
from test_dicelog import FakeGuest, far, CREATURES, ITEMS, ITEM_TYPES, LOAD_SEG


class SaleRollback(unittest.TestCase):
    def test_shattered_lands(self):
        self.sales(game.GameData)

    def test_wake(self):
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.sales(ravlog.RavGameData)

    def sales(self, layout):
        for failure in ("next", "free", None):
            with self.subTest(failure=failure):
                self.sale(layout, failure)

    def sale(self, layout, failure):
        guest = FakeGuest()
        gd = layout(guest, LOAD_SEG + game.DGROUP)
        for offset, address in ((game.CREATURES_PTR, CREATURES), (game.ITEMS_PTR, ITEMS),
                                (game.ITEM_TYPES_PTR, ITEM_TYPES)):
            guest.write(gd.ds * 16 + offset, far(address))
        gd.item_name = lambda n: "Sword"
        gd.item_label = lambda rec, typ: "Sword"
        guest.write(CREATURES + pickpocket.PACK_LIST, struct.pack("<H", 460))
        guest.write(ring.Items(gd).things + 460 * 3, struct.pack("<BH", game.THING_ITEM, 90))
        free = gd.ds * 16 + ring.FREE_ITEMS
        guest.write(free, struct.pack("<H", 60))
        guest.write(ITEM_TYPES + 45 * game.ITEM_TYPE_SIZE, b"\x01")
        sword = ITEMS + 90 * game.ITEM_SIZE
        guest.write(sword + game.ITEM_TYPE, struct.pack("<H", 45))
        guest.write(sword + game.ITEM_SLOT, bytes([min(pickpocket.BACKPACK)]))
        guest.write(sword + sell.VALUE, struct.pack("<H", 50))
        for i, nxt in ((90, 91), (91, game.NO_ITEM), (60, game.NO_ITEM)):
            guest.write(ITEMS + i * game.ITEM_SIZE + game.ITEM_NEXT, struct.pack("<H", nxt))
        self.assertEqual(sell.offer(gd, 0), (sell.OFFER, "I'll give you 30$"))
        money = gd.money()
        if failure:
            write = guest.write
            refused = sword + game.ITEM_NEXT if failure == "next" else free

            def refuse(at, data):
                if at == refused:
                    raise guestmem.WriteRefused("sale")
                write(at, data)

            with patch.object(guest, "write", refuse), self.assertRaises(guestmem.WriteRefused):
                sell.sell(gd, 0)
            self.assertEqual(gd.money(), money)
            self.assertEqual(ring.Items(gd).word(ring.FREE_ITEMS), 60)
            self.assertEqual([i for i, _ in ring.Items(gd).chain(460)], [90, 91])
        self.assertEqual(sell.sell(gd, 0)[1], 30)
        self.assertEqual(gd.money(), money + 30)
        self.assertEqual([i for i, _ in ring.Items(gd).chain(460)], [91])
        self.assertEqual(ring.Items(gd).word(ring.FREE_ITEMS), 90)
