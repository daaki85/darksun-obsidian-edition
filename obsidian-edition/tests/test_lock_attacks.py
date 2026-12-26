"""Faults that two attacks on the locks found (2026-12-26), each in the state of the player's folders that shows it. The
promises they are about: DEVELOPMENT-INTERNALS.md, "What a lock promises"; their own tests are test_lock_promise.py's."""

import ast
import contextlib
import errno
import json
import os
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_lock_promise import HERE, POSIX, ROOT, SLEEP, Locks, another_account  # noqa: E402

from dsloader import folderlock, gff, launch, look, ownsaves, ravager  # noqa: E402

LINUX = sys.platform.startswith("linux")


@contextlib.contextmanager
def once(where, name, fault, when=lambda *args: True):
    """WHERE's NAME raising FAULT the first time it is called WHEN so; yields the calls that failed."""
    real, failed = getattr(where, name), []

    def call(*args, **kw):
        if not failed and when(*args):
            failed.append(args)
            raise fault
        return real(*args, **kw)
    with mock.patch.object(where, name, call):
        yield failed


class Attack(Locks):
    def while_made_ready(self, change, says="was moved or changed"):
        """CHANGE as the game's files are made: no start, no lock left, and the next start goes through."""
        with mock.patch.object(launch, "_launch", lambda *a: (change(), (launch._run(SLEEP), None))[1]), \
                self.assertRaisesRegex(launch.LaunchError, says):
            self.start()
        self.assertEqual((self.games, launch.holds_game(), folderlock._HELD), ([], False, {}))

    def another_start(self, game=None, mod="new.lock"):
        """A start from another mod folder, or the same one's (MOD), of GAME."""
        launch.release_game()
        with mock.patch.object(launch, "GAME_LOCK", str(self.root / mod)):
            return launch.launch(str(game or self.game))[0]


class ReadyToRun(Attack):
    """The locks are asked for again just before the program runs: making the game's files can take a minute."""

    @unittest.skipUnless(POSIX, "links")
    def test_a_save_led_elsewhere_meanwhile(self):
        other = self.folder("other")

        def slot():
            os.unlink(self.game / "SAVE01.SAV")
            (self.game / "SAVE01.SAV").symlink_to(other / "SAVE01.SAV")

        def cloud():
            (self.game / "cloud_saves").symlink_to(other)

        def whole():
            shutil.rmtree(self.game)
            self.game.symlink_to(other)
        for change in (slot, cloud, whole):
            with self.subTest(change.__name__):
                self.game = self.folder(change.__name__)
                self.while_made_ready(change)
                self.start()
                self.assertIn(str(other / folderlock.NAME), folderlock._HELD)
                self.end_games()
                launch.release_game()

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_a_lock_gone_meanwhile(self):
        for change in (self.lock.unlink, self.mod.unlink, folderlock.release, lambda: folderlock._drop(str(self.lock)), launch._let_go):
            with self.subTest(change):
                self.while_made_ready(change)
        self.start()

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_a_folder_replaced_while_a_save_is_waited_for(self):
        def changed(folders, real=folderlock._part_saves):
            real(folders)
            if len(calls) == 1:  # (the second time: hold did it once)
                self.game.rename(self.root / "away")
                self.folder("game")
            calls.append(folders)
        calls = []
        with mock.patch.object(folderlock, "_part_saves", changed):
            self.while_made_ready(lambda: None)
        self.assertEqual(len(calls), 2)

    def test_a_folder_that_was_away_for_a_moment(self):
        """No lock was made where there was no folder, and it is back before the program runs."""
        away = self.root / "away"
        self.game.rename(away)
        self.while_made_ready(lambda: away.rename(self.game))
        self.start()

    def test_the_folder_of_the_saves_own(self):
        """It can't be made just then: no start without its lock."""
        own = self.root / "own"
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(own)}):
            with once(os, "makedirs", OSError(errno.EIO, "Input/output error")), \
                    self.assertRaisesRegex(launch.LaunchError, "couldn't be made"):
                self.start()
            self.assertEqual(self.games, [])
            self.start()
            self.assertIn(str(own / ownsaves.NAMES[0] / folderlock.NAME), folderlock._HELD)

    def test_the_sequel_with_a_recompiled_program_that_lacks_it(self):
        """DOSBox plays it then, from the game's own folder: that one's lock too."""
        program = self.root / "dsun"
        program.write_bytes(b"\x7fELF")
        self.patch(launch, "recompiled_now", lambda settings: str(program))
        self.patch(ravager, "is_wotr_dir", lambda folder, sure=False: True)
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "own")}):
            self.start()
            self.assertIn(str(self.lock), folderlock._HELD)
            self.end_games()
            launch.release_game()
            (self.root / "build" / "ds2o").mkdir(parents=True)
            (self.root / "build" / "ds2o" / "image.bin").touch()
            self.patch(launch, "_launch", lambda *a: (launch._run(SLEEP, recompiled=True), None))
            self.start()
            self.assertNotIn(str(self.lock), folderlock._HELD)

    @unittest.skipUnless(POSIX, "links")
    def test_links_that_lead_nowhere_stop_no_start(self):
        for name, to in (("SAVE02.SAV", "SAVE02.SAV"), ("SAVE03.SAV", "x" * 300), ("SAVE04.SAV", self.game / "DSUN.EXE" / "x"),
                         ("SAVE05.SAV", self.root / "gone" / "x")):
            (self.game / name).symlink_to(to)
        saves = self.root / "old saves"
        saves.mkdir()
        (self.game / "SAVE06.SAV").symlink_to(saves)
        self.start()
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["game", "game.lock", "old saves"])  # (no lock beside that folder)
        self.assertEqual(list(saves.iterdir()), [])

    def test_a_game_folder_that_is_gone_is_not_made(self):
        shutil.rmtree(self.game)
        folderlock.hold(str(self.game), "the Loader's window")
        self.assertFalse(self.game.exists())

    @unittest.skipUnless(POSIX, "as posix.path")
    def test_where_windows_puts_an_old_programs_saves(self):
        """GOG's DOSBox under Program Files, and an account that can't change that folder."""
        store = self.root / "local"
        env = {"LOCALAPPDATA": str(store), "ProgramFiles(x86)": str(self.root)}
        with mock.patch.dict(os.environ, env):
            self.assertIsNone(folderlock._virtual(str(self.game)))
            with mock.patch.object(folderlock.os, "name", "nt"):
                virtual = folderlock._virtual(str(self.game))
                self.assertIsNone(folderlock._virtual("/elsewhere"))
        self.assertEqual(virtual, str(store / "VirtualStore") + str(self.game))
        with mock.patch.object(folderlock, "_virtual", lambda folder: virtual), \
                mock.patch.object(folderlock, "_take", lambda path, what, real=folderlock._take:
                                  real(path, what) if path.startswith(str(store)) else None):
            folderlock.hold(str(self.game), "the Loader's window")
        self.assertEqual(list(folderlock._HELD), [os.path.join(virtual, folderlock.NAME)])


