"""Magical items sold kept to buy back (buyback.py): what DSCLOG queued (SELL_KEEP) put in the
merchant's pack, and the thing that held it (the pointer's, 523) emptied as the game leaves it."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import buyback, game, ring
from test_dicelog import CREATURES, DS, ITEMS, LOAD_SEG
from test_now import ThiefTests

THINGS = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
SOLD, BAG, MERCHANT, HDR = 523, 451, 77, 0x80000  # (523: the pointer's, past the 520)


class BuybackTests(unittest.TestCase):
    def setUp(self):
        """The item sold (40, a ring +1) alone in the pointer's thing; the merchant, combatant 77, creature 5,
        carrying item 41 in its list (thing 451); one sale queued in a header at HDR."""
        thief = ThiefTests()
        thief.setUp()
        self.gd, m = thief.log.game, thief.log.guest.mem
        self.m = m
        struct.pack_into("<Bh", m, THINGS + SOLD * 3, game.THING_ITEM, 40)
        struct.pack_into("<Bh", m, THINGS + BAG * 3, game.THING_ITEM, 41)
        struct.pack_into("<Bh", m, THINGS + MERCHANT * 3, 2, 5)
        struct.pack_into("<hhh", m, CREATURES + 5 * game.CREATURE_SIZE + 8, BAG, game.NO_ITEM, game.NO_ITEM)
        for item in (40, 41):
            at = ITEMS + item * game.ITEM_SIZE
            m[at:at + game.ITEM_SIZE] = bytes(game.ITEM_SIZE)
            struct.pack_into("<h", m, at + game.ITEM_NEXT, game.NO_ITEM)
            m[at + game.ITEM_SLOT] = 0x20
        m[ITEMS + 40 * game.ITEM_SIZE + game.ITEM_PLUS] = 1
        struct.pack_into("<H", m, DS * 16 + ring.FREE_THINGS, 500)
        struct.pack_into("<H", m, DS * 16 + ring.THINGS_USED, 10)
        self.gd.item_name = lambda n: "Ring +1"
        self.gd.creature_name = lambda c: "Kel"
        struct.pack_into("<HHH", m, HDR + buyback.SOLD_SEQ, 0, 0, 0)
        struct.pack_into("<4H", m, HDR + buyback.SOLD_ITEMS, *[buyback.DONE] * 4)

    def sell(self, seq, thing=SOLD, merchant=MERCHANT, item=40):
        """DSCLOG's SELL_KEEP: the sale SEQ - 1 queued (its thing, merchant and item), SOLD_SEQ SEQ."""
        slot = (seq - 1) % buyback.SOLD_SLOTS
        struct.pack_into("<HH", self.m, HDR + buyback.SOLD_Q + slot * 4, thing, merchant)
        struct.pack_into("<H", self.m, HDR + buyback.SOLD_ITEMS + slot * 2, item)
        struct.pack_into("<H", self.m, HDR + buyback.SOLD_SEQ, seq)

    def test_busy_before_anything_moved(self):
        """The game busy with its lists as a sale is kept (ItemsBusy): nothing moved yet, the
        pointer's thing still holding the item, and the sale kept in a later pass. (Its emptying
        came first and the gate opened only after, which left the item in no list.)"""
        from unittest import mock
        from dsloader import itemgate
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.sell(1, SOLD, MERCHANT)
        before = bytes(self.m[THINGS + SOLD * 3:THINGS + SOLD * 3 + 3])
        with mock.patch.object(itemgate, "hold", side_effect=itemgate.ItemsBusy("busy")):
            with self.assertRaises(itemgate.ItemsBusy):
                b.watch(self.gd, HDR)
        self.assertEqual(bytes(self.m[THINGS + SOLD * 3:THINGS + SOLD * 3 + 3]), before)
        self.assertEqual(self.chain(BAG), [41])
        b.watch(self.gd, HDR)  # (a later pass)
        self.assertEqual(self.chain(BAG), [41, 40])

    def test_a_refused_write_puts_the_sale_back(self):
        """#1135: the write linking the item into the merchant's list refused: the pointer's thing still
        holds the item, the sale stays queued, and the next pass moves it once."""
        from dsloader.guestmem import WriteRefused
        guest = self.gd.guest
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.sell(1, SOLD, MERCHANT)
        before = bytes(self.m)
        write, link = guest.write, ITEMS + 41 * game.ITEM_SIZE + game.ITEM_NEXT

        def refusing(addr, data):
            if addr == link:
                raise WriteRefused("refused")
            write(addr, data)
        guest.write = refusing
        try:
            with self.assertRaises(WriteRefused):
                b.watch(self.gd, HDR)
        finally:
            guest.write = write
        self.assertEqual(bytes(self.m), before)
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [41, 40])
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + buyback.SOLD_ITEMS)[0], buyback.DONE)
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [41, 40])

    def test_gate_covers_the_pointers_thing(self):
        """A write to the pointer's thing (523, past the 520 objects) is one to the item lists."""
        from dsloader import itemgate
        gate = itemgate.ItemGate(self.gd)
        self.assertTrue(gate.covers(THINGS + SOLD * 3, 3))
        self.assertFalse(gate.covers(THINGS + (ring.THING_COUNT + itemgate.THINGS_PAST) * 3, 3))

    def chain(self, thing):
        return [index for index, _ in ring.Items(self.gd).chain(thing)]

    def test_kept(self):
        """Into the merchant's list, last (an open shop knows its goods by their place there), in a backpack cell;
        the pointer's thing zeroed, as the
        game leaves it with nothing held (not put on the free list), the free lists untouched."""
        b = buyback.Buyback()
        self.assertEqual(b.watch(self.gd, HDR), [])  # (the first look: nothing queued)
        self.sell(1, SOLD, MERCHANT)
        self.assertEqual(b.watch(self.gd, HDR), [])  # (nothing in the log)
        self.assertEqual(b.kept, ["Ring +1"])
        self.assertEqual(self.chain(BAG), [41, 40])
        self.assertEqual(bytes(self.m[THINGS + SOLD * 3:THINGS + SOLD * 3 + 3]), bytes(3))  # (as with nothing held)
        self.assertEqual(struct.unpack_from("<H", self.m, DS * 16 + ring.FREE_THINGS)[0], 500)
        self.assertEqual(struct.unpack_from("<H", self.m, DS * 16 + ring.THINGS_USED)[0], 10)
        self.assertEqual(b.watch(self.gd, HDR), [])  # (done once)

    def test_a_merchant_with_nothing_left(self):
        """The merchant's list there but empty: the item is all of it."""
        struct.pack_into("<h", self.m, THINGS + BAG * 3 + 1, game.NO_ITEM)
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.sell(1)
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [40])

    def test_regular_thing(self):
        """A thing of the 520 (should a shop sell from one): kept the same way, the thing emptied."""
        struct.pack_into("<Bh", self.m, THINGS + 330 * 3, game.THING_ITEM, 40)
        struct.pack_into("<Bh", self.m, THINGS + SOLD * 3, 0, 0)
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.sell(1, 330, MERCHANT)
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [41, 40])
        self.assertEqual(ring.Items(self.gd).thing(330), (game.THING_ITEM, game.NO_ITEM))

    def test_past_the_table(self):
        """A thing number past the table's few spare ones: left alone."""
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.sell(1, buyback.LAST_THING, MERCHANT)
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [41])

    def test_no_merchant(self):
        """Sold to no creature: gone, as the game has it (the record freed, the thing emptied)."""
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.sell(1, SOLD, 499)
        self.assertEqual(b.watch(self.gd, HDR), [])
        self.assertEqual(self.chain(BAG), [41])
        self.assertEqual(struct.unpack_from("<H", self.m, DS * 16 + ring.FREE_ITEMS)[0], 40)
        self.assertEqual(bytes(self.m[THINGS + SOLD * 3:THINGS + SOLD * 3 + 3]), bytes(3))

    def test_another_item_on_the_pointer(self):
        """The pointer's thing holding another item by the time the Loader looks (picked up after the
        sale): left where it is, not given to the merchant; the sale seen to all the same."""
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.sell(1, item=39)
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [41])
        self.assertEqual(struct.unpack_from("<Bh", self.m, THINGS + SOLD * 3), (game.THING_ITEM, 40))
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + buyback.SOLD_ITEMS)[0], buyback.DONE)

    def test_left_by_another_loader(self):
        """A sale queued and not seen to when this Loader first looks (another went away, or the
        window opened again): seen to now, not dropped."""
        self.sell(1)
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [41, 40])
        self.assertEqual(b.kept, ["Ring +1"])

    def test_more_than_the_queue_holds(self):
        """More sales than SOLD_SLOTS since the last look: those the queue still holds are seen to
        (the oldest first), not the whole queue dropped."""
        b = buyback.Buyback()
        b.watch(self.gd, HDR)
        for seq in range(1, 6):  # (five sales; the first's entry written over by the fifth's, 40)
            self.sell(seq, item=40 if seq == 5 else 0x123)
        b.watch(self.gd, HDR)
        self.assertEqual(self.chain(BAG), [41, 40])
        self.assertEqual(struct.unpack_from("<4H", self.m, HDR + buyback.SOLD_ITEMS), (buyback.DONE,) * 4)


