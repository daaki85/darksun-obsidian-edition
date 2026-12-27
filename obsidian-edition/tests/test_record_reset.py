"""A creature's record set anew (its most HP changed with its HP) is not a wound or a spell's healing: as the
arena's opening show ended, the game set Celgor from 25/45 to his pens' record, 18/18, and the dice log
read "Defiler takes 7 from Magic Missile, now 18/18 HP" (2026-12-16, the docs retakes). Both games' logs
share hp_changes."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game
from test_dicelog import CREATURES, SHEETS, STALKER, make_game


class RecordResetTests(unittest.TestCase):
    def setUp(self):
        self.log = make_game()
        m = self.log.guest.mem
        self.rec = CREATURES + STALKER * game.CREATURE_SIZE
        self.sheet = SHEETS + struct.unpack_from("<H", m, self.rec + 4)[0] * game.SHEET_SIZE
        struct.pack_into("<h", m, self.rec, 25)
        struct.pack_into("<h", m, self.sheet + game.SHEET_MAX_HP, 45)
        self.log.hp_changes(0.5)

    def set(self, hp, most):
        m = self.log.guest.mem
        struct.pack_into("<h", m, self.rec, hp)
        struct.pack_into("<h", m, self.sheet + game.SHEET_MAX_HP, most)

    def test_reset_in_a_spells_window(self):
        missile = game.SpellDamage(0, 0, 7, 7, 0, 0)
        with mock.patch.object(self.log.game, "spell_damage", lambda spell: missile):
            self.log._spell_cast(game.ACID, 1.0)
            self.set(18, 18)
            lines = self.log.hp_changes(1.1)
        self.assertEqual(lines, ["  Mountain Stalker now 18/18 HP, was 25/45"])

    def test_reset_out_of_a_spell(self):
        self.set(18, 18)
        self.assertEqual(self.log.hp_changes(1.0), ["  Mountain Stalker now 18/18 HP, was 25/45"])

    def test_wound_still_a_wound(self):
        """The control: the most HP as it was, a fall is a fall (and the reset's most kept for the next)."""
        self.set(18, 45)
        self.assertEqual(self.log.hp_changes(1.0), ["  Mountain Stalker now 18/45 HP (-7)"])
        self.set(18, 18)
        self.log.hp_changes(1.5)
        self.set(12, 18)
        self.assertEqual(self.log.hp_changes(2.0), ["  Mountain Stalker now 12/18 HP (-6)"])

    def test_short_sheet_read(self):
        """A short read of the sheet as the record is set anew decides nothing: the next whole pass sees the
        reset, and a wound after it is a wound (#954's review: "-7", then "was 18/45")."""
        real = self.log.game.sheet
        with mock.patch.object(self.log.game, "sheet", lambda i: real(i)[:-1]):
            self.set(18, 18)
            self.assertEqual(self.log.hp_changes(1.1), [])
        self.assertEqual(self.log.hp_changes(1.15), ["  Mountain Stalker now 18/18 HP, was 25/45"])
        self.set(12, 18)
        self.assertEqual(self.log.hp_changes(1.2), ["  Mountain Stalker now 12/18 HP (-6)"])

    def test_name_ending_with_a_space(self):
        """A name the game made up with a space at its end is told without it ("MadDog McClure 's turn")."""
        at = self.rec + game.CREATURE_NAME
        self.log.guest.mem[at:at + 16] = b"MadDog McClure \0"
        self.assertEqual(self.log.game.creature_name(STALKER), "MadDog McClure")

    def test_pending_hit_dropped(self):
        """A hit waiting on the old record's HP isn't the next wound's (#954's review: "6 of the 7 rolled")."""
        self.log._hit(STALKER, 7, 1.0)
        self.set(18, 18)
        self.assertEqual(self.log.hp_changes(1.1), ["  Mountain Stalker now 18/18 HP, was 25/45"])
        self.set(12, 18)
        self.assertEqual(self.log.hp_changes(1.2), ["  Mountain Stalker now 12/18 HP (-6)"])

    def test_short_sheet_read_new_creature(self):
        """A new creature in the record, its sheet read short the first time: the last one's HP isn't its
        wound (#954's second review: "Newcomer now 18/45 HP (-7)")."""
        m = self.log.guest.mem
        name = self.rec + game.CREATURE_NAME
        m[name:name + 9] = b"Newcomer\0"
        struct.pack_into("<h", m, self.rec, 18)
        real = self.log.game.sheet
        with mock.patch.object(self.log.game, "sheet", lambda i: real(i)[:-1]):
            self.assertEqual(self.log.hp_changes(1.1), [])
        self.assertEqual(self.log.hp_changes(1.2), [])


if __name__ == "__main__":
    unittest.main()
