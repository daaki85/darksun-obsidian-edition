"""Both games are needed to play the mod: the one missing is asked for before a start (dsloader.bothgames)."""
import argparse
import contextlib
import io
import itertools
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import __main__ as cli, bothgames, files, launch, oldrecompiled, ravager, wotrart
from test_core import build_gff
import whole_copies


class BothGamesTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = os.path.realpath(folder.name)
        env = {k: v for k, v in os.environ.items() if k != bothgames.OTHER_ENV}
        for patch in (mock.patch.object(launch, "SETTINGS", os.path.join(self.root, "settings.json")),
                      mock.patch.object(launch, "candidate_dirs", return_value=[]),
                      mock.patch.object(launch, "_SEARCHED", {}), mock.patch.object(wotrart, "_FOUND", {}),
                      mock.patch.object(wotrart, "_gog_folders", return_value=[]),
                      mock.patch.dict(os.environ, env, clear=True)):
            patch.start()
            self.addCleanup(patch.stop)

    def files(self, folder: str, names) -> str:
        os.makedirs(folder)
        for name, data in names.items():
            with open(os.path.join(folder, name), "wb") as f:
                f.write(data)
        return folder

    def sl(self, *parts: str) -> str:
        """Shattered Lands with no DOSBOX folder, as Steam or the original disc may leave it."""
        return self.files(os.path.join(self.root, *parts), {
            "DSUN.EXE": b"MZ", "RESOURCE.GFF": whole_copies.archive(), "SEGOBJEX.GFF": whole_copies.archive()})

    def wotr(self, *parts: str, size: int = ravager.WOTR_SIZE) -> str:
        number, name = wotrart.HEAL_SPIN
        return self.files(os.path.join(self.root, *parts), {
            "DSUN.EXE": bytes(size), "OBJEX.GFF": whole_copies.archive(),
            "RESOURCE.GFF": build_gff({("BMP ", 1): whole_copies.PICTURES[0], ("SPIN", number): name + b"  Cures..."})})

    def go_on(self, game_dir, answer=None, chosen=(), retry=False):
        """go_on() with ANSWER to its question, CHOSEN the folders picked one after another: what it gives, the
        question asked (None if none was) and what was said of the wrong folders."""
        with mock.patch("tkinter.messagebox.askyesno", return_value=answer) as asked, \
                mock.patch("tkinter.filedialog.askdirectory", side_effect=list(chosen)), \
                mock.patch("tkinter.messagebox.askretrycancel", return_value=retry) as wrong, \
                contextlib.redirect_stdout(io.StringIO()):
            started = bothgames.go_on(game_dir, parent=mock.Mock())
        return started, asked.call_args and asked.call_args[0][1], [call[0][1] for call in wrong.call_args_list]

    def settings(self) -> dict:
        return {key: value for key, value in launch.load_settings().items() if key != "settings_version"}

    def test_both_there(self):
        sl, wotr = self.sl("games", "Dark Sun"), self.wotr("games", "Dark Sun 2")
        self.assertEqual(self.go_on(sl), (True, None, []))
        self.assertEqual(self.settings(), {})  # (found by itself: nothing to remember)
        self.assertEqual(self.go_on(wotr), (True, None, []))
        self.assertEqual(self.settings(), {"game_dir": sl})  # (where the sequel's pictures are looked for)

    def test_any_version_of_the_sequel_counts(self):
        """The original disc's program isn't GOG's size: Shattered Lands takes only its files."""
        sl = self.sl("games", "Dark Sun")
        self.wotr("games", "RAVAGER", size=1000)
        self.assertEqual(self.go_on(sl), (True, None, []))

    def test_the_sequel_missing(self):
        sl = self.sl("games", "Dark Sun")
        started, question, _ = self.go_on(sl, answer=False)
        self.assertFalse(started)
        self.assertIn("can't find Wake of the Ravager", question)
        self.assertFalse(os.path.exists(launch.SETTINGS))  # (No, or the box closed: nothing written)

    def test_shattered_lands_missing(self):
        started, question, _ = self.go_on(self.wotr("games", "Dark Sun 2"), answer=False)
        self.assertFalse(started)
        self.assertIn("can't find Shattered Lands", question)
        self.assertFalse(os.path.exists(launch.SETTINGS))

    def test_the_folder_chosen(self):
        sl, wotr = self.sl("games", "Dark Sun"), self.wotr("steam", "Dark Sun Series", "Ravager")
        self.assertEqual(self.go_on(sl, True, [os.path.dirname(wotr)])[0], True)  # (the folder above it will do)
        self.assertEqual(self.settings(), {wotrart.SETTING: wotr})
        self.assertEqual(self.go_on(sl), (True, None, []))  # (asked once)

    def test_shattered_lands_chosen(self):
        sl, wotr = self.sl("elsewhere", "Dark Sun"), self.wotr("games", "Dark Sun 2")
        self.assertEqual(self.go_on(wotr, True, [sl])[0], True)
        self.assertEqual(self.settings(), {"game_dir": sl})
        self.assertEqual(launch.sl_files_dir(), sl)  # (with no DOSBOX folder in it)

    def test_a_wrong_folder_is_explained_and_asked_again(self):
        sl, wotr = self.sl("games", "Dark Sun"), self.wotr("elsewhere", "Ravager")
        empty = self.files(os.path.join(self.root, "empty"), {})
        started, _, wrong = self.go_on(sl, True, [sl, empty, wotr], retry=True)
        self.assertTrue(started)
        self.assertEqual(wrong[0], f"{sl} holds Shattered Lands. Choose the folder of Wake of the Ravager.")
        self.assertIn(f"Wake of the Ravager isn't in {empty}.", wrong[1])

    def test_cancelled_anywhere_starts_nothing(self):
        sl = self.sl("games", "Dark Sun")
        self.assertFalse(self.go_on(sl, True, [""])[0])
        self.assertFalse(self.go_on(sl, True, [sl], retry=False)[0])
        self.assertFalse(os.path.exists(launch.SETTINGS))

    def test_settings_that_cannot_be_written(self):
        sl, wotr = self.sl("games", "Dark Sun"), self.wotr("elsewhere", "Ravager")
        with mock.patch.object(launch, "update_settings", side_effect=launch.SettingsUnreadable(13, "in use")), \
                mock.patch("tkinter.messagebox.showerror") as said:
            self.assertFalse(self.go_on(sl, True, [wotr])[0])
        self.assertIn("can't save its settings now (in use)", said.call_args[0][1])

    def test_installed_while_the_loader_is_open(self):
        sl = self.sl("games", "Dark Sun")
        self.assertFalse(self.go_on(sl, answer=False)[0])
        self.wotr("games", "Dark Sun 2")
        self.assertEqual(self.go_on(sl), (True, None, []))

    def test_a_folder_remembered_that_is_gone(self):
        sl, wotr = self.sl("games", "Dark Sun"), self.wotr("games", "Dark Sun 2")
        launch.save_settings({"game_dir": os.path.join(self.root, "old"), wotrart.SETTING: os.path.join(self.root, "older")})
        self.assertEqual(self.go_on(sl), (True, None, []))
        self.assertEqual(self.go_on(wotr), (True, None, []))
        self.assertEqual(self.settings()["game_dir"], sl)

    def test_part_of_a_game_is_not_the_game(self):
        """The rest moved away, whichever file is left out: asked for, and refused when chosen (darksun-recompiled #387)."""
        sl, wotr = self.sl("sl", "Dark Sun"), self.wotr("wotr", "Dark Sun 2")
        for game, folder, played in ((bothgames.WOTR, wotr, sl), (bothgames.SL, sl, wotr)):
            launch.save_settings({bothgames.SETTINGS[game]: folder})
            self.assertEqual(self.go_on(played), (True, None, []))
            for name in bothgames.FILES[game]:
                with self.subTest(game=game, without=name):
                    os.rename(os.path.join(folder, name), os.path.join(self.root, "aside"))
                    with mock.patch.dict(os.environ, {bothgames.OTHER_ENV: folder}):  # (nor when Recompiled names it)
                        started, question, wrong = self.go_on(played, True, [folder], retry=False)
                    self.assertFalse(started)
                    self.assertIn(f"can't find {bothgames.NAMES[game]}", question)
                    self.assertIn(f"{bothgames.NAMES[game]} isn't in {folder}.", wrong[0])
                    os.rename(os.path.join(self.root, "aside"), os.path.join(folder, name))

    def test_what_counts_as_a_whole_copy(self):
        """The cases Dark Sun Recompiled is tested on too, where the same answers are needed (whole_copies.py)."""
        for game in (bothgames.SL, bothgames.WOTR):
            for number, (what, change, counts) in enumerate(whole_copies.CASES):
                with self.subTest(game=game, folder=what):
                    folder = whole_copies.lay(os.path.join(self.root, f"{game}-{number}"), game == bothgames.WOTR, change)
                    self.assertIs(bothgames.whole(game, folder), counts)
                    self.assertFalse(bothgames.whole(bothgames.SL if game == bothgames.WOTR else bothgames.WOTR, folder))

    @unittest.skipUnless(whole_copies.TWO_CASES, "a name in two cases is one name here")
    def test_a_name_in_two_cases(self):
        """The good file is found whatever the folder lists before it: a folder, an empty file, a broken archive or
        one with no pictures of the same name (#1707, #1730). The mod then reads that one too."""
        number, name = wotrart.HEAL_SPIN
        good = build_gff({("BMP ", 1): whole_copies.PICTURES[0], ("SPIN", number): name + b"  Cures..."})
        folder = self.files(os.path.join(self.root, "two"), {
            "RESOURCE.GFF": b"GFFI", "Resource.gff": b"", "resource.gff": good, "ResourcE.gff": whole_copies.archive([])})
        os.mkdir(os.path.join(folder, "resource.GFF"))
        for names in itertools.permutations(os.listdir(folder)):
            with self.subTest(listed=names), mock.patch("os.listdir", return_value=list(names)):
                self.assertEqual(files.find_file(folder, "RESOURCE.GFF"), os.path.join(folder, "resource.gff"))
                self.assertEqual(wotrart.resources_in(folder), os.path.join(folder, "resource.gff"))

    def test_any_folder_of_steams_will_do(self):
        """Steam's "Browse local files" opens the product's folder, four above the game's files."""
        for game in (bothgames.SL, bothgames.WOTR):
            place = os.path.join(self.root, *whole_copies.STEAM[game == bothgames.WOTR].split("/"))
            whole_copies.lay(place, game == bothgames.WOTR, dict)
        for game in (bothgames.SL, bothgames.WOTR):
            place = chosen = os.path.join(self.root, *whole_copies.STEAM[game == bothgames.WOTR].split("/"))
            while len(chosen) >= len(self.root):
                with self.subTest(game=game, chosen=chosen):
                    self.assertEqual(bothgames.folder_in(game, chosen), place)
                chosen = os.path.dirname(chosen)

    def test_the_folder_above_will_do_for_either_game(self):
        sl, wotr = self.sl("a", "Dark Sun-ENG", "DARKSUN"), self.wotr("b", "Dark Sun 2", "RAVAGER")
        launch.save_settings({"game_dir": os.path.dirname(sl)})
        self.assertEqual(self.go_on(wotr), (True, None, []))
        self.assertEqual(self.settings(), {"game_dir": sl})
        launch.save_settings({wotrart.SETTING: os.path.dirname(wotr)})
        self.assertEqual(self.go_on(sl), (True, None, []))

    def test_a_translated_sequel_is_read_too(self):
        """Its healing spell's text tells its RESOURCE.GFF only in English; OBJEX.GFF beside it tells it in any."""
        sl, wotr = self.sl("games", "Dark Sun"), whole_copies.lay(os.path.join(self.root, "games", "Dark Sun 2"), True, dict)
        self.assertEqual(self.go_on(sl), (True, None, []))
        self.assertEqual(wotrart.find_resources(sl), os.path.join(wotr, "RESOURCE.GFF"))
        with open(os.path.join(wotr, "RESOURCE.GFF"), "wb") as f:
            f.write(b"GFFI")
        self.assertIsNone(wotrart.resources_in(wotr))

    def test_settings_that_cannot_be_written_stop_nothing_found(self):
        sl, wotr = self.sl("games", "Dark Sun"), self.wotr("games", "Dark Sun 2")
        with mock.patch.object(launch, "update_settings", side_effect=PermissionError("read-only")):
            self.assertEqual(self.go_on(wotr), (True, None, []))

    @unittest.skipUnless(os.name == "posix", "Windows takes shorter names")
    def test_a_copy_deep_down(self):
        folder = whole_copies.lay(os.path.join(self.root, whole_copies.DEEP), True, dict)
        self.assertTrue(bothgames.whole(bothgames.WOTR, folder))
        self.assertEqual(self.go_on(self.sl("sl"), True, [folder]), (True, bothgames.TEXT.format(name="Wake of the Ravager"), []))

    def test_a_whole_copy_beats_part_of_one(self):
        """The folder remembered holds what a move left behind; the game is in a usual place."""
        sl, wotr = self.sl("sl", "Dark Sun"), self.wotr("wotr", "Dark Sun 2")
        old = self.wotr("old", "Ravager")
        os.remove(os.path.join(old, "OBJEX.GFF"))
        launch.save_settings({wotrart.SETTING: old})
        with mock.patch.object(wotrart, "_gog_folders", return_value=[wotr]):
            self.assertEqual(self.go_on(sl), (True, None, []))
        self.assertEqual(self.settings(), {wotrart.SETTING: wotr})
        old = self.files(os.path.join(self.root, "older"), {"DSUN.EXE": b"MZ"})
        launch.save_settings({"game_dir": old})
        with mock.patch.object(launch, "candidate_dirs", return_value=[old, sl]):
            self.assertEqual(self.go_on(wotr), (True, None, []))
        self.assertEqual(self.settings(), {"game_dir": sl})

    def test_the_folder_dark_sun_recompiled_knows(self):
        sl, wotr = self.sl("games", "Dark Sun"), self.wotr("elsewhere", "Ravager")
        with mock.patch.dict(os.environ, {bothgames.OTHER_ENV: wotr}):
            self.assertEqual(self.go_on(sl), (True, None, []))
        self.assertEqual(self.settings(), {wotrart.SETTING: wotr})
        with mock.patch.dict(os.environ, {bothgames.OTHER_ENV: sl}):  # (not the game that is missing)
            launch.save_settings({})
            self.assertFalse(self.go_on(sl, answer=False)[0])

    def test_no_window_to_ask_in(self):
        import tkinter
        sl = self.sl("games", "Dark Sun")
        for why in ({"tkinter": None}, {}):
            said = io.StringIO()
            with self.subTest(why), mock.patch.dict(sys.modules, why), contextlib.redirect_stdout(said), \
                    mock.patch.object(tkinter, "Tk", side_effect=tkinter.TclError("no display")):
                self.assertFalse(bothgames.go_on(sl))
            self.assertIn("It can't find Wake of the Ravager", said.getvalue())

    def test_no_start_without_both(self):
        """`launch` ends with 0, as for a choice not made: Dark Sun Recompiled starts the mod by itself when the
        Loader ends otherwise. `play` keeps the reason in play.log."""
        sl = self.sl("games", "Dark Sun")
        with mock.patch.object(launch, "HERE", self.root), mock.patch.object(cli, "_game_dir", return_value=sl), \
                mock.patch.object(cli, "_ravager_dir", return_value=None), \
                mock.patch.object(bothgames, "ask", return_value=False), \
                mock.patch.object(oldrecompiled, "go_on", return_value=True), \
                mock.patch.object(launch, "launch", side_effect=AssertionError("started")):
            self.assertIsNone(cli.cmd_launch(argparse.Namespace()))
            self.assertIsNone(cli.cmd_play(argparse.Namespace()))
            with open(os.path.join(self.root, "play.log"), encoding="utf-8") as f:
                self.assertIn("Not started: Obsidian Edition needs both games", f.read())

    def test_the_sequel_asked_for_from_the_command_line(self):
        wotr = self.wotr("elsewhere", "Ravager")

        def chosen(game):
            launch.update_settings({bothgames.SETTINGS[game]: wotr})
            return True
        args = argparse.Namespace(ravager=True)
        with mock.patch.object(bothgames, "ask", side_effect=chosen) as asked:
            self.assertEqual(cli._ravager_dir(args), wotr)
            self.assertEqual(cli._ravager_dir(args), wotr)
        asked.assert_called_once_with(bothgames.WOTR)
        launch.save_settings({})
        with mock.patch.object(bothgames, "ask", return_value=False), self.assertRaises(cli.CliError):
            cli._ravager_dir(args)


if __name__ == "__main__":
    unittest.main()
