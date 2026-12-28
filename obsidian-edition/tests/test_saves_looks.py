"""What the Loader takes a look at the player's saves for (the review's fourth round, 2026-12-26): one that fails is no
"nothing there", another clock's date is no answer, and another copy of the mod's test, a link or a file under two names
is seen for what it is. The rules are in DEVELOPMENT-INTERNALS.md, "Whose a save is, and who may change it".
Run from the obsidian-edition folder with "python -m unittest tests.test_saves_looks"."""

import ast
import contextlib
import errno
import json
import os
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import areatest, folderlock, following, gff, launch, namedsaves, ownsaves, ravager, ravtransfer, sfxvolume  # noqa: E402
from test_namedsaves import earlier, save  # noqa: E402
from test_ravquicksave import save_file  # noqa: E402
from test_save_guards import LINKS, copies, waiting  # noqa: E402
from test_saves_kept import FIRST, Copies, Stop  # noqa: E402

TWO_CASES = os.path.normcase("A") != os.path.normcase("a") and sys.platform != "darwin"


def failing(real, path, error=errno.EIO):
    """REAL, a look, that fails for PATH."""
    def looked(at, *args, **how):
        if Path(at) == Path(path):
            raise OSError(error, os.strerror(error), str(at))
        return real(at, *args, **how)
    return looked


