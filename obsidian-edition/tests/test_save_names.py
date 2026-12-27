"""Names on disk and the Loader's autosave requests, with both games' memory layouts."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import test_quicksave as sl
import test_ravquicksave as rav
from test_namedsaves import save
from dsloader import gff, namedsaves, quicksave as q


class SaveNames(unittest.TestCase):
    def test_long_names_stay_in_their_slots(self):
        for sequel in (False, True):
            with self.subTest(sequel=sequel), tempfile.TemporaryDirectory() as folder:
                original = {}
                for slot in range(1, 11):
                    name = ("Café " + "W" * 35) if slot <= 2 else "Auto - 15 Macro, 22:49 - Buried temple"
                    chunks = gff.read_gff(rav.save_file("x") if sequel else save("x"))
                    chunks[namedsaves.NAME_CHUNK] = name.encode("cp437").ljust(45, b"\0")
                    chunks["TEST", 1] = bytes([slot])
                    path = Path(folder, namedsaves.slot_file(1, slot))
                    original[path] = rav.gff_file(chunks)
                    path.write_bytes(original[path])
                for path, data in original.items():
                    slot = int(path.stem[-2:])
                    self.assertEqual(namedsaves.slot_name(folder, 1, slot, sequel),
                                     "Café " + "W" * 35 if slot <= 2 else "Auto - 15 Macro, 22:49 - Buried temple")
                    self.assertEqual(path.read_bytes(), data)

    def test_only_complete_words(self):
        for layout, sequel in ((q.SL_LAYOUT, False), (rav.LAY, True)):
            clock = 14 * 3600 + 49 * 60  # 22:49 on the opening day
            for area, expected in (("Buried temple", "Buried temple"), ("Café " + "é" * 30, "Café")):
                self.assertEqual(q.auto_name(area, clock, layout.name_most, layout.name_dots, sequel),
                                 "Auto 15, 22:49 " + expected)
            for area in ("Buried temple", "Café " + "é" * 30, "é" * 40, "Café " + "W" * 18):
                with self.subTest(area=area, sequel=sequel):
                    name = q.auto_name(area, None, layout.name_most, layout.name_dots, sequel)
                    self.assertIn(name, ("Auto", "Auto " + area.split()[0], "Auto " + area))
                    self.assertLessEqual(len(name), layout.name_most)
                    if layout.name_dots:
                        self.assertLessEqual(q.row_dots(name), layout.name_dots)
            self.assertEqual(q.auto_name("Buried temple", None, 17, sequel=sequel), "Auto Buried")

    @patch.object(q, "TAKE_WATCH", 0)
    def test_round_one_around_a_load(self):
        for game, layout, sequel in ((sl, q.SL_LAYOUT, False), (rav, rav.LAY, True)):
            for when in ("before check", "after check", "short fight", "lost fight", "lost at once",
                         "lost under banner", "no fight"):
                with self.subTest(sequel=sequel, when=when), tempfile.TemporaryDirectory() as folder:
                    gd, qs = game.Game(), q.QuickSave(layout, sequel)
                    make = rav.save_file if sequel else save
                    old = {Path(folder, name): make("Keep") for name in
                           (namedsaves.slot_file(1, 1), q.slot_file(1), q.slot_file(6))}
                    for path, data in old.items():
                        path.write_bytes(data)

                    def tick(loading=False, running=True):
                        if running:
                            gd.hdr(layout.main_ticks, gd.hdr(layout.main_ticks) + 1)
                        qs.tick(gd, game.HDR, folder, loading, tick.now)
                        tick.now += 1
                        return gd.hdr(layout.req)

                    tick.now = 100
                    tick()
                    gd.fight = when != "no fight"
                    if when in ("lost fight", "before check"):
                        qs.fight_begins()
                    if when == "lost fight":
                        tick()  # round one already seen in the abandoned game
                    tick(loading=True)
                    if when in ("after check", "short fight", "lost at once", "lost under banner"):
                        qs.fight_begins()
                    tick(loading=True)
                    if when in ("lost at once", "lost under banner"):
                        if when == "lost under banner":
                            qs.run(gd, q.REQ_NOTICE)
                        screen = gd.ds * 16 + layout.screen_is
                        gd.guest.m[screen] = q.AT_TITLE
                        tick(loading=True)
                        if when == "lost under banner":
                            qs.take_back(gd)
                        gd.guest.m[screen] = q.ON_MAP
                        tick(loading=True)
                    if when == "short fight":
                        gd.fight = False
                    self.assertEqual(tick(running=False), 0)
                    self.assertEqual(tick(), 0)
                    gd.fight = False
                    tick()
                    tick.now += q.FIGHT_WAIT + 1
                    expected = when in ("before check", "after check", "short fight")
                    self.assertEqual(tick(), q.REQ_SAVE if expected else 0)
                    if expected:
                        self.assertEqual(qs._asked[3], 7)
                    self.assertEqual({path: path.read_bytes() for path in old}, old)

    @patch.object(q, "TAKE_WATCH", 0)
    def test_loaded_area_arrives_late(self):
        for game, layout, sequel in ((sl, q.SL_LAYOUT, False), (rav, rav.LAY, True)):
            with self.subTest(sequel=sequel), tempfile.TemporaryDirectory() as folder:
                gd, qs = game.Game(), q.QuickSave(layout, sequel)
                make = rav.save_file if sequel else save

                def area_name(area):
                    return q.auto_name(layout.region_name(area), gd.clock, layout.name_most, layout.name_dots, sequel)

                name = area_name(gd.area)
                next_name = area_name(gd.area + 1)
                names = {8: next_name, 9: name, 10: name}
                for slot in range(1, 11):
                    Path(folder, namedsaves.slot_file(1, slot)).write_bytes(make(name))
                    Path(folder, q.slot_file(slot)).write_bytes(make(names.get(slot, str(slot))))
                before = {p: p.read_bytes() for p in Path(folder).iterdir()}

                def tick(loading=False, running=True):
                    if running:
                        gd.hdr(layout.main_ticks, gd.hdr(layout.main_ticks) + 1)
                    qs.tick(gd, game.HDR, folder, loading, tick.now)
                    tick.now += q.AREA_WAIT + 1
                    return gd.hdr(layout.req)

                tick.now = 100
                tick()
                for attempt in range(6):
                    gd.fight = attempt % 2 == 1  # both an ordinary load and a lost fight
                    tick()
                    gd.area += 1
                    tick(loading=True, running=False)
                    tick(running=False)
                    gd.area -= 1
                    tick()
                    gd.fight = False
                    self.assertEqual(tick(), 0)
                    self.assertEqual(tick(), 0)
                self.assertEqual({p: p.read_bytes() for p in Path(folder).iterdir()}, before)
                gd.area += 1
                self.assertEqual(tick(), 0)
                self.assertEqual(tick(), q.REQ_SAVE)
                self.assertIn(qs._asked[3], q.AUTO_SLOTS)
                self.assertEqual(qs._asked[4], next_name)  # a real arrival, even with a matching name

    @patch.object(q, "TAKE_WATCH", 0)
    def test_unseen_autosave_retry_protects_a_linked_player_save(self):
        for game, layout, sequel in ((sl, q.SL_LAYOUT, False), (rav, rav.LAY, True)):
            with self.subTest(sequel=sequel), tempfile.TemporaryDirectory() as folder:
                gd, qs = game.Game(), q.QuickSave(layout, sequel)
                make = rav.save_file if sequel else save
                for slot in range(1, 11):
                    path = Path(folder, q.slot_file(slot))
                    path.write_bytes(make(str(slot)))
                    os.utime(path, (1000 + slot, 1000 + slot))

                def tick(now):
                    gd.hdr(layout.main_ticks, gd.hdr(layout.main_ticks) + 1)
                    return qs.tick(gd, game.HDR, folder, False, now)

                tick(100)
                gd.area += 1
                tick(101)
                tick(110)
                self.assertEqual(qs._asked[3], 6)
                gd.hdr(layout.req, q.DONE)  # reported saved, but the file did not change
                tick(111)
                self.assertTrue(tick(111 + q.MADE_WAIT))
                # Linking leaves the file's date and contents unchanged.
                mine = Path(folder, namedsaves.slot_file(1, 1))
                os.link(Path(folder, q.slot_file(6)), mine)
                gd.area += 1
                tick(200)
                tick(210)
                self.assertEqual(gd.hdr(layout.req), 0)
                self.assertEqual(mine.read_bytes(), make("6"))
