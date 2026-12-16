"""Codex's #956: two copies of the same item gone and one come back under a new number (handed to another
member) left no report, in both games: each copy took the one arrival for its own hand-over. Each arrival now
stands for one hand-over; #883's time check stays (an arrival before the item went is none)."""

import os
import shutil
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, itemwatch, ravlog
from test_itemwatch import FakeGame, item


class OneArrivalOneHandOverTests(unittest.TestCase):
    def reports(self, sequel, arrivals, kept=None, order=(12, 14)):
        """Garyn's two identical pack items (ORDER, as the party lists them) both gone at t=1, ARRIVALS matching
        items given to Nira then: the reports the watch writes by t=6. KEPT: that one's record left whole outside
        the party (put away, not lost), the other freed."""
        if sequel:
            ravlog.apply_layout()
            self.addCleanup(ravlog.restore_layout)
        typ = 3 if sequel else 7

        def copy(index, member=0):
            rec = bytearray(item(index, member, "Armour", slot=None, typ=typ).record)
            struct.pack_into("<H", rec, itemwatch.ITEM_ID, 0x55)  # (a picture: the first word not zero)
            return item(index, member, "Armour", slot=None, typ=typ)._replace(record=bytes(rec))
        watch = itemwatch.ItemWatch(folder=self.tmp())
        data = FakeGame([copy(n) for n in order])
        watch.check(data, 0.0)
        data.items = [copy(40 + n, member=1)._replace(owner="Nira") for n in range(arrivals)]
        for n in order:
            data.records[n] = copy(n).record if n == kept else bytes(game.ITEM_SIZE)
        t = 1.0
        while t <= 6.0:
            watch.check(data, t)
            t += 1.0
        return watch.reports

    def tmp(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        return folder

    def test_one_back_of_two(self):
        for sequel in (False, True):
            for arrivals, want in ((0, 2), (1, 1), (2, 0)):
                with self.subTest(sequel=sequel, arrivals=arrivals):
                    self.assertEqual(len(self.reports(sequel, arrivals)), want)

    def test_one_kept_outside(self):
        """One copy put away whole outside the party, the other freed and one given to Nira: neither lost, so no
        report, whichever the party listed first (the kept one must not take the arrival: Codex's review)."""
        for sequel in (False, True):
            for order in ((12, 14), (14, 12)):
                with self.subTest(sequel=sequel, order=order):
                    self.assertEqual(self.reports(sequel, 1, kept=12, order=order), [])


if __name__ == "__main__":
    unittest.main()