class SlowDrive:
    """The clock of a drive that takes SECONDS to read a save (in place of ownsaves' time)."""

    def __init__(self, case, seconds):
        self.now = 1000.0
        case.patch(ownsaves, "time", self)
        for name in ("finished", "_is_empty"):
            case.patch(ownsaves, name, self.slowed(getattr(ownsaves, name), seconds))

    def slowed(self, real, seconds):
        def looked(path):
            self.now += seconds
            return real(path)
        return looked

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class AreaTest(Copies):
    MINE = {"SAVE01.SAV": save("One"), "SAVE02.SAV": save("Two")}

    def setUp(self):
        super().setUp()
        self.patch(launch, "find_game_dir", lambda *a, **k: None)
        self.folder = self.game()
        for name, data in self.MINE.items():
            self.put(self.folder, data, name=name)

    def begun(self, folder=None):
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        test.keep_saves(str(folder or self.folder))
        self.put(folder or self.folder, save("The test's"), 3000)
        return test

    def saves(self):
        return {p.name: p.read_bytes() for p in areatest._saves([self.folder])}

    def test_copies_that_no_list_names(self):
        """The player deleted the list: the next test moves them aside. Where they can't be listed, or one is there all the
        same, it doesn't start, and writes over none."""
        areatest.KEPT.mkdir()
        (areatest.KEPT / "0.sav").write_bytes(b"the only copy")
        with mock.patch.object(os, "listdir", failing(os.listdir, areatest.KEPT)), self.assertRaises(OSError):
            self.begun()
        with mock.patch.object(areatest, "_set_aside_unlisted"), self.assertRaises(FileExistsError):
            self.begun()
        self.assertEqual(((areatest.KEPT / "0.sav").read_bytes(), self.saves()), (b"the only copy", self.MINE))
        test = self.begun()
        self.assertEqual((areatest.KEPT / f"{areatest.UNLISTED}-1" / "0.sav").read_bytes(), b"the only copy")
        self.assertIsNone(test.restore_saves())

    def test_a_folder_that_cannot_be_asked_whose_its_saves_are(self):
        test = self.begun()
        for look_at in (self.folder, next(p for p in self.folder.iterdir() if areatest.MARK in p.name)):
            with mock.patch.object(os, "listdir", failing(os.listdir, look_at)), \
                    mock.patch.object(Path, "read_bytes", failing(Path.read_bytes, look_at)):
                self.assertTrue(waiting(self.folder))
        self.assertIsNone(test.restore_saves())
        self.assertFalse(waiting(self.folder))

    def test_a_start_tells_of_another_copys_test(self):
        self.begun()
        for name, value in (("GAME_LOCK", str(self.root / "game.lock")), ("load_settings", lambda **kw: {}),
                            ("_launch", lambda *a: (launch._run([sys.executable, "-c", ""]), None))):
            self.patch(launch, name, value)
        self.addCleanup(launch.RECOVERED.clear)
        self.addCleanup(launch.release_game)
        first = str(areatest.KEPT)
        self.patch(areatest, "KEPT", self.root / "mod 2" / "area-test-saves")
        self.addCleanup(ownsaves.NOT_BROUGHT.clear)
        ownsaves.NOT_BROUGHT[ownsaves.CHANGING] = ["SAVE07.SAV"]
        launch.launch(str(self.folder))[0].wait()
        self.assertEqual(len(launch.RECOVERED), 2)
        self.assertIn(first, launch.RECOVERED[0])
        self.assertIn("SAVE07.SAV. The next start tries again", launch.RECOVERED[1])
        said = areatest.told_of_others([str(self.folder)])
        ownsaves.NOT_BROUGHT.clear()
        ownsaves.NOT_BROUGHT[f"{said}. So the game's list lacks these for now", ""] = ["SAVE01.SAV"]
        launch.launch(str(self.folder))[0].wait()
        self.assertEqual(len(launch.RECOVERED), 1)  # (told once, with the saves it is about)
        self.assertIn(said, launch.RECOVERED[0])

    @unittest.skipUnless(TWO_CASES, "a name in two cases is one name here")
    def test_two_saves_of_one_slot(self):
        self.put(self.folder, save("Small"), name="save01.sav")
        with self.assertRaisesRegex(ValueError, "are one save to the game"):
            self.begun()
        self.assertEqual(self.saves(), {**self.MINE, "save01.sav": save("Small")})

    @unittest.skipUnless(LINKS, "links")
    def test_the_kept_saves_on_a_drive_that_is_off(self):
        """area-test-saves is a link: what waits there can't be told, so nothing starts in its place."""
        there = self.root / "drive" / "kept"
        there.mkdir(parents=True)
        areatest.KEPT.symlink_to(there)
        test = self.begun()
        there.parent.rename(self.root / "off")
        self.assertTrue(areatest.pending())
        self.assertIn("can't be", test.restore_saves())
        with self.assertRaises(FileExistsError):
            self.begun()
        (self.root / "off").rename(there.parent)
        self.assertIn("are back", areatest.recover())
        self.assertEqual(self.saves(), self.MINE)

    @unittest.skipUnless(LINKS, "links")
    def test_a_name_in_made_in_test_that_is_the_slot_itself(self):
        """Such a one changes with the slot: it is no copy of the test's save."""
        for link in (os.symlink, os.link):
            test, slot = self.begun(), self.folder / "SAVE01.SAV"
            aside = areatest.KEPT / areatest.FROM_TEST
            aside.mkdir(exist_ok=True)
            for old in aside.iterdir():
                old.unlink()
            link(slot, aside / "SAVE01.SAV")
            self.assertIsNone(test.restore_saves())
            self.assertEqual(self.saves(), self.MINE)
            self.assertIn(save("The test's"), [p.read_bytes() for p in aside.iterdir()], link)

    def test_one_kept_copy_damaged(self):
        """The others are laid out by name, and the player told which and where."""
        self.begun()
        kept = next(p for p in areatest.KEPT.glob("*.sav") if p.read_bytes() == save("One"))
        for damage in (lambda: kept.write_bytes(b"cut off"), kept.unlink):
            damage()
            before = self.saves()
            line = areatest.recover()
            for part in ("SAVE01.SAV", kept.name, str(areatest.KEPT / areatest.BEFORE), str(areatest.KEPT / areatest.LIST)):
                self.assertIn(part, line)
            laid = {p.name: p.read_bytes() for p in (areatest.KEPT / areatest.BEFORE).rglob("*.SAV")}
            self.assertEqual((laid, self.saves()), ({"SAVE02.SAV": save("Two")}, before))
            self.assertTrue(areatest.pending())
            self.assertFalse(areatest.all_back())

    def test_a_save_still_written_as_the_test_ends(self):
        """It is waited for, and what goes to made-in-test is whole."""
        test, slot = self.begun(), self.folder / "SAVE01.SAV"
        self.patch(ownsaves, "SETTLED", 0.3)
        slot.write_bytes(save("The test's")[:40])
        threading.Timer(0.1, lambda: slot.write_bytes(save("The test's, whole"))).start()
        self.assertIsNone(test.restore_saves())
        self.assertEqual(self.saves(), self.MINE)
        self.assertEqual([p.read_bytes() for p in (areatest.KEPT / areatest.FROM_TEST).iterdir()], [save("The test's, whole")])
        test = self.begun()
        self.put(self.folder, save("Its second"), name="SAVE02.SAV")
        real = ownsaves.finished
        with mock.patch.object(ownsaves, "finished", lambda path: None if path.endswith("SAVE02.SAV") else real(path)):
            self.assertIn("is being changed by another program", test.restore_saves())
        self.assertEqual(self.saves(), {"SAVE01.SAV": save("The test's"), "SAVE02.SAV": save("Its second")})
        self.assertIn("are back", areatest.recover())

    def test_a_save_changed_once_it_was_set_aside(self):
        """No save goes that isn't in made-in-test as it is now."""
        test, slot, real = self.begun(), self.folder / "SAVE01.SAV", areatest.Kept._still

        def still(kept, to, path, data):
            real(kept, to, path, data)
            if path == slot and data == save("The test's"):
                slot.write_bytes(save("Saved again"))
        with mock.patch.object(areatest.Kept, "_still", still):
            self.assertIn("is being changed by another program", test.restore_saves())
        self.assertEqual(slot.read_bytes(), save("Saved again"))

    def test_a_save_still_written_as_the_test_begins(self):
        """What is kept is the whole of it."""
        self.patch(ownsaves, "SETTLED", 0.3)
        slot = self.folder / "SAVE01.SAV"
        slot.write_bytes(self.MINE["SAVE01.SAV"][:40])
        threading.Timer(0.1, lambda: slot.write_bytes(self.MINE["SAVE01.SAV"])).start()
        self.assertIsNone(self.begun().restore_saves())
        self.assertEqual(self.saves(), self.MINE)
        real = ownsaves.finished
        with mock.patch.object(ownsaves, "finished", lambda path: None if path.endswith("SAVE02.SAV") else real(path)), \
                self.assertRaisesRegex(OSError, "SAVE02.SAV is being changed by another program"):
            self.begun()
        self.assertEqual((self.saves(), areatest.pending(), waiting(self.folder)), (self.MINE, False, False))

    def test_a_listing_that_misses_a_save(self):
        """The test's save is in made-in-test or in its slot, whichever listing misses it."""
        real, made = areatest._saves, save("The test's")
        for missed in range(1, 12):
            with self.subTest(missed=missed):
                test, listed = self.begun(), []

                def saves(folders):
                    listed.append(1)
                    return [path for path in real(folders) if len(listed) != missed or path.name != "SAVE01.SAV"]
                with mock.patch.object(areatest, "_saves", saves):
                    test.restore_saves()
                aside = areatest.KEPT / areatest.FROM_TEST
                self.assertIn(made, [p.read_bytes() for p in [self.folder / "SAVE01.SAV", *(aside.iterdir() if aside.is_dir() else ())]
                                     if p.is_file()])
                areatest.recover()
                self.assertEqual(self.saves(), self.MINE)
                self.assertIn(made, [p.read_bytes() for p in aside.iterdir()])
                for path in aside.iterdir():
                    path.unlink()

    def marks(self):
        return [p for p in self.folder.iterdir() if areatest.MARK in p.name]

    def other_copy(self):
        """Another copy of the mod."""
        return mock.patch.object(areatest, "KEPT", self.root / "mod 2" / "area-test-saves")

    def test_a_stop_as_the_marks_are_made(self):
        """What is left of them is no other test's mark, whether the mod is still there or not."""
        real = gff.write_atomic

        def stopped(path, *a, **how):
            if areatest.MARK in path:
                Path(path + ".665cc058.tmp").write_bytes(b"")
                raise Stop
            return real(path, *a, **how)
        for name, fake in (("write_atomic", stopped), ("write_new", mock.Mock(side_effect=Stop))):
            with mock.patch.object(gff, name, fake), mock.patch.object(areatest, "_unmark"), self.assertRaises(Stop):
                self.begun()
            self.assertTrue(self.marks())
            for there in (True, False):
                if not there:
                    areatest.KEPT.parent.rename(self.root / "old mod")
                with self.other_copy():
                    self.assertFalse(waiting(self.folder))
                    self.assertIsNone(areatest.told_of_others([self.folder]))
            (self.root / "old mod").rename(areatest.KEPT.parent)
        self.assertIsNone(self.begun().restore_saves())

    def test_marks_that_cannot_be_finished(self):
        """The test doesn't begin, and nothing waits."""
        real = gff.write_atomic

        def full(path, data, *a, **how):
            if areatest.MARK in path and not data.endswith(areatest.NOT_BEGUN):
                raise OSError(errno.ENOSPC, "No space left on device", path)
            return real(path, data, *a, **how)
        with mock.patch.object(gff, "write_atomic", full), self.assertRaisesRegex(OSError, "No space"):
            self.begun()
        self.assertEqual((self.marks(), areatest.pending(), self.saves()), ([], False, self.MINE))

    def test_a_mark_held_open_as_the_test_ends(self):
        """It goes at the next start, before what says where it is. With that copy of the mod deleted afterwards, nothing
        tells the player of a test."""
        test = self.begun()
        with mock.patch.object(Path, "unlink", failing(Path.unlink, self.marks()[0], errno.EACCES)), \
                mock.patch.object(areatest.time, "sleep"):
            self.assertIsNone(test.restore_saves())
            self.assertIsNone(areatest.recover())
            self.assertEqual(len(self.marks()), 1)
        with self.other_copy():
            self.assertFalse(waiting(self.folder))
        self.assertIsNone(areatest.recover())
        self.assertEqual(self.marks(), [])
        self.assertFalse((areatest.KEPT / areatest.BACK).exists())

    def test_a_stop_before_the_marks_are_finished(self):
        """The list is there, so the player's saves will be put back: another copy of the mod knows, and one test's list says
        nothing of another test's mark."""
        real = gff.write_atomic

        def stopped(path, data, *a, **how):
            if areatest.MARK in path and not data.endswith(areatest.NOT_BEGUN):
                raise Stop
            return real(path, data, *a, **how)
        with mock.patch.object(gff, "write_atomic", stopped), mock.patch.object(areatest, "_gone"), self.assertRaises(Stop):
            self.begun()
        mark, listed = self.marks()[0], (areatest.KEPT / areatest.LIST).read_text()
        self.assertTrue(mark.read_bytes().endswith(areatest.NOT_BEGUN))
        with self.other_copy():
            self.assertTrue(waiting(self.folder))
            self.assertIn("in another copy", areatest.told_of_others([self.folder]))
        number = mark.read_bytes().partition(b"\n")[0].decode()
        (areatest.KEPT / areatest.LIST).write_text(listed.replace(number, "0" * 32))
        with self.other_copy():
            self.assertFalse(waiting(self.folder))
        (areatest.KEPT / areatest.LIST).write_text(listed[:-20])  # (it can't be told whose it is)
        with self.other_copy():
            self.assertTrue(waiting(self.folder))
        (areatest.KEPT / areatest.LIST).write_text(listed)
        self.assertIn("are back", areatest.recover())
        self.assertEqual((self.saves(), self.marks()), (self.MINE, []))

    def test_a_copy_of_the_mod_moved_since_its_test(self):
        """It knows its own test."""
        self.begun()
        new = self.root / "mod with a new name" / "area-test-saves"
        areatest.KEPT.parent.rename(new.parent)
        with mock.patch.object(areatest, "KEPT", new):
            self.assertIsNone(areatest.told_of_others([self.folder]))
            self.assertTrue(waiting(self.folder))
            self.assertTrue(areatest.unfinished([self.folder]))
            self.assertIn("are back", areatest.recover())
        self.assertEqual((self.saves(), self.marks()), (self.MINE, []))

    def starts(self, folder=None):
        """What a start of the game in FOLDER has to say; None: it is refused."""
        for name, value in (("GAME_LOCK", str(self.root / "game.lock")), ("load_settings", lambda **kw: {}),
                            ("_launch", lambda *a: (launch._run([sys.executable, "-c", ""]), None))):
            self.patch(launch, name, value)
        try:
            launch.launch(str(folder or self.folder))[0].wait()
            return " ".join(launch.RECOVERED)
        finally:
            launch.release_game()

    def test_no_game_starts_on_a_tests_saves(self):
        """They can't be put back for now: what the player saves would go with the test's. Another game is played as ever."""
        self.begun()
        self.addCleanup(launch.RECOVERED.clear)
        with mock.patch.object(gff, "write_new", side_effect=OSError(errno.EIO, "Input/output error")):
            with self.assertRaisesRegex(launch.LaunchError, "Input/output error.*doesn't start until your saves are back.*move .* to"):
                self.starts()
            self.assertIn("couldn't be put back", self.starts(self.game("another")))
            with mock.patch.object(os, "listdir", failing(os.listdir, self.folder)), self.assertRaises((OSError, launch.LaunchError)):
                self.starts()
        listed = (areatest.KEPT / areatest.LIST).read_bytes()
        (areatest.KEPT / areatest.LIST).write_bytes(listed[:-9])
        with self.assertRaisesRegex(launch.LaunchError, "can't be read"):
            self.starts()
        areatest.KEPT.rename(self.root / "elsewhere")  # (as the line says)
        self.assertEqual(self.starts(), "")

    def test_only_a_test_of_this_copy_of_the_mod_stops_a_start(self):
        """Another copy's is told, as ever. In doubt whose the saves are, it is this one's, if one waits at all."""
        other = self.game("another")
        with self.other_copy():
            self.assertFalse(areatest.unfinished([other]))
            self.begun(other)
        for waits in (False, True):
            if waits:
                self.begun()
            self.assertEqual([areatest.unfinished([folder]) for folder in (other, self.folder)], [False, waits])
            with mock.patch.object(os, "listdir", failing(os.listdir, other)):
                self.assertEqual(areatest.unfinished([other]), waits)

    def test_a_mark_that_cannot_be_read_as_the_test_ends(self):
        """Left there, it would be a test's for good once that copy of the mod is gone."""
        test, real = self.begun(), areatest.Kept.forget

        def forget(kept, places):
            with mock.patch.object(areatest, "_marked", lambda *a: False), \
                    mock.patch.object(os, "lstat", failing(os.lstat, self.marks()[0])), mock.patch.object(areatest, "_tidy"):
                real(kept, places)
        with mock.patch.object(areatest.Kept, "forget", forget):
            self.assertIsNone(test.restore_saves())
        self.assertEqual(len(self.marks()), 1)
        self.assertIsNone(areatest.recover())
        self.assertEqual(self.marks(), [])

    def test_a_cloud_saves_taken_away_as_the_test_ends(self):
        """With no save in it, it stops nothing. Its mark goes once it is there again."""
        cloud = self.folder / "cloud_saves"
        cloud.mkdir()
        test = self.begun()
        cloud.rename(self.root / "off")
        self.assertIsNone(test.restore_saves())
        self.assertIsNone(areatest.recover())
        (self.root / "off").rename(cloud)
        self.assertEqual(len(list(cloud.iterdir())), 1)
        self.assertIsNone(areatest.recover())
        self.assertEqual(list(cloud.iterdir()), [])

    def test_what_the_player_put_in_from_before(self):
        """A save of theirs is neither written over nor deleted with the copies laid out there."""
        self.begun()
        self.folder.rename(self.root / "tested")
        self.game()
        self.patch(launch, "find_game_dir", lambda *a, **k: str(self.folder))
        self.assertIn("another copy of the game's", areatest.recover())
        laid = areatest.KEPT / areatest.BEFORE / self.folder.name
        self.assertEqual({p.name: p.read_bytes() for p in laid.iterdir()}, self.MINE)
        self.put(laid, save("Theirs"), 5000)
        self.put(laid, save("Theirs too"), 5000, "SAVE07.SAV")
        self.assertIn("another copy of the game's", areatest.recover())
        self.assertEqual({p.name: p.read_bytes() for p in laid.iterdir()},
                         {**self.MINE, "1-SAVE01.SAV": save("Theirs"), "SAVE07.SAV": save("Theirs too")})
        self.assertEqual((laid / "1-SAVE01.SAV").stat().st_mtime, 5000)
        (self.folder / "DSUN.EXE").unlink()
        (self.folder / folderlock.NAME).unlink(missing_ok=True)
        self.folder.rmdir()
        (self.root / "tested").rename(self.folder)
        self.assertIn("are back", areatest.recover())
        self.assertEqual({p.name: p.read_bytes() for p in laid.iterdir()},
                         {"1-SAVE01.SAV": save("Theirs"), "SAVE07.SAV": save("Theirs too")})
        self.assertIsNone(areatest.recover())
        self.assertEqual(self.begun().restore_saves(), None)
        self.assertEqual(len(list(areatest.KEPT.rglob("*SAVE0[17].SAV"))), 3)  # (moved aside, with the test's own)

    def test_a_mark_on_a_drive_that_is_off(self):
        """It goes once the drive is there again, though other tests came between."""
        test = self.begun()
        with mock.patch.object(areatest, "_unmark"), mock.patch.object(areatest, "_tidy"):
            self.assertIsNone(test.restore_saves())
        self.folder.rename(self.root / "off")
        self.assertIsNone(areatest.recover())
        other = self.game("another")
        self.assertIsNone(self.begun(other).restore_saves())
        self.assertIsNone(areatest.recover())
        (self.root / "off").rename(self.folder)
        self.assertEqual(len(self.marks()), 1)
        self.assertIsNone(areatest.recover())
        self.assertEqual((self.marks(), self.saves()), ([], self.MINE))
        self.assertFalse((areatest.KEPT / areatest.BACK).exists())

    @unittest.skipUnless(LINKS, "links")
    def test_two_slots_that_lead_to_one_file(self):
        """One deleted in the test, the other saved over."""
        real = self.linked()
        (self.folder / "SAVE04.SAV").symlink_to(real)
        test = self.begun()
        (self.folder / "SAVE03.SAV").unlink()
        self.put(self.folder, save("The test's"), 3000, "SAVE04.SAV")
        self.assertIsNone(test.restore_saves())
        self.assertEqual(self.saves(), {**self.MINE, "SAVE03.SAV": save("Three"), "SAVE04.SAV": save("Three")})
        self.assertEqual(real.read_bytes(), save("Three"))

    def test_nothing_is_put_among_a_tests_saves(self):
        """It would go when the player's own come back: a save for a slot, or a party for the roster."""
        self.begun()
        other = self.root / "Best.SAV"
        other.write_bytes(save("Best"))
        for copy, words in ((contextlib.nullcontext, "If it was cut short, start the game once"), (self.other_copy, "in another copy")):
            with copy():
                with self.assertRaisesRegex(OSError, words):
                    namedsaves.restore(str(other), str(self.folder), 1, 1, self.named)
                with self.assertRaisesRegex(OSError, words):
                    ravtransfer.take_party(str(other), str(self.folder))
        self.assertEqual((self.folder / "SAVE01.SAV").read_bytes(), save("The test's"))
        self.put(self.folder, save("The test's"), name="CHARSAVE.GFF")
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "data")}):  # (the roster would be brought there)
            with self.assertRaisesRegex(OSError, "cut short"):
                ravtransfer.take_party(str(other), str(self.folder))
            another = self.game("another")  # (or the test is in the folder it would come to)
            self.put(another, save("Mine"), name="CHARSAVE.GFF")
            (Path(ownsaves.folder(str(another))) / f"{areatest.MARK}-01234567").write_bytes(b"0\n")
            with self.assertRaisesRegex(OSError, "in another copy"):
                ravtransfer.take_party(str(other), str(another))

    def test_the_kept_saves_folder_taken_away(self):
        """By the player, to go on without them, with that copy of the mod still there: nothing waits."""
        self.begun()
        areatest.KEPT.rename(self.root / "elsewhere")
        with self.other_copy():
            self.assertFalse(waiting(self.folder))
        areatest.KEPT.parent.rename(self.root / "off")
        with self.other_copy():
            self.assertTrue(waiting(self.folder))

    def test_another_copys_test_is_told_with_the_saves_not_copied(self):
        failed = []
        self.begun()
        self.assertEqual((namedsaves.sync(str(self.folder), self.named, failed=failed), failed), ([], []))
        with self.other_copy():
            self.assertEqual(namedsaves.sync(str(self.folder), self.named, failed=failed), [])
        self.assertFalse(os.path.exists(self.named))
        self.assertEqual(len(failed), 1)
        self.assertRegex(failed[0], "in another copy of the mod isn't over.*Start the game once with that copy")
        failed.clear()
        with mock.patch.object(Path, "read_bytes", failing(Path.read_bytes, self.marks()[0])):
            namedsaves.sync(str(self.folder), self.named, failed=failed)
        self.assertRegex(failed[0], "It can't be told whether .* is an area test's")

    def test_a_test_begun_as_a_save_is_copied(self):
        """What was read before it is still the player's; what the slot has by then may be the test's."""
        real = gff._write
        with mock.patch.object(gff, "_write", lambda *a: ([(self.folder / f"{areatest.MARK}-01234567").write_bytes(b"0\n")], real(*a))):
            self.assertEqual(namedsaves.sync(str(self.folder), self.named), [])
        self.assertEqual(copies(self.named), [])

    def linked(self):
        """SAVE03.SAV a link to a save in a synced folder."""
        synced = self.root / "synced"
        synced.mkdir()
        self.put(synced, save("Three"), name="THREE.SAV")
        (self.folder / "SAVE03.SAV").symlink_to(synced / "THREE.SAV")
        return synced / "THREE.SAV"

    @unittest.skipUnless(LINKS, "links")
    def test_a_linked_slot_of_another_game(self):
        """The same synced save in a second game, whose own folder has no mark: it is the test's there too."""
        there = self.linked()
        test, second = self.begun(), self.game("second")
        there.write_bytes(save("The test's third"))
        (second / "SAVE01.SAV").symlink_to(there)
        self.assertEqual((namedsaves.sync(str(second), self.named), waiting(second)), ([], True))
        with self.other_copy():
            self.assertIn(str(there.parent), areatest.told_of_others([str(second)]))
            with self.assertRaisesRegex(ValueError, "in another copy of the mod"):
                self.begun(second)
        self.assertIsNone(test.restore_saves())
        self.assertEqual(there.read_bytes(), save("Three"))
        self.assertEqual(namedsaves.sync(str(second), self.named), [FIRST + "Three.SAV"])

    @unittest.skipUnless(LINKS, "links")
    def test_a_linked_slot_saved_over_and_deleted(self):
        """The game writes through the link, and deletes only the link: the save is back in both places."""
        there = self.linked()
        for instead in (None, save("A file now"), save("Three")):
            slot = self.folder / "SAVE03.SAV"
            if not slot.is_symlink():
                slot.unlink()
                slot.symlink_to(there)
            test = self.begun()
            there.write_bytes(save("The test's third"))
            slot.unlink()
            if instead:
                slot.write_bytes(instead)
            if instead == save("Three"):  # (nothing else to put back)
                self.put(self.folder, save("One"))
            held = []
            real = areatest.gff.write_save
            with mock.patch.object(gff, "write_save", lambda *a: (held.append(set(folderlock._HELD)), real(*a))):
                self.assertIsNone(test.restore_saves())
            self.assertEqual((slot.read_bytes(), there.read_bytes()), (save("Three"), save("Three")))
            self.assertTrue(all(any(str(there.parent) in path for path in locks) for locks in held))
            aside = [p.read_bytes() for p in (areatest.KEPT / areatest.FROM_TEST).iterdir()]
            self.assertIn(save("The test's third"), aside)
            self.assertEqual([p for p in there.parent.iterdir() if areatest.MARK in p.name], [])

    @unittest.skipUnless(LINKS, "links")
    def test_a_slot_linked_to_another_of_the_game(self):
        slot = self.folder / "SAVB01.SAV"
        slot.symlink_to(self.folder / "SAVE01.SAV")
        test = self.begun()
        slot.unlink()
        self.assertIsNone(test.restore_saves())
        self.assertEqual(self.saves(), {**self.MINE, "SAVB01.SAV": save("One")})

    @unittest.skipUnless(LINKS, "links")
    def test_a_linked_slot_deleted_and_its_folder_another_ones_now(self):
        """What has no mark isn't written. What another program writes there meanwhile stops it all."""
        there, slot = self.linked(), self.folder / "SAVE03.SAV"
        test = self.begun()
        there.write_bytes(save("The test's third"))
        slot.unlink()
        with mock.patch.object(gff, "write_save", lambda path, *a, real=gff.write_save: path == str(there) or real(path, *a)):
            self.assertIn("are being changed by another program", test.restore_saves())
        for path in there.parent.glob(areatest.MARK + "*"):
            path.unlink()
        self.assertIn("are back", areatest.recover())
        self.assertEqual((slot.read_bytes(), there.read_bytes()), (save("Three"), save("The test's third")))

    def test_what_says_the_saves_are_back_names_a_save(self):
        """Only a mark is taken away for it."""
        self.begun()
        kept = areatest.Kept()
        with mock.patch.object(areatest, "_tidy"):
            kept.forget({})
        back, slot = areatest.KEPT / areatest.BACK, self.folder / "SAVE02.SAV"
        back.write_bytes(back.read_bytes().partition(b"\n")[0] + b"\n" + json.dumps([str(slot)]).encode())
        self.assertIsNone(areatest.recover())
        self.assertFalse(back.exists())
        self.assertTrue(slot.exists())

    def test_a_save_this_account_cannot_read(self):
        with mock.patch("builtins.open", failing(open, self.folder / "SAVE01.SAV", errno.EACCES)), \
                self.assertRaisesRegex(PermissionError, "Give the account the right to read it"):
            self.begun()

    def test_a_copy_that_reads_back_otherwise(self):
        """No test starts on it."""
        real = gff.write_new
        with mock.patch.object(gff, "write_new", lambda path, data, *a: real(path, data[:9 if path.endswith("1.sav") else None], *a)), \
                self.assertRaisesRegex(OSError, "can't be read back: .*1.sav isn't whole"):
            self.begun()
        self.assertEqual((self.saves(), areatest.pending(), waiting(self.folder)), (self.MINE, False, False))


