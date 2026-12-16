"""Restore Youth after loading a save with two natural birthdays under the old calendar."""

import os
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_aging as fixture
from dsloader import aging, game
from test_dicelog import CREATURES, SHEETS


class CalendarTests(unittest.TestCase):
    def old_save(self, magical_years):
        party = fixture.PartyTests()
        party.setUp()
        self.addCleanup(party.doCleanups)
        party.flags()
        # Days 365 and 730 have already added a year each to this character.
        party.g.game_time = lambda: 740 * 86400
        aging.set_counted(party.g, 2)
        natural = aging.natural_start("Dag", fixture.HUMAN)[0] + 2
        at = SHEETS + game.SPEC_SLOTS
        stored = aging.stored(fixture.HUMAN, natural + magical_years)
        party.m[at:at + 4] = game.packed_specs((), stored)
        party.m[CREATURES + game.CREATURE_ABILITIES + 2] = 18
        aging.natural_years_due(party.g, aging.natural_years(party.g))
        return party.g, natural

    def test_no_shock_for_natural_years(self):
        gd, natural = self.old_save(0)
        rng = Mock()
        rng.randint.return_value = 100
        status = gd.creature(0)[game.CREATURE_STATUS]
        aging.restore(gd, 0, 12, rng)
        rng.randint.assert_not_called()
        self.assertEqual(gd.creature(0)[game.CREATURE_STATUS], status)
        self.assertEqual(aging.age_of(gd.sheet(0)), natural)

    def test_only_the_magical_year_is_restored(self):
        gd, natural = self.old_save(1)
        rng = Mock()
        rng.randint.return_value = 1
        aging.restore(gd, 0, 12, rng)
        rng.randint.assert_called_once_with(1, 100)
        self.assertEqual(aging.age_of(gd.sheet(0)), natural)


if __name__ == "__main__":
    unittest.main()
