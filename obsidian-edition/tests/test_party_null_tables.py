"""game.party_records gives no address from a table whose pointer reads null (Codex's #839): the low memory
under it was read as the party, with false names and stats in All fields, in both games."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, ravager  # noqa: E402

DS = 0x1000


class Ram:
    def __init__(self):
        self.data = bytearray(0x50000)

    def read(self, addr, size):
        return bytes(self.data[addr:addr + size])

    def pointer(self, offset, address):
        struct.pack_into("<HH", self.data, DS * 16 + offset, address & 0xF, address >> 4)

    def creature(self, at, name, sheet_index):
        self.data[at + game.CREATURE_NAME] = ord(name[0])
        struct.pack_into("<H", self.data, at + game.CREATURE_SHEET_INDEX, sheet_index)


class NullTableTests(unittest.TestCase):
    def each_game(self, check):
        for label, sizes in (("Shattered Lands", {"CREATURE_SIZE": game.CREATURE_SIZE}),
                             ("Wake of the Ravager", {"CREATURE_SIZE": ravager.CREATURE_SIZE,
                                                      "SHEET_SIZE": ravager.SHEET_SIZE})):
            with self.subTest(game=label), mock.patch.multiple(game, **sizes):
                check()

    def test_a_null_sheet_table_gives_no_sheet(self):
        def check():
            ram = Ram()
            ram.pointer(game.CREATURES_PTR, 0x20000)
            ram.creature(0x20000, "Gerakis", 2)
            ram.pointer(game.SHEETS_PTR, 0x30000)
            self.assertEqual(game.party_records(ram, DS)[0], (0x20000, 0x30000 + 2 * game.SHEET_SIZE))
            ram.pointer(game.SHEETS_PTR, 0)
            self.assertEqual(game.party_records(ram, DS)[0], (0x20000, None))
        self.each_game(check)

    def test_a_null_creature_table_gives_an_empty_party(self):
        def check():
            ram = Ram()
            ram.pointer(game.SHEETS_PTR, 0x30000)
            ram.creature(game.CREATURE_SIZE, "Bogus!", 0)  # (one stride from address 0: low memory)
            ram.pointer(game.CREATURES_PTR, 0)
            self.assertEqual(game.party_records(ram, DS), [(None, None)] * game.PARTY_SIZE)
        self.each_game(check)


if __name__ == "__main__":
    unittest.main()