class NamedCopies(Copies):
    def other_drive(self):
        """EARLIER on another drive than the copies: nothing is renamed from the one to the other."""
        def refuse(real):
            def moved(at, to, *args, **how):
                if namedsaves.EARLIER in str(to) and namedsaves.EARLIER not in str(at):
                    raise OSError(errno.EXDEV, "Invalid cross-device link", at, None, to)
                return real(at, to, *args, **how)
            return moved
        self.patch(gff, "_rename_new", refuse(gff._rename_new))
        self.patch(os, "link", refuse(os.link))
        self.patch(os, "replace", refuse(os.replace))

    def test_earlier_saves_on_another_drive(self):
        self.other_drive()
        game = self.game()
        for n, name in enumerate(("One", "Two", "Three", "Two", "Four")):
            self.put(game, save(name), 1000 * n)
            self.assertEqual(self.sync(game), [f"{FIRST}{name}.SAV"])
        self.assertEqual(copies(self.named), [FIRST + "Four.SAV"])
        self.assertEqual(sorted(earlier(self.named).values()), sorted(map(save, ("One", "Two", "Three"))))

    def test_a_stop_as_a_copy_goes_to_another_drive(self):
        """It is in both places then, and the next time in one."""
        self.other_drive()
        game = self.game()
        self.put(game, save("One"))
        self.sync(game)
        self.put(game, save("Two"), 2000)
        failed = []
        with mock.patch.object(os, "remove", failing(os.remove, os.path.join(self.named, FIRST + "One.SAV"))):
            self.assertEqual(namedsaves.sync(str(game), self.named, failed=failed), [])
        self.assertIn("SAVE01.SAV", failed[0])
        self.assertEqual(self.sync(game), [FIRST + "Two.SAV"])
        self.assertEqual((copies(self.named), list(earlier(self.named).values())), ([FIRST + "Two.SAV"], [save("One")]))

    def test_a_copy_changed_as_it_goes_to_another_drive(self):
        """It isn't deleted then."""
        self.other_drive()
        game, copy = self.game(), Path(self.named, FIRST + "One.SAV")
        self.put(game, save("One"))
        self.sync(game)
        self.put(game, save("Two"), 2000)
        real = namedsaves._keep
        with mock.patch.object(namedsaves, "_keep", lambda *a: (real(*a), copy.write_bytes(save("Changed")))):
            self.sync(game)
        self.assertEqual(copy.read_bytes(), save("Changed"))
        self.sync(game)
        self.assertEqual({p.read_bytes() for p in Path(self.named, namedsaves.EARLIER).iterdir()}, {save("One"), save("Changed")})

    def test_a_long_name_the_player_gave(self):
        """With the date and a number it would be longer than a drive takes."""
        game = self.game()
        self.put(game, save("One"))
        for letter in ("a", "\xe9"):
            self.sync(game)
            name = FIRST + letter * (230 // len(letter.encode())) + ".SAV"
            os.rename(Path(self.named, FIRST + "One.SAV"), Path(self.named, name))
            self.put(game, save("Two"), 2000)
            self.assertEqual(self.sync(game), [FIRST + "Two.SAV"])
            self.put(game, save("One"), 3000)
            self.sync(game)
            self.assertIn(save("One"), self.kept())
            self.assertLess(max(len(os.fsencode(p.name)) for p in Path(self.named, namedsaves.EARLIER).iterdir()), 240)

    def test_what_keeps_a_save_from_being_copied_is_told(self):
        """And the other slots are copied. One saved again meanwhile is no failure."""
        game = self.game()
        for name in ("SAVE01.SAV", "SAVE02.SAV"):
            self.put(game, save(name[:6]), name=name)
        failed, real = [], gff._write
        with mock.patch.object(gff, "_write", lambda dest, *a: failing(real, os.path.join(self.named, FIRST + "SAVE01.SAV"), errno.ENOSPC)(dest, *a)):
            self.assertEqual(namedsaves.sync(str(game), self.named, failed=failed), ["Page 1 slot 02 - SAVE02.SAV"])
        self.assertRegex(failed[0], "^SAVE01.SAV: .*No space left")
        self.assertEqual(len(failed), 1)
        for name in (self.named, game):
            failed.clear()
            with mock.patch.object(os, "listdir", failing(os.listdir, name)):
                self.assertEqual(namedsaves.sync(str(game), self.named, failed=failed), [])
            self.assertTrue(failed and "Input/output error" in failed[0])
        failed.clear()
        with mock.patch.object(namedsaves, "_same_bytes", return_value=False):
            self.assertEqual((namedsaves.sync(str(game), self.named, failed=failed), failed), ([], []))


    def test_the_player_is_told_once_of_a_save_not_copied(self):
        """In the Loader's status line, once it has failed twice: another program may hold a file for a moment."""
        try:
            from dsloader import viewer
        except ImportError:
            self.skipTest("tkinter")
        game, lines = self.game(), []
        window = mock.Mock(_game_dir=str(game), _named_saves=following.NamedSaves(), _wotr_saves_dir=lambda: None)
        window.status.set = lines.append
        self.patch(following, "SAVES_EVERY", 0)
        self.patch(viewer.launch, "saves_overlay", lambda: True)
        full = ["SAVE01.SAV: the drive is full"]
        for fails, line in ((full, []), ([], []), (full, []), (full, [following.not_copied(full)]), (full, []), ([], []),
                            (full, []), (full, [following.not_copied(full)])):
            lines.clear()
            with mock.patch.object(namedsaves, "sync", lambda *a, failed, **k: failed.extend(fails) or []):
                viewer.Viewer._sync_saves(window)
            self.assertEqual(lines, line)


class Folders(Copies):
    @unittest.skipUnless(LINKS, "links")
    def test_a_slot_on_a_drive_that_is_off(self):
        """Its place is an empty folder then: a save put there would be out of sight once the drive is back."""
        game, drive, copy = self.game(), self.root / "drive", self.root / "One.SAV"
        drive.mkdir()
        copy.write_bytes(save("One"))
        for name in ("SAVE01.SAV", "save01.sav"):
            (game / name).symlink_to(drive / "SAVE01.SAV")
            with self.assertRaisesRegex(OSError, "Bring it back and try again"):
                namedsaves.restore(str(copy), str(game), 1, 1, self.named)
            self.assertEqual(list(drive.iterdir()), [])
            (game / name).unlink()

    @unittest.skipUnless(LINKS, "links")
    def test_a_folder_of_the_loaders_on_a_drive_that_is_off(self):
        away = self.root / "Named saves"
        away.symlink_to(self.root / "gone")
        for folder in (away, away / "Earlier saves"):
            with self.assertRaisesRegex(OSError, "Bring it back and try again"):
                gff.make_folder(str(folder))

    @unittest.skipUnless(LINKS, "links")
    def test_the_named_saves_button_with_their_drive_off(self):
        try:
            from dsloader import viewer
        except ImportError:
            self.skipTest("tkinter")
        away, lines = self.root / "Named saves", []
        away.symlink_to(self.root / "gone")
        self.patch(namedsaves, "NAMED_WOTR", str(away))
        window = mock.Mock(_wotr_saves_dir=lambda: None)
        window.status.set = lines.append
        viewer.Viewer.open_named_saves(window, True)
        self.assertIn("Bring it back and try again", lines[0])

    def test_a_drive_that_is_not_there(self):
        with mock.patch.object(gff.looks, "is_folder", return_value=False), self.assertRaisesRegex(OSError, "drive isn't there"):
            gff.make_folder(str(self.root / "a" / "b"))


class Brought(Copies):
    def setUp(self):
        super().setUp()
        self.patch(os, "environ", {**os.environ, ownsaves.SAVES_ENV: str(self.root / "data")})
        self.folder = self.game()
        os.truncate(self.folder / "DSUN.EXE", ravager.WOTR_SIZE)
        self.own = Path(ownsaves.folder(str(self.folder)))
        self.cloud = self.folder / "cloud_saves"
        self.cloud.mkdir()

    def bring(self):
        return ownsaves.bring_cloud(str(self.folder), ownsaves.bring(str(self.folder)))

    def test_a_look_that_fails(self):
        """The game folder's save isn't passed over, for GOG's of another game to take its slot."""
        self.put(self.folder, save("Mine"))
        self.put(self.cloud, save("GOG's"))
        for name in ("stat", "listdir"):
            at = self.folder / "SAVE01.SAV" if name == "stat" else self.folder
            with mock.patch.object(os, name, failing(getattr(os, name), at)), self.assertRaises(OSError):
                self.bring()
            self.assertFalse((self.own / "SAVE01.SAV").exists())
        with mock.patch.object(ownsaves, "_whole", lambda data: data != save("Mine")):  # (still being written)
            self.assertEqual(self.bring(), [])
        self.assertFalse((self.own / "SAVE01.SAV").exists())
        self.assertEqual(self.bring(), [])
        self.assertEqual((self.own / "SAVE01.SAV").read_bytes(), save("Mine"))

    def test_one_wait_for_all(self):
        self.patch(ownsaves, "SETTLED", 1)
        for n in range(1, 11):
            self.put(self.folder, save(f"Mine {n}"), time.time(), f"SAVB{n:02d}.SAV")
            self.put(self.cloud, save(f"GOG's {n}"), time.time(), f"SAVE{n:02d}.SAV")
        slept, sleep = [], time.sleep

        def count(seconds):
            slept.append(seconds)
            sleep(seconds)

        with mock.patch.object(ownsaves.time, "sleep", count):
            self.assertEqual(len(self.bring()), 10)
        # (the time slept, not the clock's: a slow computer took 11.7 seconds over one wait, 2026-12-28)
        self.assertLess(sum(slept), 5)  # (a wait for each save sleeps some 20 seconds)
        self.assertEqual(len(list(self.own.glob("*.SAV"))), 20)

    def test_a_file_left_empty(self):
        """By a Loader stopped as it brought a save: only its own time counts, not its date, and it is waited for only where
        there is a save to bring."""
        self.patch(ownsaves, "LEFT_EMPTY", 2)
        self.own.mkdir(parents=True)
        slot = self.own / "SAVE01.SAV"
        for when in (1000, time.time() + 9999):
            slot.write_bytes(b"")
            os.utime(slot, (when, when))
            start = time.monotonic()
            self.bring()
            self.assertLess(time.monotonic() - start, 1.8)
            self.put(self.folder, save("Mine"))
            self.bring()
            self.assertGreater(time.monotonic() - start, 2)
            self.assertEqual(slot.read_bytes(), save("Mine"))
            (self.folder / "SAVE01.SAV").unlink()

    def test_a_slow_drive(self):
        """Every save has its two looks, however long the others take, and the empty files in the way theirs."""
        for n in range(1, 11):
            for page in "EBCD":
                self.put(self.folder, save(f"{page}{n}"), name=f"SAV{page}{n:02d}.SAV")
        self.own.mkdir(parents=True)
        self.patch(ownsaves, "SETTLED", 2.0)
        for seconds in (0.01, 0.04, 0.1, 0.2, 0.7, 3):
            for path in self.own.glob("SAV*"):
                path.unlink()
            for n in range(1, 11):
                (self.own / f"SAVC{n:02d}.SAV").write_bytes(b"")
            ownsaves._SEEN.clear()
            ownsaves._EMPTY.clear()
            SlowDrive(self, seconds)
            self.bring()
            self.assertEqual(len([p for p in self.own.glob("SAV*.SAV") if p.read_bytes()]), 40, seconds)
            self.assertIsNone(ownsaves.not_brought())

    def test_one_that_keeps_changing_is_told(self):
        """And the others are brought."""
        self.patch(ownsaves, "SETTLED", 2.0)
        for name in ("SAVE01.SAV", "SAVE02.SAV"):
            self.put(self.folder, save(name), name=name)
        self.put(self.cloud, save("GOG's"), name="SAVE03.SAV")
        clock, real = SlowDrive(self, 0.1), ownsaves.finished

        def changing(path):
            if path.endswith(("SAVE02.SAV", "SAVE03.SAV")):
                Path(path).write_bytes(save(str(clock.now)))
            return real(path)
        self.patch(ownsaves, "finished", changing)
        self.bring()
        self.assertEqual([p.name for p in self.own.glob("SAV*")], ["SAVE01.SAV"])
        for part in (str(self.folder / "SAVE02.SAV"), str(self.cloud / "SAVE03.SAV"), "The next start tries again"):
            self.assertIn(part, ownsaves.not_brought())
        self.patch(ownsaves, "finished", real)
        self.bring()
        self.assertIsNone(ownsaves.not_brought())

    def in_own(self):
        return {p.name: p.read_bytes() for p in self.own.glob("*.SAV")}

    def test_an_area_tests_saves_stay_where_they_are(self):
        """Another copy of the mod's, running or cut short, or this one's. They would be the player's for good."""
        self.patch(launch, "find_game_dir", lambda *a, **k: None)
        self.patch(ravager, "find_dir", lambda *a, **k: str(self.folder))
        first = areatest.KEPT
        self.put(self.folder, save("Mine"))
        self.put(self.cloud, save("GOG's"), name="SAVE02.SAV")
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: ""}):
            areatest._keep([self.folder, self.cloud], "wotr")
        self.put(self.folder, save("The test's"))
        self.put(self.cloud, save("The test's"), name="SAVE02.SAV")
        for home, words in ((self.root / "mod 2" / "area-test-saves", "in another copy of the mod isn't over.*lacks these for now"),
                            (first, "from before an area test aren't back yet. So the game's list lacks these for now")):
            asked, real = [], ownsaves.settled
            with mock.patch.object(areatest, "KEPT", home), \
                    mock.patch.object(ownsaves, "settled", lambda paths: asked.extend(paths) or real(paths)):
                self.bring()
            self.assertEqual((self.in_own(), asked), ({}, []))  # (nor waited for: its game may be saving)
            self.assertRegex(ownsaves.not_brought(), words)
            for path in (self.folder / "SAVE01.SAV", self.cloud / "SAVE02.SAV"):
                self.assertEqual(ownsaves.not_brought().count(str(path)), 1)
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: ""}):
            self.assertIn("are back", areatest.recover())
        self.bring()
        self.assertEqual(self.in_own(), {"SAVE01.SAV": save("Mine"), "SAVE02.SAV": save("GOG's")})
        self.assertIsNone(ownsaves.not_brought())

    def test_a_test_begun_as_a_save_is_brought(self):
        """And one that is over again by then: what was read may be a save of it."""
        self.put(self.folder, save("Mine"))
        mark, real = self.folder / f"{areatest.MARK}-01234567", ownsaves.settled
        for over in (False, True):
            def read(paths):
                self.put(self.folder, save("The test's"))
                out = real(paths)
                if over:
                    self.put(self.folder, save("Mine"))
                else:
                    mark.write_bytes(b"0\n")
                return out
            with mock.patch.object(ownsaves, "settled", read):
                self.bring()
            self.assertEqual(self.in_own(), {})
            self.assertIn("SAVE01.SAV", ownsaves.not_brought())
            mark.unlink(missing_ok=True)
        self.bring()
        self.assertEqual(self.in_own(), {"SAVE01.SAV": save("Mine")})

    def test_a_save_that_was_cut_off_is_told(self):
        self.put(self.folder, save("Mine")[:-40])
        self.put(self.folder, save("Two"), name="SAVE02.SAV")
        self.bring()
        self.assertEqual(self.in_own(), {"SAVE02.SAV": save("Two")})
        self.assertRegex(ownsaves.not_brought(), "^These saves were cut off .*SAVE01.SAV. Save them again .* or delete them.$")

    def test_nothing_to_wait_for(self):
        """An empty file, or part of a save, in both folders: no wait at every start."""
        self.own.mkdir(parents=True)
        for data in (b"", save("Mine")[:40]):
            (self.own / "SAVE01.SAV").write_bytes(b"")
            self.put(self.folder, data)
            clock = SlowDrive(self, 0)
            self.bring()
            self.assertEqual(clock.now, 1000)

    def test_what_to_do_is_said(self):
        self.put(self.folder, save("Mine"))
        with mock.patch("builtins.open", failing(open, self.folder / "SAVE01.SAV", errno.EACCES)), \
                self.assertRaisesRegex(PermissionError, "Give the account the right to read it"):
            self.bring()

    @unittest.skipUnless(LINKS, "links")
    def test_a_cloud_saves_that_leads_nowhere(self):
        self.cloud.rmdir()
        self.cloud.symlink_to(self.root / "gone")
        with self.assertRaisesRegex(OSError, "delete the link"):
            ownsaves.played(str(self.folder), True)
        other = self.game("no folder of its own")
        (other / "cloud_saves").symlink_to(self.root / "gone")
        with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: ""}), self.assertRaisesRegex(OSError, "delete the link"):
            namedsaves.saves_dir(str(other), sure=True)


