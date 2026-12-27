"""No save is ever lost by the Loader's copying (the review of 2026-12-26, #1745 to #1761). A named copy is never
written over or deleted, whatever goes wrong and whoever else copies; a slot is written over only while it has what
was seen there; what isn't a whole save isn't brought; an area test's list counts only as it was written, and no
more once its saves are back. The rules are in DEVELOPMENT-INTERNALS.md, "Whose a save is, and who may change it".
Run from the obsidian-edition folder with "python -m unittest tests.test_saves_kept"."""

import contextlib
import errno
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import areatest, folderlock, gff, launch, namedsaves, ownsaves, quicksave, ravager, ravtransfer  # noqa: E402
from dsloader.files import find_file  # noqa: E402
from test_namedsaves import earlier, save  # noqa: E402
from test_ravtransfer import _gff, listed, made_save  # noqa: E402
from test_save_guards import LINKS, Folders, copies  # noqa: E402

FIRST = "Page 1 slot 01 - "


class Stop(BaseException):
    """The Loader's process gone."""


def links():
    """A system or drive with no renaming that writes over nothing, but with hard links."""
    return mock.patch.object(gff, "_rename_new", lambda tmp, dest: False)


@contextlib.contextmanager
def no_links():
    """One with neither."""
    with links(), mock.patch.object(os, "link", side_effect=PermissionError(1, "Operation not permitted"), create=True):
        yield


class Copies(Folders):
    def setUp(self):
        super().setUp()
        self.patch(ownsaves, "SETTLED", 0)
        self.patch(areatest, "KEPT", self.root / "mod" / "area-test-saves").parent.mkdir()
        self.patch(areatest, "CURRENT", None)
        self.named = str(self.root / "named")

    def put(self, game, data, when=1000, name="SAVE01.SAV"):
        (game / name).write_bytes(data)
        os.utime(game / name, (when, when))

    def sync(self, game):
        return namedsaves.sync(str(game), self.named)

    def kept(self):
        """Every save in the copies' folder, wherever it is there."""
        return {path.read_bytes() for path in Path(self.named).rglob("*.SAV")}


