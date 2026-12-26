"""The outside review's findings of 2026-12-26 on what the Loader does with the player's saves: an area test's
recovery writes save files in the games' own folders alone; two Loader folders, an old version and a new one,
never run one game at once; a folder's name can't add lines to DOSBox's settings; a save written keeps its
permissions and, when it is a link, the link; a save is copied under its name only once the game has finished it;
a crafted picture can't ask for gigabytes. Run from the obsidian-edition folder with
"python -m unittest tests.test_save_guards"."""

import contextlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_lock_promise import follow_in  # noqa: E402
from dsloader import areatest, art, dosboxx, folderlock, gff, launch, namedsaves, ownsaves, ravager, search, wotrart  # noqa: E402
from test_namedsaves import earlier, save  # noqa: E402

LINKS = os.name == "posix"  # (Windows lets only some users make a link)
LEFT = json.dumps({"loader": {"pid": 1 << 30, "began": ""}, "what": "a Loader", "folder": "/mod", "game": None})  # (a lock left behind)


# another Loader that has a game's folder till its stdin closes
HOLDER = """
import sys
sys.path.insert(0, sys.argv[1])
from dsloader import folderlock
folderlock.hold(sys.argv[2], "the Loader's window")
print("held", flush=True)
sys.stdin.read()
"""


def copies(named):
    """The slots' copies in the folder NAMED, without those in its EARLIER."""
    return sorted(set(os.listdir(named)) - {namedsaves.EARLIER})


def waiting(folder):
    """Whether a save in FOLDER counts as an area test's."""
    try:
        areatest.players(os.path.join(folder, "SAVE01.SAV"))
        return False
    except areatest.Waiting:
        return True


class Folders(unittest.TestCase):
    def setUp(self):
        self.root = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(lambda: shutil.rmtree(self.root, ignore_errors=True))

    def patch(self, *args, **kw):
        patch = mock.patch.object(*args, **kw)
        self.addCleanup(patch.stop)
        return patch.start()

    def holder(self, folder):
        proc = subprocess.Popen([sys.executable, "-c", HOLDER, HERE, str(folder)], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (proc.kill(), proc.wait(), proc.stdout.close(), proc.stdin.close()))
        self.assertEqual(proc.stdout.readline().strip(), "held")
        return proc

    def game(self, name="Dark Sun"):
        folder = self.root / name
        folder.mkdir()
        (folder / "DSUN.EXE").write_bytes(b"MZ")
        return folder


