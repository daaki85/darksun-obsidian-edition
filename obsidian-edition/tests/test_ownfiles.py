"""The player's own maps, settings and Journal while something is wrong with the disk for an instant, or another program
writes in the same place: nothing of theirs is written over or left out without a word (the save check's round one)."""
import errno
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, freeze, gff, journal, launch, layoutfile, look, ownfiles  # noqa: E402


def once(module, name, path, error=errno.ENOENT):
    """The first call of MODULE's NAME for PATH fails with ERROR."""
    real, left = getattr(module, name), [1]

    def call(at, *args, **kwargs):
        if left and os.fspath(at) == str(path):
            left.pop()
            raise OSError(error, os.strerror(error), str(at))
        return real(at, *args, **kwargs)
    return mock.patch.object(module, name, call)


class Folder(unittest.TestCase):
    def setUp(self):
        import builtins
        self.builtins = builtins
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        for module in (ownfiles, launch):
            wait = mock.patch.object(module.time, "sleep")
            wait.start()
            self.addCleanup(wait.stop)


class Files(Folder):
    def test_a_file_that_cannot_be_read_for_now_is_not_none(self):
        path = self.folder / "mine.json"
        self.assertIsNone(ownfiles.read(path))
        path.write_bytes(b"x")
        for error in errno.ENOENT, errno.EIO, errno.EACCES:
            with once(self.builtins, "open", path, error):
                self.assertEqual(ownfiles.read(path), b"x")
            with once(os, "listdir", self.folder, error):
                self.assertEqual(ownfiles.names(self.folder), ["mine.json"])
        self.assertEqual(ownfiles.names(self.folder / "none"), [])
        with mock.patch.object(look.os, "listdir", side_effect=OSError(errno.EIO, "disk")), self.assertRaises(OSError):
            ownfiles.names(self.folder)

    @unittest.skipIf(os.name == "nt", "links need rights there")
    def test_a_link_to_a_drive_that_is_off_is_not_none(self):
        path = self.folder / "mine.json"
        path.symlink_to(self.folder / "drive" / "mine.json")
        with self.assertRaises(OSError):
            ownfiles.read(path)

    def test_a_layout_written_again_on_a_full_disk_stays_whole(self):
        path = self.folder / "mine.json"
        path.write_text('{"area":77}')
        with mock.patch.object(gff.os, "fsync", side_effect=OSError(errno.ENOSPC, "full")), self.assertRaises(OSError):
            layoutfile.main([str(path)])
        self.assertEqual(path.read_text(), '{"area":77}')
        layoutfile.main([str(path)])
        self.assertEqual(path.read_text(), layoutfile.text({"area": 77}))

    def test_a_report_whose_date_cannot_be_read_is_left(self):
        for n in range(1, 25):
            path = self.folder / f"freeze-2026-02-{n:02d}-000000.zip"
            path.write_text("z")
            os.utime(path, (1000 + n, 1000 + n))
        newest = self.folder / "freeze-2026-02-24-000000.zip"
        with once(os.path, "getmtime", newest, errno.EIO):
            freeze.prune(str(self.folder), str(self.folder / "freeze-2026-02-25-000000.zip"))
        self.assertTrue(newest.exists())


