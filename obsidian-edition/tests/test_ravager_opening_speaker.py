"""The fallback for Ravager's shared face 54 includes its opening-scene speaker."""
import sys
from pathlib import Path

import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader.ravlog import RavDiceLog
from dsloader.speakers import RAV_PORTRAITS


class OpeningSpeakerTests(unittest.TestCase):
    def test_tyr_opening_names_kael_before_the_loader_learns_a_name(self):
        log = object.__new__(RavDiceLog)
        log.speaker_names = {}
        log.learned_speakers = {}
        self.assertIn("Kael", log.speaker(RAV_PORTRAITS + 54))
