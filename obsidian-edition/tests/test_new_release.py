"""The Loader's line that a newer version is out (dsloader.newrelease): which download it is about, that no start or
closing waits for it, and that its switch, its buttons and Dark Sun Recompiled's word (DS_NEW_RELEASE) are kept to.
GitHub is never asked here. What it may answer is tested with releasecheck's other copy (darksun-recompiled's
tests/unit/test_new_release.py)."""
import os
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

try:
    import tkinter as tk
    from tkinter import ttk
except ImportError:
    raise unittest.SkipTest("needs tkinter")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsloader import __version__, dosboxx, launch, newrelease, releasecheck, viewer  # noqa: E402
from test_start_window import LoaderWindow  # noqa: E402

MOD, RECOMPILED = releasecheck.MOD, releasecheck.RECOMPILED


def no_word():
    """No DS_NEW_RELEASE and no RecompLauncher in the environment."""
    return mock.patch.dict(os.environ, {key: value for key, value in os.environ.items()
                                        if key not in (newrelease.SAID, "RECOMPLAUNCHER_DATA")}, clear=True)


class CheckTests(unittest.TestCase):
    def test_only_an_address_of_that_projects_releases_counts(self):
        tag = "https://github.com/daaki85/darksun-obsidian-edition/releases/tag/v"
        for address, version in ((tag + "3.0.2", "3.0.2"), (tag + "3.0.2-alpha", "3.0.2"), (tag + "3.0", None), (tag + "3.0.2/x", None),
                                 (tag + "3.0.2\n", None), (tag.replace("github.com", "example.com") + "3.0.2", None),
                                 (tag.replace("obsidian-edition", "recompiled") + "3.0.2", None), (None, None)):
            self.assertEqual(releasecheck.in_address(MOD, address), version, address)

    def test_version_components_are_canonical(self):
        for text in ("00.3.1", "3.01.2", "3.0.02"):
            self.assertIsNone(releasecheck.numbers(text))
            self.assertIsNone(releasecheck.in_address(MOD, releasecheck.OWNER + MOD + "/releases/tag/v" + text))

    def test_whatever_goes_wrong_is_no_answer(self):
        for error in (OSError("no internet"), ValueError("nonsense"), ImportError("no ssl"), RecursionError()):
            with mock.patch.object(releasecheck, "_open", side_effect=error):
                self.assertIsNone(releasecheck.newer(MOD, "1.0.0"))


class MineTests(unittest.TestCase):
    """Which project the player's download is, and the version they have."""
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.program = os.path.join(folder.name, "dsun.exe")
        self.tools = os.path.join(folder.name, "builder", "tools")
        os.makedirs(self.tools)
        for patch in (no_word(), mock.patch.object(launch, "RECOMPILED_NOW", None),
                      mock.patch.object(launch, "recompiled_program", lambda *_: self.program)):
            patch.start()
            self.addCleanup(patch.stop)

    def put(self, *at, text=""):
        with open(os.path.join(os.path.dirname(self.program), *at), "w", encoding="ascii") as f:
            f.write(text)

    def test_the_one_that_runs_the_games(self):
        self.put("builder", "version.txt", text="0.3.1\n")
        self.assertEqual(newrelease.mine({}), (RECOMPILED, "0.3.1"))
        self.assertEqual(newrelease.mine({dosboxx.SETTING: dosboxx.GOG}), (MOD, __version__))
        with mock.patch.object(launch, "RECOMPILED_NOW", self.program):  # (opened from its picker, whatever is chosen)
            self.assertEqual(newrelease.mine({dosboxx.SETTING: dosboxx.GOG}), (RECOMPILED, "0.3.1"))

    def test_the_whole_version_file_must_match(self):
        for text in (" 0.3.1", "0.3.1\n\n", "0.3.1-extra", "0.3.1" + " " * 40 + "x"):
            self.put("builder", "version.txt", text=text)
            self.assertIsNone(newrelease.mine({}), text)

    def test_a_program_without_its_version(self):
        self.assertIsNone(newrelease.mine({}))  # (a developer's)
        self.put("builder", "tools", "build_game.py")
        self.assertEqual(newrelease.mine({}), (RECOMPILED, "0.3.0"))  # (a release from before 0.3.1)

    def test_nothing_to_ask(self):
        self.assertIsNone(newrelease.mine({newrelease.SETTING: False}))
        for name in (newrelease.SAID, "RECOMPLAUNCHER_DATA"):
            with mock.patch.dict(os.environ, {name: "0"}):
                self.assertIsNone(newrelease.mine({}))


