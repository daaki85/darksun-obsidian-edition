"""The Calendar of Tyr (dsloader.tyrcalendar): the year names of a king's age, the months and festivals, the
birthday each character has from name and race, and the wide sheet file's Born tail (widesheet.publish)."""
import os
import struct
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import game, tyrcalendar as t, widesheet  # noqa: E402


class CalendarTests(unittest.TestCase):
    def test_year_names(self):
        self.assertEqual(t.year_name(1), "Ral's Fury")
        self.assertEqual(t.year_name(26), "Priest's Defiance")  # (Shattered Lands' year: Kalak's death)
        self.assertEqual(t.year_name(27), "Wind's Reverence")  # (Shattered Lands' next)
        self.assertEqual(t.year_name(35), "Friend's Agitation")  # (Wake of the Ravager's: the Free Year 10)
        self.assertEqual(t.year_name(77), "Guthay's Agitation")
        self.assertEqual(t.year_name(0), t.year_name(77))  # (the last king's age's last year)
        self.assertEqual(len({t.year_name(n) for n in range(1, 78)}), 77)

    def test_days(self):
        self.assertEqual(t.day_name(1), "1 Dominary")
        self.assertEqual(t.day_name(120), "30 Macro")
        self.assertEqual(t.day_name(123), "3 Dessalia")
        self.assertEqual(t.day_name(319), "9 Hoard")
        self.assertEqual(t.day_name(370), "30 Flagstaad")
        self.assertEqual(t.day_name(375), "5 Zenalia")
        self.assertEqual(sum(days for _name, _first, days in t.MONTHS), t.YEAR_DAYS)  # (festivals included)

    def test_dates(self):
        # (Shattered Lands opens on 15 Macro, Wake of the Ravager on 15 Octavus of
        # the Year of Friend's Agitation, the Free Year 10: Daaki's, 2026-12-16 and 2026-12-17)
        self.assertEqual(t.date_text(0), "15 Macro, Priest's Defiance")
        self.assertEqual(t.date_text(0, True), "15 Octavus, Friend's Agitation")
        self.assertEqual(t.date_of(0, True), (35, 230))
        self.assertEqual(t.date_text((376 - 230) * t.DAY - game.CLOCK_START, True), "Highest Sun, Desert's Fury")
        self.assertEqual(t.date_of(t.YEAR, False), (27, 105))
        self.assertEqual(t.date_of(16 * 3600, False), (26, 106))  # (midnight after the first day's 08:00 start)
        self.assertEqual(t.date_of(16 * 3600 - 1, False), (26, 105))
        self.assertEqual(t.date_of((375 - 105) * t.DAY + 16 * 3600, False), (27, 1))  # (the new year: highest sun)

    def test_birthdays_match_recompiled(self):
        # (the two Dark Sun Recompiled's creation board showed before its BORN line went)
        self.assertEqual(t.birthday("Gerakis", 5), 76)
        self.assertEqual(t.birthday("Dag", 1), 337)
        self.assertEqual(t.birthday("Gerakis" + "x" * 20, 5), t.birthday("Gerakis" + "x" * 8, 5))  # (15 letters)

    def test_birthday_clock(self):
        self.assertEqual(t.birthday_clock(106), t.DAY - game.CLOCK_START)  # (the day after the opening day)
        self.assertEqual(t.birthday_clock(105), t.YEAR - game.CLOCK_START)  # (the opening day: passed at the start)
        self.assertEqual(t.birthday_clock(1), (1 - 105) * t.DAY - game.CLOCK_START + t.YEAR)  # (highest sun: next year's)
        self.assertEqual(t.birthday_clock(231, True), t.DAY - game.CLOCK_START)  # (the sequel's: after 15 Octavus)
        self.assertEqual(t.birthday_clock(106, True), (106 - 230) * t.DAY - game.CLOCK_START + t.YEAR)
        self.assertEqual(t.birthdays_passed(106, t.birthday_clock(106) - 1), 0)
        self.assertEqual(t.birthdays_passed(106, t.birthday_clock(106)), 1)
        self.assertEqual(t.birthdays_passed(106, t.birthday_clock(106) + t.YEAR), 2)
        self.assertEqual(t.birthdays_passed(231, t.birthday_clock(231, True), True), 1)
        self.assertEqual(t.birthdays_passed(231, t.birthday_clock(231, True), False), 0)
        for day in (1, 104, 105, 106, 375):  # (each birthday falls on its own day of the calendar)
            for sequel in (False, True):
                self.assertEqual(t.date_of(t.birthday_clock(day, sequel), sequel)[1], day)

    def test_born_year(self):
        # (Gerakis, 34 on 15 Macro of Priest's Defiance, his birthday, 16 Fortuary, already had this year:
        # born 34 years before, Desert's Reverence; a year on, 35, the same year)
        self.assertEqual(t.born_text("Gerakis", 5, 34, 0, False), ("16 Fortuary", "Desert's Reverence"))
        after = t.birthday_clock(76) + 60
        self.assertEqual(t.born_text("Gerakis", 5, 35, after, False), ("16 Fortuary", "Desert's Reverence"))
        self.assertEqual(t.born_text("Gerakis", 5, 34, after - 120, False), ("16 Fortuary", "Desert's Reverence"))
        self.assertIsNone(t.born_text("Gerakis", 5, None, 0, False))
        # (the sequel opens in Friend's Agitation, year 35, after his birthday: born 34 years before, the
        # king's age's first year; Dag's birthday, 337, still to come there: born a year earlier, the last age's last)
        self.assertEqual(t.born_text("Gerakis", 5, 34, 0, True), ("16 Fortuary", "Ral's Fury"))
        self.assertEqual(t.born_text("Dag", 1, 34, 0, True), ("27 Hoard", "Guthay's Agitation"))

    def test_festivals(self):
        self.assertEqual([t.festival(d) for d in (1, 2, 120, 121, 125, 126, 187, 188, 189)],
                         ["Highest Sun", None, None, "Dessalia", "Dessalia", None, None, "Lowest Sun", None])
        self.assertEqual([t.festival(d) for d in (245, 246, 250, 251, 370, 371, 375)],
                         [None, "Assalia", "Assalia", None, None, "Zenalia", "Zenalia"])
        self.assertEqual([t.today_name(d) for d in (1, 3, 123, 188, 319)],
                         ["Highest Sun", "3 Dominary", "3 Dessalia", "Lowest Sun", "9 Hoard"])
        self.assertEqual(t.date_text((375 - 105) * t.DAY + 16 * 3600), "Highest Sun, Wind's Reverence")

    def test_festival_lines(self):
        dessalia = (121 - 105) * t.DAY - game.CLOCK_START  # (16 days on: about 48 rests)
        self.assertIsNone(t.festival_line(0))
        self.assertIsNone(t.festival_line(None))
        self.assertIsNone(t.festival_line(dessalia - 1))
        self.assertEqual(t.festival_line(dessalia), "Today is 1 Dessalia, the first day of the festival.")
        self.assertEqual(t.festival_line(dessalia + 4 * t.DAY + 3600), "Today is 5 Dessalia, the fifth day of the festival.")
        self.assertIsNone(t.festival_line(dessalia + 5 * t.DAY))
        self.assertEqual(t.festival_line((188 - 105) * t.DAY - game.CLOCK_START),
                         "Today is Lowest Sun, the middle of the Year of Priest's Defiance.")
        self.assertEqual(t.festival_line((376 - 105) * t.DAY - game.CLOCK_START),
                         "Today is Highest Sun, the first day of the Year of Wind's Reverence.")
        self.assertEqual(t.festival_line((246 - 230) * t.DAY - game.CLOCK_START, True),
                         "Today is 1 Assalia, the first day of the festival.")
        self.assertEqual(t.day_count(0), 0)
        self.assertEqual(t.day_count(16 * 3600), 1)


