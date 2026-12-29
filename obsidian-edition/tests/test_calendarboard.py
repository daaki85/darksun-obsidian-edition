"""Calendar dates, the DOSBox pause and the native screen protocol."""
import os
import struct
import sys
import unittest
from unittest.mock import Mock, patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import calendarboard as b, calendarscreen, pagescreen, tyrcalendar as cal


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
            with pagescreen.paused(proc):
                proc.suspend.assert_called_once()
                proc.resume.assert_not_called()
                raise RuntimeError()
        proc.resume.assert_called_once()
        proc.suspend.return_value = False
        with self.assertRaises(OSError):
            with pagescreen.paused(proc):
                self.fail("calendar shown while the game is running")
        proc.resume.assert_called_once()

    def test_protocol(self):
        for wide in (False, True):
            pages = Mock(wide=wide, today=11)
            pages.page.side_effect = lambda i: bytes([i])
            data = calendarscreen.older_packet(calendarscreen.Calendar(pages))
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
                    self.assertIn(cal.today_name(page.day), labels)
                    self.assertEqual("Today" in labels, any(d <= page.day < d + n for _, d, n in b.FESTIVAL_LIST))
                    self.assertEqual(page.day, (day - 1) % cal.YEAR_DAYS + 1)

    def test_sun_days(self):
        """Highest and lowest sun (the year's first day and its middle) are festivals too: TODAY names them as the
        logs do, the wide list gives all five festivals in the year's order, and their numbers are marked."""
        self.assertEqual([f[0] for f in b.FESTIVAL_LIST],
                         ["Highest Sun", "Dessalia", "Lowest Sun", "Assalia", "Zenalia"])
        self.assertEqual((cal.today_name(1), cal.today_name(188), cal.today_name(2)), ("Highest Sun", "Lowest Sun", cal.day_name(2)))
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

    def test_openings_and_midnight(self):
        for sequel in (False, True):
            start = cal.date_of(0, sequel)[1]
            for day in (start, *(f[1] for f in b.FESTIVAL_LIST)):
                midnight = ((day - start) % cal.YEAR_DAYS) * cal.DAY - b.game.CLOCK_START
                for clock in ([0] if day == start else [midnight - 60, midnight + 60]):
                    with patch.object(b, "background", return_value=([[b.PAPER]*320 for _ in range(200)], None)), \
                            patch.object(b.Board, "text") as text:
                        page = b.Board("", False, clock, sequel)
                        year, expected = cal.date_of(clock, sequel)
                        self.assertEqual(page.day, expected)
                        self.assertIn(cal.today_name(expected), [c.args[2] for c in text.call_args_list])
                        self.assertTrue(any(cal.year_name(year) in c.args[2] for c in text.call_args_list))
                        page.page(page.today)
                        if any(d <= expected < d + n for _, d, n in b.FESTIVAL_LIST):
                            self.assertIn("Today", [c.args[2] for c in text.call_args_list])

    def test_missing_tk_reaches_the_panel_without_pausing(self):
        from dsloader import dicelog, launch
        log = Mock()
        log.played.return_value = None  # (the folder of the game's pictures alone)
        log.game.sequel = False
        log.game.in_combat.return_value = False
        log._lines.return_value = []
        log._panel.calendar_requested = True
        log._open_page = lambda pages: dicelog.DiceLog._open_page(log, pages)
        log._open_calendar = lambda: dicelog.DiceLog._open_calendar(log)
        log._in_panel = lambda lines: dicelog.DiceLog._in_panel(log, lines)
        log._menu_click.return_value = []
        with patch.dict(sys.modules, {"tkinter": None}), patch.object(pagescreen.freeze, "is_recompiled", return_value=False), \
                patch.object(launch, "find_game_dir", return_value="game"):
            self.assertEqual(dicelog.DiceLog.lines(log), ["The Merchants' Calendar needs Tk"])
        log._panel.log.add.assert_called_once_with(["The Merchants' Calendar needs Tk"])
        log.guest.guest.proc.suspend.assert_not_called()

    def test_return_focus_or_give_a_hint(self):
        from dsloader import launch
        log = Mock()
        log.played.return_value = None  # (the folder of the game's pictures alone)
        log.game.sequel = False
        log.quicksave.hold.return_value = False  # (DOSBox paused)
        log.game.game_time.return_value = 0
        proc = log.guest.guest.proc
        for captured in (True, False):
            restore = Mock(return_value=captured)
            with patch.dict(sys.modules, {"tkinter": Mock()}), patch.object(pagescreen.freeze, "is_recompiled", return_value=False), \
                    patch.object(launch, "find_game_dir", return_value="game"), patch.object(b, "background"), \
                    patch.object(b, "Board"), patch.object(pagescreen, "display"), patch.object(pagescreen, "_game_window", return_value=restore):
                notice = calendarscreen.show(log)
            restore.assert_called_once()
            self.assertEqual(notice, None if captured else "Click the game to recapture the mouse.")
        self.assertEqual(proc.resume.call_count, 2)

    def test_mouse_restore_checks_window_and_grab(self):
        with patch.object(pagescreen.sys, "platform", "linux"), patch.object(pagescreen, "_xdo") as xdo, \
                patch.object(pagescreen, "_grabbed", side_effect=[True, False, True]):
            xdo.side_effect = ["42", "123", "X=3\nY=4", "123", "", "", "42", ""]
            restore = pagescreen._game_window(123, True)
            self.assertTrue(restore())
            xdo.assert_any_call("windowfocus", "42")
            xdo.assert_any_call("mousemove", "--", "3", "4")
            xdo.assert_called_with("key", "--window", "42", "ctrl+F10")
            xdo.side_effect = ["42", "321"]
            self.assertIsNone(pagescreen._game_window(123, True))

    def test_installed_boards(self):
        for sequel, var in enumerate(("DSUN_SL", "DSUN_WOTR")):
            if not os.environ.get(var):
                continue
            for wide, (w, h) in enumerate(b.SIZES):
                pages = b.Board(os.environ[var], bool(wide), 0, bool(sequel))
                self.assertEqual(pages.day, cal.date_of(0, bool(sequel))[1])
                self.assertEqual(len(calendarscreen.older_packet(calendarscreen.Calendar(pages))), 38 + 12*w*h*3)