class NoticeTests(LoaderWindow):
    def setUp(self):
        super().setUp()
        patch = no_word()
        patch.start()
        self.addCleanup(patch.stop)

    def asked(self, newer, **kwargs):
        """A window that has asked, NEWER in releasecheck.newer's place."""
        v = self.window(**kwargs)
        with mock.patch.object(newrelease.releasecheck, "newer", newer):
            v.new_release.ask(launch.load_settings())
            for thread in threading.enumerate():
                if thread.name == "new release" and newer.__name__ != "slow":
                    thread.join(5)
        return v

    def shown(self, v, seconds=1.0):
        end = time.monotonic() + seconds
        while v.new_release.bar is None and time.monotonic() < end:
            self.root.update()
            time.sleep(0.01)
        return v.new_release.bar

    def buttons(self, bar):
        return {b.cget("text"): b for b in bar.winfo_children() if isinstance(b, ttk.Button)}

    def test_the_line_and_its_page(self):
        def newer(project, mine):
            self.assertEqual((project, mine), (MOD, __version__))
            return "9.0.0"
        v = self.asked(newer)
        bar = self.shown(v)
        said = [w.cget("text") for w in bar.winfo_children() if isinstance(w, ttk.Label)]
        self.assertEqual(said, [f"A new version is out: Obsidian Edition 9.0.0. You have {__version__}."])
        with mock.patch.object(newrelease.webbrowser, "open", return_value=True) as opened:
            self.buttons(bar)["Open its page"].invoke()
        opened.assert_called_once_with("https://github.com/daaki85/darksun-obsidian-edition/releases/latest")
        with mock.patch.object(newrelease.webbrowser, "open", return_value=False):
            self.buttons(bar)["Open its page"].invoke()
        self.assertIn("releases/latest", v.status.get())

    def test_stop_telling_me_is_the_options_tab_s_switch(self):
        v = self.asked(lambda *_: "9.0.0")
        self.buttons(self.shown(v))["Stop telling me"].invoke()
        self.assertIsNone(v.new_release.bar)
        self.assertFalse(v.tell_new_release.get())
        self.assertIs(launch.load_settings()[newrelease.SETTING], False)
        self.assertIsNone(newrelease.mine(launch.load_settings()))
        v.tell_new_release.set(True)
        v._new_release_switched()
        self.assertIsNotNone(v.new_release.bar)
        self.assertIs(launch.load_settings()[newrelease.SETTING], True)

    def test_turning_off_before_the_answer(self):
        go = threading.Event()
        self.addCleanup(go.set)

        def slow(*_):
            go.wait(30)
            return "9.0.0"

        v = self.asked(slow)
        v.tell_new_release.set(False)
        v._new_release_switched()
        go.set()
        for thread in threading.enumerate():
            if thread.name == "new release":
                thread.join(5)
        self.assertEqual(v.new_release._answer, ["9.0.0"])
        v.new_release._look(1)
        self.assertIsNone(v.new_release.bar)
        v.tell_new_release.set(True)
        v._new_release_switched()
        bar = v.new_release.bar
        self.assertIsNotNone(bar)
        v.new_release._look(1)
        self.assertIs(v.new_release.bar, bar)

    def test_no_newer_one_is_no_line(self):
        self.assertIsNone(self.shown(self.asked(lambda *_: None)))

    def test_the_window_closes_while_the_answer_is_awaited(self):
        go = threading.Event()
        self.addCleanup(go.set)

        def slow(*_):
            go.wait(30)
            return "9.0.0"
        started = time.monotonic()
        v = self.asked(slow)
        self.assertIsNone(self.shown(v, 0.7))
        v.close()
        self.assertLess(time.monotonic() - started, 10)
        go.set()

    def test_the_question_starts_no_window_later(self):
        """run() asks once its window is made, and the start of a game is timed as before."""
        with mock.patch.object(viewer.tk, "Tk", return_value=mock.Mock()) as made, mock.patch.object(viewer, "Viewer") as window, \
                mock.patch.object(viewer.os, "name", "posix"):
            viewer.run(None, None, game_dir="sl")
        window.return_value.new_release.ask.assert_called_once()
        self.assertEqual(made.return_value.after.call_args.args[0], 300)


if __name__ == "__main__":
    unittest.main()
