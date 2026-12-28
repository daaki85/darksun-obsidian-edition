"""A creature on a character sheet of its own (ownsheet.py): the pens' defiler apart from the other prisoners, and
the Tari apart from the Low Warrens' thugs, whose one sheet the Loader's changes to him and to them reached."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import celgor, game, gff, kalzith, monsters, ownsheet  # noqa: E402
from dsloader.guestmem import WriteRefused  # noqa: E402

SHEETS, CREATURES = 0x10000, 0x20000
SL = os.environ.get("DSUN_SL")


class Memory:
    """The game's two tables, and a write that can be refused."""

    def __init__(self, people, sheets):
        """PEOPLE: {creature: (object, name, sheet, hit points)}; SHEETS: {number: sheet}."""
        self.mem = bytearray(0x30000)
        self.refuse = None
        for i, (obj, name, sheet, hp) in people.items():
            at = CREATURES + i * game.CREATURE_SIZE
            struct.pack_into("<h", self.mem, at, hp)
            struct.pack_into("<H", self.mem, at + game.CREATURE_SHEET_INDEX, sheet)
            struct.pack_into("<h", self.mem, at + game.CREATURE_OBJECT, -obj)
            self.mem[at + game.CREATURE_NAME:at + game.CREATURE_NAME + len(name)] = name
        for n, sheet in sheets.items():
            self.mem[SHEETS + n * game.SHEET_SIZE:SHEETS + (n + 1) * game.SHEET_SIZE] = sheet
        self.guest, self.ds, self.numbers, self.people = self, 0, {}, people

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        if self.refuse is not None:
            self.refuse -= 1
            if self.refuse < 0:
                raise WriteRefused("not now")
        self.mem[at:at + len(data)] = data

    def region(self):
        return celgor.PENS

    def number(self, n):
        return self.numbers.get(n, 0)

    def creatures(self, count):
        return self.read(CREATURES, count * game.CREATURE_SIZE)

    def creature(self, i):
        return self.read(CREATURES + i * game.CREATURE_SIZE, game.CREATURE_SIZE)

    def creature_name(self, i):
        return self.people[i][1].decode()

    def combatants(self):
        return {i + 10: i for i in self.people}

    def sheet_of(self, i):
        number = struct.unpack_from("<H", self.creature(i), game.CREATURE_SHEET_INDEX)[0]
        return number, self.read(SHEETS + number * game.SHEET_SIZE, game.SHEET_SIZE)

    def words(self):
        return [ownsheet.word(self.read(SHEETS + n * game.SHEET_SIZE, game.SHEET_SIZE)) for n in range(ownsheet.COUNT)]


def a_sheet(word, **fields):
    out = bytearray(game.SHEET_SIZE)
    struct.pack_into("<h", out, ownsheet.OWN_WORD, word)
    for at, value in fields.items():
        out[int(at[1:], 16)] = value
    return bytes(out)


class Tables(unittest.TestCase):
    def setUp(self):
        pointers = {game.SHEETS_PTR: SHEETS, game.CREATURES_PTR: CREATURES}
        for name in ("table_pointer", "far_pointer"):
            patch = mock.patch.object(game, name, lambda g, ds, off: pointers[off])
            patch.start()
            self.addCleanup(patch.stop)


class GiveTests(Tables):
    def test_copy_then_shared_then_freed(self):
        gd = Memory({6: (60, b"Tari", 9, 5), 7: (60, b"Tari", 9, 5)}, {9: a_sheet(-7, x24=2), 16: a_sheet(-33)})
        self.assertEqual(ownsheet.give(gd, 6, -1060), 15)  # (the last free place, as the game picks)
        self.assertEqual(gd.sheet_of(6), (15, a_sheet(-1060, x24=2)))
        self.assertEqual(gd.sheet_of(7)[0], 9)
        self.assertEqual(ownsheet.give(gd, 7, -1060), 15)
        self.assertEqual(gd.words()[9], 0)  # (nobody's now: the game may give it out)
        self.assertEqual(ownsheet.give(gd, 7, -1060), 15)

    def test_no_room(self):
        gd = Memory({6: (60, b"Tari", 9, 5)}, {n: a_sheet(-n) for n in range(ownsheet.FIRST, ownsheet.COUNT)})
        before = bytes(gd.mem)
        self.assertIsNone(ownsheet.give(gd, 6, -1060))
        self.assertEqual(before, bytes(gd.mem))

    def test_a_refused_write_tried_again(self):
        for left in range(3):
            gd = Memory({6: (60, b"Tari", 9, 5)}, {9: a_sheet(-7)})
            gd.refuse = left
            with self.assertRaises(WriteRefused):
                ownsheet.give(gd, 6, -1060)
            gd.refuse = None
            self.assertEqual(ownsheet.give(gd, 6, -1060), 16)
            self.assertEqual(gd.words().count(-1060), 1)