class NamedCopies(Copies):
    def test_a_copy_whose_note_was_not_written(self):
        """#1746: nothing written beside the copies decides about them any more."""
        a, b = self.game("a"), self.game("b")
        self.put(a, save("A's"))
        self.sync(a)
        self.put(b, save("B's"), 2000)
        real = gff.write_atomic

        def full(dest, *args, **kw):
            if not dest.endswith(".SAV"):
                raise OSError(28, "No space left on device")
            return real(dest, *args, **kw)
        with mock.patch.object(gff, "write_atomic", full):
            self.sync(b)
        (b / "SAVE01.SAV").unlink()
        self.put(a, save("A's later"), 3000)
        self.sync(a)
        self.assertEqual(self.kept(), {save("A's"), save("B's"), save("A's later")})
        self.assertEqual({p.suffix for p in Path(self.named).rglob("*") if p.is_file()}, {".SAV"})
        self.assertEqual({p.name for p in b.iterdir()}, {"DSUN.EXE"})

    @unittest.skipUnless(LINKS, "links")
    def test_a_linked_slot_led_elsewhere(self):
        """#1747."""
        game = self.game()
        for n, name in enumerate(("First", "Second"), 1):
            there = self.root / f"sync-{name}"
            there.mkdir()
            self.put(there, save(name), n * 1000)
            (game / "SAVE01.SAV").unlink(missing_ok=True)
            (game / "SAVE01.SAV").symlink_to(there / "SAVE01.SAV")
            self.sync(game)
            (there / "SAVE01.SAV").unlink()
        self.assertEqual(copies(self.named), [FIRST + "Second.SAV"])
        self.assertEqual(earlier(self.named), {FIRST + "First.SAV": save("First")})

    def test_another_mod_folders_area_test(self):
        """#1748."""
        game, theirs = self.game(), areatest.KEPT
        self.put(game, save("Only copy"))
        self.sync(game)
        (game / "SAVE01.SAV").unlink()
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        test.keep_saves(str(game))
        self.put(game, save("Test"), 3000)
        with mock.patch.object(areatest, "KEPT", self.root / "mod 2" / "area-test-saves"):
            self.sync(game)
        self.assertEqual(areatest.KEPT, theirs)
        self.assertIsNone(test.restore_saves())
        self.assertFalse((game / "SAVE01.SAV").exists())
        self.assertIn(save("Only copy"), self.kept())

    def test_an_older_save_put_back_with_todays_date(self):
        """#1749."""
        game = self.game()
        for name, when in (("Early", 1000), ("Late", 2000), ("Early", 3000)):
            self.put(game, save(name), when)
            self.sync(game)
        self.assertEqual(copies(self.named), [FIRST + "Early.SAV"])
        self.assertEqual(self.kept(), {save("Early"), save("Late")})

    def test_a_save_stopped_half_way(self):
        """#1750: a writer that waits longer than a save is given to settle. What reads as whole may still not be."""
        game = self.game()
        self.put(game, save("Complete"))
        self.sync(game)
        self.put(game, save("Partial")[:-30])
        self.assertEqual(self.sync(game), [])
        self.assertEqual(copies(self.named), [FIRST + "Complete.SAV"])
        self.put(game, save("Partial"))
        self.sync(game)
        self.put(game, save("Partial") + b"the rest")
        self.sync(game)
        self.assertEqual(self.kept(), {save("Complete"), save("Partial"), save("Partial") + b"the rest"})

    def test_two_windows_that_finish_in_the_other_order(self):
        """#1757: window A stops just before its copy goes in; window B copies the save made since."""
        for names in (("Tyr", "Tyr"), ("Tyr", "Draj")):
            for olds in (0, 1):
                for gone in (False, True):
                    with self.subTest(names=names, olds=olds, gone=gone):
                        game, new = self.game(), save(names[1]) + b"new"
                        for n in range(olds):
                            self.put(game, save("Tyr") + b"%d" % n, n)
                            self.sync(game)
                        self.put(game, save(names[0]) + b"old", 1000)
                        real, ran = namedsaves.write_new, []

                        def late(dest, *args, **kw):
                            if not ran:
                                ran.append(dest)
                                self.put(game, new, 2000)
                                self.sync(game)
                                self.assertIn(new, {Path(self.named, name).read_bytes() for name in copies(self.named)})
                                if gone:
                                    (game / "SAVE01.SAV").unlink()
                            return real(dest, *args, **kw)
                        with mock.patch.object(namedsaves, "write_new", late):
                            self.sync(game)
                        self.assertEqual([Path(self.named, name).read_bytes() for name in copies(self.named)], [new])
                        self.assertEqual(len(self.kept()), 1 + olds)
                        shutil.rmtree(game)
                        shutil.rmtree(self.named)

    def test_a_copy_that_comes_at_the_last_moment(self):
        """The copy's own name taken between the last look and the renaming: neither is lost."""
        for drive in (contextlib.nullcontext, links, no_links):
            with self.subTest(drive=drive.__name__), drive():
                game = self.game()
                self.put(game, save("Tyr"))
                Path(self.named).mkdir()
                real = gff.put_new

                def last(tmp, dest):
                    Path(dest).write_bytes(b"another window's")
                    return real(tmp, dest)
                with mock.patch.object(gff, "put_new", last):
                    self.assertEqual(self.sync(game), [])
                self.assertEqual(Path(self.named, FIRST + "Tyr.SAV").read_bytes(), b"another window's")
                self.assertEqual(os.listdir(self.named), [FIRST + "Tyr.SAV"])
                self.assertEqual(self.sync(game), [FIRST + "Tyr.SAV"])
                self.assertEqual(self.kept(), {save("Tyr"), b"another window's"})
                shutil.rmtree(game)
                shutil.rmtree(self.named)

    def test_the_same_save_again_and_again_is_kept_once(self):
        a, b = self.game("a"), self.game("b")
        self.put(a, save("A's"))
        self.put(b, save("B's"))
        for _ in range(4):
            self.sync(a)
            self.sync(b)
        self.assertEqual(earlier(self.named), {FIRST + "A's.SAV": save("A's"), FIRST + "B's.SAV": save("B's")})

    def test_two_windows_that_move_the_same_save_away(self):
        """Each finds the other's to be a second one, and only then does either take its own away."""
        Path(self.named).mkdir()
        both, real = threading.Barrier(2, timeout=30), namedsaves._kept_already

        def together(*args, **kw):
            both.wait()
            found = real(*args, **kw)
            both.wait()
            return found
        names = [FIRST + "Tyr.SAV", "page 1 slot 01 - Tyr too.SAV"]
        for name in names:
            Path(self.named, name).write_bytes(save("Tyr"))
        with mock.patch.object(namedsaves, "_kept_already", together):
            windows = [threading.Thread(target=namedsaves._to_earlier, args=(self.named, name)) for name in names]
            for window in windows:
                window.start()
            for window in windows:
                window.join()
        self.assertEqual(list(earlier(self.named).values()), [save("Tyr")])

    def test_a_copy_that_is_one_file_with_its_slot(self):
        """A tool that finds files alike may make them one: the game writes in place, and the copy changes with it."""
        game = self.game()
        self.put(game, save("Tyr"))
        self.sync(game)
        copy = next(Path(self.named).glob("*.SAV"))
        copy.unlink()
        os.link(game / "SAVE01.SAV", copy)
        self.sync(game)
        self.assertEqual(self.sync(game), [])  # (once)
        with open(game / "SAVE01.SAV", "r+b") as f:  # (the game's next save)
            f.write(save("Draj"))
        self.sync(game)
        self.assertLessEqual({save("Tyr"), save("Draj")}, self.kept())

    def test_names_taken_by_something_else(self):
        """A file called "Earlier saves", and a link to nowhere with a copy's name: the slot is still copied."""
        game = self.game()
        self.put(game, save("Tyr"))
        self.sync(game)
        Path(self.named, namedsaves.EARLIER).write_bytes(b"a file")
        self.put(game, save("Draj"))
        self.sync(game)
        self.assertEqual(self.kept() - {b"a file"}, {save("Tyr"), save("Draj")})
        if LINKS:
            copy = next(Path(self.named).glob("Page*.SAV"))
            copy.unlink()
            copy.symlink_to(self.root / "away")
            self.sync(game)
            self.assertEqual(copy.read_bytes(), save("Draj"))
            self.assertFalse(copy.is_symlink())
            Path(self.named, namedsaves.EARLIER).unlink()
            Path(self.named, namedsaves.EARLIER).symlink_to(self.root / "away")
            self.put(game, save("Urik"))
            self.sync(game)
            self.assertLessEqual({save("Draj"), save("Urik")}, {p.read_bytes() for p in Path(self.named).rglob("*.SAV") if p.is_file()})
            self.assertEqual(next(Path(self.named).glob("Page*.SAV")).read_bytes(), save("Urik"))

    def test_a_copy_whose_folder_was_not_written(self):
        """The disk couldn't: at the next try the copy is there, and counts once its folder is written."""
        game, copy = self.game(), self.root / "copy.SAV"
        copy.write_bytes(save("Draj"))
        self.put(game, save("Tyr"))
        real = gff.flush_folder

        def flush(folder):
            if folder.endswith(namedsaves.EARLIER):
                raise OSError(errno.EIO, "Input/output error")
            real(folder)
        with mock.patch.object(gff, "flush_folder", flush), mock.patch.object(namedsaves, "flush_folder", flush):
            for _ in range(3):
                with self.assertRaises(OSError):
                    namedsaves.restore(str(copy), str(game), 1, 1, self.named)
                self.assertEqual((game / "SAVE01.SAV").read_bytes(), save("Tyr"))
        namedsaves.restore(str(copy), str(game), 1, 1, self.named)
        self.assertEqual(list(earlier(self.named).values()), [save("Tyr")])

    def test_a_copy_moved_to_a_folder_that_was_not_written(self):
        """No double of it is deleted then."""
        game = self.game()
        for name in ("Tyr", "Draj", "Tyr", "Draj"):
            self.put(game, save(name))
            self.sync(game)
        before = sorted(earlier(self.named).values())
        self.put(game, save("Tyr"))
        with mock.patch.object(namedsaves, "flush_folder", side_effect=OSError(errno.EIO, "Input/output error")):
            self.sync(game)
        self.assertGreater(len(earlier(self.named)), len(before))

    @unittest.skipUnless(LINKS, "links")
    def test_a_link_to_the_only_copy_is_no_second_one(self):
        game = self.game()
        self.put(game, save("Tyr"))
        self.sync(game)
        folder = Path(self.named, namedsaves.EARLIER)
        folder.mkdir()
        dated = namedsaves._dated(FIRST + "Tyr.SAV", 1000)
        (folder / dated.replace(".SAV", " (2).SAV")).write_bytes(b"in the way")
        (folder / dated).symlink_to(folder / dated.replace(".SAV", " (3).SAV"))
        self.put(game, save("Draj"))
        self.sync(game)
        self.assertEqual(self.kept(), {save("Tyr"), save("Draj"), b"in the way"})

    def test_a_file_missed_for_a_moment(self):
        """"No such file" said once is no "nothing there"."""
        game, real = self.game("game"), os.listdir
        self.put(game, save("Tyr"))
        path = game / "SAVE01.SAV"

        def missed(folder):
            looks.append(folder)
            if len(looks) == 1:
                raise FileNotFoundError(2, "No such file or directory")
            return real(folder)
        for ask, want in ((lambda: find_file(str(game), "SAVE01.SAV", sure=True), str(path)),
                          (lambda: ravager.sheet_files(str(game)), [str(path)])):
            looks = []
            with mock.patch.object(os, "listdir", missed):
                self.assertEqual(ask(), want)

    @unittest.skipUnless(LINKS, "links")
    def test_links_that_lead_nowhere(self):
        """A cloud_saves whose drive is away: where the game saves can't be told. A slot: its save is made there."""
        game = self.game("game")
        away = self.root / "away.SAV"
        (game / "SAVE01.SAV").symlink_to(away)
        gff.write_save(str(game / "SAVE01.SAV"), save("Tyr"), None)
        self.assertEqual((away.read_bytes(), (game / "SAVE01.SAV").is_symlink()), (save("Tyr"), True))
        (game / "cloud_saves").symlink_to(self.root / "nowhere")
        with self.assertRaisesRegex(OSError, "isn't there now"):
            namedsaves.saves_dir(str(game), False, sure=True)

    def test_a_look_that_fails_is_no_nothing_for_an_area_test(self):
        """Not for a save, nor for which folder is a game's."""
        game = self.game("game")
        cloud = game / "cloud_saves"
        cloud.mkdir(exist_ok=True)
        (game / "DSUN.EXE").write_bytes(b"")
        self.put(cloud, save("Tyr"))
        self.assertEqual(len(areatest._saves([cloud])), 1)
        self.assertTrue(areatest._holds_saves(cloud))
        for name, ask in (("stat", lambda: areatest._saves([cloud])), ("lstat", lambda: areatest._testable([cloud])),
                          ("stat", lambda: areatest._holds_saves(cloud)), ("listdir", lambda: areatest._holds_saves(cloud))):
            with mock.patch.object(os, name, side_effect=OSError(5, "Input/output error")), self.assertRaises(OSError):
                ask()

    def test_a_stop_at_any_step(self):
        """Whatever the copies' folder had, it has yet: at each opening, renaming, link, flush and removal, the process
        gone or the disk full, on a drive with hard links and one without."""
        changes = ("open", "replace", "rename", "link", "unlink", "remove", "fsync", "mkdir", "utime")
        full, held = (lambda: OSError(28, "No space left on device")), (lambda: PermissionError(13, "held"))
        for drive, error, steps in ((links, Stop, changes), (no_links, Stop, changes),
                                    (contextlib.nullcontext, held, changes), (no_links, full, (*changes, "stat", "listdir"))):
            with self.subTest(drive=drive.__name__, error=error):
                at = 0
                while True:
                    a, b, other = self.game("a"), self.game("b"), self.root / "other.SAV"
                    other.write_bytes(save("Put back"))
                    left, had, reached = [at], set(), []

                    def one(name, real):
                        def step(*args, **kw):
                            left[0] -= 1
                            if left[0] == -1 or left[0] < 0 and error is Stop:  # (no process: nothing after it either)
                                reached.append(real)
                                raise error()
                            return None if name == "fsync" else real(*args, **kw)
                        return step
                    acts = [lambda: self.put(a, save("Tyr")), lambda: self.sync(a), lambda: self.put(a, save("Tyr") + b"2"),
                            lambda: self.sync(a), lambda: self.put(b, save("Draj")), lambda: self.sync(b), lambda: self.sync(a),
                            lambda: namedsaves.restore(str(other), str(a), 1, 1, self.named), lambda: self.sync(a)]
                    with drive(), mock.patch("time.sleep"):
                        for n, act in enumerate(acts):
                            before = (a / "SAVE01.SAV").read_bytes() if n == 7 else None
                            with contextlib.ExitStack() as stack:
                                for name in steps if act not in (acts[0], acts[2], acts[4]) else ():
                                    if hasattr(os, name):
                                        stack.enter_context(mock.patch.object(os, name, one(name, getattr(os, name))))
                                with contextlib.suppress(Stop, OSError):
                                    act()
                            if error is Stop and reached:
                                left[0] = 10 ** 9  # (the next Loader)
                            now = self.kept() if os.path.isdir(self.named) else set()
                            self.assertLessEqual(had, now, (drive.__name__, at, n))
                            if before is not None:  # (what a restore took out of the slot is there or kept)
                                self.assertIn(before, now | {(a / "SAVE01.SAV").read_bytes()}, (drive.__name__, at))
                            had = now
                            folderlock.release()
                    for game in (a, b):
                        shutil.rmtree(game)
                    shutil.rmtree(self.named)
                    if not reached:
                        break
                    at += 1
                self.assertGreater(at, 30)

    def test_many_windows_at_once(self):
        """Four processes that copy two games' saves to one folder as fast as they can: each save one of them copied
        is there at the end."""
        window = """
import os, random, sys
sys.path[:0] = sys.argv[1:3]
from dsloader import namedsaves, ownsaves
from test_namedsaves import save
ownsaves.SETTLED = 0
named, game, me = sys.argv[3:6]
for n in range(60):
    if random.random() < 0.6:
        slot = os.path.join(game, "SAVE01.SAV")
        with open(slot + me, "wb") as f:
            f.write(save(random.choice(("Tyr", "Draj"))) + f"{me} {n}".encode())
        os.utime(slot + me, (random.randrange(5) * 60,) * 2)
        try:
            os.replace(slot + me, slot)
        except PermissionError:
            pass  # (Windows: another window reads it)
    here = os.path.join(named, namedsaves.EARLIER)
    for name in namedsaves.sync(game, named):
        print("copied", flush=True)
"""
        a, b = self.game("a"), self.game("b")
        seen = set()
        procs = [subprocess.Popen([sys.executable, "-c", window, HERE, os.path.join(HERE, "tests"), self.named,
                                   str(random.choice((a, b))), str(n)], stdout=subprocess.PIPE, text=True) for n in range(4)]
        while any(proc.poll() is None for proc in procs):
            for path in Path(self.named).rglob("*.SAV") if os.path.isdir(self.named) else ():
                with contextlib.suppress(OSError):
                    seen.add(path.read_bytes())
        self.assertEqual([proc.communicate()[0].count("copied") > 5 and proc.returncode for proc in procs], [0] * 4)
        self.assertGreater(len(seen), 20)
        self.assertEqual(seen - self.kept() - {b""}, set())  # (an empty file: a name claimed)


