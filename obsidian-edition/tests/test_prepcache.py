"""prepcache: a start's copy kept when nothing it is made from has changed, built again when something has
(a game file, the switches, the mod's code, the copy itself), and Wake of the Ravager's and Shattered Lands'
starts using it (ravager.prepare, launch.prepare_patched_game)."""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import prepcache  # noqa: E402
from test_ravtransfer import _gff  # noqa: E402


class PrepCacheTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.game = os.path.join(self.tmp.name, "game")
        self.dos = os.path.join(self.tmp.name, "dos")
        os.makedirs(self.game)
        os.makedirs(self.dos)
        self.write(os.path.join(self.game, "RESOURCE.GFF"), b"game data")
        self.dest = os.path.join(self.dos, "RESOURC2.GFF")
        self.builds = 0

    @staticmethod
    def write(path, data):
        with open(path, "wb") as f:
            f.write(data)

    def build(self):
        self.builds += 1
        self.write(self.dest, b"copy %d" % self.builds)
        return ["fix", self.builds]

    def start(self, *extra):
        return prepcache.built(self.dest, prepcache.key((self.game, None), "RESOURC2.GFF", *extra), self.build)

    def test_kept_when_nothing_changed(self):
        self.assertEqual(self.start(frozenset({"a"})), ["fix", 1])
        self.assertEqual(self.start(frozenset({"a"})), ["fix", 1])  # (the recorded result)
        self.assertEqual(self.builds, 1)

    def test_built_again_for_a_changed_game_file(self):
        self.start()
        path = os.path.join(self.game, "RESOURCE.GFF")
        self.write(path, b"other game data")
        st = os.stat(path)
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))
        self.start()
        self.assertEqual(self.builds, 2)

    def test_built_again_for_other_switches(self):
        self.start(frozenset({"a"}))
        self.start(frozenset({"b"}))
        self.assertEqual(self.builds, 2)

    def test_built_again_for_other_code(self):
        self.start()
        with mock.patch.object(prepcache, "_CODE", "another release"):
            self.start()
        self.assertEqual(self.builds, 2)

    def test_built_again_for_a_removed_or_changed_copy(self):
        self.start()
        os.remove(self.dest)
        self.start()
        self.write(self.dest, b"changed by hand, a different size")
        self.start()
        self.assertEqual(self.builds, 3)

    def test_saves_and_roster_change_nothing(self):
        self.start()
        for name in ("CHARSAVE.GFF", "DARKSAVE.GFF", "SAVE01.SAV"):
            self.write(os.path.join(self.game, name), b"played")
        self.start()
        self.assertEqual(self.builds, 1)

    def test_missing_output_with_incomplete_stamp(self):
        for record in ({"key": "source"}, {"key": "source", "stamp": None}):
            with mock.patch.object(prepcache, "_read", return_value={os.path.basename(self.dest): record}):
                self.assertEqual(prepcache.kept(self.dest, "source"), (False, None))

    def test_unreadable_record_builds_again(self):
        self.start()
        self.write(os.path.join(self.dos, prepcache.CACHE_FILE), b"{not json")
        self.start()
        self.assertEqual(self.builds, 2)

    def test_failed_build_leaves_no_record(self):
        self.start()
        made_from = prepcache.key((self.game,), "other")

        def broken():
            raise OSError("disk full")
        with self.assertRaises(OSError):
            prepcache.built(self.dest, made_from, broken)
        self.assertEqual(prepcache.kept(self.dest, made_from), (False, None))
        self.start()  # (the first key's record went with it: built again)
        self.assertEqual(self.builds, 2)

    def test_code_digest_of_an_empty_folder_never_repeats(self):
        empty = os.path.join(self.tmp.name, "empty")
        os.makedirs(empty)
        self.assertNotEqual(prepcache.code_digest(empty), prepcache.code_digest(empty))


class RavagerPrepareUsesCacheTests(unittest.TestCase):
    def test_slow_copies_kept_from_the_last_start(self):
        from dsloader import launch, owncolors, ravager
        calls = []

        def writer(name):
            def write(game_dir, dest, *rest):
                calls.append(name)
                with open(dest, "wb") as f:
                    f.write(name.encode())
                return [name]
            return write
        with tempfile.TemporaryDirectory() as game, tempfile.TemporaryDirectory() as dos, \
                mock.patch.object(ravager, "write_patched"), \
                mock.patch.object(ravager, "write_regions", return_value=[]), \
                mock.patch.object(ravager, "write_pointer"), \
                mock.patch.object(ravager, "write_resources", writer("resources")), \
                mock.patch.object(ravager, "write_scripts", writer("scripts")), \
                mock.patch.object(ravager, "write_objects", writer("objects")):
            settings = dict(launch.SWITCH_DEFAULTS)
            for name in (owncolors.FILE, owncolors.SCREENS):  # (the objects' and the resources' writers' other files)
                owncolors.write(dos, [(0, 0, 0)] * 256, (), name)
            self.assertIsNone(ravager.prepare(game, dos, settings))
            self.assertIsNone(ravager.prepare(game, dos, settings))
            self.assertEqual(sorted(calls), ["objects", "resources", "scripts"])
            os.remove(os.path.join(dos, owncolors.FILE))  # (gone: both made again)
            self.assertIsNone(ravager.prepare(game, dos, settings))
            self.assertEqual(calls.count("objects"), 2)
            calls.remove("objects")
            owncolors.write(dos, [(0, 0, 0)] * 256, ())
            os.remove(os.path.join(dos, owncolors.SCREENS))
            self.assertIsNone(ravager.prepare(game, dos, settings))
            self.assertEqual(calls.count("resources"), 2)
            owncolors.write(dos, [(0, 0, 0)] * 256, (), owncolors.SCREENS)
            with open(os.path.join(dos, "RAVITEMS.GFF"), "wb") as f:  # (a party transfer: the objects' again)
                f.write(_gff({("TEXT", 1): b"Keepsake"}))
            self.assertIsNone(ravager.prepare(game, dos, settings))
            self.assertEqual(calls.count("objects"), 2)
            self.assertEqual(calls.count("scripts"), 1)
            # (one in small letters, where their case counts: the new items stayed out, and were money bags in the game)
            os.rename(os.path.join(dos, "RAVITEMS.GFF"), os.path.join(dos, "ravitems.gff"))
            self.assertIsNone(ravager.prepare(game, dos, settings))
            built = calls.count("objects")
            with open(os.path.join(dos, "ravitems.gff"), "wb") as f:
                f.write(_gff({("TEXT", 1): b"Keepsake", ("TEXT", 2): b"Another"}))
            self.assertIsNone(ravager.prepare(game, dos, settings))
            self.assertEqual(calls.count("objects"), built + 1)


if __name__ == "__main__":
    unittest.main()