class Recovery(Folders):
    """areatest.recover: the paths in saves.json are checked before anything is written."""

    def setUp(self):
        super().setUp()
        self.patch(areatest, "KEPT", self.root / "mod" / "area-test-saves").parent.mkdir()
        self.patch(ownsaves, "SETTLED", 0)
        self.found = {"sl": None, "wotr": None}
        self.patch(launch, "find_game_dir", lambda *a, **k: self.found["sl"])
        self.patch(ravager, "find_dir", lambda *a, **k: self.found["wotr"])
        self.patch(areatest, "CURRENT", None)

    def keep(self, folders, saves, **more):
        """A saves.json as a stranger may write it: SAVES [(path, bytes, when)]."""
        areatest.KEPT.mkdir(exist_ok=True)
        for n, (_, data, _) in enumerate(saves):
            (areatest.KEPT / f"{n}.sav").write_bytes(data)
        listed = {"game": "sl", "folders": [str(f) for f in folders], "saves": [[str(p), w] for p, _, w in saves], **more}
        (areatest.KEPT / areatest.LIST).write_text(json.dumps({"whole": areatest._digest(listed), **listed}))

    def test_nothing_outside_a_games_folder_is_touched(self):
        game, home = self.game(), self.root / "home"
        home.mkdir()
        mine, startup, other = home / "SAVE01.SAV", home / "startup.sh", game / "DSUN.EXE"
        for path in (mine, startup):
            path.write_bytes(b"mine")
        for folders, saves in (
                ([home], []),  # (its saves would be taken away)
                ([game], [(startup, b"theirs", 1)]),  # (a file of any name)
                ([game], [(mine, b"theirs", 1)]),  # (a save, in another folder)
                ([game], [(other, b"theirs", 1)]),  # (the game's own files)
                ([game], [(game / ".." / "home" / "SAVE01.SAV", b"theirs", 1)]),
                ([game / ".." / "home"], [(game / ".." / "home" / "SAVE01.SAV", b"theirs", 1)])):
            with self.subTest(folders=folders, saves=saves):
                self.keep(folders, saves)
                said = areatest.recover()
                self.assertIn("couldn't be put back", said)
                self.assertEqual((mine.read_bytes(), startup.read_bytes(), other.read_bytes()), (b"mine", b"mine", b"MZ"))
                self.assertTrue(areatest.pending())  # (kept: they may be the player's own)

    @unittest.skipUnless(LINKS, "links")
    def test_a_link_to_another_kind_of_file_is_refused(self):
        game, startup = self.game(), self.root / "startup.sh"
        startup.write_bytes(b"mine")
        (game / "SAVE01.SAV").symlink_to(startup)
        self.keep([game], [(game / "SAVE01.SAV", b"theirs", 1)])
        self.assertIn("couldn't be put back", areatest.recover())
        self.assertEqual(startup.read_bytes(), b"mine")

    def test_a_bad_date_never_stops_a_recovery_half_way(self):
        game = self.game()
        for when in ("soon", None, 1.5, True, -1, 10 ** 30, [1]):
            with self.subTest(when=when):
                for name in ("SAVE01.SAV", "SAVE02.SAV"):
                    (game / name).write_bytes(b"the test's")
                (game / f"{areatest.MARK}-{'a' * 8}").write_text("a" * 32)
                self.keep([game], [(game / "SAVE01.SAV", b"one", when), (game / "SAVE02.SAV", b"two", 5 * 10 ** 9)],
                          mark="a" * 32, marked=[str(game)])
                self.assertIn("are back", areatest.recover())
                self.assertEqual([(game / n).read_bytes() for n in ("SAVE01.SAV", "SAVE02.SAV")], [b"one", b"two"])
                self.assertEqual((game / "SAVE02.SAV").stat().st_mtime, 5)
                self.assertFalse(areatest.pending())

    def test_a_list_of_another_shape_is_said_and_nothing_changes(self):
        game = self.game()
        (game / "SAVE01.SAV").write_bytes(b"mine")
        for text in ("[]", "{}", '{"folders": [5], "saves": []}', '{"folders": "x", "saves": [[1]]}', "null",
                     json.dumps({"folders": [str(game)], "saves": [["a\0b", 1]]})):
            with self.subTest(text=text):
                self.keep([game], [(game / "SAVE01.SAV", b"theirs", 1)])
                (areatest.KEPT / areatest.LIST).write_text(text)
                self.assertRegex(areatest.recover(), "can't be read|couldn't be put back")
                self.assertEqual((game / "SAVE01.SAV").read_bytes(), b"mine")

    def cut_short(self, game, sequel=False, made=bytes):
        """An area test in GAME whose Loader ended early: SAVE01 written over, SAVE03 made in it. (MADE: what makes a
        save of its name, for a folder of the saves' own, where only whole ones are copied.)"""
        for name, data in (("SAVE01.SAV", b"mine"), ("SAVE02.SAV", b"mine too"), ("CHARSAVE.GFF", b"party")):
            (game / name).write_bytes(made(data))
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "wotr" if sequel else "sl", False
        test.keep_saves(str(game))
        (game / "SAVE01.SAV").write_bytes(b"the test's")
        (game / "SAVE03.SAV").write_bytes(b"new in the test")

    def back(self, game):
        self.assertIn("are back", areatest.recover())
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([game])},
                         {"SAVE01.SAV": b"mine", "SAVE02.SAV": b"mine too", "CHARSAVE.GFF": b"party"})
        kept = areatest.KEPT / areatest.FROM_TEST
        self.assertEqual({p.name for p in kept.iterdir()}, {"SAVE01.SAV", "SAVE03.SAV"})

    def test_after_the_mods_folder_moved(self):
        game = self.game()
        self.cut_short(game)
        (self.root / "mod").rename(self.root / "mod 2")
        with mock.patch.object(areatest, "KEPT", self.root / "mod 2" / "area-test-saves"):
            self.back(game)

    def test_after_the_games_folder_moved(self):
        for sequel in (False, True):
            with self.subTest(sequel=sequel):
                game, now = self.game(f"old {sequel}"), self.root / f"new {sequel}"
                self.cut_short(game, sequel)
                game.rename(now)
                self.assertIn("couldn't be put back", areatest.recover())  # (not found yet)
                self.found["wotr" if sequel else "sl"] = str(now)
                self.back(now)
                shutil.rmtree(areatest.KEPT)

    def test_another_copy_of_the_game_is_not_the_moved_one(self):
        """The game's drive away, and the Loader finding a second copy: that copy's saves are left alone."""
        game, copy = self.game("away"), self.game("copy")
        self.cut_short(game)
        (copy / "SAVE01.SAV").write_bytes(b"the copy's")
        (copy / "CHARSAVE.GFF").write_bytes(b"party")  # (the games all come with the same one)
        game.rename(self.root / "unplugged")
        self.found["sl"] = str(copy)
        self.assertIn("couldn't be put back", areatest.recover())
        self.assertEqual((copy / "SAVE01.SAV").read_bytes(), b"the copy's")
        (self.root / "unplugged").rename(game)
        self.back(game)

    def test_a_copy_that_shares_a_save_is_not_the_moved_game(self):
        """Two installs with one slot in common, and the test's away (#1696): the other's campaign is left alone."""
        game, copy = self.game("away"), self.game("copy")
        self.cut_short(game)
        campaign = {"SAVE01.SAV": b"another", "SAVE02.SAV": b"mine too", "SAVE04.SAV": b"its own", "CHARSAVE.GFF": b"party"}
        for name, data in campaign.items():
            (copy / name).write_bytes(data)
        game.rename(self.root / "unplugged")
        self.found["sl"] = str(copy)
        self.assertIn("couldn't be put back", areatest.recover())
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([copy])}, campaign)
        self.assertTrue(areatest.pending())
        (self.root / "unplugged").rename(game)
        self.back(game)

    def test_another_game_where_the_tested_one_was(self):
        """The drive letter another disk's now, or the game installed again (#1703): its campaign is left alone, the
        kept saves can be found by their names, and the tested game gets them back when it is there again."""
        game = self.game()
        self.cut_short(game)
        game.rename(self.root / "unplugged")
        other, campaign = self.game(), {"SAVE01.SAV": b"different", "SAVE02.SAV": b"mine too", "SAVE04.SAV": b"unique"}
        for name, data in campaign.items():
            (other / name).write_bytes(data)
        self.found["sl"] = str(other)
        for _ in range(2):  # (every start until then)
            said = areatest.recover()
            self.assertIn("couldn't be put back", said)
            self.assertIn(str(areatest.KEPT / areatest.BEFORE), said)
            self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([other])}, campaign)
            self.assertTrue(areatest.pending())
        self.assertEqual({p.name: p.read_bytes() for p in (areatest.KEPT / areatest.BEFORE / game.name).iterdir()},
                         {"SAVE01.SAV": b"mine", "SAVE02.SAV": b"mine too", "CHARSAVE.GFF": b"party"})
        self.found["sl"] = str(self.root / "unplugged")  # (at another letter now)
        self.back(self.root / "unplugged")
        self.assertFalse((areatest.KEPT / areatest.BEFORE).exists())
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([other])}, campaign)

    def test_a_folder_that_could_not_take_the_mark(self):
        """Read-only as the test ran, so its saves can't have changed: other ones there are another game's."""
        game = self.game()
        real = gff.write_atomic

        def refused(path, data):
            if areatest.MARK in path:
                raise PermissionError(13, "read-only", path)
            real(path, data)
        with mock.patch.object(gff, "write_atomic", refused):
            with self.assertRaises(PermissionError):  # (its saves could be: no telling it from another afterwards)
                self.begun(game)
            self.assertFalse(areatest.pending())
            with mock.patch.object(launch, "_can_change", lambda folder: False):
                self.cut_short(game)
        self.assertIn("couldn't be put back", areatest.recover())
        self.assertEqual((game / "SAVE01.SAV").read_bytes(), b"the test's")
        (game / "SAVE01.SAV").write_bytes(b"mine")
        (game / "SAVE03.SAV").unlink()
        self.assertIn("are back", areatest.recover())
        self.assertFalse(areatest.pending())

    def old_list(self, folders, saves):
        """KEPT as 2.21.7 left it: no marks, no sums."""
        self.keep(folders, saves)
        path = areatest.KEPT / areatest.LIST
        listed = json.loads(path.read_text())
        path.write_text(json.dumps({"folders": listed["folders"], "saves": listed["saves"]}))

    def test_a_list_from_before_the_marks(self):
        """2.21.7's says nothing of whose the saves in its folder are now (#1727): with none kept, one alike, or all
        but one alike, they are left alone and the kept ones laid out for the player."""
        game = self.game()
        now = {"SAVE01.SAV": b"another campaign", "SAVE02.SAV": b"alike", "SAVE04.SAV": b"unique"}
        for kept in ({}, {"SAVE02.SAV": b"alike"}, {"SAVE01.SAV": b"mine", "SAVE02.SAV": b"alike"},
                     {**now, "SAVE01.SAV": b"mine"}, {"SAVE01.SAV": b"another campaign", "SAVE02.SAV": b"alike"}):
            with self.subTest(kept=kept):
                for name, data in now.items():
                    (game / name).write_bytes(data)
                self.old_list([game], [(game / name, data, 1) for name, data in kept.items()])
                said = areatest.recover()
                self.assertIn("couldn't be put back", said)
                self.assertTrue(areatest.pending())
                self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([game])}, now)
                laid = areatest.KEPT / areatest.BEFORE / game.name
                if kept:
                    self.assertIn(str(areatest.KEPT / areatest.BEFORE), said)
                    self.assertEqual({p.name: p.read_bytes() for p in laid.iterdir()}, kept)
                shutil.rmtree(areatest.KEPT)

    def test_a_backup_copy_at_the_tested_games_place(self):
        """The tested game away, and a copy of it from before the test where it was, its saves the same as the kept
        ones: that isn't them put back. The list waits for the tested game, from any version."""
        for old in (False, True):
            with self.subTest(old=old):
                game, backup = self.game(f"game {old}"), self.root / f"backup {old}"
                for name in ("SAVE01.SAV", "SAVE02.SAV"):
                    (game / name).write_bytes(b"mine")
                shutil.copytree(game, backup)
                test = areatest.Test.__new__(areatest.Test)
                test.game, test.kept = "sl", False
                test.keep_saves(str(game))
                if old:
                    path = areatest.KEPT / areatest.LIST
                    listed = json.loads(path.read_text())
                    path.write_text(json.dumps({"folders": listed["folders"], "saves": [r[:2] for r in listed["saves"]]}))
                (game / "SAVE01.SAV").write_bytes(b"the test's")
                game.rename(self.root / "away")
                backup.rename(game)
                self.assertIn("couldn't be put back", areatest.recover())
                self.assertTrue(areatest.pending())
                game.rename(backup)
                (self.root / "away").rename(game)
                said = areatest.recover()
                if old:
                    self.assertIn("couldn't be put back", said)
                    self.assertEqual((areatest.KEPT / areatest.BEFORE / game.name / "SAVE01.SAV").read_bytes(), b"mine")
                else:
                    self.assertEqual((game / "SAVE01.SAV").read_bytes(), b"mine")
                shutil.rmtree(areatest.KEPT)

    def test_an_old_list_with_no_saves_says_how_to_end_it(self):
        self.old_list([self.game()], [])
        self.assertIn(f"delete {areatest.KEPT / areatest.LIST}", areatest.recover())

    def begun(self, game, sequel=False):
        """A test just started in GAME, which has SAVE01, SAVE02 and the roster."""
        for name, data in (("SAVE01.SAV", b"mine"), ("SAVE02.SAV", b"mine too"), ("CHARSAVE.GFF", b"party")):
            if not (game / name).is_symlink():
                (game / name).write_bytes(data)
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "wotr" if sequel else "sl", False
        test.keep_saves(str(game))
        return test

    def test_the_end_of_a_test_leaves_another_game_alone(self):
        """#1724: the tested game's folder renamed while the test ran, another copy where it was. The test's ordinary
        end is as careful as a later start: that copy keeps its saves, and the tested one gets its own back."""
        game = self.game()
        test = self.begun(game)
        (game / "SAVE01.SAV").write_bytes(b"the test's")
        game.rename(self.root / "renamed")
        other, campaign = self.game(), {"SAVE01.SAV": b"different", "SAVE04.SAV": b"unique"}
        for name, data in campaign.items():
            (other / name).write_bytes(data)
        self.assertIn("The area test has ended, and your saves from before it couldn't be put back", test.restore_saves())
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([other])}, campaign)
        self.assertTrue(areatest.pending())
        self.assertIsNone(test.restore_saves())
        self.found["sl"] = str(self.root / "renamed")
        self.assertIn("are back", areatest.recover())
        self.assertEqual((self.root / "renamed" / "SAVE01.SAV").read_bytes(), b"mine")
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([other])}, campaign)

    def test_the_end_of_a_test_keeps_what_was_there(self):
        """A save that came while the test ran (a synced one, a player's own copy) isn't the test's to throw away."""
        game = self.game()
        test = self.begun(game)
        (game / "SAVE04.SAV").write_bytes(b"from the other computer")
        self.assertIsNone(test.restore_saves())
        self.assertFalse((game / "SAVE04.SAV").exists())
        self.assertEqual((areatest.KEPT / areatest.FROM_TEST / "SAVE04.SAV").read_bytes(), b"from the other computer")

    @unittest.skipUnless(LINKS, "Windows renames no folder with the lock's file open in it")
    def test_a_folder_swapped_while_the_saves_are_put_back(self):
        """Another game's folder put where the tested one was, at each step: nothing in it is written or deleted."""
        at = 0
        while True:
            game, other = self.game(f"game {at}"), self.game(f"other {at}")
            test = self.begun(game)
            (game / "SAVE01.SAV").write_bytes(b"the test's")
            (game / "SAVE03.SAV").write_bytes(b"new in the test")
            campaign = {"SAVE01.SAV": b"theirs", "SAVE03.SAV": b"theirs too"}
            for name, data in campaign.items():
                (other / name).write_bytes(data)
            looks = [at]

            def swapping(real):
                def step(*args, **kw):
                    if looks[0] == 0:
                        game.rename(self.root / f"away {at}")
                        other.rename(game)
                    looks[0] -= 1
                    return real(*args, **kw)
                return step
            with contextlib.ExitStack() as stack:  # (before each look, and each step of a file's being made)
                for where, name in ((areatest, "_marked"), (os, "fsync"), (os, "chmod"), (os, "utime"), (gff, "temporary_beside")):
                    stack.enter_context(mock.patch.object(where, name, swapping(getattr(where, name))))
                test.restore_saves()
            swapped = looks[0] < 0
            theirs = game if swapped else other
            with self.subTest(at=at):
                self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([theirs])}, campaign)
                if swapped:
                    (theirs).rename(self.root / f"theirs {at}")
                    (self.root / f"away {at}").rename(game)
                    areatest.recover()
                self.assertFalse(areatest.pending())
                self.assertEqual((game / "SAVE01.SAV").read_bytes(), b"mine")
            shutil.rmtree(areatest.KEPT)
            if not swapped:
                break
            at += 1
        self.assertGreater(at, 20)

    def test_another_cloud_saves_in_the_tested_game(self):
        """#1725: the game's own folder has the mark, the cloud_saves in it is another one now."""
        game = self.game()
        (game / "cloud_saves").mkdir()
        (game / "cloud_saves" / "SAVE01.SAV").write_bytes(b"cloud")
        test = self.begun(game)
        (game / "cloud_saves" / "SAVE01.SAV").write_bytes(b"the test's")
        (game / "cloud_saves").rename(self.root / "away")
        (game / "cloud_saves").mkdir()
        campaign = {"SAVE01.SAV": b"another campaign", "SAVE09.SAV": b"unique"}
        for name, data in campaign.items():
            (game / "cloud_saves" / name).write_bytes(data)
        self.assertIn("couldn't be put back", test.restore_saves())
        self.assertIn("couldn't be put back", areatest.recover())
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([game / "cloud_saves"])}, campaign)
        shutil.rmtree(game / "cloud_saves")
        (self.root / "away").rename(game / "cloud_saves")
        self.assertIn("are back", areatest.recover())
        self.assertEqual((game / "cloud_saves" / "SAVE01.SAV").read_bytes(), b"cloud")
        self.assertEqual({p.name for p in game.rglob("*") if areatest.MARK in p.name}, set())

    @unittest.skipUnless(LINKS, "links")
    def test_a_slot_led_into_another_game_since(self):
        """#1726: the tested slot is a link into a second game now, being played or not: nothing goes through it, and
        a slot made since that leads there isn't taken away."""
        for played in (True, False):
            for name in ("SAVE01.SAV", "SAVE05.SAV"):
                with self.subTest(played=played, name=name):
                    game, other = self.game(f"tested {played} {name}"), self.game(f"other {played} {name}")
                    test = self.begun(game)
                    (other / name).write_bytes(b"theirs")
                    if played:
                        self.holder(other)
                    (game / name).unlink(missing_ok=True)
                    (game / name).symlink_to(other / name)
                    self.assertIn("couldn't be put back", test.restore_saves())
                    self.assertIn("couldn't be put back", areatest.recover())
                    self.assertEqual((other / name).read_bytes(), b"theirs")
                    self.assertTrue((game / name).is_symlink())
                    self.assertTrue(areatest.pending())
                    shutil.rmtree(areatest.KEPT)

    @unittest.skipUnless(LINKS, "links")
    def test_a_slot_kept_in_a_synced_folder(self):
        """The player's own link, there before the test: put back through it, unless somebody plays from there, or the
        folder at that place is another one."""
        game, synced = self.game(), self.root / "synced"
        synced.mkdir()
        (synced / "SAVE01.SAV").write_bytes(b"mine")
        (game / "SAVE01.SAV").symlink_to(synced / "SAVE01.SAV")
        test = self.begun(game)
        (game / "SAVE01.SAV").write_bytes(b"the test's")
        playing = self.holder(synced)
        self.assertIn("couldn't be put back", test.restore_saves())
        self.assertEqual((synced / "SAVE01.SAV").read_bytes(), b"the test's")
        playing.kill()
        playing.wait()
        synced.rename(self.root / "unplugged")
        synced.mkdir()
        (synced / "SAVE01.SAV").write_bytes(b"another disk's")
        self.assertIn("couldn't be put back", areatest.recover())
        self.assertEqual((synced / "SAVE01.SAV").read_bytes(), b"another disk's")
        shutil.rmtree(synced)
        (self.root / "unplugged").rename(synced)
        self.assertIn("are back", areatest.recover())
        self.assertTrue((game / "SAVE01.SAV").is_symlink())
        self.assertEqual(sorted((p.name, p.read_bytes()) for p in synced.iterdir() if p.name != folderlock.NAME), [("SAVE01.SAV", b"mine")])

    def test_no_test_starts_without_the_saves_kept(self):
        """A full disk, a folder that can't be written: said, before the game's program runs."""
        from dsloader import __main__
        game = self.game()
        (game / "SAVE01.SAV").write_bytes(b"mine")
        for stop, name in (("0.sav", "write_new"), (areatest.LIST, "write_atomic")):
            def full(path, data, stop=stop, real=getattr(gff, name)):
                if path.endswith(stop):
                    raise OSError(28, "No space left on device")
                real(path, data)
            test = areatest.Test.__new__(areatest.Test)
            test.game, test.kept = "sl", False
            with self.subTest(stop=stop), mock.patch.object(gff, name, full), \
                    self.assertRaisesRegex(launch.LaunchError, "The test isn't started"):
                __main__._saves_kept(test, str(game))
            self.assertFalse(areatest.pending())
            self.assertIsNone(test.restore_saves())
            self.assertEqual({p.name for p in game.iterdir()}, {"DSUN.EXE", "SAVE01.SAV"})

    def test_copies_without_a_list_are_kept(self):
        """The list taken away by the player, as the message says, or by hand: the copies left are moved aside."""
        game = self.game()
        self.cut_short(game)
        kept = {p.read_bytes() for p in areatest.KEPT.glob("*.sav")}
        (areatest.KEPT / areatest.LIST).unlink()
        test = self.begun(game)
        self.assertIsNone(test.restore_saves())
        self.assertEqual({p.read_bytes() for p in (areatest.KEPT / f"{areatest.UNLISTED}-1").iterdir()}, kept)

    def test_a_stop_at_any_step(self):
        """The Loader's process gone at each write, removal, renaming and date of a test's end, then a later start:
        the player's saves are all back, and what the test made is in made-in-test."""
        class Stop(BaseException):
            pass
        locks, take, drop = [], launch.take_lock, launch.drop_lock
        self.patch(launch, "take_lock", lambda *a: locks.append(take(*a)) or locks[-1])
        self.patch(launch, "drop_lock", lambda fd, *a: (drop(fd, *a), locks.remove(fd)))
        steps = [(os, "replace"), (os, "remove"), (os, "utime"), (os, "rmdir"), (os, "open"), (Path, "unlink")]
        at = 0
        while True:
            game = self.game(f"game {at}")
            test = self.begun(game)
            (game / "SAVE01.SAV").write_bytes(b"the test's")
            (game / "SAVE02.SAV").unlink()
            (game / "SAVE03.SAV").write_bytes(b"new in the test")
            left = [at]

            def one(real):
                def step(*args, **kw):
                    if left[0] == 0:
                        raise Stop
                    left[0] -= 1
                    return real(*args, **kw)
                return step
            with contextlib.ExitStack() as stack:
                for where, name in steps:
                    stack.enter_context(mock.patch.object(where, name, one(getattr(where, name))))
                try:
                    test.restore_saves()
                    stopped = False
                except Stop:
                    stopped = True
            while locks:  # (as the end of the process does)
                with contextlib.suppress(OSError):  # (let go already, stopped just after)
                    os.close(locks.pop())
            folderlock._HELD.clear()
            said = areatest.recover()
            with self.subTest(at=at):
                self.assertFalse(areatest.pending(), said)
                self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([game])},
                                 {"SAVE01.SAV": b"mine", "SAVE02.SAV": b"mine too", "CHARSAVE.GFF": b"party"})
                self.assertLessEqual({b"the test's", b"new in the test"},
                                     {p.read_bytes() for p in (areatest.KEPT / areatest.FROM_TEST).iterdir()})
            shutil.rmtree(areatest.KEPT)
            if not stopped:
                break
            at += 1
        self.assertGreater(at, 20)

    def test_two_mod_folders_each_with_a_test_cut_short(self):
        """The second would keep the first test's saves for the player's. It starts once the first has put them back; until
        then every start with it says whose they are, and none of them goes to its Named saves. So too where the first
        can't be found: its drive may be off."""
        game, first = self.game(), areatest.KEPT
        self.cut_short(game)

        def in_slots():
            return {p.name: p.read_bytes() for p in game.glob("SAVE*.SAV")}
        saves = in_slots()
        with mock.patch.object(areatest, "KEPT", self.root / "mod 2" / "area-test-saves"):
            areatest.KEPT.parent.mkdir()
            test = areatest.Test.__new__(areatest.Test)
            test.game, test.kept = "sl", False
            for away in (False, True):
                if away:
                    first.parent.rename(self.root / "away")
                with self.assertRaisesRegex(ValueError, "in another copy of the mod"):
                    test.keep_saves(str(game))
                self.assertIn(str(first), areatest.told_of_others([str(game)]))
                self.assertTrue(waiting(game))
                self.assertEqual((in_slots(), areatest.pending(), test.kept), (saves, False, False))
            (self.root / "away").rename(first.parent)
        self.assertEqual(areatest.KEPT, first)
        self.back(game)
        self.assertEqual([p.name for p in game.iterdir() if areatest.MARK in p.name], [])
        (game / f"{areatest.MARK}-left").write_bytes(b"left\n" + os.fsencode(first))  # (it couldn't be deleted: that test is over)
        with mock.patch.object(areatest, "KEPT", self.root / "mod 2" / "area-test-saves"):
            self.assertIsNone(areatest.told_of_others([str(game)]))
            test.keep_saves(str(game))
            self.assertIsNone(test.restore_saves())

    def test_a_kept_save_cut_off_by_a_power_cut_is_never_put_back(self):
        game = self.game()
        self.cut_short(game)
        for data in (b"", b"mimi"):
            with self.subTest(data=data):
                next(p for p in areatest.KEPT.glob("*.sav") if p.read_bytes() in (b"mine", b"")).write_bytes(data)
                self.assertIn("can't be read", areatest.recover())
                self.assertEqual((game / "SAVE01.SAV").read_bytes(), b"the test's")

    def test_nothing_is_left_in_the_games_folder(self):
        game = self.game()
        self.cut_short(game)
        self.assertEqual(len([p for p in game.iterdir() if areatest.MARK in p.name]), 1)
        self.assertIn("are back", areatest.recover())
        self.assertEqual({p.name for p in game.iterdir()}, {"DSUN.EXE", "SAVE01.SAV", "SAVE02.SAV", "CHARSAVE.GFF", folderlock.NAME})
        shutil.rmtree(areatest.KEPT)
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        test.keep_saves(str(game))
        test.restore_saves()
        self.assertEqual({p.name for p in game.iterdir()}, {"DSUN.EXE", "SAVE01.SAV", "SAVE02.SAV", "CHARSAVE.GFF", folderlock.NAME})

    def test_a_game_played_is_left_alone_whatever_folder_the_saves_go_to_now(self):
        """The test's saves were in the game's folder; the start now has a folder of its own for them
        (RecompLauncher's). Another Loader playing from the game's folder still keeps the recovery out (#1694)."""
        game = self.game()
        self.cut_short(game)
        self.holder(game)
        for env in ({}, {ownsaves.SAVES_ENV: str(self.root / "data")}):
            with self.subTest(env=env), mock.patch.dict(os.environ, env):
                self.assertIn("couldn't be put back", areatest.recover())
                self.assertEqual((game / "SAVE01.SAV").read_bytes(), b"the test's")
                self.assertTrue(areatest.pending())

    def test_a_test_with_saves_of_its_own_leaves_a_game_being_played_alone(self):
        """A test in RecompLauncher's folder, another Loader playing from the game's own: what is saved there
        meanwhile isn't the test's to take away."""
        game = self.game()
        (game / "SAVE01.SAV").write_bytes(save("mine"))
        self.holder(game)
        self.addCleanup(folderlock.release)
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "data")}):
            folderlock.hold(str(game), "Play", game_folder_too=False)
            test = areatest.Test.__new__(areatest.Test)
            test.game, test.kept = "sl", False
            test.keep_saves(str(game))
            own = Path(ownsaves.folder(str(game)))
            (own / "SAVE01.SAV").write_bytes(b"the test's")
            (game / "SAVE01.SAV").write_bytes(b"played on")
            (game / "SAVE02.SAV").write_bytes(b"new")
            test.restore_saves()
            folderlock.release()
        self.assertEqual([(game / n).read_bytes() for n in ("SAVE01.SAV", "SAVE02.SAV")], [b"played on", b"new"])
        self.assertEqual((own / "SAVE01.SAV").read_bytes(), save("mine"))
        self.assertEqual({p.name for p in game.iterdir()}, {"DSUN.EXE", "SAVE01.SAV", "SAVE02.SAV", folderlock.NAME})

    def test_cloud_saves_and_a_folder_of_their_own(self):
        game = self.game()
        (game / "cloud_saves").mkdir()
        (game / "cloud_saves" / "SAVE02.SAV").write_bytes(b"cloud")
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "data")}):
            self.cut_short(game, made=lambda data: save(data.decode()))
            own = Path(ownsaves.folder(str(game)))
            for folder in (own, game / "cloud_saves"):
                (folder / "SAVE02.SAV").write_bytes(b"the test's")
        self.assertIn("are back", areatest.recover())  # (opened without the program that names the folder)
        self.assertEqual([(own / "SAVE02.SAV").read_bytes(), (game / "cloud_saves" / "SAVE02.SAV").read_bytes()],
                         [save("mine too"), b"cloud"])


