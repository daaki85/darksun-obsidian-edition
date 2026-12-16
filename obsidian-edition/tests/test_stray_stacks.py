"""Returning spell arrows should find room in a split stack even in a full pack."""
import struct
import unittest
from unittest import mock

from dsloader import game, pickpocket, ravarrows, ravlog, ring, spellarrows, weaponchoice
from test_dicelog import CREATURES, ITEMS
from test_ring import arena


class StrayStacks(unittest.TestCase):
    def test_split_stack(self):
        for sequel in (False, True):
            for first, second in ((20, 4), (4, 20)):
                with self.subTest(sequel=sequel, first=first):
                    if sequel:
                        ravlog.apply_layout()
                    try:
                        self.check_return(sequel, first, second)
                    finally:
                        if sequel:
                            ravlog.restore_layout()

    def check_return(self, sequel, first, second):
        log = arena()
        gd, memory = log.game, log.guest.mem
        module = ravarrows if sequel else spellarrows
        chill = 1 if sequel else spellarrows.ARROWS[1]

        def pack(member, start, counts):
            thing = 401 + member
            struct.pack_into("<H", memory, CREATURES + member * game.CREATURE_SIZE + 12, thing)
            struct.pack_into("<BH", memory, ring.Items(gd).things + thing * 3, game.THING_ITEM, start)
            for n, count in enumerate(counts):
                rec = bytearray(module.arrows_item(chill, count) if count else bytes(game.ITEM_SIZE))
                rec[game.ITEM_SLOT] = pickpocket.BACKPACK[n]
                link = start + n + 1 if n + 1 < len(counts) else game.NO_ITEM
                struct.pack_into("<H", rec, game.ITEM_NEXT, link)
                at = ITEMS + (start + n) * game.ITEM_SIZE
                memory[at:at + game.ITEM_SIZE] = rec

        pack(0, 80, [first, second] + [0] * (len(pickpocket.BACKPACK) - 2))
        pack(1, 100, [5])

        def counts(member):
            return [struct.unpack_from("<H", rec, weaponchoice.ITEM_COUNT)[0]
                    for _, rec, _ in gd._worn(member) if rec[game.ITEM_SLOT] in (14, 15)]

        self.assertEqual(counts(0), [first, second])
        self.assertEqual(counts(1), [5])
        with mock.patch.object(spellarrows, "is_spellarcher", side_effect=lambda gd, m: m == 0), \
                mock.patch.object(gd, "in_combat", return_value=False), \
                mock.patch.object(module, "map_screen_off" if sequel else "inventory_up", return_value=False):
            module.return_strays(gd)
        self.assertEqual(sorted(counts(0)), [9, 20])
        self.assertEqual(counts(1), [])
