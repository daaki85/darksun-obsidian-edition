"""The Sunking Crown shares its gold palette with elven hair."""
import unittest
from unittest.mock import patch

from dsloader import art, game, greyhair, spritegear, sprites
from test_spriteparts import rows


class CrownTests(unittest.TestCase):
    def test_venerable_elf_keeps_gold_crown(self):
        # Give the synthetic figure an elf's hair shade and use its front pose.
        figure = [[180 if p == 69 else p for p in row] for row in rows()]
        frame = sprites.encode_frames([figure])
        pictures = sprites.Pictures({("BMP ", 2061): frame,
                                     ("BMP ", spritegear.CLOAK_MODEL): frame})
        crown = {"helm": (game.CROWN_TYPE, 0, spritegear.MAGIC, spritegear.FIRE_GLOW)}

        def render(gear, stage):
            image = pictures.build(304, False, gear, (), model=2061, stage=stage)
            return art.decode_frame(image, 0)[2]

        with patch.dict(spritegear._LIGHT, {}, clear=True):
            bare = render({}, 0)
            young = render(crown, 0)
            old = render(crown, greyhair.VENERABLE)

        gold = spritegear.HELM_COLOURS[spritegear.CROWN]
        painted = [(x, y) for y, row in enumerate(young) for x, p in enumerate(row)
                   if p in gold and p != bare[y][x]]
        self.assertTrue(painted)
        self.assertNotEqual(young, old)  # exposed hair still ages
        for x, y in painted:
            self.assertEqual(old[y][x], young[y][x], (x, y))


class HelmPaintedTests(unittest.TestCase):
    def test_a_pixel_drawn_in_its_own_colour_is_still_the_helm_s(self):
        """draw_helm's PAINTED holds every pixel it draws on, also one already of the helm's colour (the
        crown's gold over gold hair: greyhair.aged would grey it otherwise, #1018)."""
        from dsloader import spriteparts as sp
        figure = [[180 if p == 69 else p for p in row] for row in rows()]
        pad = 10
        out = spritegear.padded(figure, pad)
        parts = spritegear._frame_parts(figure, 2061, 0, False, None, None)
        first, again = set(), set()
        with patch.dict(spritegear._LIGHT, {}, clear=True):  # (one shade for every colour under it: the second
            # band the same as the first, whatever palette another test set)
            spritegear.draw_helm(out, parts, game.CROWN_TYPE, pad, 2061, first)
            drawn = [list(r) for r in out]
            spritegear.draw_helm(out, parts, game.CROWN_TYPE, pad, 2061, again)  # (over its own gold)
        self.assertTrue(first)
        self.assertEqual(out, drawn)  # (nothing changes colour the second time)
        self.assertEqual(again, first)  # (yet every pixel is still the helm's)
