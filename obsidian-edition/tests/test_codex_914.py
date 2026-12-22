"""Codex's #914's sibling: pickpocket.mend_npc_lists moves a gift from one list to another the same
way place does; a write refused as it links the item leaves it in its own list, and the next pass moves it."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_npcitems
from dsloader import game, npcitems, pickpocket, ring
from dsloader.guestmem import WriteRefused


class MendRefusedTests(unittest.TestCase):
    def test_mend_refused_then_done(self):
        case = test_npcitems.NpcItemTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        gd, m = case.gd, case.m
        chest = game.EQUIP_SLOTS.index("chest")
        who = test_npcitems.PEHTUCL
        item = ring.Items(gd).word(ring.FREE_ITEMS)
        self.assertTrue(npcitems.add_to(gd, who, npcitems.CLOAK_ITEM, None))
        m[test_npcitems.ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = chest
        templar = lambda rec: rec[game.CREATURE_NAME:game.CREATURE_NAME + 7] == b"Templar"

        def owned():
            it = ring.Items(gd)
            out = []
            for thing in struct.unpack_from("<hhh", gd.creature(who), 8):
                if 0 <= thing < ring.THING_COUNT and it.thing(thing)[0] == game.THING_ITEM:
                    out.append([i for i, _ in it.chain(thing, inside=False)])
                else:
                    out.append([])
            return out

        before = owned()
        write, refused = gd.guest.write, []
        at = test_npcitems.ITEMS + item * game.ITEM_SIZE + game.ITEM_NEXT

        def refuse(addr, data):
            if addr == at and not refused:
                refused.append(addr)
                raise WriteRefused("refused")
            write(addr, data)

        with mock.patch.object(gd.guest, "write", side_effect=refuse):
            with self.assertRaises(WriteRefused):
                pickpocket.mend_npc_lists(gd, templar)
        self.assertEqual(refused, [at])
        self.assertEqual(sum(lists.count(item) for lists in owned()), 1)
        self.assertEqual([lst for lst in owned() if item in lst], [lst for lst in before if item in lst])
        self.assertEqual(len(pickpocket.mend_npc_lists(gd, templar)), 1)
        self.assertEqual(owned()[0], [item])


if __name__ == "__main__":
    unittest.main()
