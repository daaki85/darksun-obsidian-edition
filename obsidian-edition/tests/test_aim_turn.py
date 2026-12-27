"""Shattered Lands: a click with a spell on the pointer that the aim check refuses leaves the member's turn alone."""

import os
import struct
import unittest

from dsloader import gamepatch

EXE = os.path.join(os.environ.get("DSUN_SL") or "", "DSUN.EXE")
CLICK, CLICK_END = 0x1B7A6, 0x1B7D2      # (the click's place in the map's routine, and that routine's end)
AIM, CAST = 0x84025, 0x845C7


def near(at: int, code: bytes, size: int) -> int:
    """Where the jump or call of SIZE bytes at AT goes."""
    return at + size + struct.unpack_from("<b" if size == 2 else "<h", code, 1)[0]


@unittest.skipUnless(os.path.isfile(EXE), "needs the game (DSUN_SL)")
class AimTurnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(EXE, "rb") as f:
            code = bytearray(f.read())
        for p in gamepatch.PATCHES:
            if p.name in ("aim_try", "aim_keeps_turn", "aim_keeps_turn_end"):
                assert code[p.offset:p.offset + len(p.original)] == p.original, p.name
                code[p.offset:p.offset + len(p.original)] = p.replacement
        cls.code = bytes(code)

    def test_the_click_says_whether_it_cast(self):
        cast = near(0x84027, self.code[0x84027:0x84029], 2)              # (JNZ: the target taken)
        no_cast = near(0x84030, self.code[0x84030:0x84032], 2)           # (JE: neither that nor Shift held)
        self.assertEqual(self.code[0x8402E:0x84030], bytes.fromhex("a803"))  # (TEST: the carry clear)
        self.assertEqual(self.code[cast], 0x0E)
        self.assertEqual(near(cast + 1, self.code[cast + 1:cast + 4], 3), CAST)
        self.assertEqual(self.code[cast + 4], 0xF9)                      # (STC)
        self.assertEqual(no_cast, cast + 5)
        self.assertEqual(self.code[no_cast:no_cast + 3], bytes.fromhex("5e5dcb"))

    def test_no_cast_takes_nothing(self):
        self.assertEqual(self.code[0x1B7AF], 0x73)                       # (JNC: past the move and the blows)
        self.assertEqual(near(0x1B7AF, self.code[0x1B7AF:0x1B7B1], 2), CLICK_END)
        self.assertEqual(self.code[CLICK_END:CLICK_END + 2], bytes.fromhex("c9cb"))


if __name__ == "__main__":
    unittest.main()
