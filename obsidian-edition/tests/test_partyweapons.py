"""The party's weapons lifted from the game's own art (partyweapons, party-weapons.txt)."""
import os
import unittest
from pathlib import Path
from unittest import mock

from dsloader import art, game, partyweapons as pw, specialize, spritegear as sg, spritegrips, \
    spriteparts as sp, sprites

SWORD, SHORT, STAFF, CAHULAKS, SHIELD = 63, game.SHORT_SWORD_TYPE, 3, 21, 4
BLADES = ("dagger", "short sword", "sword", "great sword")
FIGURES = range(300, 314)
HELD_FRAMES = [(False, f) for f in range(sp.WALK_FRAMES)] + [(True, f) for f in (*range(9), pw.HIT_FRAME)]


class DrawingTests(unittest.TestCase):
    """The drawings themselves: no game file needed."""

    def test_every_weapon_has_a_drawing(self):
        """Every weapon type (the game's and the Loader's, as specialization sorts them), in every pose of every
        body: a new warrior's bone short sword was once drawn as nothing."""
        self.assertEqual(sorted(t for t in specialize.KIND_OF_TYPE if t not in sg.WEAPON_SHAPES), [])
        kinds = {pw.kind_of(t) for t in sg.WEAPON_SHAPES} - {None}
        self.assertEqual(kinds, set(pw.ONE_HANDED + pw.LONG))
        for body in (pw.PEOPLE, pw.HALF_GIANTS, pw.THRI_KREEN):
            shapes = pw.drawings(body)
            for kind in kinds:
                for pose in range(pw.HIT):
                    self.assertIn((kind, pose), shapes, body)

    def test_what_is_no_weapon_in_the_hand(self):
        for shape in (sg.SHIELD, sg.BOW, sg.SLING, sg.CHATKCHA):
            for item_type in (t for t, s in sg.WEAPON_SHAPES.items() if s == shape and t not in pw.KINDS):
                self.assertIsNone(pw.kind_of(item_type))

    def test_lengths(self):
        """A dagger is shorter than a short sword, that than a long one, and a two-handed one is the longest."""
        for body in (pw.PEOPLE, pw.HALF_GIANTS, pw.THRI_KREEN):
            reach = [max(x * x + y * y for x, y, *_ in pw.drawings(body)[kind, 2])
                     for kind in ("dagger", "short sword", "sword", "great sword")]
            self.assertEqual(reach, sorted(set(reach)), body)

    def test_colours(self):
        """Each material's colours are steady ones (no region changes them), a wooden handle the same on all; what
        a spell made glows all over; a named blade has its own colours."""
        for ramp in (pw.WOOD, *pw.BLADES.values(), *pw.HEADS.values()):
            self.assertTrue(set(ramp) <= set(sg.STEADY), ramp)
        heads = {pw.paint_of((SWORD, material)).head for material in (1, 2, 3, 4)}
        self.assertEqual(len(heads), 4)
        for material in range(5):
            plain = pw.paint_of((22, material))
            self.assertEqual((plain.wood, plain.shine), (pw.WOOD, ()))
        self.assertEqual(pw.paint_of((SWORD, 4, sg.MAGIC, sg.BLUE_GLOW)).shine, sg.GLOWS[sg.BLUE_GLOW])
        self.assertTrue(set(pw.paint_of((44, 1, "Kreenfang")).head) & set(sg.GLOWS[sg.GREEN_GLOW]))
        for item_type, glow in ((sg.FLAME_BLADE, sg.FIRE_GLOW), *sg.SPELL_WEAPONS.items()):
            whole = pw.paint_of((item_type, 0))
            self.assertTrue(set(whole.head) | set(whole.wood) <= set(sg.GLOWS[glow]))

    def test_the_shine(self):
        """A magic weapon shimmers on some of its head's light pixels, its handle plain; a staff, all of wood, has a
        few glints along it."""
        for (kind, pose), cells in pw.drawings(pw.PEOPLE).items():
            shining = pw._shining(cells)
            wooden = all(wood for _, _, _, wood, _ in cells)
            for x, y, shade, wood, _ in cells:
                if (x, y) in shining:
                    self.assertEqual(wood, wooden, (kind, pose))
                    self.assertGreaterEqual(shade, 2 if wooden else 3)
            if wooden and cells:
                self.assertLessEqual(len(shining), len(cells) / 5 + 1, (kind, pose))

    def test_fingers_in_front(self):
        """The hand closes round the handle, and what is behind the body stays there."""
        body = [[139] * 60 for _ in range(60)]
        x, y = pw.fist(2095, 1, True)
        out = [r[:] for r in body]
        pw.draw(out, 2095, 1, True, [(SWORD, 4)], 20)
        self.assertEqual(out[y + 20][x + 20], 139)
        self.assertNotEqual(out, body)
        out = [r[:] for r in body]
        behind = next(pose for pose in range(sp.WALK_FRAMES) if pw.drawings(pw.PEOPLE)["sword", pose]
                      and not any(front for *_, front in pw.drawings(pw.PEOPLE)["sword", pose]))
        pw.draw(out, 2095, behind, False, [(SWORD, 4)], 20)
        self.assertEqual(out, body)

    def test_nothing_held_in_the_bows_frames(self):
        for frame in (*sp.BOW_FRAMES, sp.DEAD_FRAME):
            out = [[None] * 60 for _ in range(60)]
            pw.draw(out, 2095, frame, True, [(SWORD, 4)], 20)
            self.assertEqual(out, [[None] * 60] * 60)

    def test_a_second_weapon(self):
        """In the other fist, in every pose; hidden by the body in one, walking away with that arm swung forward."""
        for model in sp.MODELS:
            for combat, frame in HELD_FRAMES:
                with self.subTest(model=model, combat=combat, frame=frame):
                    self.assertNotEqual(pw.fist(model, frame, combat), pw.fist(model, frame, combat, second=True))
                    one, two = ([[None] * 90 for _ in range(90)] for _ in range(2))
                    pw.draw(one, model, frame, combat, [(SWORD, 4)], 30)
                    pw.draw(two, model, frame, combat, [(SWORD, 4), (SHORT, 4)], 30)
                    self.assertTrue(all(b == a for r, q in zip(one, two) for a, b in zip(r, q) if a is not None))
                    if combat or frame != 9:
                        self.assertNotEqual(one, two)


@unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the player's SEGOBJEX.GFF")
class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(sg.set_palette, list(sg._RGB))
        cls.pics = sprites.Dresser.for_game(None, str(Path(os.environ["DSUN_OBJECTS"]).parent)).pics

    def frames(self, obj, combat, gear, role=None):
        picture = self.pics.build(obj, combat, gear, (), role=role)
        return [art.decode_frame(picture, f)[2] for f in range(picture[4])]

    def test_weapons_fit_their_pictures(self):
        """No weapon is cut at a side or the top of any figure's picture; in the ground go only a long one's end
        or a blade's tip."""
        for model in sp.MODELS:
            for combat, frame in HELD_FRAMES:
                rows = self.pics.own(model + combat)[frame]
                side, top = pw.room(model, combat, frame or (0 if combat else pw.STANDING))
                for second in (False, True):
                    fx, fy = pw.fist(model, frame, combat, second=second)
                    for kind in pw.ONE_HANDED if second else pw.ONE_HANDED + pw.LONG:
                        item = next(t for t in sg.WEAPON_SHAPES if pw.kind_of(t) == kind)
                        with self.subTest(model=model, combat=combat, frame=frame, kind=kind, second=second):
                            out = [[None] * 160 for _ in range(160)]
                            pw.draw(out, model, frame, combat, [(item, 4)] * (1 + second), 60)
                            ink = {(x - 60, y - 60) for y, r in enumerate(out) for x, c in enumerate(r) if c is not None}
                            self.assertLessEqual(sum(not -side <= x < len(rows[0]) + side for x, _ in ink), 1)
                            self.assertGreaterEqual(min(y for _, y in ink), -top) if ink else None
                            self.assertLess(sum(y >= len(rows) for _, y in ink), len(ink) / 3 + 1)

    def test_no_weapon_floats(self):
        """What shows of a weapon touches whoever holds it, in the finished picture. A blade's handle is a thin dark
        gray, which goes unseen on the desert's ground: its light part alone has to reach."""
        club = (next(t for t in sg.WEAPON_SHAPES if pw.kind_of(t) == "club"), 4)
        for obj in FIGURES:
            for combat in (False, True):
                with mock.patch.object(pw, "draw"):
                    bare = self.frames(obj, combat, {"right": club})
                one = self.frames(obj, combat, {"right": club})
                for kind in pw.ONE_HANDED + pw.LONG:
                    item = (next(t for t in sg.WEAPON_SHAPES if pw.kind_of(t) == kind), 4)
                    head = pw.paint_of(item).head
                    unseen = set(head[:3]) - set(head[3:]) if kind in BLADES else set()
                    held = [(bare, {"right": item})] + [(one, {"right": club, "left": item})] * (kind in pw.ONE_HANDED)
                    for before, gear in held:
                        for frame, (rows, was) in enumerate(zip(self.frames(obj, combat, gear), before)):
                            shown, body = set(), set()
                            for y, (row, old) in enumerate(zip(rows, was)):
                                for x, (new, there) in enumerate(zip(row, old)):
                                    if new is not None and new != there:
                                        shown.update([(x, y)] if new not in unseen else [])
                                    elif new is not None:
                                        body.add((x, y))
                            with self.subTest(figure=obj, combat=combat, frame=frame, kind=kind, second="left" in gear):
                                self.assertTrue(not shown or any((x + i, y + j) in body for x, y in shown
                                                                 for i in (-1, 0, 1) for j in (-1, 0, 1)))

    def test_the_arm_on_a_shaft_is_whole(self):
        """A two-handed weapon goes through the hand and behind the arm that holds it: a shaft over the elbow or the
        wrist cut the arm in two."""
        for model in sp.MODELS:
            for combat, frame in HELD_FRAMES:
                rows = self.pics.own(model + combat)[frame]
                lines = pw.arms(model, frame, combat)
                on = pw._on(lines, model)
                hand = lines[0][-1]
                for kind in pw.LONG:
                    item = next(t for t in sg.WEAPON_SHAPES if pw.kind_of(t) == kind)
                    out = [[None] * 160 for _ in range(160)]
                    for y, row in enumerate(rows):
                        out[y + 60][60:60 + len(row)] = row
                    pw.draw(out, model, frame, combat, [(item, 4)], 60)
                    with self.subTest(model=model, combat=combat, frame=frame, kind=kind):
                        self.assertEqual([], [(x, y) for y, row in enumerate(rows) for x, c in enumerate(row)
                                              if c is not None and on(x, y) and out[y + 60][x + 60] != c])
                        bare = [[None] * 160 for _ in range(160)]
                        pw.draw(bare, model, frame, combat, [(item, 4)], 60)
                        self.assertTrue(any(bare[hand[1] + 60 + j][hand[0] + 60 + i] is not None
                                            for i in (-1, 0, 1) for j in (-1, 0, 1)))

    def test_the_hand_the_shield_and_the_torch(self):
        """The arm that holds no weapon has the shield or the torch: never the weapon's own fist."""
        for model in sp.MODELS:
            for combat, frame in HELD_FRAMES:
                rows = self.pics.own(model + combat)[frame]
                hands = spritegrips.positioned(rows, model, frame, combat, None, sp.parts(rows, model, frame, combat).hands)
                if "left" in hands and (combat or frame != 13):  # (13: the arms pass each other, seen from the side)
                    x, y = pw.fist(model, frame, combat)
                    a, b = hands["left"]
                    with self.subTest(model=model, combat=combat, frame=frame):
                        self.assertGreater(abs(a - x) + abs(b - y), 4)

    def drawn(self, model, frame, kind, combat=False, second=False):
        """{(x, y): colour} of a KIND in MODEL's FRAME, on an empty picture padded by 60."""
        item = (next(t for t in sg.WEAPON_SHAPES if pw.kind_of(t) == kind), 4)
        out = [[None] * 160 for _ in range(160)]
        pw.draw(out, model, frame, combat, [item] * (1 + second), 60)
        return {(x - 60, y - 60): c for y, row in enumerate(out) for x, c in enumerate(row) if c is not None}

    def test_a_long_weapon_keeps_its_height(self):
        """Standing and walking toward the viewer or away, its top stays as high over the ground: lifted from a
        picture of its own in each step, a staff grew, shrank and hopped by up to six rows."""
        for model in sp.MODELS:
            if model == sp.KREEN:
                continue
            for kind in pw.LONG:
                with self.subTest(model=model, kind=kind):
                    tops = {len(self.pics.own(model)[frame]) - min(y for _, y in self.drawn(model, frame, kind))
                            for frame in pw.TOWARD + pw.AWAY}
                    self.assertLessEqual(max(tops) - min(tops), 1)

    def test_a_weapon_shows_in_every_step(self):
        """Walking toward the viewer or away it neither goes nor shrinks to a dot: the game's own swordsman, whose
        pictures these were, shows his sword whole in one step of four."""
        for obj in FIGURES:
            model = self.pics.model(obj)
            if model == sp.KREEN:
                continue
            for kind in pw.ONE_HANDED:
                item = (next(t for t in sg.WEAPON_SHAPES if pw.kind_of(t) == kind), 4)
                with mock.patch.object(pw, "draw"):
                    bare = self.frames(obj, False, {"right": item})
                shown = [sum(c is not None and c != old for r, q in zip(new, was) for c, old in zip(r, q))
                         for new, was in zip(self.frames(obj, False, {"right": item}), bare)]
                for steps in (pw.TOWARD[1:], pw.AWAY[1:]):
                    with self.subTest(figure=obj, kind=kind, steps=steps):
                        self.assertGreater(min(shown[f] for f in steps), max(shown[f] for f in steps) / 3)

    def test_the_half_giants_carry_theirs_in_the_forward_hand(self):
        """In the side walk's second step the near arm is still held out, where the people's is back at the hip."""
        for model in (m for m, body in pw.BODIES.items() if body == pw.HALF_GIANTS):
            for frame in (11, 12, 13, 14):
                x, _ = pw.fist(model, frame, False)
                with self.subTest(model=model, frame=frame):
                    self.assertGreater(x, pw.fist(model, frame, False, second=True)[0])
                    self.assertGreater(x, len(self.pics.own(model)[frame][0]) * 3 / 4)

    def test_the_dwarf_woman_keeps_the_hand(self):
        """The first picture of her blow is the one she stands in, so her weapon stays as it is there."""
        self.assertEqual(self.pics.own(pw.DWARF_WOMAN)[0], self.pics.own(pw.DWARF_WOMAN + 1)[0])
        for kind in pw.ONE_HANDED + pw.LONG:
            with self.subTest(kind=kind):
                self.assertEqual(self.drawn(pw.DWARF_WOMAN, 0, kind), self.drawn(pw.DWARF_WOMAN, 0, kind, combat=True))

    def test_cahulaks_are_a_pair(self):
        """One item, one in each hand; two items are no more than that."""
        for obj in FIGURES:
            for combat in (False, True):
                single = self.frames(obj, combat, {"right": (CAHULAKS, 1)})
                self.assertEqual(single, self.frames(obj, combat, {"right": (CAHULAKS, 1), "left": (CAHULAKS, 1)}))
                self.assertNotEqual(single, self.frames(obj, combat, {"right": (CAHULAKS, 1), "left": (SHIELD, 0)}))

    def test_a_weapon_in_either_slot(self):
        """Alone, it is in the hand the game's own people use, whichever slot it is worn in."""
        for obj in FIGURES:
            for combat in (False, True):
                self.assertEqual(self.frames(obj, combat, {"right": (SWORD, 4)}), self.frames(obj, combat, {"left": (SWORD, 4)}))

    def test_the_small_figure(self):
        """The first frame, which the inventory shows in a box 32 rows high, is no taller for a weapon; a half-giant
        is taller than the box in the game's own picture."""
        for obj in FIGURES:
            own = len(self.pics.own(self.pics.model(obj))[0])
            small = self.frames(obj, False, {"right": (STAFF, 0)})[pw.SMALL]
            self.assertLessEqual(len(small), max(32, own + 2))


if __name__ == "__main__":
    unittest.main()
