"""Codex's #963: a save whose head the journal file lacked was shown empty, and its id was kept past only in memory:
a Loader started later gave that id to another campaign's entry, and the first save then showed that campaign's
dialogue. Each Loader's ids now begin at a place of its own (journal.first_id), in both games' journals."""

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
        self.assertNotIn(second.value, (0, first.value))
        look(j, first, 5)
        return [e.text for e in j.shown()]

    def test_first_save_stays_empty(self):
        for game in (quests.SL, quests.WOTR):
            for restart in (False, True):
                with self.subTest(game=game, restart=restart), mock.patch.object(quests, "GAME", game):
                    if os.path.exists(os.path.dirname(self.path)):
                        shutil.rmtree(os.path.dirname(self.path))
                    self.assertEqual(self.first_save_after(restart), [])

    def test_every_loader_has_ids_of_its_own(self):
        """Two Loaders, computers or new Loader folders never give one id twice, and older Loaders' (1 and on) never again."""
        ids = [journal.first_id() for _ in range(2000)]
        self.assertGreater(len({ident >> 12 for ident in ids}), 1980)  # (4,096 entries apart)
        self.assertTrue(all(1 << 24 <= ident < journal.MAX_ID - (1 << 20) for ident in ids))

    def test_the_last_id_of_all_stops_nothing(self):
        """A damaged number near the last one the game's words hold ended the Journal for good, unsaid."""
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as f:
            f.write('{"next":4294967295}\n' + journal.Entry(journal.MAX_ID, 0, TALK, text="last").line() + "\n")
        with mock.patch.object(journal, "first_id", side_effect=[journal.MAX_ID - 1, 70, 90]):
            j, n = Journal(self.path), Numbers(journal.MAX_ID)
            look(j, n)
            j.add(TALK, "one more", 1)
            j.add(TALK, "and one", 2)
            look(j, n, 2, 1)
        self.assertEqual([e.id for e in j.chain()], [journal.MAX_ID, journal.MAX_ID - 1, 70])
        self.assertEqual([e.text for e in Journal(self.path).chain(n.value)], ["last", "one more", "and one"])


if __name__ == "__main__":
    unittest.main()