class UnlinkTests(unittest.TestCase):
    setUp, chain = BuybackTests.setUp, BuybackTests.chain

    def test_free_list_moving_leaves_the_item(self):
        """ring.unlink: the game's free list of item records changing while an item is taken out
        (the game's own doing): the item put back in its list as it was, and not freed."""
        from unittest import mock
        at = ITEMS + 41 * game.ITEM_SIZE + game.ITEM_NEXT
        struct.pack_into("<h", self.m, at, 40)  # (the bag: 41, then 40)
        struct.pack_into("<H", self.m, DS * 16 + ring.FREE_ITEMS, 90)
        heads = iter((90, 91))
        with mock.patch.object(ring.Items, "word", lambda it, offset: next(heads)):
            self.assertFalse(ring.unlink(self.gd, ring.Items(self.gd), 40, "test"))
        self.assertEqual(self.chain(BAG), [41, 40])
        self.assertEqual(struct.unpack_from("<h", self.m, ITEMS + 40 * game.ITEM_SIZE + game.ITEM_NEXT)[0],
                         game.NO_ITEM)
        self.assertEqual(struct.unpack_from("<H", self.m, DS * 16 + ring.FREE_ITEMS)[0], 90)
        self.assertTrue(ring.unlink(self.gd, ring.Items(self.gd), 40, "test"))  # (still: freed)
        self.assertEqual(self.chain(BAG), [41])
        self.assertEqual(struct.unpack_from("<H", self.m, DS * 16 + ring.FREE_ITEMS)[0], 40)


if __name__ == "__main__":
    unittest.main()