class Settings(Folder):
    MINE = {"settings_version": launch.SETTINGS_VERSION, "speakers": {"12": "My name"}}

    def setUp(self):
        super().setUp()
        self.path = self.folder / "settings.json"
        at = mock.patch.object(launch, "SETTINGS", str(self.path))
        at.start()
        self.addCleanup(at.stop)

    def now(self):
        return json.loads(self.path.read_text())

    def test_one_failed_look_does_not_make_new_settings(self):
        self.path.write_text(json.dumps(self.MINE))
        with once(self.builtins, "open", str(self.path)):
            launch.update_settings({"cycles": "y"})
        self.assertEqual(self.now(), {**self.MINE, "cycles": "y"})

    @unittest.skipIf(os.name == "nt", "links need rights there")
    def test_a_link_stays_and_is_never_taken_for_none(self):
        drive = self.folder / "drive"
        self.path.symlink_to(drive / "s.json")
        with self.assertRaises(launch.SettingsUnreadable):
            launch.update_settings({"cycles": "y"})
        self.assertTrue(self.path.is_symlink())
        drive.mkdir()
        (drive / "s.json").write_text(json.dumps(self.MINE))
        launch.update_settings({"cycles": "y"})
        self.assertTrue(self.path.is_symlink())
        self.assertEqual(json.loads((drive / "s.json").read_text()), {**self.MINE, "cycles": "y"})

    @unittest.skipIf(os.name == "nt", "links need rights there")
    def test_a_damaged_file_that_a_link_leads_to(self):
        """A sync tool may be half way through it: the link stays, and one copy is kept of each damaged text."""
        there = self.folder / "s.json"
        self.path.symlink_to(there)
        for text in "damaged", "damaged", "damaged again":
            there.write_text(text)
            with mock.patch.object(launch.time, "sleep"):
                self.assertEqual(launch.load_settings(), {})
            self.assertEqual((self.path.is_symlink(), there.read_text()), (True, text))
        self.assertEqual(sorted(p.read_text() for p in self.folder.glob("settings.json.bad*")), ["damaged", "damaged again"])
        there.write_text(json.dumps(self.MINE))
        launch.update_settings({"cycles": "y"})
        self.assertEqual((self.path.is_symlink(), json.loads(there.read_text())), (True, {**self.MINE, "cycles": "y"}))

    def test_a_damaged_file_kept_before_is_never_written_over(self):
        self.path.write_text("damaged now")
        kept = self.folder / "settings.json.bad"
        kept.write_text("damaged before")
        with mock.patch.object(os.path, "exists", return_value=False):  # (a look that fails)
            self.assertEqual(launch.load_settings(), {})
        self.assertEqual((kept.read_text(), (self.folder / "settings.json.bad-2").read_text()), ("damaged before", "damaged now"))

    def test_settings_put_right_meanwhile_are_the_ones_used(self):
        """By another Loader, before this one has the lock; or by a program that was half way through writing them."""
        self.path.write_text(json.dumps(self.MINE)[:-3])
        real = launch._settings_file_lock

        def lock():
            self.path.write_text(json.dumps(self.MINE))
            return real()
        with mock.patch.object(launch, "_settings_file_lock", lock):
            self.assertEqual(launch.load_settings()["speakers"], self.MINE["speakers"])
        self.path.write_text(json.dumps(self.MINE)[:-3])
        with mock.patch.object(launch.time, "sleep", lambda s: self.path.write_text(json.dumps(self.MINE))):
            self.assertEqual(launch.load_settings()["speakers"], self.MINE["speakers"])
        self.assertEqual([p.name for p in self.folder.glob("*.bad*")], [])

    def test_an_upgrade_keeps_what_another_loader_saved_meanwhile(self):
        old = {"settings_version": 1, "speakers": {"12": "My name"}}
        self.path.write_text(json.dumps(old))
        real = launch._settings_file_lock

        def lock():
            self.path.write_text(json.dumps({**old, "cycles": "y"}))
            return real()
        with mock.patch.object(launch, "_settings_file_lock", lock):
            launch.load_settings()
        self.assertEqual((self.now()["cycles"], self.now()["settings_version"]), ("y", launch.SETTINGS_VERSION))


