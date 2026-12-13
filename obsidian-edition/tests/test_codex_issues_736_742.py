"""Codex's review findings #736, #738, #740, #741 and #742 on the Loader (both games' layouts)."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import journal, quests, ravlog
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


class JournalAreaTests(unittest.TestCase):
    def heading(self, folder):
        kept = journal.Journal(os.path.join(folder, "journal.jsonl"))  # (read from the file afresh)
        return [line for kind, line in journal.rows(kept.shown()) if kind == "day"]

    def write(self, folder, region):
        made = journal.Journal(os.path.join(folder, "journal.jsonl"))
        made.written = made.head = 0  # (the game's numbers known: an empty journal)
        made.add(journal.TALK, "Welcome to Tyr.", 0, region, speaker="A guard")
        made.flush()

    def test_an_entry_keeps_its_games_area_names(self):  # #742
        cases = ((True, 0x32, "Tyr"), (True, 0x29, "Area 29h"), (False, 0x29, "The slave pens"))
        for sequel, region, name in cases:
            with self.subTest(sequel=sequel, region=hex(region)), tempfile.TemporaryDirectory() as folder:
                if sequel:
                    ravlog.apply_layout()
                try:
                    self.write(folder, region)
                    self.assertEqual(self.heading(folder), [f"Day 1 - {name}"])
                finally:
                    if sequel:
                        ravlog.restore_layout()
                self.assertEqual(self.heading(folder), [f"Day 1 - {name}"])  # read with SL's layout, or none
                ravlog.apply_layout()
                try:
                    self.assertEqual(self.heading(folder), [f"Day 1 - {name}"])  # and with the sequel's
                finally:
                    ravlog.restore_layout()

    def test_an_older_entry_is_named_from_the_layout_shown(self):
        entry = journal.Entry.parse('{"id":1,"parent":0,"kind":"talk","clock":0,"region":41}')
        self.assertIsNone(entry.game)
        self.assertEqual(journal.region_name(entry.region, entry.game), "The slave pens")


if __name__ == "__main__":
    unittest.main()
