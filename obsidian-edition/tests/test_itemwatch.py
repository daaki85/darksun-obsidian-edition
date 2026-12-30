"""Items that go missing (itemwatch.py): an item gone from the whole party for GONE_WAIT is
reported, with the record's fate told apart; one moved between members or back within the
wait is not."""

import os
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, itemwatch
from dsloader.game import ItemSeen

NAMES = ("Garyn", "Nira", "Dinos", "Kalzith")


def item(index, member, label, slot="chest", typ=7, plus=0, value=0):
    rec = bytearray(game.ITEM_SIZE)
    struct.pack_into("<H", rec, game.ITEM_TYPE, typ)
    struct.pack_into("<H", rec, game.ITEM_NAME, 100 + typ)
    rec[game.ITEM_SLOT] = game.EQUIP_SLOTS.index(slot) if slot else 255
    struct.pack_into("b", rec, game.ITEM_PLUS, plus)
    struct.pack_into("<H", rec, itemwatch.ITEM_VALUE, value)
    return ItemSeen(index, member, NAMES[member], slot, label, typ,
                    bytes(rec), bytes(game.ITEM_TYPE_SIZE))


class FakeGame:
    """Just what the watch asks of GameData."""

    def __init__(self, items):
        self.items = list(items)
        self.records = {}          # item number -> the record there now (default: as last seen)
        self.names = dict(enumerate(NAMES))  # who is in each slot of the party

    def in_party(self, member):
        return member in self.names

    def creature_name(self, member):
        return self.names.get(member, NAMES[member])

    def party_items(self):
        return list(self.items)

    def item_record(self, index):
        if index in self.records:
            return self.records[index]
        for i in self.items:
            if i.index == index:
                return i.record
        return bytes(game.ITEM_SIZE)

    def game_time(self):
        return 600

    def region(self):
        return 0x29

    def party_position(self):
        return (1896, 856)

    def in_combat(self):
        return False

    def whose_turn(self):
        return None

    def combatant_name(self, c):
        return "?"


