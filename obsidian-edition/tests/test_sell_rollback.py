"""The shop must not keep an unpaid item after a partial unlink."""
import struct
import unittest
from unittest.mock import patch

from dsloader import dicelog, game, guestmem, pickpocket, ravlog, ring, sell
from test_dicelog import FakeGuest, far, CREATURES, ITEMS, ITEM_TYPES, LOAD_SEG


class SaleRollback(unittest.TestCase):
    def test_shattered_lands(self):
        self.sales(game.GameData)

    def test_wake(self):
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.sales(ravlog.RavGameData)

    def sales(self, layout):
        for failure in ("next", "free", None, "closed", "talk", "expired"):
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
        if failure in ("closed", "talk", "expired"):
            # An answer already in the mailbox when the Loader next runs.
            hdr, box = 0x9000, 0x9100
            flag, head = (0x11B2, 0xA12F) if layout is game.GameData else (0x143D, 0xA105)
            base = gd.ds * 16
            guest.write(base + flag, b"\x01\x00")
            guest.write(base + head - 2, struct.pack("<H", 1) + far(0x70000))
            guest.write(0x70008, struct.pack("<H", 13500))
            log = dicelog.DiceLog(guest)
            log.tsr_hdr, log.game, log._sell_box = hdr, gd, lambda: box
            log._sell_pass()
            guest.write(hdr + sell.TSR_SELL_SEQ, struct.pack("<H", 1))
            log._sell_pass()
            self.assertEqual(guest.read(box, 4), struct.pack("<HH", 1, sell.OFFER))
            guest.write(box + sell.SB_TAKE, struct.pack("<H", 1))
            if failure == "closed":
                guest.write(base + flag, b"\0")
            elif failure == "talk":
                guest.write(0x70008, struct.pack("<H", 3007))
            else:
                guest.write(hdr + sell.TSR_SHOP_AT, struct.pack("<H", 500))
            self.assertEqual(log._sell_pass(), [])
            guest.write(base + flag, b"\x01")
            guest.write(0x70008, struct.pack("<H", 13500))
            guest.write(hdr + sell.TSR_SHOP_AT, b"\0\0")
            self.assertEqual(log._sell_pass(), [])
            self.assertEqual(gd.money(), money)
            self.assertEqual([i for i, _ in ring.Items(gd).chain(460)], [90, 91])
            return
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
