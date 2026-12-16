"""Codex's #963: a save whose head the journal file lacked was shown empty, and its id was kept past only in memory:
a Loader started later gave that id to another campaign's entry, and the first save then showed that campaign's
dialogue. The id is now kept in the file too (a {"next": N} line), in both games' journals."""

import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import journal, quests  # noqa: E402
from dsloader.journal import TALK, Journal  # noqa: E402
from test_journal import Numbers, look  # noqa: E402


class MissingHeadRestartTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "Journal", "journal.jsonl")

    def first_save_after(self, restart):
        j, first = Journal(self.path), Numbers()
        look(j, first)
        j.add(TALK, "First campaign", 5)
        look(j, first, 5, 1)
        j.close()
        self.assertEqual(first.value, 1)  # (the save holds id 1)
        shutil.move(self.path, self.path + ".aside")  # (that journal lost)
        j = Journal(self.path)
        look(j, first, 5)
        self.assertEqual([e.text for e in j.shown()], [])
        j.close()
        if restart:
            j = Journal(self.path)  # (the Loader started again)
        else:
            j.reset()
        second = Numbers(0)
        look(j, second)
        j.add(TALK, "Second campaign", 10)
        look(j, second, 10, 1)
        self.assertNotEqual(second.value, 1)
        look(j, first, 5)
        return [e.text for e in j.shown()]

    def test_first_save_stays_empty(self):
        for game in (quests.SL, quests.WOTR):
            for restart in (False, True):
                with self.subTest(game=game, restart=restart), mock.patch.object(quests, "GAME", game):
                    if os.path.exists(os.path.dirname(self.path)):
                        shutil.rmtree(os.path.dirname(self.path))
                    self.assertEqual(self.first_save_after(restart), [])

    def test_last_id_keeps_no_floor(self):
        """Codex's review: a save holding the last id (0xFFFFFFFF) keeps no floor past it, so a new campaign
        after a restart has ids the game's words hold, read back after (no entry 4294967296)."""
        j, odd = Journal(self.path), Numbers(journal.MAX_ID)
        look(j, odd)
        j.close()
        j, n = Journal(self.path), Numbers(0)
        look(j, n)
        entry = j.add(TALK, "new", 10)
        look(j, n, 10, 1)
        self.assertEqual((entry.id, n.value), (1, 1))
        self.assertEqual([e.text for e in Journal(self.path).shown()], ["new"])

    def test_bad_floor_ignored_and_ids_exhausted(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as f:
            f.write('{"next":4294967296}\n')
        j, n = Journal(self.path), Numbers(0)
        look(j, n)
        self.assertEqual(j.add(TALK, "fine", 1).id, 1)  # (a floor past the last id: none)
        with open(self.path, "a") as f:
            f.write(journal.Entry(journal.MAX_ID, 0, TALK, text="last").line() + "\n")
        j, n = Journal(self.path), Numbers(0)
        look(j, n)
        before = n.value
        entry = j.add(TALK, "past the last", 2)
        look(j, n, 2, 1)
        self.assertEqual((entry.id, j.failed, n.value), (0, True, before))  # (no id the game can't hold)

    def test_next_line_skipped_as_no_entry(self):
        """The line is no entry to a reader (an older Loader's Entry.parse), and a bad one is no floor."""
        self.assertIsNone(journal.Entry.parse(json.dumps({"next": 5})))
        self.assertEqual(journal.next_floor('{"next":5}'), 5)
        for bad in ('{"next":true}', '{"next":-1}', '{"next":"5"}', "[5]", "cut", '{"id":3}'):
            self.assertEqual(journal.next_floor(bad), 0, bad)


if __name__ == "__main__":
    unittest.main()
