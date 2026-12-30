"""Quick save, quick load and autosave (quicksave.py): the slots' rotation, the names, when an
autosave is due, what is asked of DSCLOG and what is said; and DSCLOG's side run in a CPU
emulator (needs unicorn and nasm): QS_KEY counting the two keys on the map only, SAVE_TICK calling
the game's save with the Loader's file and name, refusing in a fight, opening the LOAD window."""

import itertools
import json
import os
import shutil
import struct
import sys
import tempfile
import time
import unittest
import zlib
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import journal, quicksave as q  # noqa: E402
from test_dsclog_drawing import GAME_DS, SS, TICK, TSR, Scene, Uc  # noqa: E402
from test_ravsheet import gff_file  # noqa: E402

try:
    from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
    from unicorn import x86_const as r
except ImportError:  # optional dependency
    pass

SAVE = gff_file({("STXT", 1): b"Quick".ljust(43, b"\0")})
HDR, DS, TAIL_SEG, SAVE_OFF = 0x20000, 0x3000, 0x2800, 0x100


class Guest:
    def __init__(self):
        self.m = bytearray(0x100000)

    def read(self, at, n):
        return bytes(self.m[at:at + n])

    def write(self, at, data):
        self.m[at:at + len(data)] = data


class Game:
    """What quicksave.py asks of GameData."""

    def __init__(self):
        self.guest, self.ds = Guest(), DS
        self.area, self.fight, self.clock = 0x29, False, 86400 * 46 + 6 * 3600 + 20 * 60  # (26 Fifthover, 14:20: the clock's 0 is 08:00)
        self.camp = False
        struct.pack_into("<H", self.guest.m, HDR + q.TSR_TAIL_SEG, TAIL_SEG)
        struct.pack_into("<H", self.guest.m, HDR + q.TSR_SAVE_OFF, SAVE_OFF)
        struct.pack_into("<HH", self.guest.m, HDR + q.TSR_QS_KEYS, 0xFFFF, 0xFFFF)
        struct.pack_into("<H", self.guest.m, DS * 16 + q.SCREEN_IS, q.ON_MAP)

    def creature(self, n):
        return bytes(0x1D) + bytes((4 if self.camp else 1,)) + bytes(28)

    def region(self):
        return self.area

    def fight_on(self):
        return self.fight

    def game_time(self):
        return self.clock

    def _word(self, at):
        return struct.unpack_from("<H", self.guest.m, self.ds * 16 + at)[0]

    def hdr(self, field, value=None):
        if value is not None:
            struct.pack_into("<H", self.guest.m, HDR + field, value)
        return struct.unpack_from("<H", self.guest.m, HDR + field)[0]


class SlotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.game = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, slot, stamp, folder=None):
        path = os.path.join(folder or self.game, q.slot_file(slot))
        with open(path, "wb") as f:
            f.write(SAVE)
        os.utime(path, (stamp, stamp))

    def test_files(self):
        self.assertEqual((q.slot_file(1), q.slot_file(10)), ("SAVQ01.SAV", "SAVQ10.SAV"))
        self.assertEqual(set(q.QUICK_SLOTS) & set(q.AUTO_SLOTS), set())  # (neither pushes the other out)
        self.assertEqual(sorted(q.QUICK_SLOTS + q.AUTO_SLOTS), list(range(1, 11)))

    def test_first_empty_then_oldest(self):
        self.assertEqual(q.next_slot(self.game, q.QUICK_SLOTS), 1)
        self.put(1, 500)
        self.put(2, 400)
        self.assertEqual(q.next_slot(self.game, q.QUICK_SLOTS), 3)
        for slot, stamp in ((3, 300), (4, 900), (5, 800)):
            self.put(slot, stamp)
        self.assertEqual(q.next_slot(self.game, q.QUICK_SLOTS), 3)  # (the oldest)
        self.put(3, 1000)
        self.assertEqual(q.next_slot(self.game, q.QUICK_SLOTS), 2)
        self.assertEqual(q.next_slot(self.game, q.AUTO_SLOTS), 6)  # (its own slots: all empty)
        self.put(7, 50)
        self.assertEqual(q.next_slot(self.game, q.AUTO_SLOTS), 6)

    def test_newest_of_both_kinds(self):
        self.assertIsNone(q.newest_slot(self.game))
        self.put(2, 400)
        self.put(8, 900)
        self.put(4, 700)
        self.assertEqual(q.newest_slot(self.game), 8)

    def test_a_save_that_isnt_whole(self):
        """Cut off as it was written (its index comes last), or empty: written over before any good one, and not the one
        F9 loads. One that can't be read may be a good one."""
        for slot, stamp in ((1, 100), (2, 500), (3, 900), (4, 300), (5, 400)):
            self.put(slot, stamp)
        path = os.path.join(self.game, q.slot_file(3))
        for part in (b"", SAVE[:len(SAVE) // 2]):
            with open(path, "wb") as f:
                f.write(part)
            os.utime(path, (900, 900))
            self.assertEqual((q.next_slot(self.game, q.QUICK_SLOTS), q.newest_slot(self.game)), (3, 2))
        read = open

        def held(name, *mode, **how):
            if name == path:
                raise PermissionError(13, "held open", name)
            return read(name, *mode, **how)
        with mock.patch("builtins.open", held):
            self.assertEqual((q.next_slot(self.game, q.QUICK_SLOTS), q.newest_slot(self.game)), (1, 3))

    def test_a_date_yet_to_come(self):
        """Another system's or computer's clock, an hour ahead perhaps: the newest there is, not the first to be lost."""
        ahead = time.time() + 3600
        for slot, stamp in ((1, ahead + 2), (2, ahead + 1), (3, 300), (4, 900), (5, 800)):
            self.put(slot, stamp)
        self.assertEqual((q.next_slot(self.game, q.QUICK_SLOTS), q.newest_slot(self.game)), (3, 1))

    def test_cloud_saves_over_the_game_folder(self):
        """GOG's DOSBox mounts cloud_saves over the game folder: a slot's save is there first."""
        cloud = os.path.join(self.game, "cloud_saves")
        os.makedirs(cloud)
        self.put(1, 100)  # (an old one in the game folder)
        self.put(1, 900, cloud)
        self.put(2, 500, cloud)
        self.assertEqual(q.slot_path(self.game, 1), os.path.join(cloud, "SAVQ01.SAV"))
        self.assertEqual(q.next_slot(self.game, (1, 2)), 2)

    def test_names(self):
        clock = 86400 * 46 + 6 * 3600 + 20 * 60  # (14:20: the clock's 0 is 08:00 of day 1, game.CLOCK_START)
        self.assertEqual(q.quick_name(clock), "Quick - 26 Fifthover, 14:20")
        self.assertEqual(q.quick_name(None), "Quick")
        self.assertEqual(q.auto_name("Slave pens", clock), "Auto 26 Fifthover, 14:20 Slave pens")
        self.assertEqual(q.auto_name("", clock), "Auto 26 Fifthover, 14:20")
        self.assertEqual(q.auto_name("Arena", None), "Auto Arena")
        long = q.auto_name("A very long name of an area that goes on", 86400 * 1234 - 8 * 3600 + 5)
        self.assertEqual(long, "Auto 29, 00:00 A very long name of an area")  # (cut at NAME_MOST, the day's number alone)
        from dsloader import ravlog  # (the sequel's: "Auto 16 Octavus Giants" twice, no hour)
        self.assertRegex(q.auto_name(ravlog.region_short(0x41), clock, ravlog.RAV_NAME_MOST, sequel=True), r"^Auto \d+.*, \d\d:\d\d Giants$")
        self.assertEqual([q.whole_words("Buried temple", n) for n in (13, 12, 9, 7, 6, 4)],
                         ["Buried temple", "Buried", "Buried", "Buried", "Buried", ""])

    def test_autosave_names_fit_the_rows(self):
        """Every area's, and a fight's, on every day of the year: "Auto - 15 Macro, 08:06 - after a fight" ran over its row's edge."""
        lay, seen = q.SL_LAYOUT, set()
        for clock in range(86399, 86400 * 375, 86400):
            for what in {q.AFTER_FIGHT, "WWWWWWWWWWWWWWWWWWWWWWWWWW", *map(lay.region_name, range(256))}:
                name = q.auto_name(what, clock, lay.name_most, lay.name_dots)
                self.assertLessEqual(q.row_dots(name), q.ROW_DOTS, name)
                seen.add(name)
        self.assertIn("Auto 15 Macro, 07:59 Arena", seen)
        self.assertIn("Auto 15, 07:59 Slave pens", seen)  # (the whole area rather than the day's name)
        self.assertIn("Auto 07:59 Buried temple", seen)
        areas = {what for what in map(lay.region_name, range(256)) if not what.startswith("Area")}
        self.assertEqual({name for name in seen if ":59 " in name and name.split(":59 ")[1] not in areas | {q.AFTER_FIGHT}
                          and "Area" not in name and "WW" not in name}, set())
        self.assertIn("Auto 25 Hexameron, 07:59 fight", seen)
        self.assertFalse(any("The arena" in name for name in seen))
        self.assertEqual(q.region_short(0x2B), journal.region_name(0x2B))

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs the game's font")
    def test_the_rows_widths_are_the_games_fonts(self):
        from dsloader import dicelog, labels
        font = dicelog._game_font(os.environ["DSUN_SL"])
        for letter in map(chr, range(32, 123)):
            self.assertEqual(labels.width(font, 9 * letter) - labels.width(font, 8 * letter), q.row_dots(letter), letter)


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.gd, self.qs, self.now, self.ticks = Game(), q.QuickSave(), 100.0, 0
        self.free = mock.patch.multiple(q, disk_free=lambda *a: 500 * 1024 * 1024, TAKE_WATCH=0)
        self.free.start()
        self.made = 0

    def tearDown(self):
        self.free.stop()
        self.tmp.cleanup()

    def tick(self, seconds=1.0, running=True, loading=False):
        """A pass SECONDS later, the map's main loop having run meanwhile (or not)."""
        self.now += seconds
        if running:
            self.ticks += 7
            self.gd.hdr(q.TSR_MAIN_TICKS, self.ticks)
        return self.qs.tick(self.gd, HDR, self.dir, loading, self.now)

    def press(self, which):
        self.gd.hdr(q.TSR_QS_SEQ + 2 * which, self.gd.hdr(q.TSR_QS_SEQ + 2 * which) + 1)

    def asked(self):
        """(SAVE_REQ, the file, the name) as written for DSCLOG."""
        text = self.gd.guest.read(TAIL_SEG * 16 + SAVE_OFF, q.SAVE_FILE + q.SAVE_NAME)
        return (self.gd.hdr(q.TSR_SAVE_REQ), text[:q.SAVE_FILE].split(b"\0")[0].decode(),
                text[q.SAVE_FILE:].split(b"\0")[0].decode())

    def answer(self, value, wrote=True):
        """What DSCLOG answers; of a save made, with the file (WROTE)."""
        if value == q.DONE and self.qs._asked and self.qs._asked[0] == q.REQ_SAVE and wrote:
            self.write(self.qs._asked[3])
        self.gd.hdr(q.TSR_SAVE_REQ, value)

    def write(self, slot, when=None, data=None):
        """The game's save in SLOT, another than any before."""
        self.made += 1
        path = os.path.join(self.dir, q.slot_file(slot))
        with open(path, "wb") as f:
            f.write(gff_file({("STXT", 1): (b"Quick %d" % self.made).ljust(43, b"\0")}) if data is None else data)
        if when is not None:
            os.utime(path, (when, when))

    def test_keys_are_the_loaders_to_set(self):
        self.tick()
        self.assertEqual((self.gd.hdr(q.TSR_QS_KEYS), self.gd.hdr(q.TSR_QS_KEYS + 2)), (q.KEY_SAVE, q.KEY_LOAD))
        self.qs.keys = False  # (the switch off: the keys stay the game's)
        self.tick()
        self.assertEqual((self.gd.hdr(q.TSR_QS_KEYS), self.gd.hdr(q.TSR_QS_KEYS + 2)), (q.NO_KEY, q.NO_KEY))
        self.press(0)
        self.assertEqual(self.tick(), [])
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

    def test_load_at_the_title(self):
        """The title menu's LOAD window opens on the save made last, whatever its page, and stays where the player turned it."""
        def shown():
            segment, at = self.qs.layout.row_chosen
            letters = {bytes(self.gd.guest.read(DS * 16 + where, 1)) for where in self.qs.layout.page_letters}
            return letters, struct.unpack("<H", self.gd.guest.read((DS + segment) * 16 + at, 2))[0]

        def title():
            self.screen(q.ON_MAP)
            self.tick()
            self.screen(q.AT_TITLE)
            self.tick()
            return shown()
        self.assertEqual(title(), ({b"\0"}, 0))  # (no save: left alone)
        self.write(2, 1000)
        self.write(7, 2000)
        self.assertEqual(title(), ({b"Q"}, 6))
        self.gd.guest.write(DS * 16 + self.qs.layout.page_letters[0], b"C")
        self.tick()
        self.assertIn(b"C", shown()[0])
        with open(os.path.join(self.dir, "SAVB03.SAV"), "wb") as f:
            f.write(SAVE)
        self.assertEqual(title(), ({b"B"}, 2))
        for cut in (b"", SAVE[:-1]):  # (cut off as it was written: the newest whole one instead)
            with self.subTest(cut=len(cut)):
                with open(os.path.join(self.dir, "SAVB03.SAV"), "wb") as f:
                    f.write(cut)
                self.assertEqual(title(), ({b"Q"}, 6))

    def test_camping_leaves_the_keys_to_the_game(self):
        """The party in the game's camp (its F9 breaks it): the keys the game's, and no autosave."""
        self.tick()
        self.gd.camp = True
        self.gd.area = 0x2A
        for _ in range(8):
            self.tick()
        self.assertEqual((self.gd.hdr(q.TSR_QS_KEYS), self.gd.hdr(q.TSR_QS_KEYS + 2)), (q.NO_KEY, q.NO_KEY))
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.gd.camp = False
        self.tick()
        self.assertEqual((self.gd.hdr(q.TSR_QS_KEYS), self.gd.hdr(q.TSR_QS_KEYS + 2)), (q.KEY_SAVE, q.KEY_LOAD))

    def test_saved_preferences(self):
        from pathlib import Path
        from test_sfxvolume import roster
        path = Path(self.dir, "CHARSAVE.GFF")
        path.write_bytes(roster(bytes(11)))
        for offset, data in [(0x11AE, b"ab"), (0x232E, b"cde"), (0x11A8, b"fghijk")]:
            self.gd.guest.write(self.gd.ds * 16 + offset, data)
        self.tick()
        for reply in (q.FAILED, q.DONE):
            self.press(0)
            self.tick()
            self.answer(reply)
            self.tick()
            self.assertEqual(path.read_bytes(), roster(b"abcdefghijk" if reply == q.DONE else bytes(11)))

    def test_quick_save(self):
        self.gd.hdr(q.TSR_QS_SEQ, 41)  # (pressed before the Loader came: not acted on)
        self.assertEqual(self.tick(), [])
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.press(0)
        self.assertEqual(self.tick(), [])
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ01.SAV", "Quick - 26 Fifthover, 14:20"))
        self.answer(0)  # (DSCLOG at it)
        self.assertEqual(self.tick(), [])
        self.answer(q.DONE)
        self.assertEqual(self.tick(), ['Quick save: "Quick - 26 Fifthover, 14:20" (the QUICK page, slot 1)'])
        self.assertEqual((self.gd.hdr(q.TSR_SAVE_REQ), self.qs.label), (0, "Quick save"))
        self.assertEqual(self.tick(), [])  # (once)

    def test_five_quick_saves_with_dates_ahead(self):
        """Each in a slot of its own, and F9 opens the one made last, whatever clock dates them: put right in play, or
        a shared drive's, a minute ahead or behind."""
        for written in (0, 60, -60):
            self.qs = q.QuickSave()
            for slot in range(1, 11):
                path = os.path.join(self.dir, q.slot_file(slot))
                with open(path, "wb") as f:
                    f.write(SAVE)
                os.utime(path, (time.time() + 86400 + slot,) * 2)
            self.tick()
            slots = []
            for n in range(7):
                self.press(0)
                self.tick()
                slots.append(int(self.asked()[1][4:6]))
                self.write(slots[-1], time.time() + written)
                self.answer(q.DONE, wrote=False)
                self.tick()
                self.assertEqual(q.newest_slot(self.dir, order=q.read_order(self.dir)), slots[-1])
            self.assertEqual(slots, [1, 2, 3, 4, 5, 1, 2])

    def test_one_failure_after_another_takes_no_good_save(self):
        """A quick save that fails part way, or that the game never says is made, is written again in the same slot, and F9
        loads one that was made."""
        for slot in range(1, 6):
            path = os.path.join(self.dir, q.slot_file(slot))
            with open(path, "wb") as f:
                f.write(SAVE)
            os.utime(path, (1000 + slot,) * 2)
        self.tick()
        for answer, slot in (q.FAILED, 1), (0, 1), (q.FAILED, 1), (q.IN_FIGHT, 1), (q.DONE, 1), (q.DONE, 2):
            self.press(0)
            self.tick()
            self.assertEqual(self.asked()[1], q.slot_file(slot))
            if answer != q.IN_FIGHT:
                self.write(1, 5000 + self.made)  # (as far as the game came)
            self.answer(answer)
            self.tick()
            if answer in (0, q.FAILED):
                for _ in range(20):
                    self.tick(5)
                self.assertEqual(q.newest_slot(self.dir, failed=self.qs._failed[self.dir]), 5)
        self.assertEqual(q.newest_slot(self.dir, order=q.read_order(self.dir), failed=self.qs._failed[self.dir]), 2)

    def test_a_save_that_lasts(self):
        """The game at it for a while (a slow drive): said once after a minute, and its answer is taken when it comes, for
        that save alone."""
        self.tick()
        self.press(0)
        self.tick()
        self.answer(0)
        self.assertEqual(self.tick(q.ANSWER_WAIT + 10, running=False), [])
        self.assertEqual(self.tick(20, running=False), [])
        self.press(0)  # (none is asked for meanwhile)
        [line] = self.tick(q.SAVING_WAIT, running=False)
        self.assertIn("hasn't finished it after a minute", line)
        self.assertEqual(self.tick(q.SAVING_WAIT, running=False), [])
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.answer(q.DONE)
        self.assertIn("slot 1", self.tick()[0])
        self.press(0)  # (a game started again, that knows of no save: its map's loop runs, and no answer comes)
        self.tick()
        self.answer(0)
        self.tick(q.SAVING_WAIT + 1)
        for _ in range(q.SAVING_PASSES // 7 + 1):
            self.tick()
        self.press(0)
        self.tick()
        self.assertEqual(self.asked()[0], q.REQ_SAVE)

    def test_the_games_save_path_goes_before_the_file(self):
        self.gd.guest.write(DS * 16 + q.SAVE_PATH, b"C:\\SAVES\\\0")
        self.tick()
        self.press(0)
        self.tick()
        self.assertEqual(self.asked()[1], "C:\\SAVES\\SAVQ01.SAV")
        self.answer(q.DONE)
        self.tick()
        self.gd.guest.write(DS * 16 + q.SAVE_PATH, b"C:\\" + b"A" * 55 + b"\\\0")  # (too long for SAVE_TEXT)
        self.gd.guest.write(TAIL_SEG * 16 + SAVE_OFF, bytes(q.SAVE_FILE + q.SAVE_NAME))
        self.press(0)
        self.assertIn("too long a name", self.tick()[0])
        self.assertEqual(self.asked(), (0, "", ""))

    def test_quick_save_refused(self):
        self.tick()
        self.gd.fight = True
        self.press(0)
        self.assertEqual(self.tick(), ["Quick save: not made. The game can't save in a fight"])
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)  # (not asked)
        self.assertEqual(self.qs.label, q.NOT_IN_A_FIGHT)  # (over the leader: the log may be shut)
        self.gd.fight = False
        self.press(0)
        self.tick()
        self.answer(q.IN_FIGHT)  # (a fight begun before DSCLOG came to it)
        self.assertEqual(self.tick(), ["Quick save: not made. The game can't save in a fight"])
        self.qs.label = None  # (shown: the dice log's _quick_pass)
        self.press(0)
        self.tick()
        self.answer(q.FAILED)
        self.assertRegex(self.tick()[0], "^Quick save: not made, because the game could not write SAVQ01.SAV. Check that")
        self.assertIsNone(self.qs.label)

    def screen(self, value):
        struct.pack_into("<H", self.gd.guest.m, DS * 16 + q.SCREEN_IS, value)

    def test_a_request_never_taken_is_given_up(self):
        """The request is withdrawn, so it isn't carried out unseen later: after a while, or as soon as a window is up, the
        map's loop stands still, or a game is loading, which would be saved under the name of the one before."""
        self.tick()
        for how, wait in (({}, q.ANSWER_WAIT), ({"running": False}, q.STILL_WAIT), ({"loading": True}, 0.05), ({}, 0.05)):
            with self.subTest(how=how, wait=wait):
                self.press(0)
                self.tick()
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)
                if wait > 0.05:
                    self.assertEqual(self.tick(wait - 0.1, **how), [])
                elif not how:
                    self.screen(q.WINDOW_UP)
                self.assertEqual(self.tick(0.11, **how), [q.BUSY])
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
                self.screen(q.ON_MAP)

    def test_no_request_under_a_window(self):
        """F5 or F9 and then F1 at once: the window is up before the request is written, or just after."""
        for key, layout in ((0, q.SL_LAYOUT), (1, q.SL_LAYOUT), (1, q.SL_LAYOUT._replace(hide_log=False))):
            for late in (False, True):
                with self.subTest(key=key, hide_log=layout.hide_log, late=late):
                    self.write(1)
                    self.gd.hdr(q.TSR_QS_KEYS, q.NO_KEY)
                    self.qs = q.QuickSave(layout)
                    self.tick()
                    self.press(key)
                    if late:  # (as DSCLOG's next pass is waited for)
                        opens = mock.Mock(sleep=lambda _: self.screen(q.WINDOW_UP), monotonic=lambda: 5.0)
                        with mock.patch.multiple(q, time=opens, TAKE_WATCH=1):
                            out = self.tick()
                            if self.qs.load_up:
                                self.qs.log_hidden(self.gd)
                                self.tick()
                    else:
                        if key and layout.hide_log:
                            self.tick()
                            self.qs.log_hidden(self.gd)
                        self.screen(q.WINDOW_UP)
                        out = self.tick(running=not key)
                    self.assertEqual((out, self.gd.hdr(q.TSR_SAVE_REQ)), ([] if key else [q.BUSY], 0))
                    self.assertEqual((self.qs._asked, self.qs.load_up), (None, False))
                    self.screen(q.ON_MAP)

    def test_dsclogs_own_window_is_none_in_the_way(self):
        """F9's, open as the request is looked at again: it isn't taken back."""
        self.write(1)
        self.qs = q.QuickSave(q.SL_LAYOUT._replace(hide_log=False))
        self.tick()
        self.press(1)

        real = self.gd._word

        def taken(at):
            if self.gd.hdr(q.TSR_SAVE_REQ) == q.REQ_LOAD:
                self.screen(q.WINDOW_UP)
                self.answer(q.DONE)
            return real(at)
        with mock.patch.multiple(q, time=mock.Mock(monotonic=lambda: 5.0), TAKE_WATCH=1), mock.patch.object(self.gd, "_word", taken):
            self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.DONE)

    def test_a_banner_or_a_road_has_the_request(self):
        """F5 as YOU HAVE BEEN WAYLAID! is up: DSCLOG's answer to that is none to the save, which is asked for after it."""
        self.tick()
        for request in (q.REQ_NOTICE, 300):
            with self.subTest(request=request):
                self.qs.run(self.gd, request)
                self.press(0)
                for standing in (request, 0, 0):
                    self.answer(standing)
                    self.assertEqual(self.tick(running=False), [])
                    self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), standing)
                self.answer(q.DONE)
                self.tick()
                self.assertEqual(self.asked()[0], q.REQ_SAVE)
                self.answer(q.DONE)
                self.assertIn("(the QUICK page", self.tick()[0])
        for end in (lambda: self.qs.take_back(self.gd), lambda: [self.tick() for _ in range(q.SAVING_PASSES // 7 + 1)]):
            self.qs.run(self.gd, q.REQ_NOTICE)
            self.answer(0)  # (its answer lost)
            end()
            self.press(0)
            self.tick()
            self.assertEqual(self.asked()[0], q.REQ_SAVE)
            self.answer(q.DONE)
            self.tick()

    def test_a_hold(self):
        """hold() is True once DSCLOG has the request; not taken soon, or not on the map, it leaves nothing asked."""
        self.tick()
        for taken in (True, False):
            with self.subTest(taken=taken):
                def asleep(_):
                    self.assertIn(self.gd.hdr(q.TSR_SAVE_REQ), (0, q.REQ_HOLD))
                    if taken:
                        self.answer(0)
                with mock.patch.object(q.time, "sleep", asleep), mock.patch.object(q, "HOLD_WAIT", 0.05):
                    self.assertEqual(self.qs.hold(self.gd), taken)
                self.qs.let_go(self.gd)
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.DONE)
                self.tick()
        self.screen(q.WINDOW_UP)
        self.assertFalse(self.qs.hold(self.gd))
        self.assertNotEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_HOLD)

    def test_a_banner_and_the_game_started_again(self):
        self.tick()
        self.qs.run(self.gd, q.REQ_NOTICE)
        other = HDR + 0x1000
        struct.pack_into("<H", self.gd.guest.m, other + q.TSR_TAIL_SEG, TAIL_SEG)
        struct.pack_into("<H", self.gd.guest.m, other + q.TSR_SAVE_OFF, SAVE_OFF)
        struct.pack_into("<H", self.gd.guest.m, other + q.TSR_MAIN_TICKS, self.ticks)
        for pressed in (0, 1):
            struct.pack_into("<H", self.gd.guest.m, other + q.TSR_QS_SEQ, pressed)
            self.qs.tick(self.gd, other, self.dir, False, self.now + 1)
        self.assertEqual(struct.unpack_from("<H", self.gd.guest.m, other + q.TSR_SAVE_REQ)[0], q.REQ_SAVE)

    def test_a_load_after_a_save_that_was_slow_to_show(self):
        self.qs = q.QuickSave(q.SL_LAYOUT._replace(hide_log=False))
        self.tick()
        self.press(0)
        self.tick()
        self.answer(q.DONE, wrote=False)
        self.tick(0.1)
        self.write(1)
        self.assertIn("(the QUICK page, slot 1)", self.tick(0.1)[0])
        self.press(1)
        for _ in range(3):
            self.tick(0.1)
            self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_LOAD)

    def test_saved_is_said_only_of_a_save_that_is_there(self):
        """DSCLOG's word for it alone, a banner's perhaps, is none: the slot has another save than before, a whole one, at
        once or in a moment."""
        self.tick()
        for slot, was, comes in ((1, False, None), (1, True, None), (2, False, b"GFFI"), (2, True, SAVE), (3, True, None)):
            with self.subTest(slot=slot, was=was, comes=comes):
                if was:
                    self.write(slot)
                for other in range(1, slot):
                    self.write(other)
                self.press(0)
                self.tick()
                self.qs._asked, self.qs.label = (*self.qs._asked[:3], slot, "Quick"), None
                self.qs._before = self.dir, self.qs._stamp(slot)
                self.answer(q.DONE, wrote=False)
                self.assertEqual(self.tick(0.5), [])
                if comes:
                    self.write(slot, data=comes)
                out = self.tick(q.MADE_WAIT)
                if comes == SAVE:
                    self.assertIn(f"(the QUICK page, slot {slot})", out[0])
                else:
                    said = "Quick save: not made. Save again" if comes else \
                        f"Quick save: the game's new save isn't in {self.dir}. Save with F1 to be sure"
                    self.assertEqual((out, self.qs.label), ([said], None))
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

    def lost(self):
        """F5, its save called made and never seen in its slot: the slot, and what is said."""
        self.press(0)
        self.tick()
        slot = int(self.asked()[1][4:6])
        self.answer(q.DONE, wrote=False)
        self.tick()
        return slot, self.tick(q.MADE_WAIT)

    def test_a_save_that_never_comes_into_view(self):
        """Wherever the game saves, one good save there is written over at most: the same slot is asked for until a save is
        seen in it, one that came late among them."""
        self.full()
        self.tick()
        for _ in range(4):
            slot, [line] = self.lost()
            self.assertEqual(slot, 1)
            self.assertIn(f"isn't in {self.dir}", line)
        self.assertEqual([self.f5()[0] for _ in range(3)], [1, 2, 3])
        self.assertEqual(self.lost()[0], 4)
        self.write(4)  # (late)
        self.assertEqual([self.f5()[0] for _ in range(3)], [5, 1, 2])

    def under_way(self, kind=0):
        """F5 pressed (or, KIND 1, an autosave due), and the game writing it."""
        self.full()
        self.tick()
        if kind:
            self.gd.area = 0x2A
            for _ in range(8):
                self.tick()
        else:
            self.press(0)
            self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)
        self.answer(0)
        self.tick(0.1, running=False)

    def test_a_key_pressed_while_the_game_saves(self):
        """It isn't lost (round nine): F9 comes after the save, and F5 after an autosave. F5 after F5 is the save being made."""
        for kind, key, wanted in ((0, 1, q.REQ_LOAD), (1, 1, q.REQ_LOAD), (1, 0, q.REQ_SAVE), (0, 0, 0)):
            with self.subTest(kind=kind, key=key):
                self.tearDown()
                self.setUp()
                self.qs.layout = self.qs.layout._replace(hide_log=False)
                self.under_way(kind)
                self.press(key)
                self.assertEqual(self.tick(0.1, running=False), [])
                self.answer(q.DONE)
                [line] = self.tick(0.1)
                self.assertIn("Autosave" if kind else "Quick save", line)
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), wanted)
                self.assertEqual(self.tick(0.1), [])
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), wanted)  # (once)

    def test_a_key_pressed_as_a_game_is_loaded(self):
        """For the seconds after a load, or once a companion joins: done when they are over. Not once a window has come between."""
        self.full()
        self.tick()
        self.press(0)
        for _ in range(3):
            self.assertEqual((self.tick(loading=True), self.gd.hdr(q.TSR_SAVE_REQ)), ([], 0))
        self.tick()
        self.assertEqual(self.asked()[:2], (q.REQ_SAVE, "SAVQ01.SAV"))
        self.answer(q.DONE)
        self.tick()
        for key, said in ((0, [q.BUSY]), (1, [])):
            self.press(key)
            self.tick(loading=True)
            struct.pack_into("<H", self.gd.guest.m, DS * 16 + q.SCREEN_IS, q.WINDOW_UP)
            self.assertEqual(self.tick(loading=True), said)
            struct.pack_into("<H", self.gd.guest.m, DS * 16 + q.SCREEN_IS, q.ON_MAP)
            self.assertEqual((self.tick(), self.gd.hdr(q.TSR_SAVE_REQ)), ([], 0))

    def test_a_key_pressed_as_the_load_window_comes(self):
        """F9 twice opens it once. F5 then makes no save, and says so."""
        self.full()
        self.tick()
        self.press(1)
        self.tick()
        for key, said in ((1, []), (0, [q.BUSY])):
            self.press(key)
            self.assertEqual(self.tick(0.1), said)
            self.assertEqual(self.qs._held, (False, False))

    def test_a_save_that_is_away_as_the_order_is_noted(self):
        """#1808's like: what keeps a folder in step with another may delete a file and write it anew. It keeps its place."""
        self.full()
        self.tick()
        for _ in q.QUICK_SLOTS:
            self.f5()
        path, away = os.path.join(self.dir, "SAVQ03.SAV"), os.path.join(self.dir, "away")
        real = q.QuickSave._note

        def note(qs, slot):
            os.rename(path, away)
            real(qs, slot)
            os.rename(away, path)
        with mock.patch.object(q.QuickSave, "_note", note):
            self.assertEqual(self.f5()[0], 1)
        self.assertEqual([slot for slot, _ in q.read_order(self.dir)], [6, 7, 8, 9, 10, 2, 3, 4, 5, 1])
        self.assertEqual([self.f5()[0] for _ in range(4)], [2, 3, 4, 5])

    def test_a_save_that_cannot_be_read_back(self):
        """Not told as saved on DSCLOG's word alone, nor taken for a failed one."""
        self.tick()
        self.press(0)
        self.tick()
        self.answer(q.DONE)
        read = open

        def held(name, *mode, **how):
            if str(name).endswith(".SAV"):
                raise PermissionError(13, "held open", name)
            return read(name, *mode, **how)
        with mock.patch("builtins.open", held):
            self.assertEqual(self.tick(), [])
            self.assertEqual((self.tick(q.MADE_WAIT), self.qs.label),
                             (["Quick save: SAVQ01.SAV can't be read, so the Loader can't tell if it was made. Save again"], None))
        self.assertEqual((self.qs._asked, self.qs._failed), (None, {}))

    def full(self):
        for slot in range(1, 11):
            self.write(slot, 1000 + slot)

    def f5(self, answer=q.DONE):
        """F5 pressed: the slot asked for, and what is said."""
        self.press(0)
        out = self.tick()
        if self.gd.hdr(q.TSR_SAVE_REQ) != q.REQ_SAVE:
            return None, out
        slot = int(self.asked()[1][4:6])
        self.answer(answer)
        return slot, self.tick()

    def test_a_slot_that_cannot_be_written(self):
        """The next one is taken: at once where the file is seen to be read-only, or once the game has failed. The save in
        it stays what it was, in its turn. With none to write, that is said."""
        self.full()
        self.tick()
        read = open

        def locked(*names):
            def opened(name, mode="r", *rest, **how):
                if os.path.basename(str(name)) in names and "+" in mode:
                    raise PermissionError(13, "Permission denied", name)
                return read(name, mode, *rest, **how)
            return mock.patch("builtins.open", opened)
        with locked("SAVQ01.SAV"):
            self.assertEqual([self.f5()[0] for _ in range(5)], [2, 3, 4, 5, 2])
        self.full()
        self.assertEqual([self.f5(q.FAILED)[0] for _ in range(3)], [1, 2, 3])
        self.assertEqual(q.newest_slot(self.dir, order=self.qs._known_order(), failed=self.qs._failed[self.dir]), 10)
        self.assertEqual(self.f5()[0], 4)
        self.write(1, 5000)  # (written since: it can be)
        self.assertEqual([self.f5()[0] for _ in range(3)], [5, 4, 1])
        for slot in q.QUICK_SLOTS:
            os.remove(os.path.join(self.dir, q.slot_file(slot)))
        os.mkdir(os.path.join(self.dir, "SAVQ01.SAV"))  # (no save there, and none can be made)
        self.assertEqual([self.f5(q.FAILED)[0], self.f5()[0]], [1, 2])
        os.rmdir(os.path.join(self.dir, "SAVQ01.SAV"))
        self.full()
        self.assertEqual([self.f5(q.FAILED)[0] for _ in range(6)], [1, 2, 3, 4, 5, 1])
        os.remove(os.path.join(self.dir, "SAVQ01.SAV"))
        self.full_quick()
        with locked(*map(q.slot_file, range(2, 6))), mock.patch("dsloader.launch._can_change", return_value=False):
            slot, out = self.f5()
        self.assertIsNone(slot)
        self.assertRegex(out[0], "^Quick save: not made, because the Loader can't write to any of its slots in ")

    @unittest.skipUnless(os.name == "posix", "links")
    def test_a_slot_led_to_a_drive_that_is_off(self):
        """It is no free slot: the save would be out of sight once the drive is back."""
        os.mkdir(os.path.join(self.dir, "drive"))
        os.symlink(os.path.join(self.dir, "drive", "SAVQ01.SAV"), os.path.join(self.dir, "SAVQ01.SAV"))
        self.tick()
        self.assertEqual(self.f5()[0], 2)

    @unittest.skipUnless(os.name == "posix", "links")
    def test_a_slot_that_is_one_file_with_another_save(self):
        """The game writes in place: that save would go too. A slot led to its own save in a synced folder is written."""
        self.full()
        mine, there = os.path.join(self.dir, "SAVE01.SAV"), os.path.join(self.dir, "synced")
        os.mkdir(there)
        self.tick()
        for link, slots in ((os.symlink, (1, 2)), (os.link, (3, 4))):
            slot = os.path.join(self.dir, q.slot_file(slots[0]))
            os.replace(slot, mine)
            link(mine, slot)
            self.assertEqual(self.f5()[0], slots[1])
        os.replace(os.path.join(self.dir, "SAVQ05.SAV"), os.path.join(there, "SAVQ05.SAV"))
        os.symlink(os.path.join(there, "SAVQ05.SAV"), os.path.join(self.dir, "SAVQ05.SAV"))
        self.assertEqual(self.f5()[0], 5)

    def test_dates_that_are_not_needed(self):
        """The order is known: a date that can't be read changes nothing."""
        self.full()
        self.tick()
        for slot in q.QUICK_SLOTS:
            self.f5()
        with mock.patch.object(os.path, "getmtime", side_effect=OSError(5, "Input/output error")):
            self.assertEqual(q.next_slot(self.dir, q.QUICK_SLOTS, order=q.read_order(self.dir)), 1)

    def test_nothing_but_a_failed_save(self):
        """F9 offers it."""
        self.tick()
        self.press(0)
        self.tick()
        self.write(1)
        self.answer(q.FAILED)
        self.tick()
        self.assertEqual(q.newest_slot(self.dir, failed=self.qs._failed[self.dir]), 1)

    def full_quick(self):
        for slot in range(2, 6):
            self.write(slot)

    def test_a_save_made_by_hand_where_one_failed(self):
        """It is another save: F9 offers it, and F5 writes over it last."""
        self.full()
        self.tick()
        self.press(0)
        self.tick()
        self.write(1, 6000)  # (as far as the game came)
        self.answer(q.FAILED)
        self.tick()
        self.assertEqual(q.newest_slot(self.dir, order=self.qs._known_order(), failed=self.qs._failed[self.dir]), 10)
        self.write(1, 7000)
        self.assertEqual(q.newest_slot(self.dir, order=self.qs._known_order(), failed=self.qs._failed[self.dir]), 1)
        self.assertEqual([self.f5()[0] for _ in range(5)], [2, 3, 4, 5, 1])

    def test_the_order_is_kept_for_the_next_loader(self):
        """Whatever the dates are by then; and one made by hand on the QUICK page since, or on another computer, is newer than
        the noted ones."""
        self.full()
        self.tick()
        self.assertEqual([self.f5()[0] for _ in range(7)], [1, 2, 3, 4, 5, 1, 2])
        for slot, stamp in ((1, 9), (2, 8), (3, time.time() + 3600), (4, time.time() + 7200), (5, 70), (8, time.time() + 9000)):
            os.utime(os.path.join(self.dir, q.slot_file(slot)), (stamp, stamp))
        self.qs = q.QuickSave()
        self.tick()
        order = q.read_order(self.dir)
        self.assertEqual([slot for slot, _ in order], [6, 7, 8, 9, 10, 3, 4, 5, 1, 2])
        self.assertEqual(q.newest_slot(self.dir, order=order), 2)
        self.write(4, 5)
        self.assertEqual(q.newest_slot(self.dir, order=order), 4)
        self.assertEqual([self.f5()[0] for _ in range(6)], [3, 5, 1, 2, 4, 3])
        order = q.read_order(self.dir)
        with open(os.path.join(self.dir, q.ORDER), "w", encoding="utf-8") as f:  # (another Loader's since)
            json.dump(order[::-1], f)
        self.assertEqual(self.f5()[0], 3)

    def test_a_note_of_the_order_that_cannot_be_used(self):
        """A damaged one is no empty one (#1808): it is made anew from the order this Loader knows, and one that doesn't know
        it writes over no save. One that can't be written is left, and in an area test none is written, as the saves
        made then don't stay: this Loader still knows its own."""
        self.full()
        self.tick()
        path = os.path.join(self.dir, q.ORDER)
        turn = itertools.cycle(q.QUICK_SLOTS)
        self.assertEqual(self.f5()[0], next(turn))
        for data in (b"{", b"[1, 2]", b"\xff\xfe", b"7", b'[["a", "b"]]', b"[[1e999, 1]]", b"[" * 100000, b"", b"{}", b"\0" * 99):
            for slot in q.QUICK_SLOTS:  # (a clock put back, at that)
                os.utime(os.path.join(self.dir, q.slot_file(slot)), (9000 - slot,) * 2)
            with open(path, "wb") as f:
                f.write(data)
            saves, self.qs = self.qs, q.QuickSave()
            self.tick()
            slot, [line] = self.f5()
            self.assertIsNone(slot)
            self.assertIn(f"not made, because {path} can't be read", line)
            with self.assertRaisesRegex(OSError, "is damaged. .* Delete (that file|it)"):
                q.read_order(self.dir)
            self.qs = saves
            self.tick()
            self.assertEqual(self.f5()[0], next(turn))
            self.assertEqual(len(q.read_order(self.dir)), 10)
        with open(path, "rb") as f:
            before, read = f.read(), open

        def unread(name, *mode, **how):
            if str(name) == path:
                raise OSError(5, "Input/output error", name)
            return read(name, *mode, **how)
        for patch in (mock.patch.object(q.gff, "write_atomic", side_effect=OSError(28, "full")),
                      mock.patch("dsloader.areatest.CURRENT", object()), mock.patch("builtins.open", unread)):
            self.qs = q.QuickSave()
            self.tick()
            self.qs._game_dir = self.dir
            self.qs._known_order()
            with patch:
                slots = [self.f5()[0] for _ in range(6)]
                self.assertEqual((len(set(slots[:5])), slots[5]), (5, slots[0]), patch.attribute)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), before)
            self.assertEqual([self.f5()[0], q.read_order(self.dir)[-2][0]], [slots[1], slots[0]])  # (noted late, all of them)
            self.assertEqual((len(q.read_order(self.dir)), self.qs._to_note), (10, {}))
            with open(path, "wb") as f:
                f.write(before)
        self.qs = q.QuickSave()  # (never read: the oldest isn't known, and a new save never told from an old one)
        self.tick()
        for slot in q.QUICK_SLOTS:
            self.write(slot, 100 * slot)
        with mock.patch("builtins.open", unread):
            slot, [line] = self.f5()
            self.assertIsNone(slot)
            self.assertIn(f"not made, because {path} can't be read", line)
            os.remove(os.path.join(self.dir, "SAVQ03.SAV"))
            self.assertEqual(self.f5()[0], 3)  # (a free slot needs no order)
        self.assertEqual([self.f5()[0], q.read_order(self.dir)[-2][0]], [1, 3])

    def test_a_save_that_cannot_be_read_as_the_order_is_noted(self):
        """A virus scanner on one of the others for a moment: it keeps its place, and doesn't count as the newest."""
        self.full()
        self.tick()
        for _ in q.QUICK_SLOTS:
            self.f5()
        read = open

        def held(name, *mode, **how):
            if str(name).endswith("SAVQ03.SAV") and mode[:1] == ("rb",):
                raise PermissionError(13, "held open", name)
            return read(name, *mode, **how)
        with mock.patch("builtins.open", held):
            self.assertEqual([self.f5()[0], q.newest_slot(self.dir, order=q.read_order(self.dir))], [1, 1])
        self.assertEqual([slot for slot, _ in q.read_order(self.dir)], [6, 7, 8, 9, 10, 2, 3, 4, 5, 1])
        with mock.patch("builtins.open", held):
            self.assertEqual([self.f5()[0], self.f5()[0]], [2, 4])  # (nor is it written over)
        self.assertEqual([self.f5()[0], q.newest_slot(self.dir, order=q.read_order(self.dir))], [3, 3])

    def test_failures_within_one_tick_of_a_drives_clock(self):
        """A save that fails as the last one did, its bytes and date (two seconds on some drives) the same: still the slot
        to write, and no good save goes."""
        self.full()
        self.tick()
        for _ in range(7):
            self.press(0)
            self.tick()
            self.assertEqual(self.asked()[1], "SAVQ01.SAV")
            self.write(1, 5000, SAVE[:-3])
            self.answer(q.FAILED)
            self.tick()
        self.assertEqual(q.next_slot(self.dir, q.QUICK_SLOTS, refused=self.qs._refused.get(self.dir, {})), 1)
        self.assertEqual(self.qs._refused.get(self.dir, {}), {})

    def test_a_note_that_can_be_read_again_only_as_the_save_is_noted(self):
        """The order in it is no guess by dates written over it."""
        self.full()
        self.tick()
        for _ in q.QUICK_SLOTS:
            self.f5()
        for slot in q.QUICK_SLOTS:
            os.utime(os.path.join(self.dir, q.slot_file(slot)), (9000 - slot,) * 2)
        os.remove(os.path.join(self.dir, "SAVQ02.SAV"))
        real, calls = q.read_order, []

        def read(folder):
            calls.append(folder)
            if len(calls) < 3:
                raise OSError(5, "Input/output error")
            return real(folder)
        self.qs = q.QuickSave()
        self.tick()
        with mock.patch.object(q, "read_order", read):
            self.assertEqual(self.f5()[0], 2)
        self.assertEqual([slot for slot, _ in q.read_order(self.dir)], [6, 7, 8, 9, 10, 1, 2, 3, 4, 5])
        self.assertEqual([self.f5()[0], self.f5()[0]], [1, 3])

    def test_the_same_save_made_again_as_the_note_cannot_be_written(self):
        """Its bytes are noted already, further back: it is the newest all the same."""
        self.full()
        self.tick()
        for _ in q.QUICK_SLOTS:
            self.f5()
        path = os.path.join(self.dir, "SAVQ01.SAV")
        with open(path, "rb") as f:
            same = f.read()
        with mock.patch.object(q.gff, "write_atomic", side_effect=OSError(28, "full")):
            self.press(0)
            self.tick()
            self.write(1, 9000, same)
            self.gd.hdr(q.TSR_SAVE_REQ, q.DONE)
            self.assertIn("slot 1", self.tick()[0])
            self.assertEqual(self.f5()[0], 2)

    def test_in_an_area_test_the_order_is_known_and_not_noted(self):
        """Also of saves that were in no note before."""
        self.full()
        self.tick()
        with mock.patch("dsloader.areatest.CURRENT", object()):
            self.assertEqual([self.f5()[0] for _ in range(7)], [1, 2, 3, 4, 5, 1, 2])
            self.assertEqual(q.newest_slot(self.dir, order=self.qs._known_order()), 2)
        self.assertEqual(q.read_order(self.dir), [])

    def test_a_slot_that_takes_nothing_beside_one_that_cannot_be_read(self):
        """The one that can't be read is said, not a full disk."""
        self.full()
        for n in (2, 3, 4, 5):
            os.remove(os.path.join(self.dir, q.slot_file(n)))
        order = [[1, q._saved(1, os.path.join(self.dir, "SAVQ01.SAV")).stamp[1]]]
        read = open

        def held(name, *mode, **how):
            if str(name).endswith("SAVQ01.SAV") and mode[:1] == ("rb",):
                raise PermissionError(13, "held open", name)
            return read(name, *mode, **how)
        with mock.patch("builtins.open", held), mock.patch.object(q, "_writable", return_value=False):
            self.assertEqual(q.next_slot(self.dir, q.QUICK_SLOTS, order=order), q.UNKNOWN_AGE)

    def test_most_of_them_only_in_the_cloud(self):
        """A synced folder without internet: what can't be read now is older, and the newest was written over by each F5
        (round eleven, 11Q2). With two here, the older of them goes."""
        self.full()
        self.tick()
        self.assertEqual([self.f5()[0] for _ in range(2)], [1, 2])
        read = open
        for away, slots in ((3, 4, 5), [1, 2, 1]), ((1, 3, 4, 5), [None, None]):
            def held(name, *mode, **how):
                if str(name).endswith(tuple(map(q.slot_file, away))) and mode[:1] == ("rb",):
                    raise OSError(22, "the cloud file provider is not running", name)
                return read(name, *mode, **how)
            with mock.patch("builtins.open", held):
                for slot in slots:
                    if slot:
                        self.assertEqual(self.f5()[0], slot)
                    else:
                        self.press(0)
                        self.assertEqual(self.tick(), [q.UNREAD_DATE.format("Quick save")])

    def test_a_free_slot_that_fails_takes_no_good_save(self):
        """A full disk: the game can't make the new file, and would cut a good save off in its place."""
        self.full()
        self.tick()
        os.remove(os.path.join(self.dir, "SAVQ04.SAV"))
        self.assertEqual([self.f5(q.FAILED)[0] for _ in range(4)], [4] * 4)

    def test_one_that_failed_but_can_be_read_and_a_loader_started_later(self):
        """That one took it for the newest. Now it comes last at F9, and is the first to be written over."""
        self.full()
        self.tick()
        self.assertEqual([self.f5()[0] for _ in range(3)], [1, 2, 3])
        self.press(0)
        self.tick()
        self.write(4, 9000)
        self.answer(q.FAILED)
        self.tick()
        self.assertEqual(q.read_order(self.dir)[0][0], 4)
        self.qs = q.QuickSave()
        self.answer(0)
        self.tick()
        self.assertEqual(q.newest_slot(self.dir, order=self.qs._known_order()), 3)
        self.assertEqual([self.f5()[0] for _ in range(2)], [4, 5])

    def test_what_a_loader_that_was_stopped_had_asked_for(self):
        """The game took it once another saved game was loaded, and saved that one unasked (round 6, D5)."""
        for asked, left in (q.REQ_SAVE, 0), (q.REQ_LOAD, 0), (0x8000, 0x8000):  # (a script's is not the quick saves')
            self.qs = q.QuickSave()
            self.answer(asked)
            self.tick()
            self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), left)

    def test_a_game_started_again_in_one_dosbox(self):
        """DSCLOG is in the same place, new: it has no keys, and counts from nothing (round 6, D6)."""
        self.tick()
        self.press(0)
        self.tick()
        self.answer(0)
        self.qs._asked = None
        for field, value in (q.TSR_QS_KEYS, q.NO_KEY), (q.TSR_QS_KEYS + 2, q.NO_KEY), (q.TSR_QS_SEQ, 0):
            self.gd.hdr(field, value)
        self.tick()
        self.assertEqual((self.gd.hdr(q.TSR_QS_KEYS), self.gd.hdr(q.TSR_SAVE_REQ)), (q.KEY_SAVE, 0))
        self.assertEqual(self.f5()[0], 1)

    def test_the_saves_folder_gone(self):
        """That is said, not the note of the order blamed."""
        self.full()
        self.tick()
        os.rename(self.dir, self.dir + "-off")
        try:
            self.press(0)
            self.assertEqual(self.tick(), [q.FOLDER_GONE.format("Quick save: not made", self.dir, "save")])
            self.press(1)
            self.assertEqual(self.tick(), [q.FOLDER_GONE.format("Quick load: not done", self.dir, "load")])
        finally:
            os.rename(self.dir + "-off", self.dir)

    def test_autosaves_switched_on_where_the_game_folder_is_not_known(self):
        self.dir, folder = "", self.dir
        self.qs.keys = self.qs.auto = False
        self.assertEqual(self.tick() + self.tick(), [])
        self.qs.auto = True
        self.assertEqual(self.tick() + self.tick(), [q.NO_FOLDER.format("Quick saves and autosaves are")])
        self.dir = folder

    def test_the_game_folder_not_known(self):
        """Nothing is saved or loaded, and the player told once, and at every key; from then on as in a game just joined."""
        self.full()
        self.dir, folder = None, self.dir
        self.tick()
        for key in (0, 1):
            self.press(key)
            self.assertEqual(self.tick(), [])  # (not known yet)
        self.dir = ""
        self.gd.area = 0x2A
        rest = q.NO_FOLDER.format("")[1:]
        self.assertEqual([self.tick() for _ in range(9)], [[f"Quick saves and autosaves are {rest}"]] + [[]] * 8)
        self.press(0)
        self.assertEqual(self.tick(), [f"Quick save is {rest}"])
        self.press(1)
        self.assertEqual(self.tick(), [f"Quick load is {rest}"])
        self.assertEqual(self.asked(), (0, "", ""))
        self.dir = folder
        for _ in range(8):
            self.assertEqual(self.tick(), [])
        self.assertEqual((self.asked()[0], self.f5()[0]), (0, 1))
        self.dir = ""
        self.gd.area = 0x2B
        self.assertEqual([self.tick() for _ in range(3)], [[f"Quick saves and autosaves are {rest}"], [], []])  # (another game: said again)
        self.dir = folder
        for _ in range(8):
            self.tick()
        self.assertNotEqual(self.asked()[0], q.REQ_SAVE)

    def test_saves_brought_from_evenings_in_turns(self):
        """RecompLauncher on Monday and Wednesday, DOSBox on Tuesday: F9 offered Monday's, and F5 went over Tuesday's last
        (round eleven, 11Q1). Each folder's own order stays, whatever the dates in it say."""
        own = os.path.join(self.dir, "own")
        os.mkdir(own)
        for folder, dates in (own, {1: 100, 2: 90, 3: 500}), (self.dir, {4: 300, 5: 200, 6: 310}):
            order = []
            for slot, when in dates.items():
                self.write(slot, when)
                path = os.path.join(self.dir, q.slot_file(slot))
                order.append([slot, q._saved(slot, path).stamp[1]])
                if folder == own:
                    os.rename(path, os.path.join(own, q.slot_file(slot)))
            with open(os.path.join(folder, q.ORDER), "w", encoding="utf-8") as f:
                json.dump(order, f)
        saves = {}
        for slot in (4, 5, 6):
            with open(os.path.join(self.dir, q.slot_file(slot)), "rb") as f:
                saves[q.slot_file(slot)] = f.read(), os.fstat(f.fileno()).st_mtime_ns
        for _ in range(2):
            q.brought(self.dir, own, saves)
            self.assertEqual([slot for slot, _ in q.read_order(own)], [1, 2, 4, 5, 6, 3])

    def test_saves_brought_and_made_wider_keep_their_places(self):
        """Their order goes with them, whatever their dates say, before the saves that are in the new folder already."""
        own = os.path.join(self.dir, "own")
        os.mkdir(own)
        self.full()
        self.tick()
        self.assertEqual([self.f5()[0] for _ in range(7)], [1, 2, 3, 4, 5, 1, 2])
        read = {}
        for slot in q.QUICK_SLOTS + q.AUTO_SLOTS:
            with open(os.path.join(self.dir, q.slot_file(slot)), "rb") as f:
                read[q.slot_file(slot)] = f.read()
        last = read.pop("SAVQ07.SAV")
        saves = {name: (data, 0) for name, data in read.items()}
        with open(os.path.join(own, q.ORDER), "w", encoding="utf-8") as f:
            json.dump([[7, "7"]], f)
        for _ in range(2):  # (a second start that brings them again changes nothing)
            q.brought(self.dir, own, saves)
            self.assertEqual([slot for slot, _ in q.read_order(own)], [6, 8, 9, 10, 3, 4, 5, 1, 2, 7])
        q.brought(self.dir, own, {"SAVE01.SAV": (last, 0), "SAVQ07.SAV": (b"another", 0)})
        self.assertEqual(len(q.read_order(own)), 10)
        wide = read["SAVQ04.SAV"] + b"wider"
        for name, was in (("SAVQ04.SAV", read["SAVQ04.SAV"]), ("SAVE04.SAV", last), ("SAVQ09.SAV", b"not noted")):
            q.rewritten(self.dir, name, was, wide)
        order = q.read_order(self.dir)
        self.assertEqual([slot for slot, _ in order], [6, 7, 8, 9, 10, 3, 4, 4, 5, 1, 2])
        for data in (read["SAVQ04.SAV"], wide):  # (before the save itself is, and after)
            self.write(4, time.time() + 9000, data)
            self.assertEqual(q.newest_slot(self.dir, order=order), 2)

    def test_a_save_deleted_in_the_game(self):
        """Dark Sun Recompiled leaves the game folder's file, and a note in the saves' own folder: its slot is free, and F9
        doesn't offer it."""
        own = os.path.join(self.dir, "own")
        os.mkdir(own)
        self.write(1)
        with open(os.path.join(self.dir, "SAVQ01.SAV"), "rb") as f:
            data = f.read()
        with mock.patch.object(q.namedsaves.ownsaves, "folder", lambda *a: own):
            self.assertEqual((q.newest_slot(self.dir), q.next_slot(self.dir, (1, 2))), (1, 2))
            with open(os.path.join(own, "SAVQ01.SAV.deleted"), "w", encoding="ascii") as f:
                f.write(f"{len(data)} 0 {zlib.crc32(data):08x}")
            self.assertEqual((q.newest_slot(self.dir), q.next_slot(self.dir, (1, 2))), (None, 1))

    def test_a_game_started_again_as_it_saves(self):
        """What the save left there is no good one."""
        self.full()
        self.tick()
        self.press(0)
        self.tick()
        self.write(1, 6000)
        self.answer(0)
        self.tick()
        self.qs.tick(self.gd, HDR + 0x1000, self.dir, False, self.now + 1)
        self.assertEqual(q.newest_slot(self.dir, order=self.qs._known_order(), failed=self.qs._failed[self.dir]), 10)

    def test_rotation(self):
        self.tick()
        for n in range(7):
            self.press(0)
            self.tick()
            slot = int(self.asked()[1][4:6])
            self.assertEqual(slot, n % 5 + 1)
            path = os.path.join(self.dir, q.slot_file(slot))
            with open(path, "wb") as f:
                f.write(SAVE)
            os.utime(path, (1000 + n, 1000 + n))
            self.answer(q.DONE)
            self.tick()

    def test_quick_load(self):
        self.tick()
        self.press(1)
        self.assertEqual(self.tick(), ["Quick load: no quick save or autosave yet"])
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        for slot, stamp in ((2, 500), (7, 900)):
            path = os.path.join(self.dir, q.slot_file(slot))
            with open(path, "wb") as f:
                f.write(SAVE)
            os.utime(path, (stamp, stamp))
        self.gd.guest.write(DS * 16 + 0x1DCF, names := b"SAVE??.SAV\0SAVE%.2d.SAV\0")
        self.press(1)
        self.assertEqual(self.tick(), [])
        self.window_asked()
        self.assertEqual(self.gd.guest.read(DS * 16 + 0x1DCF, 24), names)  # (the page: DSCLOG's, as it opens the window)
        row = struct.unpack("<H", self.gd.guest.read(TAIL_SEG * 16 + SAVE_OFF, 2))[0]
        self.assertEqual(row, 6)  # (slot 7: the newest)
        self.answer(q.DONE)
        self.assertEqual(self.tick(), [])
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

    def window_asked(self):
        """The combat log hidden after F9 (the dice log's part) and the next pass: the LOAD window asked for."""
        self.qs.log_hidden(self.gd)
        self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_LOAD)

    def f9(self):
        with open(os.path.join(self.dir, q.slot_file(1)), "wb") as f:
            f.write(SAVE)
        self.tick()
        self.press(1)
        self.tick()

    def test_the_combat_log_goes_before_the_load_window(self):
        """Off while the map's loop still runs: taken off under the window, the map was drawn over it."""
        self.answer(q.DONE)  # (an old answer, never taken for this one's)
        self.f9()
        self.assertTrue(self.qs.load_up)
        self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)  # (the log not off yet)
        self.qs.log_hidden(self.gd)
        self.tick(running=False)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)  # (nor taken off by a pass of the loop)
        self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_LOAD)
        self.answer(0)  # (the window open, however long)
        for _ in range(3):
            self.tick(q.ANSWER_WAIT, running=False)
            self.assertTrue(self.qs.load_up)
        self.answer(q.DONE)
        self.tick()
        self.assertFalse(self.qs.load_up)

    def test_a_load_window_shut_between_two_looks(self):
        """DSCLOG's answer came after _look_at_load and before _answer: the labels and rings were gone until the next F5 or F9."""
        self.f9()
        self.window_asked()
        self.answer(0)
        looked = self.qs._look_at_load

        def shut(gd):
            looked(gd)
            self.answer(q.DONE)
        with mock.patch.object(self.qs, "_look_at_load", shut):
            self.tick()
        self.assertEqual((self.qs._asked, self.qs.load_up), (None, False))

    def test_a_load_window_never_opened_brings_the_log_back(self):
        for hidden in (False, True):  # (the loop never ran again; the request never taken)
            with self.subTest(hidden=hidden):
                self.f9()
                if hidden:
                    self.window_asked()
                self.tick(q.ANSWER_WAIT + 1, running=False)
                self.assertFalse(self.qs.load_up)
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
                self.tick()
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

    def test_the_sequels_window_is_asked_for_at_once(self):
        """(Its word for the screen changes under the window: the log goes by it.)"""
        self.qs = q.QuickSave(q.SL_LAYOUT._replace(hide_log=False))
        self.f9()
        self.assertFalse(self.qs.load_up)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_LOAD)

    def test_autosave_in_a_new_area(self):
        self.assertEqual(self.tick(), [])  # (the first look: where the party is, no save)
        self.tick(30)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.gd.area = 0x2A
        self.tick()
        self.tick(q.AREA_WAIT - 1.5)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)  # (not yet: the area settling)
        self.tick(2)
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ06.SAV", "Auto 26 Fifthover, 14:20 Arena"))
        self.answer(q.DONE)
        self.assertEqual(self.tick(), ['Autosave: "Auto 26 Fifthover, 14:20 Arena" (the QUICK page, slot 6)'])
        self.assertEqual(self.qs.label, "Autosave")
        self.tick(30)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)  # (once for the area)

    def test_no_autosave_on_the_way(self):
        """The skimmer's crossing is a map the party only passes through: the save waits for the isle."""
        self.tick()
        self.gd.area = 49
        self.tick()
        self.tick(q.AREA_WAIT + 3)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.gd.area = 0x2A
        self.tick()
        self.tick(q.AREA_WAIT)
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ06.SAV", "Auto 26 Fifthover, 14:20 Arena"))

    def test_area_autosave_waits_for_quick_save_key(self):
        self.tick()
        self.gd.area = 0x2A
        self.tick()
        self.press(0)
        self.assertEqual(self.tick(q.AREA_WAIT), [])
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ01.SAV", "Quick - 26 Fifthover, 14:20"))

        self.answer(q.DONE)
        self.assertEqual(self.tick(), ['Quick save: "Quick - 26 Fifthover, 14:20" (the QUICK page, slot 1)'])
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ06.SAV", "Auto 26 Fifthover, 14:20 Arena"))
        self.answer(q.DONE)
        self.assertEqual(self.tick(), ['Autosave: "Auto 26 Fifthover, 14:20 Arena" (the QUICK page, slot 6)'])
        self.tick(30)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

    def test_area_autosave_survives_quick_load_with_no_saves(self):
        self.tick()
        self.gd.area = 0x2A
        self.tick()
        self.press(1)
        self.assertEqual(self.tick(q.AREA_WAIT), ["Quick load: no quick save or autosave yet"])
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

        self.tick()
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ06.SAV", "Auto 26 Fifthover, 14:20 Arena"))

    def test_deferred_area_autosave_waits_in_the_next_area(self):
        self.tick()
        self.gd.area = 0x2A
        self.tick()
        self.press(0)
        self.tick(q.AREA_WAIT)
        self.assertEqual(self.asked()[1], "SAVQ01.SAV")

        self.gd.area = 0x2B
        self.answer(q.DONE)
        self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.tick(q.AREA_WAIT)
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ06.SAV",
                                        q.auto_name(q.region_short(0x2B), self.gd.clock, dots=q.ROW_DOTS)))

    def test_deferred_autosave_after_the_quick_load_window_closes(self):
        for loaded in (False, True):
            with self.subTest(loaded=loaded):
                self.qs = q.QuickSave()
                self.gd.area = 0x29
                self.answer(0)
                self.tick()
                self.gd.area = 0x2A
                self.tick()
                with open(os.path.join(self.dir, q.slot_file(1)), "wb") as save:
                    save.write(SAVE)
                self.press(1)
                self.tick(q.AREA_WAIT)
                self.window_asked()

                self.answer(0)  # (the window up)
                self.tick(running=False)
                self.answer(q.DONE)
                self.tick(running=False)
                self.tick(loading=loaded)
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
                self.tick(q.AREA_WAIT)
                self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0 if loaded else q.REQ_SAVE)

    def test_no_autosave_while_the_map_is_away(self):
        """A talk, a screen or a window up as the party comes in (the main loop not running, or the
        game not on the map): the wait starts when the map is back."""
        self.tick()
        self.gd.area = 0x2A
        for _ in range(10):
            self.tick(running=False)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        struct.pack_into("<H", self.gd.guest.m, DS * 16 + q.SCREEN_IS, 2)
        for _ in range(10):
            self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        struct.pack_into("<H", self.gd.guest.m, DS * 16 + q.SCREEN_IS, q.ON_MAP)
        self.tick()
        self.tick(q.AREA_WAIT)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)

    def test_an_autosave_that_a_window_comes_before(self):
        """Asked for again once the map is back, in a new area and after a fight; not for a game loaded meanwhile."""
        self.tick()
        for area, fight in ((0x2A, False), (0x2A, True)):
            for loads in (False, True):
                for taken in (False, True):  # (the window up as it is asked for, or before DSCLOG has seen it)
                    with self.subTest(area=area, fight=fight, loads=loads, taken=taken):
                        self.qs._auto_at = None
                        self.gd.area = area if fight else self.gd.area + 1
                        self.gd.fight = fight
                        self.tick()
                        self.gd.fight = False
                        ask = self.qs._ask

                        def shut(gd, request, ask=ask, taken=taken):
                            if taken:
                                ask(gd, request)
                            self.screen(q.WINDOW_UP)
                            return taken
                        with mock.patch.object(self.qs, "_ask", shut):
                            for _ in range(6):
                                self.assertEqual(self.tick(), [])
                        self.assertEqual((self.gd.hdr(q.TSR_SAVE_REQ), self.qs._asked), (0, None))
                        for _ in range(3):
                            self.tick(loading=loads)
                        self.screen(q.ON_MAP)
                        for _ in range(6):
                            self.tick()
                        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0 if loads else q.REQ_SAVE)
                        if not loads:
                            self.answer(q.DONE)
                            self.tick()

    def test_no_autosave_again_for_a_game_loaded_since(self):
        """An autosave asked for and not taken as the player loads a game: it isn't made of that one."""
        self.tick()
        self.gd.area = 0x2A
        while self.asked()[0] != q.REQ_SAVE:
            self.tick()
        self.assertEqual(self.tick(loading=True), [])
        self.assertEqual((self.asked()[0], self.qs._asked), (0, None))
        for _ in range(8):
            self.tick()
        self.assertEqual(self.asked()[0], 0)

    def test_no_autosave_for_a_game_loaded_under_a_banner(self):
        self.tick()
        self.qs.run(self.gd, q.REQ_NOTICE)
        self.gd.area = 0x2A
        self.tick(running=False, loading=True)
        self.answer(q.DONE)
        for _ in range(8):
            self.assertEqual(self.tick(), [])
        self.assertNotEqual(self.asked()[0], q.REQ_SAVE)

    def test_no_autosave_for_the_fight_a_load_left(self):
        """A game loaded in the middle of a fight: the fight flag stays up a while after it, and was taken for a
        fight won there ("Auto ... fight" right after F9, 2026-12-27)."""
        self.tick()
        self.gd.fight = True
        self.tick(20)
        for _ in range(3):
            self.tick(loading=True)
        self.tick(2)  # (loaded, the flag still up)
        self.gd.fight = False
        self.tick()
        self.tick(q.FIGHT_WAIT + 1)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        # ... and the next fight has its save
        self.gd.fight = True
        self.tick(5)
        self.gd.fight = False
        self.tick()
        self.tick(q.FIGHT_WAIT + 1)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)

    def test_autosave_for_a_fight_that_starts_as_the_game_loads(self):
        """The flag never seen down: the first round rolled says the fight is a new one."""
        self.tick()
        self.gd.fight = True
        self.tick(loading=True)
        self.qs.fight_begins()
        self.tick(loading=True)
        self.tick(20)
        self.gd.fight = False
        self.tick()
        self.tick(q.FIGHT_WAIT + 1)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)

    def test_no_autosave_for_a_game_loaded(self):
        """A save of another area loaded: the dice log says a game is loading; where it is becomes
        where the party is, with no save."""
        self.tick()
        self.gd.area = 0x2A
        self.tick(loading=True)
        for _ in range(10):
            self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

    def test_autosave_after_a_fight(self):
        self.tick()
        self.gd.fight = True
        self.tick(20)
        self.gd.fight = False
        self.tick()
        self.gd.fight = True  # (the arena's next wave, before the wait is up)
        self.tick(2)
        self.gd.fight = False
        self.tick()
        self.tick(q.FIGHT_WAIT - 1)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.tick(1.5)
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ06.SAV", "Auto 26 Fifthover, 14:20 fight"))
        self.answer(q.DONE)
        self.tick()
        # another fight over within AUTO_GAP of that save: none
        self.gd.fight = True
        self.tick(5)
        self.gd.fight = False
        self.tick()
        self.tick(q.FIGHT_WAIT + 1)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        # ... and one after it
        self.tick(q.AUTO_GAP)
        self.gd.fight = True
        self.tick(5)
        self.gd.fight = False
        self.tick()
        self.tick(q.FIGHT_WAIT + 1)
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)

    def test_fight_autosave_waits_for_save_in_progress(self):
        self.tick()
        self.gd.fight = True
        self.tick()
        self.gd.fight = False
        self.press(0)
        self.tick()
        self.tick(q.FIGHT_WAIT)
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ01.SAV", "Quick - 26 Fifthover, 14:20"))

        self.answer(q.DONE)
        self.tick()
        self.assertEqual(self.asked(), (q.REQ_SAVE, "SAVQ06.SAV", "Auto 26 Fifthover, 14:20 fight"))

    def test_autosave_switched_off(self):
        self.qs.auto = False
        self.tick()
        self.gd.area = 0x2A
        for _ in range(10):
            self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)
        self.press(0)  # (the keys are another switch)
        self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)

    def test_disk_nearly_full(self):
        """No save asked for (the game's "Disk Space Low !!!" box would stop the game for a click):
        a quick save says so each time, an autosave once."""
        self.tick()
        with mock.patch.object(q, "disk_free", return_value=100 * 1024):
            self.press(0)
            self.assertEqual(self.tick(), ["No quick save or autosave: the disk is nearly full (100 KB free)"])
            self.press(0)
            self.assertEqual(len(self.tick()), 1)
            self.gd.area = 0x2A
            self.tick()
            self.assertEqual(self.tick(q.AREA_WAIT), [])  # (said already)
            self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), 0)

    def test_a_new_dsclog_starts_again(self):
        self.tick()
        self.press(0)
        self.tick()
        self.assertEqual(self.gd.hdr(q.TSR_SAVE_REQ), q.REQ_SAVE)
        other = HDR + 0x1000  # (the game started again: the helper elsewhere, its counts from 0)
        struct.pack_into("<H", self.gd.guest.m, other + q.TSR_TAIL_SEG, TAIL_SEG)
        self.assertEqual(self.qs.tick(self.gd, other, self.dir, False, self.now + 1), [])
        self.assertEqual(struct.unpack_from("<H", self.gd.guest.m, other + q.TSR_SAVE_REQ)[0], 0)
        self.assertEqual(struct.unpack_from("<HH", self.gd.guest.m, other + q.TSR_QS_KEYS), (q.KEY_SAVE, q.KEY_LOAD))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(unittest.TestCase):
    """DSCLOG's QS_KEY and SAVE_TICK."""

    SAVE = ((GAME_DS - 0x4356 + 0x4242) & 0xFFFF, 0x0089)
    LOADW = ((GAME_DS - 0x4356 + 0x428A) & 0xFFFF, 0x0020)
    SCRIPT = ((GAME_DS - 0x4356 + 0x043D) & 0xFFFF, 0x0001)
    NOTICE = ((GAME_DS - 0x4356 + 0x41B4) & 0xFFFF, 0x0020)
    FIGHT = ((GAME_DS - (0x4356 - 0x377E)) & 0xFFFF) * 16 + 0x19

    def setUp(self):
        self.scene = scene = Scene()
        scene.word("pointer_ds", GAME_DS)
        scene.mu.mem_write(GAME_DS * 16 + q.SCREEN_IS, struct.pack("<H", q.ON_MAP))
        self.hdr = scene.sym["hdr"]
        self.calls = []
        self.result = 1
        mu = scene.mu
        mu.mem_write((GAME_DS - 0x4356 + 0x191F) * 16 + 0x281, b"\xcb")  # (the view drawn again: WAY_CLEAR)
        for name, (seg, off) in (("save", self.SAVE), ("load", self.LOADW), ("script", self.SCRIPT), ("notice", self.NOTICE)):
            mu.mem_write(seg * 16 + off, b"\xcb")  # RETF
            mu.hook_add(UC_HOOK_CODE, lambda uc, *_, n=name: self.called(uc, n), begin=seg * 16 + off, end=seg * 16 + off)

    def called(self, uc, name):
        sp = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_SP)
        args = struct.unpack("<HHHH", uc.mem_read(sp + 4, 8))
        text = lambda off, seg: bytes(uc.mem_read(seg * 16 + off, 64)).split(b"\0")[0]
        self.calls.append((name, text(*args[:2]), text(*args[2:])) if name == "save" else (name, *args[:3]) if name == "script"
                          else (name, text(*args[:2])) if name == "notice" else (name,))
        self.during = self.req()  # (SAVE_REQ while the game's routine runs)
        uc.reg_write(r.UC_X86_REG_AX, self.result)
        uc.reg_write(r.UC_X86_REG_BX, 0xDEAD)  # (the game's routines keep neither BX nor ES)
        uc.reg_write(r.UC_X86_REG_ES, 0xBEEF)
        self.ran_in = uc.reg_read(r.UC_X86_REG_GS)  # (GS under the game's routine: DSCLOG's segment, SAVE_FAR's)
        uc.reg_write(r.UC_X86_REG_GS, 0x6666)  # (... and nothing says the game, or a handler under it, keeps GS)

    def field(self, field, n=2):
        return bytes(self.scene.mu.mem_read(TSR * 16 + self.hdr + field, n))

    def req(self, value=None):
        if value is not None:
            self.scene.mu.mem_write(TSR * 16 + self.hdr + q.TSR_SAVE_REQ, struct.pack("<H", value))
        return struct.unpack("<H", self.field(q.TSR_SAVE_REQ))[0]

    def write_text(self, file, name):
        tail, off = struct.unpack("<H", self.field(q.TSR_TAIL_SEG))[0], struct.unpack("<H", self.field(q.TSR_SAVE_OFF))[0]
        self.scene.mu.mem_write(tail * 16 + off, file.ljust(q.SAVE_FILE, b"\0") + name.ljust(q.SAVE_NAME, b"\0"))

    def tick(self):
        self.scene.call("save_tick", esi=0x1111, edi=0x2222, gs=0x7777)
        mu = self.scene.mu
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_DS, r.UC_X86_REG_SP,
                                                   r.UC_X86_REG_GS)],
                         [0x1111, 0x2222, GAME_DS, 0x7F2, 0x7777])  # (GS the caller's again: TAIL_CALL)

    def test_the_work_is_in_the_tail(self):
        """SAVE_TICK in the segment is a test and a call: its work (SAVE_FAR) and TINT_PASS's
        (TINT_FAR) are code in the tail, past the segment's 64 KB, run through TAIL_CALL with GS
        DSCLOG's segment; the answer is written to DSCLOG's SAVE_REQ though the game's routine
        changed GS."""
        import test_header_offsets
        sym = test_header_offsets.symbols()
        tail_paras = struct.unpack_from("<H", self.scene.image, self.hdr + 1836)[0]
        tail_len = len(self.scene.image) - tail_paras * 16
        for name in ("save_far", "tint_far"):
            self.assertLess(sym[name], tail_len, name)  # (an offset in the tail)
            self.assertEqual(self.scene.sym[name], tail_paras * 16 + sym[name])  # (its place in the image: the tail)
        self.assertEqual(tail_len % 16, 0)  # (KEPT_PARAS counts whole paragraphs: the code's end is kept)
        self.assertLess(self.scene.sym["tail_call"] - self.scene.sym["save_tick"], 0x20)  # (the stub is short)
        self.write_text(b"SAVQ01.SAV", b"x")
        self.req(q.REQ_SAVE)
        self.tick()
        self.assertEqual(self.ran_in, TSR)
        self.assertEqual(self.req(), q.DONE)

    def test_header(self):
        """The fields where quicksave.py reads them; no key until the Loader sets them; SAVE_TEXT
        in the tail with room for the file and the name."""
        self.assertEqual(self.field(q.TSR_QS_KEYS, 12)[:10], struct.pack("<HHHHH", 0xFFFF, 0xFFFF, 0, 0, 0))
        tail = self.scene.image[struct.unpack_from("<H", self.scene.image, self.hdr + 1836)[0] * 16:]
        off, = struct.unpack("<H", self.field(q.TSR_SAVE_OFF))
        self.assertEqual(tail[off:off + q.SAVE_FILE + q.SAVE_NAME], bytes(q.SAVE_FILE + q.SAVE_NAME))
        self.assertLessEqual(off + q.SAVE_FILE + q.SAVE_NAME, len(tail))

    def test_nothing_asked(self):
        for value in (0, q.DONE, q.FAILED, q.IN_FIGHT):  # (none, or an answer the Loader hasn't read)
            self.req(value)
            self.tick()
            self.assertEqual((self.req(), self.calls), (value, []))

    def test_a_script(self):
        """Any number past the answers is a script's, run from its first byte (travel.py), in the tail as the saves."""
        for number in (300, 345):
            self.req(number)
            self.tick()
            self.assertEqual((self.calls.pop(), self.during, self.req()), (("script", number, 0, 1), 0, q.DONE))
            self.tick()
            self.assertEqual(self.calls, [])  # (once)

    def words(self, text=None):
        """The banner's words (WAY_TEXT)."""
        at = struct.unpack("<H", self.field(q.TSR_TAIL_SEG))[0] * 16 + struct.unpack("<H", self.field(q.TSR_SAVE_OFF))[0] - q.WAY_SIZE
        if text is not None:
            self.scene.mu.mem_write(at, text.ljust(q.WAY_SIZE, b"\0"))
        return bytes(self.scene.mu.mem_read(at, q.WAY_SIZE)).split(b"\0")[0]

    def test_a_notice(self):
        """The game's banner with the Loader's words, two seconds of the BIOS clock (over its midnight too: 0 after
        1800AFh), once."""
        mu, looks = self.scene.mu, []

        def ticking(uc, *_):
            looks.append(1)
            uc.mem_write(0x46C, struct.pack("<I", (0x1800AF + len(looks)) % 0x1800B0))
        self.addCleanup(mu.hook_del, mu.hook_add(UC_HOOK_MEM_READ, ticking, begin=0x46C, end=0x46D))
        self.words(b"YOU HAVE BEEN WAYLAID!")
        for _ in range(2):
            self.req(q.REQ_NOTICE)
            self.tick()
            self.assertEqual((self.calls, self.during, self.req()), ([("notice", b"YOU HAVE BEEN WAYLAID!")], 0, q.DONE))
        self.assertGreaterEqual(len(looks), 36)

    def test_the_game_held(self):
        """Under a page of the Loader's: the map's main loop stands still until the Loader writes in SAVE_REQ, or is gone;
        the game's clock, which its timer moves, is back where it was."""
        mu, clock = self.scene.mu, 0x9000
        beat = TSR * 16 + self.scene.sym["loader_beat"]
        mu.mem_write(GAME_DS * 16 + 0x9B72, struct.pack("<HH", clock, 0x0040))
        for gone in (False, True):
            with self.subTest(gone=gone):
                ticks = [0]

                def ticking(uc, *_):
                    ticks[0] += 1
                    uc.mem_write(0x46C, struct.pack("<H", 5000 + ticks[0]))
                    uc.mem_write(0x400 + clock, struct.pack("<I", 777000 + ticks[0]))
                    if not gone:
                        uc.mem_write(beat, struct.pack("<H", 5000 + ticks[0]))
                        if ticks[0] == 300:
                            self.req(q.DONE)
                mu.mem_write(beat, struct.pack("<H", 5000))
                mu.mem_write(0x400 + clock, struct.pack("<I", 777000))
                hook = mu.hook_add(UC_HOOK_MEM_READ, ticking, begin=0x46C, end=0x46C)
                self.req(q.REQ_HOLD)
                self.tick()
                mu.hook_del(hook)
                self.assertEqual((ticks[0], self.req(), self.calls), (91 if gone else 300, q.DONE, []))
                self.assertEqual(struct.unpack("<I", mu.mem_read(0x400 + clock, 4))[0], 777000)

    def test_the_banner_as_a_fight_starts(self):
        """Before a fight's first round (ACID_ROUND), once, and the way back is where the overlay manager says the game's
        code is by then."""
        mu = self.scene.mu
        clock = [0]

        def ticking(uc, *_):
            clock[0] += 1
            uc.mem_write(0x46C, struct.pack("<H", clock[0]))
        self.addCleanup(mu.hook_del, mu.hook_add(UC_HOOK_MEM_READ, ticking, begin=0x46C, end=0x46D))

        panel = TSR * 16 + self.scene.sym["panel_shown"]

        def moved(uc, *_):
            frame = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_BP)
            self.assertEqual(struct.unpack("<HH", uc.mem_read(frame + 2, 4)), (0x10, 0x3F80))
            self.assertEqual(bytes(uc.mem_read(panel, 1)), b"\0")  # (the log's panel off the view: not over the banner)
            uc.mem_write(frame + 2, struct.pack("<HH", 0x10, 0x3F90))
        seg, off = self.NOTICE
        self.addCleanup(mu.hook_del, mu.hook_add(UC_HOOK_CODE, moved, begin=seg * 16 + off, end=seg * 16 + off))
        for text, first, back in ((b"", 1, 0x3F80), (b"HO!", 0, 0x3F80), (b"HO!".ljust(q.WAY_AREA, b"\0") + b"\7", 1, 0x3F80),
                                  (b"HO!", 1, 0x3F90), (None, 1, 0x3F80)):
            with self.subTest(text=text, first=first):
                self.calls.clear()
                mu.mem_write(panel, b"\1")
                said = [("notice", self.words(text))] if back == 0x3F90 else []
                mu.mem_write(GAME_DS * 16 + 0x55A, struct.pack("<H", first))
                mu.mem_write(SS * 16 + 0x700, struct.pack("<HHH", 0x10, 0x3F80, 2))
                for name, value in dict(CS=TSR, DS=GAME_DS, SS=SS, SP=0x700, BP=0x900, GS=0x7777).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + name), value)
                mu.emu_start(TSR * 16 + self.scene.sym["acid_round"], back * 16 + 0x10, count=1_000_000)
                self.assertEqual((mu.reg_read(r.UC_X86_REG_CS), mu.reg_read(r.UC_X86_REG_SP), self.calls), (back, 0x706, said))
                self.assertEqual(bytes(mu.mem_read(panel, 1)), b"\0" if said else b"\1")

    def test_save(self):
        self.write_text(b"C:\\DS\\SAVQ03.SAV", b"Quick - 26 Fifthover, 14:20")
        self.req(q.REQ_SAVE)
        self.tick()
        self.assertEqual(self.calls, [("save", b"C:\\DS\\SAVQ03.SAV", b"Quick - 26 Fifthover, 14:20")])
        self.assertEqual((self.during, self.req()), (0, q.DONE))  # (0 while the game's routine ran)
        self.tick()
        self.assertEqual(len(self.calls), 1)  # (once)

    def test_save_failed(self):
        self.result = 0
        self.req(q.REQ_SAVE)
        self.tick()
        self.assertEqual((len(self.calls), self.req()), (1, q.FAILED))

    def test_no_save_in_a_fight(self):
        self.scene.mu.mem_write(self.FIGHT, struct.pack("<H", 1))
        self.req(q.REQ_SAVE)
        self.tick()
        self.assertEqual((self.calls, self.req()), ([], q.IN_FIGHT))

    def test_load_window(self):
        self.scene.mu.mem_write(self.FIGHT, struct.pack("<H", 1))  # (the game lets a game be loaded in a fight)
        self.req(q.REQ_LOAD)
        self.tick()
        self.assertEqual((self.calls, self.during, self.req()), ([("load",)], 0, q.DONE))

    def window(self, letter=None, row=0, screen=None):
        """The save window's page (in both of the game's names) and its row, as they are, or made so."""
        mu, chosen = self.scene.mu, (GAME_DS - 0x4356 + 0x3BA7) * 16 + 0x4E4
        names = [GAME_DS * 16 + at + 3 for at in (0x1DCF, 0x1DDA)]
        if letter is not None:
            for at in names:
                mu.mem_write(at, letter)
            mu.mem_write(chosen, struct.pack("<H", row))
        if screen is not None:
            mu.mem_write(GAME_DS * 16 + q.SCREEN_IS, struct.pack("<H", screen))
        return b"".join(bytes(mu.mem_read(at, 1)) for at in names), struct.unpack("<H", mu.mem_read(chosen, 2))[0]

    def test_the_page_and_row_after_a_quick_load(self):
        """F9's window opens on QUICK and its row, and the next one, once that has shut, where the last was: an ordinary
        save went to the quick save's row of page 1. Whatever was asked, or the QUICK button pressed."""
        for page, row in ((b"E", 0), (b"C", 4)):
            self.window(page, row, screen=1)
            self.tick()
            self.write_text(struct.pack("<H", 6), b"")
            self.req(q.REQ_LOAD)
            self.tick()
            self.assertEqual(self.window(), (b"QQ", 6))
            self.req(0)
            self.window(screen=2)  # (a window up)
            self.tick()
            self.assertEqual(self.window(), (b"QQ", 6))
            self.window(screen=1)
            self.tick()
            self.assertEqual(self.window(), (page * 2, row))
            self.window(b"Q", 9)
            self.tick()
            self.assertEqual(self.window(), (page * 2, row))

    def key(self, key, age=0, loader=0, loop=1):
        """QS_KEY for KEY, the map's main loop last run AGE BIOS ticks ago, the game's own word that it runs LOOP (0: a window
        up), and the Loader last there LOADER ago: (CF, AX, the two counts)."""
        scene = self.scene
        scene.mu.mem_write(GAME_DS * 16 + 0x0BB6, struct.pack("<H", loop))  # (LOOP_ON)
        scene.word("stats_stamp", (TICK - loader) & 0xFFFF)
        scene.word("map_tick", TICK - age)
        scene.call("qs_key", eax=key, ebx=0x3333, es=0x4444)
        mu = scene.mu
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_BX, r.UC_X86_REG_ES)], [0x3333, 0x4444])
        return (mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, mu.reg_read(r.UC_X86_REG_AX),
                struct.unpack("<HH", self.field(q.TSR_QS_SEQ, 4)))

    def test_keys(self):
        self.assertEqual(self.key(q.KEY_SAVE), (0, q.KEY_SAVE, (0, 0)))  # (no keys set: the game's)
        self.scene.mu.mem_write(TSR * 16 + self.hdr + q.TSR_QS_KEYS, struct.pack("<HH", q.KEY_SAVE, q.KEY_LOAD))
        self.assertEqual(self.key(q.KEY_SAVE), (1, q.KEY_SAVE, (1, 0)))
        self.assertEqual(self.key(q.KEY_LOAD, age=2), (1, q.KEY_LOAD, (1, 1)))
        self.assertEqual(self.key(q.KEY_SAVE), (1, q.KEY_SAVE, (2, 1)))
        self.assertEqual(self.key(0x4000), (0, 0x4000, (2, 1)))  # (F6: the game's)
        # a window, a talk or a menu up, even within the tick it opened: the game's keys
        self.assertEqual(self.key(q.KEY_SAVE, loop=0), (0, q.KEY_SAVE, (2, 1)))
        self.assertEqual(self.key(q.KEY_LOAD, age=40, loop=0), (0, q.KEY_LOAD, (2, 1)))
        # the Loader closed while the game is played on: the game's again
        self.assertEqual(self.key(q.KEY_SAVE, loader=200), (0, q.KEY_SAVE, (2, 1)))
        # the loop stands still while the game saves: kept for the Loader, until the loop's next pass
        self.write_text(b"SAVQ01.SAV", b"x")
        self.req(q.REQ_SAVE)
        self.tick()
        self.assertEqual(self.key(q.KEY_LOAD, age=40, loop=0), (1, q.KEY_LOAD, (2, 2)))
        self.scene.call("panel_tick")
        self.assertEqual(self.key(q.KEY_SAVE, age=40, loop=0), (0, q.KEY_SAVE, (2, 2)))
        # the map on show, its loop slow (#1915: the sound effects switched, and no save): taken all the same
        self.assertEqual(self.key(q.KEY_SAVE, age=40), (1, q.KEY_SAVE, (3, 2)))

    def test_our_key_takes_them(self):
        """Through OUR_KEY (INT 16h's): taken from the game (CF), and the other keys as before."""
        scene = self.scene
        scene.mu.mem_write(TSR * 16 + self.hdr + q.TSR_QS_KEYS, struct.pack("<HH", q.KEY_SAVE, q.KEY_LOAD))
        scene.word("map_tick", TICK)
        scene.word("stats_stamp", TICK)
        scene.mu.mem_write(GAME_DS * 16 + 0x0BB6, struct.pack("<H", 1))  # (LOOP_ON: the map on show)
        scene.call("our_key", eax=q.KEY_SAVE)
        self.assertEqual(scene.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, 1)
        scene.call("our_key", eax=0x1E61)  # a
        self.assertEqual(scene.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, 0)
        self.assertEqual(struct.unpack("<HH", self.field(q.TSR_QS_SEQ, 4)), (1, 0))

    def test_tab_and_enter_however_slow_the_map(self):
        """Tab and Enter in a fight are the Loader's by the game's own word that nothing is over the map, not by how long ago
        its loop ran: with the computer busy Enter went to the game, which does nothing with it (#1946)."""
        scene, seqs = self.scene, []
        scene.word("pointer_ds", GAME_DS)
        scene.word("target_on", 1)
        scene.word("hit_target", 9)
        for age, loop, taken in ((0, 1, 1), (2, 1, 1), (3, 1, 1), (40, 1, 1), (0, 0, 0), (40, 0, 0)):
            scene.word("map_tick", TICK - age)
            scene.mu.mem_write(GAME_DS * 16 + 0x0BB6, struct.pack("<H", loop))  # (LOOP_ON)
            for key, count in ((0x0F09, "tab_seq"), (0x0F00, "back_seq"), (0x1C0D, "attack_seq"), (0xE00D, "attack_seq")):
                with self.subTest(age=age, loop=loop, key=hex(key)):
                    scene.word(count, 0)
                    scene.call("our_key", eax=key)
                    self.assertEqual(scene.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, taken)
                    self.assertEqual(struct.unpack("<H", scene.mu.mem_read(TSR * 16 + scene.sym[count], 2))[0], taken)

    def test_our_key_takes_all_while_spells_are_picked(self):
        """The mod's CHOOSE A SPELL at DONE (PICK_CAP set): Escape lost the new character."""
        scene = self.scene
        for cap in (1, 2, 0):
            scene.put("pick_cap", bytes((cap,)))
            for key in (0x011B, 0x1265, 0x1E61, 0x1474):  # Escape, e, a, t
                scene.call("our_key", eax=key)
                self.assertEqual(scene.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, 1 if cap else 0, (cap, hex(key)))
        from test_ravloot import window_list
        scene.word("pointer_ds", GAME_DS)
        listed = window_list(scene.mu, GAME_DS * 16 + 0xA12F)
        def pressed(x, y, events=2):
            scene.call("pick_mouse", eax=events, ecx=x, edx=y)
            return scene.mu.reg_read(r.UC_X86_REG_AX)
        for ids, up in (((), 0), ((3011,), 0), ((17500, 3011), 1), ((9, 17501, 3011), 1), ((3021,), 1), ((3090,), 1), ((17503,), 0)):
            listed(*ids)
            scene.call("our_key", eax=0x011B)
            self.assertEqual(scene.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, up, ids)
            self.assertEqual([pressed(294, 183), pressed(294, 161, 8), pressed(82, 42), pressed(238, 100)],
                             [0, 0, 0, 0] if up else [2, 8, 2, 2], ids)
            self.assertEqual([pressed(294, 183, 5), pressed(294, 183, 5)], [1 if up else 5, 5], ids)  # (its release)
            self.assertEqual([pressed(82, 43), pressed(237, 154, 8), pressed(294, 183, 0x14)], [2, 8, 0x14], ids)
        listed()
        scene.call("our_key", eax=0xFFFF)  # (MAP_KEY's dropped O)
        self.assertEqual(scene.mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, 1)

    def test_a_click_waiting_before_the_picks_is_dropped(self):
        """PICK_PURGE: a quick second click on DONE, waiting in the game's queue, and a key made nothing."""
        from test_ravloot import purged_queue
        sym = self.scene.sym
        self.assertEqual(purged_queue(self.scene.mu, TSR + sym["TAIL_PARAS"],
                                      sym["pick_purge"] - sym["TAIL_PARAS"] * 16, GAME_DS, 0x3CDA), [4, 1, 0, 0, 0])