class ItemWatchTest(unittest.TestCase):
    def test_bulk_loot_is_not_also_a_gift(self):
        self.watch.check(self.data, 1)
        gem, key = item(43, 2, "Small Gem", None, 61), item(44, 3, "Key", None, 61)
        self.data.items.extend([gem, key])
        self.watch.looted(gem.index, gem.member, gem.record)
        self.assertEqual(self.watch.check(self.data, 2, talking=True), ["Kalzith receives Key"])

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.watch = itemwatch.ItemWatch(folder=self.folder)
        self.armour = item(12, 0, "Inix Hide Chest Armor")
        self.sword = item(13, 0, "Bone Long Sword", slot="right hand", typ=9, value=100)
        self.data = FakeGame([self.armour, self.sword])

    def run_for(self, seconds, step=1.0, start=0.0):
        out = []
        t = start
        while t <= start + seconds:
            out += self.watch.check(self.data, t)
            t += step
        return out, t

    def test_an_item_gone_is_reported_once(self):
        self.run_for(2)
        self.data.items = [self.sword]            # the armour vanishes, its record freed
        self.data.records[12] = bytes(game.ITEM_SIZE)
        out, t = self.run_for(5, start=3)
        self.assertEqual(len(out), 1, out)
        self.assertIn("Inix Hide Chest Armor is gone from Garyn's chest", out[0])
        self.assertIn("deleted", out[0])
        self.assertEqual(len(self.watch.reports), 1)
        with open(self.watch.reports[0], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("item 12, type 7", text)
        self.assertIn("Region: 41 (RGN29.GFF)", text)
        self.assertIn("Garyn: Bone Long Sword (item 13, right hand)", text)
        self.assertTrue(os.path.basename(self.watch.reports[0]).startswith("item-"))
        out, _ = self.run_for(5, start=t)         # and not again
        self.assertEqual(out, [])

    def test_an_item_still_outside_the_party(self):
        self.run_for(2)
        self.data.items = [self.sword]            # dropped: the record is as it was
        self.data.records[12] = self.armour.record
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])                 # (nothing wrong: not a word, no report)
        self.assertEqual(self.watch.reports, [])
        self.assertIn("outside the party", itemwatch.ordinary_loss(self.armour, self.armour.record, False, False))

    def test_freed_but_unchanged_is_reported(self):
        """The game frees a destroyed item by zeroing only its +0 word: the type and name left in
        the record are not an item outside the party (a bone helm lost to Detonate was missed)."""
        helm = bytearray(item(14, 0, "Bone Helm", slot="head", typ=5).record)
        struct.pack_into("<H", helm, itemwatch.ITEM_ID, 0xFC03)
        was = ItemSeen(14, 0, "Garyn", "head", "Bone Helm", 5, bytes(helm), bytes(game.ITEM_TYPE_SIZE))
        self.data.items.append(was)
        self.run_for(2)
        self.data.items = [self.armour, self.sword]
        after = bytearray(helm)
        struct.pack_into("<H", after, itemwatch.ITEM_ID, 0)
        self.data.records[14] = bytes(after)
        out, _ = self.run_for(5, start=3)
        self.assertEqual(len(out), 1, out)
        self.assertIn("Bone Helm is gone from Garyn's head", out[0])
        self.assertIn("the game deleted it", out[0])
        self.assertIsNone(itemwatch.ordinary_loss(was, bytes(after), False, False))
        self.assertIn("outside the party", itemwatch.ordinary_loss(was, bytes(helm), False, False))
        # a quest item a script takes, or a wand's last charge, frees the record the same way
        for typ in (61, 71, 104):
            gone = ItemSeen(14, 0, "Garyn", "pack", "Quest", typ, bytes(helm), bytes(game.ITEM_TYPE_SIZE))
            self.assertIn("used up", itemwatch.ordinary_loss(gone, bytes(after), False, False))

    def test_ordinary_losses_get_no_report(self):
        """Used up (fruit, arrows, scrolls), a spell's weapon, broken: nothing said. Sold (money up): its price."""
        apple = item(20, 1, "Apple", slot=None, typ=60)
        hammer = item(21, 2, "Spiritual Hammer", slot="right hand", typ=30)
        spear = item(22, 3, "Polearm", slot="right hand", typ=19)
        self.data.items += [apple, hammer, spear]
        self.data.money = lambda: self.money
        self.money = 100
        self.run_for(2)
        broken = item(23, 3, "Broken Weapon", slot=None, typ=93)
        self.data.items = [self.armour, self.sword, broken]
        for i in (20, 21, 22):
            self.data.records[i] = bytes(game.ITEM_SIZE)
        out, t = self.run_for(5, start=3)
        self.assertEqual(out, [])
        empty = bytes(game.ITEM_SIZE)
        self.assertIn("used up", itemwatch.ordinary_loss(apple, empty, False, False))
        self.assertIn("spell", itemwatch.ordinary_loss(hammer, empty, False, False))
        self.assertIn("broke", itemwatch.ordinary_loss(spear, empty, False, True))
        self.assertIsNone(itemwatch.ordinary_loss(spear, empty, False, False))
        self.data.items = [self.armour, broken]
        self.data.records[13] = bytes(game.ITEM_SIZE)
        self.money = 160                           # (sold: the money went up as it went, 60% of its 100)
        out, t = self.run_for(5, start=t)
        self.assertEqual(out, ["Garyn sells Bone Long Sword for 60 ceramic pieces"])
        club = bytearray(item(24, 0, "Bone Club", slot=None, typ=9).record)
        struct.pack_into("<H", club, itemwatch.ITEM_VALUE, 50)
        self.data.items.append(ItemSeen(24, 0, "Garyn", None, "Bone Club", 9, bytes(club), bytes(game.ITEM_TYPE_SIZE)))
        _, t = self.run_for(2, start=t)
        self.data.items.pop()                      # (S: its own line has told the sale)
        self.data.records[24] = bytes(game.ITEM_SIZE)
        self.money += 30
        self.watch.sales_told()
        out, _ = self.run_for(5, start=t)
        self.assertEqual(out, [])
        self.assertIn("sold", itemwatch.ordinary_loss(self.sword, empty, True, False))
        self.assertEqual(self.watch.reports, [])

    def test_a_game_loaded(self):
        """The game's clock gone back: a game loaded, whatever is missing is not news."""
        clock = [600]
        self.data.game_time = lambda: clock[0]
        self.run_for(2)
        clock[0] = 300
        self.data.items = []
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])

    def test_receipts_ignore_late_pickups_even_after_the_loss_watch_settles(self):
        gem = self.armour._replace(record=itemwatch.HAY_GEM + self.armour.record[2:])
        self.data.items = [gem, self.sword]
        self.watch.check(self.data, 1)
        self.data.records = {gem.index: gem.record, self.sword.index: self.sword.record}
        self.data.items = []
        self.run_for(10, start=2)
        self.data.items = [gem]
        self.assertEqual(self.watch.check(self.data, 15), [])
        self.data.records[self.sword.index] = bytes(game.ITEM_SIZE)   # (back under another number, the old one freed)
        self.data.items.append(self.sword._replace(index=44, member=1, owner="Nira"))
        self.assertEqual(self.watch.check(self.data, 16, talking=True), [])
        self.data.items.append(self.sword._replace(index=45))
        self.assertEqual(self.watch.check(self.data, 17, talking=True), ["Garyn receives Bone Long Sword"])

    def test_transfer_when_another_item_takes_the_old_number(self):
        self.watch.check(self.data, 1)
        self.data.items = [self.sword, self.armour._replace(index=55, member=1, owner="Nira"),
                           item(12, 0, "Key", None, 61)]
        self.assertEqual(self.watch.check(self.data, 2, talking=True), [])

    def test_loaded_inventory_is_the_baseline_even_during_talk(self):
        self.watch.check(self.data, 1)
        self.data.game_time = lambda: 100
        self.data.items.append(item(41, 0, "Key", None, 61))
        self.assertEqual(self.watch.check(self.data, 2, talking=True), [])

    def test_receipts_leave_out_handovers_purchases_and_loads(self):
        self.data.money = lambda: 100
        self.assertEqual(self.watch.check(self.data, 1, talking=True), [])
        self.data.items = [self.sword, self.armour._replace(index=40, member=1, owner="Nira")]
        self.assertEqual(self.watch.check(self.data, 2, talking=True), [])
        self.data.money = lambda: 80
        self.data.items.append(item(41, 0, "Water Flask", None, 60))
        self.assertEqual(self.watch.check(self.data, 3, talking=True), [])
        self.watch.reset()
        self.data.items.append(item(42, 2, "Small Gem", None, 61))
        self.assertEqual(self.watch.check(self.data, 4, talking=True), [])
        self.data.items.extend([item(43, 2, "Small Gem", None, 61), item(44, 3, "Key", None, 61)])
        self.assertEqual(self.watch.check(self.data, 5, talking=True),
                         ["Dinos receives Small Gem", "Kalzith receives Key"])

    def test_receipts_leave_out_what_the_party_put_down(self):
        """Dropped, or held on the pointer past the wait, then taken up again: told as a gift during a talk, and the
        haystack's gem at any time (2026-12-27)."""
        gem = item(50, 0, "Small Gem", None, 61)
        gem = gem._replace(record=itemwatch.HAY_GEM + gem.record[2:])
        self.run_for(1)
        self.data.items.append(gem)
        self.assertEqual(self.watch.check(self.data, 2), ["Garyn receives Small Gem"])
        self.data.items = [self.armour]            # (the sword and the gem put down)
        self.data.records.update({13: self.sword.record, 50: gem.record})
        self.run_for(5, start=3)
        self.data.items = [self.armour, self.sword, gem._replace(member=1, owner="Nira")]
        self.assertEqual(self.watch.check(self.data, 10, talking=True), [])
        self.data.items.append(item(51, 1, "Bone Long Sword", None, 9))   # (another sword: a gift)
        self.assertEqual(self.watch.check(self.data, 11, talking=True), ["Nira receives Bone Long Sword"])

    def test_receipts_tell_a_gift_from_the_like_item_put_down(self):
        """A like item still lying where the party put it is another one (Codex's #1871, the haystack's gem)."""
        gem = item(50, 0, "Small Gem", None, 61)
        gem = gem._replace(record=itemwatch.HAY_GEM + gem.record[2:])
        for wait in (0, 6):                        # (at once, and once the loss watch has settled)
            with self.subTest(wait=wait):
                self.setUp()
                self.data.items.append(gem)
                self.run_for(1)
                self.data.items.remove(gem)
                self.data.records[50] = gem.record
                _, t = self.run_for(wait, start=2)
                self.data.items.append(gem._replace(index=55, member=1, owner="Nira"))
                self.assertEqual(self.watch.check(self.data, t), ["Nira receives Small Gem"])
                self.data.items.append(gem)        # (the first taken up again)
                self.assertEqual(self.watch.check(self.data, t + 1, talking=True), [])

    def test_receipts_after_a_like_item_left_in_another_area(self):
        """An area change gives every item another number, so what was put down before it is known by its area."""
        for back in (False, True):
            with self.subTest(back=back):
                self.setUp()
                self.run_for(1)
                self.data.items = [self.armour]
                self.data.records[13] = self.sword.record
                self.run_for(5, start=2)
                self.data.region = lambda: 0x2A
                self.run_for(2, start=8)
                if back:
                    self.data.region = lambda: 0x29
                    self.run_for(2, start=11)
                self.data.items.append(self.sword._replace(index=80))
                self.assertEqual(self.watch.check(self.data, 20, talking=True),
                                 [] if back else ["Garyn receives Bone Long Sword"])

    def test_receipts_leave_out_who_joins(self):
        del self.data.names[2]
        self.run_for(1)
        self.data.names[2] = NAMES[2]
        self.data.items += [item(60, 2, "Bone Helm", "head", 5), item(61, 2, "Key", None, 61)]
        self.assertEqual(self.watch.check(self.data, 2, talking=True), [])
        self.data.items.append(item(62, 2, "Boots", None, 8))    # (a gift, once they have settled in)
        self.assertEqual(self.watch.check(self.data, 9, talking=True), ["Dinos receives Boots"])

    def test_receipts_name_several_gifts_to_someone_with_nothing(self):
        """Someone already in the party with no items at all, given three at once, hasn't just joined (Codex's #1870)."""
        self.run_for(1)
        self.data.items += [item(60, 1, "Bone Sword", None, 9), item(61, 1, "Gem", None, 61), item(62, 1, "Ring", None, 12)]
        self.assertEqual(self.watch.check(self.data, 2, talking=True),
                         ["Nira receives Bone Sword", "Nira receives Gem", "Nira receives Ring"])

    def test_an_item_handed_over_or_back_soon_is_not_news(self):
        self.run_for(2)
        self.data.items = [self.sword]            # away for one look only
        self.watch.check(self.data, 3.0)
        self.data.items = [self.sword, self.armour]
        out, t = self.run_for(5, start=4)
        self.assertEqual(out, [])
        self.data.items = [self.sword, self.armour._replace(member=1, owner="Nira", slot=None)]
        out, _ = self.run_for(5, start=t)        # Nira carries it now
        self.assertEqual(out, [])

    def test_handed_over_under_a_new_number(self):
        """The game may move an item to another member as a new record, the old one freed: the
        same item turning up within the wait is a hand-over, not news."""
        self.run_for(2)
        self.data.items = [self.sword, self.armour._replace(index=40, member=1, owner="Nira", slot=None)]
        self.data.records[12] = bytes(game.ITEM_SIZE)
        out, _ = self.run_for(5, start=3)
        self.assertEqual((out, self.watch.reports), ([], []))

    def test_picked_up_then_lost_is_reported(self):
        """An item picked up after the watch started and then lost is reported: its own arrival, before it went,
        is no hand-over (Codex's #883); one handed to another member under a new number still isn't news."""
        for handed in (False, True):
            with self.subTest(handed=handed):
                self.setUp()
                self.data.items = []
                self.watch.check(self.data, 0.0)
                self.data.items = [self.armour]            # picked up
                self.watch.check(self.data, 1.0)
                self.data.items = [self.armour._replace(index=40, member=1, owner="Nira", slot=None)] if handed else []
                self.data.records[12] = bytes(game.ITEM_SIZE)
                out, _ = self.run_for(17, start=2)
                self.assertEqual(len(out), 0 if handed else 1, out)

    def test_context_is_kept(self):
        self.watch.remember(["Garyn attacks: 17 vs AC 5, hit"])
        self.run_for(2)
        self.data.items = []
        out, _ = self.run_for(5, start=3)
        self.assertEqual(len(out), 2)              # both items gone
        with open(self.watch.reports[0], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("Garyn attacks: 17 vs AC 5, hit", text)

    def test_reset_forgets(self):
        self.run_for(2)
        self.watch.reset()                        # a game was loaded
        self.data.items = []
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])                 # nothing was seen since the reset


