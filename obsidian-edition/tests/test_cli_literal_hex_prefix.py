"""The find-text command accepts literal text, including the Memory tab's prefix."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from dsloader import __main__ as cli
from dsloader.guestmem import GuestMemory
from test_guestmem import FakeProcess


class LiteralPrefixTests(unittest.TestCase):
    def test_search_literal_prefix_and_byte_spelling(self):
        sample = b"hex:ABAB HEX:41"
        proc = FakeProcess(len(sample))
        proc.write(0, sample)
        guest = GuestMemory(proc, 0, len(sample))
        cases = [
            ("hex:", [], [0, 9]),
            ("hex:41", [], [9]),
            ("hex:41", ["--case-sensitive"], []),
            ("HEX:41", ["--case-sensitive"], [9]),
            ("AB", [], [4, 6]),
        ]
        for query, options, addresses in cases:
            with self.subTest(query=query, options=options):
                output = io.StringIO()
                with patch.object(cli, "connect", return_value=guest), redirect_stdout(output):
                    self.assertEqual(cli.main(["find-text", query, "--context", "0", *options]), 0)
                hits = [int(line[3:], 16) for line in output.getvalue().splitlines()
                        if line.startswith("== ")]
                self.assertEqual(hits, addresses)