class Journal(Folder):
    class Game:
        def __init__(self, head):
            self.head = head

        def play(self, book, *texts):
            for _ in range(3):
                book.sync(lambda: self.head, self.write, 1000)
            for text in texts:
                book.add("message", text, 1000)
                book.sync(lambda: self.head, self.write, 1000)

        def write(self, head):
            self.head = head
            return True

    def setUp(self):
        super().setUp()
        self.path = self.folder / "Journal" / "journal.jsonl"
        self.fill(3)

    def fill(self, count, path=None):
        path = path or self.path
        path.parent.mkdir(exist_ok=True)
        path.write_text("".join(journal.Entry(n, n - 1, "message", n * 10, text=f"old{n}").line() + "\n"
                                for n in range(1, count + 1)))

    def shown(self, head):
        return [entry.text for entry in journal.Journal(str(self.path)).chain(head)]

    OLD = ["old1", "old2", "old3"]

    def test_a_file_away_at_first_keeps_every_save_its_own_lines(self):
        for head, before in (3, self.OLD), (0, []):
            with self.subTest(head):
                self.fill(3)
                away = self.folder / "away"
                os.rename(self.path.parent, away)
                book, game = journal.Journal(str(self.path)), self.Game(head)
                game.play(book, "a", "b")  # (in a new file, for there is none)
                for made in self.path.parent.iterdir():
                    made.unlink()
                self.path.parent.rmdir()
                os.rename(away, self.path.parent)
                game.play(book, "c")
                book.close()
                self.assertEqual(self.shown(3), self.OLD)
                self.assertEqual(self.shown(game.head), [*before, "a", "b", "c"])

    def test_another_computers_file_put_there_while_playing(self):
        book, game = journal.Journal(str(self.path)), self.Game(3)
        game.play(book, "a")
        self.fill(6, self.folder / "Journal" / "new")
        os.replace(self.folder / "Journal" / "new", self.path)
        game.play(book, "b", "c")
        book.close()
        self.assertEqual(self.shown(6), [f"old{n}" for n in range(1, 7)])
        self.assertEqual(self.shown(game.head), [*self.OLD, "a", "b", "c"])

    def test_the_file_changed_for_another_in_every_way(self):
        """Another computer's, that played on from the same Journal or began one of its own; an older copy; none. The
        game's lines, and every line of the other file, are found again by the numbers of the saves."""
        def theirs(first, count, parent):
            return "".join(journal.Entry(first + n, first + n - 1 if n else parent, "message", 9, text=f"their{n}").line() + "\n"
                           for n in range(count))
        for before in 0, 1, 3:
            for ours in 1, 4:
                for count in 0, 1, 2, 9, None:
                    for shared in True, False:
                        self.fill(before)
                        old = self.path.read_text() if shared else ""
                        with self.subTest(before=before, ours=ours, count=count, shared=shared):
                            book, game = journal.Journal(str(self.path)), self.Game(before)
                            game.play(book, *(f"a{n}" for n in range(ours)))
                            if count is None:
                                self.path.unlink()
                            else:
                                first = before + 1 if shared else 1
                                self.path.write_text(old + theirs(first, count, first - 1))
                            game.play(book, "b", "c")
                            self.assertTrue(book.close())
                            self.assertEqual(self.shown(game.head), self.OLD[:before] + [f"a{n}" for n in range(ours)] + ["b", "c"])
                            if count:
                                self.assertEqual(self.shown(first + count - 1),
                                                 (self.OLD[:before] if shared else []) + [f"their{n}" for n in range(count)])
                            lines = self.path.read_text().splitlines()
                            self.assertTrue(all(journal.Entry.parse(line) for line in lines))

    def test_a_line_alike_after_one_that_is_not(self):
        """Both computers' third entry says the same, after a second of their own."""
        def line(ident, text):
            return journal.Entry(ident, ident - 1, "message", 9, text=text).line() + "\n"
        self.path.write_text(line(1, "one") + line(2, "mine") + line(3, "Yes"))
        book, game = journal.Journal(str(self.path)), self.Game(3)
        game.play(book)
        self.path.write_text(line(1, "one") + line(2, "theirs") + line(3, "Yes"))
        game.play(book, "on")
        book.close()
        self.assertEqual((self.shown(game.head), self.shown(3)), (["one", "mine", "Yes", "on"], ["one", "theirs", "Yes"]))

    def test_a_save_of_this_evening_loaded_after_the_change(self):
        book, game = journal.Journal(str(self.path)), self.Game(3)
        game.play(book, "a")
        saved = game.head
        game.play(book, "b")
        self.fill(6)
        game.play(book, "c")
        game.head = saved
        game.play(book)
        self.assertEqual([entry.text for entry in book.chain()], [*self.OLD, "a"])

    def test_two_loaders_and_a_disk_that_refuses_one_for_a_while(self):
        for old in 0, 3:
            for refused in 1, 3:
                for other in 1, 4:
                    self.fill(old)
                    a, game = journal.Journal(str(self.path)), self.Game(old)
                    game.play(a)
                    with mock.patch.object(journal.os, "fsync", side_effect=OSError(errno.ENOSPC, "full")):
                        game.play(a, *(f"a{n}" for n in range(refused)))
                    b, second = journal.Journal(str(self.path)), self.Game(0)
                    second.play(b, *(f"b{n}" for n in range(other)))
                    b.close()
                    game.play(a, "last")
                    a.close()
                    with self.subTest(old=old, refused=refused, other=other):
                        self.assertEqual(self.shown(game.head), self.OLD[:old] + [f"a{n}" for n in range(refused)] + ["last"])
                        self.assertEqual(self.shown(second.head), [f"b{n}" for n in range(other)])

    def test_a_disk_that_goes_on_refusing_is_told(self):
        book, game = journal.Journal(str(self.path)), self.Game(3)
        with mock.patch.object(journal.os, "makedirs", side_effect=OSError(errno.ENOSPC, "No space left")), \
                mock.patch.object(journal.time, "sleep"):
            game.play(book, "a")
            self.assertEqual(book.trouble(), "")  # (a moment's says nothing)
            with mock.patch.object(journal, "TOLD_AFTER", 0):
                self.assertIn("No space left", book.trouble())
            self.assertFalse(book.close())
        self.assertTrue(book.close())
        with mock.patch.object(journal, "TOLD_AFTER", 0):
            self.assertEqual(book.trouble(), "")

    def test_the_last_lines_are_tried_again_at_the_close(self):
        book = journal.Journal(str(self.path))
        book.add("message", "said", 5)
        with once(self.builtins, "open", str(self.path), errno.EIO), once(journal.os, "makedirs", self.path.parent, errno.EIO):
            book.close()
        self.assertIn("said", self.path.read_text())

    def test_a_line_separator_in_a_text_is_no_end_of_line(self):
        book, game = journal.Journal(str(self.path)), self.Game(3)
        game.play(book, "one\u2028two")
        self.assertEqual(self.shown(game.head)[-1], "one\u2028two")


