"""festivals.py: the day's festival in the game's number, and Shattered Lands' arena on a festival day
(its script 2 and the words in the Loader's script 225). The arena's tests need the game's GPLDATA.GFF
(DSUN_GPLDATA)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import festivals, game, gpl, pensasks, tyrcalendar  # noqa: E402

GPLDATA = os.environ.get("DSUN_GPLDATA")
DAY, START = tyrcalendar.DAY, game.CLOCK_START


def at_day(day: int, sequel: bool = False, years: int = 0) -> int:
    """The clock at noon of the year's day DAY, YEARS on from the game's first year."""
    return ((day - tyrcalendar.START_DAY[sequel]) % tyrcalendar.YEAR_DAYS) * DAY - START + 12 * 3600 + years * tyrcalendar.YEAR


class ValueTests(unittest.TestCase):
    def test_values(self):
        self.assertEqual(festivals.value(0), 0)  # (15 Macro)
        self.assertEqual(festivals.value(None), 0)
        self.assertEqual(festivals.value(at_day(121)), 2)  # (1 Dessalia, the first year)
        self.assertEqual(festivals.value(at_day(125)), 2)
        self.assertEqual(festivals.value(at_day(126)), 0)
        self.assertEqual(festivals.value(at_day(188)), 3)  # (Lowest Sun)
        self.assertEqual(festivals.value(at_day(246)), 4)
        self.assertEqual(festivals.value(at_day(375)), 5)
        self.assertEqual(festivals.value(at_day(1)), 1)  # (Highest Sun, still the game's first year)
        self.assertEqual(festivals.value(at_day(121, years=1)), 12)  # (a year on: LATER)
        self.assertEqual(festivals.value(at_day(246, True), True), 4)  # (the sequel's: 16 days on)

    def test_mark(self):
        class Guest:
            def __init__(self):
                self.mem = bytearray(0x1000)
                self.writes = 0

            def read(self, at, n):
                return bytes(self.mem[at:at + n])

            def write(self, at, data):
                self.mem[at:at + len(data)] = data
                self.writes += 1

        class Gd:
            guest, sequel = Guest(), False

        gd = Gd()
        orig = game.numbers_pointer
        game.numbers_pointer = lambda g: 0x100
        try:
            self.assertTrue(festivals.mark(gd, at_day(121)))
            self.assertEqual(struct.unpack_from("<h", gd.guest.mem, 0x100 + 140 * 2)[0], 2)
            self.assertTrue(festivals.mark(gd, at_day(121)))
            self.assertEqual(gd.guest.writes, 1)  # (as it is: not written again)
            festivals.mark(gd, 0)
            self.assertEqual(struct.unpack_from("<h", gd.guest.mem, 0x100 + 140 * 2)[0], 0)
            gd.sequel = True
            festivals.mark(gd, at_day(246, True))
            self.assertEqual(struct.unpack_from("<h", gd.guest.mem, 0x100 + 165 * 2)[0], 4)
            game.numbers_pointer = lambda g: 0
            self.assertFalse(festivals.mark(gd, 0))
        finally:
            game.numbers_pointer = orig

    def test_numbers_free(self):
        """The numbers are past the scripts' (SL 0-136, the sequel's 0-150) and the Loader's others."""
        self.assertTrue(140 <= festivals.NUMBER[False] <= 197 and 140 <= festivals.GIVEN_KING <= 197)
        self.assertTrue(165 <= festivals.NUMBER[True] <= 197)

    def test_words_script(self):
        words, places = festivals.words_script()
        self.assertEqual(sorted(places), ["crowd", "opening", "thousand"])
        ops = gpl.decode(words, b"")
        starts = [o.at + 1 for o in ops if o.code == festivals.START]
        self.assertEqual(sorted(places.values()), starts[:3])  # (each part right after a 19h)
        said = " ".join(a[1] for o in ops if o.code == festivals.SAY for a in o.args if a[0] == "str")
        for name in ("Highest Sun", "Dessalia", "Lowest Sun", "Assalia", "Zenalia"):
            self.assertIn(name, said)
        self.assertIn("twice the", said)
        made = [o.args[0] for o in ops if o.code == festivals.DROP]
        self.assertEqual(made, [("n", -30001), ("n", -2271)])  # (the king's gifts, as the game's)


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class ArenaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from dsloader import kalzith
        from dsloader.gff import read_gff
        with open(GPLDATA, "rb") as f:
            cls.data = f.read()
        cls.chunks = read_gff(cls.data)
        cls.ft = next((v for k, v in cls.chunks.items() if k[0] == "GPLX"), b"")[gpl.FIELD_TYPES_AT:]
        cls.all_on = kalzith.script_chunks(cls.data, champions=True, cloak=True, tome=True, hay=True)

    def test_arena_hooks(self):
        script = self.all_on[("GPL ", 2)]
        self.assertLessEqual(len(script), pensasks.LONGEST)
        self.assertIn(("GPL ", festivals.WORDS_SCRIPT), self.all_on)
        ops = {o.at: o for o in gpl.decode(script, self.ft)}
        places = festivals.words_script()[1]
        self.assertEqual(ops[festivals.OPENING_AT].code, festivals.GOTO)
        self.assertEqual(ops[festivals.PURSES_AT].code, festivals.GOTO)
        for name, at in (("crowd", festivals.CROWD_AT), ("thousand", festivals.THOUSAND_AT)):
            self.assertEqual(ops[at].args, [("n", places[name]), ("n", festivals.WORDS_SCRIPT)])
        opening = ops[ops[festivals.OPENING_AT].args[0][1]]
        self.assertEqual(opening.code, 0x5D)  # (the game's own command first, then the call, then back)
        # the 1,000th visit makes no gifts any more (the festival's part does)
        thousand = [o for at, o in ops.items() if festivals.THOUSAND_AT <= at < festivals.THOUSAND_END]
        self.assertFalse(any(o.code == festivals.DROP for o in thousand))
        # the champions' and Celgor's changes still there
        said = " ".join(str(a) for o in ops.values() for a in o.args)
        self.assertIn("Scar is dead", said)

    def test_purses(self):
        script = self.all_on[("GPL ", 2)]
        ops = {o.at: o for o in gpl.decode(script, self.ft)}
        tail = ops[ops[festivals.PURSES_AT].args[0][1]]
        self.assertEqual(tail.args[1:], [festivals.PURSES_SET])  # (the game's count first)
        later = [o for at, o in sorted(ops.items()) if at > tail.at][:8]
        self.assertTrue(any(o.code == festivals.SET and o.args[0] == ("expr", [festivals.PURSES, "*", ("n", 2)])
                            for o in later))

    def test_unchanged_when_not_the_games(self):
        self.assertEqual(festivals.arena_script(b"\x19\x31", self.ft), b"\x19\x31")


if __name__ == "__main__":
    unittest.main()
