"""following.py: what the Loader's window, the start with no window (`play`) and the `dicelog` command each do as
they follow a game, held to the same in all three."""

import argparse
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import __main__ as cli  # noqa: E402
from dsloader import dicelog, folderlock, following, gamereports, launch, namedsaves, ownsaves, ravlog  # noqa: E402
from test_namedsaves import save  # noqa: E402


class LogTests(unittest.TestCase):
    def other(self, loaded, sequel):
        log = object.__new__(ravlog.RavDiceLog if sequel else dicelog.DiceLog)
        with mock.patch.object(ravlog, "running", return_value=loaded):
            return following.other_games(None, log)

    def test_the_other_games_log_is_told(self):
        self.assertFalse(self.other(None, False))  # (no helper loaded yet: nothing to go by)
        self.assertFalse(self.other(None, True))
        self.assertFalse(self.other(False, False))
        self.assertFalse(self.other(True, True))
        self.assertTrue(self.other(True, False))
        self.assertTrue(self.other(False, True))

    def test_the_other_games_log_is_closed_and_made_afresh(self):
        old, new = mock.Mock(), mock.Mock()
        with mock.patch.object(following, "other_games", return_value=True):
            self.assertIs(following.log_for(None, old, lambda: new), new)
        old.close.assert_called_once_with()
        with mock.patch.object(following, "other_games", return_value=False):
            self.assertIs(following.log_for(None, new, self.fail), new)
        new.close.assert_not_called()

    def test_a_restart_is_kept_before_it_is_let_go(self):
        done = []
        log = mock.Mock()
        log.detach.side_effect = lambda: done.append("detach")
        log.still_patched.return_value = True
        self.assertFalse(following.restarted(log, lambda: done.append("before")))
        self.assertEqual(done, [])
        log.still_patched.return_value = False
        self.assertTrue(following.restarted(log, lambda: done.append("before")))
        self.assertEqual(done, ["before", "detach"])

    def test_endings(self):
        both = launch.BUILD_OTHER_EXIT
        for started, code, note, building, want in (
                ("dsun", both, None, False, following.BUILD_OTHER), ("dsun", both, None, True, following.CRASHED),
                (None, both, None, False, following.CRASHED), ("dsun", 0, None, True, following.BUILT),
                ("dsun", 0, None, False, following.CLOSED), ("dsun", 0, "Error", False, following.CRASHED),
                ("dsun", 3, None, False, following.CRASHED), ("dsun", 3, None, True, following.CRASHED)):
            with self.subTest(started=started, code=code, note=note, building=building), \
                    mock.patch.object(launch, "STARTED", started):
                self.assertEqual(following.ending(code, note, building), want)


class SavesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, self.named = os.path.join(tmp.name, "game"), os.path.join(tmp.name, "named")
        self.home = os.path.join(tmp.name, "home")
        for folder in (self.game, self.home):
            os.mkdir(folder)
        for patch in (mock.patch.multiple(namedsaves, NAMED=self.named, NAMED_WOTR=self.named + "2"),
                      mock.patch.object(launch, "HERE", self.home), mock.patch.object(launch, "saves_overlay", return_value=True)):
            patch.start()
            self.addCleanup(patch.stop)

        self.clock = 1000.0  # (ownsaves': a save is taken once it has stood SETTLED seconds)
        clock = mock.patch.object(ownsaves, "time", mock.Mock(monotonic=lambda: self.clock))
        clock.start()
        self.addCleanup(clock.stop)

    def write(self, name, title, old=True):
        path = os.path.join(self.game, name)
        with open(path, "wb") as f:
            f.write(save(title))
        if old:
            os.utime(path, (1000, 1000))

    def named_now(self):
        return sorted(os.listdir(self.named)) if os.path.isdir(self.named) else []

    def test_looked_at_every_few_seconds(self):
        saves = following.NamedSaves()
        with mock.patch.object(saves, "copy", return_value=(["x"], [])) as copy:
            self.assertEqual([saves.look(lambda: "sl", lambda: None, now) for now in (10.0, 11.0, 12.9, 13.0)],
                             [(["x"], ""), ([], ""), ([], ""), (["x"], "")])
        self.assertEqual(copy.call_count, 2)

    def test_a_save_not_copied_is_told_once_it_lasts(self):
        saves, full = following.NamedSaves(), ["SAVE01.SAV: the drive is full"]
        line = following.not_copied(full)
        told = []
        for n, failed in enumerate((full, [], full, full, full, [], full, full)):
            with mock.patch.object(saves, "copy", return_value=([], failed)):
                told.append(saves.look(lambda: "sl", lambda: None, 10.0 * (n + 1))[1])
        self.assertEqual(told, ["", "", "", line, "", "", "", line])

    def play(self, passes, on_pass=lambda n: None, area_test=None):
        """`play` with a stand-in game that runs PASSES passes of the loop, then closes."""
        dosbox = mock.Mock(pid=7, returncode=0)
        dosbox.poll.side_effect = [None] * (passes + 1) + [0] * 5
        log = mock.Mock()
        log.take_dialogue.return_value = []
        done = []

        def lines():
            done.append(1)
            on_pass(len(done))
            return []
        log.lines.side_effect = lines
        test = mock.Mock(**{"restore_saves.return_value": None}) if area_test else None
        with mock.patch.object(cli, "_ravager_dir", return_value=None), mock.patch.object(cli, "_game_dir", return_value=self.game), \
                mock.patch("dsloader.bothgames.go_on", return_value=True), mock.patch("dsloader.oldrecompiled.go_on", return_value=True), \
                mock.patch("dsloader.areatest.begin", return_value=test), \
                mock.patch.object(launch, "launch", return_value=(dosbox, None)), mock.patch.object(launch, "LAST_SETTINGS", {}), \
                mock.patch.object(launch, "left_out_line", return_value=None), mock.patch.object(gamereports, "game_end_note", return_value=None), \
                mock.patch.object(launch, "release_game"), mock.patch.object(cli, "connect", return_value=mock.Mock(**{"proc.pid": 7})), \
                mock.patch.object(ravlog, "running", return_value=False), mock.patch.object(ravlog, "make", return_value=log), \
                mock.patch("time.sleep", self.slept):
            cli.cmd_play(argparse.Namespace(ravager=False, area_test=area_test))
        with open(os.path.join(self.home, "play.log")) as f:
            return f.read()

    def slept(self, seconds):
        self.clock += seconds

    def test_play_copies_the_saves(self):
        self.write("SAVE01.SAV", "Before the gate")
        said = self.play(2)
        self.assertEqual(self.named_now(), ["Page 1 slot 01 - Before the gate.SAV"])
        self.assertIn("Save copied to Named saves: Page 1 slot 01 - Before the gate.SAV", said)

    def test_play_says_what_it_could_not_copy(self):
        self.write("SAVE01.SAV", "Before the gate")
        with mock.patch.object(namedsaves, "write_new", side_effect=OSError(28, "No space left on device")):
            said = self.play(2)
        self.assertIn("Not copied to Named saves: SAVE01.SAV: [Errno 28] No space left on device", said)

    def test_play_copies_a_save_made_just_before_the_game_closed(self):
        self.play(2, lambda n: self.write("SAVE02.SAV", "Last of all", old=False) if n == 2 else None)
        self.assertEqual(self.named_now(), ["Page 1 slot 02 - Last of all.SAV"])

    def test_the_last_look_keeps_to_the_engine_that_played(self):
        """Once the lock is let go, the Options tab's choice for the next start answers in its place."""
        engines = iter([True, True])
        done = []

        def release():
            done.append("release")
        with mock.patch.object(launch, "saves_overlay", lambda: next(engines)), mock.patch.object(namedsaves, "sync") as sync, \
                mock.patch("time.sleep", lambda s: done.append(s)):
            sync.return_value = []
            following.last_look(self.game, None, release)
        self.assertEqual(done, ["release", ownsaves.SETTLED])
        self.assertEqual([call.kwargs["overlay"] for call in sync.call_args_list], [True, True])

    def test_play_copies_nothing_of_an_area_test(self):
        self.write("SAVE01.SAV", "Before the gate")
        self.play(2, area_test="1:2:3")
        self.assertEqual(self.named_now(), [])


class DicelogTests(unittest.TestCase):
    def test_the_command_takes_the_sequels_log_once_its_helper_loads(self):
        """`dicelog` begun while DOSBox still stood at its prompt: Shattered Lands' log was made and kept, so the
        sequel, loaded after, was waited for without end."""
        first = object.__new__(dicelog.DiceLog)
        second = mock.Mock()
        second.attach.side_effect = KeyboardInterrupt
        guest = mock.Mock(**{"proc.pid": 7})
        with mock.patch.object(first, "attach", side_effect=dicelog.DiceLogError("no helper"), create=True), \
                mock.patch.object(first, "close", create=True) as closed, \
                mock.patch.object(following, "prepare"), mock.patch.object(cli, "connect", return_value=guest), \
                mock.patch.object(launch, "load_settings", return_value={}), mock.patch.object(launch, "find_game_dir", return_value=None), \
                mock.patch.object(launch, "hold_game"), mock.patch.object(folderlock, "follow", return_value=""), \
                mock.patch.object(ravlog, "running", return_value=True), \
                mock.patch.object(ravlog, "make", side_effect=[first, second]), \
                mock.patch("time.sleep"), mock.patch("builtins.print"):
            cli._follow(argparse.Namespace(pid=None, host_base=None, raw=False, all=False))
        closed.assert_called_once_with()
        second.attach.assert_called_once_with()
        second.close.assert_called_once_with(stats_timeout=None)
        guest.proc.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
