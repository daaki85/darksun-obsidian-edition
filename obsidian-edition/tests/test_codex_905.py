"""Codex's #905: a pocket picked, the thief's backpack write refused: the item was gone from the pocket
and never in the backpack, and the retry paid coins. Now the pocket is as it was and the retry gives it."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, pickpocket
from dsloader.guestmem import WriteRefused
from test_dicelog import ITEMS
import test_pickpocket


class RefusedLiftTests(unittest.TestCase):
    def setUp(self):
        self.pick = test_pickpocket.PickTests()
        self.pick.setUp()
        self.log, self.m = self.pick.log, self.pick.m
        self.attempt, self.guard_items = self.pick.attempt, self.pick.guard_items

    def pack(self):
        return [i for i, _ in self.pick.dag_items()]

    def lift_refused_at(self, offset):
        """The lift with the write at item CLUB + OFFSET refused once."""
        guest = self.log.guest
        write = guest.write
        at = ITEMS + test_pickpocket.CLUB * game.ITEM_SIZE + offset
        refused = []

        def refuse(addr, data):
            if addr == at and not refused:
                refused.append(addr)
                raise WriteRefused("refused")
            write(addr, data)

        with mock.patch.object(guest, "write", side_effect=refuse), \
                mock.patch.object(pickpocket.random, "choice", side_effect=lambda loot: loot[0]):
            with self.assertRaises(WriteRefused):
                self.attempt(3)
        self.assertEqual(refused, [at])

    def test_refused_then_retried(self):
        for offset in (game.ITEM_NEXT, game.ITEM_SLOT):
            with self.subTest(offset=offset):
                self.setUp()
                guard, pack = self.guard_items(), self.pack()
                self.lift_refused_at(offset)
                self.assertEqual(self.guard_items(), guard)  # (one owner: the guard still)
                self.assertNotIn(test_pickpocket.CLUB, self.pack())
                with mock.patch.object(pickpocket.random, "choice", side_effect=lambda loot: loot[0]):
                    result = self.attempt(3)
                self.assertIn("Bag", result.text)
                self.assertNotIn(test_pickpocket.CLUB, self.guard_items())
                self.assertEqual(self.pack(), [test_pickpocket.CLUB] + pack)
                self.assertEqual(self.pack().count(test_pickpocket.CLUB), 1)


if __name__ == "__main__":
    unittest.main()
