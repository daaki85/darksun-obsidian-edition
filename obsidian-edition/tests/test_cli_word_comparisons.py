"""Check signed and unsigned ordering when a saved CLI search crosses a boundary."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from dsloader import __main__ as cli
from dsloader.search import SearchSession


class WordComparisonTests(unittest.TestCase):
    def check_comparison(self, before, after, kind, start, condition, expected):
        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "search.json"
            guest = Mock()
            guest.snapshot.side_effect = [before, after]
            with patch.object(cli, "connect", return_value=guest), patch.object(cli, "SEARCH_FILE", saved):
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(cli.main(["search", kind, str(start)]), 0)
                    self.assertEqual(SearchSession.load(saved).candidates, dict.fromkeys((0, 3, 6), start))
                    self.assertEqual(cli.main(["next", condition]), 0)
                self.assertEqual(SearchSession.load(saved).candidates, expected)

    def test_crossing_zero(self):
        before = bytes.fromhex("ffff 11 ffff 11 ffff")
        after = bytes.fromhex("0000 11 feff 11 ffff")
        cases = [
            ("s16", -1, "increased", {0: 0}),
            ("s16", -1, "decreased", {3: -2}),
            ("s16", -1, "unchanged", {6: -1}),
            ("u16", 65535, "increased", {}),
            ("u16", 65535, "decreased", {0: 0, 3: 65534}),
            ("u16", 65535, "unchanged", {6: 65535}),
        ]
        for case in cases:
            with self.subTest(case=case):
                self.check_comparison(before, after, *case)

    def test_crossing_the_sign_bit(self):
        before = bytes.fromhex("0080 11 0080 11 0080")
        after = bytes.fromhex("ff7f 11 0180 11 0080")
        cases = [
            ("s16", -32768, "increased", {0: 32767, 3: -32767}),
            ("s16", -32768, "decreased", {}),
            ("s16", -32768, "unchanged", {6: -32768}),
            ("u16", 32768, "increased", {3: 32769}),
            ("u16", 32768, "decreased", {0: 32767}),
            ("u16", 32768, "unchanged", {6: 32768}),
        ]
        for case in cases:
            with self.subTest(case=case):
                self.check_comparison(before, after, *case)
