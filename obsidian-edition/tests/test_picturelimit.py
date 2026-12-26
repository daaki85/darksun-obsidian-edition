"""No picture is too large for its game to draw (dsloader/picturelimit.py)."""
import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, idle, picturelimit, sprites

SLOTS = idle.SLOTS


def script(slots, made):
    return struct.pack(f"<{SLOTS}H", *slots, *[0xFFFF] * (SLOTS - len(slots))) + b"".join(
        bytes((frame, 5, flags, 0, 0, 4, 9, 0)) for frame, flags in made)


def picture(frames, side=9, rows=12):
    """FRAMES frames that pack badly: no two dots alike side by side."""
    return sprites.encode_frames([[[1 + (x * 7 + y + n) % 250 for x in range(side)] for y in range(rows)] for n in range(frames)])


def person(number, blob=b"", used=None):
    return struct.pack("<12xHH", number, number if used is None else used) + blob


class Limit(unittest.TestCase):
    # slot 0: frames 4 and 5; slot 1: a jump into step 1; slot 2: frame 1 of the fighting picture
    script = script([0, 2, 3], [(4, 0), (5, idle.END), (1, idle.JUMP), (1, idle.FIGHTING | idle.END)])

    def test_a_script_shows_what_its_slots_come_to(self):
        self.assertEqual(picturelimit.shown(self.script), {1, 4, 5})
        self.assertEqual(picturelimit.shown(self.script, False), {4, 5})
        self.assertEqual(picturelimit.shown(self.script, True), {1})

    def test_a_round_of_breath_is_shown_to_its_end(self):
        going = idle.END | idle.IDLE
        self.assertEqual(picturelimit.shown(script([0], [(0, going), (2, going), (0, idle.JUMP), (3, idle.END)])), {0, 2})

    def test_lean_empties_only_what_nobody_sees(self):
        whole = picture(7)
        less = picturelimit.lean(whole, [self.script], False)
        self.assertLess(len(less), len(whole))
        self.assertEqual(struct.unpack_from("<I", less)[0], len(less))
        self.assertEqual(idle.frame_count(less), 7)
        offsets = struct.unpack_from("<7I", less, 6)
        self.assertEqual(sorted(set(offsets)), list(offsets))  # (they must rise, or Shattered Lands stops in a fight)
        for n in range(7):
            self.assertEqual(idle.frame_size(less, n), idle.frame_size(whole, n))
            drawn = art.decode_frame(less, n)[2]
            if n in (0, 4, 5):
                self.assertEqual(drawn, art.decode_frame(whole, n)[2])
            else:
                self.assertFalse(any(dot is not None for row in drawn for dot in row))

    def test_a_large_picture_loses_the_frames_nobody_sees(self):
        big = picture(7, 100, 80)
        self.assertFalse(picturelimit.fits(big, True))
        objects = {("BMP ", 9): picture(7), ("CBMP", 9): picture(2), ("SCMD", 9): self.script, ("OJFF", 3): person(9)}
        made = picturelimit.within(objects, {("BMP ", 9): big}, True)
        self.assertTrue(picturelimit.fits(made["BMP ", 9], True))
        self.assertEqual(art.decode_frame(made["BMP ", 9], 5), art.decode_frame(big, 5))

    def test_one_that_is_still_too_large_is_as_it_was(self):
        for wake in (False, True):
            big, small = picture(8, 120, 100), picture(8)
            objects = {("BMP ", 9): small, ("SCMD", 9): self.script, ("OJFF", 3): person(9), ("BMP ", 8): small}
            new = script([0], [(n, 0) for n in range(7)] + [(7, idle.END)])
            made = {("BMP ", 9): big, ("SCMD", 9): new, ("OJFF", 3): person(9, b"moved"), ("BMP ", 8): small}
            self.assertEqual(picturelimit.within(objects, made, wake), objects)

    def test_the_game_s_own_large_ones_stay(self):
        big = picture(8, 120, 100)
        made = {("BMP ", 9): big + b"", ("SCMD", 9): self.script}
        self.assertEqual(picturelimit.within({("BMP ", 9): big}, made, True), made)


if __name__ == "__main__":
    unittest.main()
