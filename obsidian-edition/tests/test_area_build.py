"""What the area builder writes and refuses, on the players' real game files."""
import os
import sys
import struct
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import arealimits, areas, areaset

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


@unittest.skipUnless(SL, "needs Shattered Lands")
class ShatteredLands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl", WOTR)

    def test_a_world_gift_on_a_map_without_new_art(self):
        """Save and Check area said "'NoneType' object has no attribute 'get'"."""
        for gift in ("Hooded Lantern", "Windlash", "Lotulis +1"):
            with self.subTest(gift):
                layout = dict(version=1, game="sl", source=2, area=19, objects=[[None, [800, 800, 0, 0, -1063]]],
                              actors=[{"at": [800, 800, 1063], "use": {"actions": [{"give": {"gift": gift}}]}}])
                for _ in range(2):  # (nor does one build leave the gift in the next one's way)
                    self.assertTrue(arealimits.preview(self.stock, layout))


@unittest.skipUnless(SL and WOTR, "needs both games")
class BothGames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {"sl": areas.Stock(SL, "sl", WOTR), "wotr": areas.Stock(WOTR, "wotr", SL)}

    def test_a_rim_off_the_map_is_refused(self):
        """One far off stopped "Check all maps". One nearer was built outside the map."""
        ground = [[50, 1]] * 4
        for rim in ([200, 10, 3], [-3, 10, 3], [5000, 10, 3]):
            with self.subTest(rim), self.assertRaisesRegex(ValueError, "Expected a number"):
                self.stocks["wotr"].build(dict(
                    version=1, game="wotr", source=50, area=53, rims=[rim],
                    recast={"-5": {"kit": "cliffs", "ramp": [96, 97, 98], "land": ground, "low": ground}}))

    def test_whatever_one_map_raises_the_others_are_checked(self):
        for game, stock in self.stocks.items():
            first, second = sorted(areas.FREE[game])[-2:]
            source = 2 if game == "sl" else 50
            layouts = {f"{n}.json": dict(version=1, game=game, source=source, area=n) for n in (first, second)}
            build = stock.build

            def broken(layout, *args, **options):
                if layout["area"] == first:
                    raise struct.error("a number too big")
                return build(layout, *args, **options)
            with self.subTest(game), patch.object(stock, "build", broken), patch.object(areaset, "build", return_value=[]):
                rows = areaset.check(stock, layouts)
                self.assertEqual([(r.file, "a number too big" in r.text) for r in rows if "Cannot" in r.text],
                                 [(f"{first}.json", True)])


if __name__ == "__main__":
    unittest.main()
