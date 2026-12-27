"""The Loader's window with settings.json held elsewhere as it opens (the Options tab shows the
defaults and says so, and a switch then changed is saved alone, never the defaults over the
player's other choices), and attaching to the DOSBox it started by that one's pid. Needs tkinter
and a display (else skipped: run under xvfb-run for it)."""

import builtins
import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, following, gamereports, launch  # noqa: E402

try:
    import tkinter as tk
    from dsloader import viewer
    from dsloader.layout import Layout
except ImportError:  # no tkinter in this Python
    viewer = None

LAYOUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layouts", "shattered_lands.json")


class Running:
    """A stand-in for the DOSBox process the window started."""
    pid = 4242

    def poll(self):
        return None


@unittest.skipIf(viewer is None, "needs tkinter")
class ViewerSettingsTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        for name, value in (("SETTINGS", os.path.join(d, "settings.json")), ("GAME_LOCK", os.path.join(d, "game.lock")),
                            ("find_game_dir", lambda *a: None)):
            patcher = mock.patch.object(launch, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.addCleanup(launch.release_game)
        # (a dice log the window attaches sets the rules in force for the whole process, DiceLog.set_rules: put
        # back, or a test after this one in the same process counts with the window's rules, as test_dicelog's
        # test_level_up_hit_points did, its line waiting for the best-of-two rule's second roll, 2026-12-14)
        for name in ("RULES_IN_FORCE", "BELT_IN_FORCE"):
            self.addCleanup(setattr, game, name, getattr(game, name))

    def test_the_tabs_names_show_whole(self):
        """Three tabs for players (All fields and Memory tools hidden until the developer switch shows them),
        each with its Alt letter, and the divider placed so the right-hand pane is at least as wide as
        their names need (a narrower notebook cuts every name short: "Dice lo", "Journa"), at the window's
        default size and at its smallest."""
        from tkinter import font as tkfont
        v = self.window()
        shown = [t for t in v.tabs.tabs() if v.tabs.tab(t, "state") != "hidden"]
        names = [v.tabs.tab(t, "text") for t in shown]
        self.assertEqual(names, ["Dice log", "Journal", "Options"])
        letters = [name[int(v.tabs.tab(t, "underline"))].lower() for name, t in zip(names, shown)]
        self.assertEqual(letters, ["l", "j", "o"])  # (Alt+L, Alt+J, Alt+O)
        party = [v.party_tabs.tab(t, "text") for t in v.party_tabs.tabs() if v.party_tabs.tab(t, "state") != "hidden"]
        self.assertEqual(party, ["Characters"])
        need = viewer.tabs_width(v.tabs)
        font = tkfont.Font(root=self.root, font=viewer.ttk.Style(self.root).lookup("TNotebook.Tab", "font"))
        self.assertGreaterEqual(need, sum(font.measure(n) + 2 * viewer.theme.TAB_PADDING[0] for n in names))
        for width in (1320, 1080):
            placed = []
            with mock.patch.object(v.panes, "winfo_width", lambda: width), \
                    mock.patch.object(v.panes, "sashpos", lambda i, at: placed.append(at) or at):
                v._fit_party()
            self.assertEqual(len(placed), 1)
            self.assertGreaterEqual(width - placed[0], need, width)

    def test_the_developer_switch_shows_the_memory_tabs(self):
        """Options' For developers switch shows All fields and Memory tools at once, with their Alt letters, and
        is remembered; the divider then keeps room for the Memory tools' buttons."""
        v = self.window()
        v.developer_tabs.set(True)
        v._developer_switched()
        self.assertIs(self.saved()["developer_tabs"], True)
        shown = [t for t in v.tabs.tabs() if v.tabs.tab(t, "state") != "hidden"]
        names = [v.tabs.tab(t, "text") for t in shown]
        self.assertEqual(names, ["Dice log", "Journal", "Memory tools", "Options"])
        self.assertEqual([n[int(v.tabs.tab(t, "underline"))].lower() for n, t in zip(names, shown)], ["l", "j", "m", "o"])
        self.assertEqual([v.party_tabs.tab(t, "text") for t in v.party_tabs.tabs()
                          if v.party_tabs.tab(t, "state") != "hidden"], ["Characters", "All fields"])
        for width in (1320, 1080):
            placed = []
            with mock.patch.object(v.panes, "winfo_width", lambda: width), \
                    mock.patch.object(v.panes, "sashpos", lambda i, at: placed.append(at) or at):
                v._fit_party()
            self.assertGreaterEqual(width - placed[0], v.tools_tab.winfo_reqwidth(), width)
        again = self.window()  # (a window opened later shows them too)
        self.assertNotEqual(again.tabs.tab(again.tools_tab, "state"), "hidden")
        v.tabs.select(v.tools_tab)
        v.developer_tabs.set(False)
        v._developer_switched()
        self.assertEqual(v.tabs.tab(v.tools_tab, "state"), "hidden")
        self.assertNotEqual(v.tabs.select(), str(v.tools_tab))
        self.assertIs(self.saved()["developer_tabs"], False)

    def developer_window(self):
        launch.save_settings({"developer_tabs": True})
        return self.window()

    def test_memory_tools_survive_resize(self):
        v = self.developer_window()
        v.tabs.select(v.tools_tab)
        self.root.deiconify()
        self.root.update()
        self.root.geometry("1080x640")
        self.root.update()
        self.assertGreaterEqual(v.tabs.winfo_width(), v.tools_tab.winfo_reqwidth())
        self.assertGreater(v.hex.winfo_height(), 20)

    def test_wide_memory_tools_at_minimum_width(self):
        v = self.developer_window()
        with mock.patch.object(v.panes, "winfo_width", return_value=1080), \
                mock.patch.object(v.tools_tab, "winfo_reqwidth", return_value=753), \
                mock.patch.object(v.panes, "sashpos", return_value=300) as sash:
            v._fit_party()
        self.assertGreaterEqual(1080 - sash.call_args[0][1], 753)

    def window(self, **kwargs):
        def no_game():
            raise OSError("no game in a test")
        v = viewer.Viewer(self.root, Layout.load(LAYOUT), kwargs.pop("connect", no_game), **kwargs)
        self.root.update_idletasks()
        return v

    def saved(self):
        with open(launch.SETTINGS) as f:
            return json.load(f)

    def test_an_unreadable_file_is_never_saved_over_with_the_defaults(self):
        launch.save_settings({"steady_pace": False, "monster_info": False, "helm_ac": False, "game_dir": "C:\\GOG"})
        real_open = builtins.open

        def locked(path, *args, **kwargs):
            if path == launch.SETTINGS:
                raise PermissionError(13, "in use", path)
            return real_open(path, *args, **kwargs)
        with mock.patch("builtins.open", locked), mock.patch("time.sleep"):
            v = self.window()
        self.assertTrue(v._options_unread)
        self.assertTrue(v.steady_pace.get())  # (the defaults shown...)
        self.assertIn("shows the defaults", v.status.get())
        v.rule_vars["best_hit_die"].set(False)  # (...and one switch changed once the file can be read)
        v._options_changed()
        settings = self.saved()
        self.assertIs(settings["best_hit_die"], False)
        self.assertEqual((settings["steady_pace"], settings["monster_info"], settings["helm_ac"], settings["game_dir"]),
                         (False, False, False, "C:\\GOG"))  # (the player's other choices kept)

    def test_only_the_switch_changed_is_saved(self):
        """Another writer's change to another switch since the tab was read stays."""
        v = self.window()
        launch.update_settings({"steady_pace": False})
        v.monster_info.set(False)
        v._options_changed()
        settings = self.saved()
        self.assertEqual((settings["steady_pace"], settings["monster_info"]), (False, False))

    def test_light_tracks_the_attachment_and_build_independently_of_the_status_text(self):
        from dsloader import palette
        v = self.window()
        light = v.connection_light

        def colour():
            return light.itemcget(light.lens, "fill")

        self.assertEqual(colour(), palette.DEEP)
        v.dosbox = mock.Mock(poll=lambda: None)  # (its program runs, building)
        progress = "43% | step 7 of 8: compiling | 8 of 65 files done, 4 compiling | 1:30 so far"
        with mock.patch.object(gamereports, "recompiled_build_line", return_value=progress):
            v.reconnect()
        self.assertEqual(v.status.get(), progress)
        self.assertEqual(colour(), palette.AMBER)
        v.connect = lambda: mock.Mock(proc=mock.Mock(pid=123, by_file=False))
        v.reconnect()
        self.assertEqual(v.status.get(), "Connected to the game (process 123)")
        self.assertEqual(colour(), palette.GREEN)
        v.status.set("Save copied to Named saves")
        self.assertEqual(colour(), palette.GREEN)
        v._drop_guest()
        self.assertEqual(colour(), palette.DEEP)

    def test_the_started_dosbox_attached_by_its_pid(self):
        asked = []

        def by_pid(pid):
            asked.append(pid)
            raise OSError("not yet")

        def by_name():
            asked.append("by name")
            raise OSError("several DOSBox processes")
        v = self.window(connect=by_name, connect_pid=by_pid, dosbox=Running())
        self.assertEqual(asked, [4242])
        v.dosbox = None
        v.reconnect()
        self.assertEqual(asked, [4242, "by name"])

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux's /proc/<pid>/mem")
    def test_a_reconnected_game_seen_gone(self):
        """Attached by Reconnect to a DOSBox it didn't start, the window sees that DOSBox end (its
        memory's reads raise, not come back empty): "Disconnected", not "Connected to the game"
        on, and no party table error from the empty reads (game.far_pointer's unpack)."""
        import subprocess
        from dsloader.guestmem import GuestMemory
        from dsloader.process import ProcessError, ProcessMemory
        child = subprocess.Popen(["sleep", "60"])
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        try:
            proc = ProcessMemory(child.pid)
        except ProcessError as e:
            self.skipTest(f"can't open another process's memory here: {e}")
        # (its biggest region, the stack: the first one is 8 KB while the child still starts and 4 KB once it
        # has, less than the party table's pointers' place, so a slow test read nothing at all from the
        # process and saw an empty read, not its end: this test failed about one run in three on a busy machine)
        region = max(proc.regions(), key=lambda r: r.size)
        proc.close()
        v = self.window(connect=lambda: GuestMemory(ProcessMemory(child.pid), region.start, region.size))
        v.reconnect()
        self.assertTrue(v.status.get().startswith("Connected to the game"))
        v.ds = 0  # (as if its data segment had been found: the party table reads through it)
        errors = []
        v._loop_error = lambda what, err: errors.append((what, err))
        child.kill()
        child.wait()
        v.next_try = float("inf")  # (no new try at attaching within the test)
        v._tick()
        self.assertEqual(errors, [])
        self.assertIsNone(v.guest)
        self.assertIn("has ended", v.status.get())
        self.assertTrue(v.status.get().startswith("Disconnected"))
        v.reconnect(quiet=True)  # (the window's own try again, the game still gone: the reason kept)
        self.assertIsNone(v.guest)
        self.assertIn("has ended", v.status.get())

    def test_the_lock_let_go_when_the_game_closes(self):
        v = self.window()
        launch.hold_game("the Loader's window")
        v.dosbox = Running()
        v._release_game()  # (still running: kept)
        self.assertTrue(launch.holds_game())
        v.dosbox = None
        v._release_game()
        self.assertFalse(launch.holds_game())

    def attach_once(self, v, held=False):
        """One try at following the game, with a stand-in dice log whose attach fails (a plain
        game); settings.json HELD elsewhere as it is read. The stand-in."""
        made = []

        def Log(guest):
            log = mock.MagicMock()
            log.attached = False
            log.attach.side_effect = following.DiceLogError("not the patched game")
            made.append(log)
            return log
        real_open = builtins.open

        def locked(path, *args, **kwargs):
            if held and path == launch.SETTINGS:
                raise PermissionError(13, "in use", path)
            return real_open(path, *args, **kwargs)
        v.guest, v.next_try = SimpleNamespace(proc=SimpleNamespace(pid=os.getpid())), 0.0
        from dsloader import ravlog  # (the window makes its log through ravlog.make: either game's)
        with mock.patch.object(ravlog, "make", Log), mock.patch("builtins.open", locked), mock.patch("time.sleep"):
            v._dice_step()
        return made[0]

    def test_attach_reads_the_pockets_strictly_and_lets_the_lock_go(self):
        """settings.json held as the window first follows the game: the dice log is told its list
        of pockets isn't the saved one (nothing saved over it); an attach that fails lets the
        game's lock go (`play` not refused meanwhile), taken again at the next try."""
        launch.save_settings({"pickpocketed": ["Dag|41|7|Trader@500"]})
        v = self.window()
        log = self.attach_once(v, held=True)
        args, kwargs = log.use_settings.call_args
        self.assertEqual((args[0], kwargs.get("picked_known")), ({}, False))
        log.attach.assert_called_once()
        self.assertFalse(launch.holds_game())
        self.assertIn("not the patched game", v.dice_status.get())

    def test_a_game_no_lock_guards_is_told_once(self):
        from dsloader import folderlock
        v = self.window()
        said = []
        v._append_dice = said.extend
        with mock.patch.object(folderlock, "follow", return_value="no lock"):
            for _ in range(3):
                v.dice = None
                self.attach_once(v)
        self.assertEqual(said, ["no lock"])

    def test_attach_with_the_settings_read(self):
        launch.save_settings({"pickpocketed": ["Dag|41|7|Trader@500"]})
        v = self.window()
        log = self.attach_once(v)
        args, kwargs = log.use_settings.call_args
        self.assertEqual(args[0]["pickpocketed"], ["Dag|41|7|Trader@500"])
        self.assertIs(kwargs.get("picked_known"), True)
        log.load_picked.assert_not_called()  # (not read a second time, non-strictly)


if __name__ == "__main__":
    unittest.main()
