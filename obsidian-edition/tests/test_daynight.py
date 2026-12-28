"""The day and the night's rules (daynight.py, Daaki's picks 2, 4 and 5 of 2026-12-06), the Loader's side: the
bits it writes in KIT_OUTDOORS for the helpers, whatever the rules, and the dice log's fire cleric line. The
helpers' own NIGHT_HIT, FIRE_SUN and NIGHT_HD run in an emulated CPU in test_dsclog (Shattered Lands),
test_ravpoison and test_ravkitcast (the sequel)."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import daynight, dicelog, game, stealth  # noqa: E402
from test_dicelog import DS, SHEETS, make_game, set_clock  # noqa: E402

KIND_CAST = dicelog.KIND_CAST


class DayNightTests(unittest.TestCase):
    def setUp(self):
        self.log = make_game()
        self.gd = self.log.game
        self.m = self.log.guest.mem
        self.region(0x2A)

    def region(self, number):
        struct.pack_into("<H", self.m, DS * 16 + 0x117C, number)

    def at_hour(self, hour):
        set_clock(self.log, ((hour - 8) % 24) * 3600)

    def test_header_bits(self):
        """DN_NIGHT from 18:00 to 06:00 with the Day and night switch on; DN_DARK with it while a member is
        under the open sky or the map is open to the sun (DN_SUN_MAP: stealth.SUN_ONLY, the slave pens)."""
        for hour, outdoor, region, want in (
                (12, 0, 0x2A, 0), (12, 1, 0x2A, 0), (12, 0, 0x29, daynight.DN_SUN_MAP),
                (22, 0, 0x2A, daynight.DN_NIGHT), (22, 4, 0x2A, daynight.DN_NIGHT | daynight.DN_DARK),
                (5, 0, 0x29, daynight.DN_SUN_MAP | daynight.DN_NIGHT | daynight.DN_DARK),
                (6, 1, 0x2A, 0), (18, 1, 0x2A, daynight.DN_NIGHT | daynight.DN_DARK)):
            with self.subTest(hour=hour, outdoor=outdoor, region=region):
                self.at_hour(hour)
                self.region(region)
                self.assertEqual(daynight.header_bits(self.gd, outdoor), want)
        with mock.patch.object(stealth, "CLOCK", False):  # (the switch off: every hour is day)
            self.at_hour(22)
            self.assertEqual(daynight.header_bits(self.gd, 1), 0)

    def test_written_whatever_the_rules(self):
        """The Loader writes KIT_OUTDOORS once a second with the kits off too (a fire cleric's level, the
        night's to hit and turning need it), keeping what it wrote for the dice log."""
        log = self.log
        log.tsr_hdr = 0x8000
        log._kit_check = 0.0
        self.gd.rules = 0
        self.at_hour(23)
        with mock.patch.object(type(self.gd), "outdoors", lambda gd, m: m == 1):
            dicelog.DiceLog._kit_tick(log, 5.0)
        want = 2 | daynight.DN_NIGHT | daynight.DN_DARK
        self.assertEqual(self.m[0x8000 + dicelog.TSR_KIT_OUTDOORS], want)
        self.assertEqual(log.day_night, want)
        self.assertEqual(self.m[0x8000 + dicelog.TSR_FIRE_SUNS], 0)
        log.festival_on, log._kit_check = True, 0.0  # (a festival day: FIRE_SUNS' bit 7, the shops' discount)
        with mock.patch.object(type(self.gd), "outdoors", lambda gd, m: m == 1):
            dicelog.DiceLog._kit_tick(log, 6.0)
        self.assertEqual(self.m[0x8000 + dicelog.TSR_FIRE_SUNS], dicelog.FESTIVAL_DAY)

    def test_fire_bits(self):
        """daynight.fire_bits, DSCLOG's FIRE_SUNS (SL's header +1903, written with KIT_OUTDOORS): a fire priest's
        bit by day under the sky (its own bit, or the map open to the sun), none at night or under a roof; the
        sequel's Loader writes none (DSCLOG2 reads the sheet itself)."""
        from dsloader import ravlog
        self.m[SHEETS + game.SHEET_CLASSES] = 3  # (Cleric (fire): Dag, member 0)
        for bits, want in ((1, 1), (0, 0), (daynight.DN_SUN_MAP, 1), (1 | daynight.DN_NIGHT, 0), (2, 0)):
            with self.subTest(bits=bits):
                self.assertEqual(daynight.fire_bits(self.gd, bits, 1), want)
        self.assertEqual(dicelog.DiceLog.fire_suns_at, dicelog.TSR_FIRE_SUNS)
        self.assertIsNone(ravlog.RavDiceLog.fire_suns_at)

    def test_fire_priest_line(self):
        """A party member with a Cleric (fire) class casting a priest spell with the sun on it: the dice log says
        it is cast a level higher (DSCLOG's FIRE_SUN); at night, under a roof, a wizard spell or another class
        nothing."""
        log = self.log
        name = log._name(0)
        self.m[SHEETS + game.SHEET_CLASSES] = 3  # (Cleric (fire))
        line = f"    {name} casts in the sun: a fire priest's spell 1 level higher"
        for bits, spell, want in ((1, 100, [line]), (daynight.DN_SUN_MAP, 100, [line]), (0, 100, []),
                                  (1 | daynight.DN_NIGHT, 100, []), (1, 30, []), (1, 207, [line]), (1, 211, [line]),
                                  (1, 201, []), (1, 212, [])):
            with self.subTest(bits=bits, spell=spell):
                log.day_night, log._sun_said = bits, None  # (one cast of its own each, not a spell's next shot)
                self.assertEqual([x for x in self.describe_cast(spell) if "sun" in x], want)
        log.day_night = 1
        for cls in (7, 15):  # (a fire druid and a fire ranger draw on the sun too)
            self.m[SHEETS + game.SHEET_CLASSES] = cls
            log._sun_said = None
            self.assertEqual([x for x in self.describe_cast(100) if "sun" in x], [line])
        for cls in (1, 5, 11):  # (an air cleric, an air druid, a preserver)
            self.m[SHEETS + game.SHEET_CLASSES] = cls
            self.assertEqual([x for x in self.describe_cast(100) if "sun" in x], [])

    def describe_cast(self, spell):
        from test_dicelog import entry, words
        return self.log.describe(entry(spell, frame=words(0, 0, 0, 0), kind=KIND_CAST))

    def test_night_to_hit(self):
        """daynight.night_to_hit: an undead 1 better at night; any attack by a race without infravision 1 worse in
        the dark (moonlight), 3 in starlight, none at a lit target; a dwarf's, elf's or half-elf's as it was."""
        night, dark = daynight.DN_NIGHT, daynight.DN_NIGHT | daynight.DN_DARK
        star = dark | daynight.DN_STARLIGHT
        sheet = lambda race: bytes(game.SHEET_RACE) + bytes((race,))
        self.assertEqual(daynight.night_to_hit(sheet(game.UNDEAD), night), ("undead at night", 1))
        self.assertIsNone(daynight.night_to_hit(sheet(game.UNDEAD), daynight.DN_DARK))  # (no DN_NIGHT)
        self.assertEqual([r for r in range(1, 9) if daynight.night_to_hit(sheet(r), dark)], [1, 5, 6, 7, 8])
        self.assertEqual([r for r in range(1, 9) if daynight.night_to_hit(sheet(r), night)], [])
        self.assertEqual(daynight.night_to_hit(sheet(1), dark), ("moonlight", -1))
        self.assertEqual(daynight.night_to_hit(sheet(1), star), ("starlight", -3))
        self.assertIsNone(daynight.night_to_hit(sheet(1), star, True))  # (a lit target)

    def test_slave_pens_sky_exception_across_game_switches(self):
        """Region 0x29 admits starlight in SL even when no party member is outdoors.
        Ravager uses a different map at that number. Switching back restores SL's rule.
        """
        from dsloader import ravlog

        def check(expected):
            struct.pack_into("<H", self.m, DS * 16 + game.REGION, 0x29)
            self.at_hour(2)
            self.assertEqual(daynight.header_bits(self.gd, 0), expected)

        pens = daynight.DN_SUN_MAP | daynight.DN_NIGHT | daynight.DN_DARK | daynight.DN_STARLIGHT
        check(pens)
        self.addCleanup(ravlog.restore_layout)
        ravlog.apply_layout()
        check(daynight.DN_NIGHT)
        ravlog.restore_layout()
        check(pens)

    def test_starlight_hours(self):
        """header_bits: DN_STARLIGHT with DN_DARK from 00:00 to 03:00 only."""
        from unittest import mock
        gd = mock.Mock()
        gd.region.return_value = 0
        for hour, want in ((23, 0), (0, daynight.DN_STARLIGHT), (2, daynight.DN_STARLIGHT), (3, 0), (5, 0)):
            with self.subTest(hour=hour), mock.patch("dsloader.stealth.night", return_value=True), \
                    mock.patch("dsloader.stealth.hour", return_value=hour):
                self.assertEqual(daynight.header_bits(gd, 1) & daynight.DN_STARLIGHT, want)
                self.assertEqual(daynight.header_bits(gd, 0) & daynight.DN_STARLIGHT, 0)  # (under a roof)


if __name__ == "__main__":
    unittest.main()