if __name__ == "__main__":
    unittest.main()


class LoadTest(ItemWatchTest):
    """A game loaded with the same party: no reports for what the save doesn't have."""

    def test_clock_on_too_far_elsewhere(self):
        """A later save with the party somewhere else in the same region: a game loaded."""
        self.run_for(2)
        self.data.game_time = lambda: 600 + itemwatch.CLOCK_JUMP + 1
        self.data.party_position = lambda: (100, 200)
        self.data.items = [self.sword]
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])
        self.assertEqual(self.watch.reports, [])

    def test_rest_goes_on_watching(self):
        """A rest: the clock on hours, the party where it was. An item gone as it rests is news."""
        self.run_for(2)
        self.data.game_time = lambda: 600 + 8 * 3600
        self.data.items = [self.sword]
        out, _ = self.run_for(5, start=3)
        self.assertTrue(any("Inix Hide" in line for line in out))
        self.assertEqual(len(self.watch.reports), 1)

    def test_rest_then_a_load(self):
        """After a rest the watch still starts afresh on a load (the clock gone back)."""
        clock = [600]
        self.data.game_time = lambda: clock[0]
        self.run_for(2)
        clock[0] = 600 + 8 * 3600         # (a rest: nothing gone)
        self.run_for(2, start=3)
        clock[0] = 300                    # (an earlier save)
        self.data.items = []
        out, _ = self.run_for(5, start=6)
        self.assertEqual(out, [])

    def test_most_items_gone_at_once(self):
        extra = [item(20 + n, 1, f"Thing {n}", slot=None, typ=40 + n) for n in range(3)]
        self.data.items = [self.armour, self.sword] + extra
        self.run_for(2)
        self.data.items = [self.sword]             # (four of five gone at one look)
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])
        self.assertEqual(self.watch.reports, [])

    def test_one_gone_still_reported(self):
        extra = [item(20 + n, 1, f"Thing {n}", slot=None, typ=40 + n) for n in range(3)]
        self.data.items = [self.armour, self.sword] + extra
        self.run_for(2)
        self.data.items = [self.sword] + extra
        out, _ = self.run_for(5, start=3)
        self.assertTrue(any("Inix Hide" in line for line in out))


