"""Exercise the fitted party renderer, including the Tyr colour conversion."""
import os
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, game, ravdress, spritegear as sg, spriterelease


@unittest.skipUnless(os.getenv("DSUN_SL") and os.getenv("DSUN_WOTR"), "needs both games")
class EquipmentArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(sg.set_palette, list(sg._RGB))
        cls.source = ravdress.Sources.from_files(os.environ["DSUN_SL"], os.environ["DSUN_WOTR"])
        assert cls.source

    def picture(self, gear, obj=300, role="Gladiator", combat=True):
        return self.source.pics.build(obj, combat, gear, (), role=role)

    def test_release_only_and_real_bow_control(self):
        bow = {"missile": (1, 0), "ammo": (62, 0)}
        original = self.picture(bow)
        with patch.dict(spriterelease.GRIPS, {}, clear=True):
            self.assertEqual(original, self.picture(bow))
        for obj, role in ((300, "Gladiator"), (307, "Fighter"), (308, "Ranger"), (311, "Cleric")):
            shots = set()
            for kind in (game.JAVELIN_TYPE, 64, game.STAFF_SLING_TYPE, game.DARTS_TYPE, 48):
                gear = {"missile": (kind, 3)}
                with patch.dict(spriterelease.GRIPS, {}, clear=True):
                    old = self.picture(gear, obj, role)
                new = self.picture(gear, obj, role)
                self.assertEqual(new[4], old[4])
                for f in range(old[4]):
                    a, b = [art.decode_frame(pic, f) for pic in (old, new)]
                    self.assertEqual(a[:2], b[:2])
                    self.assertEqual(a != b, f in (9, 10, 11), (obj, kind, f))
                shots.add(repr(art.decode_frame(new, 11)))
            self.assertEqual(len(shots), 5)

    def test_half_elf_shields_in_both_palettes(self):
        def banks(gear, wake):
            if wake:
                return self.source.pictures(307, "Fighter/Preserver", gear)
            return [self.picture(gear, 307, "Fighter/Preserver", combat) for combat in (False, True)]

        for wake in (False, True):
            colours = self.source.colours
            palette = dict(colours.stable) if wake else {i: colours.sl[i] for i in sg.STEADY}
            bare = banks({}, wake)
            for item, highlight in (((16, 0), 206), ((4, 5), 194)):
                boss = colours(highlight) if wake else highlight
                geared = banks({"left": item}, wake)
                for combat, (plain, drawn) in enumerate(zip(bare, geared)):
                    with self.subTest(wake=wake, item=item, combat=combat):
                        self.assertEqual(drawn[4], plain[4])
                        brown = set()
                        for frame in range(drawn[4]):
                            a, b = (art.decode_frame(pic, frame)[2] for pic in (plain, drawn))
                            ink = Counter(y for row, new in zip(a, b)
                                          for x, y in zip(row, new) if x != y)
                            self.assertLessEqual(ink.pop(boss, 0), 1)
                            brown.update(ink)
                        self.assertGreaterEqual(len(brown), 3)
                        self.assertLessEqual(max(palette[boss]), 130)
                        for index in brown:
                            r, g, b = palette[index]
                            self.assertTrue(110 >= r > g > b and g >= 24, (index, r, g, b))

    def test_shine_colours_and_frame_size(self):
        def shine(rows):
            return Counter(c for row in rows for c in row if c is not None and (1 <= c <= 15 or 240 <= c <= 248))
        for item in ((63, 4, sg.MAGIC), (2, 4, sg.MAGIC, 2), (44, 1, "Kreenfang"),
                     (115, 4, "Shadowseeker", 3), (sg.FLAME_BLADE, 4), (game.METAL_SHIELD_TYPE, 4, sg.MAGIC)):
            gear = {"left" if item[0] == game.METAL_SHIELD_TYPE else "right": item}
            for combat in (False, True):
                with patch.dict(spriterelease.GRIPS, {}, clear=True):
                    old = self.picture(gear, combat=combat)
                new = self.picture(gear, combat=combat)
                if item[0] == sg.FLAME_BLADE:
                    self.assertEqual(old, new)
                for f in range(old[4]):
                    a, b = [art.decode_frame(pic, f) for pic in (old, new)]
                    self.assertEqual(a[:2], b[:2])
                    self.assertEqual(shine(a[2]), shine(b[2]), (item, combat, f))

    def test_distinct_athasian_heads_and_bare_body(self):
        with patch.dict(spriterelease.GRIPS, {}, clear=True):
            bare = self.picture({})
        for types in ((3, game.DOUBLE_SPEAR_TYPE), (19, game.TRIKAL_TYPE),
                      (44, game.LOTULIS_TYPE), (63, game.METAL_TWOHAND_SWORD_TYPE)):
            self.assertEqual(len({self.picture({"right": (t, 4)}) for t in types}), 2)
        self.assertEqual(bare, self.picture({}))

    def test_tyr_close_javelin_never_displaces_a_hand_weapon(self):
        def frame(gear):
            return art.decode_frame(self.source.pictures(300, "Gladiator", gear)[1], 7)
        plain = {"missile": (game.JAVELIN_TYPE, 3)}
        # Hold the belt material constant while changing the missile kind.
        ranged = {"missile": (game.METAL_JAVELIN_TYPE, 3)}
        self.assertNotEqual(frame(plain), frame(ranged))
        sword = {"right": (63, 4)}
        self.assertEqual(frame(dict(plain, **sword)), frame(dict(ranged, **sword)))
        with patch("dsloader.areaitems.overlay") as overlay:
            self.assertEqual(frame(dict(plain, **{"area-9": "vest"})), frame(plain))
            self.assertTrue(any(call.args[4] for call in overlay.call_args_list))
        with patch("dsloader.areaitems.overlay"):
            self.assertEqual(frame(dict(plain, **{"area-3": "blade"})), frame(ranged))

    def test_half_giant_uses_the_same_single_grip_for_each_hand(self):
        for obj in (308, 309):
            for combat in (False, True):
                for hand in ("right", "left"):
                    gear = {hand: (2, 4)}
                    def placements():
                        with patch.object(sg, "draw_weapon", wraps=sg.draw_weapon) as draw:
                            self.picture(gear, obj, "Fighter", combat)
                            return [call.args[2:5] for call in draw.call_args_list]
                    with patch.dict(spriterelease.GRIPS, {}, clear=True):
                        native = placements()
                    self.assertTrue(native)
                    self.assertEqual(placements(), native)

    def test_materials_and_shield_do_not_replace_the_sword(self):
        for combat in (True, False):
            def build(right, shield=None):
                kit = {"right": right}
                if shield is not None:
                    kit["left"] = shield
                return self.picture(kit, combat=combat)
            self.assertEqual(len({build((22, mat)) for mat in range(5)}), 5)
            sword = (63, 4)
            shields = ((16, 0), (4, 5), (game.METAL_SHIELD_TYPE, 4))
            self.assertEqual(len({build(sword, shield) for shield in shields}), 3)
            for shield in shields:
                self.assertNotEqual(build(sword, shield), self.picture({"left": shield}, combat=combat))
