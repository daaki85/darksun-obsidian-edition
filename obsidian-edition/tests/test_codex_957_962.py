"""Codex's #957 and #962: a save slot that couldn't be checked was taken for an empty one.

#957: with a game folder that can't be listed (on Linux, write and search without read) "Put a save in a slot"
found no save in an occupied slot, so it asked nothing, kept no "Replaced" copy and wrote over it (both games).
#962: a save whose date couldn't be read counted as an empty slot, so F5 and the autosave asked the game to write
over it while a slot was free (both games). Now the first finds the save by its name, and the second never counts a
save as empty: with no free slot and a date unread, nothing is written."""

import contextlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import namedsaves  # noqa: E402
from dsloader import quicksave as q  # noqa: E402
import test_quicksave  # noqa: E402
from test_namedsaves import save  # noqa: E402
from test_restore_confirmation import ravager_save, viewer  # noqa: E402

_LISTDIR = os.listdir


def unlisted(folder):
    """os.listdir, refused for the game folder FOLDER (permission to write and search it, not to read it)."""
    def listdir(path="."):
        if os.path.abspath(path) == os.path.abspath(folder):
            raise PermissionError(13, "Permission denied", path)
        return _LISTDIR(path)
    return mock.patch.object(os, "listdir", listdir)


@unittest.skipIf(viewer is None, "needs tkinter")
class RestoreUnlistedTests(unittest.TestCase):
    def test_occupied_slot_asked_and_kept(self):
        for make in (save, ravager_save):
            for listable in (True, False):
                with self.subTest(game=make.__name__, listable=listable), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    game, backups = root / "game", root / "backups"
                    game.mkdir()
                    src, slot = root / "incoming.SAV", game / "SAVB03.SAV"
                    src.write_bytes(make("New"))
                    old = make("Keep")
                    slot.write_bytes(old)
                    w = mock.Mock()
                    w._saves_game_dir.return_value = w._wotr_saves_dir.return_value = str(game)
                    with (contextlib.nullcontext() if listable else unlisted(game)), \
                            mock.patch.multiple(namedsaves, NAMED=str(backups), NAMED_WOTR=str(backups)), \
                            mock.patch.object(viewer.filedialog, "askopenfilename", return_value=str(src)), \
                            mock.patch.object(viewer.simpledialog, "askstring", return_value="2-3"), \
                            mock.patch.object(viewer.messagebox, "showerror"), \
                            mock.patch.object(viewer.messagebox, "askyesno", return_value=False) as ask:
                        viewer.Viewer.restore_save(w)
                    self.assertEqual((ask.call_count, slot.read_bytes()), (1, old))

    def test_accepted_keeps_a_replaced_copy(self):
        for wotr, make in ((False, save), (True, ravager_save)):
            with self.subTest(wotr=wotr), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                game, backups = root / "game", root / "backups"
                game.mkdir()
                src = root / "incoming.SAV"
                src.write_bytes(make("New"))
                (game / "SAVB03.SAV").write_bytes(make("Keep"))
                with unlisted(game):
                    namedsaves.restore(str(src), str(game), 2, 3, str(backups), wotr)
                kept = list((backups / namedsaves.EARLIER).glob("*.SAV"))
                self.assertEqual(len(kept), 1)
                self.assertEqual(kept[0].read_bytes(), make("Keep"))


def stat_fails(path):
    """os.stat failing (an I/O error) for PATH alone, the folder listing it and its reads working."""
    real = os.stat

    def failing(p, *a, **k):
        if os.path.abspath(p) == os.path.abspath(path):
            raise OSError(5, "Input/output error", p)
        return real(p, *a, **k)
    return mock.patch.object(os, "stat", failing)