class Game:
    def __init__(self):
        self.sequel = False

    def sheet(self, member):
        sheet = bytearray(72)
        sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] = bytes([game.THIEF if member == 0 else 255, 255, 255])
        return bytes(sheet)

    def kit(self, member):
        return ""

    def weapon_hits(self, member, include_natural=False):
        return []


class BornTailTests(unittest.TestCase):
    def test_the_tail(self):
        with tempfile.TemporaryDirectory() as folder:
            log = types.SimpleNamespace(game=Game(), guest=types.SimpleNamespace(proc=types.SimpleNamespace(pid=7)),
                                        read_languages=lambda member: 5)
            with mock.patch.object(widesheet, "_session", types.SimpleNamespace(name=folder)), \
                    mock.patch.object(widesheet, "_pid", 7), mock.patch.object(widesheet, "_last", None), \
                    mock.patch.object(widesheet, "_ef_wide"), mock.patch.object(widesheet, "item_rows", return_value=None), \
                    mock.patch.object(widesheet, "_born", return_value=("16 Fortuary", "Friend's Defiance")):
                widesheet.publish(log)
            with open(os.path.join(folder, "party"), "rb") as f:
                data = f.read()
        base = 4 + 4 * struct.calcsize("<72sB64s384s") + 8
        self.assertEqual(len(data), base + 4 * 64)
        day, year = struct.unpack_from("<24s40s", data, base)
        self.assertEqual((day.rstrip(b"\0"), year.rstrip(b"\0")), (b"16 Fortuary", b"Friend's Defiance"))
        # (a row with no class, an empty slot, has no birthday)
        self.assertEqual(data[base + 64:base + 128], bytes(64))


if __name__ == "__main__":
    unittest.main()