class PensTests(Tables):
    """A game saved after a won show: Celgor and seven more on one sheet, all as strong as he is."""

    def saved(self, strong=True, celgor_there=True):
        sheet = kalzith_sheet = a_sheet(celgor.SLAVES, x18=1)
        kalzith_sheet = bytearray(sheet)
        kalzith_sheet[game.SHEET_CLASSES], kalzith_sheet[game.SHEET_LEVELS] = 18, 5
        people = {20: (89, b"Trustee", 12, 16), 22: (182, b"Gilal", 12, 40), 26: (229, b"Scar's henchman", 12, 3)}
        if celgor_there:
            people[33] = (1000, b"Celgor" if strong else b"Kalzith", 12, 30)
        shared = celgor.stronger_sheet(sheet) if strong else bytes(kalzith_sheet)
        gd = Memory(people, {12: shared, 16: a_sheet(-33, x24=3)})
        gd.numbers[celgor.RESULT] = celgor.GONE if strong else celgor.LOST_GONE
        return gd, celgor.slave_sheet(shared)

    def test_a_save_with_celgor(self):
        gd, theirs = self.saved()
        self.assertTrue(celgor.rename(gd))
        number, his = gd.sheet_of(33)
        self.assertEqual(ownsheet.word(his), -1000)
        self.assertEqual(his, celgor.stronger_sheet(his))
        self.assertEqual(struct.unpack_from("<h", gd.creature(33))[0], 30)  # (hurt, not healed)
        for i, hp in ((20, 16), (22, 16), (26, 3)):
            self.assertEqual(gd.sheet_of(i), (12, theirs))
            self.assertEqual(struct.unpack_from("<h", gd.creature(i))[0], hp)
        self.assertEqual(theirs[game.SHEET_LEVELS:game.SHEET_LEVELS + 3], bytes((3, 0, 0)))
        rec = gd.creature(33)
        celgor.rename(gd)  # (THAC0 and DEX went in on the first pass)
        self.assertFalse(celgor.rename(gd))
        self.assertEqual(rec, gd.creature(33))

    def test_no_room_changes_nobody(self):
        """Every sheet taken (#1857): Celgor keeps his hit points and level, and all is put right once one is free."""
        for strong in (True, False):
            gd, theirs = self.saved(strong)
            for n in range(ownsheet.FIRST, ownsheet.COUNT):
                if n not in (12, 16):
                    gd.mem[SHEETS + n * game.SHEET_SIZE:SHEETS + (n + 1) * game.SHEET_SIZE] = a_sheet(-3000 - n)
            before = bytes(gd.mem)
            self.assertFalse(celgor.rename(gd))
            self.assertEqual(before, bytes(gd.mem))
            gd.mem[SHEETS + 5 * game.SHEET_SIZE:SHEETS + 6 * game.SHEET_SIZE] = bytes(game.SHEET_SIZE)
            self.assertTrue(celgor.rename(gd))
            self.assertEqual(gd.sheet_of(33)[0], 5)
            self.assertEqual(gd.sheet_of(33)[1][game.SHEET_LEVELS], 10 if strong else 5)
            self.assertEqual(struct.unpack_from("<h", gd.creature(33))[0], 30)
            self.assertEqual(gd.sheet_of(20), (12, theirs))

    def test_celgor_dead_or_lost(self):
        for strong in (True, False):
            gd, theirs = self.saved(strong, celgor_there=False)
            self.assertTrue(celgor.rename(gd))
            self.assertEqual(gd.sheet_of(20), (12, theirs))
            self.assertFalse(celgor.rename(gd))

    def test_refused_part_way(self):
        for left in range(6):
            gd, theirs = self.saved()
            gd.refuse = left
            try:
                celgor.rename(gd)
            except WriteRefused:
                pass
            gd.refuse = None
            celgor.rename(gd)
            self.assertEqual(gd.sheet_of(20), (12, theirs), left)
            self.assertEqual(gd.sheet_of(33)[1][game.SHEET_LEVELS], 10, left)
            self.assertEqual(gd.words().count(-1000), 1)