class WindowOpenedInAPassTests(unittest.TestCase):
    """F9's window opens inside a pass of the map's main loop. The rest of that pass drew the map over it (the party
    walking, 7 windows of 8 in the sequel), so PROBE_SCROLL leaves the loop where the game's own test does."""

    def test_the_way_out_is_the_games_own(self):
        import re
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for source, folder in (("dsclog.asm", "DSUN_SL"), ("dsclog2.asm", "DSUN_WOTR")):
            with self.subTest(source), open(os.path.join(here, "dos", source), encoding="latin-1") as f:
                text = f.read()
                on, asked, out = (int(re.search(rf"^{name} +equ +(0x\w+)", text, re.M)[1], 16)
                                  for name in ("LOOP_ON", "LOOP_ASKED", "LOOP_OUT"))
                self.assertIn("cmp word [LOOP_ON], 0", text)
                if not os.environ.get(folder):
                    self.skipTest("needs the games")
                with open(os.path.join(os.environ[folder], "DSUN.EXE"), "rb") as exe:
                    code = exe.read()
                self.assertEqual(code[asked - 5], 0x9A)  # (the call PROBE_SCROLL replaces, a far one)
                # cmp word [LOOP_ON],0 / jnz over / jmp LOOP_OUT, shortly before it
                test = b"\x83\x3e" + struct.pack("<H", on) + b"\x00\x75\x03\xe9"
                at = code.index(test, asked - 0x60, asked) + len(test)
                self.assertEqual(at + 2 + struct.unpack_from("<h", code, at)[0], out)


if __name__ == "__main__":
    unittest.main()
