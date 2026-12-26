"""Migration must leave other items and shared inventory links intact."""
import struct
import unittest

from dsloader import game, names, ring, tools
from test_ring import ITEMS, THINGS, arena


class NameMigrationTests(unittest.TestCase):
    def test_nested_tools_with_two_paths_and_a_cycle(self):
        log = arena()
        memory = log.guest.mem
        for obj, item in ((300, 70), (301, 71), (302, 71)):
            struct.pack_into("<Bh", memory, THINGS + obj * 3, game.THING_ITEM, item)
        for item, contents in ((70, 301), (71, 300)):
            record = bytearray(tools.ITEM)
            struct.pack_into("<H", record, ring.ITEM_CONTENTS, contents)
            struct.pack_into("<H", record, game.ITEM_NAME, 0x60)
            struct.pack_into("<h", record, game.ITEM_NEXT, game.NO_ITEM)
            if item == 70:
                # Same old name, different picture. Leave this container alone.
                struct.pack_into("<H", record, 0, 0)
            start = ITEMS + item * game.ITEM_SIZE
            memory[start:start + game.ITEM_SIZE] = record
        expected = bytearray(memory)
        struct.pack_into("<H", expected, ITEMS + 71 * game.ITEM_SIZE + game.ITEM_NAME, names.TOOLS)
        self.assertEqual(names.migrate(log.game), 1)
        self.assertEqual(names.migrate(log.game), 0)
        self.assertTrue(memory == expected, "migration changed unrelated bytes")