# a Loader in a mod folder of its own (its game.lock), which starts a stand-in for the game and stays till its stdin closes
OTHER_LOADER = """
import subprocess, sys
sys.path.insert(0, sys.argv[1])
from dsloader import launch, areatest
launch.GAME_LOCK, launch.load_settings = sys.argv[2], lambda **kw: {}
game = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
launch._launch = lambda *a: (game, None)
areatest.recover = lambda: None
launch.launch(sys.argv[3], "the Loader's window")
print(game.pid, flush=True)
sys.stdin.read()
if sys.argv[4] == "close":
    launch.release_game()
"""


@contextlib.contextmanager
def not_root():
    """Root may write any file: here a read-only one refuses it, as it does everyone else."""
    real = os.open

    def asked(path, flags, *args, **kw):
        mode = os.stat(path).st_mode if os.path.exists(path) else 0o600
        if flags & (os.O_RDWR | os.O_WRONLY) and not mode & 0o200 or not mode & 0o400:
            raise PermissionError(13, "Permission denied", path)
        return real(path, flags, *args, **kw)
    with mock.patch.object(os, "open", asked):
        yield


class TwoLoaderFolders(Folders):
    """Two mod folders, an old version's and a new one's, and one game."""

    def setUp(self):
        super().setUp()
        self.folder = self.game()
        self.patch(launch, "GAME_LOCK", str(self.root / "new-version.lock"))
        self.patch(launch, "load_settings", lambda **kw: {})
        self.patch(areatest, "recover", lambda: None)
        self.started = self.patch(launch, "_launch", side_effect=lambda *a: (self.process(), None))
        self.addCleanup(launch.release_game)
        self.files = set(os.listdir(self.folder))

    def process(self):
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(lambda: (proc.kill(), proc.wait()))
        return proc

    def other(self, end="close"):
        proc = subprocess.Popen([sys.executable, "-c", OTHER_LOADER, HERE, str(self.root / f"old-version-{end}.lock"),
                                 str(self.folder), end], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (proc.kill(), proc.wait(), proc.stdout.close(), proc.stdin.close()))
        game = int(proc.stdout.readline())

        def end_game():
            try:
                os.kill(game, 9)
            except OSError:
                pass
        self.addCleanup(end_game)
        return proc, game, end_game

    def close(self, proc):
        proc.stdin.close()
        proc.wait(10)
        proc.stdin = open(os.devnull)

    def test_a_second_folders_loader_is_refused(self):
        proc, _, _ = self.other()
        with self.assertRaises(launch.GameBusy) as caught:
            launch.launch(str(self.folder))
        self.started.assert_not_called()
        self.assertFalse(launch.holds_game())
        self.assertIn(f"process {proc.pid}", str(caught.exception))
        self.assertIn(HERE, str(caught.exception))  # (which folder's)

    def test_a_leftover_never_locks_the_player_out(self):
        """A lock left by a power cut, its numbers since given to other programs; one that can't be read; a system
        that can't lock files."""
        busy = {"pid": os.getppid(), "began": "1"}
        lock = self.folder / folderlock.NAME
        words = {"loader": busy, "what": "the Loader's window", "folder": "an older one", "game": {**busy, "program": "dosbox.exe"}}
        odd = {**words, "loader": {"pid": -1, "began": ""}, "game": {"pid": 1 << 40, "began": "", "program": ""}}
        for text in (json.dumps(words), json.dumps({**words, "game": None}), "", "\0" * 40, json.dumps(odd)):
            for system_lock in (launch._lock_file, lambda fd: None):
                with self.subTest(text=text, system_lock=system_lock), mock.patch.object(launch, "_lock_file", system_lock):
                    lock.write_text(text)
                    self.goes_on()

    def test_a_read_only_lock_still_keeps_a_second_loader_out(self):
        """#1695: the lock's file read-only (another account's, or made so), the folder not: held all the same."""
        proc = self.holder(self.folder)
        lock = self.folder / folderlock.NAME
        lock.chmod(0o444)
        self.addCleanup(lambda: lock.exists() and lock.chmod(0o644))
        with not_root(), self.assertRaises(launch.GameBusy) as caught:
            launch.launch(str(self.folder))
        self.assertIn(f"process {proc.pid}", str(caught.exception))
        self.started.assert_not_called()
        proc.kill()
        proc.wait()
        with not_root():
            self.goes_on()  # (and one left behind keeps nobody out)

    def test_a_lock_that_cannot_be_read_keeps_a_second_loader_out(self):
        """#1704: one this account can't open at all, in a folder whose saves it can change. It may be in use, so a
        start is refused and says what to do; whose it is can't be told, so its permissions stay."""
        proc = self.holder(self.folder)
        lock = self.folder / folderlock.NAME
        if LINKS:
            lock.chmod(0)
            self.addCleanup(lambda: lock.exists() and lock.chmod(0o644))
        else:
            subprocess.run(["icacls", str(lock), "/deny", f"{os.environ['USERNAME']}:(R,W)"], check=True, capture_output=True)
        self.patch(launch, "LOCK_WAIT", 0.01)
        with not_root(), mock.patch.object(os, "chmod", mock.Mock(side_effect=PermissionError(1, "not yours"))):
            with self.assertRaises(launch.GameBusy) as caught:
                launch.launch(str(self.folder))
            self.assertIn(str(lock), str(caught.exception))
            with self.assertRaises(launch.GameBusy):
                follow_in(self.folder, os.getpid(), "the Loader's window")
        self.started.assert_not_called()
        proc.kill()
        proc.wait()
        if LINKS:
            self.assertEqual(lock.stat().st_mode & 0o777, 0)
        with not_root(), self.assertRaisesRegex(launch.GameBusy, "move that file"):  # (left behind: that is all it takes)
            launch.launch(str(self.folder))
        lock.rename(self.root / "away")
        with not_root():
            self.goes_on()

    def test_a_folder_all_read_only_has_no_lock_and_refuses_nobody(self):
        lock = self.folder / folderlock.NAME
        lock.write_text(LEFT)
        no = mock.Mock(side_effect=PermissionError(13, "read-only"))
        with mock.patch.object(os, "open", no), mock.patch.object(os, "chmod", no):
            folderlock.hold(str(self.folder), "the Loader's window")
        self.assertEqual(folderlock._HELD, {})

    @unittest.skipUnless(LINKS, "links")
    def test_a_lock_that_is_a_link_is_not_followed(self):
        mine = self.root / "mine.txt"
        mine.write_text("mine")
        (self.folder / folderlock.NAME).symlink_to(mine)
        self.patch(launch, "LOCK_WAIT", 0.01)
        with self.assertRaisesRegex(launch.GameBusy, "Move it away"):
            folderlock.hold(str(self.folder), "the Loader's window")
        self.assertEqual(mine.read_text(), "mine")

    @unittest.skipUnless(LINKS, "links")
    def test_no_lock_and_saves_that_can_be_changed_is_no_start(self):
        """#1728: a link going nowhere or a folder in the lock's place, and a folder that takes no new file though the
        saves in it can be written: with no lock two Loaders would change them at once."""
        lock = self.folder / folderlock.NAME
        self.patch(launch, "LOCK_WAIT", 0.01)
        for make, away in ((lambda: lock.symlink_to(self.root / "nowhere"), lock.unlink), (lock.mkdir, lock.rmdir)):
            make()
            with self.assertRaises(launch.GameBusy) as caught:
                launch.launch(str(self.folder))
            self.assertIn(str(lock), str(caught.exception))
            self.assertFalse((self.root / "nowhere").exists())
            away()
            self.goes_on()
            lock.unlink()
        (self.folder / "SAVE01.SAV").write_bytes(b"mine")
        real = os.open

        def no_new_file(path, flags, *args, **kw):
            if flags & os.O_CREAT and os.path.dirname(str(path)) == str(self.folder) and not os.path.lexists(path):
                raise PermissionError(13, "Permission denied", path)
            return real(path, flags, *args, **kw)
        with mock.patch.object(os, "open", no_new_file):
            with self.assertRaisesRegex(launch.GameBusy, "Let it write in that folder"):
                launch.launch(str(self.folder))
            with mock.patch.object(launch, "_can_change", lambda folder: False):
                launch.launch(str(self.folder))  # (nothing there can be changed: nobody to keep out)
            launch.release_game()
        self.assertEqual(self.started.call_count, 3)

    @unittest.skipUnless(LINKS, "permissions")
    def test_only_the_cloud_saves_can_be_written(self):
        """The game's folder and the saves in it read-only, its cloud_saves not: two Loaders still meet."""
        cloud = self.folder / "cloud_saves"
        cloud.mkdir()
        (cloud / "SAVE01.SAV").write_bytes(b"mine")
        proc = self.holder(self.folder)
        self.assertTrue((cloud / folderlock.NAME).exists())
        (self.folder / folderlock.NAME).unlink()  # (as if none could be made there)
        real = launch.take_lock
        with mock.patch.object(launch, "take_lock", lambda path, *a: None if os.path.dirname(path) == str(self.folder) else real(path, *a)):
            with self.assertRaisesRegex(launch.GameBusy, f"process {proc.pid}"):
                launch.launch(str(self.folder))

    def test_a_game_with_cloud_saves_is_followed_whole(self):
        """The Loader that started it closed: the next one has all its locks, and puts a save in a slot as asked."""
        (self.folder / "cloud_saves").mkdir()
        self.files.add("cloud_saves")
        proc, game, _ = self.other()
        self.close(proc)
        follow_in(self.folder, game, "the Loader's window")
        copy = self.root / "copy.SAV"
        copy.write_bytes(save("Another"))
        namedsaves.restore(str(copy), str(self.folder), 1, 1, folder=str(self.root / "named"))
        self.assertEqual((self.folder / "cloud_saves" / "SAVE01.SAV").read_bytes(), copy.read_bytes())

    @unittest.skipUnless(LINKS, "links")
    def test_a_slot_led_into_another_game_is_locked_there_too(self):
        """#1726: what is written through the link is that game's."""
        other = self.game("the other")
        (other / "SAVE01.SAV").write_bytes(b"theirs")
        (self.folder / "SAVE01.SAV").symlink_to(other / "SAVE01.SAV")
        proc = self.holder(other)
        with self.assertRaisesRegex(launch.GameBusy, f"process {proc.pid}"):
            launch.launch(str(self.folder))
        self.assertEqual(folderlock._HELD, {})
        proc.kill()
        proc.wait()
        launch.launch(str(self.folder))
        self.assertTrue((other / folderlock.NAME).exists())
        launch.release_game()

    @unittest.skipUnless(LINKS, "links")
    def test_cloud_saves_led_to_another_game_or_a_synced_folder(self):
        other, synced = self.game("the other"), self.root / "synced"
        (other / "cloud_saves").mkdir()
        synced.mkdir()
        for to in (other / "cloud_saves", synced):
            with self.subTest(to=to):
                (self.folder / "cloud_saves").symlink_to(to)
                self.assertEqual(folderlock.places(ownsaves.played(str(self.folder), True)),
                                 [str(self.folder / folderlock.NAME), str(to / folderlock.NAME)])
                (self.folder / "cloud_saves").unlink()

    @unittest.skipUnless(LINKS, "permissions")
    def test_another_account_can_read_the_lock(self):
        old = os.umask(0o077)
        try:
            folderlock.hold(str(self.folder), "the Loader's window")
        finally:
            os.umask(old)
        self.assertEqual((self.folder / folderlock.NAME).stat().st_mode & 0o777, 0o644)

    def test_a_loader_still_starting_its_game_is_not_followed_round(self):
        """Its lock names no game yet, or is read while it is being written."""
        self.holder(self.folder)
        with self.assertRaises(launch.GameBusy):
            follow_in(self.folder, os.getpid(), "the dicelog command")
        mine = self.game("the other game")
        folderlock.hold(str(mine), "the Loader's window")
        self.assertEqual(folderlock.follow(os.getpid(), "the Loader's window"), "")  # (this Loader's own game)
        folderlock.release()
        path = folderlock.path_for(str(self.folder))
        whole, looks = Path(path).read_text(), []
        real = json.load

        def torn(f):
            looks.append(1)
            if len(looks) < 3:
                raise ValueError("half written")
            return real(f)
        with mock.patch.object(json, "load", torn):
            self.assertEqual(folderlock._read(path), json.loads(whole))

    def test_dosbox_started_from_recomplauncher_plays_from_the_games_folder(self):
        """Only Dark Sun Recompiled uses the saves' own folder: with DOSBox the game's folder is held too."""
        self.holder(self.folder)
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "data")}):
            with mock.patch.object(launch, "recompiled_now", lambda settings: None), self.assertRaises(launch.GameBusy):
                launch.launch(str(self.folder))
            self.assertEqual(folderlock._HELD, {})
            with mock.patch.object(launch, "recompiled_now", lambda settings: "dsun"):
                launch.launch(str(self.folder))
            launch.release_game()

    def test_a_read_only_lock_of_a_game_still_running(self):
        """The Loader killed with its game on, its lock read-only: refused till the game ends, and a Loader that
        follows meanwhile keeps the game's line."""
        proc, game, end_game = self.other("die")
        self.close(proc)
        lock = self.folder / folderlock.NAME
        lock.chmod(0o444)
        with not_root():
            with self.assertRaisesRegex(launch.GameBusy, f"still running \\(process {game}\\)"):
                launch.launch(str(self.folder))
            end_game()
            self.goes_on()

    def test_another_accounts_lock_that_cannot_be_changed(self):
        """Neither its permissions nor its place: the game would run and not be written down, so there is no start."""
        lock = self.folder / folderlock.NAME
        lock.write_text(LEFT)
        lock.chmod(0o444)
        self.addCleanup(lambda: lock.exists() and lock.chmod(0o644))
        no = mock.Mock(side_effect=PermissionError(1, "not yours"))
        with not_root(), mock.patch.object(os, "chmod", no), mock.patch.object(os, "fchmod", no, create=True), \
                mock.patch.object(os, "replace", no):
            with self.assertRaisesRegex(launch.GameBusy, "let this account write that file"):
                launch.launch(str(self.folder))
            self.assertEqual(folderlock._HELD, {})
            with mock.patch.object(launch, "_can_change", lambda folder: False):
                folderlock.hold(str(self.folder), "the Loader's window")  # (nothing there can be changed)
        self.started.assert_not_called()

    @unittest.skipUnless(LINKS and shutil.which("ps"), "ps")
    def test_a_start_is_told_without_proc(self):
        with mock.patch.object(sys, "platform", "darwin"):
            self.assertTrue(folderlock.began(os.getpid()))
            self.assertEqual(folderlock.began(os.getpid()), folderlock.began(os.getpid()))
            with mock.patch.object(subprocess, "run", side_effect=OSError):
                self.assertEqual(folderlock.began(os.getpid()), "")

    def test_where_files_cannot_be_locked_the_running_loader_still_counts(self):
        path = folderlock.path_for(str(self.folder))
        parent = {"pid": os.getppid(), "began": folderlock.began(os.getppid())}
        Path(path).write_text(json.dumps({"loader": parent, "what": "the Loader's window"}))
        with mock.patch.object(launch, "_lock_file", lambda fd: None), self.assertRaises(launch.GameBusy):
            launch.launch(str(self.folder))

    def test_following_a_game_another_folder_started(self):
        proc, game, _ = self.other()
        with self.assertRaises(launch.GameBusy):
            follow_in(self.folder, game, "the Loader's window")
        folderlock.follow(os.getpid(), "the Loader's window")  # (another game: nothing to do with it)
        self.close(proc)
        follow_in(self.folder, game, "the Loader's window")  # (its Loader closed: this one takes over)
        self.assertEqual(json.loads((self.folder / folderlock.NAME).read_text())["loader"]["pid"], os.getpid())
        launch.release_game()
        self.assertTrue((self.folder / folderlock.NAME).exists())  # (the game still runs)

    def test_saves_are_not_put_back_under_a_running_game(self):
        self.other()
        with self.assertRaises(launch.GameBusy), folderlock.held([str(self.folder)], "a Loader putting saves back"):
            self.fail("held")

    def test_the_saves_own_folder_has_the_lock(self):
        """Dark Sun Recompiled started by RecompLauncher: nothing is written in the game's folder."""
        self.patch(launch, "recompiled_now", lambda settings: "dsun")

        def start(*args):
            proc = self.process()
            launch._noted(proc.pid, "dsun", True)
            return proc, None
        self.patch(launch, "_launch", side_effect=start)
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "data")}):
            launch.launch(str(self.folder))
            self.assertEqual(set(os.listdir(self.folder)), self.files)
            self.assertEqual(os.listdir(ownsaves.folder(str(self.folder))), [folderlock.NAME])
            launch.release_game()

    def test_a_game_left_running_by_the_other_folder_is_refused(self):
        for end in ("close", "die"):
            with self.subTest(end=end):
                proc, game, end_game = self.other(end)
                self.close(proc)
                with self.assertRaisesRegex(launch.GameBusy, f"still running \\(process {game}\\)"):
                    launch.launch(str(self.folder))
                end_game()
                self.goes_on()

    def goes_on(self):
        """A start goes ahead (the other game's end seen in a moment)."""
        for _ in range(100):
            try:
                proc, _ = launch.launch(str(self.folder))
                break
            except launch.GameBusy:
                time.sleep(0.05)
        else:
            self.fail("locked out by a leftover")
        proc.kill()
        proc.wait()
        launch.release_game()
        self.assertEqual(set(os.listdir(self.folder)), self.files | {folderlock.NAME})  # (nothing else left in the game's folder)
        self.assertEqual((self.folder / folderlock.NAME).read_bytes(), b"")


