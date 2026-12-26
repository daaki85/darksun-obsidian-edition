"""The shared thri-kreen body must keep its colours outside the arena."""

import os
from pathlib import Path
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import (acidbreath, art, bodyart, champions, dataitems, game, gff, isles, islesrules, monsters,
                      spritegear)  # noqa: E402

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

    def test_braxats_body_is_the_fallen_figure_in_steady_colours(self):
        """Its colours change in no area; the club is out of it, the blood under it; it lies where the fight's last
        step hangs the figure."""
        picture = bodyart.braxat_picture()
        frames = isles.chunk("*/braxat/combat.chunk", False)
        _, _, fallen = art.decode_frame(frames, int.from_bytes(frames[4:6], "little") - 1)
        width, height, rows = art.decode_frame(picture, 0)
        used = {v for row in rows for v in row if v is not None}
        self.assertEqual([v for v in sorted(used) if v not in spritegear.STEADY], [])
        self.assertLessEqual({v for row in fallen for v in row if v is not None}, set(bodyart.BRAXAT_DULL))
        self.assertEqual(rows[16][2], bodyart.BRAXAT_DULL[fallen[16][2]])
        self.assertIsNone(rows[25][64])  # (the club's end)
        self.assertLess(height, len(fallen))
        self.assertTrue({bodyart.BLOOD, bodyart.DRY} <= used)
        self.assertEqual(width, 1 + max(last for _, _, last, _ in bodyart.BRAXAT_POOL))

    @unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
    def test_braxats_body_lies_where_it_fell(self):
        """Its place in the picture is the anchor of the fight's fallen step; the thri-kreen's keeps the Dead Body's."""
        stock = gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes())
        made = champions.body_chunks(stock)
        script = isles.motion("braxat", False)
        fallen = script[72 + 8 * struct.unpack_from("<36H", script)[32]:]
        self.assertEqual(struct.unpack_from("<2h", made["OJFF", champions.BRAXAT_BODY], 2), (fallen[5], fallen[6]))
        self.assertEqual(made["OJFF", champions.BODY][:6], stock["OJFF", champions.DEAD_BODY][:6])

    @unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
    def test_only_a_braxat_leaves_a_braxats_body(self):
        """DSCLOG tells it by its record's kind (18) and its sheet's INT (14): none of the game's creatures is of
        that kind, and one of the Isles' people."""
        stock = gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes())
        kinds = [data[monsters.RDFF_CREATURE + 0x16] for (kind, _), data in stock.items()
                 if kind == "RDFF" and len(data) >= monsters.RDFF_SHEET + game.SHEET_SIZE]
        self.assertGreater(len(kinds), 300)
        self.assertNotIn(acidbreath.KIND, kinds)
        ours = {name: rules.abilities[3] for name, rules in islesrules.PROFILES.items() if rules.sl_kind == acidbreath.KIND}
        self.assertEqual(ours, {"braxat": 14})

    @unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
    def test_rubble_is_called_rock(self):
        """The game takes an item's name from the record's name attribute, not from the item's own bytes."""
        made = champions.body_chunks(gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes()))
        for obj, name in ((champions.RUBBLE, champions.ROCK_NAME), (champions.BODY, 174), (champions.BRAXAT_BODY, 174)):
            found = {r.number for r in dataitems.records(made["RDFF", obj])[0] if r.kind == dataitems.NAME}
            self.assertEqual(found, {name})
