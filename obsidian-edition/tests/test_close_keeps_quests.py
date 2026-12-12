"""Closing the Loader, or a game that restarts in the same DOSBox, keeps the game's last quest reading
before the dice log lets go of the game (detach forgets the reading): Codex's #730, and the restart
the 2026-12-12 audit found."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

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


if __name__ == "__main__":
    unittest.main()
