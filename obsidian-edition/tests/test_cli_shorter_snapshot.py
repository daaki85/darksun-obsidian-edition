"""Narrow a persisted word search after the visible guest memory shrinks."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from dsloader import __main__ as cli
from dsloader.search import SearchSession


class ShorterSnapshotTests(unittest.TestCase):
    def test_keep_last_complete_word(self):
        guest = Mock()
        guest.snapshot.side_effect = [bytes.fromhex("34123412"), bytes.fromhex("341234")]
        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "search.json"
            with patch.object(cli, "connect", return_value=guest), patch.object(cli, "SEARCH_FILE", saved), redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["search", "u16", "0x1234"]), 0)
                self.assertEqual(SearchSession.load(saved).candidates, {0: 0x1234, 2: 0x1234})
                self.assertEqual(cli.main(["next", "unchanged"]), 0)
                self.assertEqual(SearchSession.load(saved).candidates, {0: 0x1234})