class MoneyTest(ItemWatchTest):
    def test_other_money_hides_nothing(self):
        """Money that isn't the item's sale (a purse picked, a quest's reward) is no sale."""
        self.data.money = lambda: self.money
        self.money = 100
        self.run_for(2)
        self.data.items = [self.armour]
        self.data.records[13] = bytes(game.ITEM_SIZE)
        self.money = 107                           # (7 ceramic pieces from a purse)
        out, _ = self.run_for(5, start=3)
        self.assertTrue(any("Bone Long Sword" in line for line in out))

    def hold_in_shop(self, shop=1):
        """The sword taken onto the pointer, and held there for longer than GONE_WAIT."""
        self.money = 100
        self.data.money = lambda: self.money
        self.data.ds, self.data.guest = 0, SimpleNamespace(read=lambda at, n: shop.to_bytes(n, "little"))
        self.run_for(2)
        self.data.items = [self.armour]
        self.data.records[13] = self.sword.record
        return self.run_for(5, start=3)

    def test_a_sale_the_player_takes_time_over(self):
        """SELL's question stays up as long as the player likes: the sale is told once it is made (#1916)."""
        out, t = self.hold_in_shop()
        self.assertEqual(out, [])
        self.money = 160
        self.data.records[13] = bytes(game.ITEM_SIZE)
        out, t = self.run_for(5, start=t)
        self.assertEqual(out, ["Garyn sells Bone Long Sword for 60 ceramic pieces"])
        self.money = 220                           # (once: the same money again is something else)
        self.assertEqual(self.run_for(5, start=t)[0], [])
        self.assertEqual(self.watch.reports, [])

    def test_no_sale_told_where_there_is_none(self):
        """A thing dropped with no shop open, one put back, or money that isn't its price."""
        _, t = self.hold_in_shop(shop=0)
        self.money = 160
        self.assertEqual(self.run_for(5, start=t)[0], [])
        self.setUp()
        _, t = self.hold_in_shop()
        self.money = 107
        out, t = self.run_for(5, start=t)
        self.assertEqual(out, [])
        self.data.items = [self.armour, self.sword]
        _, t = self.run_for(3, start=t)
        self.money = 167
        self.assertEqual(self.run_for(5, start=t)[0], [])

    def test_full_price_sale(self):
        """Without the CHA rule a shop pays the whole price."""
        self.assertEqual(itemwatch.sale_prices(self.sword.record), {100, 60})

    def test_a_merchants_rate_and_a_stack(self):
        """Tyr's stalls pay 90% of what they would (a ring of 750 for 405), and a stack sells for each of its things."""
        kind = bytearray(game.ITEM_TYPE_SIZE)
        self.assertEqual(itemwatch.sale_prices(self.sword.record, bytes(kind), self.rate(-110)), {90, 54})
        record = bytearray(self.sword.record)
        struct.pack_into("<H", record, 2, 3)
        kind[0x0F] = 2
        self.assertEqual(itemwatch.sale_prices(bytes(record), bytes(kind), self.rate(0)), {300, 180})

    def rate(self, word):
        from unittest import mock
        from dsloader import sell
        patch = mock.patch.object(sell, "SELL_RATE", (0x10, 0x34))
        patch.start()
        self.addCleanup(patch.stop)
        return SimpleNamespace(load_seg=0x20, guest=SimpleNamespace(
            read=lambda at, n: struct.pack("<h", word) if (at, n) == (0x334, 2) else b"\0" * n))

    def test_the_games_own_sums(self):
        """915B8h: a rate from -100 to 100 is so many pieces more, any other a percentage (200 less it below 0)."""
        from dsloader import sell
        for word, pays in ((0, 450), (-110, 405), (-150, 225), (5, 455), (-5, 455), (120, 540), (-200, 1), (-300, 1)):
            with self.subTest(word):
                self.assertEqual(sell.merchant_pays(self.rate(word), 450), pays)


