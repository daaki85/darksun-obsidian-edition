import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import heapcheck  # noqa: E402

LOAD = 0x0200


def memory():
    """A game at LOAD (MCB at LOAD-11h) of 3000h paragraphs, a free block and the last one after
    it; its heap 2000h-3000h with two free blocks in a ring."""
    m = bytearray(0x40000)
    mcb = LOAD - 0x11
    struct.pack_into("<BHH", m, mcb * 16, 0x4D, LOAD - 0x10, 0x3010)
    nxt = mcb + 0x3010 + 1
    struct.pack_into("<BHH", m, nxt * 16, 0x4D, 0, 0x100)  # 4 KB free
    nxt += 0x101
    struct.pack_into("<BHH", m, nxt * 16, 0x5A, 0, 0x200)  # 8 KB free
    struct.pack_into("<HHH", m, LOAD * 16 + heapcheck.HEAP_VARS, 0x2000, 0x3000, 0x2400)
    struct.pack_into("<HHHH", m, 0x2400 * 16, 0x40, 0, 0x2800, 0x2800)  # (size, prev real, prev free, next free)
    struct.pack_into("<HHHH", m, 0x2800 * 16, 0x10, 0, 0x2400, 0x2400)
    return m


def reader(m):
    return lambda at, size: bytes(m[at:at + size])


class SampleTests(unittest.TestCase):
    def test_heap_and_dos(self):
        s = heapcheck.sample(reader(memory()), LOAD)
        self.assertEqual(s, heapcheck.Memory(0x1000 * 16, 0x50 * 16, 0x40 * 16, 2, 0x300 * 16, 0x200 * 16))

    def test_no_game(self):
        self.assertIsNone(heapcheck.sample(reader(bytearray(0x40000)), LOAD))

    def test_watch_keeps_the_lowest(self):
        w = heapcheck.Watch()
        self.assertEqual(w.lines(), [])
        m = memory()
        w.take(reader(m), LOAD)
        struct.pack_into("<H", m, 0x2400 * 16, 0x08)  # less free
        w.take(reader(m), LOAD)
        struct.pack_into("<H", m, 0x2400 * 16, 0x80)  # more again
        w.take(reader(m), LOAD)
        self.assertEqual(w.last.largest, 0x80 * 16)
        self.assertEqual(w.lowest.largest, 0x10 * 16)
        lines = w.lines()
        self.assertIn("60,000 bytes", lines[0])
        self.assertIn("2 pieces", lines[1])


class RavagerTests(unittest.TestCase):
    """Wake of the Ravager's heap words and map flag: the low line, none about pieces, and the report's lines."""
    DS = 0x3800

    def setUp(self):
        self.m = memory()
        words = LOAD * 16 + heapcheck.HEAP_VARS
        struct.pack_into("<HHH", self.m, LOAD * 16 + heapcheck.RAV_HEAP_VARS, 0x2000, 0x3000, 0x2400)
        struct.pack_into("<HHH", self.m, words, 0, 0, 0)  # (nothing at Shattered Lands' place)
        self.w = heapcheck.Watch(wotr=True)

    def take(self):
        return self.w.take(reader(self.m), LOAD, self.DS)

    def test_low_only_with_the_map_open(self):
        self.assertEqual(self.take(), [])
        self.m[self.DS * 16 + heapcheck.RAV_MAP_OPEN] = 1
        out = self.take()
        self.assertEqual(len(out), 1)
        self.assertIn("Memory is running low", out[0])
        self.assertEqual(self.take(), [])

    def test_no_line_about_pieces(self):
        self.m[self.DS * 16 + heapcheck.RAV_MAP_OPEN] = 1
        struct.pack_into("<H", self.m, 0x2400 * 16, 0x800)  # (32 KB in one piece, 45 KB in all)
        self.assertEqual(self.take(), [])

    def test_report(self):
        self.take()
        lines = self.w.lines()
        self.assertEqual(len(lines), 3)
        self.assertIn("lowest this session", lines[2])
        self.assertNotIn("overlay", " ".join(lines))