class WhatRuns(Attack):
    """The running game is known by when it began."""

    @unittest.skipUnless(POSIX, "a script")
    def test_a_program_that_is_a_script(self):
        """Flatpak's DOSBox-X, or a distribution's: the system names the shell, not "dosbox-x"."""
        script = self.root / "dosbox-x"
        os.mkfifo(self.root / "pipe")
        script.write_text(f"#!/bin/sh\nexec 3<>'{self.root / 'pipe'}'\nread it <&3\n")
        script.chmod(0o755)
        with mock.patch.object(launch, "_launch", lambda *a: (launch._run([str(script)]), None)):
            self.start()
        self.assertEqual(launch.lock_game()[1], "dosbox-x")
        self.assertEqual(launch.running_game(), self.games[0].pid)
        other = self.folder("other")
        with self.assertRaisesRegex(launch.GameBusy, f"process {self.games[0].pid}"):
            self.another_start(other, "game.lock")
        self.end_games()
        self.another_start(other, "game.lock")

    def test_a_number_given_to_another_program_since(self):
        self.start()
        words = self.mod.read_text()
        self.assertIn("\nbegan ", words)
        launch.release_game()
        self.mod.write_text(words.replace("\nbegan ", "\nbegan 1"))
        self.assertEqual(launch.running_game(), 0)

    @unittest.skipUnless(LINUX, "/proc")
    def test_a_program_updated_while_it_runs(self):
        """An older Loader's words, with the name alone: Linux calls the program "dsun (deleted)"."""
        program = self.root / "dsun"
        shutil.copy(shutil.which("sleep"), program)
        game = subprocess.Popen([str(program), "120"])
        program.unlink()
        self.assertTrue(launch.game_alive(game.pid, "dsun"))
        self.assertFalse(launch.game_alive(game.pid, "dosbox"))

    @unittest.skipUnless(LINUX and folderlock._space(), "Linux's /proc")
    def test_a_number_from_another_container(self):
        """Nothing here says whether that one still runs: refused, and told what to do. A Loader there that has let its lock
        go keeps nobody out."""
        self.start()
        self.end_games()
        there = "1 pid:[1]"
        for lock, words, name in (
                (self.lock, json.dumps({"loader": {"pid": 5, "began": there}, "what": "a Loader", "folder": "/mod",
                                        "game": {"pid": 5, "began": there, "program": "x"}}), "new.lock"),
                (self.mod, f"5 the Loader\ngame 5 x\nbegan {there}\nholder {there}\n", "game.lock")):
            with self.subTest(lock.name):
                launch.release_game()
                lock.write_text(words)
                with self.assertRaisesRegex(launch.GameBusy, f"container.*move {lock}"):
                    self.another_start(mod=name)
                lock.write_text(words.replace("\ngame 5 x\nbegan " + there, "").replace(json.dumps({"pid": 5, "began": there, "program": "x"}), "null"))
                self.another_start(mod=name)
                self.end_games()

    @unittest.skipUnless(POSIX and shutil.which("ps"), "ps")
    def test_macos_in_another_time_zone(self):
        """ps writes the time as a clock there shows it: the same one in every zone and language."""
        with mock.patch.object(sys, "platform", "darwin"):
            seen = set()
            for zone in ("UTC", "Asia/Tokyo", "America/Lima"):
                with mock.patch.dict(os.environ, {"TZ": zone}):
                    seen.add(folderlock.began(os.getpid()))
            self.assertEqual(len(seen), 1)
            self.assertRegex(seen.pop(), f"^{launch.WHEN}$")
            self.start()
            self.assertTrue(launch._ours(self.mod.read_text()))
            with self.assertRaises(launch.GameBusy):
                self.another_start()

    def test_a_program_that_began_though_starting_it_failed(self):
        """The fault is in this process, after the program began: it runs, and is written down."""
        begun = []

        class Fails(self.real_popen):
            def __init__(self, *args, **kw):
                super().__init__(*args, **kw)
                begun.append(self)
                raise OSError(errno.EIO, "Input/output error")
        with mock.patch.object(subprocess, "Popen", Fails), self.assertRaises(OSError):
            self.start()
        self.games.extend(begun)
        for _, _, alone in self.each_lock():
            with alone, self.assertRaisesRegex(launch.GameBusy, f"process {begun[0].pid}"):
                self.start()

    def setUp(self):
        self.real_popen = subprocess.Popen
        super().setUp()