class Changed(Copies):
    """What the Loader changes in a save by itself, at a start."""

    def written(self, path, whole):
        """PATH still written by another program: cut off now, WHOLE in a moment."""
        self.patch(ownsaves, "SETTLED", 0.3)
        threading.Timer(0.1, lambda: path.write_bytes(whole)).start()

    def test_sheets(self):
        game = self.game()
        narrow = [save_file(name, ravager.GAME_SHEET_SIZE) for name in ("Before", "After")]
        self.put(game, narrow[0])
        self.written(game / "SAVE01.SAV", narrow[1])
        self.assertEqual(ravager.widen_files(str(game)), ["SAVE01.SAV"])
        now = (game / "SAVE01.SAV").read_bytes()
        self.assertEqual((namedsaves.save_name(now, True), (game / "SAVE01.SAV.42H").read_bytes()), ("After", narrow[1]))
        self.put(game, narrow[0])
        self.put(game, narrow[1], name="SAVE02.SAV")
        real = ownsaves.finished
        with mock.patch.object(ownsaves, "finished", lambda path: None if path.endswith("SAVE02.SAV") else real(path)), \
                self.assertRaisesRegex(OSError, "Close that program, and start again"):
            ravager.widen_files(str(game))
        self.assertEqual([(game / name).read_bytes() for name in ("SAVE01.SAV", "SAVE02.SAV")], narrow)

    def test_sheets_of_a_save_this_account_cannot_read(self):
        game = self.game()
        self.put(game, save("One"))
        with mock.patch("builtins.open", failing(open, game / "SAVE01.SAV", errno.EACCES)), \
                self.assertRaisesRegex(PermissionError, "Give the account the right to read it"):
            ravager.widen_files(str(game))

    def test_a_roster_the_party_goes_to(self):
        """The transfer reads it whole, or changes nothing."""
        party, roster = self.root / "party.sav", self.root / "CHARSAVE.GFF"
        for path in (party, roster):
            path.write_bytes(b"its beginning")
        real = ownsaves.finished
        with mock.patch.object(ownsaves, "finished", lambda path: None if path == str(roster) else real(path)), \
                self.assertRaisesRegex(OSError, "CHARSAVE.GFF is being changed by another program. Try again"):
            ravtransfer._take_party(str(party), "", str(roster), None, None, None, None, True, None)

    def test_volumes(self):
        path = self.game() / "CHARSAVE.GFF"
        self.patch(sfxvolume, "rosters", lambda folder: [str(path)])
        self.patch(sfxvolume, "with_level", lambda data, *_: data.replace(b"low", b"top"))
        for whole, now in ((None, b"top"), (b"low, and more", b"low, and more")):
            path.write_bytes(b"low")
            if whole:
                self.written(path, whole)
            sfxvolume.set_roster("game", (0, 0), [])
            self.assertEqual(path.read_bytes(), now)


