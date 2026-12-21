"""Shattered Lands picture and editor catalogue contracts."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, art, isles, islesart


class OuterArt(unittest.TestCase):
    def test_giant_banks_fit_the_sl_mountain_stalker_reference(self):
        for name in ("giant", "chief-giant"):
            for part, size in (("base", 25105), ("combat", 17290)):
                chunk = isles.picture(name, part, False)
                self.assertLessEqual(len(chunk), size)
                if part == "base":
                    self.assertEqual(art.decode_frame(chunk)[1], 56)
                else:
                    width, height, _ = art.decode_frame(chunk, 10)
                    self.assertGreaterEqual(width, 56)
                    self.assertEqual(isles.bank(name)["combat"][10], [32, height - 2])

    def test_hedge_connections_and_marker_tiles(self):
        for name, end in (("druid", 102), ("ruins", 102), ("giants", 102), ("maze", 32)):
            donor = islesart.DONORS[name]
            bank = islesart.tiles("sl", donor)
            for i in range(end):
                self.assertEqual(len(bytes.fromhex(bank["tiles"][i])), 256)
            self.assertEqual(len(islesart.tiles("wotr", donor)["tiles"]), 20)

    def test_grey_limbs_including_death(self):
        for name in ("doppelganger", "ruler"):
            for part in ("base", "combat"):
                data = isles.picture(name, part, False)
                for i in range(len(isles.bank(name)[part])):
                    pixels = art.decode_frame(data, i)[2]
                    self.assertFalse(set(isles.GREY_SKIN).intersection(v for row in pixels for v in row))

    def test_switch_pictures_have_matching_feet_and_fixed_alternates(self):
        def frame(name, index):
            path = isles.ROOT / "scenery/sl" / (name + ".chunk")
            return art.decode_frame(path.read_bytes(), index)

        for name, alternate in (*islesart.OUTER_PAIRS.items(), ("tomb", "tomb-open")):
            with self.subTest(name=name):
                self.assertIn(name, islesart.TOGGLES)
                first, second = frame(name, 0), frame(name, 1)
                self.assertEqual(first[:2], second[:2])
                self.assertNotEqual(first, second)
                self.assertEqual(second, frame(alternate, 0))

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
    def test_outer_isles_append_after_existing_pictures(self):
        ids = islesart.catalogue(areas.Stock(os.environ["DSUN_SL"], "sl")).ids
        self.assertEqual((ids["tent"], ids["relic-stall-timed"]), (31, 93))
        self.assertTrue(all(ids[name] > 93 for name in (*isles.OUTER_FIGURES, *islesart.OUTER)))
