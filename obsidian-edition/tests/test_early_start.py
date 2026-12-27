"""Dark Sun Recompiled started before the game's files are all made (earlystart.py): it asks and builds beside their
making, and starts no game until the Loader says so. launch.launch is run on both games, a small program in
Dark Sun Recompiled's place and the files' making stood in for."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import areatest, bothgames, earlystart, gamereports, launch, oldrecompiled, ravager

# what Dark Sun Recompiled's loader_files.c does, and a word of each step in the file "did"
PROGRAM = """#!%s
import os, sys, time
def did(word):
    with open(%r, "a") as f: f.write(word + " ")
given = os.environ.get("DS_LOADER_START", "").partition(":")[2]
how = open(%r).read()
def answer(word):
    with open(given + "-answer", "w") as f: f.write(word)
def look():
    try:
        with open(given) as f: word = f.read()
    except OSError: return
    if word in ("R", "F"):
        os.remove(given)
        if word == "R": return True
        did("ended"); sys.exit(1)
did("early" if given else "late")
if given:
    if how == "not now": time.sleep(.6); did("no"); sys.exit(1)
    if how == "both": answer("N"); time.sleep(.8); did("built"); sys.exit(0)
    if how == "gone": os.remove(given)
    if how == "read-only": os.chmod(given, 0o400)
    if how == "a folder": os.remove(given); os.mkdir(given)
    end = time.monotonic() + (.6 if how == "asks" else 0)
    while time.monotonic() < end: look(); time.sleep(.01)
    did("yes"); answer("G")
    while not look(): time.sleep(.01)
