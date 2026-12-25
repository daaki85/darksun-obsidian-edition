"""A second date click must leave the pending Recompiled calendar intact."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from dsloader import calendarscreen, launch, pagescreen as screen, ravlog


class CalendarMailbox(unittest.TestCase):
    def test_pending_packet_survives_another_click(self):
        with patch.object(screen, "_pid", None), patch.object(screen, "_session", None), \
                patch.object(screen.freeze, "is_recompiled", return_value=True), \
                patch.object(launch, "find_game_dir", return_value="sl"), \
                patch.object(ravlog, "wotr_folder", return_value="wotr"):
            path = Path(screen.environment({})["DS_CALENDAR"])
            self.addCleanup(screen._session.cleanup)
            proc = Mock(pid=23)
            screen.started(proc.pid)
            guest = SimpleNamespace(proc=proc, read=Mock())
            for sequel, folder in ((False, "sl"), (True, "wotr")):
                for mode, wide in ((b"C", False), (b"W", True), (b"CP", False), (b"WP", True)):
                    with self.subTest(sequel=sequel, mode=mode), patch.object(calendarscreen.board, "Board") as board:
                        game = SimpleNamespace(sequel=sequel, game_time=Mock(return_value=0))
                        log = SimpleNamespace(guest=guest, game=game, game_dir=folder)
                        months = board.return_value
                        months.today, months.wide = 3, wide
                        months.page.side_effect = lambda i: bytes([i])
                        path.write_bytes(mode)
                        calendarscreen.show(log)
                        pending = path.read_bytes()
                        if len(mode) == 1:  # (a Recompiled that has the calendar alone)
                            self.assertEqual(pending[:6], b"TYR1" + bytes([wide, 3]))
                            self.assertEqual(pending[38:], bytes(range(12)))
                        else:
                            self.assertEqual(pending[:8], b"PAG1" + bytes([wide, 0, 3, 12]))
                            self.assertEqual(pending[-12:], bytes(range(12)))
                        calendarscreen.show(log)
                        self.assertEqual(path.read_bytes(), pending)
                        board.assert_called_once_with(folder, wide, 0, sequel)
                        game.game_time.assert_called_once_with()
                        proc.suspend.assert_not_called()
