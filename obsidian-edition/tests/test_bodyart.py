"""The shared thri-kreen body must keep its colours outside the arena."""

import os
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import art, bodyart, champions, dataitems, gff, spritegear  # noqa: E402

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

    def test_rubble_is_drawn_in_steady_colours(self):
        """The golem's rubble: black (254, the same in every palette) or a colour no area changes."""
        widths = {len(row) for row in bodyart.RUBBLE_ROWS}
        self.assertEqual(len(widths), 1)
        for colour in bodyart.RUBBLE_COLOURS.values():
            self.assertTrue(colour in (None, 254) or colour in spritegear.STEADY, colour)
        self.assertEqual(art.decode_frame(bodyart.rubble_picture(), 0)[:2], (widths.pop(), len(bodyart.RUBBLE_ROWS)))

    @unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
    def test_rubble_is_called_rock(self):
        """The game takes an item's name from the record's name attribute, not from the item's own bytes."""
        made = champions.body_chunks(gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes()))
        for obj, name in ((champions.RUBBLE, champions.ROCK_NAME), (champions.BODY, 174)):
            found = {r.number for r in dataitems.records(made["RDFF", obj])[0] if r.kind == dataitems.NAME}
            self.assertEqual(found, {name})
