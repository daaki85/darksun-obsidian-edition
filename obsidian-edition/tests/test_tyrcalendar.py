"""The Calendar of Tyr (dsloader.tyrcalendar): the year names of a king's age, the months and festivals, the
birthday each character has from name and race (the same sum as Dark Sun Recompiled's creation_birthday, so the
two give the same day), and the wide sheet file's Born tail (widesheet.publish)."""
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
        self.assertEqual(t.year_name(27), "Wind's Reverence")  # (Wake of the Ravager's)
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
        self.assertEqual(t.date_text(0), "1 Dominary, Priest's Defiance")
        self.assertEqual(t.date_of(0, True), (27, 1))
        self.assertEqual(t.date_of(t.YEAR, False), (27, 1))
        self.assertEqual(t.date_of(16 * 3600, False), (26, 2))  # (midnight after the first day's 08:00 start)

    def test_birthdays_match_recompiled(self):
        # (Dark Sun Recompiled's tests/wide_creation.c holds the same two)
        self.assertEqual(t.birthday("Gerakis", 5), 76)
        self.assertEqual(t.birthday("Dag", 1), 337)
        self.assertEqual(t.birthday("Gerakis" + "x" * 20, 5), t.birthday("Gerakis" + "x" * 8, 5))  # (15 letters)

    def test_birthday_clock(self):
        self.assertEqual(t.birthday_clock(2), t.DAY - game.CLOCK_START)
        self.assertEqual(t.birthday_clock(1), t.YEAR - game.CLOCK_START)  # (day 1 passed at the start: next year)
        self.assertEqual(t.birthdays_passed(2, t.birthday_clock(2) - 1), 0)
        self.assertEqual(t.birthdays_passed(2, t.birthday_clock(2)), 1)
        self.assertEqual(t.birthdays_passed(2, t.birthday_clock(2) + t.YEAR), 2)

    def test_born_year(self):
        # (Gerakis, 34 on day 1 of Priest's Defiance, his birthday ahead: born 35 years before, Friend's Defiance)
        self.assertEqual(t.born_text("Gerakis", 5, 34, 0, False), ("16 Fortuary", "Friend's Defiance"))
        after = t.birthday_clock(76) + 60
        self.assertEqual(t.born_text("Gerakis", 5, 35, after, False), ("16 Fortuary", "Friend's Defiance"))
        self.assertIsNone(t.born_text("Gerakis", 5, None, 0, False))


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
