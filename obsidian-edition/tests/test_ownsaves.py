"""The mod's saves in a folder of their own (ownsaves.py), as Dark Sun Recompiled asks for when
RecompLauncher starts it: the game's folder is never changed. Run from the obsidian-edition folder with
"python -m unittest tests.test_ownsaves"."""

import hashlib
import json
import os
import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import areatest, folderlock, gff, launch, namedsaves, ownsaves, quicksave, ravager, ravtransfer, sfxvolume  # noqa: E402
from test_namedsaves import build_gff, earlier, save  # noqa: E402
from test_ravsheet import gff_file, record_list  # noqa: E402
from test_sfxvolume import roster, sl_pref  # noqa: E402


class OwnSaves(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.game = self.root / "game"
        self.game.mkdir()
        self.sequel = False
        for patch in (mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(self.root / "saves")}),
                      mock.patch.object(ravager, "is_wotr_dir", lambda folder, *_: self.sequel),
                      mock.patch.object(ownsaves, "SETTLED", 0),
                      mock.patch.object(areatest, "KEPT", self.root / "area-test-saves")):
            patch.start()
            self.addCleanup(patch.stop)

    def own(self):
        return self.root / "saves" / ("wakeofravager-obsidian" if self.sequel else "shatteredlands-obsidian")

    def files(self):
        return {p.name: p.read_bytes() for p in self.game.iterdir()}

    def test_without_the_programs_word_the_saves_are_the_game_folders(self):
        with mock.patch.dict(os.environ):
            del os.environ[ownsaves.SAVES_ENV]
            self.assertIsNone(ownsaves.folder(str(self.game)))
            self.assertEqual(ownsaves.bring(str(self.game)), str(self.game))
            self.assertEqual(namedsaves.saves_dir(str(self.game), overlay=False), str(self.game))

    def test_the_saves_are_brought_once_with_their_dates(self):
        for self.sequel in (False, True):
            (self.game / "save01.sav").write_bytes(save("Old"))
            os.utime(self.game / "save01.sav", (1000, 1000))
            self.assertEqual(ownsaves.bring(str(self.game)), str(self.own()))
            self.assertEqual(os.stat(self.own() / "SAVE01.SAV").st_mtime, 1000)
            (self.own() / "SAVE01.SAV").write_bytes(b"played since")
            ownsaves.bring(str(self.game))
            self.assertEqual((self.own() / "SAVE01.SAV").read_bytes(), b"played since")

    def test_saves_that_cannot_be_listed_are_not_written_over(self):
        """The saves' folder may be written but not listed: its saves looked missing, and the game folder's older
        ones took their place (#1476)."""
        (self.game / "SAVE01.SAV").write_bytes(b"older")
        self.own().mkdir(parents=True)
        (self.own() / "SAVE01.SAV").write_bytes(b"newer")
        listdir = os.listdir

        def refused(folder):
            if Path(folder) == self.own():
                raise PermissionError(13, "Permission denied")
            return listdir(folder)
        with mock.patch.object(os, "listdir", refused), self.assertRaises(PermissionError):
            ownsaves.bring(str(self.game))
        self.assertEqual((self.own() / "SAVE01.SAV").read_bytes(), b"newer")

    def test_a_save_deleted_in_the_game_stays_deleted(self):
        """Dark Sun Recompiled notes a save the player deleted instead of deleting the game folder's (recompiled #343)."""
        for self.sequel in (False, True):
            there = self.game / "SAVE03.SAV"
            there.write_bytes(save("Deleted"))
            os.utime(there, (1000, 1000))
            self.own().mkdir(parents=True)
            (self.own() / "SAVE03.SAV.deleted").write_text(f"{there.stat().st_size} 1000\n")
            ownsaves.bring(str(self.game))
            self.assertFalse((self.own() / "SAVE03.SAV").exists())
            there.write_bytes(save("Another save"))  # (put there since: not the one deleted)
            ownsaves.bring(str(self.game))
            self.assertEqual((self.own() / "SAVE03.SAV").read_bytes(), save("Another save"))

    def test_a_note_with_a_checksum(self):
        """Since 0.3.0: the note as the program writes it for a save of b"OLD1" (its tests/own_saves.c). The checksum counts
        and not the time; one that is no such note brings the save back."""
        there, note = self.game / "SAVE03.SAV", self.own() / "SAVE03.SAV.deleted"
        there.write_bytes(b"OLD1")
        self.own().mkdir(parents=True)
        for text, when, gone in (("4 1000000000 5e7869e8\n", 1000000000, True), ("4 1000000000 5e7869e8\n", 2000, True),
                                 ("4 1000000000 5e7869e9\n", 1000000000, False), ("5 1000000000 5e7869e8\n", 1000000000, False),
                                 ("4 1000000000\n", 1000000000, True), ("4 1000000000\n", 2000, False),
                                 ("4 1000000000 5e7869e8 1\n", 1000000000, False), ("4 1000000000 later\n", 1000000000, False),
                                 ("", 1000000000, False), ("4\n", 1000000000, False)):
            with self.subTest(text=text, when=when):
                note.write_text(text)
                os.utime(there, (when, when))
                self.assertEqual(ownsaves.gone(str(there), str(self.own())), gone)

    def test_wakes_saves_from_gogs_shortcut_fill_only_empty_slots(self):
        """Wake's saves in cloud_saves, where GOG's shortcut keeps them, never showed in the Loader's game: each
        in a slot the game's folder has nothing in is copied, with its date; a slot in both stays as it is."""
        self.assertEqual(ownsaves.bring_cloud(str(self.game), str(self.game)), [])  # (no such folder)
        cloud = self.game / "cloud_saves"
        cloud.mkdir()
        for name in ("save01.sav", "SAVE02.SAV", "CHARSAVE.GFF", "DARKRUN.GFF", "SAVE01-backup.SAV"):
            (cloud / name).write_bytes(save("Cloud"))
        os.utime(cloud / "save01.sav", (1000, 1000))
        (self.game / "SAVE02.SAV").write_bytes(b"game")
        self.assertEqual(ownsaves.bring_cloud(str(self.game), str(self.game)), ["SAVE01.SAV"])
        self.assertEqual((self.game / "SAVE01.SAV").read_bytes(), save("Cloud"))
        self.assertEqual(os.stat(self.game / "SAVE01.SAV").st_mtime, 1000)
        self.assertEqual((self.game / "SAVE02.SAV").read_bytes(), b"game")
        self.assertFalse((self.game / "DARKRUN.GFF").exists())
        self.assertEqual(len(list(cloud.iterdir())), 5)

    def test_a_save_copied_from_gogs_folder_and_taken_out_stays_out(self):
        """It came back at every start (#1516). One GOG's game saves in that slot later is a new save, and is copied;
        with the note gone or unreadable each is copied as the first time: no save is held back for good."""
        cloud, here = self.game / "cloud_saves", self.game / "SAVE01.SAV"
        cloud.mkdir()
        for name in ("SAVE01.SAV", "SAVE02.SAV"):
            (cloud / name).write_bytes(save("Cloud"))
            os.utime(cloud / name, (1000, 1000))
        bring = lambda: ownsaves.bring_cloud(str(self.game), str(self.game))
        self.assertEqual(bring(), ["SAVE01.SAV", "SAVE02.SAV"])
        self.assertEqual(bring(), [])
        here.unlink()
        self.assertEqual(bring(), [])
        self.assertFalse(here.exists())
        os.utime(cloud / "SAVE01.SAV", (2000, 2000))
        self.assertEqual(bring(), ["SAVE01.SAV"])
        for note in (None, b"{", b"[]"):
            here.unlink()
            (self.game / ownsaves.CLOUD_NOTE).unlink()
            if note is not None:
                (self.game / ownsaves.CLOUD_NOTE).write_bytes(note)
            self.assertEqual(bring(), ["SAVE01.SAV"])
        self.assertEqual({p.read_bytes() for p in cloud.iterdir()}, {save("Cloud")})

    def test_the_running_games_file_is_not_told_of(self):
        """RecompLauncher and DOSBox in turns: each start said that DARKRUN.GFF was left out, and to put it in a slot."""
        cloud = self.game / "cloud_saves"
        cloud.mkdir()
        for name in ("SAVE01.SAV", "DARKRUN.GFF"):
            (cloud / name).write_bytes(save("Older"))
            os.utime(cloud / name, (1000, 1000))
            (self.game / name).write_bytes(save("Newer"))
        ownsaves.bring(str(self.game))
        self.assertEqual(list(ownsaves.NOT_BROUGHT.items()), [(ownsaves.OLDER, [str(cloud / "SAVE01.SAV")])])

    def test_each_save_is_read_from_its_own_folder_first(self):
        for self.sequel in (False, True):
            (self.game / "SAVQ01.SAV").write_bytes(b"game")
            self.assertEqual(quicksave.slot_path(str(self.game), 1, self.sequel, False), str(self.game / "SAVQ01.SAV"))
            self.own().mkdir(parents=True)
            (self.own() / "SAVQ01.SAV").write_bytes(b"own")
            for overlay in (False, True):
                self.assertEqual(quicksave.slot_path(str(self.game), 1, self.sequel, overlay), str(self.own() / "SAVQ01.SAV"))

    def test_the_sequels_sheets_are_widened_in_the_saves_own_folder_alone(self):
        self.sequel = True
        (self.game / "CHARSAVE.GFF").write_bytes(gff_file({("CHAR", 32): record_list(0x42)}))
        before = self.files()
        not_now = mock.Mock(wanted=lambda: False)
        with mock.patch.object(ravager, "prepare", lambda *a: None), mock.patch.object(launch, "find_game_dir", lambda *a: None):
            launch._prepare_wotr(str(self.game), {}, not_now)  # (Not now to the build question: nothing is touched)
            self.assertEqual((self.files(), self.own().exists()), (before, False))
            launch._prepare_wotr(str(self.game), {})
        self.assertEqual(self.files(), before)
        wide = gff.read_gff((self.own() / "CHARSAVE.GFF").read_bytes())
        self.assertEqual(ravager.resized_chunks(wide, ravager.SHEET_SIZE), {})
        self.assertNotEqual((self.own() / "CHARSAVE.GFF").read_bytes(), before["CHARSAVE.GFF"])

    def test_quick_saves_keep_their_order_when_widened(self):
        self.sequel = True
        for slot in range(1, 6):  # (1 the newest)
            path = self.game / f"SAVQ{slot:02d}.SAV"
            path.write_bytes(gff_file({("CHAR", 32): record_list(0x42)}))
            os.utime(path, (2000 - slot, 2000 - slot))
        self.assertEqual(len(ravager.widen_files(ownsaves.bring(str(self.game)))), 5)
        self.assertEqual(quicksave.newest_slot(str(self.game), True), 1)
        self.assertEqual(quicksave.next_slot(str(self.game), (1, 2, 3, 4, 5), True), 5)

    def test_a_save_put_back_before_the_first_start_makes_the_folder(self):
        for self.sequel in (False, True):
            data = build_gff({("SAVE", 5): bytes(4 * ravager.CREATURE_SIZE),
                              ravager.SHEETS_CHUNK: bytes(ravager.SHEETS_COUNT * ravager.SHEET_SIZE),
                              ("STXT", 1): b"Trustee\0"}) if self.sequel else save("Trustee")
            copy = self.root / "copy.sav"
            copy.write_bytes(data)
            namedsaves.restore(str(copy), str(self.game), 1, 1, str(self.root / "named"), self.sequel, False)
            self.assertEqual(namedsaves.save_name((self.own() / "SAVE01.SAV").read_bytes(), self.sequel), "Trustee")
            self.assertEqual(self.files(), {})

    def test_shattered_lands_volume_is_set_in_the_saves_own_folder_alone(self):
        (self.game / "CHARSAVE.GFF").write_bytes(roster(sl_pref(255, 63, 255)))
        before = self.files()
        ownsaves.bring(str(self.game))
        self.assertEqual(sfxvolume.set_roster(str(self.game), *sfxvolume.sl_level(False)), [str(self.own() / "CHARSAVE.GFF")])
        self.assertEqual(self.files(), before)

    def test_the_party_transfer_writes_the_saves_own_roster(self):
        self.sequel = True
        (self.game / "CHARSAVE.GFF").write_bytes(save("roster"))
        self.assertEqual(ravtransfer.roster_file(str(self.game)), str(self.own() / "CHARSAVE.GFF"))
        self.assertEqual((self.own() / "CHARSAVE.GFF").read_bytes(), save("roster"))

    def test_a_save_put_back_goes_to_the_saves_own_folder(self):
        self.assertEqual(namedsaves.saves_dir(str(self.game), False, False), str(self.own()))

    def test_a_save_being_written_is_not_brought_in_part(self):
        """Another Loader's game saving in the game's folder: brought whole a moment later, or by the next start,
        never a part of it kept for good."""
        path, cloud = self.game / "SAVE02.SAV", self.game / "cloud_saves" / "SAVE03.SAV"
        cloud.parent.mkdir()
        for file in (path, cloud):
            file.write_bytes(save("Whole")[:-40])
        with mock.patch.object(ownsaves, "SETTLED", 60), mock.patch.object(ownsaves.time, "sleep"), \
                mock.patch.object(ownsaves.time, "monotonic", iter(range(0, 9000, 30)).__next__):
            ownsaves.bring(str(self.game))
            ownsaves.bring_cloud(str(self.game), str(self.own()))
            self.assertEqual(list(self.own().glob("*.SAV")), [])
        for file in (path, cloud):
            file.write_bytes(save("Whole"))
            os.utime(file, (1000, 1000))
        ownsaves.bring(str(self.game))
        ownsaves.bring_cloud(str(self.game), str(self.own()))
        self.assertEqual([(p.name, p.read_bytes(), p.stat().st_mtime) for p in sorted(self.own().glob("*.SAV"))],
                         [("SAVE02.SAV", save("Whole"), 1000), ("SAVE03.SAV", save("Whole"), 1000)])

    def caught(self, sequel=False, own=True):
        """GOG's save, caught by a start with only half of it written over the one before. (That file, the copy's folder, what
        a start copies and says.)"""
        self.sequel = sequel
        cloud = self.game / "cloud_saves" / "SAVE01.SAV"
        cloud.parent.mkdir(exist_ok=True)
        cloud.write_bytes(save("Half of each"))
        os.utime(cloud, (2000, 2000))

        def start():
            with mock.patch.dict(os.environ):
                if not own:
                    del os.environ[ownsaves.SAVES_ENV]
                saves = ownsaves.bring(str(self.game))
                if sequel:
                    ownsaves.bring_cloud(str(self.game), saves)
                    ravager.widen_files(saves)
                return list(ownsaves.NOT_BROUGHT.items())
        start()
        return cloud, self.own() if own else self.game, start

    def test_a_save_caught_half_written_is_put_right_by_the_next_start(self):
        """GOG's sync stopped for seconds in the middle of a save: the mixed one stayed in the game's list for good (#1814)."""
        for sequel, own in ((False, True), (True, True), (True, False)):
            with self.subTest(sequel=sequel, own=own):
                cloud, saves, start = self.caught(sequel, own)
                self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Half of each"))
                self.assertEqual(start(), [])  # (nothing changed: nothing done)
                cloud.write_bytes(save("Finished"))
                self.assertEqual(start(), [(ownsaves.AGAIN, [str(saves / "SAVE01.SAV")])])
                self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Finished"))
                self.assertEqual((saves / "SAVE01.SAV.BAK").read_bytes(), save("Half of each"))
                self.assertEqual(cloud.read_bytes(), save("Finished"))
                self.assertEqual(start(), [])
                (saves / "SAVE01.SAV").unlink()  # (taken out by the player: it stays out)
                start()
                self.assertFalse((saves / "SAVE01.SAV").exists())

    def test_a_copy_the_loader_changed_is_still_a_copy(self):
        """The sequel's sheets made wider, and a roster's volume."""
        old, new = (gff_file({("CHAR", 32): record_list(0x42), ("STXT", 1): name}) for name in (b"half", b"done"))
        self.sequel = True
        path = self.game / "SAVE01.SAV"
        path.write_bytes(old)
        self.assertEqual(ravager.widen_files(ownsaves.bring(str(self.game))), ["SAVE01.SAV"])
        wide = (self.own() / "SAVE01.SAV").read_bytes()
        self.assertNotEqual(wide, old)
        path.write_bytes(new)
        ownsaves.bring(str(self.game))
        self.assertEqual((self.own() / "SAVE01.SAV").read_bytes(), new)
        self.assertEqual((self.own() / "SAVE01.SAV.BAK").read_bytes(), wide)
        self.sequel = False
        path = self.game / "CHARSAVE.GFF"
        for level in (63, 40):
            path.write_bytes(roster(sl_pref(255, level, 255)))
            ownsaves.bring(str(self.game))
            self.assertEqual((self.own() / "CHARSAVE.GFF").read_bytes(), path.read_bytes())
            sfxvolume.set_roster(str(self.game), *sfxvolume.sl_level(False))
            self.assertNotEqual((self.own() / "CHARSAVE.GFF").read_bytes(), path.read_bytes())

    def test_a_copy_the_player_saved_over_stays(self):
        cloud, saves, start = self.caught()
        (saves / "SAVE01.SAV").write_bytes(save("Played on"))
        self.assertEqual(start(), [])
        cloud.write_bytes(save("Finished"))
        self.assertEqual(start(), [(ownsaves.BOTH, [os.path.realpath(cloud)])])
        self.assertEqual(start(), [])  # (told once)
        self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Played on"))
        self.assertEqual(list(saves.glob("*.BAK*")), [])

    def test_a_save_still_half_written_at_the_next_start(self):
        cloud, saves, start = self.caught()
        for part in (save("Finished")[:-40], b""):
            cloud.write_bytes(part)
            self.assertEqual(start(), [(ownsaves.STILL, [os.path.realpath(cloud)])])
            self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Half of each"))
        cloud.write_bytes(save("Finished"))
        start()
        self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Finished"))

    def test_only_the_file_a_save_was_copied_from_replaces_it(self):
        """Another copy of the game, or no word where the save is from: it stays."""
        cloud, saves, start = self.caught()
        cloud.write_bytes(save("Finished"))
        note = saves / ownsaves.COPIED_NOTE
        for words in (b"{", b"[]", b'{"SAVE01.SAV": 5}', note.read_bytes().replace(b"cloud_saves", b"another")):
            note.write_bytes(words)
            self.assertEqual(start(), [])
            self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Half of each"))

    def test_another_copy_of_the_game_replaces_nothing(self):
        """Two folders with the game share the folder of the saves' own: the other one's save is there too, and has changed."""
        cloud, saves, start = self.caught()
        cloud.write_bytes(save("Finished"))
        first, self.game = self.game, self.root / "second"
        (self.game / "cloud_saves").mkdir(parents=True)
        self.assertEqual(start(), [])
        self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Half of each"))
        self.game = first
        start()
        self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Finished"))

    def test_a_quick_save_copied_again_keeps_its_place(self):
        for slot in (1, 2, 3):
            (self.game / f"SAVQ0{slot}.SAV").write_bytes(save(f"Quick {slot}"))
            os.utime(self.game / f"SAVQ0{slot}.SAV", (1000 + slot, 1000 + slot))
        ownsaves.bring(str(self.game))
        order = [[slot, hashlib.sha256(save(f"Quick {slot}")).hexdigest()] for slot in (2, 3, 1)]
        (self.own() / quicksave.ORDER).write_text(json.dumps(order))
        (self.game / "SAVQ03.SAV").write_bytes(save("Finished"))
        ownsaves.bring(str(self.game))
        self.assertEqual((self.own() / "SAVQ03.SAV").read_bytes(), save("Finished"))
        self.assertEqual(quicksave.read_order(str(self.own())),
                         [*order[:2], [3, hashlib.sha256(save("Finished")).hexdigest()], order[2]])

    def test_a_slot_saved_anew_in_dosbox_is_the_newest(self):
        """RecompLauncher, then DOSBox, then RecompLauncher: F9 offered the save of the day before, and F5 went over the last."""
        def note(folder, names):
            (folder / quicksave.ORDER).write_text(json.dumps(
                [[slot, hashlib.sha256(save(name)).hexdigest()] for slot, name in names]))

        def put(slot, name, when):
            (self.game / f"SAVQ0{slot}.SAV").write_bytes(save(name))
            os.utime(self.game / f"SAVQ0{slot}.SAV", (when, when))
        first = [(slot, f"Quick {slot}") for slot in range(1, 6)]
        for slot, name in first:
            put(slot, name, 1000 + slot)
        note(self.game, first)
        ownsaves.bring(str(self.game))
        self.assertEqual(quicksave.newest_slot(str(self.game), order=quicksave.read_order(str(self.own()))), 5)
        put(1, "Tuesday 1", 2001)
        put(2, "Tuesday 2", 2000)  # (the clock put back in between: the game's own order counts)
        note(self.game, [*first[2:], (1, "Tuesday 1"), (2, "Tuesday 2")])
        for _ in range(2):  # (a second start changes nothing)
            ownsaves.bring(str(self.game))
            order = quicksave.read_order(str(self.own()))
            self.assertEqual(quicksave.newest_slot(str(self.game), order=order), 2)
            self.assertEqual(quicksave.next_slot(str(self.game), quicksave.QUICK_SLOTS, order=order), 3)

    def evenings(self, sequel):
        """A new game folder, Wake of the Ravager's if SEQUEL: (a quick save made in a folder, that one with DOSBox or its saves'
        own with RecompLauncher; RecompLauncher's start; a folder's saves by name, from the oldest; the saves' own)."""
        self.sequel, self.game = sequel, Path(tempfile.mkdtemp(dir=self.root))
        saves, names = Path(tempfile.mkdtemp(dir=self.root)), {}
        own = saves / self.own().name

        def play(folder, slots, name, when):
            order = quicksave.read_order(str(folder))
            slot = quicksave.next_slot(str(folder), slots, sequel, False, order)
            path, data = folder / quicksave.slot_file(slot), save(name)
            path.write_bytes(data)
            os.utime(path, (when, when))
            names[hashlib.sha256(data).hexdigest()] = name
            maker = quicksave.QuickSave(wotr=sequel)
            maker._game_dir, maker.overlay = str(folder), False
            maker._note(slot)
            return slot

        def start():
            with mock.patch.dict(os.environ, {ownsaves.SAVES_ENV: str(saves)}):
                ownsaves.bring(str(self.game))
            for path in own.glob("SAVQ*.SAV") if sequel else ():  # (the sequel's sheets made wider: ravager.widen_files)
                was = path.read_bytes()
                chunks, when = gff.read_gff(was), os.stat(path).st_mtime
                if ("WIDE", 1) not in chunks:
                    wide = build_gff({**chunks, ("WIDE", 1): b"wider"})
                    names[hashlib.sha256(wide).hexdigest()] = names[hashlib.sha256(was).hexdigest()]
                    ownsaves.rewritten(str(path), was, wide)
                    quicksave.rewritten(str(own), path.name, was, wide)
                    path.write_bytes(wide)
                    os.utime(path, (when, when))

        def aged(folder):
            saves = quicksave._all_saved(str(folder), quicksave.QUICK_SLOTS + quicksave.AUTO_SLOTS, sequel, False)
            return [names[one.stamp[1]] for one in quicksave._by_age(saves, quicksave.read_order(str(folder)))]
        os.environ.pop(ownsaves.SAVES_ENV, None)  # (each folder is asked for by itself; setUp puts it back)
        return play, start, aged, own

    def test_a_save_made_in_dosbox_with_the_clock_put_back_is_the_newest(self):
        """F9 offered an older save, and F5 went over the newest (#1858)."""
        for sequel in (False, True):
            for slots in (quicksave.QUICK_SLOTS, quicksave.AUTO_SLOTS):
                for again in (1, 3, 5):  # (all five made anew: only that they were copied before says that they are newer)
                    with self.subTest(sequel=sequel, slots=slots, again=again):
                        play, start, aged, own = self.evenings(sequel)
                        for n in range(5):
                            play(self.game, slots, f"Quick {n}", 1001 + n)
                        start()
                        for n in range(again):
                            play(self.game, slots, f"Anew {n}", 990 + n)
                        for _ in range(2):  # (a second start changes nothing)
                            start()
                            self.assertEqual(aged(own), aged(self.game))
                            order = quicksave.read_order(str(own))
                            self.assertEqual(quicksave.newest_slot(str(own), sequel, False, order), slots[again - 1])
                            self.assertEqual(quicksave.next_slot(str(own), slots, sequel, False, order), slots[again % 5])

    def test_saves_copied_before_the_game_folder_had_an_order(self):
        """Made by an earlier Loader, with no note: the first save of a newer one counted as older than all of them."""
        play, start, aged, own = self.evenings(False)
        for n in range(5):
            play(self.game, quicksave.QUICK_SLOTS, f"Quick {n}", 1001 + n)
        (self.game / quicksave.ORDER).unlink()
        start()
        self.assertEqual(quicksave.read_order(str(own)), [])
        play(self.game, quicksave.QUICK_SLOTS, "Anew", 1010)
        start()
        self.assertEqual(aged(own), ["Quick 1", "Quick 2", "Quick 3", "Quick 4", "Anew"])

    def test_evenings_in_both_with_any_clock(self):
        """With a clock that is right the order is the true one; with any clock, the saves from each folder keep theirs."""
        chance = random.Random(1858)
        for turn in range(40):
            right = turn % 2 == 0
            play, start, aged, own = self.evenings(turn % 4 < 2)
            when, made, theirs = 1000, [], {}
            for n in range(chance.randint(4, 18)):
                when = when + 10 if right else chance.randint(1000, 1100)
                folder = own if own.exists() and chance.random() < .4 else self.game
                name = f"{'Own' if folder == own else 'Game'} {n}"
                play(folder, chance.choice([quicksave.QUICK_SLOTS, quicksave.AUTO_SLOTS]), name, when)
                made.append(name)
                if chance.random() < .5:
                    start()
                    now = aged(own)
                    with self.subTest(turn=turn, n=n):
                        for kind in ("Own", "Game"):
                            mine = [name for name in now if name.startswith(kind)]
                            self.assertEqual(mine, [name for name in made if name in mine])
                        if right:
                            self.assertEqual(now, [name for name in made if name in now])

    def test_a_save_that_comes_back_spelt_in_another_way_is_the_same_one(self):
        """On Linux a sync can bring SAVE01.SAV back as save01.sav, or its folder as Cloud_Saves: the older copy stayed (#1818)."""
        for sequel, own in ((False, True), (True, True), (True, False)):
            for folder, name in (("cloud_saves", "save01.sav"), ("Cloud_Saves", "SAVE01.SAV"), ("CLOUD_SAVES", "Save01.Sav")):
                with self.subTest(sequel=sequel, own=own, folder=folder, name=name):
                    cloud, saves, start = self.caught(sequel, own)
                    cloud.unlink()
                    self.assertEqual(start(), [])  # (gone, for now or for good: the copy stays)
                    self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Half of each"))
                    cloud.parent.rmdir()
                    (self.game / folder).mkdir()
                    (self.game / folder / name).write_bytes(save("Half of each"))
                    self.assertEqual(start(), [])  # (another name alone is no change)
                    (self.game / folder / name).write_bytes(save("Finished"))
                    self.assertEqual(start(), [(ownsaves.AGAIN, [str(saves / "SAVE01.SAV")])])
                    self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Finished"))
                    self.assertEqual((saves / "SAVE01.SAV.BAK").read_bytes(), save("Half of each"))
                    self.assertEqual(start(), [])
                    (saves / "SAVE01.SAV").write_bytes(save("Played on"))
                    (self.game / folder / name).write_bytes(save("Later"))
                    start()
                    self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Played on"))
                shutil.rmtree(self.game / folder)
                shutil.rmtree(saves if own else self.root / "none", ignore_errors=True)
                for path in self.game.iterdir():
                    path.unlink()

    def test_a_second_file_for_the_slot_replaces_nothing(self):
        """The file it was copied from is there and as it was: a save01.sav beside it is another save."""
        cloud, saves, start = self.caught()
        (cloud.parent / "save01.sav").write_bytes(save("Another"))
        if len(list(cloud.parent.iterdir())) < 2:
            self.skipTest("one name in any case here")
        self.assertEqual(start(), [])
        self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Half of each"))

    def test_a_copy_an_area_test_has_is_left_alone(self):
        cloud, saves, start = self.caught()
        cloud.write_bytes(save("Finished"))
        players = areatest.players

        def tested(path):
            if Path(path).parent == saves:
                raise areatest.Waiting("A test runs")
            return players(path)
        with mock.patch.object(areatest, "players", tested):
            start()
        self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Half of each"))
        start()
        self.assertEqual((saves / "SAVE01.SAV").read_bytes(), save("Finished"))

    def test_a_save_made_meanwhile_is_not_written_over(self):
        """The game of another Loader saving a slot in the saves' own folder, just as the game folder's is brought."""
        cloud = self.game / "cloud_saves" / "SAVE03.SAV"
        cloud.parent.mkdir()
        (self.game / "SAVE05.SAV").write_bytes(save("The game folder's"))
        cloud.write_bytes(save("The game folder's"))
        real = ownsaves.finished

        def meanwhile(path):
            (self.own() / os.path.basename(path)).write_bytes(b"new")
            return real(path)
        with mock.patch.object(ownsaves, "finished", meanwhile):
            ownsaves.bring(str(self.game))
            self.assertEqual(ownsaves.bring_cloud(str(self.game), str(self.own())), [])
        self.assertEqual([p.read_bytes() for p in sorted(self.own().glob("*.SAV"))], [b"new", b"new"])

    def test_a_transfer_brings_nothing_while_another_loader_has_the_saves(self):
        self.sequel = True
        (self.game / "CHARSAVE.GFF").write_bytes(b"roster")
        with mock.patch.object(ownsaves, "bring", side_effect=AssertionError), \
                mock.patch.object(folderlock, "_take", side_effect=launch.GameBusy("in use")), self.assertRaisesRegex(OSError, "in use"):
            ravtransfer.take_party("SAVE01.SAV", str(self.game))

    def test_the_named_copies_write_nothing_in_the_games_folder(self):
        (self.game / "SAVE01.SAV").write_bytes(save("Mine"))
        self.own().mkdir(parents=True)  # (not brought: deleted in the game, say)
        before = self.files()
        for name in ("Mine", "Later"):
            (self.game / "SAVE01.SAV").write_bytes(save(name))
            namedsaves.sync(str(self.game), str(self.root / "named"), overlay=False)
        self.assertEqual(set(self.files()), set(before))
        self.assertEqual(earlier(str(self.root / "named")), {"Page 1 slot 01 - Mine.SAV": save("Mine")})

    def test_an_area_test_puts_the_saves_back(self):
        (self.game / "DSUN.EXE").touch()
        (self.game / "SAVE01.SAV").write_bytes(save("Mine"))
        test = areatest.Test.__new__(areatest.Test)
        test.game, test.kept = "sl", False
        test.keep_saves(self.game)
        (self.own() / "SAVE01.SAV").write_bytes(b"the test's")
        (self.own() / "SAVE02.SAV").write_bytes(b"the test's")
        self.assertIsNone(test.restore_saves())
        self.assertEqual({p.name: p.read_bytes() for p in areatest._saves([self.own()])}, {"SAVE01.SAV": save("Mine")})


if __name__ == "__main__":
    unittest.main()
