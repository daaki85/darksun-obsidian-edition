"""A failed guest read preserves the saved baseline for a later CLI retry."""
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from dsloader import __main__ as cli
from dsloader.search import SearchSession


class SnapshotRetryTests(unittest.TestCase):
    def test_failed_read_preserves_search_for_retry(self):
        guest = Mock()
        guest.snapshot.side_effect = [bytes((7, 7)), OSError("guest read failed"), bytes((6, 7))]
        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "search.json"
            with patch.object(cli, "connect", return_value=guest), patch.object(cli, "SEARCH_FILE", saved):
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(cli.main(["search", "u8", "7"]), 0)
                    self.assertEqual(SearchSession.load(saved).candidates, {0: 7, 1: 7})
                    original = saved.read_bytes()
                    self.assertEqual(cli.main(["next", "decreased"]), 1)
                    self.assertIn("guest read failed", errors.getvalue())
                    self.assertEqual(saved.read_bytes(), original)
                    self.assertEqual(cli.main(["next", "decreased"]), 0)
                    self.assertEqual(SearchSession.load(saved).candidates, {0: 6})
