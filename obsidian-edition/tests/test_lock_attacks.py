"""Faults that two attacks on the locks found (2026-12-26), each in the state of the player's folders that shows it. The
promises they are about: DEVELOPMENT-INTERNALS.md, "What a lock promises"; their own tests are test_lock_promise.py's."""

import ast
import contextlib
import errno
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_lock_promise import HERE, POSIX, ROOT, SLEEP, Locks, another_account, disk, follow_in  # noqa: E402
from test_ravsheet import gff_file  # noqa: E402

from dsloader import folderlock, gamereports, gff, launch, look, namedsaves, ownsaves, process, quicksave, ravager  # noqa: E402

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
                mock.patch.object(folderlock, "_take", lambda path, what, game=None, real=folderlock._take:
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
            follow_in(self.game, self.games[0].pid, "the Loader's window")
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
        self.assertGreater(at, 10)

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
        for name, call in (("viewer.py", "launch.keep_locks()"), ("__main__.py", "with locks_kept("), ("__main__.py", "launch.locks_kept(")):
            self.assertIn(call, Path(HERE, "dsloader", name).read_text(encoding="utf-8"))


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

        def take(path, what, game=None, real=folderlock._take):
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
        follow_in(self.game, self.games[0].pid, "the Loader's window")
        self.assertEqual(json.loads(self.lock.read_text())["game"]["pid"], self.games[0].pid)

    def test_following_a_game_of_nobodys(self):
        """The lock file there names no game: it isn't kept."""
        self.lock.touch()
        folderlock.follow(os.getpid(), "the Loader's window")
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
                            self.assertIn("couldn't write that down", launch.keep_locks())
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
                self.assertRaisesRegex(launch.GameBusy, "let any program lock a file.*this computer's own disk"):
            self.start()


class TheFourthAttack(Attack):
    """Round five of the review."""

    guarded = TheThirdAttack.guarded
    no_locks = TheThirdAttack.no_locks
    written_over = TheThirdAttack.written_over

    def setUp(self):
        super().setUp()
        self.patch(launch, "KEEP_SECONDS", 0)

    def wait(self, until, seconds=20):
        end = time.monotonic() + seconds
        while not until() and time.monotonic() < end:
            time.sleep(0.01)
        self.assertTrue(until())

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_looked_after_whatever_the_command_waits_for(self):
        self.patch(launch, "KEEP_SECONDS", 0.02)
        told = []
        self.start()
        with launch.locks_kept(told.append):
            self.lock.unlink()
            self.wait(self.lock.exists)
            with mock.patch.object(folderlock, "keep", side_effect=[ValueError("odd"), ["lost"], ["lost"]] + [[]] * 9999), \
                    contextlib.redirect_stdout(None):
                self.wait(lambda: told)
        self.assertEqual(told, ["lost"])
        self.assertNotIn("locks", [thread.name for thread in threading.enumerate()])
        self.guarded()

    def test_not_while_a_save_is_being_changed(self):
        """The look comes from another thread: it lets the change have the locks to itself, and doesn't wait."""
        self.start()
        with folderlock.asked(str(self.game), "a change"), mock.patch.object(folderlock, "keep") as keep:
            looking = threading.Thread(target=launch.keep_locks)
            looking.start()
            looking.join(20)
            self.assertFalse(looking.is_alive() or keep.called)
            launch.keep_locks()
            self.assertTrue(keep.called)

    @unittest.skipUnless(POSIX, "a script as the game")
    def test_play_shows_what_was_lost(self):
        """And while it waits for the game's memory, or for a click: it only wrote a line in play.log."""
        from dsloader import __main__ as commands
        self.patch(launch, "KEEP_SECONDS", 0.02)
        self.patch(launch, "HERE", str(self.root))
        boxes, tells = [], []

        def connect(args):
            if not boxes:
                self.lock.unlink(missing_ok=True)
                self.wait(lambda: self.lock.exists() or boxes)
            else:
                self.games[0].kill()
            raise commands.CliError("no memory yet")

        def keep(real=folderlock.keep):
            return real() + (["lost for good"] if tells else [])
        with mock.patch.object(commands, "connect", connect), mock.patch.object(commands, "_box", lambda *a: boxes.append(a)), \
                mock.patch.object(commands, "_game_dir", lambda args: str(self.game)), mock.patch.object(folderlock, "keep", keep), \
                mock.patch.object(commands, "_ravager_dir", lambda args: None), \
                mock.patch("dsloader.bothgames.go_on", lambda *a: True), mock.patch("dsloader.oldrecompiled.go_on", lambda *a: True), \
                mock.patch.object(launch, "left_out_line", lambda: tells.append(1)), \
                mock.patch.object(gamereports, "write_crash_report", side_effect=OSError(5, "no")), \
                mock.patch.object(gamereports, "game_end_note", lambda: None), mock.patch("tkinter.Tk", side_effect=RuntimeError), \
                contextlib.redirect_stdout(None):
            commands.cmd_play(types.SimpleNamespace(area_test=None))
        self.assertEqual(boxes, [("Shattered Lands (no Loader window)", "lost for good")])
        self.assertIn("lost for good", (self.root / "play.log").read_text())
        self.assertFalse(launch.holds_game())

    def test_the_box_keeps_nobody_waiting(self):
        from dsloader import __main__ as commands
        out = io.StringIO()
        self.patch(commands, "BOXES", {})
        with mock.patch.object(subprocess, "Popen", side_effect=OSError(5, "no")) as run, contextlib.redirect_stdout(out):
            commands._box("title", "text")
        self.assertEqual((run.call_args[0][0][-2:], out.getvalue()), (["title", "text"], "text\n"))
        compile(run.call_args[0][0][2], "box", "exec")

    def test_the_held_locks_are_changed_by_one_at_a_time(self):
        for change, args in ((folderlock.hold, (str(self.game), "x")), (folderlock.ready, (str(self.game), False)), (folderlock.may_run, ()),
                             (folderlock.not_run, ()), (folderlock.note, (1, "x")), (folderlock.keep, ()), (folderlock.follow, (1, "x")),
                             (folderlock.release, ()), (launch.hold_game, ("x",)), (launch.note_game, (1, "x")), (launch.release_game, ())):
            def run(change=change, args=args):
                with contextlib.suppress(launch.LaunchError):
                    change(*args)
            with self.subTest(change.__name__):
                changing = threading.Thread(target=run)
                with folderlock.BUSY:
                    changing.start()
                    changing.join(0.05)
                    self.assertTrue(changing.is_alive())
                changing.join(20)
                self.assertFalse(changing.is_alive())
        launch.release_game()

    def test_play_stopped_by_an_error_looks_no_more(self):
        from dsloader import __main__ as commands
        self.patch(launch, "HERE", str(self.root))
        with mock.patch.object(commands, "_game_dir", lambda args: str(self.game)), mock.patch.object(commands, "_ravager_dir", lambda args: None), \
                mock.patch("dsloader.bothgames.go_on", lambda *a: True), mock.patch("dsloader.oldrecompiled.go_on", lambda *a: True), \
                mock.patch.object(launch, "left_out_line", side_effect=ValueError("odd")), \
                mock.patch("tkinter.Tk", side_effect=RuntimeError), contextlib.redirect_stdout(None):
            self.assertEqual(commands.cmd_play(types.SimpleNamespace(area_test=None)), 1)
        self.assertIn("ValueError: odd", (self.root / "play.log").read_text())
        self.assertNotIn("locks", [thread.name for thread in threading.enumerate()])

    @unittest.skipUnless(LINUX, "containers")
    def test_a_loader_elsewhere_that_was_killed(self):
        """On a drive that can't lock files only its words are left: they name a number of its container's."""
        self.no_locks()
        self.patch(folderlock, "_space", lambda: "pid:[1]")
        self.start()
        self.end_games()
        self.die()
        for _, lock, alone in self.each_lock():
            said = lock.read_text().replace("pid:[1]", "pid:[2]")
            lock.write_text(said)
            with self.subTest(lock.name), alone:
                with self.assertRaises(launch.GameBusy) as refused:
                    self.start()
                self.assertIn(f"already started or followed by the Loader (process {os.getpid()})", str(refused.exception))
                self.assertIn(f"move {lock} to another place", str(refused.exception))
                self.assertEqual(lock.read_text(), said)
            launch.release_game()

    def test_no_way_out_named_where_the_lock_itself_is_held(self):
        """Or where the game is known to run."""
        self.other(mod=self.mod)
        for elsewhere in (False, True):
            for _, lock, alone in self.each_lock():
                with self.subTest(lock.name, elsewhere=elsewhere), alone, mock.patch.object(folderlock, "elsewhere", lambda began: elsewhere), \
                        self.assertRaises(launch.GameBusy) as refused:
                    self.start()
                self.assertNotIn("to another place", str(refused.exception))
                launch.release_game()

    def test_no_way_out_named_where_the_game_is_known_to_run(self):
        self.start()
        launch.release_game()
        for _, lock, alone in self.each_lock():
            with self.subTest(lock.name), alone, self.assertRaises(launch.GameBusy) as refused:
                self.start()
            self.assertNotIn("to another place", str(refused.exception))
            launch.release_game()

    def test_what_a_refusal_says_of_a_game_whose_start_is_unknown(self):
        with mock.patch.object(folderlock, "began", lambda pid: ""):
            self.start()
        launch.release_game()
        for _, lock, alone in self.each_lock():
            with self.subTest(lock.name), alone, self.assertRaisesRegex(launch.GameBusy, f"another program, move {re.escape(str(lock))}"):
                self.start()

    def test_anothers_words_are_not_emptied(self):
        """On a drive that can't lock files: the Loader it wrote over is refused, and let go of that one's file."""
        self.no_locks()
        for running in (False, True):
            with self.subTest(running=running):
                self.start()
                if not running:
                    self.end_games()
                self.written_over()
                said = [self.lock.read_bytes(), self.mod.read_bytes()]
                launch.release_game()
                self.assertEqual([self.lock.read_bytes(), self.mod.read_bytes()], said)
                self.end_games()
                for path in (self.lock, self.mod):
                    path.write_bytes(b"")

    def test_our_own_words_are_emptied_there(self):
        self.no_locks()
        with mock.patch.object(launch, "_launch", side_effect=launch.LaunchError("no")), self.assertRaises(launch.LaunchError):
            self.start()
        self.assertEqual((self.lock.read_bytes(), self.mod.read_bytes()), (b"", b""))
        with mock.patch.object(subprocess, "Popen", side_effect=OSError(5, "no")), self.assertRaises(OSError):
            self.start()  # (after the mark was on it)
        self.assertEqual((self.lock.read_bytes(), self.mod.read_bytes()), (b"", b""))

    def test_written_over_while_the_game_runs(self):
        """There the player is told; once the other has gone, the game is written down again."""
        self.no_locks()
        self.start()
        ours = [self.lock.read_bytes(), self.mod.read_bytes()]
        self.written_over()
        said = [self.lock.read_bytes(), self.mod.read_bytes()]
        self.assertEqual(launch.keep_locks().count(f"process {os.getppid()}"), 2)
        self.assertEqual([self.lock.read_bytes(), self.mod.read_bytes()], said)
        for path in (self.lock, self.mod):
            path.write_bytes(b"")
        self.assertIsNone(launch.keep_locks())
        self.assertEqual([self.lock.read_bytes(), self.mod.read_bytes()], ours)

    def test_another_game_written_there(self):
        self.no_locks()
        self.start()
        game = subprocess.Popen(SLEEP)
        when = folderlock.began(game.pid)
        self.lock.write_text(json.dumps({"loader": None, "what": "x", "folder": "y", "game": {"pid": game.pid, "began": when, "program": "x"}}))
        self.mod.write_text(f"0 x\ngame {game.pid} x\nbegan {when}\nholder \n")
        self.assertEqual(launch.keep_locks().count(f"process {game.pid}"), 2)
        game.kill()
        game.wait()
        self.assertIsNone(launch.keep_locks())
        self.guarded()

    def test_a_lock_file_another_program_wrote_in(self):
        """In place, the lock on it held all the while: an older one's bytes, none, or something of its own."""
        old = {self.lock: b'{"loader": null, "what": "x", "folder": "y", "game": null}', self.mod: b"1 the Loader\nholder \n"}
        for bytes_, left in ((b"", False), (b"\0" * 4096, False), (None, False), (b"notes", True)):
            for look in (True, False):
                with self.subTest(bytes_=bytes_, look=look):
                    self.start()
                    pid = str(self.games[0].pid)
                    for path in old:
                        path.write_bytes(old[path] if bytes_ is None else bytes_)
                    if look:
                        said = launch.keep_locks()
                        self.assertEqual((said or "").count("Another program wrote in"), 2 * left)
                    launch.release_game()
                    for path in old:
                        self.assertEqual((pid in path.read_text(), path.read_bytes() == b"notes"), (not left, left))
                    for _, lock, alone in self.each_lock():
                        with alone, self.assertRaises(launch.GameBusy):
                            self.start()
                        launch.release_game()
                    self.end_games()
                    for path in old:
                        path.unlink()

    @unittest.skipUnless(POSIX, "links")
    def test_a_slot_led_elsewhere_once_the_loader_was_opened_again(self):
        other = self.folder("other")
        self.start()
        pid = self.games[0].pid
        launch.release_game()
        launch.hold_game("the Loader's window")
        follow_in(self.game, pid, "the Loader's window")
        (self.game / "SAVE02.SAV").symlink_to(other / "SAVE01.SAV")
        self.assertIsNone(launch.keep_locks())
        self.assertIn(str(pid), (other / folderlock.NAME).read_text())

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_a_lock_taken_anew_names_the_game_at_once(self):
        """Or is marked: the Loader may be killed after any write."""
        for lock in (self.lock, self.mod):
            for good in range(12):
                with self.subTest(lock=lock.name, good=good):
                    self.start()
                    lock.unlink()
                    with disk(good, 0, errno.EIO) as failed:
                        said = launch.keep_locks()
                    if said:
                        self.assertIn("couldn't write that down", said)
                        self.assertNotIn(b'"game": null', lock.read_bytes())
                        self.assertEqual(launch.RECOVERED, [])  # (told here, not once more at a later start)
                    if good % 2:
                        self.assertIsNone(launch.keep_locks())
                        self.assertIn(str(self.games[0].pid), lock.read_text())
                    self.die()
                    if good or good % 2:
                        for path, alone in ((path, alone) for _, path, alone in self.each_lock() if path == lock):
                            with alone, self.assertRaises(launch.GameBusy):
                                self.start()
                    self.end_games()
                    self.die()
                    for path in (self.lock, self.mod):
                        path.unlink()
                    launch.RECOVERED.clear()
            self.assertFalse(said)

    def test_a_game_not_written_down_at_its_start_is_tried_again(self):
        self.start()
        for held in (launch._HELD, folderlock._HELD[str(self.lock)]):
            launch.unsure_lock(held["fd"])
            held["said"] = None
        lines = [launch.unrecorded_line(str(path)) for path in (self.lock, self.mod)]
        launch.RECOVERED[:] = lines  # (told as the start was through)
        with mock.patch.object(launch, "write_lock", side_effect=OSError(errno.EIO, "no")):
            self.assertIsNone(launch.keep_locks())
        self.assertIsNone(launch.keep_locks())
        self.assertEqual(launch.RECOVERED, [])
        self.guarded()

    @unittest.skipUnless(POSIX, "Windows deletes no open file")
    def test_a_file_in_its_place_that_cannot_be_opened(self):
        """Another account's, put there by a restore: it was taken for this Loader's own that can't be read for a while."""
        self.start()
        for lock in (self.lock, self.mod):
            lock.rename(self.root / "ours")
            lock.touch()

            def opened(path, flags, *args, real=os.open, lock=lock):
                if str(path) == str(lock):
                    raise PermissionError(errno.EACCES, "no")
                return real(path, flags, *args)
            with self.subTest(lock.name):
                with mock.patch.object(os, "open", opened):
                    self.assertIn(str(lock), launch.keep_locks())
                (self.root / "ours").replace(lock)
                with mock.patch.object(os, "open", opened):
                    self.assertIsNone(launch.keep_locks())
        self.guarded()

    def test_whether_a_file_that_cannot_be_opened_is_ours(self):
        """In doubt as asked: a start counts on what it sees alone, and a drive that numbers no files says nothing."""
        self.start()
        fd, nothing = launch._HELD["fd"], types.SimpleNamespace(st_ino=0, st_dev=0)
        with mock.patch.object(launch, "_open_lock", side_effect=PermissionError(errno.EACCES, "no")):
            self.assertEqual([launch.still_there(fd, str(self.mod), doubt) for doubt in (True, False)], [True, False])
            with mock.patch.object(look, "itself", lambda path: nothing):
                self.assertEqual([launch.still_there(fd, str(self.mod), doubt) for doubt in (True, False)], [True, False])

    def test_one_not_written_down_is_written_though_it_cannot_be_read(self):
        self.start()
        for held in (launch._HELD, folderlock._HELD[str(self.lock)]):
            launch.unsure_lock(held["fd"])
            held["said"] = None
        with mock.patch.object(launch, "_lock_said", side_effect=OSError(errno.EIO, "no")):
            self.assertIsNone(launch.keep_locks())
        for path in (self.lock, self.mod):
            self.assertIn(str(self.games[0].pid), path.read_text())
            self.assertFalse(path.read_text().startswith("?"))

    def test_anothers_words_where_the_system_has_our_lock(self):
        """Old ones, that a program put back: they count for nothing."""
        self.start()
        ours = [self.lock.read_bytes(), self.mod.read_bytes()]
        self.written_over()
        self.assertIsNone(launch.keep_locks())
        self.assertEqual([self.lock.read_bytes(), self.mod.read_bytes()], ours)

    def test_when_it_began_is_not_lost_to_a_later_look(self):
        pid = self.start().pid
        began = folderlock.began(pid)
        with mock.patch.object(folderlock, "began", lambda pid: ""):
            folderlock.note(pid, "x")
            launch.note_game(pid, "x")
        self.assertEqual([launch._HELD["began"], folderlock._HELD[str(self.lock)]["game"]["began"]], [began, began])

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_the_mod_folder_away_for_a_while(self):
        """On a drive that is off for a moment: nothing to tell, and it is looked at again."""
        mod, away = self.root / "mod", self.root / "away"
        mod.mkdir()
        self.mod = mod / "game.lock"
        self.patch(launch, "GAME_LOCK", str(self.mod))
        self.start()
        mod.rename(away)
        self.assertIsNone(launch.keep_locks())
        away.rename(mod)
        self.assertIsNone(launch.keep_locks())
        self.assertTrue(launch.still_there(launch._HELD["fd"], str(self.mod)))

    @unittest.skipUnless(POSIX, "links")
    def test_a_slot_led_where_nobody_can_write(self):
        """No game changes a save there: there is nothing to guard, and nothing to tell."""
        other = self.folder("other")
        self.start()
        (other / "SAVE01.SAV").chmod(0o444)
        other.chmod(0o555)
        (self.game / "SAVE02.SAV").symlink_to(other / "SAVE01.SAV")
        with another_account():
            self.assertIsNone(launch.keep_locks())
        self.assertFalse((other / folderlock.NAME).exists())

    def test_the_folder_whose_saves_are_joined_is_named(self):
        (self.game / "cloud_saves").mkdir()
        os.link(self.game / "SAVE01.SAV", self.root / "one")
        with mock.patch.object(folderlock, "_part", lambda path: None), self.assertRaises(launch.LaunchError) as refused:
            self.start()
        self.assertIn(f"in {self.game} with", str(refused.exception))


class TheFifthAttack(Attack):
    """Round six of the review."""

    guarded = TheThirdAttack.guarded

    def setUp(self):
        super().setUp()
        self.patch(launch, "KEEP_SECONDS", 0)

    def script(self):
        """(a script that waits for the emulator it started, noted as the game; the emulator's number)."""
        starts = "import subprocess, sys; game = subprocess.Popen(%r); print(game.pid, flush=True); game.wait()" % (SLEEP,)
        self.patch(launch, "_launch", lambda *a: (launch._run([sys.executable, "-c", starts], stdout=subprocess.PIPE, text=True), None))
        emulator = int(self.start().stdout.readline())

        def end():
            with contextlib.suppress(OSError):
                os.kill(emulator, 9)
        self.addCleanup(end)
        return emulator

    def test_an_emulator_that_a_script_started(self):
        emulator = self.script()
        self.assertEqual(process.parents(emulator)[:2], [self.games[0].pid, os.getpid()])
        self.assertEqual(process.parents(0), [])
        launch.release_game()
        launch.hold_game("the Loader's window")
        folderlock.follow(emulator, "the Loader's window")  # (its command line says nothing: by its parent)
        self.assertEqual(folderlock.PLAYED, {str(self.game): [str(self.game)]})
        self.guarded()

    def test_an_emulator_that_a_script_started_and_another_loader_follows(self):
        emulator = self.script()
        launch.release_game()
        self.follower([str(self.game)], self.games[0].pid)
        with self.assertRaisesRegex(launch.GameBusy, "the other Loader"):
            follow_in(self.game, emulator, "the Loader's window")

    def follower(self, folders, pid):
        """Another Loader that follows the game PID, for as long as this test runs."""
        code = ("import sys; sys.path.insert(0, sys.argv[1]); from dsloader import folderlock\n"
                "from dsloader import process\nprocess.arguments = lambda pid: ['dsun', *sys.argv[3:]]\n"
                "folderlock.follow(int(sys.argv[2]), 'the other Loader'); print(len(folderlock._HELD), flush=True); sys.stdin.read()")
        proc = subprocess.Popen([sys.executable, "-c", code, HERE, str(pid), *folders], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.assertEqual(proc.stdout.readline().strip(), "1")

    def test_a_parent_that_cannot_be_told(self):
        for why in (OSError(errno.EIO, "no"), process.ProcessError("no"), ValueError("no"), IndexError()):
            with mock.patch.object(process, "_parent", side_effect=why):
                self.assertEqual(process.parents(os.getpid()), [])
        with mock.patch.object(process, "_parent", {7: 8, 8: 9, 9: 7}.get):
            self.assertEqual(process.parents(7), [8, 9])

    def test_a_second_game_followed_once_the_first_has_ended(self):
        """By dicelog, left open: another Loader has that one, or its own folder's let go."""
        second = self.folder("second")
        for theirs in (True, False):
            with self.subTest(theirs=theirs):
                launch.release_game()
                first = subprocess.Popen(SLEEP)
                launch.hold_game("the dicelog command")
                folderlock.hold(str(self.game), "the Loader")
                folderlock.note(first.pid, "x")
                first.kill()
                first.wait()
                if theirs:
                    other, pid = self.other(folder=second)
                    with self.assertRaisesRegex(launch.GameBusy, "already started or followed by the other Loader"):
                        follow_in(second, pid, "the dicelog command")
                    self.assertEqual(launch.keep_locks(), None)
                    os.kill(pid, 9)
                    other.communicate("")
                    continue
                launch.release_game()
                launch.hold_game("the Loader's window")
                follow_in(second, self.running_in(second), "the dicelog command")
                self.assertEqual(list(folderlock._HELD), [str(second / folderlock.NAME)])
                self.assertEqual(list(folderlock.PLAYED), [str(second)])

    def running_in(self, folder):
        """The number of a game that runs in FOLDER, its Loader closed; the game before it, ended, still held here."""
        held, played = dict(folderlock._HELD), dict(folderlock.PLAYED)
        folderlock._HELD.clear()
        folderlock.hold(str(folder), "the Loader")
        game = subprocess.Popen(SLEEP)
        folderlock.note(game.pid, "x")
        folderlock.release()
        ended = subprocess.Popen(SLEEP)
        folderlock.hold(str(self.game), "the Loader")
        folderlock.note(ended.pid, "x")
        ended.kill()
        ended.wait()
        self.assertFalse(held or played)
        return game.pid

    def test_each_games_new_links_get_its_own_number(self):
        """One Loader, two games: a folder led to since gets the lock of the game that is led there."""
        if not POSIX:
            self.skipTest("links")
        second, linked = self.folder("second"), self.folder("linked")
        self.start()
        game = subprocess.Popen(SLEEP)
        folderlock._get(str(second / folderlock.NAME), "x")["game"] = {"pid": game.pid, "began": folderlock.began(game.pid), "program": "x"}
        folderlock.PLAYED[str(second)] = [str(second)]
        (second / "SAVE02.SAV").symlink_to(linked / "SAVE01.SAV")
        self.assertIsNone(launch.keep_locks())
        self.assertEqual(json.loads((linked / folderlock.NAME).read_text())["game"]["pid"], game.pid)

    @unittest.skipUnless(POSIX, "links")
    def test_one_folder_or_slot_that_cannot_be_looked_into(self):
        """Hides no other's new link."""
        (self.game / "cloud_saves").mkdir()
        (self.game / "cloud_saves" / "SAVE03.SAV").write_bytes(b"GFFI")
        for n, name in enumerate(("cloud_saves", "SAVE00.SAV", str(self.game))):
            with self.subTest(name):
                linked, real, real_led = self.folder(f"linked{n}"), look.names, folderlock._led_to
                self.start()
                (self.game / "SAVE00.SAV").symlink_to(self.root / "nowhere")
                slot = self.game / ("cloud_saves" if name == str(self.game) else "") / "SAVE02.SAV"
                slot.symlink_to(linked / "SAVE01.SAV")

                def names(folder):
                    if folder.endswith(name):
                        raise PermissionError(errno.EACCES, "no")
                    return sorted(real(folder) or ())

                def led_to(path):
                    if path.endswith(name):
                        raise OSError(errno.EIO, "no")
                    return real_led(path)
                with mock.patch.object(look, "names", names), mock.patch.object(folderlock, "_led_to", led_to):
                    self.assertIsNone(launch.keep_locks())
                    self.assertIn(str(linked / folderlock.NAME), folderlock._HELD)
                    with mock.patch.object(folderlock, "_take", lambda *a: None):
                        folderlock._drop(str(linked / folderlock.NAME))
                        self.assertIn(str(linked), launch.keep_locks() or "")
                slot.unlink()
                (self.game / "SAVE00.SAV").unlink()
                self.end_games()
                launch.release_game()

    def test_told_whatever_the_output_is(self):
        """The box comes first, and a line that can't be printed ends nothing."""
        from dsloader import __main__ as commands
        text = "K\u00e4se-\u0418 \udce9"
        closed = io.StringIO()
        closed.close()
        full = mock.Mock(write=mock.Mock(side_effect=OSError(errno.ENOSPC, "no")))
        narrow = io.TextIOWrapper(io.BytesIO(), "cp1252")
        for out in (closed, full, narrow):
            self.patch(commands, "BOXES", {})
            with mock.patch.object(subprocess, "Popen", side_effect=ValueError("no")), contextlib.redirect_stdout(out):
                commands._box("title", text)
        narrow.flush()
        self.assertEqual(narrow.buffer.getvalue().split(), rb"K\xe4se-\u0418 \udce9".split())
        with mock.patch.object(subprocess, "Popen") as run, contextlib.redirect_stdout(closed):
            commands._box("title", text)
        self.assertEqual(run.call_args[0][0][-1], "K\u00e4se-\u0418 \\udce9")

    def test_the_look_goes_on_where_nothing_can_be_printed(self):
        self.patch(launch, "KEEP_SECONDS", 0.02)
        told, closed = [], io.StringIO()
        closed.close()
        self.start()
        with contextlib.redirect_stdout(closed), mock.patch.object(folderlock, "keep", side_effect=[ValueError("odd"), ["lost"]] + [[]] * 9999), \
                launch.locks_kept(told.append):
            end = time.monotonic() + 20
            while not told and time.monotonic() < end:
                time.sleep(0.01)
        self.assertEqual(told, ["lost"])

    def test_dicelog_says_it_in_any_letters(self):
        from dsloader import __main__ as commands
        with mock.patch.object(launch, "locks_kept", return_value=contextlib.nullcontext()) as kept, mock.patch.object(commands, "_follow"):
            commands.cmd_dicelog(None)
        kept.assert_called_once_with(launch.say)

    def test_one_box_for_one_text(self):
        from dsloader import __main__ as commands
        self.patch(commands, "BOXES", {})
        box = mock.Mock(**{"poll.return_value": None})
        with mock.patch.object(subprocess, "Popen", return_value=box) as run:
            commands._box("title", "lost")
            commands._box("title", "lost")
            commands._box("title", "another")
            self.assertEqual(run.call_count, 2)
            box.poll.return_value = 0  # (clicked away)
            commands._box("title", "lost")
        self.assertEqual(run.call_count, 3)

    @unittest.skipUnless(LINUX, "names that are no text")
    def test_a_game_folder_whose_name_is_no_text(self):
        """play ended as the game started; so did a report and a saved log."""
        game = self.root / os.fsdecode(b"game-\xe9")
        self.game.rename(game)
        self.game, self.lock = game, game / folderlock.NAME
        self.play()
        self.assertIn("game-\\udce9 in", (self.root / "play.log").read_text(encoding="utf-8"))
        report = gamereports.write_crash_report(str(game), 0, str(self.root / "reports"))
        self.assertIn("game-\\udce9", Path(report).read_text(encoding="utf-8"))

    def play(self, lines=(), mended=()):
        """`play` with a game that ends as its memory is asked for. The boxes it shows."""
        from dsloader import __main__ as commands
        self.patch(launch, "HERE", str(self.root))
        boxes = []

        def connect(args):
            self.games[0].kill()
            raise commands.CliError("no memory yet")

        def box(title, text, **kw):
            boxes.append(text)
            for line in mended:
                if line in launch.RECOVERED:
                    launch.RECOVERED.remove(line)
        tk = types.ModuleType("tkinter")
        tk.Tk, tk.messagebox = mock.Mock(), mock.Mock(showwarning=box)
        with mock.patch.object(commands, "connect", connect), mock.patch.object(commands, "_game_dir", lambda args: str(self.game)), \
                mock.patch.object(commands, "_ravager_dir", lambda args: None), mock.patch.dict(sys.modules, {"tkinter": tk}), \
                mock.patch("dsloader.bothgames.go_on", lambda *a: True), mock.patch("dsloader.oldrecompiled.go_on", lambda *a: True), \
                mock.patch.object(launch, "left_out_line", lambda: launch.RECOVERED.extend(lines)), \
                mock.patch.object(gamereports, "started_line", lambda folder, real=gamereports.started_line: launch.RECOVERED.extend(lines) or real(folder)), \
                mock.patch.object(gamereports, "write_crash_report", return_value="x"), mock.patch.object(gamereports, "game_end_note", lambda: None), \
                contextlib.redirect_stdout(None):
            commands.cmd_play(types.SimpleNamespace(area_test=None))
        return boxes[:-1]

    def test_every_line_told_though_one_is_mended_meanwhile(self):
        lines = ["first", "mended meanwhile", "last"]
        self.assertEqual(self.play(lines, ["first", "mended meanwhile"]), ["first", "last"])

    def test_the_next_games_loss_is_told_too(self):
        for again in ("a start", "another's game"):
            with self.subTest(again):
                self.start()
                said = self.lock.read_bytes()
                self.lock.write_bytes(b"notes")
                self.assertIn("Another program wrote in", launch.keep_locks())
                self.assertIsNone(launch.keep_locks())
                self.lock.write_bytes(said)
                pid = self.games[0].pid
                if again == "a start":
                    self.end_games()
                launch.release_game()
                if again == "a start":
                    self.start()
                else:
                    follow_in(self.game, pid, "x")
                self.lock.write_bytes(b"notes")
                self.assertIn("Another program wrote in", launch.keep_locks())
                self.end_games()
                launch.release_game()
                self.lock.unlink()

    def test_what_is_known_of_the_game_while_a_lock_is_taken_again(self):
        """By the thread that looks after it: another one asks which folder the game is in, and got none."""
        self.start()
        launch._HELD.update(folder=str(self.game), memory="a file")
        for ask in (lambda: launch.running_dir(False), launch.running_game, launch.memory_game):
            known, answers = ask(), []
            asking = threading.Thread(target=lambda: answers.append(ask()))
            with mock.patch.object(launch, "_lock_words", lambda path: ""):  # (the file is gone)
                with folderlock.BUSY:
                    held = dict(launch._HELD)
                    launch._HELD.clear()
                    asking.start()
                    asking.join(0.05)
                    launch._HELD.update(held)
                asking.join(20)
            self.assertEqual(answers, [known])
            self.assertTrue(known)

    def test_the_next_game_is_looked_at_at_once(self):
        """However far apart the looks at the last one were, where its lock couldn't be had."""
        self.start()
        self.lock.write_bytes(b"notes")
        for _ in range(4):
            launch.keep_locks()
        self.assertEqual(launch._slower, 8)
        self.patch(launch, "KEEP_SECONDS", 999)
        launch.look_anew()
        self.assertIn("Another program wrote in", launch.keep_locks())
        self.assertEqual(launch._slower, 2)

    def test_the_game_a_lock_file_names(self):
        """Its number may be another program's by now."""
        game = {"pid": os.getpid(), "began": folderlock.began(os.getpid()), "program": "x"}
        self.assertTrue(folderlock._names(game, [1, os.getpid()]))
        self.assertFalse(folderlock._names(game, [1]))
        self.assertFalse(folderlock._names({**game, "began": "1"}, [os.getpid()]))
        self.assertFalse(folderlock._names(None, [os.getpid()]))

    def test_a_script_that_has_ended(self):
        """The lock stays this Loader's: nobody can tell whether the game it follows is another one."""
        game = subprocess.Popen(SLEEP)
        folderlock.hold(str(self.game), "the Loader")
        ended = subprocess.Popen(SLEEP)
        folderlock.note(ended.pid, "x")
        ended.kill()
        ended.wait()
        follow_in(self.game, game.pid, "the Loader's window")
        self.assertTrue(folderlock._have(str(self.lock)))

    def test_a_link_that_cannot_be_told_stops_a_start(self):
        """Only the look while the game runs passes it by."""
        for name, where in (("names", look), ("_led_to", folderlock)):
            with mock.patch.object(where, name, side_effect=OSError(errno.EIO, "no")):
                with self.assertRaises(OSError):
                    folderlock._led_writable([str(self.game)], "x")
                self.assertFalse(folderlock._led_writable([str(self.game)], "x", seen=True))


class JoiningAGame(Attack):
    """Round seven of the review: a Loader that follows a game it didn't start."""

    guarded = TheThirdAttack.guarded

    def setUp(self):
        super().setUp()
        self.patch(launch, "KEEP_SECONDS", 0)

    def in_mod(self, name="mod", loader=None):
        """The mod folder NAME, as the one whose Loader this is from now on."""
        mod = self.root / name
        mod.mkdir(exist_ok=True)
        self.mod = mod / "game.lock"
        self.patch(launch, "GAME_LOCK", str(self.mod))
        self.patch(launch, "HERE", str(mod))
        return mod

    def follow(self, pid=None):
        launch.hold_game("the Loader's window")
        return folderlock.follow(pid or self.games[0].pid, "the Loader's window")

    def held(self):
        return sorted(os.path.dirname(path) for path in folderlock._HELD)

    def test_the_saves_lock_file_lost_while_no_loader_was_open(self):
        """The mod folder's still names the game and its folder."""
        old = json.dumps({"loader": None, "what": "x", "folder": "y", "game": {"pid": 1 << 30, "began": "1", "program": "x"}})
        for lost in (None, b"", b"\0" * 4096, old.encode()):
            with self.subTest(lost=lost):
                self.start()
                launch.release_game()
                self.lock.unlink()
                if lost is not None:
                    self.lock.write_bytes(lost)
                self.assertEqual(self.follow(), "")
                self.guarded()
                self.end_games()
                launch.release_game()

    def emulator(self, *said):
        """Started by the Loader of mod folder "theirs" on self.game, with the command line SAID; that Loader still open or not."""
        mine = self.mod
        self.in_mod("theirs")
        self.patch(launch, "_launch", lambda *a: (launch._run([*SLEEP, *said]), None))
        game = self.start()
        return game.pid, mine

    def test_a_game_of_another_mod_folder_in_another_copy(self):
        """Its command line names its configuration, or the folder it plays in."""
        theirs = self.root / "theirs"
        for said in (["-conf", "x.conf", "-conf", str(theirs / "dosbox_dicelog.conf"), "-noconsole"],
                     ["-conf", str(theirs / "dosbox-x" / "obsidian.conf")], ["--game", str(self.game), "--cd", str(theirs / "dos")]):
            with self.subTest(said=said):
                pid, _ = self.emulator(*said)
                self.in_mod("mine")
                launch._HELD.clear()
                words = self.lock.read_text()
                folderlock.release()
                self.lock.write_text(words.replace(f'"pid": {os.getpid()}', f'"pid": {os.getppid()}').replace(
                    folderlock.began(os.getpid()), folderlock.began(os.getppid())))
                self.no_locks()
                with self.assertRaisesRegex(launch.GameBusy, f"process {os.getppid()}"):  # (its Loader is open: on a drive
                    self.follow(pid)  # without locks, so that this process can stand for it)
                self.assertEqual(self.held(), [])
                launch.NO_LOCKS.clear()
                self.lock.write_bytes(b"")
                self.assertEqual(self.follow(pid), "")
                self.assertEqual(self.held(), [str(self.game)])
                self.assertEqual(launch.running_dir(False), str(self.game))  # (for the quick saves)
                self.assertIsNone(launch.keep_locks())
                self.end_games()
                self.assertIsNone(launch.running_dir(False))
                launch.release_game()
                self.assertEqual(folderlock.joined(), ("", ""))
                self.assertIsNone(folderlock._joined)

    no_locks = TheThirdAttack.no_locks

    def test_by_the_game_folder_alone(self):
        """No lock file names the game any more, but Dark Sun Recompiled's command line names the folder."""
        pid, _ = self.emulator("--game", str(self.game))
        launch.release_game()
        for path in (self.mod, self.lock):
            path.unlink()
        self.assertEqual(self.follow(pid), "")
        self.assertEqual(self.held(), [str(self.game)])
        game = json.loads(self.lock.read_text())["game"]
        self.assertEqual(game, {"pid": pid, "began": folderlock.began(pid), "program": os.path.basename(sys.executable)})

    def test_which_folder_and_program(self):
        """folderlock.played_from: what the quick saves ask, by a lock or the command line, and never by a guess."""
        pid, _ = self.emulator("-conf", str(self.root / "theirs" / "x.conf"))
        name = launch.DOSBOX
        self.assertEqual(folderlock.played_from(pid), (str(self.game), name))  # (its own game)
        launch.release_game()
        self.in_mod("mine")
        self.assertEqual(folderlock.played_from(pid), (str(self.game), name))
        theirs = self.root / "theirs" / "game.lock"
        theirs.rename(self.root / "away")
        self.assertIsNone(folderlock.played_from(pid))
        self.assertEqual(self.held(), [])
        with mock.patch.object(folderlock, "_playing", side_effect=launch.GameBusy("no")):
            self.assertIsNone(folderlock.played_from(pid))
            self.assertIsNone(launch.running_dir(False))
        (self.root / "away").rename(theirs)
        self.assertEqual(self.follow(pid), "")
        theirs.unlink()
        for path in (self.lock, self.root / "mine" / "game.lock"):
            path.write_bytes(b"")
        self.assertEqual((folderlock.played_from(pid), launch.running_dir(False)), ((str(self.game), name), str(self.game)))
        self.assertIsNone(folderlock.played_from(os.getppid()))
        self.assertIsNone(launch.running_dir(False, str(self.root / "none.lock")))  # (that mod folder's game was asked for)

    def test_another_game_of_a_mod_folder(self):
        """What its lock file says is of that game, not of the one that is followed, whose command line names its folder."""
        other = self.folder("other")
        self.start()
        launch.release_game()
        words = self.mod.read_bytes()
        by_hand = subprocess.Popen([*SLEEP, "--game", str(other), "--cd", str(self.root / "theirs" / "dos")])
        (self.root / "theirs").mkdir()
        (self.root / "theirs" / "game.lock").write_bytes(words)
        self.assertEqual(self.plays_in(by_hand.pid), str(other))
        by_hand = subprocess.Popen([*SLEEP, "-conf", str(self.root / "x.conf")])  # (a script that is no parent of it: one that asks
        self.assertEqual(self.plays_in(by_hand.pid), str(self.game))  # again and again whether it runs)
        self.in_mod("elsewhere").joinpath("game.lock").write_bytes(words)
        self.assertIsNone(folderlock.played_from(os.getppid()))
        self.assertEqual(self.plays_in(subprocess.Popen([*SLEEP, "--game", str(self.game), "--cd", str(self.root / "dos")]).pid),
                         str(self.game))

    def test_a_script_apart_from_its_emulator(self):
        """Dark Sun Recompiled started by it: the lock files name the script, and so does the one that follows."""
        pid = self.start().pid
        launch.release_game()
        emulator = subprocess.Popen([*SLEEP, "--game", str(self.game), "--cd", str(self.root / "dos")])
        self.assertEqual(self.follow(emulator.pid), "")
        self.assertEqual(json.loads(self.lock.read_text())["game"]["pid"], pid)

    def test_an_older_loaders_lock_where_the_command_line_says_the_folder(self):
        for whose in ("mine", "theirs"):
            with self.subTest(whose):
                pid, _ = self.emulator("--cd", str(self.root / "theirs" / "dos"), "--game", str(self.game))
                launch.release_game()
                if whose == "theirs":
                    self.in_mod("mine")
                theirs = self.root / "theirs" / "game.lock"
                theirs.write_text(f"0 x\ngame {pid} {launch.lock_game(str(theirs))[1]}\nholder \n")
                self.assertEqual(self.plays_in(pid), str(self.game))
                self.assertEqual(folderlock.played_from(pid), (str(self.game), "recompiled"))
                theirs.write_text(theirs.read_text().replace(launch.lock_game(str(theirs))[1], "dosbox.exe"))
                with mock.patch.object(launch, "game_alive", lambda pid, *a: process.process_running(pid)):
                    self.assertEqual(self.plays_in(pid), str(self.game))
                    self.assertIsNone(folderlock.played_from(pid))  # (whether it has cloud_saves mounted isn't said)
                self.end_games()
                self.lock.write_bytes(b"")

    def test_the_other_mod_folders_lock_cannot_be_read_now(self):
        """Or its Loader is just starting the game: asked again, and never "nothing says"."""
        pid, _ = self.emulator("-conf", str(self.root / "theirs" / "dosbox_dicelog.conf"))
        launch.release_game()
        theirs = self.mod
        self.in_mod("mine")
        real = open

        def failing(path, *args, **how):
            if path == str(theirs):
                raise OSError(errno.EIO, "no")
            return real(path, *args, **how)
        with mock.patch("builtins.open", failing), self.assertRaisesRegex(launch.GameBusy, "can't be read"):
            self.follow(pid)
        with mock.patch.object(look, "found", side_effect=OSError(errno.EIO, "no")), self.assertRaisesRegex(launch.GameBusy, "can't be read"):
            self.follow(pid)
        words = theirs.read_bytes()
        theirs.write_bytes(launch.UNSURE + words[1:])
        with self.assertRaisesRegex(launch.GameBusy, "unfinished"):
            self.follow(pid)
        self.assertIsNone(folderlock.played_from(pid))
        self.assertEqual(self.held(), [])
        theirs.write_bytes(words)
        self.assertEqual(self.follow(pid), "")

    @unittest.skipUnless(POSIX, "links")
    def test_a_game_whose_slot_leads_into_this_loaders_own(self):
        """Started by hand: refused, and this one's own game stays named."""
        other = self.folder("other")
        (other / "SAVE05.SAV").symlink_to(self.game / "SAVE01.SAV")
        self.start()
        words = self.lock.read_text()
        by_hand = subprocess.Popen([*SLEEP, "--game", str(other)])
        with self.assertRaisesRegex(launch.GameBusy, str(self.games[0].pid)):
            folderlock.follow(by_hand.pid, "the Loader's window")
        self.assertEqual((self.lock.read_text(), self.held()), (words, [str(self.game)]))

    def test_a_relative_name_on_the_command_line(self):
        """Relative to that process, not to this one."""
        pid, _ = self.emulator("-conf", os.path.join("theirs", "x.conf"))
        launch.release_game()
        self.in_mod("mine")
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(str(self.root))
        self.assertIsNone(folderlock.played_from(pid))

    def test_the_running_games_engine(self):
        """Where its saves are goes by the engine written down at the start, not by the next start's choice, nor by the name of the
        program: a script or a link may start DOSBox-X (round eight, L2)."""
        for recompiled, engine in ((False, launch.DOSBOX), (True, launch.RECOMPILED)):
            with self.subTest(engine), mock.patch.object(launch, "overlay_mounted", return_value=recompiled):
                self.in_mod("theirs")
                self.patch(launch, "_launch", lambda *a: (launch._run([*SLEEP, "-conf", str(self.root / "theirs" / "x.conf")], recompiled), None))
                pid = self.start().pid
                self.assertEqual(launch.saves_overlay({}), not recompiled)  # (its own)
                launch.release_game()
                self.assertEqual(launch.saves_overlay({}), not recompiled)  # (opened again, the game not followed yet)
                launch.hold_game("the Loader's window")
                launch.release_game()
                self.in_mod("mine")
                self.assertEqual(launch.saves_overlay({}), recompiled)
                self.assertEqual(self.follow(pid), "")
                self.assertEqual((launch.saves_overlay({}), folderlock.played_from(pid)), (not recompiled, (str(self.game), engine)))
                self.end_games()
                self.assertEqual(launch.saves_overlay({}), recompiled)
                launch.release_game()

    def saves_in(self, base):
        """This Loader opened from RecompLauncher, with its folder BASE for the saves; None: by hand."""
        env = {name: value for name, value in os.environ.items() if name != ownsaves.SAVES_ENV}
        patched = mock.patch.dict(os.environ, {**env, **({ownsaves.SAVES_ENV: str(base)} if base else {})}, clear=True)
        patched.start()
        self.addCleanup(patched.stop)

    def test_a_game_with_a_saves_folder_of_its_own(self):
        """RecompLauncher's, joined by a Loader opened by hand; and the other way round (round eight, L1). Before, two Loaders
        followed one game, and F5 looked for its slot in another folder than the game's."""
        base, other = self.root / "data", self.root / "other data"
        own = base / ownsaves.NAMES[0]
        for theirs, mine in ((base, None), (None, base), (base, other)):
            with self.subTest(theirs=theirs, mine=mine):
                saves = own if theirs else self.game
                self.in_mod("theirs")
                self.saves_in(theirs)
                self.patch(launch, "_launch", lambda *a: (launch._run([*SLEEP, "--game", str(self.game), "--cd", str(self.root / "theirs" / "dos")], True), None))
                self.patch(launch, "_starts_recompiled", lambda *a: True)
                pid = self.start().pid
                self.assertEqual(self.held(), [str(saves)])
                launch.release_game()
                self.in_mod("mine")
                self.saves_in(mine)
                self.assertEqual(self.follow(pid), "")
                self.assertEqual(self.held(), [str(saves)])
                self.assertEqual(namedsaves.saves_dir(str(self.game), overlay=launch.saves_overlay({})), str(saves))
                self.assertIsNone(launch.keep_locks())
                self.assertEqual(self.held(), [str(saves)])
                self.end_games()  # (its own next start again)
                self.assertEqual(ownsaves.folder(str(self.game)), str(mine / ownsaves.NAMES[0]) if mine else None)
                launch.release_game()

    def test_the_other_copys_saves_folder(self):
        """What the followed game was started with says nothing of another copy's saves."""
        copy = self.folder("copy")
        self.saves_in(self.root / "data")
        self.start()
        self.assertIsNone(ownsaves.folder(str(self.game)))  # (in DOSBox: it plays from the game's folder)
        self.assertEqual(ownsaves.folder(str(copy)), str(self.root / "data" / ownsaves.NAMES[0]))

    def test_the_engine_stays_written(self):
        """In a lock file made anew too; and it is that game's alone."""
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(str(self.root))
        self.saves_in("data")  # (a relative folder: another Loader has its own)
        self.patch(launch, "_launch", lambda *a: (launch._run(SLEEP, True), None))
        self.start()
        self.assertIn(f"\nengine recompiled {json.dumps(os.path.abspath('data'))}\n", self.mod.read_text())
        if POSIX:
            self.mod.unlink()
            self.assertIsNone(launch.keep_locks())
            self.assertIn("\nengine recompiled ", self.mod.read_text())
            (self.root / "link").symlink_to(self.game)
            self.assertEqual(ownsaves.folder(str(self.root / "link")), ownsaves.folder(str(self.game)))
            os.environ.pop(ownsaves.SAVES_ENV)
            self.assertIsNotNone(ownsaves.folder(str(self.root / "link")))
        launch.note_game(subprocess.Popen(SLEEP).pid, "x")
        self.assertNotIn("engine", self.mod.read_text())

    def test_a_loader_with_that_saves_folder_is_open(self):
        self.in_mod("theirs")
        self.saves_in(self.root / "data")
        self.patch(launch, "_launch", lambda *a: (launch._run([*SLEEP, "--cd", str(self.root / "theirs" / "dos")], True), None))
        self.patch(launch, "_starts_recompiled", lambda *a: True)
        pid = self.start().pid
        words, theirs = self.mod.read_bytes(), str(self.mod)
        code = ("import os, sys; sys.path.insert(0, sys.argv[1]); from dsloader import folderlock, launch\nlaunch.GAME_LOCK = sys.argv[2]\n"
                "try: folderlock.follow(int(sys.argv[3]), 'the other Loader'); print('follows')\nexcept launch.GameBusy as e: print(e)")
        env = {name: value for name, value in os.environ.items() if name != ownsaves.SAVES_ENV}
        (self.root / "mine").mkdir()
        said = subprocess.run([sys.executable, "-c", code, HERE, str(self.root / "mine" / "game.lock"), str(pid)], env=env, capture_output=True, text=True)
        self.assertIn("already started or followed by", said.stdout, said.stderr)
        self.assertEqual(Path(theirs).read_bytes(), words)

    def test_a_refused_join_changes_nothing(self):
        """The game followed before, or none, is what the saves' folder goes by."""
        pid, _ = self.emulator("-conf", str(self.root / "theirs" / "x.conf"))
        launch.release_game()
        self.in_mod("mine")
        with mock.patch.object(folderlock, "_get", side_effect=launch.GameBusy("no")), self.assertRaises(launch.GameBusy):
            self.follow(pid)
        self.assertIsNone(folderlock._joined)

    def test_dicelog_lets_an_ended_game_go(self):
        """Left open, it waits for the next game and holds nothing: any Loader may start it (round eight, L4), from its own mod
        folder too, and though the game ends some moments after its memory is gone (round nine, L1, L4)."""
        from dsloader import __main__ as commands, ravlog
        self.start()
        launch.release_game()
        looks = []

        def connect(args):
            looks.append((self.held(), launch.holds_game()))
            if len(looks) == 3:
                raise commands.CliError("No game is running.")
            if len(looks) == 4:
                raise KeyboardInterrupt
            return mock.Mock(**{"proc.pid": self.games[0].pid})

        def make(guest, **kw):
            looks.append((self.held(), launch.holds_game()))
            raise process.ProcessError("ended")
        with mock.patch.object(commands, "connect", connect), mock.patch.object(ravlog, "make", make), mock.patch.object(time, "sleep"), \
                contextlib.redirect_stdout(io.StringIO()), self.assertRaises(KeyboardInterrupt):
            commands.cmd_dicelog(mock.Mock(raw=False))
        self.assertEqual(looks, [([], False), ([str(self.game)], True), ([], False), ([], False)])

    def test_dicelog_where_the_games_folder_cannot_be_read(self):
        """A bare error (round eight, L5)."""
        from dsloader import __main__ as commands
        self.start()
        with mock.patch.object(commands, "connect", return_value=mock.Mock(**{"proc.pid": self.games[0].pid})), \
                mock.patch.object(folderlock, "follow", side_effect=OSError(5, "Input/output error")), \
                self.assertRaisesRegex(commands.CliError, "can't be read now"):
            commands.cmd_dicelog(mock.Mock(raw=False))
        self.assertEqual((self.held(), launch.holds_game()), ([], False))

    def test_a_game_that_2_21_7_started(self):
        """Its lock file says no folder and no engine, and it has its saves in its own folder: by that, not by what this Loader's
        next start would be (round nine, L2)."""
        for name, more, recompiled in (("dsun", "", True), ("dosbox.exe", "", False), ("dosbox-x", "memory /m\n", False), ("snap", "memory /m\n", False)):
            with self.subTest(name=name), contextlib.ExitStack() as patched:
                said = ["--game", str(self.game), "--cd", str(self.root / "theirs" / "dos")] if recompiled else \
                    ["-conf", str(self.root / "theirs" / "dosbox-x" / "obsidian.conf")]
                pid, _ = self.emulator(*said)
                launch.release_game()
                self.lock.unlink()
                self.mod.write_text(f"{os.getpid()} the Loader's window\ngame {pid} {name}\n{more}")
                self.saves_in(self.root / "data")
                patched.enter_context(mock.patch.object(launch, "recompiled_now", lambda settings: None if recompiled else "/x/dsun"))
                patched.enter_context(mock.patch.object(launch, "game_alive", lambda pid, *a: process.process_running(pid)))
                self.assertEqual(launch.saves_overlay({}), not recompiled)  # (the same mod folder, put in place of the older)
                self.in_mod("mine")
                self.assertEqual(self.follow(pid), "" if recompiled else launch.unguarded_line())
                self.assertEqual(launch.saves_overlay({}), not recompiled)
                self.assertEqual(folderlock.played_from(pid), (str(self.game), "recompiled") if recompiled else None)
                if recompiled:
                    self.assertIsNone(ownsaves.folder(str(self.game)))
                self.end_games()
                launch.release_game()
                self.saves_in(None)
                (self.root / "theirs" / "game.lock").unlink()

    def test_cloud_saves_that_comes_or_goes_during_play(self):
        """Codex's #1806: a program that syncs brings cloud_saves back once DOSBox runs with the game's folder alone, and F5
        chose its slot by that one, and wrote over the newest save. Or it takes the one away that is mounted."""
        quick = [quicksave.slot_file(slot) for slot in quicksave.QUICK_SLOTS]
        cloud, away = self.game / "cloud_saves", self.root / "away"

        def saves(folder, *whens):
            folder.mkdir(exist_ok=True)
            for name, when in zip(quick, whens):
                if when:
                    (folder / name).write_bytes(gff_file({("STXT", 1): f"{folder.name} {name}".encode().ljust(43, b"\0")}))
                    os.utime(folder / name, (when, when))

        def slot():
            return quicksave.next_slot(str(self.game), quicksave.QUICK_SLOTS, overlay=launch.saves_overlay({}))
        for engine in ("gog", "dosbox-x"):
            for comes in (True, False) if POSIX else (True,):  # (Windows moves no folder with an open file in it)
                with self.subTest(engine=engine, comes=comes):
                    saves(self.game, *range(1700000000, 1700000005))
                    saves(away, *([0] * 4 + [1600000000] if comes else range(1700000014, 1700000009, -1)))
                    if not comes:
                        away.rename(cloud)
                    self.in_mod("theirs")

                    def start(*args):
                        conf = launch.write_conf(str(self.game), str(self.root / "theirs" / "x.conf"), settings={"engine": engine}, memory_file="m")
                        self.assertEqual("cloud_saves" in Path(conf).read_text(), not comes)
                        return launch._run([*SLEEP, "-conf", conf]), None
                    self.patch(launch, "_launch", start)
                    pid = self.start().pid
                    self.assertEqual(slot(), 1 if comes else 5)
                    (away if comes else cloud).rename(cloud if comes else away)
                    for loader in ("the one that started it", "opened again", "another mod folder's"):
                        with self.subTest(loader=loader):
                            self.assertEqual(slot(), 1 if comes else quicksave.UNKNOWN_AGE)
                            overlay = launch.saves_overlay({})
                            self.assertEqual(namedsaves.saves_dir(str(self.game), overlay=overlay), str(self.game if comes else cloud))
                            if comes:
                                self.assertEqual(namedsaves.visible_save(str(self.game), quick[4], False, overlay), str(self.game / quick[4]))
                            else:
                                with self.assertRaises(OSError):
                                    namedsaves.saves_dir(str(self.game), overlay=overlay, sure=True)
                        launch.release_game()
                        if loader == "opened again":
                            self.in_mod("mine")
                            self.assertEqual(self.follow(pid), "")
                    self.end_games()
                    launch.release_game()
                    self.assertEqual(slot(), 5 if comes else 1)  # (the next start mounts what is there then)
                    shutil.rmtree(cloud if comes else away)

    @unittest.skipUnless(POSIX, "Windows moves no folder with an open file in it")
    def test_the_saves_own_folder_goes_during_play(self):
        """Dark Sun Recompiled's, from RecompLauncher: no slot is chosen by the game folder's saves meanwhile."""
        own = self.root / "data" / ownsaves.NAMES[0]
        self.saves_in(self.root / "data")
        self.patch(launch, "_launch", lambda *a: (launch._run(SLEEP, True), None))
        self.patch(launch, "_starts_recompiled", lambda *a: True)
        self.assertEqual(namedsaves.saves_dir(str(self.game), sure=True), str(own))  # (made as the first game starts)
        self.assertFalse(own.exists())
        self.start()
        self.assertEqual(quicksave.next_slot(str(self.game), quicksave.QUICK_SLOTS, overlay=False), 1)
        own.rename(self.root / "off")
        self.assertEqual(quicksave.next_slot(str(self.game), quicksave.QUICK_SLOTS, overlay=False), quicksave.UNKNOWN_AGE)
        self.assertEqual(namedsaves.saves_dir(str(self.game), overlay=False), str(own))

    def test_a_saves_folder_with_any_name(self):
        """A line break in it left the engine unsaid (round nine, L3)."""
        for name in ("a\nb", "a\rb", "a\r\nb", "a\u2028\x85b", ' "a\\" ') if POSIX else ("a\u2028\x85b",):
            with self.subTest(name=name):
                base = self.root / name
                self.in_mod("theirs")
                self.saves_in(base)
                self.patch(launch, "_launch", lambda *a: (launch._run([*SLEEP, "--cd", str(self.root / "theirs" / "dos")], True), None))
                self.patch(launch, "_starts_recompiled", lambda *a: True)
                pid = self.start().pid
                launch.release_game()
                self.in_mod("mine")
                self.saves_in(None)
                self.assertEqual(self.follow(pid), "")
                self.assertEqual(ownsaves.folder(str(self.game)), str(base / ownsaves.NAMES[0]))
                self.assertEqual(self.held(), [str(base / ownsaves.NAMES[0])])
                self.end_games()
                launch.release_game()

    @unittest.skipUnless(POSIX, "a name no Windows folder can have")
    def test_a_game_folder_with_a_carriage_return(self):
        folder = self.root / "a\rb"
        self.game.rename(folder)
        self.game, self.lock = folder, folder / folderlock.NAME
        pid, _ = self.emulator("-conf", str(self.root / "theirs" / "x.conf"))
        launch.release_game()
        self.assertEqual(launch.game_there(str(self.mod))[1], str(folder))
        self.in_mod("mine")
        self.assertEqual(self.follow(pid), "")
        self.assertEqual(self.held(), [str(folder)])

    def test_a_later_loaders_lock_files(self):
        """What they say more is passed over (round nine, L5): its running game is joined or refused as such, and its ended
        one keeps nobody out."""
        for ended in (False, True):
            with self.subTest(ended=ended):
                pid, _ = self.emulator("-conf", str(self.root / "theirs" / "x.conf"))
                launch.release_game()
                more = "\nlater\nsaves 7 of them: \u00e9\nfolder "
                self.mod.write_text(self.mod.read_text().replace("\nfolder ", more), encoding="utf-8")
                self.lock.write_text(json.dumps({**json.loads(self.lock.read_text()), "later": [1], "game": {
                    **json.loads(self.lock.read_text())["game"], "later": None}}))
                if ended:
                    self.end_games()
                    self.start()
                else:
                    with self.assertRaisesRegex(launch.GameBusy, f"still running .process {pid}"):
                        self.start()
                    launch.release_game()
                    self.in_mod("mine")
                    self.assertEqual(self.follow(pid), "")
                    self.assertEqual(self.held(), [str(self.game)])
                self.end_games()
                launch.release_game()

    def plays_in(self, pid):
        return folderlock._playing([pid, *process.parents(pid)], process.arguments(pid))[1]

    def test_an_ended_game_collected_meanwhile(self):
        """Gone between the two questions of process_running: ended, not running."""
        with mock.patch.object(os, "kill", side_effect=[None, ProcessLookupError()]), mock.patch.object(process, "proc_state", return_value=None), \
                mock.patch.object(sys, "platform", "linux"):
            self.assertFalse(process.process_running(1234))
        with mock.patch.object(os, "kill"), mock.patch.object(process, "proc_state", return_value=None), mock.patch.object(sys, "platform", "darwin"):
            self.assertTrue(process.process_running(1234))

    def test_nothing_says_where_it_plays(self):
        """Told, and followed all the same: by the window once."""
        self.start()
        launch.release_game()
        for path in (self.mod, self.lock):
            path.unlink()
        self.assertEqual(self.follow(), launch.unguarded_line())
        self.assertEqual(self.held(), [])
        self.assertEqual(launch.running_dir(False), None)

    def test_an_older_loaders_lock_without_the_folder(self):
        self.start()
        launch.release_game()
        pid = self.games[0].pid
        self.mod.write_text(f"0 x\ngame {pid} {launch.lock_game(str(self.mod))[1]}\nholder \n")
        self.lock.unlink()
        self.assertEqual(launch.game_there(str(self.mod))[1], "")
        self.assertEqual(launch.game_there(str(self.mod))[0]["began"], folderlock.began(pid))
        self.assertEqual(self.follow(), launch.unguarded_line())

    @unittest.skipUnless(POSIX, "links")
    def test_its_own_cloud_saves_off_for_a_while(self):
        """The game's own folder is locked, and the other as soon as it is back."""
        cloud = self.root / "cloud"
        cloud.mkdir()
        (self.game / "cloud_saves").symlink_to(cloud)
        self.start()
        launch.release_game()
        cloud.rename(self.root / "off")
        self.assertEqual(self.follow(), "")
        self.assertEqual(self.held(), [str(self.game)])
        self.assertIsNone(launch.keep_locks())
        (self.root / "off").rename(cloud)
        (cloud / folderlock.NAME).unlink()
        self.assertIsNone(launch.keep_locks())
        self.assertIn(str(self.games[0].pid), (cloud / folderlock.NAME).read_text())

    @unittest.skipUnless(POSIX, "links")
    def test_one_of_its_folders_is_anothers(self):
        """Refused, and nothing is held that wasn't."""
        linked = self.folder("linked")
        self.start()
        launch.release_game()
        self.other(folder=linked)
        (self.game / "SAVE02.SAV").symlink_to(linked / "SAVE01.SAV")
        words = self.lock.read_text()
        with self.assertRaisesRegex(launch.GameBusy, re.escape(str(linked))):
            self.follow()
        self.assertEqual(self.held(), [])
        self.assertEqual(json.loads(self.lock.read_text())["game"], json.loads(words)["game"])

    @unittest.skipUnless(POSIX, "links")
    def test_a_folder_that_no_lock_can_be_had_in(self):
        """Told; and one that isn't there now is taken once it is."""
        linked = self.folder("linked")
        self.start()
        launch.release_game()
        (self.game / "SAVE02.SAV").symlink_to(linked / "SAVE01.SAV")
        with mock.patch.object(folderlock, "_get", lambda path, *a, real=folderlock._get: real(path, *a) if str(linked) not in path else None):
            self.assertEqual(self.follow(), launch.lost_line(str(linked / folderlock.NAME)))
            launch.release_game()
            with mock.patch.object(folderlock, "_led_writable", return_value=False):  # (nor can the game write there)
                self.assertEqual(self.follow(), "")
        self.assertIsNone(launch.keep_locks())
        self.assertEqual(self.held(), sorted([str(self.game), str(linked)]))

    def test_no_folder_of_the_game_there_now(self):
        """Its drive is off: its lock is taken when it is back."""
        self.start()
        launch.release_game()
        away = self.root / "away"
        self.game.rename(away)
        self.assertEqual(self.follow(), launch.lost_line(str(self.lock)))
        self.assertEqual(self.held(), [])
        away.rename(self.game)
        self.assertIsNone(launch.keep_locks())
        self.assertEqual(json.loads(self.lock.read_text())["what"], "the Loader's window")
        self.guarded()

    def test_an_ended_game_in_the_same_folder(self):
        """This Loader's lock on it goes over to the one that runs there now."""
        launch.hold_game("the Loader's window")
        folderlock.hold(str(self.game), "the Loader's window")
        ended, runs = subprocess.Popen(SLEEP), subprocess.Popen([*SLEEP, "--game", str(self.game)])
        folderlock.note(ended.pid, "x")
        ended.kill()
        ended.wait()
        self.assertEqual(self.follow(pid=runs.pid), "")
        self.assertEqual(json.loads(self.lock.read_text())["game"]["pid"], runs.pid)

    def test_the_command_line_of_a_process(self):
        said = ["-conf", str(self.root / "K\u00e4se \u0418" / "a b.conf"), "--x", 'a "quoted" one\\']
        proc = subprocess.Popen([*SLEEP, *said])
        self.assertEqual(process.arguments(proc.pid)[-4:], said)
        for why in (OSError(errno.EIO, "no"), process.ProcessError("no"), ValueError("no")):
            with mock.patch.object(process, "_arguments", side_effect=why):
                self.assertEqual(process.arguments(proc.pid), [])
        self.assertEqual(process.arguments(1 << 30), [])
        with mock.patch.object(process, "_arguments", side_effect=[[], ["x"]]):
            self.assertEqual(process.arguments(proc.pid), ["x"])
        if POSIX:
            line = b"/opt/DOSBox X/dosbox -conf /a b/one.conf -conf /c-d/two.conf -noconsole\n"
            with mock.patch.object(sys, "platform", "darwin"), mock.patch.object(subprocess, "run", return_value=mock.Mock(stdout=line)):
                self.assertEqual(process.arguments(7), ["/opt/DOSBox X/dosbox", "/a b/one.conf", "/c-d/two.conf", ""])

    def test_a_lock_that_could_not_be_emptied(self):
        """The game has ended and the window is open: no other mod folder's Loader is kept out by words that name it."""
        for end in ("ended", "never ran"):
            with self.subTest(end):
                if end == "ended":
                    self.start()
                    self.end_games()
                else:
                    launch.hold_game("the Loader's window")
                    folderlock.hold(str(self.game), "the Loader's window")
                with mock.patch.object(os, "ftruncate", side_effect=OSError(errno.EIO, "no")):
                    launch.release_game()
                for path in (self.lock, self.mod):
                    self.assertEqual(path.read_bytes().strip(), b"")
                proc, pid = self.other(mod=self.mod)
                os.kill(pid, 9)
                proc.communicate("")

    def test_a_look_asks_nothing_of_each_save(self):
        """Every two seconds, by the window itself: on a slow drive 80 saves were 80 waits."""
        for n in range(80):
            (self.game / f"SAVB{n:02d}.SAV").write_bytes(b"GFFI")
        self.start()
        with mock.patch.object(os, "stat", side_effect=os.stat) as stat, mock.patch.object(os, "lstat", side_effect=os.lstat) as lstat:
            self.assertIsNone(launch.keep_locks())
        self.assertLess(stat.call_count + lstat.call_count, 60)

    def test_dicelog_says_what_is_not_guarded(self):
        from dsloader import __main__ as commands, ravlog
        self.start()
        launch.release_game()
        out = io.StringIO()
        with mock.patch.object(commands, "connect", return_value=mock.Mock(**{"proc.pid": self.games[0].pid})), \
                mock.patch.object(folderlock, "follow", return_value="not guarded"), \
                mock.patch.object(ravlog, "make", side_effect=KeyboardInterrupt), \
                contextlib.redirect_stdout(out):  # (Ctrl+C ends it quietly)
            commands._follow_once(types.SimpleNamespace(raw=False))
        self.assertEqual(out.getvalue(), "not guarded\n")

    @unittest.skipUnless(LINUX, "a desktop's own box")
    def test_a_box_without_tkinter(self):
        from dsloader import __main__ as commands
        (self.root / "tkinter.py").write_text("raise ImportError('none')")
        for name, ends in (("zenity", 1), ("kdialog", 0), ("xmessage", 0)):
            (self.root / name).write_text(f'#!/bin/sh\necho {name} "$@" >> {self.root}/said\nexit {ends}\n')
            (self.root / name).chmod(0o755)
        subprocess.run([sys.executable, "-c", commands.BOX, "a title", "lost it"], check=True,
                       env={**os.environ, "PYTHONPATH": str(self.root), "PATH": f"{self.root}:/usr/bin:/bin"})
        self.assertEqual((self.root / "said").read_text().splitlines(),
                         ["zenity --warning --no-markup --title a title --text lost it", "kdialog --title a title --sorry lost it"])

    def test_a_box_and_the_output(self):
        from dsloader import __main__ as commands
        self.patch(commands, "BOXES", {})
        out = io.StringIO()
        with mock.patch.object(subprocess, "Popen"), contextlib.redirect_stdout(out):
            commands._box("title", "lost")
        self.assertEqual(out.getvalue(), "lost\n")


class Looks(unittest.TestCase):
    """look.py: "not there" is said by the system, twice; anything else is an OSError."""

    def test_nothing_that_hides_a_failure(self):
        """os.path's questions and glob say "no" to any error: the locks ask look.py alone."""
        for module in (folderlock, look):
            tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
            tree.body = [part for part in tree.body if getattr(part, "name", "") != "links"]  # (a listing's own words)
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
        with mock.patch.object(os, "listdir", side_effect=OSError(errno.ENOENT, "gone")), self.assertRaises(OSError):
            look.names(here)  # (it is there: a drive that says so of its listing alone)


if __name__ == "__main__":
    unittest.main()
