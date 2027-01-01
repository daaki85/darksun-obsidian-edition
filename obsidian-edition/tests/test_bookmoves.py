"""How far people and creatures walk by the books (bookmoves.py): the records, the party's mending in both games'
layouts, and the sequel's worn things that add to movement or take from it."""

import os
import struct
import sys
import unittest

TESTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TESTS))
sys.path.insert(0, TESTS)

from dsloader import bookmoves, dataitems, game, ravager, ravlog  # noqa: E402
import test_savemend as made  # noqa: E402
import test_ravwardfaults as wake  # noqa: E402

DWARF, ELF, HALF_GIANT, HALFLING, THRI_KREEN = 2, 3, 5, 6, 8


def record(move, base, is_wake):
    creature, sheet = (bytearray(0x31), bytearray(0x48)) if is_wake else (bytearray(0x3A), bytearray(0x47))
    creature[0x13 if is_wake else 0x1B], sheet[0x22 if is_wake else 0x28] = move, base
    return dataitems.chunk([dataitems.Record(1, 0, 2, 0, 0, bytes(creature)), dataitems.Record(2, 0, 3, 0, 0, bytes(sheet))], b"\xff" + bytes(9))


class Records(unittest.TestCase):
    def test_the_tables(self):
        for table in (bookmoves.SL, bookmoves.WAKE):
            objects = [obj for rate in table for obj in rate.objects]
            self.assertEqual(len(objects), len(set(objects)))

    def test_shattered_lands_keeps_its_sheets(self):
        new = bookmoves.with_rate(record(9, 9, False), bookmoves.Rate((1,), 9, 12), False)
        self.assertEqual(new, record(12, 9, False))

    def test_the_sequel_has_one_number_in_both_places(self):
        self.assertEqual(bookmoves.with_rate(record(12, 15, True), bookmoves.Rate((1,), 12, 15), True), record(15, 15, True))
        self.assertEqual(bookmoves.with_rate(record(12, 36, True), bookmoves.Rate((1,), 12, 12), True), record(12, 12, True))

    def test_another_number_is_left(self):
        for data in (record(10, 9, True), b"", b"no record"):
            self.assertIsNone(bookmoves.with_rate(data, bookmoves.Rate((1,), 12, 15), True))


class Party(unittest.TestCase):
    def each(self, check):
        for name, apply, restore, at, base in (("Shattered Lands", lambda: None, lambda: None, 0x1B, 0x28),
                                               ("Wake", ravlog.apply_layout, ravlog.restore_layout, 0x13, 0x22)):
            with self.subTest(name):
                apply()
                try:
                    check(at, base)
                finally:
                    restore()

    def party(self, at, base, people):
        """A party of (race, its creature's number, its sheet's)."""
        gd = made.FakeGame([(f"P{i}", 15, made.sheet(race, (9,), (5,))) for i, (race, _, _) in enumerate(people)])
        for i, (_, now, sheet) in enumerate(people):
            gd.guest.write(gd.CREATURES + i * game.CREATURE_SIZE + at, bytes((now,)))
            gd.guest.write(gd.SHEETS + i * game.SHEET_SIZE + base, bytes((sheet,)))
        return gd

    def rates(self, gd, at, base):
        return [(gd.creature(i)[at], gd.sheet(i)[base]) for i in range(len(gd.names))]

    def test_each_race_once(self):
        def check(at, base):
            gd = self.party(at, base, [(DWARF, 12, 12), (HALF_GIANT, 12, 12), (THRI_KREEN, 15, 15), (ELF, 12, 12)])
            self.assertEqual(len(bookmoves.mend(gd)), 3)
            self.assertEqual(self.rates(gd, at, base), [(6, 6), (15, 15), (18, 18), (12, 12)])
            self.assertEqual(bookmoves.mend(gd), [])
            self.assertEqual(len(bookmoves.ranges(gd)), 8)
        self.each(check)

    def test_what_is_worn_still_counts(self):
        def check(at, base):
            gd = self.party(at, base, [(HALFLING, 18, 12), (DWARF, 5, 12), (HALF_GIANT, 24, 24), (THRI_KREEN, 18, 18)])
            bookmoves.mend(gd)  # (the sequel's Boots, +6; all of Promere's Armor, -7; a beast's; the sequel's Thy'rohk)
            self.assertEqual(self.rates(gd, at, base), [(12, 6), (1, 6), (24, 24), (18, 18)])
        self.each(check)

    def test_a_beast_keeps_its_own(self):
        def check(at, base):
            gd = self.party(at, base, [(HALF_GIANT, 12, 12), (HALF_GIANT, 12, 12)])
            self.assertEqual(len(bookmoves.mend(gd, {0: "fire drake"})), 1)
            self.assertEqual(self.rates(gd, at, base), [(12, 12), (15, 15)])
        self.each(check)


@unittest.skipUnless(wake.Uc is not None and os.environ.get("DSUN_WOTR"), "needs the sequel's DSUN.EXE")
class Worn(unittest.TestCase):
    def worn(self, base, things, patched=True):
        """A creature's movement after the loop over THINGS, (object, its +0Eh word), from its sheet's BASE."""
        run = wake.Run(wake.WOTR, ravager.PATCHES, ("item_moves",), patched)
        run.write(wake.SS, 0x19C9, 0, wake.FAR)
        run.write(wake.SS, 0x19C1, 0x1000, wake.FAR)
        run.write(wake.SS, wake.BP - 6, 3)
        run.mu.mem_write(wake.FAR * 16 + 3 * 0x31 + 0x13, bytes((base,)))
        run.write(wake.SS, wake.BP - 2, len(things))
        for i, (obj, plus) in enumerate(things):
            run.write(wake.SS, wake.BP - 0x32C + 10 * i, i)
            run.write(wake.FAR, 0x1000 + 0x17 * i, obj & 0xFFFF)
            run.write(wake.FAR, 0x1000 + 0x17 * i + 0x0E, plus)
            self.assertEqual(run.go(0x855D5, [0x8546D, 0x856AE], {}, overlay=0x83400, ds=wake.SS, di=i),
                             0x8546D if i + 1 < len(things) else 0x856AE)
            self.assertEqual(run.reg("di"), i + 1)
        return run.mu.mem_read(wake.FAR * 16 + 3 * 0x31 + 0x13, 1)[0]

    def test_promeres_armor_and_the_boots(self):
        armor = [(-802, 0), (-803, 0), (-804, 0)]
        for patched in (True, False):
            self.assertEqual(self.worn(12, armor, patched), 5)
            self.assertEqual(self.worn(12, [*armor, (-900, 6)], patched), 11)
            self.assertEqual(self.worn(6, [*armor, (-900, 6)], patched), 5)
        self.assertEqual((self.worn(6, armor), self.worn(6, armor, False)), (1, 255))


if __name__ == "__main__":
    unittest.main()
