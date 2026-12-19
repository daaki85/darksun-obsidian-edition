"""Regressions for Codex's issues #1114 (round number's ink), #1120 (an unreadable roster left alone) and
#1121 (a cache record without its result built again)."""
import json
import os
import shutil
import tempfile
import unittest

from dsloader import ledger, palette, prepcache, sfxvolume
from test_ledger import run
from test_sfxvolume import SL_PREF, roster


class RoundInk(unittest.TestCase):
    def test_the_round_number_is_in_readable_ink(self):
        row = run(["Round 2: Jenna 32, Seneca 30"])[0]
        head = next(p for p in row.pieces if "Round 2" in p.text)
        self.assertEqual(head.role, ledger.BODY)
        self.assertEqual(row.pieces[-1].role, ledger.RULE)  # (the divider keeps its own ink)
        self.assertIn("log, readable layout's body", palette.TEXT_PAIRS)


class UnreadableRoster(unittest.TestCase):
    def test_a_roster_without_its_signature_is_not_written(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        bad = b"\0\0\0\0" + roster(SL_PREF)[4:]
        main = os.path.join(d, "CHARSAVE.GFF")
        with open(main, "wb") as f:
            f.write(bad)
        os.mkdir(os.path.join(d, "cloud_saves"))
        cloud = os.path.join(d, "cloud_saves", "charsave.gff")
        with open(cloud, "wb") as f:
            f.write(roster(SL_PREF))
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(True)), [cloud])
        with open(main, "rb") as f:
            self.assertEqual(f.read(), bad)


class CacheWithoutResult(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.dest = os.path.join(self.tmp, "SEGOBJEX.GFF")
        with open(self.dest, "wb") as f:
            f.write(b"copy")

    def drop_result(self):
        path = os.path.join(self.tmp, prepcache.CACHE_FILE)
        with open(path) as f:
            records = json.load(f)
        del records["SEGOBJEX.GFF"]["result"]
        with open(path, "w") as f:
            json.dump(records, f)

    def test_a_missing_result_is_a_miss(self):
        prepcache.note(self.dest, "k", [1, 2])
        self.assertEqual(prepcache.kept(self.dest, "k"), (True, [1, 2]))
        self.drop_result()
        self.assertEqual(prepcache.kept(self.dest, "k"), (False, None))

    def test_a_stored_null_is_kept(self):
        prepcache.note(self.dest, "k", None)
        self.assertEqual(prepcache.kept(self.dest, "k"), (True, None))


if __name__ == "__main__":
    unittest.main()
