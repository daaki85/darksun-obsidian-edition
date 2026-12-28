"""Keep the walk warning in sync with the live map when the pointer stays still."""

import struct
import unittest

import test_aoo as fixture
from dsloader import aoo, hover, ravlog, squares, targeting, usable


class WalkWarningTests(unittest.TestCase):
    def test_same_mover_and_target_after_walk_map_changes(self):
        for wake in (False, True):
            with self.subTest(wake=wake):
                if wake:
                    ravlog.apply_layout()
                try:
                    self.check_warning()
                finally:
                    if wake:
                        ravlog.restore_layout()

    def check_warning(self):
        gd = fixture.Game(points=30)
        mem, ds = gd.guest.mem, gd.ds * 16
        if aoo.PAIRS_IN_TAIL:
            start = fixture.TAIL_SEG * 16 + fixture.PAIRS_OFF
            mem[start:start + 2 * aoo.PAIRS] = b"\xff\xff" * aoo.PAIRS
        for thing, row in ((fixture.MOVER, 50), (fixture.FOE, 49)):
            at = ds + aoo.POSITIONS + thing * aoo.POSITION_SIZE
            struct.pack_into("<HH", mem, at, 808, row * 16 + 8)

        # Camera at (640, 720) puts the walk pointer over (50, 52).
        struct.pack_into("<hh", mem, ds + targeting.CAMERA, 640, 720)
        struct.pack_into("<hh", mem, ds + targeting.POINTER, 168, 120)
        struct.pack_into("<HH", mem, ds + hover.ON_MAP, 1, hover.NONE)
        struct.pack_into("<H", mem, ds + hover.MODE, hover.WALK)
        count, labels = aoo.Count(), fixture.Names()

        def poll(now):
            count.update(gd, fixture.HDR, True, now, labels, [fixture.FOE], False)
            return labels.shown

        warning = (fixture.MOVER, "1 attack of opportunity")
        self.assertEqual(poll(1.0), warning)
        gd.bar(50, 52)
        self.assertNotIn((50, 52), squares.reach(squares.walk_map(gd), 50, 50, 30))
        self.assertIsNone(poll(2.0))
        gd.bar(50, 52, 0)
        self.assertEqual(poll(3.0), warning)