class OneFailureIsNoAnswer(Attack):
    def test_a_lock_that_fails_for_a_moment(self):
        """ENOLCK once was taken for a drive with no locks: this one went on, and so did the next Loader."""
        for name, lock in (("the game folder's", self.lock), ("the mod folder's", self.mod)):
            with self.subTest(name):
                calls = []

                def lock_file(fd, real=launch._lock_file):
                    if lock.exists() and os.path.samestat(os.fstat(fd), os.stat(lock)):
                        calls.append(fd)
                        if len(calls) == 1:
                            return None
                    return real(fd)
                with mock.patch.object(launch, "_lock_file", lock_file):
                    self.start()
                self.assertGreater(len(calls), 1)
                self.assertNotIn(os.stat(lock).st_dev, launch.NO_LOCKS)
                self.end_games()
                launch.release_game()

    @unittest.skipUnless(POSIX, "Windows replaces no open file")
    def test_a_loader_that_could_not_lock_is_seen_by_one_that_can(self):
        """Its words name it, and it runs: refused though the lock itself is free."""
        self.addCleanup(launch.NO_LOCKS.clear)
        proc, _ = self.other()
        words = self.lock.read_bytes()
        self.assertIn(str(proc.pid).encode(), words)
        new = self.root / "new"
        new.write_bytes(words)
        os.replace(new, self.lock)  # (the same words, in a file nobody has locked)
        with self.assertRaisesRegex(launch.GameBusy, f"process {proc.pid}"):
            self.start()

    def test_no_locks_at_all(self):
        """The window that lets go and takes it anew isn't kept out by its own words; another Loader is."""
        self.addCleanup(launch.NO_LOCKS.clear)
        self.patch(launch, "_lock_file", lambda fd: None)
        self.start()
        launch.release_game()
        for _ in range(2):
            folderlock.follow(self.games[0].pid, [str(self.game)], "the Loader's window")
            self.assertIn(str(self.lock), folderlock._HELD)
            folderlock.release()
        self.end_games()
        self.start()

    def test_no_locks_and_two_at_the_same_moment(self):
        """Both found it free: the one that wrote last goes on, and its words stay."""
        self.addCleanup(launch.NO_LOCKS.clear)
        self.patch(launch, "_lock_file", lambda fd: None)
        for hold, lock in ((lambda: folderlock.hold(str(self.game), "one"), self.lock), (lambda: launch.hold_game("one"), self.mod)):
            with self.subTest(lock.name):
                theirs = b""

                def meanwhile(seconds):
                    if seconds == launch.LOCK_SEEN and lock.exists() and lock.stat().st_size:
                        lock.write_bytes(theirs)
                parent = {"pid": os.getppid(), "began": folderlock.began(os.getppid())}
                theirs = json.dumps({"loader": parent, "what": "two", "folder": "/mod", "game": None}).encode() if lock == self.lock \
                    else f"{parent['pid']} two\nholder {parent['began']}\n".encode()
                self.patch(launch, "LOCK_SEEN", 0.0123)
                with mock.patch.object(launch.time, "sleep", meanwhile), self.assertRaisesRegex(launch.GameBusy, "by two"):
                    hold()
                self.assertEqual(lock.read_bytes(), theirs)
                self.assertEqual((folderlock._HELD, launch.holds_game()), ({}, False))

    def test_not_there_is_said_twice(self):
        """One failed look at a linked slot, whatever the system answers: its folder has its lock all the same."""
        if not POSIX:
            self.skipTest("links")
        other = self.folder("other")
        (self.game / "SAVE02.SAV").symlink_to(other / "SAVE01.SAV")
        for name in ("lstat", "stat", "listdir", "readlink"):
            for code in (errno.ENOENT, errno.EACCES, errno.EIO):
                for nth in range(400):
                    left = [nth]

                    def last(*args):
                        left[0] -= 1
                        return left[0] < 0
                    with once(os, name, OSError(code, os.strerror(code)), last) as failed:
                        try:
                            folderlock.hold(str(self.game), "the Loader's window")
                            self.assertIn(str(other / folderlock.NAME), folderlock._HELD, (name, code, nth))
                        except launch.LaunchError:
                            pass
                    launch.release_game()
                    if not failed:
                        break
                self.assertGreater(nth, 0)
                self.assertLess(nth, 399)

    def test_a_folder_that_makes_no_file_though_it_is_there(self):
        """Windows' guard on folders answers "not there" to the program it stops."""
        no = OSError(errno.ENOENT, "No such file or directory")
        with mock.patch.object(launch, "temporary_beside", side_effect=no):
            self.assertTrue(launch._can_change(str(self.game)))
            self.assertFalse(launch._can_change(str(self.root / "gone")))


class NobodyLockedOut(Attack):
    def test_stopped_before_the_program_runs(self):
        """A Loader killed at any write or look of a start, up to the marks themselves: the next one starts."""
        at = 0
        while True:
            at += 1
            left = [at]

            def step(real):
                def call(*args, **kw):
                    left[0] -= 1
                    if left[0] == 0:
                        raise SystemExit
                    return real(*args, **kw)
                return call
            with mock.patch.object(launch, "unsure_lock", side_effect=SystemExit), contextlib.ExitStack() as stack:
                for name in ("write", "ftruncate", "listdir", "stat"):
                    stack.enter_context(mock.patch.object(os, name, step(getattr(os, name))))
                stack.enter_context(mock.patch.object(launch, "drop_lock", lambda fd, keep: launch.close_lock(fd)))
                with self.assertRaises(SystemExit):
                    self.start()
            self.die()
            self.start()
            self.end_games()
            launch.release_game()
            if left[0] > 0:
                break
        self.assertGreater(at, 20)

    def test_a_look_that_fails_as_the_marks_are_made(self):
        """os.fstat and os.close fail once, at any time in a whole start: refused or gone through, never locked out."""
        self.start()
        self.end_games()
        for name in ("fstat", "close"):
            for nth in range(300):
                left = [nth]

                def last(*args):
                    left[0] -= 1
                    return left[0] < 0
                self.games.append(self.real(SLEEP))
                with once(os, name, OSError(errno.EIO, "Input/output error"), last) as failed, \
                        mock.patch.object(launch, "_launch", lambda *a: (self.run_as_started(), None)):
                    with contextlib.suppress(launch.LaunchError):
                        self.start()
                self.end_games()
                launch.release_game()
                self.start()
                self.end_games()
                launch.release_game()
                if not failed:
                    break
            self.assertGreater(nth, 3)

    def run_as_started(self):
        """launch._run with a program that is running already (its own pipes would meet the fault too)."""
        with mock.patch.object(subprocess, "Popen", lambda *a, **kw: self.games[-1]):
            return launch._run(SLEEP)

    def setUp(self):
        self.real = subprocess.Popen
        super().setUp()

    @unittest.skipUnless(ROOT, "root, to be two accounts")
    def test_two_accounts_in_a_folder_where_only_the_owner_deletes(self):
        """The sticky bit, as on /tmp: the first account's lock file is one the second can write too."""
        self.root.chmod(0o777)
        self.game.chmod(0o1777)
        for account in (65534, 65533):
            os.seteuid(account)
            try:
                folderlock.hold(str(self.game), "the Loader's window")
                folderlock.release()
            finally:
                os.seteuid(0)

    def test_its_own_game_keeps_its_locks(self):
        """Play pressed again while it runs, the window's lock held all along."""
        launch.hold_game("the Loader's window")
        self.start()
        with self.assertRaises(launch.GameBusy):
            self.start()
        self.assertIn(str(self.lock), folderlock._HELD)
        with folderlock.asked(str(self.game), "a slot"):
            pass

    @unittest.skipUnless(LINUX, "a name Windows can't have")
    def test_a_folder_with_a_line_break_in_its_name(self):
        self.game = self.folder("a\ngame 5 x")
        self.start()
        launch.release_game()
        self.assertTrue(launch._ours(self.mod.read_text()))
        with self.assertRaisesRegex(launch.GameBusy, f"process {self.games[0].pid}"):
            self.start()
        self.end_games()
        self.start()

    @unittest.skipUnless(ROOT, "root, to be another account")
    def test_a_read_only_folder_with_a_link_that_leads_nowhere(self):
        (self.game / "SAVE02.SAV").symlink_to(self.root / "gone")
        self.root.chmod(0o755)
        for path in (self.game, self.game / "SAVE01.SAV"):
            path.chmod(0o555)
        with another_account():
            folderlock.hold(str(self.game), "the Loader's window")
        self.assertEqual(folderlock._HELD, {})