did("game")
"""


@unittest.skipIf(os.name == "nt", "its stand-in program is a script")
class EarlyStartTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.did, self.how, self.temp = self.here("did"), self.here("how"), self.here("temp")
        os.mkdir(self.temp)
        Path(self.how).write_text("")
        self.program = self.here("dsun")
        Path(self.program).write_text(PROGRAM % (sys.executable, self.did, self.how))
        os.chmod(self.program, 0o755)
        self.games = {name: self.here(name) for name in ("sl", "wotr")}
        for folder in self.games.values():
            os.mkdir(folder)
            Path(folder, "DSUN.EXE").write_bytes(b"")
        self.fault, self.made = None, []
        self.slow = True

        self.saves = 0

        def make(_folder, _settings, early):
            if self.slow:
                early.begin()
                early.begin()  # (each slow copy calls it)
                time.sleep(.3)
            if self.fault:
                raise self.fault
            if not early.wanted():
                return
            self.saves += 1  # (the player's files changed)
            self.made.append((launch.running_game(launch.GAME_LOCK), Path(self.did).read_text().split() if os.path.exists(self.did) else []))
        for patch in (
                *(mock.patch.object(launch, name, self.here(value)) for name, value in (
                    ("HERE", "."), ("SETTINGS", "settings.json"), ("GAME_LOCK", "game.lock"))),
                *(mock.patch.object(gamereports, name, self.here(value)) for name, value in (
                    ("GAME_END", "end"), ("GAME_OK", "ok"), ("GAME_MESSAGE", "message"))),
                *(mock.patch.object(launch, name, None) for name in ("STARTED", "STARTED_DIR")),
                mock.patch.object(launch, "prepare_patched_game", make), mock.patch.object(launch, "_prepare_wotr", make),
                mock.patch.object(launch, "find_game_dir", lambda *_: self.games["sl"]),
                mock.patch.object(launch, "recompiled_program", lambda *_: self.program),
                mock.patch.object(launch, "recompiled_has_sequel", lambda *_: True),
                mock.patch.object(ravager, "is_wotr_dir", lambda folder, *_: folder == self.games["wotr"]),
                mock.patch.object(ravager, "find_dir", lambda *_: self.games["wotr"]),
                mock.patch.object(areatest, "recover", lambda: None),
                mock.patch.object(bothgames, "go_on", lambda *_: True), mock.patch.object(oldrecompiled, "go_on", lambda *_: True),
                mock.patch.object(tempfile, "tempdir", self.temp)):
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(setattr, launch, "_go_on", launch._go_on)
        self.addCleanup(launch.release_game)

    def here(self, name):
        return os.path.join(self.dir, name)

    def start(self, game, **how):
        """The words of one start's program, the program ended."""
        Path(self.did).unlink(missing_ok=True)
        try:
            proc, _ = launch.launch(self.games[game], **how)
            proc.wait(10)
        finally:
            launch.release_game()
            earlystart._tidy()
            self.assertEqual([name for name in os.listdir(self.temp) if name.startswith("darksun-files")], [])
        return Path(self.did).read_text().split()

    def test_the_program_is_up_as_the_files_are_made_and_the_game_after_them(self):
        for game in self.games:
            with self.subTest(game):
                del self.made[:]
                self.assertEqual(self.start(game), ["early", "yes", "game"])
                self.assertEqual(self.made, [(0, ["early", "yes"])])  # (one program, no game yet, to the locks too)
                self.assertEqual(launch.STARTED, self.program)

    def test_a_start_with_nothing_slow_to_make_is_as_before(self):
        self.slow = False
        for game in self.games:
            self.assertEqual(self.start(game), ["early", "yes", "game"])

    def test_files_that_cannot_be_made(self):
        for game in self.games:
            with self.subTest(game), self.assertRaisesRegex(launch.LaunchError, "no room"):
                self.fault = launch.LaunchError("no room")
                try:
                    self.start(game)
                finally:
                    self.assertEqual(Path(self.did).read_text().split()[-1], "ended")
                    self.assertFalse(launch.holds_game())

    def test_the_window_closed_as_the_question_is_up(self):
        Path(self.how).write_text("asks")
        for game in self.games:
            with self.subTest(game), self.assertRaises(launch.Cancelled):
                try:
                    self.start(game, go_on=lambda: False)
                finally:
                    self.assertEqual(Path(self.did).read_text().split(), ["early", "ended"])
                    self.assertEqual(self.saves, 0)
                    self.assertFalse(earlystart.asking)

    def test_not_now_leaves_the_saves_alone(self):
        """However late it is said: before the files are made or long after, and with none to make."""
        Path(self.how).write_text("not now")
        for game in self.games:
            for self.slow in (True, False):
                asked = []
                self.assertEqual(self.start(game, go_on=lambda: asked.append(earlystart.asking) or True), ["early", "no"])
                self.assertEqual((self.saves, set(asked)), (0, {True}))

    def test_build_both_leaves_the_saves_alone(self):
        """Nothing is played after it, and it is known as running until it has built."""
        Path(self.how).write_text("both")
        for game in self.games:
            proc, _ = launch.launch(self.games[game])
            self.assertEqual((proc.poll(), launch.running_game(launch.GAME_LOCK)), (None, proc.pid))
            proc.wait(10)
            launch.release_game()
            earlystart._tidy()
            self.assertEqual((self.saves, [name for name in os.listdir(self.temp) if name.startswith("darksun-files")]), (0, []))

    def test_the_word_s_file_taken_away_or_made_read_only(self):
        for game in self.games:
            for how in ("gone", "read-only"):
                with self.subTest(game, how=how):
                    Path(self.how).write_text(how)
                    self.assertEqual(self.start(game), ["early", "yes", "game"])
                    with self.assertRaisesRegex(launch.LaunchError, "no room"):
                        self.fault = launch.LaunchError("no room")
                        try:
                            self.start(game)
                        finally:
                            self.fault = None
                            self.assertEqual(Path(self.did).read_text().split()[-1], "ended")

    def test_a_program_that_cannot_be_told_is_ended(self):
        Path(self.how).write_text("a folder")
        for game in self.games:
            began = []
            run = earlystart.Start._begin
            with mock.patch.object(earlystart.Start, "_begin", lambda start: (run(start), began.append(start.proc))[0]), \
                    self.assertRaises(OSError):
                launch.launch(self.games[game])
            self.assertIsNotNone(began[0].poll())
            self.assertFalse(launch.holds_game())
            self.assertNotIn("game", Path(self.did).read_text().split())
            self.assertFalse([name for name in os.listdir(self.temp) if name.endswith(earlystart.ANSWER)])

    def test_a_program_that_would_not_wait(self):
        """0.3.0 and older start the game at once: only with the files made."""
        code = Path(self.program).read_text()
        Path(self.program).write_text(code.replace("DS_LOADER_START", "DS_LOADER_OTHER"))
        for game in self.games:
            self.assertEqual(self.start(game), ["late", "game"])

    def test_an_areas_test_and_a_temporary_folder_that_takes_nothing(self):
        with mock.patch.object(areatest, "CURRENT", object()), mock.patch.object(areatest, "pending", lambda: False):
            self.slow = False
            seen = []
            with mock.patch.object(launch, "prepare_patched_game", lambda folder, settings, early: seen.extend(
                    (early.begin(), early.proc, early.wanted())) or None):
                self.assertEqual(self.start("sl"), ["early", "yes", "game"])
            self.assertEqual(seen, [None, None, True])
        self.slow = True
        with mock.patch.object(earlystart.tempfile, "mkstemp", side_effect=OSError(28, "full")):
            self.made.clear()
            early = earlystart.Start(self.program, lambda _: self.fail("run"), lambda: None)
            early.begin()
            self.assertIsNone(early.proc)

    def test_the_real_program_waits(self):
        program = os.environ.get("DSUN")
        if not program:
            self.skipTest("set DSUN to a built Dark Sun Recompiled")
        self.assertTrue(earlystart.waits(program))
        self.assertFalse(earlystart.waits(self.here("none")))


if __name__ == "__main__":
    unittest.main()
