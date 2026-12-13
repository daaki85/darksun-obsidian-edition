"""The offline quest list retains the last flags read before either process exits: Codex's #735
(the finding #734)."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import dicelog, journal, quests, ravlog

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer


@unittest.skipIf(viewer is None, "needs tkinter")
class FinalSnapshotTests(unittest.TestCase):
    def check_snapshot(self, game, logger, flag, end_session):
        with tempfile.TemporaryDirectory() as folder:
            view = object.__new__(viewer.Viewer)
            view.root = Mock()
            view.journal = journal.Journal(str(Path(folder, "journal.jsonl")))
            view.journal.head = 0
            view.dice = object.__new__(logger)
            view.dice.journal = view.journal
            view.dice.rand_addr = 1234
            view.dice._stats_stop = Mock()
            view.dice._stats_thread = view.dice._wheel = None
            view._quests_kept = (None, None, 0.0)
            flags = bytearray(quests.FLAG_BYTES)
            old = quests.State(flags)
            flags[flag // 8] |= 1 << (flag % 8)
            new = quests.State(flags)
            path = quests.snapshot_path(view.journal.path)
            with patch.object(quests, "GAME", game), patch.object(viewer.time, "monotonic", return_value=10):
                view.dice.quest_state = old
                view._quests_keep()
                view.dice.quest_state = new
                view._quests_keep()
                self.assertEqual(quests.load_snapshot(path), (0, old, game))
                with patch.object(viewer.launch, "release_game"):
                    end_session(view)
            saved_head, reading, saved_game = quests.load_snapshot(path)
            self.assertEqual((saved_head, saved_game), (0, game))
            self.assertTrue(reading.flag(flag), f"offline snapshot lost flag {flag}")

    def test_loader_close(self):
        for game, logger, flag in ((quests.SL, dicelog.DiceLog, 527), (quests.WOTR, ravlog.RavDiceLog, 337)):
            with self.subTest(game=game):
                self.check_snapshot(game, logger, flag, viewer.Viewer.close)

    def test_game_exit_while_loader_remains_open(self):
        def exit_game(view):
            view.dosbox = Mock(returncode=0)
            view.dosbox.poll.return_value = 0
            view._building_other = False
            view.guest = SimpleNamespace(proc=Mock(by_file=True), refused=[])
            view.status, view.dice_status = Mock(), Mock()
            view._append_dice, view._start_state = Mock(), Mock()
            with patch.object(viewer.launch, "game_end_note", return_value=""):
                view._dosbox_closed()
            self.assertIsNone(view.dice)

        for game, logger, flag in ((quests.SL, dicelog.DiceLog, 527), (quests.WOTR, ravlog.RavDiceLog, 337)):
            with self.subTest(game=game):
                self.check_snapshot(game, logger, flag, exit_game)
