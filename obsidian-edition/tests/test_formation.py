"""The party standing still after a load (dsloader/formation.py, #1993): the way the leader faces put as the party stands."""
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import formation, game, quicksave
from test_dicelog import CREATURES, DS, LOAD_SEG, make_game

GARDEN = ((712, 280), (728, 264), (728, 296), (744, 280))  # (#1993's save: walked west, the fire to the south)


class FormationTests(unittest.TestCase):
    def setUp(self):
        self.log = make_game()
        self.gd = self.log.game
        self.mem = self.gd.guest.mem
        for who, at in enumerate(GARDEN):
            struct.pack_into("<HH", self.mem, DS * 16 + game.POSITIONS + who * 32, *at)
            self.mem[(LOAD_SEG + formation.KINDS_SEG) * 16 + formation.KINDS_OFF + who * 3] = 2
            self.mem[CREATURES + who * game.CREATURE_SIZE + game.CREATURE_STATUS] = 1
        self.screen(quicksave.MAP_LOADS)

    def screen(self, value):
        struct.pack_into("<H", self.mem, DS * 16 + quicksave.SCREEN_IS, value)

    def facing(self):
        return struct.unpack_from("<H", self.mem, DS * 16 + formation.FACING)[0]

    def test_the_way_walked_last(self):
        self.assertEqual(formation.keep(self.gd), 6)  # (west)
        self.assertEqual(self.facing(), 6)
        self.assertIsNone(formation.keep(self.gd))  # (as it stands: written once)

    def test_only_while_a_game_is_read_in(self):
        with mock.patch.object(self.log, "_same_game", return_value=True):
            for screen, facing in ((quicksave.ON_MAP, 0), (quicksave.WINDOW_UP, 0), (quicksave.MAP_LOADS, 6)):
                self.screen(screen)
                self.log._stand_still()
                self.assertEqual(self.facing(), facing)

    def test_every_way(self):
        for facing in range(8):
            party = [formation.place((40, 40), facing, nth) for nth in range(3)]
            self.assertEqual(formation.best_facing((40, 40), party, 0), facing)

    def test_a_member_down_is_passed_over(self):
        self.mem[CREATURES + game.CREATURE_SIZE + game.CREATURE_STATUS] = 2  # (the next ones take the places before theirs)
        struct.pack_into("<HH", self.mem, DS * 16 + game.POSITIONS + 2 * 32, *GARDEN[1])
        struct.pack_into("<HH", self.mem, DS * 16 + game.POSITIONS + 3 * 32, *GARDEN[2])
        self.assertEqual(formation.keep(self.gd), 6)

    def test_nobody_in_place(self):
        """One figure, or members somewhere else: the game's word stays."""
        for who in range(4):
            self.mem[DS * 16 + game.POSITIONS + formation.THING_FLAGS + who * 32] = formation.IN_LEADER
        self.assertIsNone(formation.keep(self.gd))
        self.assertEqual(formation.best_facing((40, 40), [(50, 50), (51, 50)], 3), 3)


if __name__ == "__main__":
    unittest.main()
