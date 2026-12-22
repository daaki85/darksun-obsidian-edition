"""Codex's #895: a kind-2 (8-bit) script text of the full 299 bytes left its 03h to be read as
the next command, and a 300-byte one was taken as text."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gpl
from test_gpl import FIELDS, packed


def kind2(payload: bytes) -> bytes:
    return bytes([0x23, 0x02]) + payload + bytes([0x03])


class KindTwoEndTests(unittest.TestCase):
    def test_full_length_then_next_command(self):
        for n in (1, 298, 299):
            with self.subTest(n=n):
                text = b"A" * n
                first, second = gpl.decode(kind2(text) + bytes([0x23]) + packed("Next."), FIELDS)
                self.assertEqual(list(gpl.strings(first)), ["A" * n])
                self.assertEqual(second.code, 0x23)
                self.assertEqual(list(gpl.strings(second)), ["Next."])

    def test_longer_text_refused(self):
        with self.assertRaises(gpl.ScriptError):
            gpl.decode(kind2(b"A" * 300), FIELDS)

    def test_no_end_refused(self):
        with self.assertRaises(gpl.ScriptError):
            gpl.decode(bytes([0x23, 0x02]) + b"A" * 50, FIELDS)


if __name__ == "__main__":
    unittest.main()
