"""Weapon grips use native pose coordinates before a half-elf's width adjustment."""
import unittest
from types import SimpleNamespace

from dsloader import spritegrips as grips, spriteparts as sp


class GripTests(unittest.TestCase):
    def test_melee_and_recoil_have_two_anchors_but_bow_and_fallen_keep_found(self):
        for model in sp.MODELS:
            for frame in range(sp.COMBAT_FRAMES):
                with self.subTest(model=model, frame=frame):
                    found = {"right": (0, 0)}
                    result = grips.positioned([], model, frame, True, None, found)
                    if frame in sp.BOW_FRAMES or frame == sp.DEAD_FRAME:
                        self.assertEqual(result, found)
                    else:
                        self.assertEqual(set(result), {"left", "right"})
                        self.assertNotEqual(result["left"], result["right"])
                    self.assertEqual(found, {"right": (0, 0)})

    def test_dwarf_woman_first_strike_and_mul_recoil(self):
        self.assertEqual(grips.combat_hands(2053, 0), ((1, 11), (18, 11)))
        self.assertEqual(grips.combat_hands(2055, 0), ((12, 1), (3, 13)))
        self.assertEqual(grips.combat_hands(2093, 12), ((3, 15), (19, 1)))
        self.assertIsNone(grips.combat_hands(9999, 0))

    def test_half_elf_rear_walk_locates_skin_before_narrowing(self):
        source = [[None] * 18 for _ in range(16)]
        source[14][13] = 249
        source[14][14] = source[9][3] = 132
        own = SimpleNamespace(source=source, source_parts=SimpleNamespace(hands={}),
                              at=lambda x, y: x - 1 if x > 6 else x)
        self.assertEqual(grips.positioned([], 2099, 7, False, own, {}),
                         {"right": (13, 14), "left": (3, 9)})

    def test_upper_claws_override_lower_bands(self):
        rows = [[None] * 28 for _ in range(14)]
        rows[9][1] = 249
        rows[10][1] = 201
        rows[12][27] = 181
        self.assertEqual(grips.positioned(rows, sp.KREEN, 0, False, None, {"right": (4, 13)}),
                         {"right": (1, 10), "left": (27, 12)})

    def test_half_giant_stride_uses_separate_native_palms(self):
        """The weapon's hand first: facing the viewer, the one to the right of the picture."""
        for model, pair in ((2072, ((29, 22), (3, 22))), (2074, ((27, 22), (3, 22)))):
            self.assertEqual(grips.positioned([], model, 0, False, None, {}),
                             {"right": pair[0], "left": pair[1]})

    def test_supporting_cuff_radius_and_vertical_tie_break(self):
        rows = [[None] * 6 for _ in range(6)]
        rows[4][4] = 249
        self.assertEqual(grips.supporting_wrist(rows, (0, 0), 2095), (0, 0))
        rows[4][3] = 250
        self.assertEqual(grips.supporting_wrist(rows, (0, 0), 2095), (3, 4))
        rows[5][0] = 249
        self.assertEqual(grips.supporting_wrist(rows, (0, 0), 2095), (0, 5))