class SlotsWritten(Copies):
    def test_a_slot_saved_while_windows_refuses_the_replacement(self):
        """#1745: the game saves during the wait before the next try."""
        game, copy = self.game(), self.root / "Restore.SAV"
        self.put(game, save("Original"))
        copy.write_bytes(save("Restore"))
        real, tries = gff._swap, []

        def held(tmp, dest):
            if dest == str(game / "SAVE01.SAV"):
                tries.append(dest)
                if len(tries) == 1:
                    raise PermissionError(13, "held")
            return real(tmp, dest)
        with mock.patch.object(gff, "_swap", held), \
                mock.patch("time.sleep", side_effect=lambda _: tries and self.put(game, save("Just saved"), 2000)), \
                self.assertRaisesRegex(OSError, "being changed by another program"):
            namedsaves.restore(str(copy), str(game), 1, 1, self.named)
        self.assertEqual(tries, [str(game / "SAVE01.SAV")])
        self.assertEqual((game / "SAVE01.SAV").read_bytes(), save("Just saved"))
        self.assertEqual(self.kept(), {save("Original")})

    @unittest.skipUnless(LINKS, "links")
    def test_a_slot_that_is_a_link_to_its_only_copy(self):
        """#1805: the file about to be written over is no second one, by whatever way it is reached."""
        game, other = self.game(), self.root / "Restore.SAV"
        only = Path(self.named) / namedsaves.EARLIER / "Page 1 slot 01 - Only - 2023-11-14 22.13.SAV"
        only.parent.mkdir(parents=True)
        only.write_bytes(save("Only"))
        (self.root / "way").symlink_to(only.parent)
        other.write_bytes(save("Restore"))
        for way in (only.parent, self.root / "way"):
            with self.subTest(way=way.name):
                only.write_bytes(save("Only"))
                (game / "SAVE01.SAV").unlink(missing_ok=True)
                (game / "SAVE01.SAV").symlink_to(way / only.name)
                namedsaves.restore(str(other), str(game), 1, 1, self.named)
                self.assertEqual((game / "SAVE01.SAV").read_bytes(), save("Restore"))
                self.assertIn(save("Only"), self.kept())
        self.assertEqual(len(list(only.parent.glob("*.SAV"))), 2)  # (and the one of its own is found the next time)

    def test_a_save_put_in_a_slot_while_it_is_written(self):
        """#1807: a folder kept alike with another writes in place, and stops for a moment: never part of one save and part
        of another in the slot."""
        self.patch(ownsaves, "SETTLED", 1.0)
        game, source = self.game(), self.root / "Synced.SAV"
        old, new = save("Before"), save("Behind")
        cut = next(n for n, (a, b) in enumerate(zip(old, new)) if a != b) + 2
        self.assertEqual(len(old), len(new))
        for pause, more in ((0.4, 1), (0.4, 8)):  # (done soon; or going on)
            with self.subTest(more=more):
                source.write_bytes(old)
                begun = threading.Event()

                def write():
                    with open(source, "r+b", buffering=0) as f:
                        f.write(new[:cut])
                        begun.set()
                        for n in range(more):
                            time.sleep(pause)
                            f.seek(cut)
                            f.write(new[cut:] if n == more - 1 else os.urandom(3))
                writer = threading.Thread(target=write)
                writer.start()
                begun.wait()
                try:
                    if more == 1:
                        self.assertEqual(namedsaves.restore(str(source), str(game), 1, 1, self.named), "Behind")
                    else:
                        with self.assertRaisesRegex(OSError, "Synced.SAV is being saved at this moment"):
                            namedsaves.restore(str(source), str(game), 1, 1, self.named)
                finally:
                    writer.join()
                self.assertEqual((game / "SAVE01.SAV").read_bytes(), new)

    @unittest.skipUnless(os.name == "nt", "Windows refuses to replace a file that is open")
    def test_a_slot_held_open_and_then_saved(self):
        """#1745 with nothing pretended but the moment: another program has the slot open, lets go of it, and the game
        saves there."""
        game, copy = self.game(), self.root / "Restore.SAV"
        self.put(game, save("Original"))
        copy.write_bytes(save("Restore"))
        held, real, refused = open(game / "SAVE01.SAV", "rb"), gff._swap, []
        self.addCleanup(held.close)

        def replace(tmp, dest):
            try:
                real(tmp, dest)
            except PermissionError:
                refused.append(dest)
                raise

        def wait(_):
            if refused:
                held.close()
                self.put(game, save("Just saved"), 2000)
        with mock.patch.object(gff, "_swap", replace), mock.patch("time.sleep", wait), \
                self.assertRaisesRegex(OSError, "being changed by another program"):
            namedsaves.restore(str(copy), str(game), 1, 1, self.named)
        self.assertEqual(refused, [str(game / "SAVE01.SAV")])
        self.assertEqual((game / "SAVE01.SAV").read_bytes(), save("Just saved"))
        self.assertEqual(self.kept(), {save("Original")})

    @unittest.skipUnless(LINKS, "links")
    def test_a_linked_slot_whose_folder_cannot_be_listed(self):
        """The lock of the folder it leads to is asked for all the same, and the link looked at to the last."""
        game, theirs, other = self.game(), self.game("theirs"), self.root / "Restore.SAV"
        self.put(theirs, save("Theirs"))
        (game / "SAVE01.SAV").symlink_to(theirs / "SAVE01.SAV")
        other.write_bytes(save("Restore"))
        real = os.listdir

        def unlisted(folder="."):
            if str(folder) == str(game):
                raise PermissionError(13, "Permission denied")
            return real(folder)
        put_back = lambda: namedsaves.restore(str(other), str(game), 1, 1, self.named)
        holder = self.holder(theirs)
        with mock.patch.object(os, "listdir", unlisted):
            with self.assertRaisesRegex(OSError, "already started or followed"):
                put_back()
            holder.stdin.close()
            holder.wait()
            keep, elsewhere = namedsaves._keep, self.game("elsewhere")
            self.put(elsewhere, save("Theirs"))

            def led_away(*args):
                keep(*args)
                (game / "SAVE01.SAV").unlink()
                (game / "SAVE01.SAV").symlink_to(elsewhere / "SAVE01.SAV")
            with mock.patch.object(namedsaves, "_keep", led_away), self.assertRaisesRegex(OSError, "leads to another place"):
                put_back()
            self.assertEqual([(f / "SAVE01.SAV").read_bytes() for f in (theirs, elsewhere)], [save("Theirs")] * 2)
            put_back()
        self.assertEqual((elsewhere / "SAVE01.SAV").read_bytes(), save("Restore"))

    def test_a_temporary_file_changed_before_it_has_its_name(self):
        """Cut off, or another put there: it never becomes the save, and another's is left alone."""
        slot, real = self.game() / "SAVE01.SAV", gff.replace_retried
        slot.write_bytes(b"before")

        def cut(tmp):
            with open(tmp, "r+b") as f:
                f.truncate(2)

        def swapped(tmp):
            os.remove(tmp)
            Path(tmp).write_bytes(b"somebody's file")
        for damage in (cut, swapped):
            def put(tmp, *args):
                damage(tmp)
                return real(tmp, *args)
            with self.subTest(damage=damage.__name__), mock.patch.object(gff, "replace_retried", put), \
                    self.assertRaises(gff.Changed):
                gff.write_save(str(slot), b"after", b"before")
            self.assertEqual(slot.read_bytes(), b"before")
        self.assertIn(b"somebody's file", [p.read_bytes() for p in slot.parent.iterdir()])

    def test_a_look_that_fails_as_a_save_is_put_in_a_slot(self):
        """Each look at the game's folder or its cloud_saves in turn: the slot is written where the game has it, or not
        at all, and what it had is kept."""
        copy = self.root / "copy.SAV"
        copy.write_bytes(save("Draj"))
        for name in ("stat", "listdir"):
            real = getattr(os, name)
            for at in range(200):
                game, left = self.game(f"{name} {at}"), [at]
                (game / "cloud_saves").mkdir()
                self.put(game / "cloud_saves", save("Tyr"))
                named = str(self.root / f"named {name} {at}")

                def look(path=".", *args, **kw):
                    if str(path).startswith(str(game)):
                        left[0] -= 1
                        if left[0] == -1:
                            raise OSError(errno.EIO, os.strerror(errno.EIO))
                    return real(path, *args, **kw)
                slot, done = game / "cloud_saves" / "SAVE01.SAV", False
                with mock.patch.object(os, name, look), contextlib.suppress(OSError):
                    namedsaves.restore(str(copy), str(game), 1, 1, named)
                    done = True
                self.assertFalse((game / "SAVE01.SAV").exists(), (name, at))
                if done:
                    self.assertEqual(slot.read_bytes(), save("Draj"))
                    self.assertEqual(list(earlier(named).values()), [save("Tyr")])
                else:
                    self.assertEqual(slot.read_bytes(), save("Tyr"))
                if left[0] >= 0:
                    break
            self.assertGreater(at, 1)

    @unittest.skipIf(os.path.exists(__file__.swapcase()), "one name here")
    def test_a_folder_that_cannot_be_listed_at_the_last_look(self):
        """Whether the save is there in small letters can't be told then."""
        game = self.game()
        self.put(game, save("Tyr"), name="save01.sav")
        with mock.patch.object(os, "listdir", side_effect=OSError(errno.EIO, "Input/output error")), \
                self.assertRaises(OSError):
            gff.write_save(str(game / "SAVE01.SAV"), save("Draj"), None)
        self.assertEqual(sorted(p.name for p in game.iterdir()), ["DSUN.EXE", "save01.sav"])

    def test_the_rosters_backup_is_never_written_over(self):
        """Not where the look for it fails either (#1764's kind)."""
        path = self.game() / "CHARSAVE.GFF"
        backup = Path(f"{path}.BAK")
        backup.write_bytes(b"from before the first transfer")
        with mock.patch("builtins.open", side_effect=OSError(errno.EIO, "Input/output error")):
            ravtransfer.kept_backup(str(path), b"now")
        self.assertEqual((backup.read_bytes(), Path(f"{path}.BAK-2").read_bytes()), (b"from before the first transfer", b"now"))

    def test_a_slot_the_game_is_writing_as_a_save_is_put_in_it(self):
        """It is waited for, and kept; one that goes on changing stops it."""
        self.patch(ownsaves, "SETTLED", 0.2)
        game, copy, named = self.game(), self.root / "copy.SAV", str(self.root / "named")
        copy.write_bytes(save("Draj"))
        slot = game / "SAVE01.SAV"
        slot.write_bytes(save("Half"))
        timer = threading.Timer(0.1, lambda: slot.write_bytes(save("Whole")))
        timer.start()
        namedsaves.restore(str(copy), str(game), 1, 1, named)
        timer.join()
        self.assertEqual((slot.read_bytes(), list(earlier(named).values())), (save("Draj"), [save("Whole")]))
        with mock.patch.object(ownsaves, "finished", return_value=None), self.assertRaisesRegex(OSError, "is being saved"):
            namedsaves.restore(str(copy), str(game), 1, 1, named)

    def test_a_quick_save_after_a_look_that_failed(self):
        """Each look in turn: the oldest slot, the next oldest where that one can't be told to be writable, or none. Never
        the first as if it were free."""
        game = self.game()
        (game / "cloud_saves").mkdir()
        for slot in quicksave.QUICK_SLOTS:
            self.put(game / "cloud_saves", save("Quick"), 9000 - slot, f"savq{slot:02d}.sav")
        oldest = max(quicksave.QUICK_SLOTS)
        right = oldest, oldest - 1, quicksave.UNKNOWN_AGE
        for name in ("stat", "listdir"):
            real = getattr(os, name)
            for at in range(100):
                left = [at]

                def look(path=".", *args, **kw):
                    left[0] -= 1
                    if left[0] == -1:
                        raise OSError(errno.EIO, os.strerror(errno.EIO))
                    return real(path, *args, **kw)
                with mock.patch.object(os, name, look):
                    self.assertIn(quicksave.next_slot(str(game), quicksave.QUICK_SLOTS), right, (name, at))
                if left[0] >= 0:
                    break
            self.assertGreater(at, 2)

    def test_a_folder_of_saves_that_cannot_be_listed_is_not_fitted(self):
        """The sequel's sheets: "none to fit" would start the game on saves it reads wrongly."""
        with mock.patch.object(os, "listdir", side_effect=OSError(errno.EIO, "Input/output error")), self.assertRaises(OSError):
            ravager.widen_files(str(self.game()))

    def test_the_systems_own_renaming_comes_first(self):
        """The one that writes over nothing, in one step: a drive without hard links has it too, and no empty file is
        left if the Loader is stopped."""
        folder = self.game()
        with mock.patch.object(os, "link", side_effect=AssertionError, create=True), \
                mock.patch.object(gff, "_claimed", side_effect=AssertionError):
            gff.write_new(str(folder / "SAVE01.SAV"), b"one")
            with self.assertRaises(FileExistsError):
                gff.write_new(str(folder / "SAVE01.SAV"), b"two")
        self.assertEqual((folder / "SAVE01.SAV").read_bytes(), b"one")
        self.assertEqual(sorted(os.listdir(folder)), ["DSUN.EXE", "SAVE01.SAV"])

    def test_an_empty_slot_saved_at_the_last_moment(self):
        """After the last look, in the renaming itself: a slot that was empty is never written over."""
        for drive in (contextlib.nullcontext, links, no_links):
            with self.subTest(drive=drive.__name__), drive():
                path = self.game() / "SAVE01.SAV"
                real = gff.put_new

                def last(tmp, dest):
                    path.write_bytes(b"just saved")
                    return real(tmp, dest)
                with mock.patch.object(gff, "put_new", last), self.assertRaises(OSError):
                    gff.write_save(str(path), b"brought", None)
                self.assertEqual(path.read_bytes(), b"just saved")
                self.assertEqual(sorted(os.listdir(path.parent)), ["DSUN.EXE", "SAVE01.SAV"])
                path.unlink()
                gff.write_save(str(path), b"brought", None, when=5 * 10 ** 9)
                self.assertEqual((path.read_bytes(), path.stat().st_mtime), (b"brought", 5))
                self.assertEqual(sorted(os.listdir(path.parent)), ["DSUN.EXE", "SAVE01.SAV"])
                shutil.rmtree(path.parent)


