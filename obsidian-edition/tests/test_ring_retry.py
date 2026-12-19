"""A refused write on Alt release must not poison the next ring update."""

import unittest
from unittest.mock import patch

import test_rav_switches as wake
import test_usable as sl
from dsloader import rings, usable
from dsloader.guestmem import WriteRefused


class ShatteredLands(unittest.TestCase):
    def test_pressing_alt_again_restores_marks_after_refused_clear(self):
        gd = sl.world()
        owner = rings.Rings()
        marks = usable.ring_table(usable.marks(gd), (1000, 500))
        self.assertTrue(any(marks))
        owner.update(gd, sl.HDR, False, 1, marks=marks)
        write = gd.guest.write

        def refuse_clear(at, data):
            if at == sl.BASE + sl.RING_TAB:
                raise WriteRefused("clear marks")
            write(at, data)

        with patch.object(gd.guest, "write", refuse_clear):
            with self.assertRaises(WriteRefused):
                owner.update(gd, sl.HDR, False, 1)
        for _ in range(2):
            owner.update(gd, sl.HDR, False, 1, marks=marks)
        self.assertEqual(sl.ring_tab(gd), marks)
        self.assertEqual(gd.guest.read(sl.HDR + rings.TSR_RINGS_ON, 2), b"\x01\x00")


class Wake(wake.SwitchTests):
    def test_release_retries_red_after_refused_tint_write(self):
        play = self.start()
        play.leave_fight()
        play.hold_alt()
        self.assertEqual(play.ring_colours(), play.gold())
        self.assertNotEqual(play.gold(), play.red())
        write = play.guest.write
        attempts = []

        def refuse_red(at, data):
            if at == wake.FAR * 16 + wake.RED:
                attempts.append(data)
                raise WriteRefused("restore red")
            write(at, data)

        with patch.object(play.guest, "write", refuse_red):
            play.hold_alt(False)
        self.assertTrue(attempts)
        for _ in range(3):
            play.tick(1)
        self.assertEqual(play.marked(), set())
        self.assertEqual(play.ring_colours(), play.red())
