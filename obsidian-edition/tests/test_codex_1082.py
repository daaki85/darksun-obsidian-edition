"""Codex #1082: a failed read of one of the two upper-memory words in DSCLOG's header neither
loses nor repeats the other's line: each word is read until it reads whole, apart."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import heapcheck
from test_heapcheck import LOAD, NoteTests  # noqa: F401 (its fixture borrowed)


class OneWordReadFails(unittest.TestCase):
    DS, HDR = NoteTests.DS, NoteTests.HDR
    setUp, map_open, spare = NoteTests.setUp, NoteTests.map_open, NoteTests.spare

    def run_with_first_read_failing(self, at, short):
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0)
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_GHOST_SEG, 0)
        self.spare(80)
        real, failed = self.read, []

        def read(addr, n):
            if addr == self.HDR + at and not failed:
                failed.append(addr)
                if short:
                    return real(addr, 1)
                raise OSError("read failed")
            return real(addr, n)
        w = heapcheck.Watch()
        return [line for _ in range(3) for line in w.take(read, LOAD, self.DS, self.HDR)]

    def test_each_line_once(self):
        for at in (heapcheck.TSR_GHOST_SEG, heapcheck.TSR_OVR_GIVEN):
            for short in (False, True):
                with self.subTest(at=at, short=short):
                    lines = self.run_with_first_read_failing(at, short)
                    self.assertEqual(lines.count(heapcheck.GHOST_LOW_LINE), 1)
                    self.assertEqual(lines.count(heapcheck.OVERLAY_LOW_LINE), 1)


if __name__ == "__main__":
    unittest.main()
