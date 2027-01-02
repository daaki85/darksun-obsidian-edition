"""One Loader at a time on the game (launch.hold_game), settings.json read and written safely with
several Loaders about (a temporary file of each write's own; an unreadable file never saved over or
taken for the defaults; a hand-edited file's odd shapes read, not raised), and the Loader attaching
to the DOSBox it started by its pid."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from dsloader import bothgames, dicelog, folderlock, freeze, gamereports, launch, pagescreen, ravager, wotrart  # noqa: E402
from dsloader import __main__ as cli  # noqa: E402
from dsloader import ravlog  # noqa: E402,F401  (imported before a test mocks DiceLog: ravlog.PASS reads DiceLog.PASS at import)

# a second process taking the lock and keeping it until its stdin closes
HOLDER = """
import sys
sys.path.insert(0, sys.argv[1])
from dsloader import launch
launch.hold_game("Play Shattered Lands (no Loader window)", sys.argv[2])
print("held", flush=True)
sys.stdin.read()
"""


class GameLockTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        self.lock = os.path.join(d, "game.lock")
        self.addCleanup(launch.release_game)

    def holder(self) -> subprocess.Popen:
        proc = subprocess.Popen([sys.executable, "-c", HOLDER, HERE, self.lock], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True)
        def end():
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            proc.stdin.close()
            proc.stdout.close()
        self.addCleanup(end)
        self.assertEqual(proc.stdout.readline().strip(), "held")
        return proc

    def test_a_second_process_is_refused_naming_the_first(self):
        proc = self.holder()
        with self.assertRaises(launch.GameBusy) as caught:
            launch.hold_game("the Loader's window", self.lock)
        self.assertIn(f"Play Shattered Lands (no Loader window) (process {proc.pid})", str(caught.exception))
        self.assertFalse(launch.holds_game())

    def test_a_dead_holders_lock_is_no_lock(self):
        """The holder killed (no release): its lock went with it, and its file is taken over."""
        proc = self.holder()
        proc.kill()
        proc.wait()
        self.assertTrue(os.path.exists(self.lock))
        launch.hold_game("the Loader's window", self.lock)
        self.assertEqual(launch.lock_holder(self.lock), (os.getpid(), "the Loader's window"))

    def test_held_again_by_the_same_process_and_released(self):
        launch.hold_game("the Loader's window", self.lock)
        launch.hold_game("the Loader's window", self.lock)  # (a second start from the same window)
        self.assertTrue(launch.holds_game())
        launch.release_game()
        self.assertFalse(launch.holds_game())
        self.assertEqual(os.path.getsize(self.lock), 0)
        launch.release_game()  # (nothing held: nothing done)

    def test_without_a_system_lock_the_pid_decides(self):
        """Where the file can't be locked (a network drive), a live pid in it refuses and a dead
        one's file is taken over."""
        with open(self.lock, "w") as f:
            f.write("4000000 the dicelog command\n")
        with mock.patch.object(launch, "_lock_file", lambda fd: None):
            with mock.patch.object(launch, "pid_alive", lambda pid: True):
                with self.assertRaises(launch.GameBusy) as caught:
                    launch.hold_game("the Loader's window", self.lock)
                self.assertIn("The dicelog command (process 4000000)", str(caught.exception))
            with mock.patch.object(launch, "pid_alive", lambda pid: False):
                launch.hold_game("the Loader's window", self.lock)
        self.assertEqual(launch.lock_holder(self.lock)[0], os.getpid())

    def test_pid_alive(self):
        self.assertTrue(launch.pid_alive(os.getpid()))
        self.assertFalse(launch.pid_alive(0))
        if os.path.isdir("/proc/self"):
            ended = subprocess.Popen([sys.executable, "-c", ""], stdout=subprocess.PIPE)
            ended.stdout.read()  # (ended, and not collected yet: once a "still running" game)
            for _ in range(200):
                if not launch.pid_alive(ended.pid):
                    break
                time.sleep(0.01)
            self.assertFalse(launch.pid_alive(ended.pid))
            ended.wait()
            ended.stdout.close()

    def test_launch_refused_before_anything_is_written(self):
        """A second launch while another holds the game: GameBusy, and the dos folder's copies
        (prepare_patched_game) not touched."""
        self.holder()
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(launch, "GAME_LOCK", self.lock), \
                mock.patch.object(launch, "SETTINGS", os.path.join(d, "settings.json")), \
                mock.patch.object(launch, "prepare_patched_game") as prepare:
            with self.assertRaises(launch.GameBusy):
                launch.launch(d)
            prepare.assert_not_called()

    def game(self) -> subprocess.Popen:
        """A process standing in for the game a Loader started (DOSBox)."""
        proc = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE)

        def end():
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            proc.stdin.close()
        self.addCleanup(end)
        return proc

    def test_the_game_outlives_the_loader_that_started_it(self):
        """The window closed with its game still running: the lock goes, but the game's line stays
        in the file, so a second start is refused (the copies not rebuilt under the running game)
        while a Loader following that game may still take the lock; once the game has closed, a
        start goes ahead."""
        game = self.game()
        launch.hold_game("the Loader's window", self.lock)
        launch.note_game(game.pid, sys.executable)
        self.assertEqual(launch.lock_game(self.lock), (game.pid, os.path.basename(os.path.realpath(sys.executable)).lower()))
        launch.release_game()
        self.assertTrue(os.path.exists(self.lock))  # (kept: the game runs on)
        self.assertEqual(launch.running_game(self.lock), game.pid)
        launch.hold_game("the dicelog command", self.lock)  # (following it: allowed, its line kept)
        self.assertEqual(launch.lock_game(self.lock)[0], game.pid)
        launch.release_game()
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(launch, "GAME_LOCK", self.lock), \
                mock.patch.object(launch, "SETTINGS", os.path.join(d, "settings.json")), \
                mock.patch.object(launch, "_launch") as started:
            with self.assertRaises(launch.GameBusy) as caught:
                launch.launch(d)
            self.assertIn(f"still running (process {game.pid})", str(caught.exception))
            started.assert_not_called()
            self.assertFalse(launch.holds_game())
            game.kill()
            game.wait()
            self.assertEqual(launch.running_game(self.lock), 0)
            started.return_value = (mock.Mock(pid=4321, args=["DOSBox.exe", "-conf"]), None)
            launch.launch(d)
            started.assert_called_once()
            self.assertEqual(launch.lock_game(self.lock)[0], 4321)
            self.assertEqual(launch.LAST_SETTINGS, {})
            launch.release_game()  # (its lock in D: Windows deletes no folder with an open file in it)

    def copies(self):
        """Two copies of each game: {name: folder}, the sequel's two and Shattered Lands' two, the second of each in a
        folder whose name ends in a no-break space (the lock file's line lost it, Codex's #1659)."""
        root = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(root, ignore_errors=True))
        out = {}
        for name, size in (("wake", ravager.WOTR_SIZE), ("wake 2", ravager.WOTR_SIZE), ("sl", 611408), ("sl 2", 611408)):
            out[name] = os.path.join(root, name + "\u00a0" * name.endswith("2"))
            os.mkdir(out[name])
            with open(os.path.join(out[name], "DSUN.EXE"), "wb") as f:
                f.truncate(size)
            open(os.path.join(out[name], "RESOURCE.GFF"), "wb").close()
        return out

    def test_the_running_copys_folder_is_the_one_whose_saves_are_used(self):
        """Two copies of a game, the Options tab naming one and the other running: the quick saves, F9's window and
        the pages take the running one's folder, from a Loader opened later too, and the named one's once it has closed."""
        folders, game = self.copies(), self.game()
        named = {"game_dir": folders["sl"], "wotr_dir": folders["wake"], "recompiled": sys.executable}
        with mock.patch.object(launch, "GAME_LOCK", self.lock), \
                mock.patch.object(wotrart, "is_wotr_resources", return_value=True), \
                mock.patch.object(launch, "load_settings", lambda *a, **k: dict(named)):
            for sequel, running in ((True, "wake 2"), (False, "sl 2")):
                launch.hold_game("the Loader's window")
                launch.note_game(game.pid, sys.executable, folder=folders[running])
                for later in (False, True):
                    if later:
                        launch.release_game()
                        launch.hold_game("the dicelog command")
                    with self.subTest(running=running, later=later):
                        self.assertEqual(launch.running_dir(sequel), folders[running])
                        self.assertIsNone(launch.running_dir(not sequel))  # (never the other game's)
                        self.assertEqual(self.quick_dir(sequel, folders["sl"]), folders[running])
                        self.assertEqual(self.page_dir(sequel, folders["sl"]), folders[running])
                launch.release_game()
                self.assertEqual(launch.running_dir(sequel), folders[running])  # (nobody holding it, the game still up)
            game.kill()
            game.wait()
            self.assertIsNone(launch.running_dir(False))
            with mock.patch.object(launch, "running_dir", lambda sequel: folders["wake 2"]):  # (not the window's last start's)
                self.assertEqual(ravlog.wotr_folder(folders["wake"]), folders["wake 2"])
            self.assertEqual(ravlog.wotr_folder(folders["sl"]), folders["wake"])

    @staticmethod
    def quick_dir(sequel, game_dir):
        """The folder a pass of the quick saves is given."""
        log = GameLockTests.log(sequel, game_dir)
        with mock.patch.object(ravlog.RavDiceLog, "_quick_ranges", return_value=True), \
                mock.patch.object(folderlock, "played_from", lambda pid: (launch.running_dir(sequel), "")):
            log._quick_pass(False, 0.0)
        return log.quicksave.tick.call_args[0][2]

    @staticmethod
    def log(sequel, game_dir):
        log = object.__new__(ravlog.RavDiceLog if sequel else dicelog.DiceLog)
        log.proficient = mock.Mock(**{"mind.pending": False})
        log.__dict__.update(_trip=None, _quick_dir=None, _quick_look=(None, 0.0), game_dir=game_dir, game=None, tsr_hdr=0, guest=mock.Mock())
        log.quicksave = mock.Mock(log_going=False, label=None)
        log.quicksave.tick.return_value = []
        return log

    def test_the_quick_saves_wait_for_the_games_own_folder(self):
        """Asked for again every two seconds. It is never the Options tab's, another mod folder's perhaps (F5 wrote over all
        five good ones there): after ten seconds of nothing the player is told, and it is still looked for."""
        folders = self.copies()
        for sequel, own, other in ((False, folders["sl 2"], folders["wake"]), (True, folders["wake 2"], folders["sl"])):
            with self.subTest(sequel=sequel):
                log = self.log(sequel, folders["wake" if sequel else "sl"])
                asked = []

                def look(at, said, log=log, asked=asked):
                    with mock.patch.object(folderlock, "played_from", lambda pid: asked.append((at, pid)) or said), \
                            mock.patch.object(ravlog.RavDiceLog, "_quick_ranges", return_value=True):
                        log._quick_pass(False, at)
                    return log.quicksave.tick.call_args[0][2]
                self.assertEqual([look(100 + n / 2, None) for n in range(20)], [None] * 20)
                self.assertEqual(asked, [(100.0 + 2 * n, log.guest.guest.proc.pid) for n in range(5)])
                self.assertEqual([look(110, None), look(111, (own, "dosbox")), look(112, (other, "dosbox"))], [""] * 3)
                self.assertEqual([look(114, (own, "dosbox")), look(200, None)], [own] * 2)

    def test_a_game_loaded_where_the_quick_saves_have_no_turn(self):
        """A road is asked for in their place, or the sequel's helper has none yet: they are told of the load all the same,
        and make no autosave of that game."""
        for sequel, trip, ranges in ((False, mock.Mock(asked=1), True), (True, None, False)):
            log = self.log(sequel, "")
            log._trip = trip
            with mock.patch.object(ravlog.RavDiceLog, "_quick_ranges", return_value=ranges):
                for loading in (False, True):
                    self.assertEqual(log._quick_pass(loading, 1.0), [])
                    self.assertEqual(log.quicksave.loaded.call_count, loading)

    @staticmethod
    def page_dir(sequel, game_dir):
        """The folder the calendar, the Journal and the world map are made from."""
        log = mock.Mock(game_dir=game_dir)
        log.played.return_value = None  # (where it can't be told: the pages need the game's pictures alone)
        log.game.sequel = sequel
        make = mock.Mock(return_value=None)
        with mock.patch.object(freeze, "is_recompiled", return_value=False), mock.patch.dict(sys.modules, {"tkinter": mock.Mock()}):
            pagescreen.show(log, "The map", make)
        return make.call_args[0][0]

    def test_a_pid_reused_by_another_program_is_not_the_game(self):
        with mock.patch.object(launch, "pid_alive", lambda pid: True):
            with mock.patch.object(launch, "process_name", lambda pid: "notepad.exe"):
                self.assertFalse(launch.game_alive(1234, "dosbox.exe"))
            with mock.patch.object(launch, "process_name", lambda pid: "DOSBox.exe".lower()):
                self.assertTrue(launch.game_alive(1234, "DOSBox.exe"))
            with mock.patch.object(launch, "process_name", lambda pid: None):  # (can't tell: alive is enough)
                self.assertTrue(launch.game_alive(1234, "dosbox.exe"))
        self.assertFalse(launch.game_alive(0, "dosbox.exe"))

    def test_a_dead_games_lock_file_is_emptied(self):
        game = self.game()
        launch.hold_game("the Loader's window", self.lock)
        launch.note_game(game.pid, "python")
        game.kill()
        game.wait()
        launch.release_game()
        self.assertEqual(os.path.getsize(self.lock), 0)

    @unittest.skipUnless(sys.platform.startswith("linux") or os.name == "nt", "no way to ask a process's program")
    def test_process_name(self):
        self.assertEqual(launch.process_name(os.getpid()), os.path.basename(os.path.realpath(sys.executable)).lower())
        self.assertIsNone(launch.process_name(0))

    def test_dicelog_command_refused(self):
        self.holder()
        with mock.patch.object(launch, "GAME_LOCK", self.lock):
            with self.assertRaises(cli.CliError) as caught:
                cli.cmd_dicelog(argparse.Namespace(pid=None, host_base=None, raw=False, all=False))
        self.assertIn("has already started", str(caught.exception))


class SettingsTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        self.dir = d
        self.addCleanup(launch.release_game)
        for patcher in (mock.patch.object(launch, "SETTINGS", os.path.join(d, "settings.json")),
                        mock.patch.object(launch, "GAME_LOCK", os.path.join(d, "game.lock")),
                        mock.patch.object(bothgames, "missing", return_value=None)):  # (its question: test_bothgames)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, data) -> None:
        with open(launch.SETTINGS, "w") as f:
            json.dump(data, f)

    def test_each_write_has_a_temporary_file_of_its_own(self):
        used = []
        real = os.replace

        def replace(src, dst):
            used.append(os.path.basename(src))
            return real(src, dst)
        with mock.patch("os.replace", replace):
            launch.save_settings({"steady_pace": False})
            launch.save_settings({"steady_pace": True})
        self.assertEqual(len(set(used)), 2)
        self.assertNotIn("settings.json.tmp", used)
        self.assertTrue(all(name.startswith("settings.json.") and name.endswith(".tmp") for name in used))
        self.assertEqual(os.listdir(self.dir), ["settings.json"])  # (none left behind)

    def test_a_failed_write_leaves_no_temporary_file(self):
        with mock.patch("os.replace", side_effect=PermissionError(13, "in use")), mock.patch("time.sleep"):
            with self.assertRaises(PermissionError):
                launch.save_settings({"steady_pace": False})
        self.assertEqual(os.listdir(self.dir), [])

    def test_unreadable_is_not_missing(self):
        """Missing: no settings, strictly or not. There but held elsewhere: tried again, then a
        plain read gives none and a strict one raises SettingsUnreadable (an OSError)."""
        self.assertEqual(launch.load_settings(strict=True), {})
        self.write({"steady_pace": False})
        import builtins
        real_open = builtins.open
        tries = []

        def locked(path, *args, **kwargs):
            if path == launch.SETTINGS:
                tries.append(1)
                raise PermissionError(13, "in use", path)
            return real_open(path, *args, **kwargs)
        with mock.patch("builtins.open", locked), mock.patch("time.sleep"):
            self.assertEqual(launch.load_settings(), {})
            self.assertEqual(len(tries), launch.SETTINGS_TRIES)
            with self.assertRaises(launch.SettingsUnreadable) as caught:
                launch.load_settings(strict=True, tries=3)
            self.assertIn("can't be read just now", caught.exception.strerror)
            with self.assertRaises(launch.LaunchError):  # (a launch never builds the copies from defaults)
                launch.launch(self.dir)
        self.assertIs(launch.load_settings()["steady_pace"], False)

    def held(self):
        """settings.json held elsewhere (an antivirus, a backup) while the block runs."""
        import builtins
        real_open = builtins.open

        def locked(path, *args, **kwargs):
            if path == launch.SETTINGS:
                raise PermissionError(13, "in use", path)
            return real_open(path, *args, **kwargs)
        import contextlib
        stack = contextlib.ExitStack()
        stack.enter_context(mock.patch("builtins.open", locked))
        stack.enter_context(mock.patch("time.sleep"))
        return stack

    def test_pickpocketed_read_strictly(self):
        """The pockets tried, held elsewhere: SettingsUnreadable, never [] (which the next pick
        would save over every earlier try)."""
        self.write({"pickpocketed": ["Dag|41|7|Trader@500"]})
        with self.held():
            with self.assertRaises(launch.SettingsUnreadable):
                launch.pickpocketed()
        self.assertEqual(launch.pickpocketed(), ["Dag|41|7|Trader@500"])

    def test_prepare_reads_the_switches_strictly(self):
        """prepare_patched_game with no settings given never builds the copies from the defaults."""
        self.write({"kalzith": False})
        with self.held(), mock.patch.object(launch.gamepatch, "write_patched") as patched:
            with self.assertRaises(launch.SettingsUnreadable):
                launch.prepare_patched_game(self.dir)
            patched.assert_not_called()

    def test_dicelog_command_waits_for_the_settings(self):
        """The dicelog command's switches and rules read strictly: a file held at the start is
        waited for, not taken for every rule on."""
        self.write({"pickpocketed": ["Dag|41|7|Trader@500"], "helms": False})
        tries = []
        real = launch.load_settings

        def load(strict=False, tries_=None, **kwargs):
            if strict and not tries:
                tries.append(1)
                raise launch.SettingsUnreadable(13, "settings.json can't be read just now (in use)")
            return real(strict=strict, **kwargs)

        class Stop(Exception):
            pass
        log, guest = mock.Mock(), mock.Mock(**{"proc.pid": 7})
        log.use_settings.side_effect = Stop
        with mock.patch.object(launch, "load_settings", load), mock.patch.object(cli, "connect", return_value=guest), \
                mock.patch("dsloader.dicelog.DiceLog", return_value=log), mock.patch("time.sleep"), \
                mock.patch("builtins.print"):
            with self.assertRaises(Stop):
                cli._follow(argparse.Namespace(pid=None, host_base=None, raw=False, all=False))
        self.assertEqual(tries, [1])
        settings, = log.use_settings.call_args.args
        self.assertEqual(settings["pickpocketed"], ["Dag|41|7|Trader@500"])
        self.assertIs(settings["helms"], False)
        log.use_settings.assert_called_once_with(settings, picked_known=True)
        log.close.assert_called_once()
        guest.proc.close.assert_called_once()

    def test_dicelog_waits_for_dosbox_again(self):
        """When DOSBox exits, close the old log and handle before connecting again."""
        from dsloader.dicelog import DiceLog
        from dsloader.process import ProcessError
        first_guest, next_guest = mock.Mock(**{"proc.pid": 7}), mock.Mock(**{"proc.pid": 8})
        first_log, next_log = DiceLog(first_guest), DiceLog(next_guest)
        for log in (first_log, next_log):
            self.addCleanup(log.close)
            log.guest.proc.close.side_effect = lambda log=log: self.assertFalse(log._stats_thread.is_alive())
        worker_started = threading.Event()

        def answer_stats():
            worker_started.set()
            first_log._stats_stop.wait(5)
            return False

        def disconnect():
            self.assertTrue(worker_started.wait(5))
            raise ProcessError("DOSBox closed")

        first_log._answer_stats = answer_stats
        first_log.attach = mock.Mock(return_value="Dice log attached.")
        first_log.still_patched = disconnect
        next_log.attach = mock.Mock(side_effect=KeyboardInterrupt)

        def connect(args):
            if not first_log.attach.called:
                return first_guest
            first_guest.proc.close.assert_called_once()
            self.assertFalse(first_log._stats_thread.is_alive())
            return next_guest

        with mock.patch.object(cli, "connect", side_effect=connect) as opened, \
                mock.patch("dsloader.dicelog.DiceLog", side_effect=[first_log, next_log]), mock.patch("time.sleep"), \
                mock.patch("builtins.print") as said:
            cli._follow(argparse.Namespace(pid=None, host_base=None, raw=False, all=False))
        self.assertEqual(opened.call_count, 2)
        said.assert_any_call("DOSBox can't be read any more (DOSBox closed). Waiting for it...", flush=True)
        next_guest.proc.close.assert_called_once()
        self.assertFalse(next_log._stats_thread.is_alive())

    def test_play_says_settings_unreadable(self):
        """Play Shattered Lands (no Loader window) with settings.json held elsewhere: said as the window says
        it, not "Something went wrong"."""
        import tempfile
        from unittest import mock
        said = []

        def unreadable(args):
            raise launch.SettingsUnreadable(13, "settings.json can't be read just now (in use)")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(launch, "HERE", d), \
                mock.patch.object(cli, "_game_dir", unreadable), \
                mock.patch.dict(sys.modules, {"tkinter": None}), \
                mock.patch("builtins.print", lambda *a, **k: said.append(" ".join(map(str, a)))):
            cli.cmd_play(argparse.Namespace())
        self.assertEqual(len(said), 1)
        self.assertIn("settings.json can't be read just now (in use). A backup or a virus scan may be using the file", said[0])

    def test_play_goes_on_with_its_log_read_only(self):
        """play.log that can't be written: what play has to say is still said, and nothing stops (#1475)."""
        import tempfile
        from unittest import mock
        said = []

        def refused(args):
            raise cli.CliError("No game folder chosen.")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(launch, "HERE", d), \
                mock.patch.object(cli, "_game_dir", refused), mock.patch.dict(sys.modules, {"tkinter": None}), \
                mock.patch("builtins.print", lambda *a, **k: said.append(" ".join(map(str, a)))):
            os.mkdir(os.path.join(d, "play.log"))  # (a folder there: no one can open it to write)
            self.assertEqual(cli.cmd_play(argparse.Namespace()), 1)
        self.assertEqual(set(said), {"No game folder chosen."})

    def test_play_starts_the_sequel(self):
        """`play --ravager` (Play Wake of the Ravager (no Loader window).bat): the sequel's folder started, not
        Shattered Lands', and its dice log made by the helper the game loaded (ravlog.make) once it is there."""
        import tempfile
        dosbox = mock.Mock(pid=7, returncode=0)
        dosbox.poll.side_effect = [None, None, None, 0, 0]
        made = mock.Mock()
        made.lines.return_value = []
        made.take_dialogue.return_value = []
        with tempfile.TemporaryDirectory() as d, mock.patch.object(launch, "HERE", d), \
                mock.patch.object(cli, "_ravager_dir", return_value="/wotr"), \
                mock.patch.object(cli, "_game_dir", side_effect=AssertionError("Shattered Lands' folder asked")), \
                mock.patch.object(launch, "launch", return_value=(dosbox, None)) as started, \
                mock.patch.object(launch, "LAST_SETTINGS", {}), mock.patch.object(launch, "left_out_line", return_value=None), \
                mock.patch.object(gamereports, "game_end_note", return_value=None), mock.patch.object(launch, "release_game"), \
                mock.patch.object(cli, "connect", return_value=mock.Mock(**{"proc.pid": 7})), \
                mock.patch.object(ravlog, "running", side_effect=[None, True]), \
                mock.patch.object(ravlog, "make", return_value=made) as make, mock.patch("time.sleep"):
            cli.cmd_play(argparse.Namespace(ravager=True))
            with open(os.path.join(d, "play.log")) as f:
                said = f.read()
        self.assertEqual(started.call_args[0], ("/wotr", "Play Wake of the Ravager (no Loader window)"))
        make.assert_called_once()
        made.attach.assert_called_once()
        self.assertIn("The dice log follows Wake of the Ravager.", said)

    def test_play_builds_the_other_game_when_closed_before_attaching(self):
        """Build both chosen in windowless Play: the game exits with BUILD_OTHER_EXIT before its memory can be
        read, and the other game is still built (#707), then the Loader's window opened."""
        import tempfile
        import threading
        dosbox = mock.Mock(pid=7, returncode=launch.BUILD_OTHER_EXIT)
        dosbox.poll.return_value = launch.BUILD_OTHER_EXIT
        second = mock.Mock(returncode=0)
        looked = []  # (while it builds, the saves' locks looked after, though the first game has ended)
        second.wait.side_effect = lambda: looked.append(any(one.name == "locks" for one in threading.enumerate()))
        with tempfile.TemporaryDirectory() as d, mock.patch.object(launch, "HERE", d), \
                mock.patch.object(cli, "_ravager_dir", return_value=None), \
                mock.patch.object(cli, "_game_dir", return_value="/sl"), \
                mock.patch.object(launch, "launch", side_effect=[(dosbox, None), (second, None)]) as started, \
                mock.patch.object(launch, "STARTED", "recompiled"), \
                mock.patch.object(launch, "other_game_dir", return_value="/wotr"), \
                mock.patch.object(launch, "built_line", return_value="built"), \
                mock.patch.object(launch, "LAST_SETTINGS", {}), mock.patch.object(launch, "left_out_line", return_value=None), \
                mock.patch.object(launch, "release_game"), \
                mock.patch.object(cli, "connect", side_effect=AssertionError("memory read")), \
                mock.patch.dict(sys.modules, {"dsloader.viewer": mock.Mock()}), mock.patch("time.sleep"):
            cli.cmd_play(argparse.Namespace(ravager=False))
            window = sys.modules["dsloader.viewer"].run
        self.assertEqual(started.call_args_list[1], mock.call("/wotr", "Play Shattered Lands (no Loader window)", build_only=True))
        self.assertEqual(looked, [True])
        window.assert_called_once()

    def test_play_closed_before_attaching_ends_quietly(self):
        """A game closed (exit 0) before its memory could be read: nothing more started."""
        import tempfile
        dosbox = mock.Mock(pid=7, returncode=0)
        dosbox.poll.return_value = 0
        with tempfile.TemporaryDirectory() as d, mock.patch.object(launch, "HERE", d), \
                mock.patch.object(cli, "_ravager_dir", return_value=None), \
                mock.patch.object(cli, "_game_dir", return_value="/sl"), \
                mock.patch.object(launch, "launch", return_value=(dosbox, None)) as started, \
                mock.patch.object(launch, "STARTED", "recompiled"), \
                mock.patch.object(launch, "LAST_SETTINGS", {}), mock.patch.object(launch, "left_out_line", return_value=None), \
                mock.patch.object(gamereports, "game_end_note", return_value=None), \
                mock.patch.object(launch, "release_game"), mock.patch("time.sleep"):
            cli.cmd_play(argparse.Namespace(ravager=False))
        started.assert_called_once()

    def test_play_closed_with_an_error_before_attaching_is_told(self):
        """An engine failing (exit 17) before its memory could be read: the player told why, a crash report saved."""
        import tempfile
        dosbox = mock.Mock(pid=7, returncode=17)
        dosbox.poll.return_value = 17
        said = []
        launched = []  # (the time of the launch: the engine's output is read from files written since before it)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(launch, "HERE", d), \
                mock.patch.object(cli, "_ravager_dir", return_value=None), \
                mock.patch.object(cli, "_game_dir", return_value="/sl"), \
                mock.patch.object(launch, "launch", side_effect=lambda *a, **k: (launched.append(time.time()), (dosbox, None))[1]), \
                mock.patch.object(launch, "STARTED", "recompiled"), \
                mock.patch.object(launch, "LAST_SETTINGS", {}), mock.patch.object(launch, "left_out_line", return_value=None), \
                mock.patch.object(gamereports, "game_end_note", return_value=None), \
                mock.patch.object(gamereports, "dosbox_output", return_value="") as output, \
                mock.patch.object(gamereports, "write_crash_report", return_value="/crash.txt") as report, \
                mock.patch.object(gamereports, "crash_report", return_value="report"), \
                mock.patch.object(launch, "release_game"), \
                mock.patch.dict(sys.modules, {"tkinter": None}), \
                mock.patch("builtins.print", lambda *a, **k: said.append(" ".join(map(str, a)))), mock.patch("time.sleep"):
            cli.cmd_play(argparse.Namespace(ravager=False))
            with open(os.path.join(d, "play.log")) as f:
                log = f.read()
        self.assertEqual(report.call_count, 1, log)
        self.assertEqual(len(said), 1)
        self.assertIn("closed with exit code 17.", said[0])
        self.assertIn("/crash.txt", said[0])
        self.assertLessEqual(output.call_args[0][1], launched[0])

    def test_find_text_shows_the_match_whole(self):
        """find-text's dump holds the whole match and the context after it (#710)."""
        from dsloader.guestmem import GuestMemory
        from dsloader.process import FileMemory
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ram")
            with open(path, "wb") as f:
                f.write(b"0123Daaki4567")
            guest = GuestMemory(FileMemory(path), 0, 13)
            for context, shown in ((2, "23Daaki45"), (0, "Daaki")):
                said = []
                with mock.patch.object(cli, "connect", return_value=guest), \
                        mock.patch("builtins.print", lambda *a, **k: said.append(" ".join(map(str, a)))):
                    cli.cmd_find_text(argparse.Namespace(text="Daaki", case_sensitive=False, limit=5, context=context))
                self.assertTrue(said[-1].rstrip().endswith(" " + shown), said)
            guest.proc.close()

    def test_dump_below_zero_labels_the_bytes_read(self):
        """dump -4 8 shows guest bytes 0-3 at 00000000, not at -0000004 (#711)."""
        from dsloader.guestmem import GuestMemory
        from dsloader.process import FileMemory
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ram")
            with open(path, "wb") as f:
                f.write(b"ABCD")
            guest = GuestMemory(FileMemory(path), 0, 4)
            said = []
            with mock.patch.object(cli, "connect", return_value=guest), \
                    mock.patch("builtins.print", lambda *a, **k: said.append(" ".join(map(str, a)))):
                cli.cmd_dump(argparse.Namespace(address="-4", length="8"))
                cli.cmd_dump(argparse.Namespace(address="2", length="8"))
            guest.proc.close()
        self.assertTrue(said[0].startswith("00000000  41 42 43 44"), said)
        self.assertTrue(said[1].startswith("00000002  43 44"), said)

    def test_a_wrong_game_dir_is_said_never_a_remembered_one_started(self):
        """launch/play --game-dir MISTYPED: said, not the remembered Shattered Lands copy started (#712)."""
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(cli, "_engine_args"), \
                mock.patch.object(launch, "is_game_dir", side_effect=lambda f: f == "/remembered"), \
                mock.patch.object(launch, "find_game_dir", side_effect=AssertionError("searched")), \
                mock.patch.object(launch, "game_dir_wanted", return_value="has no DSUN.EXE"):
            with self.assertRaisesRegex(cli.CliError, "missing has no DSUN.EXE"):
                cli._game_dir(argparse.Namespace(game_dir=os.path.join(d, "missing")))
        with mock.patch.object(cli, "_engine_args"), mock.patch.object(cli, "_remember"), \
                mock.patch.object(launch, "find_game_dir", return_value="/remembered") as found:
            self.assertEqual(cli._game_dir(argparse.Namespace(game_dir=None)), os.path.abspath("/remembered"))
        found.assert_called_once_with(None)

    def test_checks_uses_the_folder_given(self):
        """`checks --game-dir WRONG` says the folder is wrong, never checks a remembered one instead (#708)."""
        import tempfile
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(launch, "find_game_dir", side_effect=AssertionError("searched")):
            with self.assertRaisesRegex(cli.CliError, "No folder"):
                cli.cmd_checks(argparse.Namespace(game_dir=os.path.join(d, "missing")))
            with self.assertRaisesRegex(cli.CliError, "No GPLDATA.GFF in"):
                cli.cmd_checks(argparse.Namespace(game_dir=d))

    def test_a_second_unreadable_file_keeps_the_first(self):
        for text in ("{cut", "{also cut"):
            with open(launch.SETTINGS, "w") as f:
                f.write(text)
            self.assertEqual(launch.load_settings(), {})
        with open(launch.SETTINGS + ".bad") as f:
            self.assertEqual(f.read(), "{cut")
        with open(launch.SETTINGS + ".bad-2") as f:
            self.assertEqual(f.read(), "{also cut")

    def test_hand_edited_shapes_are_read(self):
        """A string settings_version, speakers that aren't a dict, pickpocketed that isn't a list:
        read (the odd ones dropped), never raised at every start."""
        self.write({"settings_version": "2", "speakers": "Tarkon", "speakers_learned": [1, 2],
                    "pickpocketed": 5, "steady_pace": False})
        settings = launch.load_settings()
        self.assertEqual(settings["steady_pace"], False)
        self.assertNotIn("speakers", settings)
        self.assertEqual(launch.speaker_names(), {})
        self.assertEqual(launch.learned_speakers(), {})
        self.assertEqual(launch.pickpocketed(), [])
        launch.set_speaker_name(5, "Tarkon")
        launch.add_learned_speakers({6: "Dinos"})
        self.assertEqual(launch.speaker_names(), {5: "Tarkon"})
        self.assertEqual(launch.learned_speakers(), {6: "Dinos"})
        self.write({"settings_version": "two", "combat_log": False})
        self.assertEqual(launch.load_settings()["settings_version"], launch.SETTINGS_VERSION)  # (version 1: upgraded)
        self.write({"settings_version": 2, "pickpocketed": ["a@1", 7]})
        self.assertEqual(launch.pickpocketed(), ["a@1"])


class ConnectTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(launch.release_game)  # (cmd_dicelog lets the lock go, and these call its work alone: #1820)

    def test_dicelog_closes_the_process_when_log_construction_fails(self):
        guest = mock.Mock(**{"proc.pid": 7})
        with mock.patch.object(cli, "connect", return_value=guest), \
                mock.patch("dsloader.dicelog.DiceLog", side_effect=RuntimeError("setup failed")):
            with self.assertRaisesRegex(RuntimeError, "setup failed"):
                cli._follow_once(argparse.Namespace(raw=False, all=False))
        guest.proc.close.assert_called_once()

    def test_dicelog_closes_the_process_when_the_worker_cannot_start(self):
        guest = mock.Mock(**{"proc.pid": 7})
        with mock.patch.object(cli, "connect", return_value=guest), \
                mock.patch("threading.Thread.start", side_effect=RuntimeError("cannot start worker")):
            with self.assertRaisesRegex(RuntimeError, "cannot start worker"):
                cli._follow_once(argparse.Namespace(raw=False, all=False))
        guest.proc.close.assert_called_once()

    def test_dicelog_reattaches_inside_the_same_dosbox(self):
        guest, log = mock.Mock(**{"proc.pid": 7}), mock.Mock()

        def attach():
            if log.attach.call_count == 1:
                return "Dice log attached."
            log.detach.assert_called_once()
            log.close.assert_not_called()
            guest.proc.close.assert_not_called()
            raise KeyboardInterrupt

        log.attach.side_effect = attach
        log.still_patched.return_value = False
        with mock.patch.object(cli, "connect", return_value=guest) as opened, \
                mock.patch.object(launch, "load_settings", return_value={}), \
                mock.patch("dsloader.dicelog.DiceLog", return_value=log), mock.patch("builtins.print"):
            cli._follow_once(argparse.Namespace(raw=False, all=False))
        opened.assert_called_once()
        log.answer_stats_in_background.assert_called_once()
        self.assertEqual(log.attach.call_count, 2)
        log.close.assert_called_once_with(stats_timeout=None)
        guest.proc.close.assert_called_once()

    def test_the_started_dosbox_by_its_pid(self):
        """With another DOSBox running too, the one the Loader started is attached by its pid; an
        explicit --pid still wins; with neither, two DOSBoxes ask for --pid."""
        found = [(10, "DOSBox.exe"), (20, "DOSBox.exe")]
        with mock.patch.object(cli, "find_dosbox_processes", lambda: found), \
                mock.patch.object(cli, "_located", lambda pid, host_base=None: pid):
            self.assertEqual(cli.connect(argparse.Namespace(pid=None, host_base=None), 20), 20)
            self.assertEqual(cli.connect(argparse.Namespace(pid=10, host_base=None), 20), 10)
            with self.assertRaises(cli.CliError):
                cli.connect(argparse.Namespace(pid=None, host_base=None))


if __name__ == "__main__":
    unittest.main()
