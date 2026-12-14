"""The classic dice log and the talk log keep MAX_LOG_LINES lines, as Save does (Codex's #818); Reload layout
refuses a count of slots that isn't a whole number of 1 or more and keeps the working layout (#820)."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader.layout import Layout  # noqa: E402

try:
    import tkinter as tk
except ImportError:  # no tkinter in this Python
    tk = viewer = None
else:
    from dsloader import viewer

LAYOUT = Path(__file__).resolve().parents[1] / "layouts" / "shattered_lands.json"


@unittest.skipIf(viewer is None, "needs tkinter")
class DiceLogTrimTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.root = self.root
        view.dice_text = tk.Text(self.root)
        view._raw_dice = viewer.deque(maxlen=viewer.MAX_LOG_LINES)
        view._slots = set()
        view.readable = mock.Mock(get=lambda: False)
        view._log_names = lambda: []
        view._colour_names = lambda line, names: None
        view._following = {}
        self.view = view

    def saved(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "dice.txt")
            with mock.patch.object(viewer.filedialog, "asksaveasfilename", return_value=path):
                self.view.save_dice()
            return Path(path).read_text(encoding="utf-8").splitlines()

    def test_window_and_save_start_at_the_same_line(self):
        n = viewer.MAX_LOG_LINES
        for total in (n - 1, n, n + 1, n + 5):
            with self.subTest(total=total):
                self.view.dice_text.delete("1.0", "end")
                self.view._raw_dice.clear()
                self.view._append_dice([f"Roll {i}" for i in range(1, total + 1)])
                shown = self.view.dice_text.get("1.0", "end-1c").splitlines()
                self.assertEqual(shown, self.saved())
                self.assertEqual(len(shown), min(total, n))
                self.assertEqual(shown[-1], f"Roll {total}")

    def test_empty_log_has_no_rows(self):
        self.assertEqual(viewer._rows(self.view.dice_text), 0)
        self.view.dice_text.insert("end", "one\n")
        self.assertEqual(viewer._rows(self.view.dice_text), 1)


class LayoutCountTests(unittest.TestCase):
    def raw(self, count):
        raw = json.loads(LAYOUT.read_text(encoding="utf-8"))
        raw["count"] = count
        return raw

    def test_bad_counts_are_refused(self):
        for count in (0, -1, "4", None, 2.5, True):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    Layout(self.raw(count))

    def test_good_counts_load(self):
        for count in (1, 4):
            with self.subTest(count=count):
                self.assertEqual(Layout(self.raw(count)).count, count)

    @unittest.skipIf(viewer is None, "needs tkinter")
    def test_reload_keeps_the_working_layout_and_shows_the_error(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "layout.json")
            Path(path).write_text(json.dumps(self.raw(4)), encoding="utf-8")
            view = viewer.Viewer.__new__(viewer.Viewer)
            view.root = None
            view.layout = working = Layout.load(path)
            Path(path).write_text(json.dumps(self.raw(0)), encoding="utf-8")
            with mock.patch.object(viewer.messagebox, "showerror") as error, \
                    mock.patch.object(view, "_apply_layout", create=True) as apply:
                view.reload_layout()
            error.assert_called_once()
            apply.assert_not_called()
            self.assertIs(view.layout, working)


if __name__ == "__main__":
    unittest.main()