class Settings(Folders):
    """A folder's name in DOSBox's settings: never more than the one line it is written in."""

    def test_a_name_that_would_add_lines_is_refused(self):
        for name in ('x"\n[autoexec]\nmount e "/', "x\r[autoexec]", 'x" -t dir', "x\x0b"):
            folder = str(self.root / name)
            font = {dosboxx.SOUNDFONT_SETTING: folder}
            for which, write in (
                    ("Shattered Lands, DOSBox-X", lambda to: launch.write_conf(folder, to, settings={"engine": "dosbox-x"}, memory_file="m")),
                    ("the mod's folder, DOSBox", lambda to: launch.write_conf("game", to, settings={"engine": "gog"})),
                    ("Wake", lambda to: launch.write_conf_wotr(folder, to, settings={})),
                    ("the memory file", lambda to: launch.write_conf("game", to, settings={"engine": "dosbox-x"}, memory_file=folder)),
                    ("the soundfont", lambda to: launch.write_conf("game", to, settings={"engine": "dosbox-x", **font}, memory_file="m"))):
                if which in ("the memory file", "the soundfont") and not any(c < " " for c in name):
                    continue  # (a value of its own line, where a quote does nothing)
                with self.subTest(name=name, which=which), mock.patch.object(launch, "DOS_DIR", folder if "mod's" in which else "dos"), \
                        mock.patch.object(dosboxx, "soundfont", lambda settings: settings.get(dosboxx.SOUNDFONT_SETTING)):
                    to = str(self.root / "conf")
                    with self.assertRaisesRegex(launch.LaunchError, "folder"):
                        write(to)
                    self.assertFalse(os.path.exists(to))

    def test_ordinary_names_are_written_as_they_are(self):
        folder = "/games/Dark Sun (GOG) - Merzol's & co, 100%"
        to = str(self.root / "conf")
        launch.write_conf_wotr(folder, to, settings={})
        self.assertIn(f'mount c "{folder}"'.encode(), Path(to).read_bytes())