class Maps(Folder):
    def test_a_failed_listing_never_leaves_the_maps_out_in_silence(self):
        """areas.LEFT_OUT empty, the start's copies were recorded as good, and kept without the player's maps."""
        (self.folder / "areas" / "sl").mkdir(parents=True)
        (self.folder / "areas" / "sl" / "mine.json").write_text(json.dumps({"game": "sl", "area": 77}))
        (self.folder / "dos").mkdir()
        with mock.patch.object(areas, "LAYOUTS", self.folder / "areas"):
            with mock.patch.object(os, "listdir", side_effect=OSError(errno.EIO, "disk")), \
                    mock.patch.object(os, "scandir", side_effect=OSError(errno.EIO, "disk")):
                self.assertIsNotNone(areas.install(str(self.folder / "game"), str(self.folder / "dos"), "sl"))
                self.assertTrue(areas.LEFT_OUT)
                self.assertEqual(list(areas.saved_layouts("sl", staged=False, sure=False)), [])
                with self.assertRaises(OSError):
                    list(areas.saved_layouts("sl", staged=False))
            self.assertEqual([path.name for path, _ in areas.saved_layouts("sl", staged=False)], ["mine.json"])
        del areas.LEFT_OUT[:]


class Clock:
    """A window's timers."""

    def __init__(self):
        self.time, self.jobs, self.count = 0, {}, 0

    def bind(self, *args, **more):
        pass

    def after(self, wait, job):
        self.count += 1
        self.jobs[self.count] = self.time + wait, job
        return self.count

    def after_cancel(self, n):
        self.jobs.pop(n, None)

    def wait(self, ms):
        self.time += ms
        for n, (when, job) in list(self.jobs.items()):
            if when <= self.time and self.jobs.pop(n, None):
                job()


