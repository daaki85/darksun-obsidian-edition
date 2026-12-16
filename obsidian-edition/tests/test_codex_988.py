"""Codex's #988: one of Wake of the Ravager's spell icons missing or unreadable threw away all nine,
so every one fell back to a tinted Shattered Lands template. Now only that icon falls back; the
others are still Wake of the Ravager's. Pictures made here: nothing from either game."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import wotrart  # noqa: E402
from test_core import build_gff  # noqa: E402
from test_wotrart import palette, plnr  # noqa: E402


class OneIconUnreadableTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        colours = {7: (0, 250, 0), 9: (250, 250, 0)}
        self.gpldata = os.path.join(self.tmp.name, "GPLDATA.GFF")
        with open(self.gpldata, "wb") as f:
            f.write(build_gff({("PAL ", 1): palette(colours), ("PAL ", 2): palette(colours)}))
        self.picture = plnr(2, 1, 4, [7, 9], [1, 2])

    def icons(self, broken):
        chunks = {wotrart.PALETTE: palette({7: (0, 250, 0), 9: (250, 250, 0)})}
        for name, number in wotrart.ICONS.items():
            if name == "Fire Seeds" and broken == "missing":
                continue
            chunks[("ICON", number)] = b"bad" if name == "Fire Seeds" and broken == "bad" else self.picture
        path = os.path.join(self.tmp.name, f"RESOURCE-{broken}.GFF")
        with open(path, "wb") as f:
            f.write(build_gff(chunks))
        return wotrart.spell_icons(path, self.gpldata)

    def test_whole(self):
        self.assertEqual(set(self.icons("none")), set(wotrart.ICONS))

    def test_one_missing_or_unreadable_keeps_the_others(self):
        whole = self.icons("none")
        for broken in ("missing", "bad"):
            with self.subTest(broken):
                found = self.icons(broken)
                self.assertEqual(set(found), set(wotrart.ICONS) - {"Fire Seeds"})
                self.assertEqual(found, {k: v for k, v in whole.items() if k != "Fire Seeds"})

    def test_an_unreadable_file_still_gives_none(self):
        path = os.path.join(self.tmp.name, "RESOURCE.GFF")
        with open(path, "wb") as f:
            f.write(b"not a gff")
        self.assertEqual(wotrart.spell_icons(path, self.gpldata), {})


if __name__ == "__main__":
    unittest.main()