class Brought(Copies):
    """Saves copied to a folder of their own (ownsaves.bring) or from cloud_saves."""

    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "data")})
        env.start()
        self.addCleanup(env.stop)

    def own(self, game):
        return Path(ownsaves.folder(str(game)))

    def test_a_save_that_is_not_whole_is_left_for_a_later_start(self):
        """#1750: a writer that waits past the two seconds, then goes on."""
        game, whole = self.game(), save("Original")
        os.truncate(game / "DSUN.EXE", ravager.WOTR_SIZE)
        cloud = game / "cloud_saves"
        cloud.mkdir()
        for part in (b"ori", whole[:20], whole[:-1], b""):
            self.put(game, part)
            self.put(cloud, part, name="SAVE02.SAV")
            ownsaves.bring(str(game))
            self.assertEqual(ownsaves.bring_cloud(str(game), str(self.own(game))), [])
            self.assertEqual(os.listdir(self.own(game)), [])
        self.put(game, whole)
        self.put(cloud, whole, name="SAVE02.SAV")
        ownsaves.bring(str(game))
        self.assertEqual(ownsaves.bring_cloud(str(game), str(self.own(game))), ["SAVE02.SAV"])
        self.assertEqual([(self.own(game) / f"SAVE0{n}.SAV").read_bytes() for n in (1, 2)], [whole, whole])

    def test_a_save_left_out_of_a_slot_for_a_newer_one(self):
        """GOG's Shattered Lands: DOSBox shows cloud_saves' save, and the older one beside it was brought unsaid (round 9, 9S3)."""
        for ours, clouds, taken in (1000, 5000, "cloud"), (5000, 1000, "game"):
            game = self.game(taken)
            cloud, own = game / "cloud_saves", Path(ownsaves.folder(str(game)))
            shutil.rmtree(own, ignore_errors=True)
            cloud.mkdir()
            self.put(game, save("game"), ours)
            self.put(cloud, save("cloud"), clouds)
            for folder in game, cloud:
                self.put(folder, save("alike"), name="SAVE02.SAV")
            self.put(cloud, save("cloud 3"), name="SAVB03.SAV")
            for slot in (1, 2):
                self.put(cloud, save(f"Quick {slot}"), name=f"SAVQ0{slot}.SAV")
            ownsaves.bring(str(game))
            self.assertEqual({p.name: namedsaves.save_name(p.read_bytes()) for p in own.glob("*.SAV")},
                             {"SAVE01.SAV": taken, "SAVE02.SAV": "alike", "SAVB03.SAV": "cloud 3",
                              "SAVQ01.SAV": "Quick 1", "SAVQ02.SAV": "Quick 2"})
            left = (game if taken == "cloud" else cloud) / "SAVE01.SAV"
            self.assertIn(f"older ones were left out: {left}. To play one", ownsaves.not_brought())
            ownsaves.bring(str(game))
            self.assertIsNone(ownsaves.not_brought())
            (own / "SAVB03.SAV").unlink()  # (taken out by the player, as #1516)
            ownsaves.bring(str(game))
            self.assertFalse((own / "SAVB03.SAV").exists())

    def test_the_newer_save_not_finished_yet(self):
        """The slot waits for it: the older one would keep it."""
        game = self.game()
        cloud = game / "cloud_saves"
        cloud.mkdir()
        self.put(game, save("old"), 1000)
        self.put(cloud, save("new"), 5000)
        real = ownsaves.settled
        with mock.patch.object(ownsaves, "settled", lambda paths: {p: v for p, v in real(paths).items() if "cloud" not in p}):
            ownsaves.bring(str(game))
        self.assertEqual(list(self.own(game).glob("*.SAV")), [])
        self.assertIn("Another program was changing", ownsaves.not_brought())
        ownsaves.bring(str(game))
        self.assertEqual((self.own(game) / "SAVE01.SAV").read_bytes(), save("new"))

    def test_a_save_put_where_another_copys_test_has_the_games_folder(self):
        """The test's save was asked about, and kept as the player's (round 9, 9S5)."""
        game = self.game()
        self.put(game, save("Mine"))
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        with mock.patch.object(ownsaves, "folder", lambda *a, **k: None):
            test.keep_saves(str(game))
        self.put(game, save("Test"), 3000)
        copy = self.root / "best.SAV"
        copy.write_bytes(save("Best"))
        with self.assertRaises(OSError):
            namedsaves.restore(str(copy), str(game), 1, 1, self.named, False, False)
        self.assertNotIn(save("Test"), self.kept())

    def test_the_quick_saves_order_is_brought(self):
        """Before the saves, so that a start stopped half way knows it too."""
        game, saves = self.game(), {n: save(f"Quick {n}") for n in (1, 2, 3)}
        for slot, data in saves.items():
            self.put(game, data, 1000 * slot, quicksave.slot_file(slot))
        order = [[slot, hashlib.sha256(saves[slot]).hexdigest()] for slot in (2, 3, 1)]
        (game / quicksave.ORDER).write_text(json.dumps(order))
        with mock.patch.object(ownsaves, "_bring", side_effect=Stop), self.assertRaises(Stop):
            ownsaves.bring(str(game))
        self.assertEqual(quicksave.read_order(str(self.own(game))), order)
        own = ownsaves.bring(str(game))
        self.assertEqual(quicksave.newest_slot(str(game), order=quicksave.read_order(own)), 1)

    def test_a_bringing_stopped_half_way(self):
        """At every step, on every kind of drive: the next start brings the save, or has it."""
        steps = ("open", "replace", "rename", "link", "unlink", "remove", "utime", "chmod", "mkdir")
        for drive in (contextlib.nullcontext, links, no_links):
            for at in range(100):
                game, left = self.game(f"{drive.__name__} {at}"), [at]
                (game / "cloud_saves").mkdir()
                self.put(game, save("Mine"))
                self.put(game / "cloud_saves", save("Cloud's"), name="SAVE02.SAV")

                def one(real):
                    def step(*args, **kw):
                        left[0] -= 1
                        if left[0] < 0:
                            raise Stop  # (and nothing after it either)
                        return real(*args, **kw)
                    return step
                shutil.rmtree(self.root / "data", ignore_errors=True)

                def bring():
                    ownsaves.bring_cloud(str(game), ownsaves.bring(str(game)))
                with drive():
                    with contextlib.ExitStack() as stack:
                        for name in steps:
                            if hasattr(os, name):
                                stack.enter_context(mock.patch.object(os, name, one(getattr(os, name))))
                        with contextlib.suppress(Stop):
                            bring()
                    for path in self.own(game).glob("SAVE*.SAV") if self.own(game).exists() else ():
                        if not path.stat().st_size:
                            os.utime(path, (1000, 1000))  # (the next start is a while later)
                    bring()
                self.assertEqual([(self.own(game) / f"SAVE0{n}.SAV").read_bytes() for n in (1, 2)],
                                 [save("Mine"), save("Cloud's")], (drive.__name__, at))
                if left[0] >= 0:
                    break
            self.assertGreater(at, 8)

    def test_a_save_that_a_game_has_just_begun_to_write(self):
        """It is empty for a moment, and stays the game's: begun before the bringing, or before its last look. Whatever its
        date says: the drive's clock may be behind."""
        self.patch(ownsaves, "LEFT_EMPTY", 0.4)
        for late in (False, True):
            game = self.game(f"late {late}")
            shutil.rmtree(self.root / "data", ignore_errors=True)
            self.put(game, save("The game folder's"))
            slot, writing = self.own(game) / "SAVE01.SAV", []
            slot.parent.mkdir(parents=True)
            slot.write_bytes(b"")
            os.utime(slot, (1000, 1000))

            def begin(*_):
                if not writing:
                    writing.append(open(slot, "wb", buffering=0))
            if not late:
                begin()
                os.utime(slot, (1000, 1000))
                threading.Timer(0.1, lambda: writing[0].write(save("The game's own"))).start()
            with mock.patch.object(gff, "replace_retried", lambda *args, real=gff.replace_retried: (begin(), real(*args))) \
                    if late else contextlib.nullcontext():
                ownsaves.bring(str(game))
            self.assertTrue(writing)
            if late:
                writing[0].write(save("The game's own"))
            writing[0].close()
            self.assertEqual(slot.read_bytes(), save("The game's own"), late)

    def test_a_game_that_cannot_be_told_from_the_other(self):
        """An error as DSUN.EXE is looked for is no "not Wake": its saves aren't taken for Shattered Lands'."""
        game, real = self.game(), os.listdir
        os.truncate(game / "DSUN.EXE", ravager.WOTR_SIZE)
        self.assertEqual(self.own(game).name, ownsaves.NAMES[1])
        for act in (lambda: folderlock.hold(str(game), "test"), lambda: ownsaves.bring(str(game))):
            failed = []

            def once(path="."):
                if os.fspath(path) == str(game) and not failed:
                    failed.append(path)
                    raise OSError(errno.EIO, "Input/output error")
                return real(path)
            with mock.patch.object(os, "listdir", once), self.assertRaises((launch.GameBusy, OSError)):
                act()
            self.assertEqual(folderlock.PLAYED, {})

    def test_a_game_folder_that_cannot_be_looked_into_for_cloud_saves(self):
        """An error at any one time it is listed, or its cloud_saves is looked at, is no "there is none": no start, or one with its lock."""
        for name in ("listdir", "stat"):
            for nth in range(20):
                game, left = self.game(f"{name} {nth}"), [nth]
                (game / "cloud_saves").mkdir()
                self.put(game / "cloud_saves", save("Cloud's"))
                real, at = getattr(os, name), str(game if name == "listdir" else game / "cloud_saves")

                def one(path=".", *args, **kw):
                    if os.fspath(path) == at:
                        left[0] -= 1
                        if left[0] == -1:
                            raise OSError(errno.EIO, "Input/output error")
                    return real(path, *args, **kw)
                with mock.patch.object(os, name, one), contextlib.suppress(launch.GameBusy):
                    folderlock.hold(str(game), "test", True)
                    self.assertIn(str(game / "cloud_saves"), folderlock.PLAYED[str(game)], (name, nth))
                    self.assertIn(str((game / "cloud_saves").resolve() / folderlock.NAME), folderlock._HELD, (name, nth))
                folderlock.release()
                if left[0] >= 0:
                    break
            self.assertGreater(nth, 0)

    def test_cloud_saves_in_two_spellings_or_away(self):
        """Both are the game's as far as the Loader can tell, and a link to a drive that is away is no "there is none"."""
        game = self.game()
        (game / "cloud_saves").mkdir()
        if os.path.exists(game / "CLOUD_SAVES"):
            self.skipTest("one folder here")
        (game / "CLOUD_SAVES").mkdir()
        self.assertLessEqual({str(game / "cloud_saves"), str(game / "CLOUD_SAVES")}, set(ownsaves.played(str(game), True)))
        other = self.game("Other")
        (other / "cloud_saves").symlink_to(self.root / "away")
        with self.assertRaises(launch.GameBusy):
            folderlock.hold(str(other), "test", True)

    def test_a_cloud_save_made_again_as_it_was_brought(self):
        """The note is of the one that was copied, so the later one still comes once its slot is empty."""
        game = self.game()
        os.truncate(game / "DSUN.EXE", ravager.WOTR_SIZE)
        (game / "cloud_saves").mkdir()
        self.put(game / "cloud_saves", save("Early"))

        def brought(*read, real=ownsaves._bring):
            done = real(*read)
            self.put(game / "cloud_saves", save("Late"), 5000)
            return done
        with mock.patch.object(ownsaves, "_bring", brought):
            self.assertEqual(ownsaves.bring_cloud(str(game), ownsaves.bring(str(game))), ["SAVE01.SAV"])
        slot = self.own(game) / "SAVE01.SAV"
        self.assertEqual(slot.read_bytes(), save("Early"))
        slot.unlink()
        self.assertEqual(ownsaves.bring_cloud(str(game), str(slot.parent)), ["SAVE01.SAV"])
        self.assertEqual(slot.read_bytes(), save("Late"))

    def test_a_note_of_the_cloud_saves_that_cannot_be_read(self):
        """A save the player took out isn't brought back for it."""
        game = self.game()
        os.truncate(game / "DSUN.EXE", ravager.WOTR_SIZE)
        (game / "cloud_saves").mkdir()
        self.put(game / "cloud_saves", save("Taken out"))
        own = ownsaves.bring(str(game))
        self.assertEqual(ownsaves.bring_cloud(str(game), own), ["SAVE01.SAV"])
        os.remove(os.path.join(own, "SAVE01.SAV"))
        with mock.patch.object(json, "load", side_effect=OSError(errno.EIO, "Input/output error")):
            self.assertEqual(ownsaves.bring_cloud(str(game), own), [])
        self.assertEqual(ownsaves.bring_cloud(str(game), own), [])

    def test_the_sequel_in_dosbox_with_its_saves_elsewhere(self):
        """A Dark Sun Recompiled that can't play it hands it to DOSBox, which would play from the game folder's."""
        game = self.game()
        os.truncate(game / "DSUN.EXE", ravager.WOTR_SIZE)
        self.patch(launch, "RECOMPILED_NOW", str(self.root / "darksun-recompiled"))
        prepared = self.patch(launch, "_prepare_wotr")
        with self.assertRaisesRegex(launch.LaunchError, "DOSBox can't use the saves"):
            launch._launch_wotr(str(game), {})
        prepared.assert_not_called()

    def test_an_archive_with_nothing_in_it_is_no_save(self):
        game = self.game()
        self.put(game, _gff({}))
        self.assertEqual(gff.read_gff(_gff({})), {})
        ownsaves.bring(str(game))
        self.assertEqual(os.listdir(self.own(game)), [])

    @unittest.skipIf(os.path.exists(__file__.swapcase()), "a drive that tells no save01.sav from SAVE01.SAV")
    def test_a_save_in_small_letters_that_came_meanwhile(self):
        """#1759: from the game's folder and from cloud_saves."""
        game = self.game()
        (game / "cloud_saves").mkdir()
        self.put(game, save("old"))
        self.put(game / "cloud_saves", save("old"), name="SAVE02.SAV")
        real = ownsaves.settled

        def meanwhile(paths):
            read = real(paths)
            for path in read:
                self.put(self.own(game), save("new"), 2000, os.path.basename(path).lower())
            return read
        with mock.patch.object(ownsaves, "settled", meanwhile):
            ownsaves.bring(str(game))
            self.assertEqual(ownsaves.bring_cloud(str(game), str(self.own(game))), [])
        self.assertEqual(sorted(os.listdir(self.own(game))), ["save01.sav", "save02.sav"])
        self.assertEqual([namedsaves.slot_name(str(game), 1, slot) for slot in (1, 2)], ["new", "new"])

    def test_the_transfers_question_copies_nothing(self):
        """#1753: another Loader has the saves' folder, and the player is only asked."""
        game, copy = self.game(), self.root / "sl.SAV"
        os.truncate(game / "DSUN.EXE", ravager.WOTR_SIZE)
        copy.write_bytes(_gff(made_save()))
        roster = _gff(listed(38, b"Jenna"))
        self.put(game, roster, name="CHARSAVE.GFF")
        self.put(game, save("Mine"))
        self.own(game).mkdir(parents=True)
        self.holder(game)
        before = sorted(os.listdir(self.own(game)))
        same = ravtransfer.same_named_in(str(copy), str(game))
        self.assertEqual(same, [("Jenna", 38)])
        self.assertEqual(sorted(os.listdir(self.own(game))), before)
        with self.assertRaisesRegex(OSError, "already started or followed"):
            ravtransfer.take_party(str(copy), str(game), agreed=same)
        self.assertEqual(sorted(os.listdir(self.own(game))), before)

    def test_a_character_the_player_was_not_asked_about(self):
        """The roster changed between the question and the answer."""
        game, copy = self.game(), self.root / "sl.SAV"
        os.truncate(game / "DSUN.EXE", ravager.WOTR_SIZE)
        copy.write_bytes(_gff(made_save()))
        self.put(game, _gff(listed(38, b"Jenna")), name="CHARSAVE.GFF")
        same = ravtransfer.same_named_in(str(copy), str(game))
        self.own(game).mkdir(parents=True)
        now = _gff(listed(36, b"Jenna"))
        self.put(self.own(game), now, name="CHARSAVE.GFF")
        with mock.patch.object(ravtransfer, "load_sequel"), self.assertRaisesRegex(OSError, "changed since you were asked"):
            ravtransfer.take_party(str(copy), str(game), agreed=same)
        self.assertEqual((self.own(game) / "CHARSAVE.GFF").read_bytes(), now)
        self.assertFalse((self.own(game) / "CHARSAVE.GFF.BAK").exists())


