"""A temporary region read failure should only give outdoor light while the map is unavailable."""
import unittest
from unittest.mock import Mock, patch

from dsloader import nighttint, ravlog, stealth
from test_nighttint import Game, MIDNIGHT


class NightMapRetry(unittest.TestCase):
    def check_reentry(self, region, floors, **settings):
        gd = Game(MIDNIGHT, outdoors=False, region=region)
        gd.pos = (20 * 16, 20 * 16)
        tiles = bytes([min(floors)]) * (stealth.MAP_WIDTH * stealth.MAP_HEIGHT)
        reader = Mock(return_value=None)
        tint = nighttint.NightTint(floor_map=reader, **settings)
        with patch("time.monotonic", return_value=100.0):
            self.assertEqual(tint.wanted(gd, True), nighttint.light(0))
            reader.assert_called_once_with(region)
            gd.where = 2
            tint.wanted(gd, True)

        reader.return_value = tiles
        gd.where = region
        with patch("time.monotonic", return_value=3700.0):
            self.assertEqual(tint.wanted(gd, True), nighttint.INDOOR_NIGHT)
            reader.reset_mock()
            self.assertEqual(tint.wanted(gd, True), nighttint.INDOOR_NIGHT)
            reader.assert_not_called()

    def test_shattered_lands(self):
        self.check_reentry(3, stealth.INDOOR_TILES[3])

    def test_ravager(self):
        self.check_reentry(1, ravlog.RAV_NIGHT_INDOOR[1], outdoors=ravlog.RAV_NIGHT_OUTDOORS,
                           indoor_tiles=ravlog.RAV_NIGHT_INDOOR, buildings=ravlog.TYR_BUILDINGS,
                           open_sky=frozenset())
