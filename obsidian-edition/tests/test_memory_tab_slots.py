"""The Memory tab's hits and the party's slots: a hit is assigned only from the name's offset on, letting go of
the game forgets its hits, and a party table read empty empties the slots (Codex's #736, #738 and #740)."""

import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader.layout import Layout

try:
    import tkinter  # noqa: F401  (the only thing allowed to be missing: the viewer's own imports must not hide)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer

LAYOUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layouts", "shattered_lands.json")


@unittest.skipIf(viewer is None, "needs tkinter")
class AssignTests(unittest.TestCase):
    def view(self, hit):
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.root = Mock()
        view.layout = Layout.load(LAYOUT)
        view.layout.records["creature"].slots[0] = 256
        view.layout.records["sheet"].slots[0] = 512
        view.hits = [hit]
        view.hit_list = Mock()
        view.hit_list.curselection.return_value = (0,)
        view.assign_slot = Mock()
        view.assign_slot.get.return_value = "1"
        view.link_records, view.hex_slot, view.prev_hex, view.changed_at = Mock(), Mock(), Mock(), Mock()
        return view

    def test_hit_before_the_name_keeps_the_slot(self):  # #736
        offset = Layout.load(LAYOUT).name.offset
        view = self.view(offset - 1)
        with patch.object(viewer.messagebox, "showinfo") as told:
            view.assign_hit()
        told.assert_called_once()
        self.assertEqual((view.layout.records["creature"].slots[0], view.layout.records["sheet"].slots[0]), (256, 512))

    def test_hit_at_the_name_assigns_address_zero(self):
        offset = Layout.load(LAYOUT).name.offset
        view = self.view(offset)
        with patch.object(viewer.messagebox, "showinfo") as told:
            view.assign_hit()
        told.assert_not_called()
        self.assertEqual(view.layout.records["creature"].slots[0], 0)

    def test_letting_go_of_the_game_forgets_its_hits(self):  # #738
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.guest = SimpleNamespace(proc=Mock())
        view.hits = [128]
        view.hit_list = Mock()
        view._drop_guest()
        self.assertEqual(view.hits, [])
        view.hit_list.delete.assert_called_once_with(0, "end")


@unittest.skipIf(viewer is None, "needs tkinter")
class AutoLocateTests(unittest.TestCase):
    def test_an_empty_table_empties_the_slots(self):  # #740
        view = viewer.Viewer.__new__(viewer.Viewer)
        view.layout = Layout.load(LAYOUT)
        view.guest = Mock()
        view.ds = 0x1000
        party = [(0x20000 + 0x100 * n, 0x30000 + 0x100 * n) for n in range(view.layout.count)]
        with patch.object(viewer.game, "party_records", return_value=party):
            view._auto_locate()
        self.assertEqual(view.layout.records["creature"].slots[0], 0x20000)
        with patch.object(viewer.game, "party_records", return_value=[(0, 0)] * view.layout.count):
            view._auto_locate()
        self.assertIsNone(view.ds)
        self.assertEqual(view.layout.records["creature"].slots, [None] * view.layout.count)
        self.assertEqual(view.layout.records["sheet"].slots, [None] * view.layout.count)


if __name__ == "__main__":
    unittest.main()
