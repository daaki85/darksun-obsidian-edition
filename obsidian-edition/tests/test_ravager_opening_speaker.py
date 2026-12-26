"""Wake of the Ravager's opening talk is Bakula's: Arslan names her (script 131), and the face is hers alone."""
import sys
from pathlib import Path

import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import textlog
from dsloader.ravlog import RavDiceLog
from dsloader.speakers import RAV_PORTRAITS

FACE = RAV_PORTRAITS + 54


class OpeningSpeakerTests(unittest.TestCase):
    def setUp(self):
        self.log = object.__new__(RavDiceLog)
        self.log.speaker_names, self.log.learned_speakers, self.log._new_speakers = {}, {}, {}
        self.log._talk = {"portraits": {FACE}, "with": "Draxan", "replies": True, "near": True, "seen": True}

    def test_tyr_opening_names_bakula(self):
        self.assertEqual(self.log.speaker(FACE), "Bakula")

    def test_the_ambush_beside_her_teaches_no_name(self):
        """The talk's script is started on one of the Draxans about to attack: the Journal headed her words
        "Draxan" (played, 2026-12-26), and a name learned so by an earlier version is not used either."""
        self.log.area = lambda: 50
        self.log._follow_talk(textlog.TextRecord(textlog.KIND_TEXT, 0, 0, "CLOSE"))
        self.assertEqual((self.log.learned_speakers, self.log._new_speakers), ({}, {}))
        self.log.learned_speakers = {FACE: "Draxan"}
        self.assertEqual(self.log.speaker(FACE), "Bakula")

    def test_a_name_the_player_gave_stays(self):
        self.log.speaker_names = {FACE: "The preserver"}
        self.assertEqual(self.log.speaker(FACE), "The preserver")


if __name__ == "__main__":
    unittest.main()
