"""An item list the Loader empties given back as the game gives one back (ring.release_list), and those
earlier Loaders left in saves mended (ring.mend_empty_lists): a creature's list head never left on an
empty list, which the game's look through a creature's items reads as item 9999 and, in the mod's game,
went round for good (Daaki's freeze at a slave pens door, 2026-12-06)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, ring
from test_buyback import BAG, MERCHANT, THINGS, BuybackTests
from test_dicelog import CREATURES, DS, ITEMS

HEADS = CREATURES + 5 * game.CREATURE_SIZE + game.CREATURE_ITEM_LISTS[0]  # (the merchant's, creature 5)


class EmptyListTests(unittest.TestCase):
    setUp, chain = BuybackTests.setUp, BuybackTests.chain

    def heads(self):
        return struct.unpack_from("<3h", self.m, HEADS)

    def thing(self, n):
        return struct.unpack_from("<Bh", self.m, THINGS + n * 3)

    def word(self, at):
        return struct.unpack_from("<H", self.m, DS * 16 + at)[0]

    def test_last_item_taken(self):
        """unlink with EMPTY of a list's only item: the head 9999 and the list's thing (451, one the game
        hands out) first on the free list, one fewer out; the item freed as before."""
        self.assertTrue(ring.unlink(self.gd, ring.Items(self.gd), 41, "test", empty=True))
        self.assertEqual(self.heads(), (game.NO_ITEM, game.NO_ITEM, game.NO_ITEM))
        self.assertEqual(self.thing(BAG), (0, 500))
        self.assertEqual(self.word(ring.FREE_THINGS), BAG)
        self.assertEqual(self.word(ring.THINGS_USED), 9)
        self.assertEqual(self.word(ring.FREE_ITEMS), 41)

    def test_not_the_last(self):
        """An item taken from a list that keeps others: the list and its head as they were."""
        struct.pack_into("<h", self.m, ITEMS + 41 * game.ITEM_SIZE + game.ITEM_NEXT, 40)
        self.assertTrue(ring.unlink(self.gd, ring.Items(self.gd), 41, "test", empty=True))
        self.assertEqual(self.heads()[0], BAG)
        self.assertEqual(self.chain(BAG), [40])
        self.assertEqual(self.word(ring.FREE_THINGS), 500)

    def test_saved_empty_list_mended(self):
        """A save with an empty list in a creature's head (S's sale, before): given back once looked at,
        the creature named; looked at again, nothing more to do."""
        struct.pack_into("<Bh", self.m, THINGS + BAG * 3, game.THING_ITEM, game.NO_ITEM)
        self.assertEqual(ring.mend_empty_lists(self.gd), ["Kel"])
        self.assertEqual(self.heads()[0], game.NO_ITEM)
        self.assertEqual(self.thing(BAG), (0, 500))
        self.assertEqual(ring.mend_empty_lists(self.gd), [])

    def test_static_thing_made_kind_0(self):
        """An empty list in one of the things the game doesn't hand out (below 320): made kind 0, as the
        game's routine does, the free list untouched."""
        struct.pack_into("<Bh", self.m, THINGS + 100 * 3, game.THING_ITEM, game.NO_ITEM)
        struct.pack_into("<h", self.m, HEADS + 2, 100)
        self.assertEqual(ring.mend_empty_lists(self.gd), ["Kel"])
        self.assertEqual(self.heads()[1], game.NO_ITEM)
        self.assertEqual(self.thing(100)[0], 0)
        self.assertEqual(self.word(ring.FREE_THINGS), 500)

    def test_already_free(self):
        """A thing already on the free list (the routine's own check): not put on it twice."""
        struct.pack_into("<Bh", self.m, THINGS + BAG * 3, game.THING_ITEM, game.NO_ITEM)
        struct.pack_into("<Bh", self.m, THINGS + 500 * 3, 0, BAG)
        struct.pack_into("<H", self.m, DS * 16 + ring.FREE_THINGS, 500)
        self.assertTrue(ring.release_list(self.gd, BAG))
        self.assertEqual(self.word(ring.FREE_THINGS), 500)
        self.assertEqual(self.word(ring.THINGS_USED), 10)

    def test_held_by_nothing(self):
        """An empty list nothing holds (a map object's chest, the pointer's): left an empty list."""
        struct.pack_into("<Bh", self.m, THINGS + 330 * 3, game.THING_ITEM, game.NO_ITEM)
        self.assertFalse(ring.release_list(self.gd, 330))
        self.assertEqual(self.thing(330), (game.THING_ITEM, game.NO_ITEM))

    def test_a_list_with_items_kept(self):
        """A list that still has items isn't one to give back."""
        self.assertFalse(ring.release_list(self.gd, BAG))
        self.assertEqual(self.heads()[0], BAG)

    def test_a_container(self):
        """A container's emptied contents: its word 9999 and the thing given back."""
        struct.pack_into("<Bh", self.m, THINGS + 340 * 3, game.THING_ITEM, game.NO_ITEM)
        struct.pack_into("<h", self.m, ITEMS + 41 * game.ITEM_SIZE + ring.ITEM_CONTENTS, 340)
        self.assertTrue(ring.release_list(self.gd, 340))
        self.assertEqual(struct.unpack_from("<H", self.m, ITEMS + 41 * game.ITEM_SIZE + ring.ITEM_CONTENTS)[0],
                         game.NO_ITEM)
        self.assertEqual(self.word(ring.FREE_THINGS), 340)

    def test_head_not_writable(self):
        """A head whose write is dropped (the sequel's dice log writes the party's alone): the thing kept
        for it, an empty list as before, not freed under it."""
        struct.pack_into("<Bh", self.m, THINGS + BAG * 3, game.THING_ITEM, game.NO_ITEM)
        write = self.gd.guest.write
        self.gd.guest.write = lambda at, data: None if HEADS <= at < HEADS + 6 else write(at, data)
        try:
            self.assertFalse(ring.release_list(self.gd, BAG))
        finally:
            self.gd.guest.write = write
        self.assertEqual(self.heads()[0], BAG)
        self.assertEqual(self.thing(BAG), (game.THING_ITEM, game.NO_ITEM))
        self.assertEqual(self.word(ring.FREE_THINGS), 500)


if __name__ == "__main__":
    unittest.main()
