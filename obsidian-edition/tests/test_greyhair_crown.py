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