class NoteTests(unittest.TestCase):
    """The dice log's lines: the overlay buffer not in upper memory (once), and memory low with the
    map open (once, again only after it has recovered)."""
    DS, HDR = 0x3800, 0x3A000

    def setUp(self):
        self.m = memory()
        self.read = reader(self.m)
        self.map_open(True)
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_GHOST_SEG, 0xE99B)  # (the see-through tables placed)

    def map_open(self, on):
        struct.pack_into("<H", self.m, self.DS * 16 + heapcheck.MAP_OPEN, 1 if on else 0)

    def spare(self, kb):  # (DOS's free blocks after the game, 4 and 8 KB, cut to fit; the heap's 1.25 KB)
        struct.pack_into("<H", self.m, 0x2400 * 16, 0x10)
        struct.pack_into("<H", self.m, 0x2800 * 16, 0x10)
        last = LOAD - 0x11 + 0x3010 + 1 + 0x101
        struct.pack_into("<H", self.m, last * 16 + 3, max(kb * 64 - 0x100 - 0x20, 0))

    def test_overlay_in_upper_memory(self):
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0xDE1F)
        w = heapcheck.Watch()
        self.spare(80)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])
        self.assertIn("in upper memory (DE1Fh)", w.lines()[3])

    def test_overlay_not_there(self):
        w = heapcheck.Watch()
        self.spare(80)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [heapcheck.OVERLAY_LOW_LINE])
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])  # (once)
        self.assertIn("in the 640 KB", w.lines()[3])

    def test_no_overlay_buffer_on_recompiled(self):
        """Dark Sun Recompiled (its name at F000:FFC0): the game takes no overlay buffer, so no line."""
        m = bytearray(0x100000)
        m[:len(self.m)] = self.m
        m[heapcheck.RECOMPILED_ADDR:heapcheck.RECOMPILED_ADDR + len(heapcheck.RECOMPILED_MARK)] = heapcheck.RECOMPILED_MARK
        self.m, self.read = m, reader(m)
        w = heapcheck.Watch()
        self.spare(80)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])
        self.assertIn("none (Dark Sun Recompiled", w.lines()[3])

    def test_see_through_tables_not_there(self):
        """Upper memory without the room for the see-through tables (a DOSBox whose chain UMBPLUS.COM
        can't move): one line, once."""
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0xDE1F)
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_GHOST_SEG, 0)
        w = heapcheck.Watch()
        self.spare(80)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [heapcheck.GHOST_LOW_LINE])
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])

    def test_low_once_then_again_after_recovering(self):
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0xDE1F)
        w = heapcheck.Watch()
        self.spare(20)
        lines = w.take(self.read, LOAD, self.DS, self.HDR)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("Memory is running low: 20 KB spare with the map open."))
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])  # (said once)
        self.spare(28)  # (not yet recovered)
        w.take(self.read, LOAD, self.DS, self.HDR)
        self.spare(20)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])
        self.spare(40)
        w.take(self.read, LOAD, self.DS, self.HDR)
        self.spare(20)
        self.assertEqual(len(w.take(self.read, LOAD, self.DS, self.HDR)), 1)  # (said again)

    def test_in_pieces_once_then_again_after_one_big_piece(self):
        """Enough spare in all (40 KB) but no piece the map's 60,000 bytes: said once, again only after
        a piece has been MAP_MARGIN bigger than that; not while memory is low, which says it all."""
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0xDE1F)
        w = heapcheck.Watch()
        self.spare(80)  # (a piece of 75 KB)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])
        self.spare(40)  # (the largest 35 KB)
        lines = w.take(self.read, LOAD, self.DS, self.HDR)
        self.assertEqual(lines, [heapcheck.split_line(40 * 1024 - 0x120 * 16, 40 * 1024)])
        self.assertIn("the largest piece is 36,352 bytes", lines[0])
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])  # (said once)
        self.spare(66)  # (a piece of 62,976 bytes: more than the map's block, less than two margins more)
        w.take(self.read, LOAD, self.DS, self.HDR)
        self.spare(40)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])
        self.spare(80)
        w.take(self.read, LOAD, self.DS, self.HDR)
        self.spare(40)
        self.assertEqual(len(w.take(self.read, LOAD, self.DS, self.HDR)), 1)  # (said again)
        self.spare(20)  # (low: that line only)
        self.assertTrue(w.take(self.read, LOAD, self.DS, self.HDR)[0].startswith("Memory is running low"))

    def test_one_piece_room_for_the_view_says_nothing(self):
        """A piece the map's block or more (Dark Sun Recompiled's new game: 60,432 bytes, all of the
        spare) is room for the view: no line (up to 2.20.3 it said to restart, under the block and
        MAP_MARGIN)."""
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0xDE1F)
        w = heapcheck.Watch()
        self.spare(64)  # (the largest 60,928 bytes)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])

    def test_a20_said_once_and_again_if_it_stays_off(self):
        """DSCLOG's A20_LOST: found off and turned on again, said once (whatever the count after);
        then off for good (8000h), said again."""
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0xDE1F)
        self.spare(80)
        w = heapcheck.Watch()
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_A20_LOST, 1)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [heapcheck.a20_line(1)])
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_A20_LOST, 3)
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_A20_LOST, 0x8004)
        lines = w.take(self.read, LOAD, self.DS, self.HDR)
        self.assertEqual(lines, [heapcheck.a20_line(0x8004)])
        self.assertIn("wouldn't come on again", lines[0])
        self.assertEqual(w.take(self.read, LOAD, self.DS, self.HDR), [])

    def test_not_while_the_map_is_closed(self):
        struct.pack_into("<H", self.m, self.HDR + heapcheck.TSR_OVR_GIVEN, 0xDE1F)
        self.map_open(False)
        self.spare(10)
        self.assertEqual(heapcheck.Watch().take(self.read, LOAD, self.DS, self.HDR), [])
        self.spare(40)  # (nor in pieces: the view gives its block back as it closes)
        self.assertEqual(heapcheck.Watch().take(self.read, LOAD, self.DS, self.HDR), [])

if __name__ == "__main__":
    unittest.main()
