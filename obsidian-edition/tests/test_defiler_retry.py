"""A refused scroll write should neither leak a record nor reroll the fight."""
import struct
import unittest
from unittest.mock import Mock, patch

from dsloader import defilerscrolls as ds, game, guestmem, ravlog, ring
from test_defilerscrolls import creature
from test_dicelog import FakeGuest, far, CREATURES, ITEMS, ITEM_TYPES, LOAD_SEG


class DefilerRetryTests(unittest.TestCase):
    def test_shattered_lands(self):
        self.check_fight(game.GameData, 258)

    def test_wake(self):
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.check_fight(ravlog.RavGameData, 369)

    def check_fight(self, game_type, obj):
        for failure in ("item", "head", None):
            with self.subTest(failure=failure):
                self.check_drop(game_type, obj, failure)

    def check_drop(self, game_type, obj, failure):
        guest = FakeGuest()
        gd = game_type(guest, LOAD_SEG + game.DGROUP)
        base = gd.ds * 16
        for offset, address in ((game.CREATURES_PTR, CREATURES), (game.ITEMS_PTR, ITEMS),
                                (game.ITEM_TYPES_PTR, ITEM_TYPES)):
            guest.write(base + offset, far(address))
        rec = bytearray(creature(b"Defiler", obj=obj))
        for offset, value in zip(game.CREATURE_ITEM_LISTS, (game.NO_ITEM, game.NO_ITEM, 451)):
            struct.pack_into("<H", rec, offset, value)
        guest.write(CREATURES + 5 * game.CREATURE_SIZE, rec)
        head = ring.Items(gd).things + 451 * 3
        guest.write(head, struct.pack("<Bh", game.THING_ITEM, 41))
        guest.write(base + ring.FREE_ITEMS, struct.pack("<H", 60))
        for i in [41, *range(60, 82)]:
            nxt = i + 1 if 60 <= i < 81 else game.NO_ITEM
            guest.write(ITEMS + i * game.ITEM_SIZE + game.ITEM_NEXT, struct.pack("<H", nxt))
        gd.in_combat = lambda: True
        gd.combatants = lambda: {0x35: 5}
        gd.region = lambda: 1
        gd.spell_level = lambda n: 1 if n == 9 else 0
        gd.spell_name = lambda n: "Shield"
        watcher = ds.DefilerScrolls()
        roll = Mock(return_value=1)
        choose = Mock(return_value=9)
        write = guest.write

        def refuse(at, data):
            if at == (head if failure == "head" else ITEMS + 60 * game.ITEM_SIZE):
                raise guestmem.WriteRefused("scroll")
            write(at, data)

        if failure:
            with patch.object(guest, "write", refuse), self.assertRaises(guestmem.WriteRefused):
                watcher.watch(gd, False, roll, choose)
            self.assertEqual(ring.Items(gd).word(ring.FREE_ITEMS), 60)
            self.assertEqual(ring.Items(gd).thing(451), (game.THING_ITEM, 41))
        for _ in range(2):
            watcher.watch(gd, False, roll, choose)
        roll.assert_called_once()
        choose.assert_called_once()
        self.assertEqual(watcher.given, [("Defiler", "Shield")])
        it = ring.Items(gd)
        self.assertEqual([i for i, _ in it.chain(451)], [60, 41])
        self.assertTrue(ds.is_ours(it.item(60)))
        self.assertEqual(it.word(ring.FREE_ITEMS), 61)
