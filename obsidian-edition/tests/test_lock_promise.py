"""What the two locks promise (DEVELOPMENT-INTERNALS.md, "What a lock promises"): no second start while a game a Loader
started runs, whatever failed; and never a change to a file that isn't the Loader's own lock."""

import contextlib
import errno
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from dsloader import areatest, folderlock, launch, ownsaves  # noqa: E402

POSIX = os.name != "nt"
ROOT = POSIX and os.geteuid() == 0
SLEEP = [sys.executable, "-c", "import time; time.sleep(120)"]

# another Loader, with a mod folder (game.lock) of its own or the same one: does what it is told, line by line
OTHER = """
import os, subprocess, sys
sys.path.insert(0, sys.argv[1])
from dsloader import areatest, folderlock, launch
launch.GAME_LOCK, launch.load_settings = sys.argv[2], lambda **kw: {}
areatest.recover = lambda: None
launch._launch = lambda *a: (launch._run([sys.executable, "-c", "import time; time.sleep(120)"]), None)
real = subprocess.Popen
class Killed(real):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        print(self.pid, flush=True)
        os._exit(9)
if sys.argv[4] == "killed":
    subprocess.Popen = Killed
print(launch.launch(sys.argv[3], "the other Loader")[0].pid, flush=True)
sys.stdin.read()
"""


def disk(good, short=0, code=errno.ENOSPC):
    """os.write as on a disk that fails after GOOD writes, SHORT bytes of the next one written."""
    real, left = os.write, [good]

    def write(fd, data):
        left[0] -= 1
        if left[0] >= 0:
            return real(fd, data)
        if left[0] == -1 and short:
            return real(fd, data[:short])
        raise OSError(code, os.strerror(code))
    return mock.patch.object(os, "write", write)


@contextlib.contextmanager
def another_account():
    """As an account that isn't root's (which may do anything) for the while."""
    if ROOT:
        os.seteuid(65534)
    try:
        yield
    finally:
        if ROOT:
            os.seteuid(0)


