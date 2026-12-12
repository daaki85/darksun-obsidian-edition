import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import journal

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer


@unittest.skipIf(viewer is None, "needs tkinter")
class JournalSpeakerFilterTests(unittest.TestCase):
    def test_filter_finds_the_speaker_name_shown_above_the_talk(self):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.dice = Mock()
        view.dice.speaker.return_value = "Seneca"
        view.journal = Mock()
        view.journal.changed = 1
        view.journal.shown.return_value = [
            journal.Entry(id=1, portrait=7, speaker="Portrait 7", text="Welcome."),
            journal.Entry(id=2, parent=1, kind=journal.CHOSEN, text="Good day."),
        ]
        view.journal_kind, view.journal_wanted = Mock(), Mock()
        view.journal_kind.get.return_value = "Talk"
        view.journal_wanted.get.side_effect = ["", "sEnEcA"]
        view.journal_count = Mock()
        view.journal_text = Mock()
        view._journal_drawn = None
        view._quests_keep = Mock()
        for query in ("unfiltered", "visible name"):
            with self.subTest(query=query):
                view.journal_text.insert.reset_mock()
                view._journal_tick()
                text = "".join(call.args[1] for call in view.journal_text.insert.call_args_list)
                for expected in ("Seneca", "Welcome.", "Good day."):
                    self.assertIn(expected, text)
