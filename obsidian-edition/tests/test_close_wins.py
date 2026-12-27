"""The Loader's window closed at any step between the Play button and the game's program: no program runs, whatever
the engine, the game or the step, and both locks are free again (issues #1737 and #1738). launch.launch itself is run,
its files' making and the program's start stood in for."""

import contextlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import tkinter as tk
except ImportError:
    raise unittest.SkipTest("needs tkinter")

from dsloader import areatest, bothgames, dosboxx, folderlock, gamereports, launch, oldrecompiled, pagescreen, ravager, viewer
from dsloader.layout import Layout

LAYOUT = Path(__file__).resolve().parents[1] / "layouts" / "shattered_lands.json"
RECOMPILED = "recompiled"
# each engine's steps from the files' making to the program: the module and the function a close is asked in
STEPS = {
    RECOMPILED: ((gamereports, "clear_end_files"), (launch, "recompiled_env"), (bothgames, "environment"),
                 (launch, "recompiled_command"), (pagescreen, "environment")),
    dosboxx.DOSBOX_X: ((gamereports, "clear_end_files"), (dosboxx, "remove_memory_file"), (launch, "_write_conf_file"),
                       (dosboxx, "arguments")),
    dosboxx.GOG: ((gamereports, "clear_end_files"), (launch, "_write_conf_file")),
}
MAKING = {"sl": (launch, "prepare_patched_game"), "wotr": (launch, "_prepare_wotr")}


class Program:
    """The game's program, running until its returncode is set."""
    ended = subprocess.Popen([sys.executable, "-c", ""])
    ended.wait()
    pid, returncode = ended.pid, None  # (none that runs: the folder's lock would keep the next start off it)

    def __init__(self, args=("dsun",)):
        self.args = args

    def poll(self):
        return self.returncode


