"""What the Loader takes a look at the player's saves for (the review's fourth round, 2026-12-26): one that fails is no
"nothing there", another clock's date is no answer, and another copy of the mod's test, a link or a file under two names
is seen for what it is. The rules are in DEVELOPMENT-INTERNALS.md, "Whose a save is, and who may change it".
Run from the obsidian-edition folder with "python -m unittest tests.test_saves_looks"."""

import ast
import errno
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

from dsloader import areatest, gff, launch, namedsaves, ownsaves, ravager, sfxvolume  # noqa: E402
from test_namedsaves import earlier, save  # noqa: E402
from test_ravquicksave import save_file  # noqa: E402
from test_save_guards import LINKS, copies  # noqa: E402
from test_saves_kept import FIRST, Copies  # noqa: E402

TWO_CASES = os.path.normcase("A") != os.path.normcase("a") and sys.platform != "darwin"


def failing(real, path, error=errno.EIO):
    """REAL, a look, that fails for PATH."""
    def looked(at, *args, **how):
        if Path(at) == Path(path):
            raise OSError(error, os.strerror(error), str(at))
        return real(at, *args, **how)
    return looked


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
                self.assertTrue(areatest.waiting(str(self.folder)))
        self.assertIsNone(test.restore_saves())
        self.assertFalse(areatest.waiting(str(self.folder)))

    def test_a_start_tells_of_another_copys_test(self):
        self.begun()
        for name, value in (("GAME_LOCK", str(self.root / "game.lock")), ("load_settings", lambda **kw: {}),
                            ("_launch", lambda *a: (launch._run([sys.executable, "-c", ""]), None))):
            self.patch(launch, name, value)
        self.addCleanup(launch.RECOVERED.clear)
        self.addCleanup(launch.release_game)
        first = str(areatest.KEPT)
        self.patch(areatest, "KEPT", self.root / "mod 2" / "area-test-saves")
        launch.launch(str(self.folder))[0].wait()
        self.assertEqual(len(launch.RECOVERED), 1)
        self.assertIn(first, launch.RECOVERED[0])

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

    def test_a_copy_that_reads_back_otherwise(self):
        """No test starts on it."""
        real = gff.write_new
        with mock.patch.object(gff, "write_new", lambda path, data, *a: real(path, data[:9 if path.endswith("1.sav") else None], *a)), \
                self.assertRaisesRegex(OSError, "can't be read back: .*1.sav isn't whole"):
            self.begun()
        self.assertEqual((self.saves(), areatest.pending(), areatest.waiting(str(self.folder))), (self.MINE, False, False))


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
        window = mock.Mock(_game_dir=str(game), _saves_due=0.0, _saves_failed=([], []), _wotr_saves_dir=lambda: None)
        window.status.set = lines.append
        self.patch(viewer, "SAVES_EVERY", 0)
        self.patch(viewer.launch, "saves_overlay", lambda: True)
        full = ["SAVE01.SAV: the drive is full"]
        for fails, line in ((full, []), ([], []), (full, []), (full, [viewer.NOT_COPIED + full[0]]), (full, []), ([], []),
                            (full, []), (full, [viewer.NOT_COPIED + full[0]])):
            lines.clear()
            with mock.patch.object(namedsaves, "sync", lambda *a, failed, **k: failed.extend(fails) or []):
                viewer.Viewer._sync_saves(window)
            self.assertEqual(lines, line)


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
        self.patch(ownsaves, "SETTLED", 0.5)
        for n in range(1, 11):
            self.put(self.folder, save(f"Mine {n}"), time.time(), f"SAVB{n:02d}.SAV")
            self.put(self.cloud, save(f"GOG's {n}"), time.time(), f"SAVE{n:02d}.SAV")
        start = time.monotonic()
        self.assertEqual(len(self.bring()), 10)
        self.assertLess(time.monotonic() - start, 3)
        self.assertEqual(len(list(self.own.glob("*.SAV"))), 20)

    def test_a_file_left_empty(self):
        """By a Loader stopped as it brought a save: only its own time counts, not its date, and it is waited for only where
        there is a save to bring."""
        self.patch(ownsaves, "LEFT_EMPTY", 0.4)
        self.own.mkdir(parents=True)
        slot = self.own / "SAVE01.SAV"
        for when in (1000, time.time() + 9999):
            slot.write_bytes(b"")
            os.utime(slot, (when, when))
            start = time.monotonic()
            self.bring()
            self.assertLess(time.monotonic() - start, 0.3)
            self.put(self.folder, save("Mine"))
            self.bring()
            self.assertGreater(time.monotonic() - start, 0.4)
            self.assertEqual(slot.read_bytes(), save("Mine"))
            (self.folder / "SAVE01.SAV").unlink()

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
    MODULES = ("areatest", "folderlock", "namedsaves", "ownsaves", "quicksave", "ravtransfer")
    ASKING = {"exists", "lexists", "isfile", "isdir", "islink", "is_file", "is_dir", "is_symlink", "glob", "rglob", "names_in"}
    # {module.function: why a wrong "no" loses nothing there}
    ALLOWED = {
        "areatest._bring_back": "whether a line for the player names made-in-test",
        "areatest.install": "no map for the test then, which is said",
        "areatest.write": "the plan's own maps of the test before, not saves",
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