class Writing(Folders):
    def test_a_file_keeps_its_permissions(self):
        path = self.root / "SAVE01.SAV"
        gff.write_atomic(str(path), b"new")
        if os.name == "posix":
            self.assertEqual(path.stat().st_mode & 0o777, gff.COPY_MODE)
            for mode, after in ((0o600, 0o600), (0o664, 0o664), (0o444, 0o644)):  # (never one the game can't write)
                path.chmod(mode)
                gff.write_atomic(str(path), b"again")
                self.assertEqual(path.stat().st_mode & 0o777, after)

    def test_a_folder_that_cannot_be_written_is_said_at_once(self):
        """tempfile.mkstemp goes on trying names there on Windows: Wake of the Ravager in a read-only folder hung the
        Loader without a word. The real folder on Windows, and its refusal played on any system."""
        writers = {"a save": lambda: gff.write_atomic(str(self.root / "SAVE01.SAV"), b"new"),
                   "the settings": lambda: launch.save_settings({}),
                   "a search": lambda: search.SearchSession("u8", {}).save(str(self.root / "search.json"))}
        self.patch(launch, "SETTINGS", str(self.root / "settings.json"))
        for what, write in writers.items():
            tries = []

            def refused(path, *args, **kw):
                if tries:
                    raise AssertionError("tried again")
                tries.append(path)
                raise PermissionError(13, "read-only", path)
            with self.subTest(what=what), mock.patch.object(os, "name", "nt"), mock.patch.object(os, "open", refused), \
                    self.assertRaises(PermissionError):
                write()
        if not LINKS:
            who = os.environ["USERNAME"]
            subprocess.run(["icacls", str(self.root), "/deny", f"{who}:(OI)(CI)(WD,AD)"], check=True, capture_output=True)
            try:
                for what, write in writers.items():
                    with self.subTest(what=what, real=True), self.assertRaises(PermissionError):
                        write()
            finally:
                subprocess.run(["icacls", str(self.root), "/remove:d", who], check=True, capture_output=True)

    @unittest.skipUnless(LINKS, "links")
    def test_the_folder_is_flushed_too(self):
        flushed = []
        real = os.fsync

        def fsync(fd):
            flushed.append(os.path.realpath(f"/proc/self/fd/{fd}") if os.path.isdir("/proc/self/fd") else str(self.root))
            real(fd)
        with mock.patch.object(os, "fsync", fsync):
            gff.write_atomic(str(self.root / "SAVE01.SAV"), b"new")
        self.assertEqual(flushed[-1], str(self.root))
        with mock.patch.object(os, "fsync", side_effect=[None, OSError(22, "not on this system")]):
            gff.write_atomic(str(self.root / "SAVE01.SAV"), b"newer")  # (the file is in place: no failure)
        self.assertEqual((self.root / "SAVE01.SAV").read_bytes(), b"newer")

    @unittest.skipUnless(LINKS, "links")
    def test_a_linked_save_stays_a_link(self):
        """A slot linked to a synced folder: the save goes there. The mod's copies of the game's files never
        write through a link: it could lead to the game's own."""
        game, synced = self.game(), self.root / "synced"
        synced.mkdir()
        there = synced / "SAVE01.SAV"
        there.write_bytes(save("Before"))
        (game / "SAVE01.SAV").symlink_to(there)
        copy = self.root / "copy.SAV"
        copy.write_bytes(save("Another"))
        namedsaves.restore(str(copy), str(game), 1, 1, folder=str(self.root / "named"))
        self.assertTrue((game / "SAVE01.SAV").is_symlink())
        self.assertEqual(there.read_bytes(), copy.read_bytes())
        self.assertEqual(sorted(os.listdir(synced)), ["SAVE01.SAV", folderlock.NAME])
        original, made = game / "DSUN.EXE", self.root / "DSUNLOG.EXE"
        made.symlink_to(original)
        gff.write_atomic(str(made), b"patched")
        self.assertEqual((original.read_bytes(), made.read_bytes(), made.is_symlink()), (b"MZ", b"patched", False))