class CloseWinsTests(unittest.TestCase):
    def setUp(self):
        try:
            tk.Tk().destroy()
        except tk.TclError:
            self.skipTest("needs a display")
        self.addCleanup(setattr, launch, "_go_on", launch._go_on)
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.games = {game: os.path.join(self.dir, game) for game in MAKING}
        for game, conf in (("sl", "dosbox_darksun.conf"), ("wotr", "dosbox_darksun2.conf")):
            os.makedirs(os.path.join(self.games[game], "DOSBOX"))
            for name in ("DSUN.EXE", conf, os.path.join("DOSBOX", "DOSBox.exe")):
                open(os.path.join(self.games[game], name), "w").close()
        os.mkdir(os.path.join(self.dir, "dosbox-x"))
        self.ran = []
        self.engine = RECOMPILED

        def run(args, **_):
            self.ran.append(args)
            return Program(args)

        def here(name):
            return os.path.join(self.dir, name)
        for patch in (
                *(mock.patch.object(launch, name, here(value)) for name, value in (
                    ("HERE", "."), ("SETTINGS", "settings.json"), ("CONF", "dosbox.conf"), ("DBX_DIR", "dosbox-x"),
                    ("DBX_CONF", "dosbox-x/obsidian.conf"), ("DBX_LOG", "dosbox-x/log"), ("GAME_LOCK", "game.lock"))),
                *(mock.patch.object(gamereports, name, here(value)) for name, value in (
                    ("GAME_END", "end"), ("GAME_OK", "ok"), ("GAME_MESSAGE", "message"))),
                mock.patch.object(launch, "STARTED", None), mock.patch.object(launch, "STARTED_DIR", None),
                mock.patch.object(launch, "prepare_patched_game", lambda *_: None),
                mock.patch.object(launch, "_prepare_wotr", lambda *_: None),
                mock.patch.object(launch, "find_game_dir", lambda *_: self.games["sl"]),
                mock.patch.object(launch, "recompiled_program", lambda *_: "dsun" if self.engine == RECOMPILED else None),
                mock.patch.object(launch, "found_recompiled_program", lambda *_: None),
                mock.patch.object(launch, "recompiled_has_sequel", lambda *_: True),
                mock.patch.object(ravager, "is_wotr_dir", lambda folder, *_: folder == self.games["wotr"]),
                mock.patch.object(ravager, "find_dir", lambda *_: self.games["wotr"]),
                mock.patch.object(ravager, "cd_sheet", lambda *_: None),
                mock.patch.object(dosboxx, "engine", lambda *_: self.engine),
                mock.patch.object(dosboxx, "chosen", lambda *_: None if self.engine == RECOMPILED else self.engine),
                mock.patch.object(dosboxx, "problem", lambda *_: None),
                mock.patch.object(dosboxx, "program", lambda *_: "dosbox-x"),
                mock.patch.object(areatest, "recover", lambda: None),
                mock.patch.object(bothgames, "go_on", lambda *_: True),
                mock.patch.object(oldrecompiled, "go_on", lambda *_: True),
                mock.patch.object(launch.subprocess, "Popen", run),
                *(mock.patch.object(viewer.messagebox, name) for name in ("showerror", "showwarning", "showinfo"))):
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(launch.release_game)
        quiet = warnings.catch_warnings()  # (the last start's temporary folders, taken away at the next one)
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)
        warnings.simplefilter("ignore", ResourceWarning)

    def window(self):
        def no_game(*_):
            raise OSError("no game in a test")
        root = tk.Tk()
        root.withdraw()
        v = viewer.Viewer(root, Layout.load(LAYOUT), no_game, no_game)
        self.addCleanup(lambda: v._window_up() and root.destroy())
        return v

    @contextlib.contextmanager
    def closed_in(self, v, step):
        """V's close button pressed as STEP, a module and its function, begins; it then does its work, or fails."""
        module, name = step
        work = getattr(module, name)

        def pressed(*args, **kwargs):
            v.root.after(0, v.close)
            return work(*args, **kwargs)
        with mock.patch.object(module, name, side_effect=pressed) as asked:
            yield
        self.assertTrue(asked.called, name)

    def assert_nothing_left(self, v, said):
        self.assertEqual((self.ran, v._window_up(), launch.holds_game(), said.getvalue()), ([], False, False, ""))
        viewer.messagebox.showerror.assert_not_called()
        for folder in self.games.values():  # (free for the next start)
            folderlock.hold(folder, "a test")
        folderlock.release()

    def test_closed_at_any_step_of_a_start(self):
        for engine, steps in STEPS.items():
            for game, making in MAKING.items():
                for step in (making, *steps):
                    with self.subTest(engine=engine, game=game, step=step[1]):
                        self.engine = engine
                        launch.hold_game("the Loader's window")  # (cmd_launch)
                        v, said = self.window(), StringIO()
                        with contextlib.redirect_stderr(said), self.closed_in(v, step):
                            v._start_first(self.games[game])
                        self.assert_nothing_left(v, said)

    def test_closed_as_a_start_fails(self):
        """No box about the failure with no window under it."""
        v, said = self.window(), StringIO()
        with contextlib.redirect_stderr(said), \
                mock.patch.object(launch, "prepare_patched_game", side_effect=launch.LaunchError("no room")), \
                self.closed_in(v, MAKING["sl"]):
            v._start(self.games["sl"], "Play Shattered Lands")
        self.assert_nothing_left(v, said)

    def test_closed_under_a_question_before_the_start(self):
        for asked in (bothgames, oldrecompiled):
            with self.subTest(asked=asked.__name__):
                v, said = self.window(), StringIO()
                with contextlib.redirect_stderr(said), \
                        mock.patch.object(asked, "go_on", side_effect=lambda *_, v=v: v.close() or True):
                    v._start(self.games["sl"], "Play Shattered Lands")
                self.assert_nothing_left(v, said)

    def test_closed_at_any_step_of_build_boths_second_build(self):
        for built, other in (("sl", "wotr"), ("wotr", "sl")):
            for step in (MAKING[other], *STEPS[RECOMPILED]):
                with self.subTest(other=other, step=step[1]):
                    v, said = self.window(), StringIO()
                    v.dosbox, v._game_dir = Program(), self.games[built]
                    v.dosbox.returncode = launch.BUILD_OTHER_EXIT
                    with contextlib.redirect_stderr(said), mock.patch.object(launch, "STARTED", "dsun"), \
                            self.closed_in(v, step):
                        v._dice_tick()
                    self.assert_nothing_left(v, said)

    def test_a_window_left_open_gets_its_program(self):
        for engine in STEPS:
            for game in MAKING:
                with self.subTest(engine=engine, game=game):
                    self.engine = engine
                    viewer.messagebox.showerror.reset_mock()
                    del self.ran[:]
                    v = self.window()
                    v._start(self.games[game], "Play")
                    viewer.messagebox.showerror.assert_not_called()
                    self.assertEqual(len(self.ran), 1)
                    self.assertEqual(v.status.get(), gamereports.started_line(self.games[game]))
                    v.dosbox.returncode = 0
                    v.close()

    def test_the_second_build_of_a_window_left_open(self):
        """Its Play buttons stay off, and no other program is looked for, as its files are made."""
        v, seen = self.window(), []
        v.dosbox, v._game_dir = Program(), self.games["sl"]
        v.dosbox.returncode = launch.BUILD_OTHER_EXIT
        with mock.patch.object(launch, "STARTED", "dsun"), \
                mock.patch.object(launch, "_prepare_wotr", lambda *_: seen.append(
                    (v.start_button.instate(["disabled"]), v.status.get()))):
            v._dice_tick()
        self.assertEqual(seen, [(True, viewer.PREPARING)])
        self.assertEqual([args[-2:] for args in self.ran], [["--build-only", "--build-yes"]])
        self.assertTrue(v._building_other)
        v.dosbox.returncode = 0
        v.close()


if __name__ == "__main__":
    unittest.main()
