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
class FilteredJournalScrollTests(unittest.TestCase):
    def test_unrelated_message_keeps_reader_on_an_earlier_talk(self):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.dice = None
        view.journal_kind = Mock()
        view.journal_kind.get.return_value = "Talk"
        view.journal_wanted = Mock()
        view.journal_wanted.get.return_value = ""
        view.journal_count = Mock()
        view.journal_text = Mock()
        view._following = {view.journal_text: False}
        view._quests_keep = Mock()
        view._journal_insert = Mock()
        view.journal = Mock()
        view.journal.changed = 0
        view._journal_drawn = (0, "Talk", "")
        talks = [journal.Entry(id=i, text=f"Conversation {i}") for i in range(1, 41)]
        message = journal.Entry(id=41, kind=journal.MESSAGE, text="Unrelated message")
        view.journal.take_added.side_effect = [[message], []]
        view.journal.shown.return_value = talks + [message]
        view._journal_tick()
        self.assertNotIn(unittest.mock.call("end"), view.journal_text.see.call_args_list)
