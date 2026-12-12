"""Clear in the dice log lets go of the readable layout's waiting rows' marks too (Codex's #728)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, call

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer


@unittest.skipIf(viewer is None, "needs tkinter")
class DiceClearTests(unittest.TestCase):
    def test_clear_unsets_the_waiting_marks(self):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.dice_text = Mock()
        view._raw_dice = ["Gerakis hits Slig"]
        view._slots = {"slot1", "slot2"}
        view.clear_dice()
        self.assertCountEqual(view.dice_text.mark_unset.call_args_list, [call("slot1"), call("slot2")])
        self.assertEqual(view._slots, set())
        self.assertEqual(view._raw_dice, [])


if __name__ == "__main__":
    unittest.main()
