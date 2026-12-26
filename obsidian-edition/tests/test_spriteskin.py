"""Keep native figure shading separate from gear using the same indices."""
import os
import unittest

from dsloader import art, classoutfits, ravdress, spritegear, sprites, spriteskin


def outline(frames, dark=spriteskin.DARK):
    edge = [pixel for rows in frames for y, row in enumerate(rows)
            for x, pixel in enumerate(row) if pixel is not None and spriteskin._edge(rows, x, y)]
    return sum(p in dark for p in edge) / len(edge)


class SkinTests(unittest.TestCase):
    def test_sequel_skin_does_not_pollute_the_gear_cache(self):
        colours = ravdress.Colours([(0, 0, 0)] * 256, [(210, (0, 0, 0))])
        for p, expected in ((129, 223), (130, 211), (131, 216), (135, 180), (148, 204)):
            self.assertEqual(colours(p), 210)
            self.assertEqual(colours(spriteskin.Skin(p, p)), expected)
            self.assertEqual(colours(p), 210)

    @unittest.skipUnless(os.getenv("DSUN_SL") and os.getenv("DSUN_WOTR"), "needs both games")
    def test_walk_and_combat_in_both_palettes(self):
        self.addCleanup(spritegear.set_palette, list(spritegear._RGB))
        src = ravdress.Sources.from_files(os.environ["DSUN_SL"], os.environ["DSUN_WOTR"])
        for obj in range(300, 313):
            for combat, wr in enumerate(src.pictures(obj, "Gladiator")):
                with self.subTest(obj=obj, combat=combat):
                    plain = src.pics.build(obj, combat, {}, (), role="Gladiator",
                                           colours=lambda p: int(p) if p is not None else None)
                    sl = src.pics.build(obj, combat, {}, (), role="Gladiator")
                    if obj == 310:  # The halfling man already has a strong outline.
                        self.assertEqual(sl, plain)
                    if not combat:
                        model = {306: 2061, 307: 2099}.get(obj, src.model(obj))
                        reference = src.pics.own(model)[:4]
                        bare = [art.decode_frame(sl, f)[2] for f in range(4)]
                        self.assertAlmostEqual(outline(bare), outline(reference), delta=0.05)
                        if obj == 307:
                            # 2099 carries more ink on the rim than Tyr's 779.
                            pixels = [p for rows in bare for row in rows for p in row if p is not None]
                            deep = sum(p in spriteskin.DARK for p in pixels) / len(pixels)
                            self.assertAlmostEqual(deep, 0.50, delta=0.03)
                            tyr = [art.decode_frame(wr, f)[2] for f in range(4)]
                            dark = {i for i, rgb in src.colours.stable if ravdress._lab(rgb)[0] < 25}
                            self.assertAlmostEqual(outline(tyr, dark), 0.39, delta=0.025)
                        if obj in (300, 301, 304, 305, 306, 307):
                            # A dark tunic underneath must not fill in the bare ribs
                            # beside the diagonal strap on the front walking pose.
                            layers = obj if obj in (306, 307) else model
                            front = classoutfits.frames("Gladiator", False, layers)[0]
                            dx, dy = src.pics.margins(obj, False, 0)
                            base = art.decode_frame(plain, 0)[2]
                            ribs = [(x + dx, y + dy + 1) for x, y in front.regions[classoutfits.CHEST]]
                            lit = [bare[0][y][x] for x, y in ribs if base[y][x] in range(130, 135)
                                   and not spriteskin._edge(base, x, y)]
                            self.assertTrue(any(p in range(144, 154) for p in lit), lit)
                    for f in range(14 if combat else 16):
                        old, new, tyr = (art.decode_frame(bank, f)[2] for bank in (plain, sl, wr))
                        for rows in zip(old, new, tyr):
                            for a, b, c in zip(*rows):
                                if a == b and c == src.colours(a):
                                    continue
                                self.assertIn(a, range(129, 154))
                                self.assertIn(b, (*range(128, 154), 254))
                                expected = 254 if b == 254 else src.colours.SKIN[b - 128]
                                if obj == 307 and b == 129 and c != expected:
                                    self.assertIn(c, (src.colours.SKIN[a - 128], 220))
                                else:
                                    self.assertEqual(c, expected)
