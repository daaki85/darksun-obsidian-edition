"""Closing the Loader, or a game that restarts in the same DOSBox, keeps the game's last quest reading
before the dice log lets go of the game (detach forgets the reading): Codex's #730, and the restart
the 2026-12-12 audit found. The reading kept (the offline quest list's) holds the last flags read before
either process exits, in either game (Codex's #735, the finding #734), and the same reading in the other
game is written again (#741)."""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import dicelog, gamereports, journal, quests, ravlog

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer


@unittest.skipIf(viewer is None, "needs tkinter")
class CloseKeepsQuestsTests(unittest.TestCase):
    def test_quests_kept_before_detach(self):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.dice = Mock()
        view.journal = Mock()
        view.root = Mock()
        attached = {"now": True}
        view.dice.detach.side_effect = lambda: attached.update(now=False)
        seen = []
        view._quests_keep = Mock(side_effect=lambda now=False: seen.append(attached["now"]))
        with patch.object(viewer.launch, "release_game"):
            view.close()
        self.assertEqual(seen, [True])
        view.dice.detach.assert_called_once_with()
        view.journal.close.assert_called_once_with()
        view.root.destroy.assert_called_once_with()

    def test_close_goes_on_when_keeping_fails(self):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.dice, view.journal, view.root = Mock(), Mock(), Mock()
        view._quests_keep = Mock(side_effect=OSError("held"))
        with patch.object(viewer.launch, "release_game") as release:
            view.close()
        view.dice.detach.assert_called_once_with()
        release.assert_called_once_with()
        view.root.destroy.assert_called_once_with()

    def test_restart_keeps_the_reading_before_detach(self):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.guest = Mock()
        view.dice = Mock(attached=True)
        view.dice.still_patched.return_value = False
        view.next_try = 0
        view.dice_status = Mock()
        attached = {"now": True}
        view.dice.detach.side_effect = lambda: attached.update(now=False)
        seen = []
        view._quests_keep = Mock(side_effect=lambda now=False: seen.append((now, attached["now"])))
        view._dice_step()
        self.assertEqual(seen, [(True, True)])
        view.dice.detach.assert_called_once_with()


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
            with patch.object(gamereports, "game_end_note", return_value=""):
                view._dosbox_closed()
            self.assertIsNone(view.dice)

        for game, logger, flag in ((quests.SL, dicelog.DiceLog, 527), (quests.WOTR, ravlog.RavDiceLog, 337)):
            with self.subTest(game=game):
                self.check_snapshot(game, logger, flag, exit_game)


@unittest.skipIf(viewer is None, "needs tkinter")
class QuestSnapshotGameTests(unittest.TestCase):
    def test_the_same_reading_in_the_other_game_is_written(self):  # #741
        for first, then in ((quests.SL, quests.WOTR), (quests.WOTR, quests.SL)):
            with self.subTest(first=first), tempfile.TemporaryDirectory() as folder:
                view = viewer.Viewer.__new__(viewer.Viewer)
                view.journal = journal.Journal(str(Path(folder, "journal.jsonl")))
                view.journal.head = 0
                flags = bytearray(quests.FLAG_BYTES)
                flags[337 // 8] |= 1 << (337 % 8)
                view.dice = SimpleNamespace(attached=True, quest_state=quests.State(bytes(flags)))
                view._quests_kept = (None, None, 0.0)
                path = quests.snapshot_path(view.journal.path)
                with patch.object(quests, "GAME", first):
                    view._quests_keep(now=True)
                self.assertEqual(quests.load_snapshot(path)[2], first)
                with patch.object(quests, "GAME", then):
                    view._quests_keep(now=True)
                self.assertEqual(quests.load_snapshot(path)[2], then)


if __name__ == "__main__":
    unittest.main()