class CopiesOfTwoGames(Folders):
    """The named copies, and whose each is."""

    def setUp(self):
        super().setUp()
        self.patch(ownsaves, "SETTLED", 0)

    def test_another_games_copies_are_kept(self):
        named, first, second = str(self.root / "named"), self.game("first"), self.game("second")
        for game, name in ((first, "Before the arena"), (second, "Elsewhere")):
            (game / "SAVE01.SAV").write_bytes(save(name))
            os.utime(game / "SAVE01.SAV", (1000, 1000))
        for game in (first, second, first, second, first):  # (chosen in turn: no pile of the same copies)
            namedsaves.sync(str(game), named)
        self.assertEqual(copies(named), ["Page 1 slot 01 - Before the arena.SAV"])
        self.assertEqual(earlier(named), {f"Page 1 slot 01 - {n}.SAV": save(n) for n in ("Before the arena", "Elsewhere")})

    def test_a_backup_of_the_game_put_back(self):
        """The slot's save older than its copy: the copy may be the last of the later one, whatever their names."""
        for later in ("Draj", "Tyr"):
            with self.subTest(later=later):
                named, game, backup = str(self.root / f"named {later}"), self.game(later), self.root / f"backup {later}"
                early, late = save("Tyr"), save(later) + b"day 40"
                (game / "SAVE01.SAV").write_bytes(early)
                os.utime(game / "SAVE01.SAV", (1000, 1000))
                namedsaves.sync(str(game), named)
                shutil.copytree(game, backup)
                (game / "SAVE01.SAV").write_bytes(late)
                os.utime(game / "SAVE01.SAV", (2000, 2000))
                self.assertTrue(namedsaves.sync(str(game), named))
                shutil.rmtree(game)
                backup.rename(game)
                namedsaves.sync(str(game), named)
                self.assertEqual(Path(named, "Page 1 slot 01 - Tyr.SAV").read_bytes(), early)
                self.assertEqual(earlier(named)[f"Page 1 slot 01 - {later}.SAV"], late)

    def test_another_game_at_the_same_path(self):
        """A game installed again, its save of the same time or a later one (#1760)."""
        for times in ((1000, 1000), (1000, 2000)):
            with self.subTest(times=times):
                named, game = str(self.root / f"named {times}"), self.game()
                for name, when in zip(("Before the arena", "Another campaign"), times):
                    (game / "SAVE01.SAV").write_bytes(save(name))
                    os.utime(game / "SAVE01.SAV", (when, when))
                    namedsaves.sync(str(game), named)
                    shutil.rmtree(game)
                    game = self.game()
                shutil.rmtree(game)
                self.assertEqual(copies(named), ["Page 1 slot 01 - Another campaign.SAV"])
                self.assertEqual(earlier(named), {"Page 1 slot 01 - Before the arena.SAV": save("Before the arena")})

    def test_an_area_tests_saves_are_not_copied(self):
        game, named = self.game(), str(self.root / "named")
        self.patch(areatest, "KEPT", self.root / "area-test-saves")
        (game / "SAVE01.SAV").write_bytes(save("Mine"))
        os.utime(game / "SAVE01.SAV", (1000, 1000))
        namedsaves.sync(str(game), named)
        (game / "SAVE01.SAV").unlink()  # (deleted since: the copy is the last one)
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        test.keep_saves(str(game))
        (game / "SAVE01.SAV").write_bytes(save("In the test"))
        os.utime(game / "SAVE01.SAV", (2000, 2000))
        self.assertEqual(namedsaves.sync(str(game), named), [])
        test.restore_saves()
        self.assertIn("Page 1 slot 01 - Mine.SAV", os.listdir(named))

    def test_a_save_is_put_in_no_slot_of_a_game_another_loader_has(self):
        game = self.game()
        (game / "SAVE01.SAV").write_bytes(save("Mine"))
        copy = self.root / "copy.SAV"
        copy.write_bytes(save("Another"))
        self.holder(game)
        with self.assertRaisesRegex(OSError, "already started or followed"):
            namedsaves.restore(str(copy), str(game), 1, 1, folder=str(self.root / "named"))
        self.assertEqual((game / "SAVE01.SAV").read_bytes(), save("Mine"))


