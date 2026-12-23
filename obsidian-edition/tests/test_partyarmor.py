"""The armour drawn on the party over its class outfits (partyarmor)."""
import os
import unittest
from pathlib import Path

from dsloader import art, partyarmor as pa, spritegear as sg, spriteparts as sp, sprites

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
            for step in kind.shades + kind.bits:
                self.assertLessEqual({int(c) for c in (step if isinstance(step, tuple) else (step,))}, fixed)
        for step in pa.BONE:
            for shade in step:
                self.assertIn(shade.wake, range(224, 232))


class CapArtTests(unittest.TestCase):
    def test_every_kind_has_a_cap_for_every_size(self):
        """party-caps.txt draws a left, a right and a side cap for each kind and size, in signs the kind has."""
        caps = pa._cap_art()
        for kind in {kind for _, kind in sg.PARTY_ARMOUR.values()}:
            for size in ("human", "giant", "man", "slim", "small"):
                with self.subTest(kind=kind.art, size=size):
                    left_right_side = caps[kind.art, size]
                    self.assertEqual(len(left_right_side), 3)
                    for cap in left_right_side:
                        self.assertEqual(len({len(row) for row in cap}), 1)
                        self.assertLessEqual(set("".join(cap)), {*"0123456789.", *"abcde"[:len(kind.bits)]})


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


class PlateTableTests(unittest.TestCase):
    def test_every_pose_of_a_body_is_listed(self):
        """party-plates.txt names every walking and fighting picture of each body it lists once, and its plates lie
        near the shoulders party-shoulders.txt has."""
        table, shoulders = pa._plate_table(), pa._shoulder_table()
        with open(pa.PLATES, encoding="utf-8") as lines:
            self.assertEqual(sum(not line.startswith("#") for line in lines), len(table))
        for body in {body for body, _, _ in table}:
            for combat, frames in ((False, sp.WALK_FRAMES), (True, 14)):
                for frame in range(frames):
                    with self.subTest(body=body, combat=combat, frame=frame):
                        plates = table[body, combat, frame]
                        self.assertTrue(plates)
                        self.assertEqual(len({plate.side for plate in plates}), len(plates))
                        for plate in plates:
                            self.assertEqual(len(pa._pieces(set(plate.signs))), 1, plate)
                            columns, rows = zip(*plate.signs)
                            self.assertLessEqual(max(columns) - min(columns), 5, plate)
                            self.assertTrue(3 <= max(rows) - min(rows) + 1 <= 5, plate)
                            self.assertTrue(any(min(abs(x - i) + abs(y - j) for i, j in plate.signs) < 9
                                                for x, y, _ in shoulders[body, combat, frame]), plate)


@unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the player's SEGOBJEX.GFF")
class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(sg.set_palette, list(sg._RGB))
        cls.pics = sprites.Dresser.for_game(None, str(Path(os.environ["DSUN_OBJECTS"]).parent)).pics

    def frames(self, figure, combat, armour, role):
        picture = self.pics.build(figure, combat, {}, armour, role=outfit(figure, role))
        return [art.decode_frame(picture, f)[2] for f in range(picture[4])]

    def changed(self, figure, combat, armour, role):
        """How many pixels ARMOUR changes in each picture."""
        bare, worn = self.frames(figure, combat, (), role), self.frames(figure, combat, armour, role)
        return [sum(a != b for r, q in zip(x, y) for a, b in zip(r, q)) for x, y in zip(bare, worn)]

    def test_every_kind_shows_and_the_class_stays(self):
        """On every race and class each kind shows from the front, unlike any other, and most of the figure is still
        the class's own clothes."""
        for figure in FIGURES:
            for role in ("Cleric", "Fighter", "Gladiator", "Psionicist" if figure in (308, 309) else "Thief"):
                ink = sum(p is not None for row in self.frames(figure, False, (), role)[3] for p in row)
                looks = set()
                for name, worn in SETS.items():
                    with self.subTest(figure=figure, role=role, kind=name):
                        looks.add(repr(self.frames(figure, False, worn, role)[3]))
                        changed = self.changed(figure, False, worn, role)[3]
                        self.assertGreater(changed, 8)
                        self.assertLess(changed, ink * .3)
                self.assertEqual(len(looks), len(SETS))

    def test_a_cap_shows_at_every_step(self):
        """A chest piece never blinks off while the party walks."""
        for figure in FIGURES:
            for role in ("Cleric", "Fighter", "Gladiator"):
                for frame, changed in enumerate(self.changed(figure, False, SETS["plate"][:1], role)):
                    with self.subTest(figure=figure, role=role, frame=frame):
                        self.assertGreater(changed, 2)

    def test_each_piece_alone(self):
        """An arm piece shows on one shoulder, a chest piece on both, a leg piece not at all."""
        chest, arms, legs = SETS["chain"]
        for figure in FIGURES:
            with self.subTest(figure=figure):
                one = self.changed(figure, False, (arms,), "Fighter")
                self.assertGreater(min(one), 2)
                for frame in (3, 7):  # (toward the viewer and away)
                    self.assertLess(one[frame], self.changed(figure, False, (chest,), "Fighter")[frame])
                self.assertFalse(any(self.changed(figure, False, (legs,), "Fighter")))

    def test_a_chest_and_an_arm_piece_of_two_kinds_both_show(self):
        """The arm piece's cap is on the right shoulder, the picture's left from the front and its right from behind."""
        chest, arms = SETS["leather"][0], SETS["plate"][1]
        for figure in FIGURES:
            leather, both = (self.frames(figure, False, worn, "Fighter") for worn in ((chest,), (chest, arms)))
            for frame, left in ((3, True), (7, False)):
                with self.subTest(figure=figure, frame=frame):
                    changed = [x for r, q in zip(leather[frame], both[frame]) for x, (a, b) in enumerate(zip(r, q)) if a != b]
                    self.assertTrue(changed)
                    middle = len(leather[frame][0]) / 2
                    self.assertEqual(sum(changed) / len(changed) < middle, left)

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

    def test_a_plate_lies_on_the_body(self):
        """On a body with plates of its own, metal stands at most a pixel out from the figure, in any class's clothes."""
        for figure in (301, 302):
            for combat in (False, True):
                for role in ("Cleric", "Fighter", "Gladiator", "Thief"):
                    bare, worn = (self.frames(figure, combat, armour, role) for armour in ((), SETS["plate"][:1]))
                    for frame, (before, after) in enumerate(zip(bare, worn)):
                        with self.subTest(figure=figure, combat=combat, role=role, frame=frame):
                            own, ink = ({(x, y) for y, row in enumerate(rows) for x, p in enumerate(row) if p is not None}
                                        for rows in (before, after))
                            self.assertLess(len(ink - own), 15)
                            self.assertFalse(ink - pa._near(own, pa.ROUND) - own)

    def test_a_cap_keeps_to_the_shoulder(self):
        """A cap stands at most a pixel above the body, and never out past its arm."""
        for figure in FIGURES:
            if figure in (300, 301, 302):  # (drawn to their own shoulders: test_a_plate_lies_on_the_body)
                continue
            for combat in (False, True):
                worn = self.frames(figure, combat, SETS["plate"], "Gladiator")
                for frame, bare in enumerate(self.frames(figure, combat, (), "Gladiator")):
                    with self.subTest(figure=figure, combat=combat, frame=frame):
                        self.assertFalse([(x, y) for y, row in enumerate(worn[frame]) for x, p in enumerate(row)
                                          if p is not None and bare[y][x] is None
                                          and (y + 1 == len(bare) or bare[y + 1][x] is None)])


if __name__ == "__main__":
    unittest.main()
