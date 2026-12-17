"""Codex's #1036: Put a save in a slot named its "Replaced - ..." backup with os.path.exists, false on an I/O
error, so a backup whose metadata couldn't be read was taken for a free name and written over (both games). Now
only a name known not to be there is free: any other error stops the restore with the slot and every backup
as they were, for the Loader's dialog to show."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import namedsaves  # noqa: E402
from test_namedsaves import save  # noqa: E402
from test_restore_confirmation import ravager_save  # noqa: E402

GAMES = ((False, save), (True, ravager_save))


def eio_once(target):
    """os.stat and os.lstat raising EIO for TARGET the first time it is looked at, as a failing disk; then as
    they are."""
    real_stat, real_lstat, failed = os.stat, os.lstat, []

    def fail(real):
        def look(path, *a, **k):
            if os.path.abspath(path) == os.path.abspath(target) and not failed:
                failed.append(path)
                raise OSError(5, "Input/output error", path)
            return real(path, *a, **k)
        return look
    return mock.patch.multiple(os, stat=fail(real_stat), lstat=fail(real_lstat)), failed


class ReplacedBackupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.game, self.backups = self.root / "game", self.root / "backups"
        self.game.mkdir()
        self.backups.mkdir()

    def place(self, make):
        src, slot = self.root / "incoming.SAV", self.game / namedsaves.slot_file(1, 1)
        src.write_bytes(make("Town"))
        slot.write_bytes(make("Camp") + b"slot")
        earlier = self.backups / namedsaves.replaced_name(1, 1, "Camp")
        earlier.write_bytes(make("Camp") + b"earlier")
        return src, slot, earlier

    def test_unreadable_backup_name_stops_the_restore(self):
        for wotr, make in GAMES:
            with self.subTest(wotr=wotr):
                self.setUp()
                src, slot, earlier = self.place(make)
                before = (slot.read_bytes(), earlier.read_bytes())
                patch, failed = eio_once(earlier)
                with patch, self.assertRaises(OSError):
                    namedsaves.restore(str(src), str(self.game), 1, 1, str(self.backups), wotr)
                self.assertTrue(failed)
                self.assertEqual((slot.read_bytes(), earlier.read_bytes()), before)
                self.assertEqual(sorted(p.name for p in self.backups.iterdir()), [earlier.name])

    def test_taken_name_gets_a_number(self):
        for wotr, make in GAMES:
            with self.subTest(wotr=wotr):
                self.setUp()
                src, slot, earlier = self.place(make)
                old_slot, old_earlier = slot.read_bytes(), earlier.read_bytes()
                namedsaves.restore(str(src), str(self.game), 1, 1, str(self.backups), wotr)
                numbered = self.backups / (earlier.name[:-len(".SAV")] + " (2).SAV")
                self.assertEqual(earlier.read_bytes(), old_earlier)
                self.assertEqual(numbered.read_bytes(), old_slot)

    def test_link_going_nowhere_is_taken(self):
        for wotr, make in GAMES:
            with self.subTest(wotr=wotr):
                self.setUp()
                src, slot, earlier = self.place(make)
                earlier.unlink()
                try:
                    earlier.symlink_to(self.root / "gone.SAV")
                except (OSError, NotImplementedError):
                    self.skipTest("no symbolic links here")
                namedsaves.restore(str(src), str(self.game), 1, 1, str(self.backups), wotr)
                self.assertTrue(earlier.is_symlink())
                self.assertTrue((self.backups / (earlier.name[:-len(".SAV")] + " (2).SAV")).exists())


if __name__ == "__main__":
    unittest.main()