class NotTheLoaders(Attack):
    @unittest.skipUnless(POSIX, "permissions")
    def test_its_permissions_stay(self):
        """Not one of its words can be read, so whose it is can't be told."""
        self.lock.write_text("mine")
        if ROOT:
            for path in (self.root, self.game, self.lock):
                os.chown(path, 65534, -1)
        for mode in (0, 0o200):
            self.lock.chmod(mode)
            with another_account(), self.assertRaises(launch.GameBusy):
                folderlock.hold(str(self.game), "the Loader's window")
            self.assertEqual(self.lock.stat().st_mode & 0o777, mode)

    def test_a_long_one_that_begins_with_noughts(self):
        for size in (launch.MOST, launch.MOST + 1):
            data = b"\0" * size + b"mine"
            self.lock.write_bytes(data)
            with self.assertRaisesRegex(launch.GameBusy, "isn't the Loader's own file"):
                self.start()
            self.assertEqual(self.lock.read_bytes(), data)

    @unittest.skipUnless(ROOT and hasattr(os, "setxattr"), "root and Linux")
    def test_a_parted_save_keeps_its_owner(self):
        save = self.game / "SAVE01.SAV"
        os.chown(save, 65534, 65533)
        save.chmod(0o640)
        with contextlib.suppress(OSError):
            os.setxattr(save, "user.note", b"mine")
        before = {name: os.getxattr(save, name) for name in os.listxattr(save)}
        os.utime(save, (1e9, 1e9))
        os.link(save, self.root / "two")
        self.start()
        now = save.stat()
        self.assertEqual((now.st_nlink, now.st_uid, now.st_gid, now.st_mode & 0o7777, now.st_mtime), (1, 65534, 65533, 0o640, 1e9))
        self.assertEqual({name: os.getxattr(save, name) for name in os.listxattr(save)}, before)

    @unittest.skipUnless(ROOT, "root, to be two accounts")
    def test_another_accounts_game_is_carried_to_the_new_file(self):
        """Its lock file is read-only here and is replaced: the words that name the running game go with it."""
        self.start()
        launch.release_game()
        self.root.chmod(0o777)
        self.game.chmod(0o777)
        self.lock.chmod(0o644)
        with another_account(), self.assertRaisesRegex(launch.GameBusy, f"process {self.games[0].pid}"):
            folderlock.hold(str(self.game), "the Loader's window")
        self.assertEqual(json.loads(self.lock.read_text())["game"]["pid"], self.games[0].pid)
        with self.assertRaises(launch.GameBusy):
            self.another_start()


class WhileItRuns(Attack):
    """launch.keep_locks, which the window and the commands call all the time."""

    def setUp(self):
        super().setUp()
        self.patch(launch, "KEEP_SECONDS", 0)

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_a_lock_file_taken_away(self):
        """By a program that syncs or tidies up: made anew, with the game in it."""
        self.start()
        for lock in (self.lock, self.mod):
            lock.unlink()
            self.assertIsNone(launch.keep_locks())
            self.assertIn(str(self.games[0].pid), lock.read_text())
        self.assertIsNone(launch.keep_locks())
        proc = self.games[0]
        for mod in ("new.lock", "game.lock"):
            with self.assertRaisesRegex(launch.GameBusy, f"process {proc.pid}"):
                self.another_start(mod=mod)

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_another_loader_was_quicker(self):
        """Then the player is told, once."""
        self.start()
        self.lock.unlink()
        proc, _ = self.other()
        self.assertIn(f"process {proc.pid}", launch.keep_locks())
        self.assertIsNone(launch.keep_locks())

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_a_folder_away_and_another_in_its_place_later(self):
        self.start()
        self.game.rename(self.root / "away")
        self.assertIsNone(launch.keep_locks())
        self.folder("game")
        self.assertIsNone(launch.keep_locks())
        self.assertEqual(json.loads(self.lock.read_text())["game"]["pid"], self.games[0].pid)

    def test_a_lock_file_that_cannot_be_read_for_a_while(self):
        """A virus scanner, or its rights changed: it may be the same one, so the lock on it isn't let go."""
        self.start()
        held = [folderlock._HELD[str(self.lock)]["fd"], launch._HELD["fd"]]
        for fault in (PermissionError(13, "Permission denied"), OSError(errno.EIO, "Input/output error")):
            with mock.patch.object(launch, "_open_lock", side_effect=fault):
                self.assertIsNone(launch.keep_locks())
            self.assertEqual([folderlock._HELD[str(self.lock)]["fd"], launch._HELD["fd"]], held)
        launch.release_game()
        self.end_games()
        self.start()

    def test_nothing_held_nothing_done(self):
        self.assertIsNone(launch.keep_locks())
        self.assertFalse(self.mod.exists())

    def test_the_window_and_the_commands_call_it(self):
        for name, times in (("viewer.py", 1), ("__main__.py", 2)):
            self.assertEqual(Path(HERE, "dsloader", name).read_text(encoding="utf-8").count("launch.keep_locks()"), times)


class LettingGoWithTheMarkOn(Attack):
    """A Loader that ends in good order between the mark and the name: something may run."""

    def test_the_mark_stays(self):
        launch.hold_game("the Loader's window")
        folderlock.hold(str(self.game), "the Loader's window")
        launch._may_run(True)
        launch.release_game()
        self.assertEqual((self.lock.read_bytes()[:1], self.mod.read_bytes()[:1]), (launch.UNSURE,) * 2)

    def test_a_lock_file_made_anew_as_it_was_waited_for(self):
        """The one that was locked is gone from its path: the one there now is taken."""
        self.lock.touch()
        swapped = []

        def lock_file(fd, real=launch._lock_file):
            if not swapped:
                swapped.append(os.stat(self.lock).st_ino)
                new = self.root / "new"
                new.touch()
                os.replace(new, self.lock)
            return real(fd)
        if not POSIX:
            self.skipTest("Windows replaces no open file")
        with mock.patch.object(launch, "_lock_file", lock_file):
            folderlock.hold(str(self.game), "the Loader's window")
        self.assertTrue(os.path.samestat(os.fstat(folderlock._HELD[str(self.lock)]["fd"]), os.stat(self.lock)))


