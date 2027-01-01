"""The Loader's window as a game starts from it: what it says while the game's files are made, when a start
fails and when the game has closed, and its size on a small screen."""

import os
import shutil
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import tkinter as tk
except ImportError:
    raise unittest.SkipTest("needs tkinter")

from dsloader import __main__ as cli, bothgames, dicelog, gamereports, launch, ravager, ravlog, unblock, viewer
from dsloader.layout import Layout

LAYOUT = Path(__file__).resolve().parents[1] / "layouts" / "shattered_lands.json"


class Game:
    """A DOSBox started from the window, running until its returncode is set."""
    pid, args, returncode = 4242, ["dosbox"], None

    def poll(self):
        return self.returncode


class LoaderWindow(unittest.TestCase):
    """A Loader window with settings of its own and no game, for WindowTests and test_new_release.py."""
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.root.withdraw()
        self.addCleanup(self.closed)
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        for patch in (mock.patch.object(launch, "SETTINGS", os.path.join(d, "settings.json")),
                      mock.patch.object(launch, "GAME_LOCK", os.path.join(d, "game.lock")),
                      mock.patch.object(launch, "find_game_dir", lambda *_: None),
                      mock.patch.object(launch, "found_recompiled_program", lambda *_: None),
                      mock.patch.object(bothgames, "go_on", lambda *_: True),
                      mock.patch.object(viewer.messagebox, "showerror"),
                      mock.patch.object(viewer.messagebox, "showwarning")):
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(launch.release_game)
        self.looked = []

    def closed(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass  # (the test closed it)

    def window(self, **kwargs):
        def no_game(*_):
            self.looked.append(1)
            raise OSError("no game in a test")
        v = viewer.Viewer(self.root, Layout.load(LAYOUT), no_game, no_game, **kwargs)
        self.root.update_idletasks()
        return v


class WindowTests(LoaderWindow):
    def test_says_it_is_getting_ready_before_the_files_are_made(self):
        v, said = self.window(), []
        with mock.patch.object(launch, "launch", lambda *_, **__: said.append(v.status.get()) or (Game(), None)):
            v._start("sl", "Play Shattered Lands")
        self.assertEqual(said, [viewer.PREPARING])
        self.assertNotEqual(v.status.get(), viewer.PREPARING)

    def test_a_start_that_fails_is_told(self):
        """Refused by the Loader: a box, and the status no longer says the files are being made. A fault nobody
        foresaw: a box too, not a button that does nothing."""
        for error in (launch.LaunchError("no room"), KeyError("RGN02.GFF")):
            with self.subTest(error=error):
                v = self.window()
                v.start_button.configure(command=lambda: v._start("sl", "Play Shattered Lands"))
                viewer.messagebox.showerror.reset_mock()
                with mock.patch.object(launch, "launch", side_effect=error), redirect_stderr(StringIO()):
                    v.start_button.invoke()
                self.assertIn(str(error), viewer.messagebox.showerror.call_args[0][1])
                self.assertIn("wasn't started", v.status.get())
                self.assertFalse(v.start_button.instate(["disabled"]))

    def test_closed_as_it_starts(self):
        """The window closed while it was being drawn, before the files are made: nothing is started."""
        v, made = self.window(), []
        with mock.patch.object(self.root, "update", side_effect=tk.TclError("application has been destroyed")), \
                mock.patch.object(launch, "launch", lambda *_, **__: made.append(1)):
            v._begin("sl", "Play Shattered Lands")
        self.assertEqual(made, [])

    def closing_under(self, box, start):
        """START as a timed call of the window's, which is closed while the message BOX of it is up; what went to the
        error output, and whether BOX came up. The game's lock is held first, as cmd_launch does."""
        launch.hold_game("the Loader's window")
        v, shown = self.window(opening=True), []
        said = StringIO()

        def closed_under(*_, **__):
            shown.append(1)
            v.close()
        with mock.patch.object(viewer.messagebox, box, side_effect=closed_under), redirect_stderr(said):
            self.root.after(0, start, v)
            for _ in range(5):
                if v._window_up():
                    self.root.update()
        self.assertFalse(launch.holds_game())
        self.assertEqual(self.root.tk.splitlist(self.root.tk.call("after", "info")), ())  # (no timed call left to fail)
        return said.getvalue(), bool(shown)

    def test_closed_under_a_box_of_its_start(self):
        """The window closed while its start's error or warning is up ("invalid command name", then "can't invoke
        tk_messageBox" in loader.log, on Windows 2026-12-26): nothing is left to say."""
        with mock.patch.object(launch, "launch", side_effect=launch.LaunchError("no room")):
            self.assertEqual(self.closing_under("showerror", lambda v: v._start_first("sl")), ("", True))

    def test_closed_under_a_warning_of_its_start(self):
        with mock.patch.object(launch, "launch", return_value=(Game(), None)), \
                mock.patch.object(launch, "left_out_line", return_value="One map couldn't be made."):
            self.assertEqual(self.closing_under("showwarning", lambda v: v._start_first("sl")), ("", True))

    def test_closed_while_the_files_are_made(self):
        """The close button pressed as the window stands still: seen before the game's program runs, which it doesn't."""
        ran = []

        def making(game_dir, what, _build_only, go_on):
            self.root.after(0, v.close)  # (the press, waiting for its turn)
            if not go_on():
                raise launch.Cancelled()
            ran.append(game_dir)
            return Game(), None
        launch.hold_game("the Loader's window")
        v, said = self.window(opening=True), StringIO()
        with mock.patch.object(launch, "launch", making), redirect_stderr(said):
            v._start_first("sl")
        self.assertEqual((ran, said.getvalue(), v._window_up(), launch.holds_game()), ([], "", False, False))
        viewer.messagebox.showerror.assert_not_called()

    def test_a_game_not_up_yet_is_not_a_fault(self):
        """Its program runs and waits for the build question's answer: what to press, not a missing signature."""
        v = self.window()
        v.dosbox, v._started = Game(), 0.0
        v.connect_pid = mock.Mock(side_effect=viewer.GuestMemoryError("no BIOS signature found"))
        with mock.patch.object(launch, "STARTED", "/x/dsun"), mock.patch.object(gamereports, "recompiled_build_line", lambda *_: None):
            v.reconnect(quiet=True)
        self.assertIn("press Build it", v.status.get())
        with mock.patch.object(launch, "STARTED", None):  # (DOSBox, and a minute long gone: the fault itself)
            v.reconnect()
        self.assertIn("no BIOS signature", v.status.get())
        v._started = viewer.time.time()
        with mock.patch.object(launch, "STARTED", None):
            v.reconnect()
        self.assertEqual(v.status.get(), viewer.STARTING)

    def test_a_closed_game_is_not_starting(self):
        """The build's "has built it; the game is starting" stands a minute: not once that game has closed (seen on
        Windows, 2026-12-26)."""
        v = self.window()
        v.status.set(viewer.CLOSED)
        with mock.patch.object(launch, "STARTED", "/x/dsun"), \
                mock.patch.object(gamereports, "recompiled_build_line", lambda *_: "built; the game is starting."):
            v.reconnect(quiet=True)
        self.assertEqual(v.status.get(), viewer.CLOSED)

    def test_a_closed_game_is_logged_though_its_memory_is_gone(self):
        """The party's names, looked up for the log's line, can't be read any more: the line and the crash report came
        to nothing with them (seen on Linux and Windows, 2026-12-26)."""
        v = self.window()

        def gone(*_):
            raise viewer.ProcessError("process 4242 has ended")
        v.dosbox, v._game_dir = Game(), "sl"
        v.guest = types.SimpleNamespace(refused=[], read=gone, proc=types.SimpleNamespace(pid=Game.pid, close=lambda: None))
        v.ds = 0x1000
        v.dosbox.returncode = 3
        with mock.patch.object(gamereports, "game_end_note", return_value=None), \
                mock.patch.object(v, "_log_names", lambda: gone() if v.guest else []), \
                mock.patch.object(v, "_crash_report") as report:
            v._dosbox_closed()
        report.assert_called_once()
        self.assertIn(gamereports.closed_line(3), v._raw_dice)
        self.assertEqual(v.status.get(), viewer.CLOSED)

    def test_a_closed_game_is_said_plainly(self):
        v = self.window()
        v.dosbox, v._game_dir = Game(), "sl"
        v.guest = types.SimpleNamespace(refused=[], proc=types.SimpleNamespace(pid=Game.pid, close=lambda: None))
        v.dosbox.returncode = 0
        with mock.patch.object(gamereports, "game_end_note", return_value=None):
            v._dosbox_closed()
        self.assertIsNone(v.guest)
        self.assertEqual(v.status.get(), viewer.CLOSED)
        v.reconnect(quiet=True)  # (and no "Not connected" over it at the next look)
        self.assertEqual(v.status.get(), viewer.CLOSED)

    def test_the_window_opens_before_the_game_it_was_opened_for(self):
        """Dark Sun Recompiled's picker runs `launch` and closes: the window is up while the files are made, looks
        for no other DOSBox meanwhile, and a start that fails is told in it and lets the game's lock go."""
        launch.hold_game("the Loader's window")  # (cmd_launch)
        v = self.window(opening=True)
        self.assertEqual((v.status.get(), self.looked), (viewer.PREPARING, []))
        self.assertTrue(v.start_button.instate(["disabled"]))
        with mock.patch.object(launch, "launch", side_effect=launch.LaunchError("no room")):
            v._start_first("sl")
        viewer.messagebox.showerror.assert_called_once()
        self.assertFalse(launch.holds_game())
        self.assertFalse(v.start_button.instate(["disabled"]))

    def test_the_title_names_the_game_being_started(self):
        """Wake of the Ravager was built under Shattered Lands' name (issue #1799): the title has no game until one is
        started, then that one from before its files are made until it has closed or wasn't started."""
        own = f"{viewer.theme.NAME} {viewer.__version__}"
        for sequel, name in ((True, "Wake of the Ravager"), (False, "Shattered Lands")):
            with self.subTest(name=name), mock.patch.object(ravager, "is_wotr_dir", return_value=sequel):
                named, titles = f"{own} - Dark Sun: {name}", []
                v = self.window(opening=True)
                self.assertEqual(self.root.title(), own)
                with mock.patch.object(launch, "launch", side_effect=lambda *_, **__: titles.append(self.root.title()) or (Game(), None)):
                    v._start_first("game")
                v._start_state()
                self.assertEqual(titles + [self.root.title()], [named, named])
                v.dosbox.returncode = 0
                with mock.patch.object(gamereports, "game_end_note", return_value=None):
                    v._dosbox_closed()
                self.assertEqual(self.root.title(), own)
                with mock.patch.object(launch, "launch", side_effect=launch.LaunchError("no room")):
                    v._begin("game", "Play")
                self.assertEqual(self.root.title(), own)
                for call in self.root.tk.splitlist(self.root.tk.call("after", "info")):
                    self.root.after_cancel(call)  # (this window's own: they would name the next one's game)

    def test_the_title_names_the_game_followed(self):
        """A game this window didn't start: named once its dice log is attached, not before."""
        own = f"{viewer.theme.NAME} {viewer.__version__}"
        for kind, name in ((ravlog.RavDiceLog, "Wake of the Ravager"), (dicelog.DiceLog, "Shattered Lands")):
            with self.subTest(name=name), mock.patch.object(viewer.folderlock, "follow"):
                v = self.window()
                v.guest, v.dice, v.next_try = mock.Mock(), mock.Mock(spec=kind, attached=False), 0.0
                v.dice.attach.return_value = "Waiting for the game..."
                v._dice_step()
                self.assertEqual(self.root.title(), own)
                v.dice.attach.side_effect = lambda: setattr(v.dice, "attached", True) or "Attached."
                v.next_try = 0.0
                v._dice_step()
                self.assertEqual(self.root.title(), f"{own} - Dark Sun: {name}")
                v.guest = v.dice = None
                v._start_state()
                self.assertEqual(self.root.title(), own)

    def test_a_fault_after_the_start_is_not_a_failed_start(self):
        """The title's lettering can't be read, or anything else goes wrong, with the game up: it is said to run, its
        lines are in the log, and its lock stays (issue #1699)."""
        for error in (OSError("could not read font"), KeyError("font")):
            with self.subTest(error=error):
                launch.hold_game("the Loader's window")
                v = self.window(opening=True)
                viewer.messagebox.showerror.reset_mock()
                with mock.patch.object(launch, "launch", return_value=(Game(), None)), \
                        mock.patch.object(v.banner, "use_game_font", side_effect=error):
                    self.root.after(0, v._start_first, "sl")
                    self.root.update()
                self.assertEqual(v.status.get(), gamereports.started_line("sl"))
                self.assertIn(gamereports.started_line("sl"), v._raw_dice)
                self.assertTrue(launch.holds_game())
                self.assertTrue(v.start_button.instate(["disabled"]))
                self.assertEqual(viewer.messagebox.showerror.called, isinstance(error, KeyError))  # (_failed's box)

    def test_launch_hands_the_start_to_the_window(self):
        with mock.patch.object(cli, "_game_dir", return_value="sl"), mock.patch.object(unblock, "unblock"), \
                mock.patch.object(viewer, "run") as run, mock.patch.object(launch, "launch") as engine:
            self.assertEqual(cli.main(["launch"]), 0)
        engine.assert_not_called()
        self.assertEqual(run.call_args.kwargs["game_dir"], "sl")
        self.assertTrue(launch.holds_game())

    def test_recompiled_line_follows_the_engine_chosen(self):
        with mock.patch.object(launch, "recompiled_program", return_value="dsun"):
            v = self.window()
            self.assertIn("The next start is on Dark Sun Recompiled", v.recompiled_status.get())
            v.engine.set(viewer.dosboxx.GOG)
            v._engine_chosen()
            self.assertIn("the games start in DOSBox", v.recompiled_status.get())
            v.engine.set(viewer.RECOMPILED_ENGINE)
            v._engine_chosen()
            self.assertIn("The next start is on Dark Sun Recompiled", v.recompiled_status.get())

    def test_until_a_game_runs(self):
        """Over the empty cards while no game runs; gone with one, and not back over a party's last look."""
        v = self.window()
        panel = v.start_panel
        self.assertTrue(panel.shown)
        v.guest = types.SimpleNamespace(proc=mock.Mock())
        v._light()
        self.assertFalse(panel.shown)
        v._drop_guest()
        self.assertTrue(panel.shown)  # (closed at the menu, no party seen: what to press again)
        v._party_seen = True
        v._light()
        self.assertFalse(panel.shown)

    def test_no_quick_save_keys_with_quick_saves_off(self):
        """F5 and F9 are left out while quick saves are off (the Keys page does the same), and come back with them."""
        from dsloader import startpanel
        self.assertIn("F5", startpanel.KEYS[startpanel.QUICK_KEYS])
        settings = launch.load_settings()
        self.addCleanup(launch.save_settings, dict(settings))
        v = self.window()
        row = v.start_panel.keys[startpanel.QUICK_KEYS]
        for on in (False, True):
            launch.save_settings({**settings, "quick_save": on})
            v.start_panel.refresh(viewer.RECOMPILED_ENGINE)
            self.assertEqual(bool(row.winfo_manager()), on)

    def test_what_is_found_and_what_runs_it(self):
        from dsloader import startpanel
        with mock.patch.object(launch, "sl_files_dir", lambda: "/games/ds1"), \
                mock.patch.object(bothgames, "find", lambda *_: None):
            v = self.window()
            words = [label.cget("text") for label in v.start_panel.ready]
            self.assertEqual(words[0], "Shattered Lands: found in /games/ds1")
            self.assertIn("Wake of the Ravager: not found. The mod needs both games", words[1])
            self.assertIn("DOSBox 0.74", words[2])
            self.assertEqual(v.start_panel.first[1].cget("text"), startpanel.SLOW_FIRST)
            v.start_panel.refresh(viewer.RECOMPILED_ENGINE)
        self.assertIn("Dark Sun Recompiled", v.start_panel.ready[2].cget("text"))
        self.assertEqual(v.start_panel.first[1].cget("text"), startpanel.BUILDS_FIRST)


class FaultTests(unittest.TestCase):
    def test_an_unforeseen_fault_is_told_once(self):
        """Tk only printed it: the button seemed to do nothing."""
        v = viewer.Viewer.__new__(viewer.Viewer)
        v.root, v._told_faults = mock.Mock(), set()
        with mock.patch.object(viewer.messagebox, "showerror") as box, mock.patch("traceback.print_exception"):
            for _ in range(2):
                try:
                    {}["gone"]
                except KeyError as e:
                    v._failed(KeyError, e, e.__traceback__)
        self.assertEqual(box.call_count, 1)
        self.assertIn("KeyError: 'gone'; test_start_window.py:", box.call_args[0][1])


class SizeTests(unittest.TestCase):
    def test_fits_the_screen(self):
        for screen, wanted in (((1920, 1080), "1320x780"), ((1280, 720), "1280x632+0+0"),
                               ((1280, 800), "1280x712+0+0"), ((1366, 768), "1320x680+0+0")):
            self.assertEqual(viewer.first_size(*screen), wanted, screen)


class LeftOutTests(unittest.TestCase):
    def test_many_maps_left_out_in_one_line(self):
        why = "Truncated GFF table of contents: unpack_from requires (a buffer)"
        parts = ["the new spells' icons and texts (RESOURCE.GFF: gone)"] + [f"the area in map-{n}.json ({why})" for n in range(19)]
        with mock.patch.object(launch, "LEFT_OUT", parts):
            line = launch.left_out_line()
        self.assertIn("the new spells' icons and texts (RESOURCE.GFF: gone)", line)
        self.assertIn(f"19 of the new maps (map-0: {why}; also map-1, map-2,", line)
        self.assertEqual(line.count(why), 1)
        with mock.patch.object(launch, "LEFT_OUT", parts[:3]):
            self.assertIn("the area in map-1.json", launch.left_out_line())


if __name__ == "__main__":
    unittest.main()
