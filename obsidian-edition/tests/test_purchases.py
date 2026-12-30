"""What the party buys told in the log (purchases.py), in both games' shops."""

import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import covered, dicelog, game, itemwatch, ravlog, sell
from test_itemwatch import NAMES, FakeGame, item

DS, LOAD, POINTER = 0x100, 0x10, 523  # (523: the thing whose item is the one on the pointer)


class Shop(FakeGame):
    """A shop's screen: the shop flag, the thing on the pointer and the member on show, where the running game keeps them."""
    ds, load_seg = DS, LOAD

    def __init__(self, items):
        super().__init__(items)
        self.guest, self.open, self.held, self.member, self.purse = self, True, None, 1, 500
        self.window = sell.SHOP_WINDOW
        self.labels = {}

    def money(self):
        return self.purse

    def read(self, at, size):
        words = {DS * 16 + sell.SHOP_FLAG: int(self.open), DS * 16 + covered.HELD: -1 if self.held is None else 0,
                 DS * 16 + covered.HELD_THING: POINTER,
                 (LOAD + sell.ON_SHOW[0]) * 16 + sell.ON_SHOW[1]: self.member}
        if at == (LOAD + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF + POINTER * 3:
            return struct.pack("<Bh", game.THING_ITEM, -1 if self.held is None else self.held)
        if at == DS * 16 + sell.WINDOWS - 2:
            return struct.pack("<HHH", 1, 0, 0x5000)
        if at == 0x50008:
            return struct.pack("<H", self.window)
        return struct.pack("<h", words.get(at, 0))[:size]

    def item_type_record(self, record):
        return bytes(game.ITEM_TYPE_SIZE)

    def item_label(self, record, kind):
        return self.labels[record]

    def sell(self, thing, price):
        """The shop's sale of THING: the money, then the thing on the pointer."""
        self.records[thing.index], self.labels[thing.record] = thing.record, thing.label
        self.purse, self.held = self.purse - price, thing.index

    def put_down(self, thing, member=None):
        self.held = None
        member = self.member if member is None else member
        self.items.append(thing._replace(member=member, owner=NAMES[member]))


class PurchaseTests(unittest.TestCase):
    def setUp(self):
        self.watch = itemwatch.ItemWatch(folder=tempfile.mkdtemp())
        self.sword = item(13, 0, "Bone Long Sword", slot=None, typ=9, value=100)
        self.game = Shop([item(12, 0, "Boots"), self.sword])
        self.axe = item(40, 0, "Bone Axe", slot=None, typ=10, value=20)
        self.guava = item(41, 0, "Guava", slot=None, typ=60, value=5)
        self.now = 0.0
        self.run_for(2)

    def run_for(self, seconds, talking=False):
        """The Loader's passes, five a second: the purchases, then the item watch."""
        out = []
        for _ in range(round(seconds * 5)):
            self.now = round(self.now + 0.2, 1)
            out += self.watch.bought(self.game, self.now)
            out += self.watch.check(self.game, self.now, talking=talking)
        return out

    def test_a_purchase(self):
        """One line with the price paid, and nothing more once it is put down, in a talk too."""
        self.game.sell(self.axe, 18)               # (its price is 20: the leader's CHA)
        self.assertEqual(self.run_for(6, talking=True), ["Nira buys Bone Axe for 18 ceramic pieces"])
        self.game.put_down(self.axe)
        self.assertEqual(self.run_for(6, talking=True), [])
        self.game.sell(self.guava, 1)
        self.game.member = 2
        self.assertEqual(self.run_for(1), ["Dinos buys Guava for 1 ceramic piece"])

    def test_the_money_seen_before_the_thing(self):
        self.game.sell(self.axe, 20)
        self.game.held = None
        self.assertEqual(self.run_for(0.4), [])
        self.game.held = self.axe.index
        self.assertEqual(self.run_for(1), ["Nira buys Bone Axe for 20 ceramic pieces"])

    def test_put_down_before_the_loader_looks(self):
        self.game.sell(self.axe, 20)
        self.game.put_down(self.axe)
        self.game.sell(self.guava, 5)
        self.assertEqual(self.run_for(4), ["Nira buys 2 things for 25 ceramic pieces: Bone Axe, Guava"])

    def test_a_party_that_carries_nothing(self):
        """Empty packs are known packs (Codex's review of #2002): what is put down unseen is still new in them."""
        for things in ([self.axe], [self.axe, self.guava]):
            with self.subTest(len(things)):
                self.watch, self.game = itemwatch.ItemWatch(folder=tempfile.mkdtemp()), Shop([])
                self.run_for(2)
                self.game.sell(self.axe, 20)
                self.game.put_down(self.axe)
                if len(things) == 2:
                    self.game.sell(self.guava, 5)
                self.assertEqual(self.run_for(4), [["Nira buys Bone Axe for 20 ceramic pieces"],
                                                   ["Nira buys 2 things for 25 ceramic pieces: Bone Axe, Guava"]][len(things) - 1])

    def test_packs_not_looked_at_yet(self):
        """Before the first look at the packs, what lies in them is not taken for the thing bought."""
        self.watch = itemwatch.ItemWatch(folder=tempfile.mkdtemp())
        self.watch.bought(self.game, self.now)
        self.game.purse -= 20
        self.assertEqual(self.watch.bought(self.game, self.now + 0.2), [])

    def test_one_after_another(self):
        out = []
        for thing, price in ((self.axe, 20), (self.guava, 5)):
            self.game.sell(thing, price)
            out += self.run_for(0.2)
            self.game.put_down(thing)
            out += self.run_for(0.2)
        self.assertEqual(out + self.run_for(4), ["Nira buys Bone Axe for 20 ceramic pieces", "Nira buys Guava for 5 ceramic pieces"])

    def test_no_purchase(self):
        """A thing of the party's taken up, the money down with no shop open, and money that brought nothing."""
        self.game.items.remove(self.sword)
        self.game.records[13], self.game.held = self.sword.record, 13
        self.assertEqual(self.run_for(4), [])
        self.game.purse -= 20
        self.assertEqual(self.run_for(4), [])
        self.game.open = False
        self.game.sell(self.axe, 20)
        self.assertEqual(self.run_for(4), [])

    def test_paid_in_a_talk(self):
        """A talk has the shop's flag up too: money given for a thing there is no purchase."""
        self.game.window = 3010
        self.run_for(0.2)
        self.game.sell(self.axe, 20)
        self.assertEqual(self.run_for(4), [])

    def test_bought_and_sold_again(self):
        """SELL right after, the thing never put down; and the same thing bought back."""
        self.game.sell(self.axe, 20)
        self.assertEqual(self.run_for(4), ["Nira buys Bone Axe for 20 ceramic pieces"])
        self.game.purse, self.game.held = self.game.purse + 12, None
        self.assertEqual(self.run_for(4), ["Nira sells Bone Axe for 12 ceramic pieces"])
        self.game.sell(self.axe, 20)
        self.assertEqual(self.run_for(4), ["Nira buys Bone Axe for 20 ceramic pieces"])

    def test_a_sale_and_a_purchase_in_one_second(self):
        """The money goes up and down between two looks of the item watch: the sale is told too, and no loss is reported."""
        self.run_for(0.2)
        self.game.items.remove(self.sword)
        self.game.records[13] = bytes(game.ITEM_SIZE)
        self.game.purse += 60
        out = self.run_for(0.2)
        self.game.sell(self.axe, 20)
        out += self.run_for(5)
        self.assertEqual(out, ["Nira buys Bone Axe for 20 ceramic pieces", "Garyn sells Bone Long Sword for 60 ceramic pieces"])
        self.assertEqual(self.watch.reports, [])

    def test_the_pass_runs_it(self):
        for log in (dicelog.DiceLog, ravlog.RavDiceLog):
            names = [step.name for step in log.PASS]
            self.assertEqual(names.index("itemwatch") - names.index("purchases"), 1)


class SequelPurchaseTests(PurchaseTests):
    """The same in Wake of the Ravager, whose words lie elsewhere."""

    def setUp(self):
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.assertEqual((covered.HELD, sell.ON_SHOW, sell.SHOP_FLAG), (0x1A34, (0x3E71, 0xB44), 0x143D))
        super().setUp()


if __name__ == "__main__":
    unittest.main()
