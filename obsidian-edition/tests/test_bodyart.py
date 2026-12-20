"""The shared thri-kreen body must keep its colours outside the arena."""

import os
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import art, bodyart, champions, gff, spritegear  # noqa: E402

SL = os.environ.get("DSUN_SL")


class BodyArtTests(unittest.TestCase):
    def test_near_steady_colour_beats_exact_regional_match(self):
        palette = [(0, 0, 0)] * 256
        palette[88] = (70, 42, 21)
        palette[64] = (70, 42, 22)
        self.assertEqual(bodyart._nearest((70, 42, 21), palette), 64)

    @unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
    def test_body_looks_the_same_in_every_area(self):
        objects = gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes())
        data = gff.read_gff(Path(SL, "GPLDATA.GFF").read_bytes())
        arena = art.palette_colours(data["PAL ", 1])
        with mock.patch.object(spritegear, "_RGB", arena):
            picture = champions.body_chunks(objects)["BMP ", champions.BODY]
        _, _, rows = art.decode_frame(picture, 0)
        used = {v for row in rows for v in row if v is not None}
        self.assertTrue(used)
        for area in range(1, 46):
            palette = art.palette_colours(data["PAL ", area])
            self.assertEqual([v for v in sorted(used) if palette[v] != arena[v]], [], f"PAL {area}")
