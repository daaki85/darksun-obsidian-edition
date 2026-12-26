"""What another program saves in the very moment the Loader puts a file in its place is never written over unasked
(gff.write_save), and the maps' numbers are never taken for none by a look that failed (areanumbers.py).
Run from the obsidian-edition folder with "python -m unittest tests.test_swap"."""
import builtins
import contextlib
import ctypes
import errno
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import areaitems, areanumbers, areas, gff, launch  # noqa: E402

OLD, OURS, THEIRS, NEWER = b"old", b"ours", b"theirs", b"newer"


class Swap(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder, self.slot = Path(folder.name), Path(folder.name, "SAVE01.SAV")
        self.slot.write_bytes(OLD)
        self.real = gff._swap
        waits = mock.patch.object(gff.time, "sleep")
        waits.start()
        self.addCleanup(waits.stop)

    def program(self, data, when=None):
        """Another program that saves as most do: a file of its own, renamed over the slot."""
        its = self.folder / "its.own"
        its.write_bytes(data)
        if when is not None:
            os.utime(its, ns=(when, when))
        os.replace(its, self.slot)

    def write(self, *before, when=None):
        """write_save over OLD, with a call of BEFORE just ahead of each swap (None: only the swap)."""
        calls = iter(before)

        def swap(tmp, dest):
            act = next(calls, None)
            return (act and act(tmp)) or self.real(tmp, dest)
        with mock.patch.object(gff, "_swap", swap):
            gff.write_save(str(self.slot), OURS, OLD, when=when)

    def files(self):
        return {path.name: path.read_bytes() for path in self.folder.iterdir()}

    def test_nobody_else(self):
        when = 1_600_000_000_000_000_000
        self.write(when=when)
        self.assertEqual(self.files(), {"SAVE01.SAV": OURS})
        self.assertEqual(self.slot.stat().st_mtime_ns, when)

    def test_a_save_after_the_last_look(self):
        with self.assertRaisesRegex(gff.Changed, "another program$"):
            self.write(lambda _: self.program(THEIRS))
        self.assertEqual(self.files(), {"SAVE01.SAV": THEIRS})

    def test_another_one_before_theirs_is_back(self):
        with self.assertRaises(gff.Changed):
            self.write(lambda _: self.program(THEIRS), lambda _: self.program(NEWER))
        self.assertEqual(self.files(), {"SAVE01.SAV": NEWER})

    def test_a_slot_deleted_after_the_last_look(self):
        with self.assertRaises(gff.Changed):
            self.write(lambda _: self.slot.unlink())
        self.assertEqual(self.files(), {})

    def test_ours_deleted_before_theirs_is_back(self):
        with self.assertRaises(gff.Changed):
            self.write(lambda _: self.program(THEIRS), lambda _: self.slot.unlink())
        self.assertEqual(self.files(), {"SAVE01.SAV": THEIRS})

    def test_theirs_that_cannot_go_back_stays_beside(self):
        """Also with a file system that names nothing anew, and theirs of the size and the time of ours."""
        def refuse(_):
            raise PermissionError(errno.EACCES, "held")
        when = 1_600_000_000_000_000_000
        for name in (True, False):
            with self.subTest(named=name):
                self.slot.write_bytes(OLD)
                new = contextlib.nullcontext() if name else mock.patch.object(gff, "put_new", side_effect=OSError(errno.EIO, "no"))
                with new, self.assertRaisesRegex(gff.Changed, "what it saved is in") as said:
                    self.write(lambda _: self.program(b"them", when), *[refuse] * gff.REPLACE_TRIES, when=when)
                self.assertEqual(self.files(), {"SAVE01.SAV": OURS, os.path.basename(said.exception.kept): b"them"})
                self.assertIn(said.exception.kept, str(said.exception))
                os.remove(said.exception.kept)

    def test_what_came_out_cannot_be_read(self):
        real = gff._there
        with mock.patch.object(gff, "_there", lambda path: real(path) if path == str(self.slot) else _io_error()), \
                self.assertRaises(gff.Changed):
            self.write()
        self.assertIn(OLD, self.files().values())

    def test_a_drive_without_the_step(self):
        with mock.patch.object(gff, "_swap", return_value=None):
            gff.write_save(str(self.slot), OURS, OLD)
        self.assertEqual(self.files(), {"SAVE01.SAV": OURS})

    def test_a_save_in_the_file_a_new_name_is_claimed_with(self):
        """A drive with no renaming that writes over nothing and no hard links."""
        self.slot.unlink()
        claimed = gff._claimed

        @contextlib.contextmanager
        def and_saved(path):
            with claimed(path):
                self.slot.write_bytes(THEIRS)
                yield
        with mock.patch.object(gff, "_rename_new", return_value=False), mock.patch.object(gff, "_claimed", and_saved), \
                mock.patch.object(gff.os, "link", side_effect=OSError(errno.EPERM, "none")), self.assertRaises(FileExistsError):
            gff.write_new(str(self.slot), OURS)
        self.assertEqual(self.files(), {"SAVE01.SAV": THEIRS})

    @unittest.skipUnless(os.name == "nt", "ReplaceFileW")
    def test_what_replacefile_answers(self):
        answers = []

        class Replace:
            def __call__(_, dest, tmp, out, *rest):  # noqa: N805
                answer, act = answers.pop(0)
                if act:
                    act(dest, tmp, out)
                ctypes.set_last_error(answer)
                return 0
        kernel = mock.Mock(ReplaceFileW=Replace())
        away = lambda dest, tmp, out: os.rename(dest, out)

        def away_and_saved(dest, tmp, out):
            os.rename(dest, out)
            self.program(THEIRS)
        with mock.patch.object(ctypes, "WinDLL", return_value=kernel):
            answers[:] = [(32, None)] * gff.REPLACE_TRIES  # (held to the end)
            with self.assertRaises(PermissionError):
                gff.write_save(str(self.slot), OURS, OLD)
            self.assertEqual(self.files(), {"SAVE01.SAV": OLD})
            answers[:] = [(gff.HALF_DONE, away)] * gff.REPLACE_TRIES
            with self.assertRaises(PermissionError):
                gff.write_save(str(self.slot), OURS, OLD)
            self.assertEqual(self.files(), {"SAVE01.SAV": OLD})
            answers[:] = [(gff.HALF_DONE, away_and_saved)]
            with self.assertRaises(gff.Changed) as said:
                gff.write_save(str(self.slot), OURS, OLD)
            self.assertEqual(self.files(), {"SAVE01.SAV": THEIRS, os.path.basename(said.exception.kept): OLD})
            os.remove(said.exception.kept)
            answers[:] = [(50, None)]  # (not on this drive)
            gff.write_save(str(self.slot), OURS, THEIRS)
        self.assertEqual(self.files(), {"SAVE01.SAV": OURS})

    @unittest.skipUnless(os.name == "nt", "Windows refuses to replace a file that is open")
    def test_a_slot_held_open(self):
        with open(self.slot, "rb"), self.assertRaises(PermissionError):
            gff.write_save(str(self.slot), OURS, OLD)
        self.assertEqual(self.files(), {"SAVE01.SAV": OLD})


def _io_error():
    raise OSError(errno.EIO, "Input/output error")


@contextlib.contextmanager
def refused(path, times):
    """PATH can't be opened to read, TIMES times."""
    left, real = [times], io.open

    def opened(file, mode="r", *args, **kw):
        if isinstance(file, (str, os.PathLike)) and os.fspath(file) == str(path) and "r" in mode and left[0]:
            left[0] -= 1
            raise OSError(errno.EIO, "Input/output error", str(path))
        return real(file, mode, *args, **kw)
    with mock.patch.object(io, "open", opened), mock.patch.object(builtins, "open", opened):
        yield


class Numbers(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dos, layouts = Path(folder.name, "dos"), Path(folder.name, "areas")
        self.dos.mkdir()
        layouts.mkdir()
        for patch in (mock.patch.object(areas, "LAYOUTS", layouts), mock.patch("time.sleep")):
            patch.start()
            self.addCleanup(patch.stop)
        self.own, self.shipped = areanumbers.own_file(self.dos, "sl"), areanumbers.shipped_file("sl")
        self.own.write_text('{"97": {"item": {"mine": 41}}}')
        self.shipped.write_text('{"60": {"file": "town.json", "item": {"ours": 3}, "word": {"Met": 500}}}')

    def test_one_failed_look(self):
        for path in (self.own, self.shipped):
            with self.subTest(path.name), refused(path, 1):
                book = areanumbers.load(self.dos, "sl")
                self.assertEqual([book.maps[area]["item"] for area in ("60", "97")], [{"ours": 3}, {"mine": 41}])
        with refused(self.shipped, 1):
            self.assertEqual(areanumbers.shipped_layouts("sl"), {"town.json"})
        with refused(self.shipped, 1):
            self.assertEqual(areanumbers.shipped_words("sl"), {500: ("town.json", "Met")})

    def test_a_file_that_stays_unreadable_gives_no_map_new_numbers(self):
        for path in (self.own, self.shipped):
            whole = path.read_bytes()
            with self.subTest(path.name), refused(path, 99), self.assertRaises(OSError):
                areanumbers.load(self.dos, "sl")
            for damage in (whole[:-9], b"[]", b"", b'{"60": 3}'):
                path.write_bytes(damage)
                with self.subTest(path.name, damage=damage), self.assertRaisesRegex(ValueError, "damaged"):
                    areanumbers.load(self.dos, "sl")
                self.assertEqual(path.read_bytes(), damage)
            path.write_bytes(whole)
        for look in (areanumbers.shipped_layouts, areanumbers.shipped_words):
            with refused(self.shipped, 99), self.assertRaises(OSError):
                look("sl")

    def test_a_start_says_so(self):
        game = self.dos.parent / "game"
        game.mkdir()
        with refused(self.shipped, 99), self.assertRaisesRegex(launch.LaunchError, "Start again"):
            areanumbers.fetch(str(game), self.dos, "sl")
        areanumbers.beside(str(game), "sl").write_text('{"98": {"item": {"other": 42}}}')
        with refused(self.own, 99), self.assertRaisesRegex(launch.LaunchError, "from a backup"):
            areanumbers.fetch(str(game), self.dos, "sl")
        self.assertIn('"mine"', self.own.read_text())

    def test_no_file_is_no_numbers(self):
        self.own.unlink()
        self.shipped.unlink()
        self.assertEqual(areanumbers.load(self.dos, "sl").maps, {})

    def test_the_items_book(self):
        book = self.dos / "sl-area-items.json"
        book.write_text('{"reserved": {"97/mine": 41}}')
        with refused(book, 1):
            self.assertEqual(areaitems.read(self.dos, "sl"), {"reserved": {"97/mine": 41}})
        with refused(book, 99), self.assertRaises(OSError):
            areaitems.read(self.dos, "sl")


if __name__ == "__main__":
    unittest.main()
