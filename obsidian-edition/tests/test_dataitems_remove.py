"""RDFF removals must preserve the remaining links, attributes and end bytes."""
import struct
import unittest

from dsloader import dataitems as d, game


def item(kind):
    data = bytearray(game.ITEM_SIZE)
    struct.pack_into("<H", data, game.ITEM_TYPE, kind)
    struct.pack_into("<H", data, game.ITEM_NAME, 100 + kind)
    data[game.ITEM_SLOT] = 255
    return bytes(data)


class RemovalTests(unittest.TestCase):
    def setUp(self):
        self.end = bytes([d.END]) + bytes(9) + b"tail"
        self.owner = d.Record(1, 0, 2, 0, 0, bytes(game.CREATURE_SIZE))
        self.inventory = d.with_items(d.chunk([self.owner], self.end),
                                      [item(n) for n in (1, 2, 3)], {1: 11, 2: 12, 3: 13})

    def test_relink_survivors(self):
        for removed in ((1,), (2,), (3,), (1, 3), (1, 2, 3)):
            with self.subTest(removed=removed):
                kept = [n for n in (1, 2, 3) if n not in removed]
                changed = d.with_items_removed(self.inventory, lambda rec: rec[game.ITEM_TYPE] in removed)
                records, end = d.records(changed)
                self.assertEqual(end, self.end)
                expected = [self.owner]
                for i, n in enumerate(kept):
                    at = 1 + 3 * i
                    expected.extend([
                        d.Record(4 if i else 2, at - 3 if i else 0, 1, 10 + n, 1 if i else 79, item(n)),
                        d.Record(3, at, 5, n, 4, b""),
                        d.Record(3, at, 3, 100 + n, 2, b""),
                    ])
                self.assertEqual(records, expected)

    def test_nested_item_is_not_a_top_level_match(self):
        records, end = d.records(self.inventory)
        records.append(d.Record(d.FIRST, 1, d.ITEM, 14, d.FIRST_FLAGS, item(4)))
        nested = d.chunk(records, end)
        self.assertEqual(d.with_items_removed(nested, lambda rec: rec == item(4)), nested)
        with self.assertRaises(ValueError):
            d.with_items_removed(nested, lambda rec: rec == item(1))
