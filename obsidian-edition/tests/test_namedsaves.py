"""The saves kept under their names in the game (namedsaves.py)."""

import importlib.util
import os
import re
import sys
import tempfile
import time
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import folderlock, game, gff, namedsaves, ownsaves, quicksave, ravager
from dsloader.savefile import CREATURE_CHUNK, SHEET_CHUNK
from test_core import build_gff


def save(name: str) -> bytes:
    """A save as the game writes one: its name in STXT 1 (the rest of the 45 bytes old text)."""
    text = name.encode("cp437") + b"\0ded game\0s"
    creatures = bytearray(game.CREATURE_SIZE * game.PARTY_SIZE)
    creatures[game.CREATURE_NAME:game.CREATURE_NAME + 4] = b"Dag\0"
    return build_gff({CREATURE_CHUNK: bytes(creatures), SHEET_CHUNK: bytes(game.SHEET_SIZE),
                      ("STXT", 1): text.ljust(45, b"\0")})


def earlier(named) -> dict:
    """{name of a save in the copies' EARLIER folder, its date left out: its bytes}."""
    folder = os.path.join(named, namedsaves.EARLIER)
    out = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
        with open(os.path.join(folder, name), "rb") as f:
            out[re.sub(r" - \d{4}-\d\d-\d\d \d\d\.\d\d", "", name)] = f.read()
    return out


class NamedSavesTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.game = os.path.join(self.tmp.name, "game")
        self.named = os.path.join(self.tmp.name, "Named saves")
        os.makedirs(self.game)
        settled = unittest.mock.patch.object(ownsaves, "SETTLED", 0)
        settled.start()
        self.addCleanup(settled.stop)

    def copies(self):
        """The saves in the copies' folder (those in EARLIER are beside them)."""
        return [name for name in os.listdir(self.named) if name != namedsaves.EARLIER]

    def earlier(self):
        return earlier(self.named)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, folder: str, file: str, data: bytes, stamp: float) -> None:
        path = os.path.join(folder, file)
        with open(path, "wb") as f:
            f.write(data)
        os.utime(path, (stamp, stamp))

    @unittest.skipUnless(importlib.util.find_spec("tkinter"), "needs tkinter (the Loader's window)")
    def test_restore_dialog_defaults_to_the_named_copys_page_in_both_games(self):
        from unittest.mock import Mock, patch
        from dsloader import ravager, viewer

        rav_save = build_gff({("SAVE", 5): bytes(4 * ravager.CREATURE_SIZE),
                              ravager.SHEETS_CHUNK: bytes(ravager.SHEETS_COUNT * ravager.SHEET_SIZE),
                              namedsaves.NAME_CHUNK: b"Tyr\0"})
        for label, data in (("Tyr", rav_save), ("Pens", save("Pens"))):
            with self.subTest(label=label):
                folder = os.path.join(self.tmp.name, label)
                os.mkdir(folder)
                source = os.path.join(self.tmp.name, namedsaves.copy_name(3, 4, label))
                with open(source, "wb") as f:
                    f.write(data)
                window = Mock()
                window._wotr_saves_dir.return_value = window._saves_game_dir.return_value = folder
                with patch.object(namedsaves, "NAMED", self.named), \
                        patch.object(viewer.filedialog, "askopenfilename", return_value=source), \
                        patch.object(viewer.simpledialog, "askstring",
                                     side_effect=lambda *a, initialvalue, **kw: initialvalue):
                    viewer.Viewer.restore_save(window)
                self.assertTrue(os.path.isfile(os.path.join(folder, "SAVC04.SAV")), os.listdir(folder))
                self.assertFalse(os.path.exists(os.path.join(folder, "SAVE04.SAV")))

    def test_name(self):
        self.assertEqual(namedsaves.save_name(save("Before Scar's battle")), "Before Scar's battle")
        self.assertIsNone(namedsaves.save_name(b"not a save"))

    def test_the_quick_page_is_not_copied(self):
        """SAVQnn.SAV, the quick saves and autosaves (quicksave.py), are written over in turn: no
        copy of them is kept, and none can be put back there."""
        self.put(self.game, "SAVQ03.SAV", save("Quick - 3 Dominary, 14:20"), 1000)
        self.put(self.game, "SAVE02.SAV", save("Before Dinos"), 1000)
        self.assertEqual(namedsaves.sync(self.game, self.named), ["Page 1 slot 02 - Before Dinos.SAV"])
        self.assertEqual(self.copies(), ["Page 1 slot 02 - Before Dinos.SAV"])
        with self.assertRaises(ValueError):
            namedsaves.restore(os.path.join(self.game, "SAVE02.SAV"), self.game, 5, 1, self.named)

    def test_slot_files(self):
        self.assertEqual(namedsaves.slot_file(1, 10), "SAVE10.SAV")
        self.assertEqual(namedsaves.slot_file(2, 1), "SAVB01.SAV")
        self.assertEqual(namedsaves.slot_file(4, 5), "SAVD05.SAV")

    def test_copy_name(self):
        self.assertEqual(namedsaves.copy_name(2, 5, 'Is it "done"? a/b'), 'Page 2 slot 05 - Is it _done__ a_b.SAV')
        self.assertEqual(namedsaves.copy_name(1, 1, ""), "Page 1 slot 01 - no name.SAV")

    def test_sync(self):
        self.put(self.game, "SAVE01.SAV", save("Pens"), 1000)
        self.put(self.game, "SAVD02.SAV", save("Before Dinos"), 1000)
        made = namedsaves.sync(self.game, self.named)
        self.assertEqual(sorted(made), ["Page 1 slot 01 - Pens.SAV", "Page 4 slot 02 - Before Dinos.SAV"])
        with open(os.path.join(self.named, "Page 4 slot 02 - Before Dinos.SAV"), "rb") as f:
            self.assertEqual(f.read(), save("Before Dinos"))
        self.assertEqual(namedsaves.sync(self.game, self.named), [])  # (nothing new)

    def test_sync_with_the_sequel_attached(self):
        """Shattered Lands' saves copied the same while the Loader has Wake of the Ravager's layout (its sizes
        and offsets in game.py's names): checked by Shattered Lands' own (Codex's #757)."""
        from dsloader import ravlog
        data = save("Pens")  # (made in Shattered Lands' layout)
        self.put(self.game, "SAVE01.SAV", data, 1000)
        ravlog.apply_layout()
        try:
            self.assertEqual(namedsaves.save_name(data), "Pens")
            made = namedsaves.sync(self.game, self.named)
        finally:
            ravlog.restore_layout()
        self.assertEqual(made, ["Page 1 slot 01 - Pens.SAV"])
        with open(os.path.join(self.named, "Page 1 slot 01 - Pens.SAV"), "rb") as f:
            self.assertEqual(f.read(), data)

    def test_slot_saved_over(self):
        """A slot saved over: its copy under the old name goes to the earlier ones, the new one comes."""
        self.put(self.game, "SAVE01.SAV", save("Pens"), 1000)
        namedsaves.sync(self.game, self.named)
        self.put(self.game, "SAVE01.SAV", save("Arena"), 2000)
        self.assertEqual(namedsaves.sync(self.game, self.named), ["Page 1 slot 01 - Arena.SAV"])
        self.assertEqual(self.copies(), ["Page 1 slot 01 - Arena.SAV"])
        self.assertEqual(self.earlier(), {"Page 1 slot 01 - Pens.SAV": save("Pens")})
        dated, = os.listdir(os.path.join(self.named, namedsaves.EARLIER))
        self.assertEqual(dated, f"Page 1 slot 01 - Pens - {time.strftime('%Y-%m-%d %H.%M', time.localtime(1000))}.SAV")
        self.assertTrue(namedsaves.COPY.match(dated))  # (Put a save in a slot offers its page and slot)

    def test_older_backup_put_back(self):
        """An older save put back in a slot with its old time kept (a restored backup): its copy
        takes the newer one's place, though older (the slot's copy follows the slot), and that one, the
        last of the newer save perhaps, is kept."""
        self.put(self.game, "SAVE01.SAV", save("Newer"), 2000)
        namedsaves.sync(self.game, self.named)
        self.put(self.game, "SAVE01.SAV", save("Restored older"), 1000)
        self.assertEqual(namedsaves.sync(self.game, self.named), ["Page 1 slot 01 - Restored older.SAV"])
        self.assertEqual(self.copies(), ["Page 1 slot 01 - Restored older.SAV"])
        self.assertEqual(self.earlier(), {"Page 1 slot 01 - Newer.SAV": save("Newer")})

    def test_same_name_other_bytes(self):
        """The same name saved again with another time: copied anew; the same bytes again: not."""
        self.put(self.game, "SAVE01.SAV", save("Pens"), 2000)
        namedsaves.sync(self.game, self.named)
        self.put(self.game, "SAVE01.SAV", save("Pens") + b"x", 1000)
        self.assertEqual(namedsaves.sync(self.game, self.named), ["Page 1 slot 01 - Pens.SAV"])
        self.put(self.game, "SAVE01.SAV", save("Pens") + b"x", 3000)  # (touched: same bytes)
        self.assertEqual(namedsaves.sync(self.game, self.named), [])

    def test_same_size_and_time_other_bytes(self):
        self.put(self.game, "SAVE01.SAV", save("Pens"), 1000)
        namedsaves.sync(self.game, self.named)
        self.put(self.game, "SAVE01.SAV", save("Camp"), 1000)
        self.assertEqual(namedsaves.sync(self.game, self.named), ["Page 1 slot 01 - Camp.SAV"])
        self.assertEqual(self.copies(), ["Page 1 slot 01 - Camp.SAV"])
        self.assertEqual(self.earlier(), {"Page 1 slot 01 - Pens.SAV": save("Pens")})

    def test_copy_removed_during_sync(self):
        from unittest.mock import patch

        self.put(self.game, "SAVE01.SAV", save("Pens"), 1000)
        name, = namedsaves.sync(self.game, self.named)
        copies = namedsaves._copies(self.named)
        os.remove(os.path.join(self.named, name))
        with patch.object(namedsaves, "_copies", return_value=copies):
            self.assertEqual(namedsaves.sync(self.game, self.named), [name])

    def test_restore_rejects_incomplete_save_before_replacing_slot(self):
        copy = os.path.join(self.tmp.name, "partial.SAV")
        self.put(self.tmp.name, "partial.SAV", build_gff({("STXT", 1): b"Incomplete\0"}), 1000)
        self.put(self.game, "SAVE01.SAV", save("Pens"), 2000)
        with self.assertRaises(ValueError):
            namedsaves.restore(copy, self.game, 1, 1, self.named)
        self.assertEqual(namedsaves.slot_name(self.game, 1, 1), "Pens")
        self.assertFalse(os.path.exists(self.named))

    def test_restore_rejects_a_wake_save_with_an_incomplete_party(self):
        """Issue 1903: a cut-off party is refused before the slot is touched; whole, with either size of sheet, it goes in."""
        def sample(creatures=4, size=ravager.SHEET_SIZE, sheet=0, spare=0):
            table = bytearray(creatures * ravager.CREATURE_SIZE + spare)
            table[ravager.creature_field(0x28)] = ord("D")  # (the leader's name, and the number of their sheet)
            table[ravager.creature_field(0x04)] = sheet
            return build_gff({CREATURE_CHUNK: bytes(table), ravager.SHEETS_CHUNK: bytes(ravager.SHEETS_COUNT * size),
                              ("STXT", 1): b"Test\0"})
        slot, copy = os.path.join(self.game, "SAVE01.SAV"), os.path.join(self.tmp.name, "short.SAV")
        whole = sample()
        self.put(self.game, "SAVE01.SAV", whole, 1000)
        for bad in (sample(creatures=1), sample(sheet=17), sample(spare=5)):
            self.put(self.tmp.name, "short.SAV", bad, 2000)
            self.assertFalse(namedsaves.is_wotr_save(copy))
            with self.assertRaises(ValueError):
                namedsaves.restore(copy, self.game, 1, 1, self.named, wotr=True)
            with open(slot, "rb") as f:
                self.assertEqual(f.read(), whole)
            self.assertFalse(os.path.exists(self.named))
        for size in ravager.BACKUP:
            self.put(self.tmp.name, "short.SAV", sample(creatures=5, size=size, sheet=16), 3000)
            self.assertEqual(namedsaves.restore(copy, self.game, 1, 1, self.named, wotr=True), "Test")

    def test_cloud_saves_first(self):
        """GOG's cloud_saves (mounted over the folder) before the game folder's own."""
        cloud = os.path.join(self.game, "cloud_saves")
        os.makedirs(cloud)
        self.put(self.game, "SAVE01.SAV", save("Old"), 1000)
        self.put(cloud, "SAVE01.SAV", save("New"), 1000)
        self.put(self.game, "SAVE02.SAV", save("Only here"), 1000)
        self.assertEqual(sorted(namedsaves.sync(self.game, self.named)),
                         ["Page 1 slot 01 - New.SAV", "Page 1 slot 02 - Only here.SAV"])

    def test_sequel_uses_root_for_restore_backups_and_quick_slots(self):
        def sequel(name):
            return build_gff({("SAVE", 5): bytes(4 * ravager.CREATURE_SIZE),
                              ravager.SHEETS_CHUNK: bytes(ravager.SHEETS_COUNT * ravager.SHEET_SIZE),
                              ("STXT", 1): name.encode() + b"\0"})

        cloud = os.path.join(self.game, "cloud_saves")
        os.mkdir(cloud)
        self.put(self.game, "savb02.sav", sequel("Root"), 1000)
        self.put(cloud, "SAVB02.SAV", sequel("Cloud"), 2000)
        self.put(self.tmp.name, "copy.sav", sequel("Restored"), 3000)
        copy = os.path.join(self.tmp.name, "copy.sav")
        namedsaves.restore(copy, self.game, 2, 2, self.named, wotr=True)
        self.assertEqual(namedsaves.slot_name(self.game, 2, 2, wotr=True), "Restored")
        self.assertEqual(os.listdir(cloud), ["SAVB02.SAV"])
        self.assertEqual(namedsaves.slot_name(cloud, 2, 2, wotr=True), "Cloud")
        self.assertEqual(self.earlier(), {"Page 2 slot 02 - Root.SAV": sequel("Root")})
        self.assertEqual(sorted(os.listdir(self.game)), ["cloud_saves", folderlock.NAME, "savb02.sav"])
        namedsaves.restore(copy, self.game, 4, 9, self.named, wotr=True)
        self.assertTrue(os.path.isfile(os.path.join(self.game, "SAVD09.SAV")))
        self.put(self.game, "savq01.sav", sequel("Quick"), 1000)
        self.put(cloud, "SAVQ02.SAV", sequel("Shadow"), 2000)
        self.assertEqual(quicksave.newest_slot(self.game, wotr=True), 1)
        self.assertEqual(quicksave.newest_slot(self.game), 2)

    def test_restore_shattered_lands_overlay_backs_up_root_fallback(self):
        cloud = os.path.join(self.game, "cloud_saves")
        os.mkdir(cloud)
        self.put(self.game, "sAvB02.SaV", save("Root"), 1000)
        self.put(self.tmp.name, "copy.sav", save("New"), 2000)
        namedsaves.restore(os.path.join(self.tmp.name, "copy.sav"), self.game, 2, 2, self.named)
        self.assertEqual(self.earlier(), {"Page 2 slot 02 - Root.SAV": save("Root")})
        self.assertEqual(sorted(os.listdir(cloud)), ["SAVB02.SAV", folderlock.NAME])
        self.assertEqual(namedsaves.slot_name(self.game, 2, 2), "New")

    def test_shattered_lands_on_recompiled_uses_root(self):
        """Dark Sun Recompiled's C: is the game folder alone (no cloud_saves overlay): with OVERLAY off a
        restore, a slot's name and the quick slots are the game folder's (Codex's review of #529)."""
        cloud = os.path.join(self.game, "cloud_saves")
        os.mkdir(cloud)
        self.put(self.game, "SAVE01.SAV", save("Root"), 1000)
        self.put(cloud, "SAVE01.SAV", save("Cloud"), 2000)
        self.put(self.tmp.name, "copy.sav", save("New"), 3000)
        namedsaves.restore(os.path.join(self.tmp.name, "copy.sav"), self.game, 1, 1, self.named, overlay=False)
        self.assertEqual(namedsaves.slot_name(self.game, 1, 1, overlay=False), "New")
        self.assertEqual(namedsaves.slot_name(self.game, 1, 1), "Cloud")  # (DOSBox's view: the overlay's)
        self.assertEqual(self.earlier(), {"Page 1 slot 01 - Root.SAV": save("Root")})
        self.put(cloud, "SAVQ01.SAV", save("Overlay only"), 4000)
        self.put(self.game, "SAVQ02.SAV", save("Root quick"), 1000)
        self.assertEqual(quicksave.newest_slot(self.game, overlay=False), 2)
        self.assertEqual(quicksave.newest_slot(self.game), 1)

    def test_overlay_by_engine(self):
        from unittest.mock import patch
        from dsloader import launch
        with patch.object(launch, "recompiled_now", return_value="/x/dsun"):
            self.assertFalse(launch.overlay_mounted({}))
        with patch.object(launch, "recompiled_now", return_value=None):
            self.assertTrue(launch.overlay_mounted({}))

    def test_saves_overlay_follows_the_running_game(self):
        """While a game a Loader started runs, its saves are where its engine keeps them, whatever engine
        the Options tab has chosen for the next start since (#530): Dark Sun Recompiled the game folder,
        DOSBox and DOSBox-X cloud_saves; with none running, the choice's."""
        from unittest.mock import patch
        from dsloader import launch
        for program, running, chosen_recompiled, overlay in (
                ("dsun.exe", True, False, False), ("dosbox.exe", True, True, True), ("dosbox-x", True, True, True),
                ("snap\nmemory /m", True, True, True), ("dsun.exe", False, False, True), ("dosbox.exe", False, True, False), ("", True, True, False)):
            with self.subTest(program=program, running=running, chosen_recompiled=chosen_recompiled), \
                    patch.object(launch, "_lock_words", return_value="1 x\n" + (f"game 1234 {program}\n" if program else "")), \
                    patch.object(launch, "game_alive", return_value=running), \
                    patch.object(launch, "recompiled_now", return_value="/x/dsun" if chosen_recompiled else None):
                self.assertEqual(launch.saves_overlay({}), overlay)

    def test_restore(self):
        copy = os.path.join(self.tmp.name, "Page 2 slot 05 - Trustee.SAV")
        self.put(self.tmp.name, os.path.basename(copy), save("Trustee"), 1000)
        self.assertIsNone(namedsaves.slot_name(self.game, 3, 7))
        self.assertEqual(namedsaves.restore(copy, self.game, 3, 7), "Trustee")
        self.assertEqual(namedsaves.slot_name(self.game, 3, 7), "Trustee")
        # (a slot's save replaced: kept first, under its own name; the same one again: once; another: numbered)
        self.put(self.game, "SAVE04.SAV", save("Old one"), 900)
        self.assertEqual(namedsaves.restore(copy, self.game, 1, 4, self.named), "Trustee")
        self.assertEqual(namedsaves.slot_name(self.game, 1, 4), "Trustee")
        kept = {"Page 1 slot 04 - Old one.SAV": save("Old one")}
        self.assertEqual(self.earlier(), kept)
        self.put(self.game, "SAVE04.SAV", save("Old one"), 900)
        namedsaves.restore(copy, self.game, 1, 4, self.named)
        self.assertEqual(self.earlier(), kept)
        self.put(self.game, "SAVE04.SAV", save("Old one") + b"x", 900)
        namedsaves.restore(copy, self.game, 1, 4, self.named)
        kept["Page 1 slot 04 - Old one (2).SAV"] = save("Old one") + b"x"
        self.assertEqual(self.earlier(), kept)
        namedsaves.sync(self.game, self.named)  # (sync leaves the kept ones alone)
        self.assertEqual(self.earlier(), kept)
        self.assertFalse([f for f in os.listdir(self.game) if f.endswith(".tmp")])
        bad = os.path.join(self.tmp.name, "x.SAV")
        self.put(self.tmp.name, "x.SAV", b"nothing", 1000)
        with self.assertRaises(ValueError):
            namedsaves.restore(bad, self.game, 1, 1)

    def test_an_interrupted_replaced_backup(self):
        """The slot's save kept whole or not at all: a disk that fills while it is written leaves the
        slot as it was and no backup to choose by mistake; the retry keeps a whole one under the
        usual name, its bytes the replaced save's (Codex's follow-up audit, 9)."""
        from unittest import mock
        copy = os.path.join(self.tmp.name, "Second.SAV")
        self.put(self.tmp.name, "Second.SAV", save("Second"), 1000)
        self.put(self.game, "SAVE01.SAV", save("First"), 900)
        first = open(os.path.join(self.game, "SAVE01.SAV"), "rb").read()
        with mock.patch("os.fsync", side_effect=OSError(28, "No space left on device")):
            with self.assertRaises(OSError):
                namedsaves.restore(copy, self.game, 1, 1, self.named)
        self.assertEqual(namedsaves.slot_name(self.game, 1, 1), "First")
        self.assertEqual(self.earlier(), {})
        self.assertEqual(namedsaves.restore(copy, self.game, 1, 1, self.named), "Second")
        self.assertEqual(self.earlier(), {"Page 1 slot 01 - First.SAV": first})
        folder = os.path.join(self.named, namedsaves.EARLIER)
        self.assertEqual([int(os.path.getmtime(os.path.join(folder, name))) for name in os.listdir(folder)], [900])

    def test_failed_replace_leaves_no_tmp(self):
        """A replace Windows refuses (an antivirus holding the slot) is tried again; one that never
        goes leaves no .tmp, in the game's save folder or the named saves' folder."""
        from unittest import mock
        copy = os.path.join(self.tmp.name, "x.SAV")
        self.put(self.tmp.name, "x.SAV", save("Trustee"), 1000)
        real, calls = gff._swap, []

        def held_once(src, dst):
            calls.append(dst)
            if len(calls) == 1:
                raise PermissionError(13, "held by a scan")
            return real(src, dst)
        with mock.patch.object(gff, "_swap", side_effect=held_once), mock.patch("time.sleep"):
            self.put(self.game, "SAVE02.SAV", save("There"), 1000)
            self.assertEqual(namedsaves.restore(copy, self.game, 1, 2, self.named), "Trustee")
        self.assertEqual(len(calls), 2)
        self.assertEqual(namedsaves.slot_name(self.game, 1, 2), "Trustee")
        held = PermissionError(13, "held")
        with mock.patch.object(gff, "_swap", side_effect=held), mock.patch.object(gff, "_rename_new", side_effect=held), \
                mock.patch("time.sleep"):
            with self.assertRaises(PermissionError):
                namedsaves.restore(copy, self.game, 1, 3)
            self.assertEqual(namedsaves.sync(self.game, self.named), [])
        self.assertEqual(sorted(os.listdir(self.game)), ["SAVE02.SAV", folderlock.NAME])  # (no empty file for a save, either)
        left = [f for d in (self.game, self.named) if os.path.isdir(d)
                for _, _, files in os.walk(d) for f in files if f.endswith(".tmp")]
        self.assertEqual(left, [])


if __name__ == "__main__":
    unittest.main()
