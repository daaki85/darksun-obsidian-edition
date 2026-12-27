"""Small finds of 3.0.1's playtests in Wake of the Ravager: the view put back on the party (ravview.py), and three talks
and scenes (ravscripts.SCRIPT_DETOURS)."""

import struct
import unittest

from dsloader import ravview, targeting

HDR = 0x20000
class Guest:
    def __init__(self):
        self.mem = bytearray(0x40000)

    def read(self, at, size):
        return bytes(self.mem[at:at + size])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data


class Game:
    """The least of a game the view needs: a leader, an area, a fight or none, the limits and the camera."""
    ds = 0x1000

    def __init__(self, square, bounds, view):
        self.guest, self.square, self.fight, self.area = Guest(), square, False, 0x32
        self.guest.write(self.ds * 16 + ravview.LIMITS, struct.pack("<4h", *bounds))
        self.look_at(view)

    def look_at(self, view):
        self.guest.write(self.ds * 16 + targeting.CAMERA, struct.pack("<hh", *view))

    def leader_square(self):
        return self.square

    def in_combat(self):
        return self.fight

    def region(self):
        return self.area

    def pan(self):
        return struct.unpack("<hh", self.guest.read(HDR + targeting.TSR_PAN, 4))


class ViewTests(unittest.TestCase):
    def test_limits_the_party_stands_outside_of_after_a_load(self):
        gd, view = Game((100, 80), (0, 0, 320, 200), (0, 0)), ravview.View()
        view.update(gd, HDR, True)
        self.assertEqual((0, 0), gd.pan())  # (one look could be the middle of a move)
        view.update(gd, HDR, False)
        self.assertEqual(ravview.WHOLE_MAP, ravview.limits(gd))
        self.assertEqual((100 * 16 + 8 - 160, 80 * 16 + 8 - 100), gd.pan())

    def test_a_scripts_own_limits_stay(self):
        gd, view = Game((10, 5), (0, 0, 320, 200), (0, 0)), ravview.View()
        view.update(gd, HDR, True)
        gd.guest.write(gd.ds * 16 + ravview.LIMITS, struct.pack("<4h", 640, 0, 960, 200))  # (a script's, after the load)
        for _ in range(3):
            view.update(gd, HDR, False)
        self.assertEqual((640, 0, 960, 200), ravview.limits(gd))
        self.assertEqual((0, 0), gd.pan())

    def test_a_leader_put_away_moves_nothing(self):
        gd, view = Game((-1, -1), (0, 0, 320, 200), (0, 0)), ravview.View()
        for loading in (True, False, False):
            view.update(gd, HDR, loading)
        self.assertEqual((0, 0, 320, 200), ravview.limits(gd))


if __name__ == "__main__":
    unittest.main()