class TariTests(Tables):
    MANUAL = {"x24": 3, "x27": 6, "x31": 3}
    STOCK = {"x24": 2, "x27": 10, "x31": 2}

    def warrens(self, fields):
        people = {5 + i: (60, b"Tari", 9, 5) for i in range(1, 4)}
        people[12] = (64, b"Low Warren Thug", 9, 12)
        return Memory(people, {9: a_sheet(-7, x18=1, **fields)})

    def test_thugs_as_the_game_has_them(self):
        for fields in (self.STOCK, self.MANUAL):  # (a save by the game's numbers, or with both changed)
            for left in (None, 0, 1, 2, 3, 4, 5, 6):
                gd = self.warrens(fields)
                for i in (6, 7, 8):
                    race = CREATURES + i * game.CREATURE_SIZE
                    gd.mem[race + 0x1F] = 18
                gd.refuse = left
                try:
                    monsters.mend(gd, True)
                except WriteRefused:
                    pass
                gd.refuse = None
                monsters.mend(gd, True)
                self.assertEqual(gd.sheet_of(12), (9, a_sheet(-7, x18=1, **self.STOCK)))
                for i in (6, 7, 8):
                    self.assertEqual(gd.sheet_of(i), (16, a_sheet(-1060, x18=1, **self.MANUAL)))

    def test_no_room_changes_nobody(self):
        gd = self.warrens(self.MANUAL)
        for n in range(ownsheet.FIRST, ownsheet.COUNT):
            if n != 9:
                gd.mem[SHEETS + n * game.SHEET_SIZE:SHEETS + (n + 1) * game.SHEET_SIZE] = a_sheet(-3000 - n)
        before = bytes(gd.mem)
        monsters.mend(gd, True)
        self.assertEqual(before, bytes(gd.mem))

    def test_switch_off(self):
        gd = self.warrens(self.STOCK)
        for i in (6, 7, 8):
            gd.mem[CREATURES + i * game.CREATURE_SIZE + 0x1F] = 18
        before = bytes(gd.mem)
        monsters.mend(gd, False)
        self.assertEqual(before, bytes(gd.mem))


@unittest.skipUnless(SL, "needs DSUN_SL (Shattered Lands' folder)")
class GameFileTests(unittest.TestCase):
    """In the Loader's copy, nobody it made different shares a sheet word with the people it left alone."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(SL, "SEGOBJEX.GFF"), "rb") as f:
            cls.stock = gff.read_gff(f.read())

    def sheet(self, chunks, number):
        return chunks["RDFF", number][monsters.RDFF_SHEET:monsters.RDFF_SHEET + game.SHEET_SIZE]

    def test_slaves(self):
        """slave_sheet's numbers are the game's own record's."""
        his = self.sheet(self.stock, kalzith.DINOS)
        self.assertEqual(ownsheet.word(his), celgor.SLAVES)
        self.assertEqual(celgor.slave_sheet(celgor.stronger_sheet(his)), his)

    def test_words(self):
        made = {**kalzith.object_chunks(self.stock), **monsters.object_chunks(self.stock)}
        words = {}
        for (kind, number), data in self.stock.items():
            if kind == "RDFF" and len(data) >= monsters.RDFF_SHEET + game.SHEET_SIZE:
                words.setdefault(ownsheet.word(self.sheet(self.stock, number)), []).append(number)
        for number, own in ((kalzith.OBJECT, -1000), (60, -1060), (65, -1060), (243, -1060)):
            self.assertEqual(ownsheet.word(self.sheet(made, number)), own)
            self.assertNotIn(own, words)


if __name__ == "__main__":
    unittest.main()
