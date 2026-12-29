"""Looting a container in one go (loot.py): T takes everything into the party's backpacks, Shift+T
all but plain weapons; what has no room stays."""
import os
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, itemgate, loot, ring  # noqa: E402
from dsloader.process import ProcessError  # noqa: E402
from test_dicelog import CREATURES, ITEM_TYPES, ITEMS  # noqa: E402
from test_pickpocket import BOOTS, CLUB, GUARD, KEY, SWORD, THINGS, PickTests  # noqa: E402

BODY, BODY_ITEM, LIST = 300, 90, 450  # (the container's map thing, its item, its list's thing)


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(LootTests)


class LootTests(unittest.TestCase):
    def test_coin_piles_with_the_old_object_numbers(self):
        record = bytearray(game.ITEM_SIZE)
        struct.pack_into("<H", record, 6, 100)
        for number in (1384, 1385, 1386, 1387, 1388, 1389, 1399):
            struct.pack_into("<h", record, 0, -number)
            self.assertEqual(loot.coins(self.gd, record), 100)
        for number in (1383, 1390, 1397, 1400, 900):
            struct.pack_into("<h", record, 0, -number)
            self.assertEqual(loot.coins(self.gd, record), 0)

    def setUp(self):
        """The pickpocket tests' Guard's four things (a bag, a long sword, a key, boots) in a body
        (map thing 300, item 90, its list thing 450) instead of on him; Dag (member 0) alone in the
        party, his backpack empty."""
        pick = PickTests()
        pick.setUp()
        self.m, self.gd = pick.m, pick.log.game
        m = self.m
        struct.pack_into("<hhh", m, CREATURES + GUARD * game.CREATURE_SIZE + 8, game.NO_ITEM, game.NO_ITEM, game.NO_ITEM)
        struct.pack_into("<Bh", m, THINGS + BODY * 3, game.THING_ITEM, BODY_ITEM)
        body = bytearray(game.ITEM_SIZE)
        struct.pack_into("<H", body, game.ITEM_NEXT, game.NO_ITEM)
        struct.pack_into("<H", body, ring.ITEM_CONTENTS, LIST)
        struct.pack_into("<H", body, game.ITEM_TYPE, 66)
        m[ITEMS + BODY_ITEM * game.ITEM_SIZE:ITEMS + (BODY_ITEM + 1) * game.ITEM_SIZE] = body
        m[ITEM_TYPES + 45 * game.ITEM_TYPE_SIZE] = 1  # (the long sword's type: a melee weapon)
        for member in (1, 2, 3):  # (no one else in the party)
            m[CREATURES + member * game.CREATURE_SIZE + game.CREATURE_NAME] = 0

    def contents(self):
        item = ring.Items(self.gd).thing(BODY)[1]
        thing = struct.unpack_from("<H", ring.Items(self.gd).item(item), ring.ITEM_CONTENTS)[0]
        return [i for i, _ in ring.Items(self.gd).chain(thing, inside=False)] if thing < ring.THING_COUNT else None

    def dags(self):
        rec = self.gd.creature(0)
        out = []
        for offset in game.CREATURE_ITEM_LISTS:
            thing, = struct.unpack_from("<h", rec, offset)
            out += [i for i, _ in ring.Items(self.gd).chain(thing, inside=False)]
        return out

    def test_gone_member_gets_no_loot(self):
        self.assertIn(0, loot._takers(self.gd))
        self.m[CREATURES + game.CREATURE_STATUS] = 8
        self.assertNotIn(0, loot._takers(self.gd))

    def test_take_all(self):
        lines, took, word = loot.take(self.gd, BODY, loot.ALL)
        self.assertTrue(took)
        self.assertEqual(lines, ["Dag takes Bag, Wooden Long Sword, Cell Key, Wooden Boots"])
        self.assertIsNone(self.contents())  # (the body's list given back: +08h 9999)
        for item in (CLUB, SWORD, KEY, BOOTS):
            self.assertIn(item, self.dags())
        cells = {ring.Items(self.gd).item(i)[game.ITEM_SLOT] for i in (CLUB, SWORD, KEY, BOOTS)}
        self.assertEqual(len(cells), 4)  # (each in a cell of its own)

    def test_no_plain_weapons(self):
        lines, took, word = loot.take(self.gd, BODY, loot.NO_PLAIN_WEAPONS)
        self.assertTrue(took)
        self.assertEqual(lines, ["Dag takes Bag, Cell Key, Wooden Boots", "Plain weapons left: Wooden Long Sword"])
        self.assertEqual(self.contents(), [SWORD])
        self.assertNotIn(SWORD, self.dags())

    def test_a_magic_weapon_is_taken(self):
        self.m[ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_PLUS] = 1
        loot.take(self.gd, BODY, loot.NO_PLAIN_WEAPONS)
        self.assertIsNone(self.contents())

    def test_no_room(self):
        """Two cells free: the first two taken, the rest stay, in order."""
        from dsloader import pickpocket
        free = list(pickpocket.BACKPACK)
        orig = loot._used
        loot._used = lambda gd, it, member: set(free[:-2])
        try:
            lines, took, word = loot.take(self.gd, BODY, loot.ALL)
        finally:
            loot._used = orig
        self.assertTrue(took)
        self.assertEqual(lines, ["Dag takes Bag, Wooden Long Sword", "No room in the backpacks for: Cell Key, Wooden Boots"])
        self.assertEqual(self.contents(), [KEY, BOOTS])
        self.assertEqual(word, "No room for 2 things")

    def purse(self, *items):
        """ITEMS made heaps of 350 coins; an empty purse."""
        for item in items:
            struct.pack_into("<h", self.m, ITEMS + item * game.ITEM_SIZE, -1387)
            struct.pack_into("<H", self.m, ITEMS + item * game.ITEM_SIZE + 6, 350)
        self.gd.add_money(-self.gd.money())

    def free_items(self, most=4):
        it, out = ring.Items(self.gd), []
        at = it.word(ring.FREE_ITEMS)
        while len(out) < most and at < game.NO_ITEM:
            out.append(at)
            at = struct.unpack_from("<H", it.item(at), game.ITEM_NEXT)[0]
        return out

    def test_coins_go_into_the_purse(self):
        self.purse(CLUB, KEY)
        lines, took, word = loot.take(self.gd, BODY, loot.ALL)
        self.assertTrue(took)
        self.assertEqual(self.gd.money(), 700)
        self.assertEqual((lines[1], word), ("Into the purse: 700 ceramic pieces", "You get 700$"))
        self.assertIsNone(self.contents())
        self.assertFalse({CLUB, KEY} & set(self.dags()))
        self.assertEqual(self.free_items(2), [KEY, CLUB])  # (their records the game's to use again)

    def test_coins_need_no_room(self):
        from dsloader import pickpocket
        self.purse(CLUB)
        with patch.object(loot, "_used", lambda gd, it, member: set(pickpocket.BACKPACK)):
            lines, took, word = loot.take(self.gd, BODY, loot.ALL)
        self.assertTrue(took)
        self.assertEqual(self.gd.money(), 350)
        self.assertEqual(self.contents(), [SWORD, KEY, BOOTS])
        self.assertEqual(word, "No room for 3 things")

    def test_coins_taken_back_when_a_write_fails(self):
        self.purse(CLUB)
        guest, old = self.gd.guest, bytes(self.m)
        with patch.object(guest, "write", wraps=guest.write) as writes:
            loot.take(self.gd, BODY, loot.ALL)
            count = writes.call_count
        for fail_at in range(1, count + 1):
            self.m[:] = old
            write, calls = guest.write, []

            def fail_once(at, data):
                calls.append(at)
                if len(calls) == fail_at:
                    raise ProcessError("simulated")
                write(at, data)
            with patch.object(guest, "write", side_effect=fail_once), self.assertRaises(ProcessError):
                loot.take(self.gd, BODY, loot.ALL)
            self.assertTrue(self.m == old, fail_at)

    def test_no_list_to_be_had(self):
        """Dag has no backpack list and the game too few free things to make one: nothing is taken,
        and nothing lost (the body keeps all four)."""
        from unittest import mock
        with mock.patch.object(ring.Items, "spare_things", lambda self: False):
            lines, took, word = loot.take(self.gd, BODY, loot.ALL)
        self.assertFalse(took)
        self.assertEqual(self.contents(), [CLUB, SWORD, KEY, BOOTS])
        self.assertEqual(lines, ["The party's backpacks are full: nothing taken."])

    def test_bulk_loot_restores_each_write_after_a_partial_failure(self):
        guest = self.gd.guest
        old = bytes(self.m)
        with patch.object(guest, "write", wraps=guest.write) as writes:
            self.assertTrue(loot.take(self.gd, BODY, loot.ALL)[1])
            write_count = writes.call_count

        for fail_at in range(1, write_count + 1):
            with self.subTest(write=fail_at):
                self.m[:] = old
                original_write = guest.write
                calls = 0

                def fail_once(at, data):
                    nonlocal calls
                    calls += 1
                    if calls == fail_at:
                        original_write(at, data[:1])
                        raise ProcessError("simulated partial write")
                    original_write(at, data)

                with patch.object(guest, "write", side_effect=fail_once):
                    with self.assertRaisesRegex(ProcessError, "simulated partial write"):
                        loot.take(self.gd, BODY, loot.ALL)
                self.assertTrue(self.m == old)

        self.assertTrue(loot.take(self.gd, BODY, loot.ALL)[1])
        self.assertIsNone(self.contents())

    def test_bulk_loot_restores_when_the_rollback_reads_fail(self):
        """Codex #1104: the rollback's look at each saved place fails (a read error) while writes
        still work: the saved bytes are written all the same, the body keeps its items."""
        guest = self.gd.guest
        old = bytes(self.m)
        with patch.object(guest, "write", wraps=guest.write) as writes:
            self.assertTrue(loot.take(self.gd, BODY, loot.ALL)[1])
            write_count = writes.call_count
        for fail_at in range(2, write_count + 1):
            with self.subTest(write=fail_at):
                self.m[:] = old
                original_write, original_read = guest.write, guest.read
                state = {"calls": 0, "failed": False}

                def fail_once(at, data):
                    state["calls"] += 1
                    if state["calls"] == fail_at:
                        state["failed"] = True
                        raise ProcessError("simulated failed write")
                    original_write(at, data)

                def read(at, n):
                    if state["failed"]:
                        raise ProcessError("simulated failed read")
                    return original_read(at, n)

                with patch.object(guest, "write", side_effect=fail_once), \
                        patch.object(guest, "read", side_effect=read):
                    with self.assertRaises(ProcessError):
                        loot.take(self.gd, BODY, loot.ALL)
                self.assertTrue(self.m == old)

    def test_bulk_loot_leaves_items_when_the_game_cannot_be_paused(self):
        gate = itemgate.ItemGate(self.gd, wait=0)
        with patch.object(self.gd.guest, "item_gate", gate, create=True):
            gate.begin()
            try:
                with self.assertRaisesRegex(ValueError, "Could not pause"):
                    loot.take(self.gd, BODY, loot.ALL)
            finally:
                gate.end()
        self.assertEqual(self.contents(), [CLUB, SWORD, KEY, BOOTS])
        self.assertTrue(set(self.dags()).isdisjoint(self.contents()))

    def test_listed(self):
        self.assertEqual(loot._listed(["Grapes", "Guava", "Guava", "Bloodwrath", "Guava"]),
                         "Grapes, Guava (3), Bloodwrath")

    def things_follow_the_body(self):
        """No list of its own: the four things follow the body's item in its map thing's list, as the Black Maze's
        ceramic pot has the Serpent Boots."""
        first = ring.Items(self.gd).thing(LIST)[1]
        struct.pack_into("<H", self.m, ITEMS + BODY_ITEM * game.ITEM_SIZE + game.ITEM_NEXT, first)
        struct.pack_into("<H", self.m, ITEMS + BODY_ITEM * game.ITEM_SIZE + ring.ITEM_CONTENTS, loot.NONE)
        struct.pack_into("<Bh", self.m, THINGS + LIST * 3, 0, 0)

    def following(self):
        it = ring.Items(self.gd)
        return it.thing(BODY), [i for i, _ in it.chain(BODY, inside=False)]

    def test_things_that_follow_the_container(self):
        self.things_follow_the_body()
        made = loot.take(self.gd, BODY, loot.ALL)
        self.assertEqual(made.lines, ["Dag takes Bag, Wooden Long Sword, Cell Key, Wooden Boots"])
        self.assertEqual(self.following(), ((game.THING_ITEM, BODY_ITEM), [BODY_ITEM]))  # (the pot itself stays)
        self.assertTrue({CLUB, SWORD, KEY, BOOTS} <= set(self.dags()))
        self.assertNotEqual(ring.Items(self.gd).word(ring.FREE_THINGS), BODY)  # (its thing never given back)
        self.assertEqual(loot.take(self.gd, BODY, loot.ALL), ([], False, ""))  # (empty now)

    def test_things_that_follow_the_container_and_stay(self):
        self.things_follow_the_body()
        loot.take(self.gd, BODY, loot.NO_PLAIN_WEAPONS)
        self.assertEqual(self.following(), ((game.THING_ITEM, BODY_ITEM), [BODY_ITEM, SWORD]))

    def test_no_room_for_things_that_follow_the_container(self):
        from dsloader import pickpocket
        self.things_follow_the_body()
        with patch.object(loot, "_used", lambda gd, it, member: set(pickpocket.BACKPACK)):
            made = loot.take(self.gd, BODY, loot.ALL)
        self.assertEqual((made.took, made.word), (False, "No room for 4 things"))
        self.assertEqual(self.following()[1], [BODY_ITEM, CLUB, SWORD, KEY, BOOTS])

    def test_not_a_container(self):
        self.assertEqual(loot.take(self.gd, 5, loot.ALL), ([], False, ""))


if __name__ == "__main__":
    unittest.main()