@unittest.skipIf(viewer is None, "needs tkinter")
class RestoreStatFailsTests(unittest.TestCase):
    def test_listed_slot_asked_and_kept(self):
        """Codex's review of #964: the slot listed, but its metadata unread: still a slot with a save in it."""
        for make in (save, ravager_save):
            for fails in (False, True):
                with self.subTest(game=make.__name__, fails=fails), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    game, backups = root / "game", root / "backups"
                    game.mkdir()
                    src, slot = root / "incoming.SAV", game / "SAVB03.SAV"
                    src.write_bytes(make("New"))
                    old = make("Keep")
                    slot.write_bytes(old)
                    w = mock.Mock()
                    w._saves_game_dir.return_value = w._wotr_saves_dir.return_value = str(game)
                    with (stat_fails(slot) if fails else contextlib.nullcontext()), \
                            mock.patch.multiple(namedsaves, NAMED=str(backups), NAMED_WOTR=str(backups)), \
                            mock.patch.object(viewer.filedialog, "askopenfilename", return_value=str(src)), \
                            mock.patch.object(viewer.simpledialog, "askstring", return_value="2-3"), \
                            mock.patch.object(viewer.messagebox, "showerror"), \
                            mock.patch.object(viewer.messagebox, "askyesno", return_value=False) as ask:
                        viewer.Viewer.restore_save(w)
                    self.assertEqual((ask.call_count, slot.read_bytes()), (1, old))

    def test_missing_is_still_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(namedsaves.existing_slot(tmp, "SAVB03.SAV"))
            with unlisted(tmp):
                self.assertIsNone(namedsaves.existing_slot(tmp, "SAVB03.SAV"))


class UnreadDateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def unread(self, name):
        """os.path.getmtime failing for NAME once (a passing error)."""
        real, failed = os.path.getmtime, []

        def getmtime(path):
            if os.path.basename(path) == name and not failed:
                failed.append(path)
                raise OSError(5, "Input/output error", path)
            return real(path)
        return mock.patch.object(os.path, "getmtime", getmtime)

    def test_next_slot(self):
        for wotr in (False, True):
            for slots, have in ((q.QUICK_SLOTS, 1), (q.AUTO_SLOTS, 6)):
                with self.subTest(wotr=wotr, slots=slots):
                    for f in os.listdir(self.dir):
                        os.remove(os.path.join(self.dir, f))
                    Path(self.dir, q.slot_file(have)).write_bytes(test_quicksave.SAVE)
                    with self.unread(q.slot_file(have)):
                        self.assertEqual(q.next_slot(self.dir, slots, wotr), have + 1)  # (the free one)
                    for n in slots:
                        Path(self.dir, q.slot_file(n)).write_bytes(test_quicksave.SAVE)
                    with self.unread(q.slot_file(slots[2])):
                        self.assertEqual(q.next_slot(self.dir, slots, wotr), q.UNKNOWN_AGE)  # (full, oldest unknown)
                    self.assertIn(q.next_slot(self.dir, slots, wotr), slots)  # (read again: a slot)

    def test_f5_and_autosave(self):
        """Through QuickSave.tick (test_quicksave's fixture): the free slot asked for; full with a date unread,
        nothing asked and a line saying why."""
        t = test_quicksave.PolicyTests("test_quick_save")
        t.setUp()
        self.addCleanup(t.tearDown)
        Path(t.dir, "SAVQ01.SAV").write_bytes(test_quicksave.SAVE)
        t.tick()
        t.press(0)
        with self.unread("SAVQ01.SAV"):
            t.tick()
        self.assertEqual(t.asked()[:2], (q.REQ_SAVE, "SAVQ02.SAV"))
        t.answer(q.DONE)
        t.tick()
        for n in q.QUICK_SLOTS:
            Path(t.dir, q.slot_file(n)).write_bytes(test_quicksave.SAVE)
        Path(t.dir, q.ORDER).unlink()  # (else the oldest is known without its date)
        t.answer(0)
        t.press(0)
        with self.unread("SAVQ03.SAV"):
            out = t.tick()
        self.assertEqual(out, [q.UNREAD_DATE.format("Quick save")])
        self.assertEqual(t.gd.hdr(q.TSR_SAVE_REQ), 0)

        u = test_quicksave.PolicyTests("test_autosave_in_a_new_area")
        u.setUp()
        self.addCleanup(u.tearDown)
        Path(u.dir, "SAVQ06.SAV").write_bytes(test_quicksave.SAVE)
        u.tick()
        u.tick(30)
        u.gd.area = 0x2A
        u.tick()
        with self.unread("SAVQ06.SAV"):
            u.tick(q.AREA_WAIT + 0.5)
        self.assertEqual(u.asked()[:2], (q.REQ_SAVE, "SAVQ07.SAV"))


if __name__ == "__main__":
    unittest.main()
