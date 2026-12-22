"""The Journal tab's speakers, by the names known now. Naming a speaker (Name speaker... in the Dialogue tab)
redraws the Journal too, where it was: an entry already shown takes the new name, not only the Dialogue tab's
lines (Codex's review of #721). And the filter finds an entry by the name shown above its talk."""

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
class JournalRenameTests(unittest.TestCase):
    def view(self):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.dice = Mock()
        view.dice.speaker.return_value = "Guard"
        view.journal = Mock()
        view.journal.changed = 1
        view.journal.take_added.return_value = []
        view.journal.shown.return_value = [journal.Entry(id=1, portrait=6, speaker="Portrait 6", text="Halt!")]
        view.journal_kind, view.journal_wanted = Mock(), Mock()
        view.journal_kind.get.return_value = "Talk"
        view.journal_wanted.get.return_value = ""
        view.journal_count = Mock()
        view.journal_text = Mock()
        view.journal_text.index.return_value = "12.0"
        view._journal_drawn = None
        view._quests_keep = Mock()
        view._rename_portrait = Mock()
        view._following = {}
        return view

    def shown(self, view):
        return "".join(call.args[1] for call in view.journal_text.insert.call_args_list)

    def test_an_entry_shown_takes_the_new_name(self):
        view = self.view()
        view._journal_tick()
        self.assertIn("Guard", self.shown(view))
        view.journal_text.insert.reset_mock()
        view._journal_tick()  # (nothing new: nothing drawn again)
        self.assertEqual(self.shown(view), "")
        view.dice.speaker.return_value = "My guide"
        view._speaker_renamed(6)
        view._rename_portrait.assert_called_once_with(6)
        self.assertIn("My guide", self.shown(view))
        self.assertNotIn("Guard", self.shown(view))

    def test_a_reader_scrolled_up_keeps_the_place(self):
        view = self.view()
        view._journal_tick()
        view._following = {view.journal_text: False}
        view._speaker_renamed(6)
        view.journal_text.yview.assert_called_with("12.0")

    def test_quests_keep_the_place(self):
        """Quests shown: a speaker named anew draws them again where the reader was, not at the top (#726)."""
        view = self.view()
        view.journal_kind.get.return_value = viewer.JOURNAL_QUESTS
        view._quests_reading = Mock(return_value=({}, "", "sl"))
        made = [("open", "Find the guard")]
        with unittest.mock.patch.object(viewer.quests, "rows", return_value=(made, 1, 0)), \
                unittest.mock.patch.object(viewer.quests, "rewards_of", return_value={}), \
                unittest.mock.patch.object(viewer.quests, "count_text", return_value="1 open"):
            view._journal_tick()
            view.journal_text.see.assert_called_with("1.0")  # (first drawn: from the top)
            view.journal_text.see.reset_mock()
            view._following = {view.journal_text: True}
            view._speaker_renamed(6)
        view.journal_text.yview.assert_called_with("12.0")
        view.journal_text.see.assert_not_called()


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


if __name__ == "__main__":
    unittest.main()
