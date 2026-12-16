"""Calendar dates, the DOSBox pause and the native screen protocol."""
import os
import struct
import sys
import unittest
from unittest.mock import Mock, patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import calendarboard as b, calendarscreen as screen, tyrcalendar as cal


class CalendarTests(unittest.TestCase):
    def test_whole_year(self):
        for name, start, count in cal.MONTHS:
            page = b.month_of(start)
            self.assertEqual(b.month_of(start + count - 1), page)
            if name in cal.FESTIVALS:
                self.assertEqual(b.MONTHS[page][1] + b.MONTHS[page][2], start)
            else:
                self.assertEqual(b.MONTHS[page][0], name)

    def test_resume_on_display_error(self):
        proc = Mock()
        with self.assertRaises(RuntimeError):
            with screen.paused(proc):
                proc.suspend.assert_called_once()
                proc.resume.assert_not_called()
                raise RuntimeError()
        proc.resume.assert_called_once()
        proc.suspend.return_value = False
        with self.assertRaises(OSError):
            with screen.paused(proc):
                self.fail("calendar shown while the game is running")
        proc.resume.assert_called_once()

    def test_protocol(self):
        for wide in (False, True):
            pages = Mock(wide=wide, today=11)
            pages.page.side_effect = lambda i: bytes([i])
            data = screen.packet(pages)
            self.assertEqual(data[:6], b"TYR1" + bytes([wide, 11]))
            self.assertEqual(list(struct.iter_unpack("<4H", data[6:38])), list(b.buttons(wide)))
            self.assertEqual(data[38:], bytes(range(12)))

    def test_festival_and_rollover(self):
        start = cal.date_of(0)[1]
        for first in (121, 246, 371):
            for day in (first, first + 4, first + 5):
                clock = ((day - start) % cal.YEAR_DAYS) * cal.DAY
                with patch.object(b, "background", return_value=([[b.PAPER]*320 for _ in range(200)], None)), \
                        patch.object(b.Board, "text") as text:
                    page = b.Board("", False, clock, False)
                    page.page(page.today)
                    labels = [c.args[2] for c in text.call_args_list]
                    self.assertIn(b.today_name(page.day), labels)
                    self.assertEqual("Today" in labels, day < first + 5)
                    self.assertEqual(page.day, (day - 1) % cal.YEAR_DAYS + 1)

    def test_sun_days(self):
        """Highest and lowest sun (the year's first day and its middle) are festivals too: TODAY names them as the
        logs do, the wide list gives all five festivals in the year's order, and their numbers are marked."""
        self.assertEqual([f[0] for f in b.FESTIVAL_LIST],
                         ["Highest Sun", "Dessalia", "Lowest Sun", "Assalia", "Zenalia"])
        self.assertEqual((b.today_name(1), b.today_name(188), b.today_name(2)), ("Highest Sun", "Lowest Sun", cal.day_name(2)))
        start = cal.date_of(0)[1]
        for day, name in ((1, "Highest Sun"), (188, "Lowest Sun")):
            clock = ((day - start) % cal.YEAR_DAYS) * cal.DAY
            for wide in (False, True):
                with patch.object(b, "background", return_value=([[b.PAPER]*480 for _ in range(270)], None)), \
                        patch.object(b.Board, "text") as text:
                    page = b.Board("", wide, clock, False)
                    labels = [c.args[2] for c in text.call_args_list]
                    self.assertIn(name, labels)
                    if wide:
                        self.assertIn("Highest Sun", labels)
                        self.assertIn("Lowest Sun", labels)
                    text.reset_mock()
                    page.page(b.month_of(day))
                    marked = [c.args for c in text.call_args_list if c.args[2] == str(day - b.MONTHS[b.month_of(day)][1] + 1)]
                    self.assertTrue(any(args[3] == b.GOLD for args in marked), marked)

    def test_installed_boards(self):
        for sequel, var in enumerate(("DSUN_SL", "DSUN_WOTR")):
            if not os.environ.get(var):
                continue
            for wide, (w, h) in enumerate(b.SIZES):
                pages = b.Board(os.environ[var], bool(wide), 0, bool(sequel))
                self.assertEqual(pages.day, cal.date_of(0, bool(sequel))[1])
                self.assertEqual(len(screen.packet(pages)), 38 + 12*w*h*3)
