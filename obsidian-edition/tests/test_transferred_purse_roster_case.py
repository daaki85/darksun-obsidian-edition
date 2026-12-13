"""The ceramics pass reads the roster using the filename preserved by transfer."""
import unittest
from pathlib import Path

from dsloader import ravtransfer
import test_ravlog


class TransferredPurseTests(unittest.TestCase):
    def test_roster_spelling(self):
        for spelling in ("CHARSAVE.GFF", "charsave.gff"):
            with self.subTest(roster=spelling):
                fixture = test_ravlog.CeramicsPassTests()
                fixture.setUp()
                try:
                    folder = Path(fixture.dir.name)
                    if spelling != ravtransfer.ROSTER:
                        (folder / ravtransfer.ROSTER).rename(folder / spelling)
                    fixture.run_pass()
                    self.assertEqual(fixture.money(), 1001)
                finally:
                    fixture.tearDown()
                    fixture.dir.cleanup()