class NoGuesses(unittest.TestCase):
    """Rule 6: os.path's exists, isfile and the like, pathlib's and glob answer "no" to any error."""
    MODULES = ("areaeditrecovery", "areaitems", "areanumbers", "arearenumber", "areas", "areatest", "files", "folderlock",
               "journal", "layoutfile", "ownfiles", "prepcache", "quests", "namedsaves", "ownsaves", "quicksave", "ravtransfer")
    ASKING = {"exists", "lexists", "isfile", "isdir", "islink", "is_file", "is_dir", "is_symlink", "glob", "rglob", "names_in"}
    # {module.function: why a wrong "no" loses nothing there}
    ALLOWED = {
        "areatest._bring_back": "whether a line for the player names made-in-test",
        "areatest.install": "no map for the test then, which is said",
        "areas.other": "no map built with the other game's things then, which is said",
        "areatest.write": "the plan's own maps of the test before, not saves",
        "files.worth": "which of two files that differ by their case: one that can't be told is the worst",
        "namedsaves.saves_dir": "for readers only; what writes asks SURE",
        "ravtransfer.made_objects": "its own copy, just made in a folder of its own",
    }

    def test_no_guess_decides_about_a_save(self):
        found = {}
        for module in self.MODULES:
            tree = ast.parse(Path(HERE, "dsloader", module + ".py").read_text(encoding="utf-8"))
            for part in ast.walk(tree):
                if isinstance(part, ast.FunctionDef):
                    for call in ast.walk(part):
                        name = isinstance(call, ast.Call) and getattr(call.func, "attr", getattr(call.func, "id", ""))
                        if name in self.ASKING:
                            found.setdefault(f"{module}.{part.name}", set()).add(name)
        self.assertEqual({where: names for where, names in found.items() if where not in self.ALLOWED}, {})
        self.assertEqual(set(self.ALLOWED) - set(found), set())


if __name__ == "__main__":
    unittest.main()
