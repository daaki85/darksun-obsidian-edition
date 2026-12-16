"""Codex's #939, both games: the half-giants' and halflings' raised bow (combat frames 10 and 11) was found as
their head, so a Fighter's helm band drew at the bow's tip, above the figure, or nowhere. Those frames now take
greyhair's hand-placed heads: the band sits on the crown, as in frame 9. With the game's files (DSUN_SL, and
DSUN_WOTR for Wake of the Ravager's colours)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import art, greyhair, gff, ravdress, sprites, spritegear  # noqa: E402
from dsloader.files import find_file  # noqa: E402

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
GEAR = {"missile": (1, 0), "ammo": (62, 0)}
HELM = dict(GEAR, helm=(89, 4))


def _changed(a, b, frame):
    fa, fb = art.decode_frame(a, frame)[2], art.decode_frame(b, frame)[2]
    top = next(y for y, r in enumerate(fa) if any(p is not None for p in r))
    return top, [(x, y) for y, (ra, rb) in enumerate(zip(fa, fb)) for x, (pa, pb) in enumerate(zip(ra, rb)) if pa != pb]


@unittest.skipUnless(SL and find_file(SL, "SEGOBJEX.GFF"), "needs Shattered Lands' files (DSUN_SL)")
class BowHelmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        chunks = gff.read_gff(open(find_file(SL, "SEGOBJEX.GFF"), "rb").read())
        spritegear.set_palette(list(art.palette_colours(
            gff.read_gff(open(find_file(SL, "GPLDATA.GFF"), "rb").read())[("PAL ", 1)])))
        cls.pics = sprites.Pictures(chunks)

    def _check(self, build):
        for obj in (308, 309, 310, 311):
            model = self.pics.model(obj)
            plain, helm = build(obj, GEAR), build(obj, HELM)
            for frame in (10, 11):
                with self.subTest(obj=obj, frame=frame):
                    top, changed = _changed(plain, helm, frame)
                    crown = greyhair.HEADS[(model, True, frame)][0]
                    self.assertGreaterEqual(len(changed), 6)
                    self.assertGreater(min(y for _, y in changed) - top, crown)  # (below the crown: on the head)
            self.assertEqual(_changed(plain, helm, 13)[1], [])  # (dead: no helm)

    def test_shattered_lands(self):
        self._check(lambda obj, gear: self.pics.build(obj, True, gear, (), role="fighter"))

    @unittest.skipUnless(WOTR and find_file(WOTR, "RESOURCE.GFF"), "needs Wake of the Ravager's files (DSUN_WOTR)")
    def test_wake_of_the_ravager(self):
        sources = ravdress.Sources.from_files(SL, WOTR)
        self._check(lambda obj, gear: sources.pictures(obj, "fighter", gear)[1])


class ModelsTests(unittest.TestCase):
    def test_bow_heads_placed(self):
        for model in spritegear.BOW_HEAD_MODELS:
            for frame in (10, 11):
                self.assertIn((model, True, frame), greyhair.HEADS)


if __name__ == "__main__":
    unittest.main()