class Names(Folders):
    def setUp(self):
        super().setUp()
        self.folder, self.named = self.game(), str(self.root / "named")
        self.path = self.folder / "SAVE01.SAV"

    def put(self, name, age):
        self.path.write_bytes(save(name))
        os.utime(self.path, (time.time() - age,) * 2)

    def test_a_save_still_being_written_waits(self):
        now = [1000.0]
        with mock.patch.object(ownsaves.time, "monotonic", lambda: now[0]):
            for n, age in enumerate((0, 10, -60, -86400, 7200, 10 ** 8)):  # (a shared drive's clock behind this one's, or ahead)
                self.put(f"Half of it {n}", age)
                self.assertEqual(namedsaves.sync(str(self.folder), self.named), [])
                now[0] += 1.9
                self.assertEqual(namedsaves.sync(str(self.folder), self.named), [])
                self.put(f"Whole {n}", age)
                now[0] += 1.9
                self.assertEqual(namedsaves.sync(str(self.folder), self.named), [])
                now[0] += 2
                self.assertEqual(namedsaves.sync(str(self.folder), self.named), [f"Page 1 slot 01 - Whole {n}.SAV"])
        self.assertNotIn("Half", " ".join(earlier(self.named)))

    def test_a_save_of_the_same_date_with_other_bytes_waits(self):
        """A drive that counts by two seconds gives two writes one date."""
        now, when = [1000.0], time.time()
        with mock.patch.object(ownsaves.time, "monotonic", lambda: now[0]):
            for name in ("Half", "Full"):
                self.path.write_bytes(save(name))
                os.utime(self.path, (when, when))
                self.assertEqual(namedsaves.sync(str(self.folder), self.named), [])
                now[0] += 2
            self.assertEqual(namedsaves.sync(str(self.folder), self.named), ["Page 1 slot 01 - Full.SAV"])

    def test_a_save_changed_as_it_is_read_waits(self):
        self.put("Read", 7200)
        real, looks = os.fstat, []

        def fstat(fd):
            looks.append(fd)
            if len(looks) == 2:
                self.path.write_bytes(save("Written meanwhile, and longer"))
            return real(fd)
        with mock.patch.object(os, "fstat", fstat):
            self.assertEqual(namedsaves.sync(str(self.folder), self.named), [])

    def test_a_long_name_is_cut_not_left_out(self):
        self.patch(ownsaves, "SETTLED", 0)
        for name in ("A" * 300, "\xe9" * 300):
            self.put(name, 7200)
            made, = namedsaves.sync(str(self.folder), self.named)
            self.assertLess(len(namedsaves._dated(made, 0).encode()), 240)
            self.assertEqual(copies(self.named), [made])
            copy = os.path.join(self.named, made)
            self.path.write_bytes(save("Other"))
            namedsaves.restore(copy, str(self.folder), 1, 1, folder=self.named)
            shutil.rmtree(self.named)


class Pictures(unittest.TestCase):
    def test_a_pictures_size_is_checked_before_it_is_made(self):
        head = struct.pack("<IHI", 0, 1, 10)
        for size in ((65535, 65535), (65535, 1000), (1000, 65535)):
            with self.subTest(size=size):
                with self.assertRaises(ValueError):
                    art.decode_frame(head + struct.pack("<HH", *size) + b"\xff")
                with self.assertRaises(ValueError):
                    wotrart.decode_plnr(head + struct.pack("<HH", *size) + wotrart.PLNR + b"\x01" + bytes(20))


if __name__ == "__main__":
    unittest.main()
