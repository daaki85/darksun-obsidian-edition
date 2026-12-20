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
OBJECTS = os.environ.get("DSUN_OBJECTS")
WOTR = os.environ.get("DSUN_WOTR")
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
        self.assertEqual(sorted(places), ["awed", "crowd", "opening", "thousand", "village"])
        ops = gpl.decode(words, b"")
        starts = [o.at + 1 for o in ops if o.code == festivals.START]
        self.assertEqual(sorted(places.values()), starts[:5])  # (each part right after a 19h)
        said = " ".join(a[1] for o in ops if o.code == festivals.SAY for a in o.args if a[0] == "str")
        for name in ("Highest Sun", "Dessalia", "Lowest Sun", "Assalia", "Zenalia"):
            self.assertIn(name, said)
        self.assertIn("twice the", said)
        made = [o.args[0] for o in ops if o.code == festivals.DROP]
        prizes = [("n", -obj) for kind in festivals.PRIZES for obj in festivals.PRIZES[kind]]
        self.assertEqual(made, prizes + [("n", -30001), ("n", -2271)])  # (then the king's gifts, as the game's)
        given = [o.args[1] for o in ops if o.code == festivals.SET and o.args[0] == ("n", 1)]
        self.assertEqual(given, [("var", 7, festivals.GIVEN[k]) for k in festivals.PRIZES] + [("var", 7, festivals.GIVEN_KING)])

    def test_prizes(self):
        """Two a festival, ten items all different, their numbers free (the scripts' 0-136, the Loader's 137-139)."""
        self.assertEqual(sorted(festivals.PRIZES), sorted(festivals.KINDS.values()))
        objects = [o for pair in festivals.PRIZES.values() for o in pair]
        self.assertEqual(len(set(objects)), 10)
        self.assertTrue(all(len(pair) == 2 for pair in festivals.PRIZES.values()))
        numbers = set(festivals.GIVEN.values()) | {festivals.GIVEN_KING, festivals.NUMBER[False]}
        self.assertEqual(len(numbers), 7)
        self.assertTrue(all(140 <= n <= 197 for n in numbers))
        for kind, words in festivals.PRIZE_WORDS.items():
            self.assertLessEqual(len(words), 200, kind)


class HelmNumberTests(unittest.TestCase):
    def test_helm_record_only_on_its_own_object(self):
        """The helm's number taken by another object (an OJFF, with or without a picture): no item record
        put on it (#1169); free, the helm's object, picture and record made."""
        helm = festivals.HELM_OBJECT
        game_helm = {("OJFF", festivals.LEATHER_HELM): b"helm-object", ("BMP ", festivals.LEATHER_HELM): b"helm-picture"}
        free = festivals.object_chunks(dict(game_helm))
        self.assertEqual(free[("OJFF", helm)], b"helm-object")
        self.assertIn(("RDFF", helm), free)
        for other in ({("OJFF", helm): b"another"}, {("OJFF", helm): b"another", ("BMP ", helm): b"its picture"}):
            with self.subTest(other=sorted(other)):
                made = festivals.object_chunks({**game_helm, **other})
                self.assertFalse({k for k in made if k[1] == helm})