class Copies(Folder):
    LAYOUT = {"game": "sl", "area": 77}

    def setUp(self):
        super().setUp()
        try:
            from dsloader import areaeditrecovery
        except ImportError as error:
            self.skipTest(str(error))
        self.recovery = areaeditrecovery
        at = mock.patch.object(areaeditrecovery, "FOLDER", self.folder)
        at.start()
        self.addCleanup(at.stop)
        self.clock, self.said = Clock(), []
        self.keeper = areaeditrecovery.Recovery(self.clock, self.said.append)
        self.addCleanup(self.keeper.done)  # (Windows deletes no file that is open)

    def change(self, name):
        self.keeper.later(lambda: (None, {**self.LAYOUT, "name": name}, None))

    def name(self):
        return json.loads(self.keeper.file.read_text())["layout"]["name"]

    def test_a_copy_that_failed_is_told_and_tried_again(self):
        self.change("one")
        with mock.patch.object(gff, "write_atomic", side_effect=OSError(errno.ENOSPC, "full")):
            self.clock.wait(self.recovery.WAIT)
        self.assertIn("Save the map", self.said[0])
        self.assertFalse(self.keeper.file.exists())
        self.clock.wait(self.recovery.MOST)
        self.assertEqual(self.name(), "one")
        self.assertEqual(self.clock.jobs, {})

    def test_painting_without_a_pause_is_kept_on_the_way(self):
        for n in range(60):
            self.change(f"stroke{n}")
            self.clock.wait(1000)
        self.assertGreaterEqual(int(self.name()[6:]), 49)

    def test_an_editor_is_known_by_its_lock_and_not_by_a_number_used_again(self):
        self.change("one")
        self.clock.wait(self.recovery.WAIT)
        with mock.patch.object(launch, "pid_alive", return_value=False):
            self.assertEqual(self.recovery.left("sl"), [])  # (it runs, and holds its lock)
        os.close(self.keeper.held)  # (cut off)
        self.keeper.held = None
        with mock.patch.object(launch, "pid_alive", return_value=True):
            (file, held), = self.recovery.left("sl")
        self.assertEqual(held["layout"]["name"], "one")
        self.recovery.discard(file)
        self.assertEqual(list(self.folder.iterdir()), [])
        (self.folder / f"area-recovery-{os.getpid()}-1.json").write_text(json.dumps(
            {"path": None, "layout": self.LAYOUT, "saved": None}))  # (an older Loader's, whose number this one has now)
        self.assertEqual(len(self.recovery.left("sl")), 1)

    def test_a_lock_the_system_refuses_for_a_moment(self):
        """A second editor took the first for cut off, and No deleted its unsaved copy."""
        real, left = launch._lock_file, [1, 1]
        with mock.patch.object(launch, "_lock_file", lambda fd: left.pop() and None if left else real(fd)), \
                mock.patch.object(launch.time, "sleep"):
            self.change("one")
            self.clock.wait(self.recovery.WAIT)
        with mock.patch.object(launch, "pid_alive", return_value=False):
            self.assertEqual(self.recovery.left("sl"), [])
        self.keeper.forget()

    def test_a_drive_without_locks(self):
        """No lock file is left that says "cut off": the process number tells, and the lock is tried again."""
        with mock.patch.object(launch, "_locked", return_value=None):
            self.change("one")
            self.clock.wait(self.recovery.WAIT)
        self.assertEqual([p.name for p in self.folder.iterdir()], [self.keeper.file.name])
        self.change("two")
        self.clock.wait(self.recovery.WAIT)
        self.assertIsNotNone(self.keeper.held)

    def test_a_copy_that_cannot_be_looked_at(self):
        """Once: it is offered all the same. For longer: that is said, and it stays."""
        copy = self.folder / "area-recovery-999999999-1.json"
        copy.write_text(json.dumps({"path": None, "layout": self.LAYOUT, "saved": None}))
        real = Path.stat
        for times in 1, 99:
            left, said = [times], []

            def stat(path, **how):
                if path == copy and left[0]:
                    left[0] -= 1
                    raise OSError(errno.EIO, "disk")
                return real(path, **how)
            with mock.patch.object(Path, "stat", stat), mock.patch.object(ownfiles.time, "sleep"):
                found = self.recovery.left("sl", said.append)
            self.assertEqual((len(found), len(said)), (1, 0) if times == 1 else (0, 1))
        self.assertIn("still there", said[0])
        with mock.patch.object(ownfiles, "names", side_effect=OSError(errno.EIO, "disk")):
            self.assertEqual(self.recovery.left("sl", said.append), [])
        self.assertEqual(len(said), 2)

    def test_a_copy_with_something_missing_is_passed_over(self):
        (self.folder / "area-recovery-999999999-1.json").write_text(json.dumps({"layout": self.LAYOUT}))
        self.assertEqual(self.recovery.left("sl"), [])


