"""The armour drawn on the party over its class outfits (partyarmor)."""
import os
import unittest
from pathlib import Path

from dsloader import art, classoutfits as co, partyarmor as pa, spritegear as sg, spriteparts as sp, sprites

SETS = {"leather": (6, 7, 8), "ring": (9, 10, 11), "studded": (12, 13, 14), "bone scale": (15, 55, 56),
        "chain": (57, 58, 59), "plate": (88, 25, 26)}
FIGURES = range(300, 313)  # (a thri-kreen wears its own)


def outfit(figure, role):
    """ROLE's name in FIGURE's own outfits."""
    return {"Cleric": "Priest", "Fighter": "Warrior"}.get(role, role) if figure in (300, 301) else role


class DrawingTests(unittest.TestCase):
    def test_colours(self):
        """Every shade is one that no region of Shattered Lands changes, and the bone's are its own in the sequel."""
        kinds = {kind for _, kind in sg.PARTY_ARMOUR.values()}
        fixed = {*sg.STEADY, 254}  # (254 is the games' black, outside the ranges a region changes)
        for kind in kinds:
            for step in kind.shades:
                self.assertLessEqual({int(c) for c in (step if isinstance(step, tuple) else (step,))}, fixed)
        for step in pa.BONE:
            for shade in step:
                self.assertIn(shade.wake, range(224, 232))

    def test_a_limb_is_lit_whichever_way_it_lies(self):
        upright = pa._round({(x, y) for x in range(4) for y in range(12)})
        level = pa._round({(x, y) for x in range(12) for y in range(4)})
        self.assertGreater(upright[1, 6], upright[3, 6])
        self.assertGreater(level[6, 1], level[6, 3])


class ShoulderTableTests(unittest.TestCase):
    def test_every_pose_of_every_body_is_listed(self):
        """party-shoulders.txt names a shoulder for every walking and fighting picture of each body and half-elf."""
        table = pa._shoulder_table()
        layers = {layer for layer, _, _ in table}
        self.assertEqual(len(layers), 13)
        for layer in layers:
            for combat, frames in ((False, sp.WALK_FRAMES), (True, 14)):
                for frame in range(frames):
                    shoulders = table.get((layer, combat, frame), ())
                    with self.subTest(layer=layer, combat=combat, frame=frame):
                        self.assertTrue(shoulders)
                        lefts = [x for x, _, side in shoulders if side < 0]
                        rights = [x for x, _, side in shoulders if side > 0]
                        if lefts and rights:
                            self.assertLess(max(lefts), min(rights))


@unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the player's SEGOBJEX.GFF")
class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(sg.set_palette, list(sg._RGB))
        cls.pics = sprites.Dresser.for_game(None, str(Path(os.environ["DSUN_OBJECTS"]).parent)).pics

    def frames(self, figure, combat, armour, role):
        picture = self.pics.build(figure, combat, {}, armour, role=outfit(figure, role))
        return [art.decode_frame(picture, f)[2] for f in range(picture[4])]

    def test_every_kind_shows_and_the_class_stays(self):
        """On every race and class each kind shows from the front, unlike any other, and most of the figure is still
        the class's own clothes."""
        for figure in FIGURES:
            for role in ("Cleric", "Fighter", "Gladiator", "Psionicist" if figure in (308, 309) else "Thief"):
                bare = self.frames(figure, False, (), role)[3]
                ink = sum(p is not None for row in bare for p in row)
                looks = set()
                for name, worn in SETS.items():
                    with self.subTest(figure=figure, role=role, kind=name):
                        rows = self.frames(figure, False, worn, role)[3]
                        looks.add(repr(rows))
                        self.assertEqual(len(rows), len(bare))
                        changed = sum(a != b for r, q in zip(bare, rows) for a, b in zip(r, q))
                        self.assertGreater(changed, min(12, ink * .05))  # (a halfling is small)
                        self.assertLess(changed, ink * .55)
                self.assertEqual(len(looks), len(SETS))

    def test_each_piece_alone(self):
        """A chest piece, an arm piece and a leg piece each show on their own, on different pixels."""
        for figure in FIGURES:
            bare = self.frames(figure, False, (), "Fighter")[3]
            places = []
            for item in SETS["chain"]:
                rows = self.frames(figure, False, (item,), "Fighter")[3]
                places.append({(x, y) for y, (r, q) in enumerate(zip(bare, rows)) for x, (a, b) in enumerate(zip(r, q)) if a != b})
                self.assertGreater(len(places[-1]), 3, (figure, item))
            chest, arms, legs = places
            self.assertFalse(chest & legs or arms & legs, figure)

    def test_no_loose_pixels(self):
        """Armour never leaves a pixel of its own away from the figure."""
        for figure in FIGURES:
            for combat in (False, True):
                for worn in (SETS["bone scale"], SETS["plate"]):
                    for frame, rows in enumerate(self.frames(figure, combat, worn, "Gladiator")):
                        ink = {(x, y) for y, row in enumerate(rows) for x, p in enumerate(row) if p is not None}
                        with self.subTest(figure=figure, combat=combat, frame=frame):
                            bare = self.frames(figure, combat, (), "Gladiator")[frame]
                            own = {(x, y) for y, row in enumerate(bare) for x, p in enumerate(row) if p is not None}
                            lone = {(x, y) for x, y in ink - own
                                    if not any((x + i, y + j) in ink for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)}
                            self.assertFalse(lone)


if __name__ == "__main__":
    unittest.main()
