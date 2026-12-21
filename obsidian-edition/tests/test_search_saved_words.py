"""Compare signed words with the last saved value after each reload."""
import tempfile
import unittest
from pathlib import Path

from dsloader.search import SearchSession


class SavedSearchTests(unittest.TestCase):
    def test_signed_overlapping_words_across_reloads(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            session = SearchSession.start(b"\xff" * 6, "s16", -1, lo=1, hi=5)
            self.assertEqual(session.candidates, {1: -1, 2: -1, 3: -1})
            session.save(path)
            session = SearchSession.load(path)
            session.refine(b"\xff\xff\xfe\x00\xff\xff", "increased")
            self.assertEqual(session.candidates, {2: 254})
            session.save(path)
            session = SearchSession.load(path)
            session.refine(b"\xff\xff\x01\x00", "decreased")
            self.assertEqual(session.candidates, {2: 1})