class Locks(unittest.TestCase):
    def setUp(self):
        self.root = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.games = []
        self.addCleanup(self.end_games)
        self.addCleanup(launch.release_game)
        self.mod = self.root / "game.lock"
        for name, value in (("GAME_LOCK", str(self.mod)), ("load_settings", lambda **kw: {}), ("LOCK_WAIT", 0.001),
                            ("_launch", lambda *a: (launch._run(SLEEP), None))):
            self.patch(launch, name, value)
        self.patch(areatest, "recover", lambda: None)
        real = subprocess.Popen
        self.patch(subprocess, "Popen", lambda *a, **kw: self.games.append(real(*a, **kw)) or self.games[-1])
        launch.RECOVERED.clear()
        self.game = self.folder("game")
        self.lock = self.game / folderlock.NAME

    def patch(self, where, name, value):
        patcher = mock.patch.object(where, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def folder(self, name):
        folder = self.root / name
        folder.mkdir()
        (folder / "DSUN.EXE").write_bytes(b"program")
        (folder / "SAVE01.SAV").write_bytes(b"GFFI only")
        return folder

    def end_games(self):
        for proc in self.games:
            proc.kill()
            proc.wait()
            for pipe in (proc.stdin, proc.stdout):
                if pipe:
                    pipe.close()
        self.games.clear()

    def other(self, how="stays", mod=None, folder=None):
        """(the other Loader, its game's number), started for good or killed as its game's program began."""
        proc = subprocess.Popen([sys.executable, "-c", OTHER, HERE, str(mod or self.root / "other.lock"), str(folder or self.game), how],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        said = proc.stdout.readline().strip()
        self.assertTrue(said)

        def end():
            with contextlib.suppress(OSError):
                os.kill(int(said), 9)
        self.addCleanup(end)
        return proc, int(said)

    def die(self):
        """This Loader gone at once: the system lets its locks go, and nothing is tidied."""
        for held in [*folderlock._HELD.values(), launch._HELD]:
            if "fd" in held:
                os.close(held["fd"])
        folderlock._HELD.clear()
        launch._HELD.clear()

    def start(self):
        return launch.launch(str(self.game))[0]

    def each_lock(self):
        """Each of the two locks by itself: the other one a new Loader's own, so it can't be what refuses."""
        yield "the game folder's", self.lock, mock.patch.object(launch, "GAME_LOCK", str(self.root / "new.lock"))
        yield "the mod folder's", self.mod, mock.patch.object(folderlock, "hold", lambda *a: None)


class TheGameIsWrittenDown(Locks):
    """#1751."""

    def test_a_disk_that_fails_at_any_write(self):
        """Either nothing starts, or the game that does keeps every other start out, its Loader closed or killed."""
        outcomes = set()
        for end in (launch.release_game, self.die):
            for short in (0, 1, 7):
                for code in (errno.ENOSPC, errno.EIO):
                    for good in range(20):
                        with self.subTest(end=end.__name__, short=short, code=code, good=good):
                            launch.RECOVERED.clear()
                            with disk(good, short, code):
                                try:
                                    self.start()
                                except launch.LaunchError as e:
                                    self.assertIn("can't write in", str(e))
                                    self.assertEqual(self.games, [])
                                    launch.release_game()
                                    outcomes.add("refused")
                                else:
                                    outcomes.add("told" if launch.RECOVERED else "went well")
                                    end()
                            if self.games:
                                for which, _, alone in self.each_lock():
                                    with alone, self.assertRaises(launch.GameBusy, msg=which):
                                        self.start()
                                self.assertEqual(len(self.games), 1)
                            self.end_games()
                            for lock in (self.lock, self.mod):
                                lock.unlink(missing_ok=True)
        self.assertEqual(outcomes, {"refused", "told", "went well"})

    def test_a_full_disk_before_the_start_locks_nobody_out(self):
        for good in range(4):
            with self.subTest(good=good), disk(good, 3), self.assertRaises(launch.GameBusy):
                launch.hold_game("the Loader's window")
                folderlock.hold(str(self.game), "the Loader's window")
            launch.release_game()
            self.start()  # (there is room again)
            self.end_games()
            launch.release_game()

    def test_the_game_ended_the_loader_tidies_up(self):
        """The game couldn't be written down, but its Loader saw it end."""
        with disk(10):
            self.start()
        self.assertEqual(len([line for line in launch.RECOVERED if "Close the game before you close the Loader" in line]), 2)
        self.end_games()
        launch.release_game()
        self.start()

    def test_a_disk_that_fails_for_a_moment(self):
        """Written at the second try: nothing to tell the player."""
        real, failed = launch.write_lock, []

        def once(fd, text):
            if self.games and fd not in failed:
                failed.append(fd)
                raise OSError(errno.EIO, "for a moment")
            real(fd, text)
        with mock.patch.object(launch, "write_lock", once):
            self.start()
        self.assertEqual((len(failed), launch.RECOVERED), (2, []))
        self.assertEqual(launch.lock_game()[0], self.games[-1].pid)

    def test_no_room_is_needed_once_the_game_runs(self):
        launch.hold_game("the Loader's window")
        folderlock.hold(str(self.game), "the Loader's window")
        sizes = [os.path.getsize(p) for p in (self.lock, self.mod)]
        self.start()
        self.assertEqual(sizes, [launch.RECORD] * 2)
        self.assertEqual([os.path.getsize(p) for p in (self.lock, self.mod)], sizes)
        self.assertEqual(json.loads(self.lock.read_text())["game"]["pid"], self.games[-1].pid)
        self.assertEqual(launch.lock_game()[0], self.games[-1].pid)

    def test_killed_as_the_program_began(self):
        """Nothing names the game yet: no start till the player has looked, and what the message says is enough."""
        for which, lock, alone in self.each_lock():
            with self.subTest(which):
                proc, _ = self.other("killed", mod=self.mod)
                proc.wait(10)
                with alone:
                    with self.assertRaises(launch.GameBusy) as caught:
                        self.start()
                    self.assertIn(f"{lock} is unfinished", str(caught.exception))
                    self.assertIn("move that file to another place", str(caught.exception))
                    os.replace(lock, self.root / "away")
                    self.start()
                    self.end_games()
                    launch.release_game()
                for path in (self.lock, self.mod):
                    path.unlink(missing_ok=True)

    def test_a_program_that_cannot_run_leaves_no_mark(self):
        with mock.patch.object(subprocess, "Popen", side_effect=OSError(2, "gone")):
            launch.hold_game("the Loader's window")  # (kept through the failure, as the window does)
            with self.assertRaises(OSError):
                self.start()
        self.assertEqual(launch.lock_holder(), (os.getpid(), "the Loader's window"))
        self.assertEqual(self.lock.read_bytes(), b"")
        launch.release_game()
        self.start()

    def test_a_fault_after_the_program_began(self):
        """The start fails with the game running: it is written down all the same."""
        def begins(*_):
            launch._run(SLEEP)
            raise launch.LaunchError("something after it")
        with mock.patch.object(launch, "_launch", begins), self.assertRaisesRegex(launch.LaunchError, "after it"):
            self.start()
        for _, _, alone in self.each_lock():
            with alone, self.assertRaises(launch.GameBusy):
                self.start()

    def test_a_reader_never_sees_a_wrong_game(self):
        """The file read between any two bytes of a change: the old words, the new ones, or none."""
        path = str(self.root / "one.lock")
        fd = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0))
        self.addCleanup(os.close, fd)
        old, new = {"game": {"pid": 1234567}, "what": "x" * 50}, {"game": {"pid": 89}, "what": "y"}
        launch.write_lock(fd, json.dumps(old))
        real, seen = launch._put, []

        def put(fd, at, data):
            for n in range(0, len(data), max(1, len(data) // 60)):
                real(fd, at + n, data[n:n + max(1, len(data) // 60)])
                raw = Path(path).read_bytes()
                seen.append(json.loads(raw) if raw[:1] == b"{" else None)
        with mock.patch.object(launch, "_put", put):
            launch.write_lock(fd, json.dumps(new))
        self.assertEqual([s for n, s in enumerate(seen) if n == 0 or s != seen[n - 1]], [None, new])


class OnlyItsOwnFile(Locks):
    """#1756."""

    def test_another_name_of_a_save(self):
        for which, lock, alone in self.each_lock():
            for content in (b"GFFI only", b"", b"{", b"1 a save"):
                with self.subTest(which, content=content), alone:
                    mine = self.game / "SAVE02.SAV"
                    mine.write_bytes(content)
                    mine.chmod(0o600)
                    lock.unlink(missing_ok=True)
                    os.link(mine, lock)
                    with self.assertRaisesRegex(launch.GameBusy, "isn't the Loader's own file"):
                        self.start()
                    launch.release_game()
                    self.assertEqual(mine.read_bytes(), content)
                    if POSIX:
                        self.assertEqual(mine.stat().st_mode & 0o777, 0o600)
                    os.replace(lock, self.root / "away")
                    (self.root / "away").unlink(missing_ok=True)
                    self.assertEqual(mine.read_bytes(), content)
            lock.unlink(missing_ok=True)

    @unittest.skipUnless(POSIX, "permissions")
    def test_nor_are_its_permissions_opened(self):
        mine = self.game / "SAVE02.SAV"
        mine.write_bytes(b"GFFI")
        os.link(mine, self.lock)
        for path in (self.root, self.game, mine):
            if ROOT:
                os.chown(path, 65534, -1)
        mine.chmod(0)
        with another_account(), self.assertRaises(launch.GameBusy):
            folderlock.hold(str(self.game), "the Loader's window")
        self.assertEqual(mine.stat().st_mode & 0o777, 0)

    def test_a_file_of_the_players(self):
        for which, lock, alone in self.each_lock():
            for content in (b"GFFI a save given this name", b"my notes", b"[]", b"\0\0\0x"):
                with self.subTest(which, content=content), alone:
                    lock.write_bytes(content)
                    with self.assertRaisesRegex(launch.GameBusy, "isn't the Loader's own file"):
                        self.start()
                    launch.release_game()
                    self.assertEqual(lock.read_bytes(), content)
            lock.unlink()

    def test_an_older_loaders_file_is_still_its_own(self):
        """game.lock as 2.21.7 left it, with its game gone; noughts, as a power cut can leave."""
        for text in ("4000000 the Loader's window\ngame 4000001 dosbox.exe\n", "\0" * 60, "\n", ""):
            with self.subTest(text=text):
                self.mod.write_text(text)
                self.start()
                self.end_games()
                launch.release_game()
                self.assertEqual(self.mod.read_bytes(), b"")


class AnotherFolderInItsPlace(Locks):
    """#1758."""

    def swapped(self):
        self.game.rename(self.root / "disconnected")
        self.folder("game")

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_letting_go_leaves_the_others_lock(self):
        folderlock.hold(str(self.game), "the Loader's window")
        self.swapped()
        proc, game = self.other()
        folderlock.release()
        self.assertTrue(self.lock.exists())
        with self.assertRaisesRegex(launch.GameBusy, f"process {proc.pid}"):
            folderlock.hold(str(self.game), "the Loader's window")
        proc.kill()
        proc.wait()
        with self.assertRaisesRegex(launch.GameBusy, f"still running \\(process {game}\\)"):  # (its words are there too)
            folderlock.hold(str(self.game), "the Loader's window")

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_a_lock_on_the_folder_that_was_there_is_none_on_this_one(self):
        """The window open, its game ended, the folder moved: a second start takes the new folder's lock."""
        self.start()
        self.end_games()
        self.swapped()
        proc, _ = self.other()
        for again in (lambda: folderlock.hold(str(self.game), "the Loader's window"),
                      lambda: folderlock.held([str(self.game)], "a change").__enter__()):
            with self.assertRaisesRegex(launch.GameBusy, f"process {proc.pid}"):
                again()

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_a_swap_while_its_game_runs(self):
        """The game in the folder that was moved stays written down there."""
        self.start()
        self.swapped()
        with folderlock.held([str(self.game)], "a change"):
            pass
        launch.release_game()
        moved = self.root / "disconnected"
        with mock.patch.object(launch, "GAME_LOCK", str(self.root / "new.lock")), self.assertRaises(launch.GameBusy):
            launch.launch(str(moved))

    def test_the_file_stays_the_same_one(self):
        folderlock.hold(str(self.game), "the Loader's window")
        first = os.stat(self.lock).st_ino
        folderlock.release()
        self.assertEqual(self.lock.read_bytes(), b"")
        folderlock.hold(str(self.game), "the Loader's window")
        self.assertEqual(os.stat(self.lock).st_ino, first)

    def test_a_change_within_a_change(self):
        with folderlock.held([str(self.game)], "one"):
            with folderlock.asked(str(self.game), "two"):
                self.assertIn(str(self.lock), folderlock._HELD)
            self.assertIn(str(self.lock), folderlock._HELD)
            if POSIX:
                self.lock.unlink()
                with folderlock.asked(str(self.game), "three"):
                    pass
        self.assertEqual(folderlock._HELD, {})

    def test_two_loaders_by_turns(self):
        """Many starts and ends at once: never two holders."""
        code = ("import sys, os, time\nsys.path.insert(0, sys.argv[1])\nfrom dsloader import folderlock, launch\nend = time.time() + 3\nn = 0\n"
                "while time.time() < end:\n    try:\n        folderlock.hold(sys.argv[2], 'x')\n    except launch.GameBusy:\n        continue\n"
                "    os.close(os.open(sys.argv[3], os.O_CREAT | os.O_EXCL))\n    time.sleep(0.0005)\n    os.remove(sys.argv[3])\n"
                "    folderlock.release()\n    n += 1\nprint(n)\n")
        procs = [subprocess.Popen([sys.executable, "-c", code, HERE, str(self.game), str(self.root / "inside")],
                                  stdout=subprocess.PIPE, text=True) for _ in range(4)]
        turns = [int(proc.communicate(timeout=60)[0] or -1000000) for proc in procs]
        self.assertGreater(sum(turns), 0, turns)


@unittest.skipUnless(POSIX, "permissions")
class InDoubtItCanBeChanged(Locks):
    """#1752."""

    def permits(self, folder, slot):
        for path in (self.root, self.game, self.game / "SAVE01.SAV"):
            if ROOT:
                os.chown(path, 65534, -1)
        (self.game / "SAVE01.SAV").chmod(slot)
        self.game.chmod(folder)
        self.addCleanup(self.game.chmod, 0o755)

    def test_every_kind_of_folder(self):
        for folder, slot, lock in ((0o111, 0o644, "refused"), (0o555, 0o200, "refused"), (0o555, 0o644, "refused"),
                                   (0o333, 0o644, "refused"), (0o555, 0o444, "none"), (0o555, 0o000, "none"),
                                   (0o755, 0o444, "held")):
            with self.subTest(folder=oct(folder), slot=oct(slot)):
                self.permits(folder, slot)
                with another_account():
                    try:
                        folderlock.hold(str(self.game), "the Loader's window")
                        got = "held" if folderlock._HELD else "none"
                    except launch.GameBusy:
                        got = "refused"
                self.assertEqual(got, lock)
                folderlock.release()
                self.game.chmod(0o755)
                self.lock.unlink(missing_ok=True)

    def test_a_save_put_in_a_folder_that_cannot_be_listed(self):
        """As the player asked, having been told (#957): under the folder's own lock. A start there is refused."""
        real = os.listdir

        def listdir(path="."):
            if str(path) == str(self.game):
                raise PermissionError(13, "Permission denied", path)
            return real(path)
        with mock.patch.object(os, "listdir", listdir):
            with folderlock.asked(str(self.game), "a Loader putting a save in a slot"):
                self.assertEqual(list(folderlock._HELD), [str(self.lock)])
            proc, _ = self.other()
            with self.assertRaisesRegex(OSError, f"process {proc.pid}"), folderlock.asked(str(self.game), "a Loader putting a save in a slot"):
                self.fail("two at once")
            with self.assertRaisesRegex(launch.GameBusy, "can't see which saves"):
                folderlock.hold(str(self.game), "the Loader's window")

    def test_looking_changes_nothing(self):
        self.permits(0o555, 0o200)
        when = os.stat(self.game / "SAVE01.SAV").st_mtime_ns
        with another_account():
            self.assertTrue(launch._can_change(str(self.game)))
        (self.game / "SAVE01.SAV").chmod(0o644)
        self.assertEqual((self.game / "SAVE01.SAV").read_bytes(), b"GFFI only")
        self.assertEqual(os.stat(self.game / "SAVE01.SAV").st_mtime_ns, when)

    def test_a_disk_that_answers_oddly(self):
        """An error that isn't a plain no (a network drive gone for a moment) isn't one."""
        for code, can in ((errno.EACCES, False), (errno.EROFS, False), (errno.EIO, True), (errno.ENOSPC, True), (errno.ESTALE, True)):
            with self.subTest(code=code), mock.patch.object(os, "open", side_effect=OSError(code, "no")):
                self.assertEqual(launch._can_change(str(self.game)), can)
        self.assertFalse(launch._can_change(str(self.root / "no such folder")))


if __name__ == "__main__":
    unittest.main()
