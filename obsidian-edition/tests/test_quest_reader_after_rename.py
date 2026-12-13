"""A change in Dialogue keeps the reader's place in an unchanged Quests list."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import quests

try:
    import tkinter as tk  # (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer


@unittest.skipIf(viewer is None, "needs tkinter")
class QuestReaderTests(unittest.TestCase):
    def test_renaming_a_speaker_keeps_the_same_quest_visible(self):
        try:
            root = tk.Tk()
        except tk.TclError:  # (no display)
            self.skipTest("needs a display")
        self.addCleanup(root.destroy)
        view = object.__new__(viewer.Viewer)
        view.root = root
        view.journal_text = tk.Text(root, height=5)
        view.journal_text.pack()
        view.talk_text = tk.Text(root)
        view.journal_kind = tk.StringVar(root, viewer.JOURNAL_QUESTS)
        view.journal_wanted = tk.StringVar(root)
        view.journal_count = tk.StringVar(root)
        view._following = {view.journal_text: False}
        view.journal = Mock()
        view.journal.shown.return_value = []
        view._quests_keep = Mock()
        state = quests.State(bytes([255]) * quests.FLAG_BYTES)
        for game, portrait in ((quests.SL, 6), (quests.WOTR, 10054)):
            with self.subTest(game=game):
                view._journal_drawn = None
                view._quests_reading = Mock(return_value=(state, "", game))
                view._journal_tick()
                root.update()
                view.journal_text.yview("12.0")
                before = view.journal_text.index("@0,0")
                self.assertNotEqual(before, "1.0")
                view._speaker_renamed(portrait)
                root.update()
                self.assertEqual(view.journal_text.index("@0,0"), before)
