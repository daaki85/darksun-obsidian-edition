"""Walking belt loops stay on the anatomical side as the figure turns."""
import unittest
from types import SimpleNamespace

from dsloader import spritehips as hips, spriteparts as parts


class WalkingHips(unittest.TestCase):
    def test_orientation(self):
        for model in parts.MODELS:
            for frame, facing in enumerate(parts.WALK_FACING):
                with self.subTest(model=model, frame=frame):
                    rx, ry = hips.anchor(model, frame, "right")
                    lx, ly = hips.anchor(model, frame, "left")
                    right = hips.attitude(model, frame, "right")
                    left = hips.attitude(model, frame, "left")
                    self.assertEqual(ry - ly, int(facing == parts.SIDE))
                    self.assertNotEqual(rx, lx)
                    self.assertEqual(rx > lx, facing == parts.BACK)
                    self.assertEqual(right > 90, facing != parts.BACK)
                    self.assertEqual(left > 90, facing != parts.FRONT)
                    self.assertTrue(0 < right < 180 and 0 < left < 180)

    def test_half_elf_profile_uses_each_loops_row(self):
        own = SimpleNamespace(at=lambda x, y: x + (y % 2))
        for model in (2061, 2099):
            for frame, facing in enumerate(parts.WALK_FACING):
                if facing == parts.SIDE:
                    for hand in ("right", "left"):
                        x, y = hips.anchor(model, frame, hand)
                        self.assertEqual(hips.anchor(model, frame, hand, own), (own.at(x, y), y))

    def test_unregistered_pose_has_no_loop(self):
        for args in ((0, 0, "right"), (2095, -1, "left"),
                     (2095, parts.WALK_FRAMES, "right"), (2095, 0, "other")):
            self.assertIsNone(hips.anchor(*args))
