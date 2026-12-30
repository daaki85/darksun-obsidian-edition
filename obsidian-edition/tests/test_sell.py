"""Selling a member's plain gear in one go (sell.py): what counts, what it fetches."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, game, pickpocket, ring, sell, sounds  # noqa: E402
from test_dicelog import CREATURES, ITEM_TYPES, ITEMS  # noqa: E402
from test_pickpocket import THINGS, PickTests  # noqa: E402

PACK = 460  # (Dag's backpack list's thing)


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(SellTests)


class SellTests(unittest.TestCase):
    def setUp(self):
        """Dag (member 0) with a backpack of four: a plain long sword (value 50), a long sword +1, a
        bag (worn nowhere, no weapon: not gear) and plain arrows, a stack of 20 at 2 each."""
        pick = PickTests()
        pick.setUp()
        self.m, self.gd = pick.m, pick.log.game
        m = self.m
        struct.pack_into("<h", m, CREATURES + 0 * game.CREATURE_SIZE + pickpocket.PACK_LIST, PACK)
        struct.pack_into("<Bh", m, THINGS + PACK * 3, game.THING_ITEM, 90)
        m[ITEM_TYPES + 45 * game.ITEM_TYPE_SIZE] = 1  # (long sword: melee)
        m[ITEM_TYPES + 70 * game.ITEM_TYPE_SIZE + sell.WORN_AT] = sell.AMMUNITION  # (arrows: ammunition ...
        m[ITEM_TYPES + 70 * game.ITEM_TYPE_SIZE + 0x0F] = sell.STACKS  # ... in a stack)
        m[ITEM_TYPES + 71 * game.ITEM_TYPE_SIZE] = 1  # (a plain club, stacked: priced times its count)
        m[ITEM_TYPES + 71 * game.ITEM_TYPE_SIZE + 0x0F] = sell.STACKS
        for item, nxt, typ, value, plus, slot, count in ((90, 91, 45, 50, 0, 14, 0), (91, 92, 45, 900, 1, 15, 0),
                                                        (92, 93, 66, 5, 0, 16, 0), (93, game.NO_ITEM, 70, 2, 0, 17, 20)):
            rec = bytearray(game.ITEM_SIZE)
            struct.pack_into("<H", rec, sell.COUNT, count)
            struct.pack_into("<h", rec, game.ITEM_NEXT, nxt)
            struct.pack_into("<H", rec, sell.VALUE, value)
            struct.pack_into("<H", rec, game.ITEM_TYPE, typ)
            struct.pack_into("<H", rec, game.ITEM_NAME, 21 if typ == 45 else 20)
            rec[game.ITEM_PLUS], rec[game.ITEM_SLOT] = plus, slot
            m[ITEMS + item * game.ITEM_SIZE:ITEMS + (item + 1) * game.ITEM_SIZE] = rec
        self.money = self.gd.money()
        self.log = pick.log

    def pack(self):
        return [i for i, _ in ring.Items(self.gd).chain(PACK, inside=False)]

    def test_quest_objects_by_game(self):
        from unittest.mock import patch
        from dsloader import ravlog

        def offered(number):
            struct.pack_into("<h", self.m, ITEMS + 90 * game.ITEM_SIZE, -number)
            return bool(sell.goods(self.gd, 0))

        for number in (1093, 1094, 1381, 1382, 1510, 1605, 30035, 30039, 30050, 30101, 30102, 30107, 30108, 30109):
            self.assertFalse(offered(number), number)
        for number in (628, 1107, 1508, *range(1012, 1032), *range(1184, 1191)):
            self.assertTrue(offered(number), number)
        with patch.multiple(sell, **ravlog.rav_items()[sell]):
            for number in (608, 628, 841, 30050):
                self.assertFalse(offered(number), number)
            self.assertTrue(offered(1093))
            self.assertEqual(sell.sell(self.gd, 0)[1], 30)

    def test_special_things_kept(self):
        """The Chitinward has no plus and no power, and S sold it (Daaki, 2026-12-30): a thing with a name of its own is
        kept, in both games, and so are the lights magic keeps lit and the Fine Bow."""
        from unittest.mock import patch
        from dsloader import lightart, ravitems, ravlog, shines, worldgear

        def offered(number):
            struct.pack_into("<h", self.m, ITEMS + 90 * game.ITEM_SIZE, -number)
            return bool(sell.goods(self.gd, 0))

        chitinward = tuple(worldgear.CHITINWARD_PICTURES)
        lights = lightart.COIN, lightart.LIGHT_LANTERN, lightart.DARK_LANTERN
        for number in (*chitinward, *lights, 1600, 1602, 1604, 1606, *shines.STORY):
            self.assertFalse(offered(number), number)
        self.assertTrue(offered(lightart.LANTERN))
        with patch.object(type(self.gd), "item_name", lambda gd, n: "Fine Bow"):
            self.assertFalse(offered(1017))
        self.assertTrue(offered(1017))
        with patch.multiple(sell, **ravlog.rav_items()[sell]):
            for number in (*map(ravitems.own_object, (*chitinward, *lights, 1600)), *shines.SEQUEL_STORY):
                self.assertFalse(offered(number), number)
            self.assertTrue(offered(1604))  # (another thing there)
            self.assertTrue(offered(ravitems.own_object(lightart.LANTERN)))

    def test_empty_offer_names_plain_gear(self):
        self.assertEqual(sell.NOTHING_TEXT, "NO PLAIN GEAR TO SELL")
        self.assertLess(len(sell.NOTHING_TEXT), sell.SB_TEXT_LEN)

    def test_sells_the_plain_gear(self):
        """The plain sword sold, at 60% of its 50 (Shops as in AD&D); the sword +1, the bag and the
        arrows (ammunition: never) kept."""
        lines, paid = sell.sell(self.gd, 0)
        self.assertEqual(paid, 30)
        self.assertEqual(self.pack(), [91, 92, 93])
        self.assertEqual(self.gd.money(), self.money + 30)
        self.assertTrue(lines[0].startswith("Dag sells 1 things for 30 ceramic pieces"))

    def test_a_stack_times_its_count(self):
        """A stack: 60% of one (2: 1, never below 1) times its count, 20."""
        struct.pack_into("<H", self.m, ITEMS + 93 * game.ITEM_SIZE + game.ITEM_TYPE, 71)
        _, paid = sell.sell(self.gd, 0)
        self.assertEqual(paid, 30 + 1 * 20)

    def test_nothing_to_sell(self):
        self.m[ITEMS + 90 * game.ITEM_SIZE + game.ITEM_PLUS] = 1
        lines, paid = sell.sell(self.gd, 0)
        self.assertEqual((paid, lines), (0, ["Dag has no plain gear in the backpack to sell."]))
        self.assertEqual(self.pack(), [90, 91, 92, 93])

    def test_metal_kept(self):
        m = self.m
        m[ITEM_TYPES + 45 * game.ITEM_TYPE_SIZE + 0x08] = 4  # (the long sword's material: metal)
        lines, paid = sell.sell(self.gd, 0)
        self.assertEqual(paid, 0)
        self.assertIn(90, self.pack())

    def test_a_failed_money_write_takes_nothing(self):
        """The purse can't be written: the plain sword stays in the backpack (nothing gone unpaid)."""
        from unittest import mock
        with mock.patch.object(type(self.gd), "add_money", side_effect=OSError("write failed")):
            with self.assertRaises(OSError):
                sell.sell(self.gd, 0)
        self.assertEqual(self.pack(), [90, 91, 92, 93])
        self.assertEqual(self.gd.money(), self.money)

    def test_a_failed_unlink_is_not_paid(self):
        """The item can't be taken out of its list: no money for it."""
        from unittest import mock
        with mock.patch.object(ring, "unlink", return_value=False):
            lines, paid = sell.sell(self.gd, 0)
        self.assertEqual(paid, 0)
        self.assertEqual(self.gd.money(), self.money)

    def test_a_body_slot_kept(self):
        """An item whose slot is one of the body's (3, the weapon hand), even in the backpack's list,
        isn't sold (plain_gear's slot test)."""
        self.m[ITEMS + 90 * game.ITEM_SIZE + game.ITEM_SLOT] = 3
        sell.sell(self.gd, 0)
        self.assertIn(90, self.pack())

    def test_worn_and_held_lists_untouched(self):
        """What is worn (+08h) or held (+0Ah) is in lists of its own, which S never reads: a plain
        sword in each stays, whatever is sold from the backpack."""
        m = self.m
        for offset, thing, item, slot in ((0x08, 461, 94, 10), (0x0A, 462, 95, 3)):
            struct.pack_into("<h", m, CREATURES + 0 * game.CREATURE_SIZE + offset, thing)
            struct.pack_into("<Bh", m, THINGS + thing * 3, game.THING_ITEM, item)
            m[ITEMS + item * game.ITEM_SIZE:ITEMS + (item + 1) * game.ITEM_SIZE] = \
                m[ITEMS + 90 * game.ITEM_SIZE:ITEMS + 91 * game.ITEM_SIZE]
            struct.pack_into("<h", m, ITEMS + item * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)
            m[ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = slot
        _, paid = sell.sell(self.gd, 0)
        self.assertEqual(paid, 30)  # (the backpack's plain sword alone, at 60%)
        for thing, item in ((461, 94), (462, 95)):
            self.assertEqual([i for i, _ in ring.Items(self.gd).chain(thing, inside=False)], [item])

    def test_the_offer(self):
        """S's offer (SELL_BOX's words): the plain gear's total, as sell() would pay; nothing, with none."""
        self.assertEqual(sell.offer(self.gd, 0), (sell.OFFER, "I'll give you 30$"))
        self.assertEqual(self.pack(), [90, 91, 92, 93])  # (an offer moves nothing)
        self.m[ITEMS + 90 * game.ITEM_SIZE + game.ITEM_PLUS] = 1
        self.assertEqual(sell.offer(self.gd, 0), (sell.NOTHING, sell.NOTHING_TEXT))
        self.assertEqual(sell.offer(self.gd, 7), (sell.NOTHING, sell.NOTHING_TEXT))  # (no such member)

    def test_write_offer(self):
        """The words NUL-ended and cut to the box's 24 bytes, then the kind, then SB_OFFER, the word the
        helper waits on, last."""
        box, order = 0x9100, []
        real = self.gd.guest.write
        self.gd.guest.write = lambda at, data: (order.append(at - box), real(at, data))
        sell.write_offer(self.gd, box, 5, sell.OFFER, "x" * 60)
        self.assertEqual(order, [sell.SB_TEXT, sell.SB_KIND, sell.SB_OFFER])
        self.assertEqual(bytes(self.m[box + sell.SB_TEXT:box + sell.SB_TEXT + sell.SB_TEXT_LEN]), b"x" * (sell.SB_TEXT_LEN - 1) + b"\0")
        self.assertEqual(struct.unpack_from("<HH", self.m, box), (5, sell.OFFER))

    def test_the_dice_logs_passes(self):
        """DiceLog._sell_pass: an S counted before the Loader came is not answered; a new one gets the
        offer in SELL_BOX; TAKE IT (SB_TAKE) sells once, with SB_DONE given; LEAVE IT (none) sells nothing."""
        log, hdr, box = self.log, 0x9000, 0x9100
        log.tsr_hdr, log._sell_box = hdr, lambda: box

        base = self.gd.ds * 16
        struct.pack_into("<H", self.m, base + 0x11B2, 1)
        struct.pack_into("<HHH", self.m, base + 0xA12D, 1, 0, 0x7000)
        struct.pack_into("<H", self.m, 0x70008, 13500)

        def s(seq, member=0):
            struct.pack_into("<HH", self.m, hdr + sell.TSR_SELL_SEQ, seq, member)
        s(1)
        self.assertEqual(log._sell_pass(), [])  # (first sight: S 1 is from before)
        self.assertEqual(struct.unpack_from("<H", self.m, box + sell.SB_OFFER)[0], 0)
        s(2)
        self.assertEqual(log._sell_pass(), [])
        self.assertEqual(struct.unpack_from("<HH", self.m, box), (2, sell.OFFER))
        self.assertEqual(log._sell_pass(), [])  # (LEAVE IT, or not yet: nothing sold)
        self.assertEqual(self.pack(), [90, 91, 92, 93])
        struct.pack_into("<H", self.m, box + sell.SB_TAKE, 2)  # (TAKE IT)
        order, real = [], log.guest.write
        log.guest.write = lambda at, data: (order.append(at), real(at, data))
        try:
            lines = log._sell_pass()
        finally:
            log.guest.write = real
        # (the purse's sound asked before SB_DONE: SELL_ASK plays it as it draws the shop again, still open)
        self.assertLess(order.index(hdr + dicelog.TSR_SOUND_REQ), order.index(box + sell.SB_DONE))
        self.assertEqual(struct.unpack_from("<H", self.m, hdr + dicelog.TSR_SOUND_REQ)[0], sounds.PICK_SOUND)
        self.assertTrue(lines[0].startswith("Dag sells 1 things for 30 ceramic pieces"))
        self.assertEqual((struct.unpack_from("<H", self.m, box + sell.SB_DONE)[0], self.gd.money()), (2, self.money + 30))
        self.assertEqual(log._sell_pass(), [])  # (once)
        s(3)
        self.assertEqual(log._sell_pass(), ["Dag has no plain gear in the backpack to sell."])
        self.assertEqual(struct.unpack_from("<HH", self.m, box), (3, sell.NOTHING))
        struct.pack_into("<H", self.m, box + sell.SB_TAKE, 3)
        self.assertEqual(log._sell_pass(), [])  # (no offer for S 3: nothing to take)


if __name__ == "__main__":
    unittest.main()