class EachGuard(Attack):
    """Guards that no other test missed when they were taken out."""

    def blank(self, name="lock"):
        path = str(self.root / name)
        fd = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0))
        self.addCleanup(os.close, fd)
        return path, fd

    def test_a_second_game_lets_the_firsts_locks_go(self):
        other = self.folder("other")
        folderlock.hold(str(self.game), "the Loader's window")
        folderlock.hold(str(other), "the Loader's window")
        self.assertEqual((list(folderlock._HELD), list(folderlock.PLAYED)), ([str(other / folderlock.NAME)], [str(other)]))
        folderlock.release()
        self.assertEqual(folderlock.PLAYED, {})

    @unittest.skipUnless(POSIX, "links")
    def test_a_save_led_elsewhere_as_the_locks_are_taken(self):
        other = self.folder("other")

        def take(path, what, real=folderlock._take):
            if not (self.game / "SAVE02.SAV").is_symlink():
                (self.game / "SAVE02.SAV").symlink_to(other / "SAVE01.SAV")
            return real(path, what)
        with mock.patch.object(folderlock, "_take", take):
            changing = folderlock.held([str(self.game)], "a")
            for act in (lambda: folderlock.hold(str(self.game), "a"), changing.__enter__):
                act()
                self.assertIn(str(other / folderlock.NAME), folderlock._HELD)
                folderlock.release()
                (self.game / "SAVE02.SAV").unlink()

    @unittest.skipUnless(POSIX, "links")
    def test_places_that_never_stop_changing(self):
        with mock.patch.object(folderlock, "places", side_effect=[[], *([str(self.folder(f"g{n}") / folderlock.NAME)] for n in range(9))]), \
                self.assertRaisesRegex(launch.GameBusy, "was moved or changed"):
            folderlock.hold(str(self.game), "a")

    @unittest.skipUnless(POSIX, "links")
    def test_one_failed_look_for_cloud_saves(self):
        other = self.folder("other")
        (self.game / "cloud_saves").symlink_to(other)
        for name in ("lstat", "stat", "listdir"):
            for code in (errno.ENOENT, errno.EACCES, errno.EIO):
                for nth in range(400):
                    left = [nth]

                    def last(*args):
                        left[0] -= 1
                        return left[0] < 0
                    with once(os, name, OSError(code, os.strerror(code)), last) as failed, contextlib.suppress(launch.LaunchError):
                        folderlock.hold(str(self.game), "the Loader's window", True)
                        self.assertIn(str(other / folderlock.NAME), folderlock._HELD, (name, code, nth))
                    launch.release_game()
                    if not failed:
                        break
                self.assertGreater(nth, 0)

    def test_a_save_that_keeps_its_other_name(self):
        os.link(self.game / "SAVE01.SAV", self.root / "two")
        with mock.patch.object(gff, "write_save"), self.assertRaisesRegex(launch.LaunchError, "still has another name"):
            self.start()
        self.assertEqual(self.games, [])

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_following_its_own_game_after_its_lock_file_went(self):
        self.start()
        self.lock.unlink()
        folderlock.follow(self.games[0].pid, [str(self.game)], "the Loader's window")
        self.assertEqual(json.loads(self.lock.read_text())["game"]["pid"], self.games[0].pid)

    def test_following_a_game_of_nobodys(self):
        """The lock file there names no game: it isn't kept."""
        self.lock.touch()
        folderlock.follow(os.getpid(), [str(self.game)], "the Loader's window")
        self.assertEqual(folderlock._HELD, {})

    def test_a_change_where_no_lock_can_be_had(self):
        with mock.patch.object(folderlock, "_take", lambda *a: None):
            with self.assertRaises(PermissionError), folderlock.held([str(self.game)], "a change"):
                self.fail("changed")

    def test_a_change_while_a_closed_loaders_game_runs(self):
        proc, game = self.other()
        proc.kill()
        proc.wait()
        with self.assertRaisesRegex(OSError, f"process {game}"), folderlock.asked(str(self.game), "a change"):
            self.fail("changed")
        self.assertEqual(folderlock._HELD, {})
        with self.assertRaises(launch.GameBusy):
            self.start()

    def test_words_longer_and_shorter(self):
        path, fd = self.blank()
        for game in (True, False):
            launch.write_lock(fd, "x" * 9000, game)
            launch.write_lock(fd, "short", game)
            self.assertEqual(Path(path).read_bytes().rstrip(b"\n"), b"short")

    def test_a_drive_that_locks_after_all(self):
        self.addCleanup(launch.NO_LOCKS.clear)
        _, fd = self.blank()
        with mock.patch.object(launch, "_lock_file", lambda fd: None):
            self.assertIsNone(launch._locked(fd))
        self.assertTrue(launch.NO_LOCKS)
        self.assertTrue(launch._locked(fd))
        self.assertFalse(launch.NO_LOCKS)

    @unittest.skipUnless(POSIX, "links")
    def test_a_link_in_the_locks_place_where_open_follows_it(self):
        """As Windows' does."""
        mine = self.root / "mine"
        mine.touch()
        self.lock.symlink_to(mine)
        with mock.patch.object(os, "O_NOFOLLOW", 0), self.assertRaises(launch.GameBusy):
            folderlock.hold(str(self.game), "a")

    def test_a_drive_that_counts_a_second_name_of_its_own(self):
        """ntfs-3g counts Windows' short name: the new file has two as well, and is this Loader's all the same."""
        self.lock.touch()
        os.link(self.lock, self.root / "two")
        with mock.patch.object(launch, "_new_lock", lambda fd, path, said: launch.close_lock(fd) or True):
            folderlock.hold(str(self.game), "a")
        self.assertIn(str(self.lock), folderlock._HELD)

    def test_when_a_folder_cannot_be_changed(self):
        os.unlink(self.game / "SAVE01.SAV")
        with mock.patch.object(launch, "temporary_beside", side_effect=OSError(errno.ENOENT, "not there")):
            self.assertTrue(launch._can_change(str(self.game)))
        with mock.patch.object(launch, "temporary_beside", side_effect=PermissionError(13, "no")):
            self.assertFalse(launch._can_change(str(self.game)))
            with mock.patch.object(os, "listdir", side_effect=PermissionError(13, "no")):
                self.assertTrue(launch._can_change(str(self.game)))

    def test_the_mod_folders_lock_free_though_its_loader_runs(self):
        parent = folderlock.began(os.getppid())
        self.mod.write_text(f"{os.getppid()} the Loader\nholder {parent}\n")
        with self.assertRaisesRegex(launch.GameBusy, f"process {os.getppid()}"):
            self.start()
        self.mod.write_text(f"{os.getppid()} the Loader\n")  # (an older one's: its number may be another program's since)
        self.start()

    def test_a_lock_that_cannot_be_written_is_not_held(self):
        with mock.patch.object(launch, "write_lock", side_effect=OSError(errno.EIO, "no")), self.assertRaises(launch.GameBusy):
            launch.hold_game("the Loader's window")
        self.assertFalse(launch.holds_game())

    def test_stopped_as_the_marks_are_made(self):
        """Ctrl+C between the two: nothing runs, so neither mark stays."""
        launch.hold_game("the Loader's window")
        folderlock.hold(str(self.game), "the Loader's window")
        with mock.patch.object(folderlock, "may_run", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            launch._may_run(True)
        launch.release_game()
        self.assertEqual((self.lock.read_bytes(), self.mod.read_bytes()), (b"", b""))

    @unittest.skipUnless(POSIX, "links")
    def test_a_link_that_cannot_be_read(self):
        (self.root / "way").symlink_to(self.game)
        way = str(self.root / "way" / "SAVE01.SAV")
        self.assertEqual(look.real(way), str(self.game / "SAVE01.SAV"))
        with mock.patch.object(os, "readlink", side_effect=OSError(errno.EIO, "no")), self.assertRaises(OSError):
            look.real(way)
        for answers in ([str(self.game), str(self.root)], [way, way]):  # (one that changes; a link taken for a plain name)
            with mock.patch.object(os.path, "realpath", side_effect=answers), self.assertRaises(OSError):
                look.real(way)


class TheThirdAttack(Attack):
    """Round four of the review, on the locks as the first two attacks left them."""

    def setUp(self):
        super().setUp()
        self.patch(launch, "KEEP_SECONDS", 0)

    def guarded(self):
        """Both locks held here with the running game in them, so no other Loader starts one."""
        self.assertIsNone(launch.keep_locks())
        for lock in (self.lock, self.mod):
            self.assertIn(str(self.games[0].pid), lock.read_text())
        self.assertTrue(folderlock._have(str(self.lock)))
        self.assertTrue(launch.still_there(launch._HELD["fd"], str(self.mod)))
        for _, _, alone in self.each_lock():
            with alone, self.assertRaisesRegex(launch.GameBusy, f"process {self.games[0].pid}"):
                self.another_start(mod="game.lock")

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_a_lock_that_could_not_be_made_anew_is_tried_again(self):
        """It was asked for once: another Loader there for a moment, or a full disk, and the game had none to its end."""
        for lock in (self.lock, self.mod):
            for why in ("held", "full", "refused"):
                with self.subTest(lock=lock.name, why=why):
                    self.start()
                    lock.unlink()
                    if why == "held":
                        fd = os.open(lock, os.O_RDWR | os.O_CREAT)
                        self.assertTrue(launch._lock_file(fd))
                        self.assertIn("Close that Loader and its game", launch.keep_locks())
                        os.close(fd)
                    elif why == "full":
                        with mock.patch.object(launch, "write_lock", side_effect=OSError(errno.ENOSPC, "No space left on device")):
                            self.assertIn("No space left", launch.keep_locks())
                    else:
                        with mock.patch.object(launch, "take_lock", lambda *a: None):
                            self.assertIn("can't make it again", launch.keep_locks())
                            self.assertIsNone(launch.keep_locks())  # (said once)
                    self.assertTrue(launch.holds_game())
                    self.guarded()
                    self.end_games()
                    launch.release_game()

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_a_fault_with_one_lock_leaves_the_other_looked_after(self):
        self.start()
        self.lock.unlink()
        self.mod.unlink()
        fd = os.open(self.mod, os.O_RDWR | os.O_CREAT)
        self.assertTrue(launch._lock_file(fd))
        self.assertIn(str(self.mod), launch.keep_locks())
        self.assertIn(str(self.games[0].pid), self.lock.read_text())
        os.close(fd)
        self.guarded()

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_no_lock_in_the_mods_folder(self):
        """Where nothing can be changed there is none: the one beside the saves is looked after all the same."""
        with mock.patch.object(launch, "take_lock", lambda path, *a, real=launch.take_lock: None if path == str(self.mod) else real(path, *a)), \
                mock.patch.object(launch, "_can_change", lambda folder: folder != str(self.root)):
            self.start()
            self.assertFalse(launch.holds_game())
            self.lock.unlink()
            self.assertIsNone(launch.keep_locks())
        self.assertIn(str(self.games[0].pid), self.lock.read_text())

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_anothers_game_there_by_now(self):
        """Its Loader has closed: its game stays the one written down, and the player is told."""
        for lock in (self.lock, self.mod):
            with self.subTest(lock.name):
                self.start()
                lock.unlink()
                other = self.root / ("second.lock" if lock == self.lock else "game.lock")
                proc, game = self.other(mod=other, folder=self.game if lock == self.lock else self.folder("another"))
                proc.kill()
                proc.wait()
                said = lock.read_text().replace("\nfolder ", "\nmemory of-its-own\nfolder ")
                lock.write_text(said)
                self.assertIn(f"process {game}", launch.keep_locks())
                self.assertIn(str(game), lock.read_text())
                if lock == self.mod:
                    self.assertEqual(lock.read_text().split("\n")[1:5], said.split("\n")[1:5])
                os.kill(game, 9)
                for _ in range(100):
                    if not folderlock.process_running(game):
                        break
                    time.sleep(0.01)
                self.guarded()
                self.end_games()
                launch.release_game()

    @unittest.skipUnless(POSIX, "links")
    def test_a_slot_led_elsewhere_while_the_game_runs(self):
        other = self.folder("other")
        self.start()
        (self.game / "SAVE02.SAV").symlink_to(other / "SAVE01.SAV")
        self.assertIsNone(launch.keep_locks())
        self.assertIn(str(self.games[0].pid), (other / folderlock.NAME).read_text())
        with self.assertRaisesRegex(launch.GameBusy, f"process {self.games[0].pid}"):
            self.another_start(other)

    @unittest.skipUnless(POSIX, "links")
    def test_a_slot_led_to_anothers_game(self):
        other = self.folder("other")
        self.start()
        proc, game = self.other(folder=other)
        proc.kill()
        proc.wait()
        (self.game / "SAVE02.SAV").symlink_to(other / "SAVE01.SAV")
        self.assertIn(f"process {game}", launch.keep_locks())
        self.assertIn(str(game), (other / folderlock.NAME).read_text())

    def test_a_folder_that_cannot_be_looked_into_while_the_game_runs(self):
        self.start()
        with mock.patch.object(os, "listdir", side_effect=OSError(errno.EIO, "no")):
            self.assertIsNone(launch.keep_locks())
        self.guarded()

    def no_locks(self):
        self.addCleanup(launch.NO_LOCKS.clear)
        self.patch(launch, "_lock_file", lambda fd: None)

    def written_over(self):
        """What the other Loader writes in both files that this one has just written."""
        theirs = folderlock.began(os.getppid())
        for path, text in ((self.lock, json.dumps({"loader": {"pid": os.getppid(), "began": theirs}, "what": "x", "folder": "y", "game": None})),
                           (self.mod, f"{os.getppid()} the Loader\nholder {theirs}\n")):
            if path.exists():
                path.write_text(text)

    def test_two_at_once_on_a_drive_that_cannot_lock(self):
        """Each looked, wrote, and read what was there then as its own."""
        self.no_locks()

        def slow(*args, real=launch.write_lock):
            said = real(*args)
            self.written_over()
            return said
        for name in ("both", "the folder's"):
            with self.subTest(name):
                if name != "both":
                    launch.hold_game("the Loader's window")
                with mock.patch.object(launch, "write_lock", slow), self.assertRaisesRegex(launch.GameBusy, f"process {os.getppid()}"):
                    self.start()
                self.assertEqual(self.games, [])
                launch.release_game()
                for path in (self.lock, self.mod):
                    path.write_bytes(b"")

    def test_written_over_as_the_games_files_are_made(self):
        """The other stood still between its look and its writing."""
        self.no_locks()
        self.while_made_ready(self.written_over)

        for alone, whole in ((self.lock, self.mod), (self.mod, self.lock)):
            def one():
                said = whole.read_bytes()
                self.written_over()
                whole.write_bytes(said)
            for path in (self.lock, self.mod):
                path.write_bytes(b"")
            with self.subTest(alone.name):
                self.while_made_ready(one)

    def test_words_that_could_not_be_written_are_written_again(self):
        """A disk that failed as a start was given up: the next one isn't refused for it."""
        launch.hold_game("the Loader's window")
        folderlock.hold(str(self.game), "the Loader's window")
        for held in (launch._HELD, *folderlock._HELD.values()):
            launch.unsure_lock(held["fd"])
            held["said"] = None
        self.start()
        held = {"fd": launch._HELD["fd"], "said": None}
        self.guarded()
        with self.assertRaisesRegex(launch.GameBusy, "can't write"):
            launch.still_ours("x", held, mock.Mock(side_effect=OSError(errno.EIO, "no")))

    @unittest.skipUnless(ROOT, "another account")
    def test_a_slot_led_to_a_file_of_any_name(self):
        """In a folder that takes no new file: only a save's own name was tried there."""
        store = self.root / "store"
        store.mkdir()
        (store / "slot2.dat").write_bytes(b"GFFI")
        (self.game / "SAVE02.SAV").symlink_to(store / "slot2.dat")
        for folder in (self.root, self.game):
            folder.chmod(0o777)
        for may, says in ((0o666, "can't make a new file"), (0o644, None)):
            (store / "slot2.dat").chmod(may)
            with self.subTest(oct(may)), another_account():
                if says:
                    with self.assertRaisesRegex(launch.GameBusy, says):
                        folderlock.hold(str(self.game), "a")
                else:
                    folderlock.hold(str(self.game), "a")
                    folderlock.ready(str(self.game), True)
            if not says:
                (store / "slot2.dat").chmod(0o666)
                with another_account(), self.assertRaisesRegex(launch.LaunchError, "moved or changed"):
                    folderlock.ready(str(self.game), True)
            launch.release_game()

    def test_one_failed_look_at_when_the_game_began(self):
        """With a script as the program the game was then known by a name it doesn't have, and counted as ended."""
        real = folderlock.began
        for failing in range(12):
            for lasting in (False, True):
                with self.subTest(failing=failing, lasting=lasting):
                    calls = []

                    def began(pid):
                        if pid in [proc.pid for proc in self.games]:
                            calls.append(pid)
                            if lasting and len(calls) > failing or len(calls) == failing + 1:
                                return ""
                        return real(pid)
                    with mock.patch.object(folderlock, "began", began), mock.patch.object(launch, "process_name", lambda pid: "another"):
                        self.start()
                        launch.release_game()
                        for _, _, alone in self.each_lock():
                            with alone, self.assertRaises(launch.GameBusy):
                                self.start()
                            launch.release_game()
                    self.end_games()
                    self.start()  # (it has ended: nobody is kept out)
                    self.end_games()
                    launch.release_game()

    def test_when_a_game_began_is_asked_again_and_kept(self):
        """What the files say of it: a look that failed once is no matter, and a good one is never lost to a later one."""
        real, calls = folderlock.began, []
        for failing, says in (((0,), "when"), (range(3, 99), "when"), (range(99), "?")):
            with self.subTest(failing=failing):
                calls.clear()

                def began(pid):
                    if self.games and pid == self.games[0].pid:
                        calls.append(pid)
                        if len(calls) - 1 in failing:
                            return ""
                    return real(pid)
                with mock.patch.object(folderlock, "began", began):
                    launch.hold_game("the Loader's window")
                    folderlock.hold(str(self.game), "the Loader's window")
                    self.games.append(subprocess.Popen(SLEEP))
                    del self.games[1:]
                    pid = self.games[0].pid
                    for _ in range(1 if failing == (0,) else 3):
                        folderlock.note(pid, "play.sh")
                        launch.note_game(pid, "play.sh")
                when = real(pid) if says == "when" else says
                if failing != range(3, 99):
                    self.assertEqual(launch._HELD["began"], when)
                self.assertEqual(json.loads(self.lock.read_text())["game"]["began"], when)
                launch.release_game()
                with mock.patch.object(launch, "process_name", lambda pid: "another"):
                    for which in (lambda: launch.hold_game("a") or self.assertEqual(launch.running_game(), pid),
                                  lambda: self.assertRaises(launch.GameBusy, folderlock.hold, str(self.game), "a")):
                        which()
                self.end_games()
                launch.release_game()

    def test_when_the_last_game_began_says_nothing_of_the_next(self):
        self.start()
        self.end_games()
        self.start()
        with mock.patch.object(folderlock, "began", lambda pid: ""):
            for held in (launch._HELD, folderlock._HELD[str(self.lock)]):
                game = held["game"]
                held["game"] = (1, "x") if held is launch._HELD else {**game, "pid": 1}
            folderlock.note(self.games[0].pid, "x")
            launch.note_game(self.games[0].pid, "x")
        self.assertEqual((launch._HELD["began"], folderlock._HELD[str(self.lock)]["game"]["began"]), ("?", "?"))

    def test_tried_less_often_while_it_fails(self):
        """Each try may take half a second, and the window waits for it."""
        now = [1000.0]
        self.patch(launch, "KEEP_SECONDS", 2.0)
        self.patch(launch, "_kept", 0.0)
        self.start()
        with mock.patch.object(launch.time, "monotonic", lambda: now[0]):
            for lost, waits in ((["x"], [4, 8, 16, 16]), ([], [2, 2])):
                looks = []
                with mock.patch.object(folderlock, "keep", lambda: looks.append(now[0]) or lost):
                    for _ in range(80 if lost else 24):
                        launch.keep_locks()
                        now[0] += 1
                between = [b - a for a, b in zip(looks, looks[1:])]
                self.assertEqual(between[:len(waits)] if lost else between[-2:], waits)

    def test_what_could_not_be_written_is_not_known_to_be_there(self):
        self.start()
        with mock.patch.object(launch, "write_lock", side_effect=OSError(errno.EIO, "no")):
            folderlock.note(self.games[0].pid, "x")
            launch.note_game(self.games[0].pid, "x")
        self.assertEqual([held["said"] for held in (launch._HELD, *folderlock._HELD.values())], [None, None])

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_the_old_lock_is_let_go_once_the_new_one_is_had(self):
        self.start()
        self.game.rename(self.root / "away")
        self.folder("game")
        self.guarded()
        fd = os.open(self.root / "away" / folderlock.NAME, os.O_RDWR)
        self.addCleanup(os.close, fd)
        self.assertTrue(launch._lock_file(fd))

    @unittest.skipUnless(ROOT, "another account")
    def test_a_slot_led_where_no_lock_can_be_had(self):
        """While the game runs: the player is told, as nothing else can be done."""
        store = self.root / "store"
        store.mkdir()
        (store / "slot2.dat").write_bytes(b"GFFI")
        (store / "slot2.dat").chmod(0o666)
        for folder in (self.root, self.game):
            folder.chmod(0o777)
        with another_account():
            self.start()
            (self.game / "SAVE02.SAV").symlink_to(store / "slot2.dat")
            self.assertIn(str(store / folderlock.NAME), launch.keep_locks())

    def test_only_the_look_had_failed(self):
        """The lock file seemed to be gone and wasn't: nothing to tell."""
        self.start()
        for path in (self.lock, self.mod):
            left = [2]

            def still_there(fd, one, doubt=False, real=launch.still_there):
                if one == str(path) and left[0]:
                    left[0] -= 1
                    return False
                return real(fd, one, doubt)
            with self.subTest(path.name), mock.patch.object(launch, "still_there", still_there):
                self.assertIsNone(launch.keep_locks())
                self.assertEqual(left, [0])
        self.guarded()

    @unittest.skipUnless(POSIX, "links")
    def test_no_game_runs(self):
        """Then a slot led elsewhere is the next start's matter."""
        other = self.folder("other")
        self.start()
        self.end_games()
        (self.game / "SAVE02.SAV").symlink_to(other / "SAVE01.SAV")
        self.assertIsNone(launch.keep_locks())
        self.assertEqual(list(folderlock._HELD), [str(self.lock)])

    @unittest.skipUnless(hasattr(os, "link"), "hard links")
    def test_a_save_joined_as_another_is_waited_for(self):
        os.link(self.game / "SAVE01.SAV", self.root / "one")
        (self.game / "SAVE02.SAV").write_bytes(b"GFFI two")

        def finished(path, real=ownsaves.finished):
            if not (self.root / "two").exists():
                os.link(self.game / "SAVE02.SAV", self.root / "two")
            return real(path)
        with mock.patch.object(ownsaves, "finished", finished), mock.patch.object(look, "names", lambda folder, real=look.names:
                                                                               sorted(real(folder) or (), reverse=True)):
            self.start()
        self.assertEqual([(self.game / name).stat().st_nlink for name in ("SAVE01.SAV", "SAVE02.SAV")], [1, 1])

    def test_saves_that_are_joined_again_and_again(self):
        os.link(self.game / "SAVE01.SAV", self.root / "one")
        with mock.patch.object(folderlock, "_part", lambda path: None), self.assertRaisesRegex(launch.LaunchError, "keeps joining"):
            self.start()
        self.assertEqual(self.games, [])

    @unittest.skipUnless(POSIX, "links")
    def test_a_cloud_saves_that_leads_nowhere(self):
        (self.game / "cloud_saves").symlink_to(self.root / "drive")
        with self.assertRaisesRegex(launch.GameBusy, "cloud_saves leads to .*drive, which isn't there now"):
            self.start()

    def test_the_same_folder_by_another_way(self):
        """A second mount of it: this Loader was in its own way."""
        real = folderlock.look.real
        alias = str(self.root / "alias")
        (self.root / "alias").mkdir()

        def still_there(fd, path, doubt=False, real=launch.still_there):
            return real(fd, path.replace(alias, str(self.game)), doubt)

        def take(path, *args, real=launch.take_lock):
            return real(path.replace(alias, str(self.game)), *args)
        with mock.patch.object(folderlock, "_led_to", lambda path: alias), mock.patch.object(launch, "still_there", still_there), \
                mock.patch.object(launch, "take_lock", take):
            self.start()
            self.assertEqual(list(folderlock._HELD), [str(self.lock)])
            self.end_games()
            launch.release_game()
            with folderlock.held([str(self.game)], "a change"):
                self.assertEqual(list(folderlock._HELD), [str(self.lock)])
        self.assertEqual(real(str(self.game)), str(self.game))

    def test_a_drive_that_says_every_file_is_locked(self):
        """The message named this Loader or nobody, and no way out."""
        with mock.patch.object(launch, "_lock_file", lambda fd: False), \
                self.assertRaisesRegex(launch.GameBusy, "lets no program lock a file.*this computer's own disk"):
            self.start()


class Looks(unittest.TestCase):
    """look.py: "not there" is said by the system, twice; anything else is an OSError."""

    def test_nothing_that_hides_a_failure(self):
        """os.path's questions and glob say "no" to any error: the locks ask look.py alone."""
        for module in (folderlock, look):
            tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
            used = {n.attr if isinstance(n, ast.Attribute) else n.id for n in ast.walk(tree) if isinstance(n, (ast.Attribute, ast.Name))}
            self.assertFalse(used & {"exists", "lexists", "isfile", "isdir", "islink", "glob", "is_file", "is_dir", "is_symlink"})

    def test_each_look(self):
        root = Path(HERE)
        self.assertIsNone(look.itself(str(root / "nothing")))
        self.assertIsNone(look.found(str(root / "nothing")))
        self.assertIsNone(look.names(str(root / "nothing")))
        self.assertEqual((look.is_folder(str(root)), look.is_folder(str(root / "nothing")), look.is_link(str(root))), (True, False, False))
        self.assertIn("dsloader", look.names(str(root)))
        self.assertEqual(look.real(str(root)), os.path.realpath(root))

    def test_a_failure_of_a_moments(self):
        here = str(HERE)
        for ask, name in ((look.itself, "lstat"), (look.found, "stat"), (look.names, "listdir")):
            with once(os, name, OSError(errno.ENOENT, "gone")):
                self.assertIsNotNone(ask(here))
            for code in (errno.EIO, errno.EACCES):
                with once(os, name, OSError(code, "no")), self.assertRaises(OSError):
                    ask(here)
        with once(os, "stat", OSError(errno.EACCES, "no")):
            self.assertIsNotNone(look.found(here, denied=True))


if __name__ == "__main__":
    unittest.main()