@unittest.skipUnless(OBJECTS and os.path.isfile(OBJECTS), "needs the game's SEGOBJEX.GFF (DSUN_OBJECTS)")
class PrizeObjectTests(unittest.TestCase):
    def test_every_prize_an_item_object(self):
        import tempfile
        from dsloader import gff, icons, worldgear
        with tempfile.TemporaryDirectory() as tmp:
            icons.write_objects(OBJECTS, os.path.join(tmp, icons.OBJECTS_FILE), {})
            with open(os.path.join(tmp, icons.OBJECTS_FILE), "rb") as f:
                chunks = gff.read_gff(f.read())
        for kind, pair in festivals.PRIZES.items():
            for obj in pair:
                with self.subTest(kind=kind, obj=obj):
                    item = worldgear.game_object_item(chunks, obj)
                    self.assertIsNotNone(item)
                    self.assertEqual(struct.unpack_from("<h", item)[0], -obj)  # (it is that object's own)
                    self.assertIn(("OJFF", obj), chunks)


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

    def test_awed_purses(self):
        """The game's other crowd money (a quick win's "The crowd is awed..."): doubled on a festival day too."""
        script = self.all_on[("GPL ", 2)]
        ops = {o.at: o for o in gpl.decode(script, self.ft)}
        self.assertEqual(ops[festivals.AWED_AT].code, festivals.GOTO)
        tail = [o for at, o in sorted(ops.items()) if at >= ops[festivals.AWED_AT].args[0][1]][:10]
        places = festivals.words_script()[1]
        self.assertEqual(tail[0].args, [("n", places["awed"]), ("n", festivals.WORDS_SCRIPT)])
        self.assertTrue(any(o.code == festivals.SET and o.args == [
            ("expr", [festivals.AWED_PURSES, "*", ("n", 2)]), festivals.AWED_SET] for o in tail))
        drop = next(o for o in tail if o.code == festivals.DO_ACTION)
        self.assertEqual(drop.args[0], ("n", festivals.ACTION_PURSES))
        back = tail[tail.index(drop) + 1]
        self.assertEqual((back.code, back.args), (festivals.GOTO, [("n", festivals.AWED_NEXT)]))

    def test_unchanged_when_not_the_games(self):
        self.assertEqual(festivals.arena_script(b"\x19\x31", self.ft), b"\x19\x31")
        self.assertEqual(festivals.village_script(b"\x19\x31", self.ft), b"\x19\x31")

    def test_chahl_on_a_festival_day(self):
        """Teaquetzl (script 184): Chahl's welcome calls the "village" words, then each festival's prizes, when
        due, are put on the hut's chest tiles (the leader's feet if none is free) and GIVEN set; back after."""
        script = self.all_on[("GPL ", festivals.VILLAGE_SCRIPT)]
        self.assertLessEqual(len(script), pensasks.LONGEST)
        ops = {o.at: o for o in gpl.decode(script, self.ft)}
        jump = ops[festivals.WELCOME_AT]
        self.assertEqual(jump.code, festivals.GOTO)
        tail = [o for at, o in sorted(ops.items()) if at >= jump.args[0][1]]
        self.assertEqual(tail[0].args, [("n", festivals.CHAHL), ("str", festivals.WELCOME)])
        places = festivals.words_script()[1]
        self.assertEqual(tail[1].args, [("n", places["village"]), ("n", festivals.WORDS_SCRIPT)])
        end = next(i for i, o in enumerate(tail) if o.code == festivals.GOTO and o.args == [("n", festivals.WELCOME_NEXT)])
        part = tail[:end]
        placed = [a[1].args for o in part if o.code == festivals.TEST for a in o.args[0][1] if isinstance(a, tuple) and a[0] == "op"]
        on_hut = [(args[0], (args[2][1], args[3][1])) for args in placed]
        expected = [(("n", -obj), tile) for kind in festivals.PRIZES for obj in festivals.PRIZES[kind]
                    for tile in festivals.HUT_TILES]
        self.assertEqual(on_hut, expected)
        feet = [o.args[0] for o in part if o.code == festivals.DROP]
        self.assertEqual(feet, [("n", -obj) for kind in festivals.PRIZES for obj in festivals.PRIZES[kind]])
        given = [o.args[1] for o in part if o.code == festivals.SET and o.args[0] == ("n", 1)]
        self.assertEqual(given, [("var", 7, festivals.GIVEN[k]) for k in festivals.PRIZES])
        # the game's own routine, which would move the chest's things off the map, is never called
        self.assertFalse(any(o.code == 0x13 for o in part))


def _greeted(test, code, entry, sequel, field_types):
    """The greeting of ENTRY (one of GREETINGS') in CODE: a jump at the welcome to a test of the festival's number,
    the greeting in its IF, the welcome itself after the IF's end, a jump back after it."""
    (_, at, welcome), words = entry
    ops = {o.at: o for o in gpl.decode(code, field_types)}
    jump = ops[at]
    test.assertEqual(jump.code, festivals.GOTO)
    start = jump.args[0][1]
    first = ops[start]
    test.assertEqual(first.args, [("expr", [("var", 0x87, festivals.NUMBER[sequel]), "!=", ("n", 0)])])
    following = [o for a, o in sorted(ops.items()) if a > start][:4]
    test.assertEqual([o.code for o in following], [festivals.IF_NOT, festivals.SAY, festivals.END_IF, festivals.SAY])
    test.assertEqual(following[0].args, [("n", following[2].at)])
    test.assertEqual(following[1].args[1], ("str", words))
    test.assertEqual(following[3].args[1], ("str", welcome))


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class GreetingTests(unittest.TestCase):
    def test_shattered_lands(self):
        from dsloader import kalzith
        from dsloader.gff import read_gff
        with open(GPLDATA, "rb") as f:
            data = f.read()
        ft = next((v for k, v in read_gff(data).items() if k[0] == "GPLX"), b"")[gpl.FIELD_TYPES_AT:]
        made = kalzith.script_chunks(data, champions=True, cloak=True, tome=True, hay=True)
        for entry in festivals.GREETINGS[False]:
            with self.subTest(entry=entry[0]):
                _greeted(self, made[("GPL ", entry[0][0])], entry, False, ft)

    @unittest.skipUnless(WOTR and os.path.isfile(os.path.join(WOTR or "", "GPLDATA.GFF")), "needs the sequel's files (DSUN_WOTR)")
    def test_the_sequel(self):
        from dsloader import ravscripts
        from dsloader.gff import read_gff
        with open(os.path.join(WOTR, "GPLDATA.GFF"), "rb") as f:
            data = f.read()
        made = read_gff(ravscripts.script_fixed(data)[0])
        for entry in festivals.GREETINGS[True]:
            with self.subTest(entry=entry[0]):
                _greeted(self, made[("GPL ", entry[0][0])], entry, True, b"")

    def test_left_alone_when_not_the_games(self):
        self.assertIsNone(festivals.greeting_repair(23, b"\x19\x31", 0x2D, "Welcome!", "x", False))


if __name__ == "__main__":
    unittest.main()