class AreaTests(Copies):
    def setUp(self):
        super().setUp()
        self.patch(launch, "find_game_dir", lambda *a, **k: None)
        self.folder = self.game()
        self.put(self.folder, b"first")
        self.put(self.folder, b"second", name="SAVE02.SAV")

    def begun(self):
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        test.keep_saves(str(self.folder))
        for name in ("SAVE01.SAV", "SAVE02.SAV"):
            self.put(self.folder, b"the test's " + name.encode(), 3000, name)
        return test

    def saves(self):
        return {p.name: p.read_bytes() for p in areatest._saves([self.folder])}

    MINE = {"SAVE01.SAV": b"first", "SAVE02.SAV": b"second"}

    @contextlib.contextmanager
    def list_held(self):
        """saves.json held open by an antivirus: Windows deletes and replaces no such file."""
        unlink, replace = Path.unlink, os.replace
        path = areatest.KEPT / areatest.LIST

        def held(real, at):
            def step(*args, **kw):
                if str(args[at]) == str(path):
                    raise PermissionError(13, "held", str(path))
                return real(*args, **kw)
            return step
        with mock.patch.object(Path, "unlink", held(unlink, 0)), mock.patch.object(os, "replace", held(replace, 1)), \
                mock.patch("time.sleep"):
            yield

    def test_a_list_held_open_as_the_test_ends(self):
        """#1754: all are back, so that is the end of it, and what is saved after that is the player's."""
        test = self.begun()
        with self.list_held():
            self.assertIsNone(test.restore_saves())
            self.assertEqual(self.saves(), self.MINE)
            self.assertTrue((areatest.KEPT / areatest.LIST).exists())
            self.assertFalse(areatest.pending())
            self.assertIsNone(areatest.recover())
            with self.assertRaises(PermissionError):  # (another test needs the list's place)
                self.begun()
        self.assertEqual([p.name for p in self.folder.iterdir() if areatest.MARK in p.name], [])
        self.put(self.folder, b"played on", 4000)
        self.assertIsNone(areatest.recover())
        self.assertEqual(self.saves(), {**self.MINE, "SAVE01.SAV": b"played on"})
        self.assertEqual([p.name for p in areatest.KEPT.iterdir()], [areatest.FROM_TEST])
        self.assertIsNone(self.begun().restore_saves())  # (and the next test goes as ever)
        self.assertEqual(self.saves(), {**self.MINE, "SAVE01.SAV": b"played on"})

    def test_a_list_really_held_open(self):
        """#1754 with nothing pretended: Windows deletes no file another program has open."""
        test = self.begun()
        with open(areatest.KEPT / areatest.LIST, "rb"):
            self.assertIsNone(test.restore_saves())
            self.assertEqual((areatest.KEPT / areatest.LIST).exists(), os.name == "nt")
            self.assertFalse(areatest.pending())
            self.put(self.folder, b"played on", 4000)
            self.assertIsNone(areatest.recover())
        self.assertIsNone(areatest.recover())
        self.assertEqual(self.saves(), {**self.MINE, "SAVE01.SAV": b"played on"})
        self.assertEqual([p.name for p in areatest.KEPT.iterdir()], [areatest.FROM_TEST])

    def test_a_list_that_can_be_neither_put_away_nor_marked(self):
        """The mod's disk full too: the player is told, no game starts, and the next start ends it."""
        test = self.begun()
        real = gff.write_atomic

        def full(dest, *args, **kw):
            if dest.endswith(areatest.BACK):
                raise OSError(28, "No space left on device")
            return real(dest, *args, **kw)
        self.patch(launch, "GAME_LOCK", str(self.root / "game.lock"))
        self.patch(launch, "load_settings", lambda **kw: {})
        self.addCleanup(folderlock.release)
        started = self.patch(launch, "_launch")
        with self.list_held(), mock.patch.object(gff, "write_atomic", full):
            self.assertIn("are back, but", test.restore_saves())
            self.assertEqual(self.saves(), self.MINE)
            with self.assertRaisesRegex(launch.LaunchError, "are back, but"):
                launch.launch(str(self.folder), "Play")
        started.assert_not_called()
        self.assertEqual(self.saves(), self.MINE)
        self.assertIn("are back", areatest.recover())
        self.assertFalse(areatest.pending())
        self.assertEqual([p.name for p in self.folder.iterdir() if areatest.MARK in p.name], [])

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "/proc says which of the files flushed is a folder")
    def test_a_folder_the_disk_could_not_write(self):
        """#1761: each folder's flush in turn fails, as the test begins and as it ends: no test starts on copies that
        may be gone tomorrow, and none go while the saves put back may be. A system that can't flush folders is none."""
        real, left = os.fsync, [-1]

        def fsync(fd):
            if os.path.isdir(f"/proc/self/fd/{fd}"):
                left[0] -= 1
                if left[0] == -1:
                    raise OSError(5, os.strerror(5))
            real(fd)

        def fresh():
            for name, data in self.MINE.items():
                self.put(self.folder, data, name=name)
            shutil.rmtree(areatest.KEPT, ignore_errors=True)
        with mock.patch.object(os, "fsync", fsync):
            for at in range(100):
                fresh()
                left[0] = at
                try:
                    test = self.begun()
                except OSError:
                    self.assertEqual(self.saves(), self.MINE)
                    self.assertIn(areatest.recover(), (None, "The last area test ended early. Your saves from before it are back."))
                    continue
                break
            self.assertGreaterEqual(at, 5)
            left[0] = -1
            self.assertIsNone(test.restore_saves())
            waited = 0
            for at in range(100):
                fresh()
                test = self.begun()
                left[0] = at
                line = test.restore_saves()
                done, left[0] = left[0] >= 0, -1
                if line:
                    waited += 1
                    self.assertIn("couldn't be put", line)
                    self.assertEqual([(areatest.KEPT / f"{n}.sav").read_bytes() for n in (0, 1)], [b"first", b"second"])
                areatest.recover()
                self.assertEqual(self.saves(), self.MINE)
                self.assertFalse(areatest.pending())
                if done:
                    break
            self.assertGreater(waited, 3)
            fresh()

        def cannot(fd):
            if os.path.isdir(f"/proc/self/fd/{fd}"):
                raise OSError(22, os.strerror(22))
        with mock.patch.object(os, "fsync", cannot):
            self.assertIsNone(self.begun().restore_saves())

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "/proc says which of the files flushed is a folder")
    def test_a_deletion_the_disk_could_not_write(self):
        """#1761: a save the test made is taken away, and the list, and the disk can't write either: each stays as it was
        noted till it can."""
        real, bad = os.fsync, []

        def fsync(fd):
            if any(os.path.realpath(f"/proc/self/fd/{fd}") == str(folder) and when() for folder, when in bad):
                raise OSError(5, os.strerror(5))
            real(fd)
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        test.keep_saves(str(self.folder))
        self.put(self.folder, b"the test's", 3000, "SAVE03.SAV")
        with mock.patch.object(os, "fsync", fsync):
            bad[:] = [(self.folder, lambda: not (self.folder / "SAVE03.SAV").exists())]
            for line in (test.restore_saves(), areatest.recover()):  # (nothing left to change the second time)
                self.assertIn("couldn't be put away", line)
                self.assertTrue(areatest.pending() and areatest.all_back())
            bad[:] = [(areatest.KEPT, lambda: not (areatest.KEPT / areatest.LIST).exists())]
            self.assertIn("are back", areatest.recover())
            self.assertTrue((areatest.KEPT / areatest.BACK).exists())
            bad.clear()
            self.assertIsNone(areatest.recover())
        self.assertEqual([p.name for p in areatest.KEPT.iterdir()], [areatest.FROM_TEST])
        self.assertEqual(self.saves(), self.MINE)

    def test_a_list_that_is_not_as_it_was_written(self):
        """#1755: one figure wrong, and it names a slot twice, or another slot, or another folder."""
        def twice(said):
            said["saves"][1][0] = said["saves"][0][0]

        def another(said):
            said["saves"][1][0] = said["saves"][1][0].replace("SAVE02", "SAVE03")

        def spelt(said):
            said["saves"][1][0] = said["saves"][0][0].replace("SAVE01", "save01")

        def fewer(said):
            said["saves"].pop()

        def unmarked(said):
            said["unmarked"] = said["folders"]
        for damage in (twice, another, spelt, fewer, unmarked):
            with self.subTest(damage=damage.__name__):
                self.put(self.folder, b"first")
                self.put(self.folder, b"second", name="SAVE02.SAV")
                test = self.begun()
                path = areatest.KEPT / areatest.LIST
                said = json.loads(path.read_text())
                damage(said)
                path.write_text(json.dumps(said))
                before = self.saves()
                for line in (test.restore_saves(), areatest.recover()):
                    self.assertIn("can't be read", line)
                self.assertEqual(self.saves(), before)
                self.assertEqual([(areatest.KEPT / f"{n}.sav").read_bytes() for n in (0, 1)], [b"first", b"second"])
                shutil.rmtree(areatest.KEPT)

    def test_copies_that_cannot_be_read_back(self):
        """One spoiled or taken away before the list is written, or the mod's folder changed for another: no test."""
        aside, real = self.root / "aside", gff.write_atomic

        def spoiled():
            (areatest.KEPT / "1.sav").write_bytes(b"")

        def taken():
            (areatest.KEPT / "1.sav").unlink()

        def moved():
            areatest.KEPT.rename(aside)
            areatest.KEPT.mkdir()
        for damage in (spoiled, taken, moved):
            for name, data in self.MINE.items():
                self.put(self.folder, data, name=name)

            def write(dest, *args, **kw):
                if dest == str(areatest.KEPT / areatest.LIST):
                    damage()
                return real(dest, *args, **kw)
            with self.subTest(damage=damage.__name__), mock.patch.object(gff, "write_atomic", write), \
                    self.assertRaisesRegex(OSError, "can't be read back"):
                self.begun()
            self.assertFalse(areatest.pending())
            self.assertEqual(self.saves(), self.MINE)
            self.assertEqual([p.name for p in self.folder.iterdir() if areatest.MARK in p.name], [])
        self.assertIsNone(self.begun().restore_saves())
        self.assertEqual(self.saves(), self.MINE)

    def test_a_look_that_fails_once(self):
        """Each look at a file or a folder fails in turn, as the test begins and as it ends: no test starts, or all is
        kept, and the saves are back by the next start at the latest, and the test's gone (from cloud_saves too)."""
        cloud = self.folder / "cloud_saves"
        for module, name in ((os, "stat"), (os, "lstat"), (os, "listdir"), (Path, "read_bytes")):
            real, left, counts = getattr(module, name), [-1], []

            def look(*args, **kw):
                left[0] -= 1
                if left[0] == -1:
                    raise OSError(errno.EIO, os.strerror(errno.EIO))
                return real(*args, **kw)

            def fresh():
                left[0] = -1
                shutil.rmtree(areatest.KEPT, ignore_errors=True)
                for path in self.folder.iterdir():
                    if path.is_file() and path.name != "DSUN.EXE":
                        path.unlink()
                for slot, data in self.MINE.items():
                    self.put(self.folder, data, name=slot)
                shutil.rmtree(cloud, ignore_errors=True)
                cloud.mkdir()
            for ending in (False, True):
                for at in range(1000):
                    fresh()
                    with mock.patch.object(module, name, look):
                        left[0] = -1 if ending else at
                        try:
                            test = self.begun()
                        except (OSError, ValueError):
                            test = None
                            self.assertEqual(self.saves(), self.MINE, (name, at))
                        if test is not None:
                            self.put(cloud, b"the test's", 3000, "SAVE05.SAV")
                        if ending:
                            left[0] = at
                        else:
                            done, left[0] = left[0] >= 0, -1
                        if test is not None:
                            test.restore_saves()
                        if ending:
                            done, left[0] = left[0] >= 0, -1
                    areatest.recover()
                    self.assertEqual(self.saves(), self.MINE, (name, ending, at))
                    self.assertEqual(areatest._saves([cloud]), [], (name, ending, at))
                    self.assertFalse(areatest.pending(), (name, ending, at))
                    if done:
                        break
                counts.append(at)
            self.assertGreater(sum(counts), 5, name)

    def test_a_file_that_can_never_be_looked_at(self):
        """A save, as the test begins: no test. The list of a test that waits: it still waits, and no other begins."""
        real = os.stat

        def look(path, *args, **kw):
            if str(path) == str(self.folder / "SAVE02.SAV"):
                raise OSError(errno.EIO, os.strerror(errno.EIO))
            return real(path, *args, **kw)
        with mock.patch.object(os, "stat", look), self.assertRaises(OSError):
            self.begun()
        self.assertEqual(self.saves(), self.MINE)
        test, read = self.begun(), Path.read_bytes

        def held(path):
            if path == areatest.KEPT / areatest.LIST:
                raise PermissionError(errno.EACCES, "held")
            return read(path)
        with mock.patch.object(Path, "read_bytes", held):
            self.assertTrue(areatest.pending())
            with self.assertRaises(FileExistsError):
                self.begun()
        self.assertIsNone(test.restore_saves())
        self.assertEqual(self.saves(), self.MINE)

    def test_a_moved_game_with_cloud_saves(self):
        """Each folder's saves go to the same folder of the game where it is now."""
        (self.folder / "cloud_saves").mkdir()
        self.put(self.folder / "cloud_saves", b"cloud's")
        test, now = self.begun(), self.root / "Moved"
        self.put(self.folder / "cloud_saves", b"the test's", 3000)
        self.folder.rename(now)
        self.patch(launch, "find_game_dir", lambda *a, **k: str(now))
        self.assertIsNone(test.restore_saves())
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([now])}, self.MINE)
        self.assertEqual((now / "cloud_saves" / "SAVE01.SAV").read_bytes(), b"cloud's")

    def test_a_drive_that_goes_as_the_saves_are_back(self):
        """Its folders' flush can't be told of then: the copies wait."""
        test, real = self.begun(), areatest.Kept.forget

        def forget(kept, places):
            self.folder.rename(self.root / "away")
            return real(kept, places)
        with mock.patch.object(areatest.Kept, "forget", forget), \
                mock.patch.object(gff, "flush_folder"):  # (Windows can't flush one)
            self.assertIn("couldn't be put away", test.restore_saves())
        self.assertEqual([(areatest.KEPT / f"{n}.sav").read_bytes() for n in (0, 1)], [b"first", b"second"])
        (self.root / "away").rename(self.folder)
        self.assertIn("are back", areatest.recover())
        self.assertEqual(self.saves(), self.MINE)

    def test_a_save_with_a_second_name(self):
        """The game writes in place, so the test would change the other name's save too."""
        other = self.game("Another game") / "SAVE05.SAV"
        os.link(self.folder / "SAVE01.SAV", other)
        with self.assertRaisesRegex(ValueError, "one file with a save"):
            self.begun()
        self.assertEqual((self.saves(), other.read_bytes()), (self.MINE, b"first"))
        self.assertFalse(areatest.KEPT.exists())

    @unittest.skipUnless(LINKS, "links")
    def test_a_slot_that_leads_to_a_drive_that_is_away(self):
        (self.folder / "SAVE03.SAV").symlink_to(self.root / "away" / "SAVE03.SAV")
        with self.assertRaisesRegex(ValueError, "isn't there"):
            self.begun()
        self.assertFalse(areatest.KEPT.exists())

    def test_the_saves_made_in_two_tests_are_both_there(self):
        """One of the same name that came at the last moment, too."""
        aside, real = areatest.KEPT / areatest.FROM_TEST, ownsaves.copy_of

        def late(path, data, *beside):
            path = Path(path)
            if path.parent == aside and not path.exists() and not late.done:
                late.done = True
                path.write_bytes(b"another test's")
                return False
            return real(str(path), data, *beside)
        late.done = False
        test = self.begun()
        with mock.patch.object(ownsaves, "copy_of", late):
            self.assertIsNone(test.restore_saves())
        self.assertTrue(late.done)
        self.assertIn(b"another test's", [p.read_bytes() for p in aside.iterdir()])
        self.assertGreater(len(list(aside.iterdir())), 1)

    def test_a_copy_kept_by_an_ending_that_failed(self):
        """made-in-test couldn't be written to the disk: the slots stay the test's till it can."""
        test, real = self.begun(), gff.flush_folder

        def flush(folder):
            if folder == str(areatest.KEPT / areatest.FROM_TEST):
                raise OSError(errno.EIO, "Input/output error")
            real(folder)
        with mock.patch.object(gff, "flush_folder", flush):
            for line in (test.restore_saves(), areatest.recover(), areatest.recover()):
                self.assertIn("couldn't be put back", line)
                self.assertNotEqual(self.saves(), self.MINE)
        self.assertIn("are back", areatest.recover())
        self.assertEqual(self.saves(), self.MINE)

    def test_two_games_folders_alike_but_for_their_letters(self):
        """Laid out for the player, each in a folder of its own on Windows too."""
        one, two = self.root / "a" / "Dark Sun", self.root / "b" / "DARK SUN"
        kept = areatest.Kept.__new__(areatest.Kept)
        kept.saves = {one / "SAVE01.SAV": (b"one", None, None), two / "SAVE01.SAV": (b"two", None, None)}
        self.assertTrue(kept.lay_out())
        names = [p.name for p in (areatest.KEPT / areatest.BEFORE).iterdir()]
        self.assertEqual(len({name.lower() for name in names}), 2)

    def test_a_list_that_names_a_slot_twice_as_written(self):
        self.begun()
        path = areatest.KEPT / areatest.LIST
        said = json.loads(path.read_text())
        said.pop("whole")
        said["saves"][1][0] = said["saves"][0][0]
        path.write_text(json.dumps({**said, "whole": areatest._digest(said)}))
        self.assertIn("twice", areatest.recover())
        self.assertEqual([(areatest.KEPT / f"{n}.sav").read_bytes() for n in (0, 1)], [b"first", b"second"])


if __name__ == "__main__":
    unittest.main()
