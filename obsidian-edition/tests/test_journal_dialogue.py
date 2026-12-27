"""The Journal tab holds what the Dialogue tab showed before it was folded in (Daaki's ask, 2026-12-16): each talk
with its speaker's portrait (Wake of the Ravager's faces from its own files) and the name tagged for a right-click,
Name speaker's latest portrait, the freeze and crash reports' dialogue, and, with the journal switched off, this
session's talk under a note. Needs tkinter and a display (else skipped)."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import art, journal, speakers, textlog  # noqa: E402

try:
    import tkinter as tk
    from dsloader import viewer
except ImportError:  # no tkinter in this Python
    viewer = None


def talk(portrait, text, replies=(), chosen=""):
    return textlog.DialogueEntry(portrait=portrait, text=text, replies=list(replies), chosen=chosen)


@unittest.skipIf(viewer is None, "needs tkinter")
class JournalDialogueTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)

    def view(self, kept=True, face=((255, 0, 0),)):
        from collections import deque
        view = object.__new__(viewer.Viewer)
        view.root = self.root
        view.dice = mock.Mock()
        view.dice.area.return_value = None
        view.dice.speaker.side_effect = lambda p, area=None, said=None: {5: "Kurzak"}.get(p, f"Portrait {p}")
        view.art = mock.Mock()
        view.art.portrait.return_value = [list(face)] if face else None
        view._images = {}
        view._session_talk, view._session_said, view._last_portrait = deque(maxlen=10), 0, None
        view.journal_text = tk.Text(self.root)
        view.journal_kind = tk.StringVar(self.root, viewer.JOURNAL_SHOWS[0][0])
        view.journal_wanted = tk.StringVar(self.root)
        view.journal_count = tk.StringVar(self.root)
        view.keep_journal = tk.BooleanVar(self.root, kept)
        view.journal = mock.Mock()
        view.journal.changed = 1
        view.journal.shown.return_value = []
        view.journal.take_added.return_value = []
        view._journal_drawn, view._journal_place = None, (None, None)
        view._quests_keep = mock.Mock()
        view.dice.speaker_names = {}
        view._following = {view.journal_text: True}
        view._journal_names([])
        return view

    def test_a_talk_shows_its_portrait_and_a_name_to_right_click(self):
        view = self.view()
        view._journal_insert([journal.Entry(kind=journal.TALK, portrait=5, text="To the arena!", replies=["Yes"])])
        text = view.journal_text
        self.assertEqual(len(text.image_names()), 1)
        ranges = text.tag_ranges("portrait 5")
        self.assertEqual(text.get(ranges[0], ranges[1]), "Kurzak\n")
        self.assertIn("speaker", text.tag_names(ranges[0]))
        view.dice.speaker.side_effect = lambda p, area=None, said=None: "Kurzak the guard"
        view._rename_portrait(5)
        ranges = text.tag_ranges("portrait 5")
        self.assertEqual(text.get(ranges[0], ranges[1]), "Kurzak the guard\n")
        self.assertIn("To the arena!", text.get("1.0", "end"))

    def test_without_the_games_art_the_name_alone(self):
        view = self.view(face=None)
        view._journal_insert([journal.Entry(kind=journal.TALK, portrait=5, text="Halt!")])
        self.assertFalse(view.journal_text.image_names())
        self.assertIn("Kurzak", view.journal_text.get("1.0", "end"))

    def test_the_sessions_talk_feeds_the_reports_and_name_speaker(self):
        view = self.view()
        view._append_dialogue([talk(5, "Halt!", ["Who are you?", "Goodbye."]), talk(None, "", chosen="Goodbye.")])
        self.assertEqual(view._last_portrait, 5)
        said = view._dialogue_text()
        self.assertIn("Kurzak", said)
        self.assertIn("1. Who are you?", said)
        self.assertIn("You chose: Goodbye.", said)

    def test_with_the_journal_off_the_tab_shows_this_sessions_talk(self):
        view = self.view(kept=False)
        view._journal_tick()
        self.assertIn(viewer.JOURNAL_NOT_KEPT, view.journal_text.get("1.0", "end"))
        view._append_dialogue([talk(5, "To the arena!")])
        view._journal_tick()
        shown = view.journal_text.get("1.0", "end")
        self.assertIn("To the arena!", shown)
        self.assertIn("Kurzak", shown)
        view.journal.shown.assert_not_called()  # (the file's journal isn't what is shown)

    def test_a_sequel_face_comes_from_its_own_files(self):
        view = self.view()
        with mock.patch.object(art, "sequel_portrait", return_value=[[(1, 2, 3)] * 72] * 72) as face, \
                mock.patch("dsloader.wotrart.find_resources", return_value="RAV/RESOURCE.GFF"):
            image = view._portrait_image(speakers.RAV_PORTRAITS + 18)
        face.assert_called_once_with("RAV/RESOURCE.GFF", 18)
        self.assertEqual(image.width(), 72 * max(1, round(viewer.theme.scale())))
        view.art.portrait.assert_not_called()


class SequelPortraitTests(unittest.TestCase):
    def test_none_without_the_files(self):
        self.assertIsNone(art.sequel_portrait(None, 18))
        self.assertIsNone(art.sequel_portrait("/no/such/RESOURCE.GFF", 18))

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "needs Wake of the Ravager's files (DSUN_WOTR)")
    def test_a_face_from_the_sequels_files(self):
        from dsloader import wotrart
        resources = wotrart.resources_in(os.environ["DSUN_WOTR"])
        face = art.sequel_portrait(resources, 18)  # (Uhubito's)
        self.assertEqual((len(face), len(face[0])), (72, 72))
        self.assertGreater(len({c for row in face for c in row}), 20)


if __name__ == "__main__":
    unittest.main()
