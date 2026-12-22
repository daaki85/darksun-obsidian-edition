"""A refused write during a manual monster update should be recoverable on the next pass."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, monsters
from dsloader.guestmem import WriteRefused
from test_dicelog import CREATURES, SHEETS, make_game


class MonsterRetryTests(unittest.TestCase):
    def setUp(self):
        self.log = make_game()
        self.gd = self.log.game
        self.gd.combatants = lambda: {20: 5}
        self.creature = CREATURES + 5 * game.CREATURE_SIZE
        self.sheet = SHEETS + 9 * game.SHEET_SIZE
        self.memory = self.log.guest.mem
        self.memory[self.creature + game.CREATURE_NAME:self.creature + game.CREATURE_NAME + 5] = b"Tari\0"
        struct.pack_into("<H", self.memory, self.creature + game.CREATURE_SHEET_INDEX, 9)
        self.memory[self.sheet + game.SHEET_RACE] = 1
        self.fields = (self.creature + monsters.CREATURE_KIND, self.creature + 0x1F,
                       self.sheet + 0x24, self.sheet + 0x27, self.sheet + 0x31)
        self.stock = (0, 18, 2, 10, 2)
        self.manual = (40, 17, 3, 6, 3)

    def install(self, values):
        struct.pack_into("<H", self.memory, self.fields[0], values[0])
        for at, value in zip(self.fields[1:], values[1:]):
            self.memory[at] = value

    def values(self):
        kind, = struct.unpack_from("<H", self.memory, self.fields[0])
        return (kind, *(self.memory[at] for at in self.fields[1:]))

    def test_retry_in_both_directions(self):
        for manual in (True, False):
            before, after = (self.stock, self.manual) if manual else (self.manual, self.stock)
            for field in self.fields:
                with self.subTest(manual=manual, refused=field):
                    self.install(before)
                    write = self.log.guest.write

                    def refuse(at, data):
                        if at == field:
                            raise WriteRefused("temporarily unavailable")
                        write(at, data)

                    with mock.patch.object(self.log.guest, "write", side_effect=refuse):
                        self.log._step(lambda: monsters.mend(self.gd, manual), quiet=True)
                    monsters.mend(self.gd, manual)
                    self.assertEqual(self.values(), after)
                    self.assertEqual(monsters.mend(self.gd, manual), [])

    def test_unrelated_custom_thac0_is_preserved(self):
        custom = (0, 15, 2, 10, 2)
        self.install(custom)
        self.assertEqual(monsters.mend(self.gd, True), [])
        self.assertEqual(self.values(), custom)
