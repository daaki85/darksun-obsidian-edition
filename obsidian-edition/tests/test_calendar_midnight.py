"""Every possible birthday crosses midnight in both games, even on New Year."""
import unittest

from dsloader import tyrcalendar as calendar


class CalendarMidnightTests(unittest.TestCase):
    def test_birth_year_stays_fixed_across_every_birthday(self):
        for wake, year, opening in ((False, 26, 105), (True, 27, 230)):
            for day in range(1, 376):
                with self.subTest(wake=wake, day=day):
                    nights = day - opening if day > opening else day + 375 - opening
                    midnight = (24 * nights - 8) * 3600
                    born = year - 20 - int(day > opening)
                    for years in (0, 1):
                        at = midnight + years * 375 * 86400
                        self.assertEqual(calendar.date_of(at, wake),
                                         (year + years + int(day <= opening), day))
                        for clock, passed in ((at - 1, years), (at, years + 1)):
                            self.assertEqual(calendar.birthdays_passed(day, clock, wake), passed)
                            self.assertEqual(calendar.born_year(day, 20 + passed, clock, wake), born)

    def test_name_stops_at_dos_terminator(self):
        self.assertEqual(calendar.birthday("Dag\0old", 1), 337)

    def test_unavailable_clock_and_out_of_range_days(self):
        self.assertEqual(calendar.date_text(None), "")
        for day in (0, 376):
            with self.assertRaises(ValueError):
                calendar.day_name(day)
