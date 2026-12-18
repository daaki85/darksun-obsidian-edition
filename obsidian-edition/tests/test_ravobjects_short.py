"""Issue #1064: the potion of free action's rebuild (ravobjects.free_action_potion) leaves an altered or short
OBJEX.GFF alone: no template record, or a price under two bytes, makes nothing (no game data needed)."""

import struct
import unittest

from dsloader import dataitems, ravobjects as ro


def rdff(item: bytes) -> bytes:
    """An RDFF chunk of one item record ITEM and its end."""
    rec = dataitems.Record(dataitems.FIRST, 0, dataitems.ITEM, 0, dataitems.FIRST_FLAGS, item)
    return dataitems.chunk([rec], bytes([dataitems.END]) + bytes(dataitems.HEADER.size - 1))


def potion(number: int, price: bytes = b"\xb0\x00", size: int = 23) -> bytes:
    item = bytearray(size)
    struct.pack_into("<h", item, 0, -number)
    item[6:6 + len(price)] = price
    return bytes(item)


def chunks(template: bytes, bravery: bytes) -> dict:
    return {("RDFF", ro.POTION_TEMPLATE): template, ("RDFF", ro.BRAVERY_POTION): bravery,
            ("OJFF", ro.POTION_TEMPLATE): b"icon"}


class FreeActionShortFiles(unittest.TestCase):
    def test_whole_files_make_the_potion(self):
        made = ro.free_action_potion(chunks(rdff(potion(ro.POTION_TEMPLATE)), rdff(potion(ro.BRAVERY_POTION))))
        item = dataitems.records(made[("RDFF", ro.FREE_ACTION_POTION)])[0][0].data
        self.assertEqual(len(item), 23)
        self.assertEqual(item[6:8], b"\xb0\x00")
        self.assertEqual(struct.unpack_from("<H", item, 0x10)[0], ro.FREE_ACTION_POWER)

    def test_template_with_only_its_end(self):
        end_only = bytes([dataitems.END]) + bytes(dataitems.HEADER.size - 1)
        self.assertEqual(ro.free_action_potion(chunks(end_only, rdff(potion(ro.BRAVERY_POTION)))), {})

    def test_short_price(self):
        for size in (6, 7):
            with self.subTest(size=size):
                bravery = rdff(potion(ro.BRAVERY_POTION, price=b"", size=size))
                self.assertEqual(ro.free_action_potion(chunks(rdff(potion(ro.POTION_TEMPLATE)), bravery)), {})


if __name__ == "__main__":
    unittest.main()