class Saving(Folder):
    def setUp(self):
        super().setUp()
        try:
            from dsloader import editor
        except ImportError as error:
            self.skipTest(str(error))
        self.path = self.folder / "mine.json"
        self.asked, self.answers = [], []
        ask = mock.patch.object(editor.messagebox, "askyesno", lambda title, text: self.answer(title))
        ask.start()
        self.addCleanup(ask.stop)
        self.put(1)
        self.editor = SimpleNamespace(layout={"area": 2}, saved={"area": 1}, path=self.path, tried={})
        self.editor.is_saved = lambda there: editor.Editor.is_saved(self.editor, there)
        self.write = lambda path=self.path, there=None: editor.Editor.write(self.editor, path, there)

    def answer(self, title):
        self.asked.append(title)
        return self.answers.pop(0)()

    def put(self, area):
        self.path.write_text(layoutfile.text({"area": area}))

    def area(self):
        return json.loads(self.path.read_text())["area"]

    def during(self, name, do):
        """DO as the first save goes through gff's NAME, after the last look before it."""
        real, left = getattr(gff, name), [1]

        def call(*args, **more):
            if left:
                left.pop()
                do()
            return real(*args, **more)
        return mock.patch.object(gff, name, call)

    def test_a_map_nobody_else_changed_is_saved_unasked(self):
        self.assertTrue(self.write())
        self.assertEqual((self.area(), self.asked), (2, []))

    def test_what_another_editor_saves_meanwhile_is_asked_about(self):
        self.answers = [lambda: False]
        with self.during("write_save", lambda: self.put(9)):
            self.assertFalse(self.write())
        self.assertEqual((self.area(), len(self.asked)), (9, 1))

    def test_yes_is_for_what_was_asked_about(self):
        self.put(9)
        self.answers = [lambda: self.put(10) or True, lambda: False]
        self.assertFalse(self.write())
        self.assertEqual((self.area(), len(self.asked)), (10, 2))
        self.answers = [lambda: True]
        self.assertTrue(self.write())
        self.assertEqual(self.area(), 2)

    def test_a_new_name_is_not_taken_from_another(self):
        self.path.unlink()
        self.editor.path = None
        self.answers = [lambda: False]
        with self.during("write_new", lambda: self.put(9)):
            self.assertFalse(self.write())
        self.assertEqual((self.area(), len(self.asked)), (9, 1))

    def test_one_failed_look_does_not_skip_the_question(self):
        self.put(9)
        self.answers = [lambda: False]
        with once(self.builtins, "open", str(self.path)):
            self.assertFalse(self.write())
        self.assertEqual((self.area(), len(self.asked)), (9, 1))

    @unittest.skipIf(os.name == "nt", "links need rights there")
    def test_a_linked_map_stays_a_link(self):
        real = self.folder / "synced.json"
        os.rename(self.path, real)
        self.path.symlink_to(real)
        self.assertTrue(self.write())
        self.assertTrue(self.path.is_symlink())
        self.assertEqual(json.loads(real.read_text())["area"], 2)

    def test_a_map_written_before_the_disk_said_no_is_this_editors_own(self):
        """The next Save said "changed outside the editor", and a No there went back on the player's own work."""
        with mock.patch.object(gff, "flush_folder", side_effect=OSError(errno.EIO, "disk")), self.assertRaises(OSError):
            self.write()
        self.editor.layout = {"area": 3}
        self.assertTrue(self.write())
        self.assertEqual((self.area(), self.asked), (3, []))

    def test_the_longest_name_a_file_can_have(self):
        for letter in "m", "\u00e9":
            name = letter * (250 // len(letter.encode())) + ".json"
            self.path = self.editor.path = self.folder / name
            self.put(1)
            self.assertTrue(self.write(self.path))
            self.assertEqual((self.area(), [p.name for p in self.folder.iterdir() if p.name != "mine.json"]), (2, [name]))
            self.path.unlink()

    def test_a_read_only_map_is_left(self):
        self.path.chmod(0o444)
        with self.assertRaisesRegex(ValueError, "read-only"):
            self.write()
        self.assertEqual(self.area(), 1)
        self.path.chmod(0o644)


if __name__ == "__main__":
    unittest.main()
