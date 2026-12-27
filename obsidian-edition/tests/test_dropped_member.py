"""A member dropped from the party (VIEW CHARACTER's DROP) keeps the creature record in its slot, and after the next
area change its item lists are numbers of somebody else's items. The Loader took a party member's weapons for hers and
moved them to her lists (2026-12-23, a party of two in Draj): nothing of the Loader's may touch the slot."""

import os
import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, loot, pickpocket, ring  # noqa: E402


SAVES = Path(__file__).resolve().parents[2] / "playtest" / "saves"


def bag():
    """The sequel's money bag object, an item record of its own size."""
    from dsloader import dataitems, ravtransfer as rt
    return dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, struct.pack("<h", -rt.MONEY_BAG).ljust(rt.ITEM, b"\0"))],
                           dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))


class FakeGd:
    """Four records with names, item lists and all; only members 0 and 1 have a figure on the map."""

    def __init__(self):
        self.figures = {0: 0, 1: 1}

    def creature(self, member):
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_NAME] = ord("A") + member
        rec[game.CREATURE_STATUS] = game.STATUS_OKAY
        for offset in game.CREATURE_ITEM_LISTS:
            struct.pack_into("<h", rec, offset, 472 + member)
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
        self.assertEqual(set(asked), {472, 473})  # (the lists of the two who are there, nobody else's)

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


class SavedTests(unittest.TestCase):
    """A save made with a member dropped (VIEW CHARACTER's DROP): the record is still in its slot of the save, its lists
    somebody else's, and only the slot's entry in the save's table of things is gone."""

    def save(self):
        """The trap-user save, Ester (slot 2) dropped, her three lists now the leader's."""
        from dsloader import gff, ravtransfer as rt
        save = gff.read_gff((SAVES / "trap-user" / "SAVE01.SAV").read_bytes())
        things, creatures = bytearray(save[("SAVE", rt.LISTS)]), bytearray(save[("SAVE", rt.CREATURES)])
        self.assertEqual([struct.unpack_from("<Bh", things, 3 * m) for m in range(4)], [(2, m) for m in range(4)])
        struct.pack_into("<Bh", things, 3 * 2, 0, -1)
        for at, _ in rt.SL_LISTS:
            creatures[2 * rt.SL_CREATURE + at:2 * rt.SL_CREATURE + at + 2] = creatures[at:at + 2]
        return {**save, ("SAVE", rt.LISTS): bytes(things), ("SAVE", rt.CREATURES): bytes(creatures),
                ("SAVE", rt.MONEY): struct.pack("<I", 900)}

    def test_not_taken_to_the_sequel(self):
        """Not taken across with a copy of the leader's gear, nor given a share of the money."""
        from dsloader import ravtransfer as rt
        save = self.save()
        self.assertEqual(rt.party_names(save), {0: b"Lex", 1: b"Jenna", 3: b"Seneca"})
        loader = rt.Sequel({}, {("RDFF", rt.MONEY_BAG): bag()}, scrolls={})
        with mock.patch.object(rt, "is_scroll", lambda rec: False):
            out, moved = rt.roster(save, loader, {0: 35, 1: 34, 3: 33})
        self.assertEqual([(m.name, m.ceramics) for m in moved], [("Lex", 300), ("Jenna", 300), ("Seneca", 300)])
        self.assertEqual({n for k, n in out if k == "CHAR"}, {33, 34, 35})

    def test_not_shown_in_the_saved_party(self):
        from dsloader import savefile
        save = self.save()
        self.assertEqual([savefile.in_party(save, m) for m in range(4)], [True, True, False, True])
        # (no figure of the party's at all, or a save without the table: the name is enough)
        for things in ({("SAVE", 3): bytes(1560)}, {}):
            self.assertTrue(all(savefile.in_party(things, m) for m in range(4)))


if __name__ == "__main__":
    unittest.main()
