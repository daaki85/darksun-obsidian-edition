"""A thing picked up with another on the pointer: the held one is laid where the new one was, not at (y, y)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager


def fields(code: bytes):
    """The two fields a "push word [bx+field] / ... / push word [bx+field]" gives, the first (y) and the second (x)."""
    return struct.unpack_from("<H", code, 2)[0], struct.unpack_from("<H", code, len(code) - 2)[0]


class SwapPlaceTests(unittest.TestCase):
    def test_x_and_y_as_the_look_box_gives_them(self):
        # (the Look box's own Take, 81Ah bytes on in Shattered Lands: 5F6E0h)
        for module, things, variable in ((gamepatch, 0x6695, "DSUN_SL"), (ravager, 0x67BB, "DSUN_WOTR")):
            patch = next(p for p in module.PATCHES if p.name == "swap_place")
            self.assertEqual(len(patch.original), len(patch.replacement))
            top = fields(patch.original)
            self.assertEqual(top[0], top[1])                     # (the game's slip: one number for both)
            y, x = fields(patch.replacement)
            self.assertEqual(y - x, 2)
            self.assertLess(x - things, 0x20)
            path = os.path.join(os.environ.get(variable) or "", "DSUN.EXE")
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    f.seek(patch.offset)
                    self.assertIn(patch.replacement, f.read(0x1000), module.__name__)


if __name__ == "__main__":
    unittest.main()
