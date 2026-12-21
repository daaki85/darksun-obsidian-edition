"""Party flesh must stay separate from gear using the same palette entries."""
import os
import unittest

from dsloader import art, ravdress, spritegear, spriteskin


class SkinTests(unittest.TestCase):
    def test_sequel_skin_does_not_pollute_the_gear_cache(self):
        colours = ravdress.Colours([(0, 0, 0)] * 256, [(210, (0, 0, 0))])
        for p in range(130, 154):
            self.assertEqual(colours(p), 210)
            self.assertIn(colours(spriteskin.Skin(p, p)), (*range(192, 200), *range(214, 224)))
            self.assertEqual(colours(p), 210)

    @unittest.skipUnless(os.getenv("DSUN_SL") and os.getenv("DSUN_WOTR"), "needs both games")
    def test_walk_and_combat_in_both_palettes(self):
        self.addCleanup(spritegear.set_palette, list(spritegear._RGB))
        src = ravdress.Sources.from_files(os.environ["DSUN_SL"], os.environ["DSUN_WOTR"])
        for obj in range(300, 313):
            for combat, wr in enumerate(src.pictures(obj, "Gladiator")):
                with self.subTest(obj=obj, combat=combat):
                    # Read the old indices before the final skin pass.
                    plain = src.pics.build(obj, combat, {}, (), role="Gladiator",
                                           colours=lambda p: int(p) if p is not None else None)
                    sl = src.pics.build(obj, combat, {}, (), role="Gladiator")
                    if obj in (308, 309, 312):  # both half-giants and the Mul
                        self.assertEqual(sl, plain)
                        self.assertEqual(wr, ravdress.recoloured(plain, src.colours))
                        continue
                    for f in range(14 if combat else 15):
                        old, new, tyr = (art.decode_frame(bank, f)[2] for bank in (plain, sl, wr))
                        changed = [(a, b, c) for rows in zip(old, new, tyr)
                                   for a, b, c in zip(*rows) if a != b]
                        self.assertTrue(any(135 <= b <= 143 for _, b, _ in changed))
                        for a, b, c in changed:
                            self.assertIn(a, range(130, 154))
                            self.assertEqual(c, src.colours.TAN[b - 130])
