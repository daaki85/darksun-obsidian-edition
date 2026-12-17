"""Codex's issue #1007: with Day and night on, one refused read of a region's map (its RGN file) kept the region
open ground for the rest of the session: NightTint remembered the failed read, so a roofed square (Shattered
Lands' RGN03 town, Wake of the Ravager's Ptar's cave in region 1) was drawn in the blue outdoor night even after
the file could be read and the party had left and come back. Now an unread map is read again when the party
comes back to the region, or NightTint.MAP_RETRY seconds on; a map read is kept, as before."""
import unittest
from unittest import mock

import test_nighttint as tn
from dsloader import nighttint, ravlog, stealth

SIZE = stealth.MAP_WIDTH * stealth.MAP_HEIGHT


def tint_for(region, floor, sequel):
    tiles = bytearray([1] * SIZE)
    tiles[10 * stealth.MAP_WIDTH + 10] = floor
    reads = []

    def floor_map(r):  # (the first read refused, as a file locked for a moment)
        reads.append(r)
        return None if len(reads) == 1 else bytes(tiles)
    kw = dict(outdoors=ravlog.RAV_NIGHT_OUTDOORS, indoor_tiles=ravlog.RAV_NIGHT_INDOOR) if sequel else {}
    return nighttint.NightTint(floor_map=floor_map, **kw), reads


class RefusedMapTests(unittest.TestCase):
    CASES = ((False, 0x03, min(stealth.INDOOR_TILES[0x03])), (True, 0x01, min(ravlog.RAV_NIGHT_INDOOR[0x01])))

    def test_read_again_on_coming_back(self):
        for sequel, region, floor in self.CASES:
            with self.subTest(sequel=sequel):
                nt, reads = tint_for(region, floor, sequel)
                gd = tn.game(tn.MIDNIGHT, outdoors=False)
                gd.where, gd.pos = region, (10 * 16, 10 * 16)
                with mock.patch("time.monotonic", lambda: 50.0):
                    self.assertTrue(nt.under_sky(gd))  # (the refusal: open ground for now)
                    self.assertTrue(nt.under_sky(gd))  # (not read every frame)
                    self.assertEqual(len(reads), 1)
                    gd.where = 0x02  # (another region, then back)
                    nt.under_sky(gd)
                    gd.where = region
                    self.assertFalse(nt.under_sky(gd))
                    self.assertEqual(nt.wanted(gd, True), nighttint.INDOOR_NIGHT)
                    self.assertEqual(len(reads), 2)

    def test_read_again_after_a_while(self):
        for sequel, region, floor in self.CASES:
            with self.subTest(sequel=sequel):
                nt, reads = tint_for(region, floor, sequel)
                gd = tn.game(tn.MIDNIGHT, outdoors=False)
                gd.where, gd.pos = region, (10 * 16, 10 * 16)
                clock = [50.0]
                with mock.patch("time.monotonic", lambda: clock[0]):
                    self.assertTrue(nt.under_sky(gd))
                    clock[0] += getattr(nighttint.NightTint, "MAP_RETRY", 5.0)
                    self.assertFalse(nt.under_sky(gd))  # (the party still there: read again in time)
                    clock[0] += 100
                    self.assertFalse(nt.under_sky(gd))
                    self.assertEqual(len(reads), 2)  # (a map read is kept)


if __name__ == "__main__":
    unittest.main()
