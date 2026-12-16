"""Helm bands in bow poses, with the original and recoloured figures (#939)."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import art, gff, ravdress, spritegear, sprites  # noqa: E402
from dsloader.files import find_file  # noqa: E402

SL, WOTR = os.getenv("DSUN_SL"), os.getenv("DSUN_WOTR")
BOW = {"missile": (1, 0), "ammo": (62, 0)}

# Visible band in frames 9, 10 and 11, measured on the unpadded figures.
# Each tuple gives the brow row, columns along it and columns one row lower.
BANDS = {
    308: [(3, range(8, 15), (7, 15)), (7, range(8, 15), (7, 15)), (7, range(10, 17), (9, 17))],
    309: [(4, range(8, 15), (7, 15)), (7, range(8, 15), (7, 15)), (6, range(12, 19), (11, 19))],
    310: [(2, range(5, 10), (4, 10)), (5, range(3, 8), (2, 8)), (4, range(6, 11), (5, 11))],
    311: [(1, range(4, 9), (9,)), (5, range(5, 10), (4, 10)), (4, range(7, 12), (6, 12))],
}


def changed(a, b, frame):
    rows = art.decode_frame(a, frame)[2]
    helm = art.decode_frame(b, frame)[2]
    return {(x - sprites.PAD, y - sprites.PAD) for y, row in enumerate(rows)
            for x, pixel in enumerate(row) if pixel != helm[y][x]}


@unittest.skipUnless(SL and find_file(SL, "SEGOBJEX.GFF"), "needs DSUN_SL")
class BowHelmTests(unittest.TestCase):
    def check_bands(self, build):
        for obj, bands in BANDS.items():
            plain = build(obj, None, BOW)
            for role in (None, "Fighter"):
                bare = plain if role is None else build(obj, role, BOW)
                if role:
                    self.assertTrue(changed(plain, bare, 10), "outfit missing")
                helm = build(obj, role, dict(BOW, helm=(89, 4)))
                for frame, (y, brow, ends) in enumerate(bands, 9):
                    with self.subTest(obj=obj, role=role, frame=frame):
                        expected = {(x, y) for x in brow} | {(x, y + 1) for x in ends}
                        if role and obj == 309 and frame == 10:
                            expected -= {(9, 7), (11, 7)}  # raised forearm in front
                        self.assertEqual(changed(bare, helm, frame), expected)
                self.assertFalse(changed(bare, helm, 13))  # fallen

    def test_shattered_lands(self):
        chunks = gff.read_gff(Path(find_file(SL, "SEGOBJEX.GFF")).read_bytes())
        gpl = gff.read_gff(Path(find_file(SL, "GPLDATA.GFF")).read_bytes())
        spritegear.set_palette(list(art.palette_colours(gpl[("PAL ", 1)])))
        pics = sprites.Pictures(chunks)
        self.check_bands(lambda obj, role, gear: pics.build(obj, True, gear, (), role=role))

    @unittest.skipUnless(WOTR and find_file(WOTR, "RESOURCE.GFF"), "needs DSUN_WOTR")
    def test_wake_of_the_ravager(self):
        sources = ravdress.Sources.from_files(SL, WOTR)
        self.check_bands(lambda obj, role, gear: sources.pictures(obj, role, gear)[1])
