"""Elves' and half-elves' ears under a class outfit's hood (figures._covered, figures.own_ears_hooded): hidden by the
Thief's hood, shown bare-headed and under a helm."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import figures  # noqa: E402

FOLDER = os.environ.get("DSUN_SL")
EARS = figures.EAR_COLOURS


class OwnEarsTests(unittest.TestCase):
    def test_ears_past_a_hood_go(self):
        """An ear pixel past the hood's edge goes; the face inside the hood stays."""
        rows = [[None, None, 20, 20, None, None],
                [figures.LIT, None, 148, 148, None, figures.RIM],
                [None, None, 148, 148, None, None]]
        outfit = [list(r) for r in rows]
        for y in range(3):  # (the hood: the head's sides, in grey)
            outfit[y][1] = outfit[y][4] = 24
        outfit[0][2] = outfit[0][3] = 24
        dressed = [list(r) for r in outfit]
        out = figures.own_ears_hooded(dressed, outfit, rows, 0)
        self.assertIsNone(out[1][0])
        self.assertIsNone(out[1][5])
        self.assertEqual(out[1][2:4], [148, 148])

    def test_no_hood_keeps_them(self):
        """An outfit that leaves the head as it was keeps the ears."""
        rows = [[None, 20, 20, None], [figures.LIT, 148, 148, figures.RIM]]
        out = figures.own_ears_hooded([list(r) for r in rows], [list(r) for r in rows], rows, 0)
        self.assertEqual(out[1], rows[1])


@unittest.skipUnless(FOLDER, "needs DSUN_SL (the game's figures)")
class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from dsloader import art, gff, sprites, spritegear, docoutfits
        from dsloader.files import find_file
        spritegear.set_palette(list(docoutfits.Drawing(FOLDER).palette))
        with open(find_file(FOLDER, "SEGOBJEX.GFF"), "rb") as f:
            cls.pictures = sprites.Pictures(gff.read_gff(f.read()))
        cls.art = art

    def ears(self, obj, role, gear=None):
        """The ear-coloured pixels sticking out beside the top of the head, walking towards the viewer."""
        rows = self.art.decode_frame(self.pictures.build(obj, False, gear or {}, (), role=role), 0)[2]
        top = next(y for y, r in enumerate(rows) if any(p not in (None, 0) for p in r))
        count = 0
        for y in range(top, top + 5):
            xs = [x for x, p in enumerate(rows[y]) if p not in (None, 0)]
            if xs:
                count += (rows[y][xs[0]] in EARS) + (rows[y][xs[-1]] in EARS)
        return count

    def test_hood_hides_ears(self):
        for obj in (304, 305, 306, 307):
            self.assertGreater(self.ears(obj, "Fighter"), 0, obj)
            self.assertEqual(self.ears(obj, "Thief"), 0, obj)

    def test_helm_keeps_ears(self):
        """A helm is a band at the brow: the ears stay."""
        for obj in (304, 305):
            self.assertGreater(self.ears(obj, "Fighter", {"helm": (5, 0)}), 0, obj)

    def test_fight_poses_keep_ears(self):
        """Only a hood takes ears out: a Fighter's fight poses (the head turned under the outfit) are drawn as they
        would be with no hood rule at all (the review on PR 745: 305, 306 and 307 lost pixels there)."""
        from unittest import mock
        from dsloader import figures, sprites
        for obj in (304, 305, 306, 307):
            for gear in ({}, {"helm": (5, 0)}):
                built = self.pictures.build(obj, True, gear, (), role="Fighter")
                with mock.patch.object(figures, "_covered", lambda *a: False), \
                        mock.patch.object(figures, "own_ears_hooded", lambda dressed, *a: dressed):
                    plain = sprites.Pictures(self.pictures.chunks).build(obj, True, gear, (), role="Fighter")
                self.assertEqual(built, plain, (obj, gear))


if __name__ == "__main__":
    unittest.main()
