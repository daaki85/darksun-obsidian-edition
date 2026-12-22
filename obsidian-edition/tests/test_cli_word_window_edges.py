"""A ranged word search only returns complete values inside the selected bytes."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from dsloader import __main__ as cli
from dsloader.search import SearchSession


class WordWindowTests(unittest.TestCase):
    def test_complete_words_in_clipped_windows(self):
        guest = Mock()
        guest.snapshot.return_value = b"\xff" * 5
        for center, radius, addresses in [(2, 0, []), (2, 1, [1, 2]), (0, 1, [0]), (4, 1, [3])]:
            with self.subTest(center=center, radius=radius), tempfile.TemporaryDirectory() as folder:
                saved = Path(folder) / "session.json"
                with patch.object(cli, "connect", return_value=guest), patch.object(cli, "SEARCH_FILE", saved):
                    with redirect_stdout(io.StringIO()):
                        status = cli.main(["search", "u16", "65535", "--near", str(center), "--range", str(radius)])
                self.assertEqual(status, 0)
                self.assertEqual(list(SearchSession.load(saved).candidates), addresses)
