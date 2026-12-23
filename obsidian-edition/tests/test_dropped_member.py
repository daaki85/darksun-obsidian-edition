"""A member dropped from the party (VIEW CHARACTER's DROP) keeps the creature record in its slot, and after the next
area change its item lists are numbers of somebody else's items. The Loader took a party member's weapons for hers and
moved them to her lists (2026-12-23, a party of two in Draj): nothing of the Loader's may touch the slot."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, loot, pickpocket, ring  # noqa: E402


class FakeGd:
    """Four records with names, item lists and all; only members 0 and 1 have a figure on the map."""

    def __init__(self):
        self.figures = {0: 0, 1: 1}

    def creature(self, member):
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_NAME] = ord("A") + member
        rec[game.CREATURE_STATUS] = game.STATUS_OKAY
        for offset in game.CREATURE_ITEM_LISTS:
            struct.pack_into("<h", rec, offset, 472)
        return bytes(rec)

    def creature_name(self, member):
        return "ABCD"[member]

    def combatant_creature(self, combatant):
        return self.figures.get(combatant)

    in_party = game.GameData.in_party
    _worn = game.GameData._worn


class DroppedMemberTests(unittest.TestCase):
    def test_has_no_items(self):
        """Her lists aren't read at all (the fake has no memory to read them from)."""
        self.assertEqual((list(FakeGd()._worn(2)), list(FakeGd()._worn(3))), ([], []))

    def test_lists_not_mended(self):
        asked = []
        with mock.patch.object(ring, "Items", lambda gd: None), \
                mock.patch.object(pickpocket, "_chain", lambda it, thing: asked.append(thing) or []):
            self.assertEqual(pickpocket.mend_lists(FakeGd()), [])
        self.assertEqual(len(asked), 4)  # (the held and the worn list of the two who are there)

    def test_gets_no_loot(self):
        self.assertEqual(loot._takers(FakeGd()), [0, 1])

    def test_gets_no_ring(self):
        """The ring is offered to who is there, and stays out with no room there."""
        gd, asked = FakeGd(), []
        gd.whose_turn = lambda: None
        it = mock.Mock(word=lambda at: 5)
        with mock.patch.object(ring, "held", lambda gd: it), \
                mock.patch.object(pickpocket, "free_cell", lambda gd, it, member: asked.append(member)):
            self.assertIsNone(ring.give_ring(gd))
        self.assertEqual(asked, [0, 1])


if __name__ == "__main__":
    unittest.main()
