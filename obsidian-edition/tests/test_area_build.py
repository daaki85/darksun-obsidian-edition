"""What the area builder writes and refuses, on the players' real game files."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import arealimits, areas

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


if __name__ == "__main__":
    unittest.main()