class AreaChangeTest(ItemWatchTest):
    """An area change gives every item a new number: the items are matched through it, and one
    with no match is news; a game loaded (another set of items) is not."""

    def party(self, base, drop=()):
        names = [("Inix Hide Chest Armor", "chest", 7), ("Bone Long Sword", "right hand", 9),
                 ("Ring", "finger", 12), ("Boots", "foot", 13), ("Cloak", "cloak", 14)]
        return [item(base + n, n % 2, label, slot=slot, typ=typ)
                for n, (label, slot, typ) in enumerate(names) if label not in drop]

    def test_renumbered_nothing_lost(self):
        self.data.items = self.party(10)
        self.run_for(2)
        self.data.items = self.party(200)
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])
        self.assertEqual(self.watch.reports, [])

    def test_renumbered_one_lost(self):
        self.data.items = self.party(10)
        self.run_for(2)
        self.data.items = []                         # (the party's lists empty while the area loads)
        self.run_for(1, start=3)
        self.data.items = self.party(200, drop=("Ring",))
        out, _ = self.run_for(5, start=5)
        self.assertEqual(len(out), 1)
        self.assertIn("Ring", out[0])
        self.assertIn("change of area", out[0])
        self.assertEqual(len(self.watch.reports), 1)
        with open(self.watch.reports[0], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("before the change of area", text)
        self.assertNotIn("(unreadable)", text)

    def test_looked_at_while_the_old_area_goes(self):
        """A look as the game frees the old area's items (one's +0 word already zeroed, still in its owner's list)
        spoils no match: Gerakis's armour was once reported gone while on him, 2026-12-24."""
        def live(i):  # (an item in use: its +0 word set)
            return i._replace(record=struct.pack("<H", 0xFCD5) + i.record[2:])
        self.data.items = [live(i) for i in self.data.items]
        self.watch.check(self.data, 0.0)
        whole, half = self.data.items, list(self.data.items)
        half[0] = half[0]._replace(record=bytes(2) + half[0].record[2:])
        self.data.items = half
        self.assertEqual(self.watch.check(self.data, 1.0), [])
        self.data.items = [i._replace(index=i.index + 100) for i in whole]
        out = [line for t in range(2, 12) for line in self.watch.check(self.data, float(t))]
        self.assertEqual(out, [])
        self.assertEqual(self.watch.reports, [])

    def test_watching_goes_on_after(self):
        """After an area change the new numbers are watched as before."""
        self.data.items = self.party(10)
        self.run_for(2)
        self.data.items = self.party(200)
        self.run_for(4, start=3)
        self.data.items = self.party(200, drop=("Boots",))
        out, _ = self.run_for(5, start=8)
        self.assertTrue(any("Boots" in line for line in out))

    def test_dropped_from_the_party(self):
        """A member dropped from the party keeps the record and its items till the next area change, which leaves
        them behind (2026-12-23: seven reports of them): no news. One lost by a member who stayed still is."""
        self.data.items = self.party(10)
        self.run_for(2)
        del self.data.names[1]                       # (Nira: the Bone Long Sword and the Boots)
        self.run_for(2, start=3)
        self.data.items = self.party(200, drop=("Bone Long Sword", "Boots", "Ring"))
        out, _ = self.run_for(5, start=6)
        self.assertEqual(len(out), 1, out)
        self.assertIn("Ring", out[0])

    def test_another_in_the_slot(self):
        """Another character added in the dropped one's slot: what the first had isn't missed."""
        self.data.items = self.party(10)
        self.run_for(2)
        self.data.names[1] = "Ester"
        self.data.items = self.party(10, drop=("Bone Long Sword", "Boots"))
        out, _ = self.run_for(8, start=3)
        self.assertEqual((out, self.watch.reports), ([], []))

    def test_another_game_loaded(self):
        self.data.items = self.party(10)
        self.run_for(2)
        self.data.items = [item(300 + n, 2, f"Thing {n}", slot=None, typ=40 + n) for n in range(5)]
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])

    def test_changed_in_place(self):
        """The Loader's starting gear makes a new character's bone long sword the bow its weapon
        spec asks for, in the same record: no report (once "the game freed it and reused the
        number"). Freed and empty, it would be."""
        def live(i):  # (an item in use: its +0 word set)
            rec = bytearray(i.record)
            struct.pack_into("<H", rec, 0, 0x8001)
            return i._replace(record=bytes(rec))
        self.data.items = [self.armour, live(self.sword)]
        self.run_for(2)
        self.data.items = [self.armour, live(item(13, 0, "Wooden Bow", slot="right hand", typ=11))]
        out, _ = self.run_for(5, start=3)
        self.assertEqual(out, [])

    def test_number_reused_by_another_item(self):
        """The item's number now names another item of the party's: the item is gone all the same."""
        self.run_for(2)
        self.data.items = [self.sword, item(12, 1, "Bone Dagger", slot=None, typ=30)]
        out, _ = self.run_for(5, start=3)
        self.assertTrue(any("Inix Hide" in line for line in out))
