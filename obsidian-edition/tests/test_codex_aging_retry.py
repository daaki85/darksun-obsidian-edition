"""A refused birthday write must not consume the birthday or split the two ability records."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_aging as fixture
from dsloader import aging, game, tyrcalendar
from dsloader.guestmem import WriteRefused
from test_dicelog import CREATURES, SHEETS


class BirthdayTests(unittest.TestCase):
    def test_middle_age_after_retry(self):
        age = SHEETS + game.SHEET_AGE
        for target in (None, age, SHEETS + game.SHEET_ABILITIES, CREATURES + game.CREATURE_ABILITIES):
            with self.subTest(refused_at=target):
                party = fixture.PartyTests()
                party.setUp()
                self.addCleanup(party.doCleanups)
                party.flags()
                start = SHEETS + game.SPEC_SLOTS
                party.m[start:start + 4] = game.packed_specs((), aging.stored(fixture.HUMAN, 39))
                aging.set_counted(party.g, 0)
                clock = [tyrcalendar.birthday_clock(337) - 60]  # (Dag's birthday, 27 Hoard)
                party.g.game_time = lambda: clock[0]
                log = party.log
                write = log.guest.write
                refused = []

                def refuse_once(address, data):
                    if address == target and not refused:
                        refused.append(address)
                        raise WriteRefused("birthday interrupted")
                    write(address, data)

                log._step(log._natural_aging)  # first stable observation
                clock[0] += 120
                with mock.patch.object(log.guest, "write", side_effect=refuse_once):
                    log._step(log._natural_aging)
                self.assertEqual(bool(refused), target is not None)
                for _ in range(4):
                    log._step(log._natural_aging)
                self.assertEqual(aging.counted_years(party.g), 0)
                self.assertEqual(aging.age_of(party.g.sheet(0)), 40)
                self.assertEqual(party.scores(), ([16, 15, 15, 13, 12, 10], [17, 15, 15, 13, 12, 10]))
