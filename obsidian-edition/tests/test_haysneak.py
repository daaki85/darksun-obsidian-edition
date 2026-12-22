"""Sneaking past Merzol to his hay (haysneak.py): the script's change, on a script shaped
as the hay's (Merzol's distance tested, the warning, the sack), and the Loader's side (the needs written,
the rolls told)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, gpl, haystash, haysneak as h
from dsloader.kalzith import _Script
from test_elvenleader import FIELDS, added

NEAR = ("expr", ["(", ("op", gpl.Op(0, h.DISTANCE, [("var", 137, 39), ("n", -h.GUARD)])), ")", "<", ("n", h.NEAR)])


def hay():
    """The hay's part of script 137: Merzol near, the warning; else the sack."""
    s = _Script()
    s.op(0x4F, ("n", 98), ("str", "Search the haystack? "))
    s.when(NEAR, lambda: s.op(0x4F, ("n", 115), ("str", "Hey -- stay away from that! ")),
           lambda: (s.op(0x4F, ("n", 98), ("str", "You find a large sack of ceramic pieces. ")),
                    s.op(0x09, ("var", 137, 37)),
                    s.op(haystash.DROP, ("n", -haystash.SACK), ("n", 1), haystash.AT_X, haystash.AT_Y, ("n", 6), ("n", 0)),
                    s.op(haystash.SET, ("n", 1), haystash.FOUND)))
    return s.bytes(end=True)


class ScriptTests(unittest.TestCase):
    def setUp(self):
        self.script = hay()
        self.out = h.with_sneak(self.script, FIELDS)
        self.ops = gpl.decode(self.script, FIELDS)
        self.added = added(self.script, self.out)

    def test_the_test_jumps_to_the_sneak(self):
        test = next(o for o in self.ops if o.code == h.TEST)
        r = gpl._Reader(self.out, FIELDS)
        r.i = test.at
        jump = gpl._op(r)
        self.assertEqual((jump.code, jump.args), (h.GOTO, [("n", len(self.script))]))
        self.assertEqual(self.out[:test.at], self.script[:test.at])
        self.assertEqual(len(self.out[test.at:len(self.script)]), len(self.script[test.at:]))  # (filled, not moved)

    def test_rolls_against_the_needs(self):
        sets = [o.args for o in self.added if o.code == h.SET and o.args[1][1] == 7]
        self.assertEqual([a[1] for a in sets], [("var", 7, h.HIDE_ROLL), ("var", 7, h.QUIET_ROLL)])
        self.assertTrue(all(a[0][1].code == 0x52 and a[0][1].args == [("n", 99)] for a in sets))
        tests = [o.args[0][1] for o in self.added if o.code == h.TEST]
        self.assertIn([("var", 0x87, h.HIDE_ROLL), "<", ("var", 0x87, h.HIDE_NEED)], tests)
        self.assertIn([("var", 0x87, h.QUIET_ROLL), "<", ("var", 0x87, h.QUIET_NEED)], tests)
        first = tests[0]
        self.assertIn(h.FIGHTING, first)  # (not in a fight)
        self.assertIn(("var", 0x87, h.HIDE_NEED), first)  # (a sneak in the party)

    def test_unseen_then_the_games_test_and_its_if(self):
        """Unseen sets the local and says so; then Merzol counts only when the local is 0, the game's IF
        (to the sack's part) and back to the command after it."""
        self.assertIn("unseen and", " ".join(gpl.strings(self.added)))
        branch = next(o for o in self.ops if o.code == h.IF)
        after = self.ops[self.ops.index(branch) + 1]
        last = [(o.code, o.args) for o in self.added[-3:]]
        self.assertEqual(last[1:], [(h.IF, branch.args), (h.GOTO, [("n", after.at)])])
        self.assertEqual(last[0][1][0][1][-4:], [("var", 0x8E, h.UNSEEN), "==", ("n", 0), ")"])

    def test_balanced(self):
        """As many ENDIFs as IFs in the added part (a jump out of an IF ends the script: BAD GPL EXIT)."""
        added = [o.code for o in self.added]
        self.assertEqual(added.count(0x3E) - 1, added.count(0x67))  # (the game's IF reused, its ENDIF its own)

    def test_once_and_with_the_dagger(self):
        self.assertEqual(h.with_sneak(self.out, FIELDS), self.out)
        both = h.with_sneak(haystash.with_dagger(self.script, FIELDS), FIELDS)
        self.assertIn("bone dagger", " ".join(gpl.strings(gpl.decode(both, FIELDS))))
        self.assertIn("unseen and", " ".join(gpl.strings(gpl.decode(both, FIELDS))))

    def test_other_script_unchanged(self):
        s = _Script()
        s.op(0x4F, ("n", 98), ("str", "Hello. "))
        script = s.bytes(end=True)
        self.assertEqual(h.with_sneak(script, FIELDS), script)
        self.assertEqual(h.script_chunks({("GPL ", h.SCRIPT): script}, FIELDS), {})


class FakeGame:
    def __init__(self, best, region=h.REGION):
        self.mem = bytearray(0x20000)
        self.ds = 0x1000
        self.load_seg = 0x100 - game.MONEY_SEG  # (the live numbers' pointer at 1000h + LIVE_NUMBERS)
        self.numbers = 0x18000
        struct.pack_into("<HH", self.mem, 0x1000 + game.LIVE_NUMBERS, self.numbers & 0xF, self.numbers >> 4)
        self.guest = self
        self._region = region
        self._best = best

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data

    def region(self):
        return self._region

    def creature_name(self, member):
        return "Dag"

    def number(self, n):
        return struct.unpack_from("<h", self.mem, self.numbers + 2 * n)[0]

    def put(self, n, value):
        struct.pack_into("<h", self.mem, self.numbers + 2 * n, value)


class LoaderTests(unittest.TestCase):
    def setUp(self):
        self.best = (0, 25, "25, in the dark of night", 33, "")
        self.gd = FakeGame(self.best)
        self.sneak = h.HaySneak()
        self._was = h.best_sneak
        h.best_sneak = lambda gd: gd._best

    def tearDown(self):
        h.best_sneak = self._was

    def test_needs_written(self):
        self.assertEqual(self.sneak.watch(self.gd), [])
        self.assertEqual((self.gd.number(h.HIDE_NEED), self.gd.number(h.QUIET_NEED)), (25, 33))
        self.assertEqual((self.gd.number(h.HIDE_ROLL), self.gd.number(h.QUIET_ROLL)), (h.NONE, h.NONE))
        self.gd._best = None
        self.sneak.watch(self.gd)
        self.assertEqual((self.gd.number(h.HIDE_NEED), self.gd.number(h.QUIET_NEED)), (0, 0))

    def test_rolls_told(self):
        self.sneak.watch(self.gd)
        self.gd.put(h.HIDE_ROLL, 11)  # (d100 12: under 25)
        self.gd.put(h.QUIET_ROLL, 40)  # (d100 41: over 33)
        lines = self.sneak.watch(self.gd)
        self.assertEqual(lines, ["Dag sneaks to Merzol's hay, past him: hides in shadows: d100 = 12, needs 25 or "
                                 "less (25, in the dark of night) -> hidden",
                                 "  Dag moves silently: d100 = 41, needs 33 or less -> heard"])
        self.assertEqual((self.gd.number(h.HIDE_ROLL), self.gd.number(h.QUIET_ROLL)), (h.NONE, h.NONE))
        self.assertEqual(self.sneak.watch(self.gd), [])

    def test_seen(self):
        self.sneak.watch(self.gd)
        self.gd.put(h.HIDE_ROLL, 25)  # (d100 26: one over)
        self.assertEqual(self.sneak.watch(self.gd)[0][-6:], "> seen")

    def test_a_loaded_saves_zeros_are_no_rolls(self):
        """#1124: a save restored with its four words all 0 (no need written, so the script rolled
        nothing): nothing told, the words cleared and the needs written again."""
        self.sneak.watch(self.gd)
        for n in (h.HIDE_ROLL, h.QUIET_ROLL, h.HIDE_NEED, h.QUIET_NEED):
            self.gd.put(n, 0)
        self.assertEqual(self.sneak.watch(self.gd), [])
        self.assertEqual((self.gd.number(h.HIDE_ROLL), self.gd.number(h.QUIET_ROLL)), (h.NONE, h.NONE))
        self.assertEqual((self.gd.number(h.HIDE_NEED), self.gd.number(h.QUIET_NEED)), (25, 33))
        self.gd.put(h.HIDE_ROLL, 0)  # (armed again: a 0 is a real d100 of 1)
        self.assertEqual(self.sneak.watch(self.gd)[0][-8:], "> hidden")

    def test_other_region(self):
        self.gd._region = 0x2A
        self.assertEqual(self.sneak.watch(self.gd), [])
        self.assertEqual(self.gd.number(h.HIDE_NEED), 0)


if __name__ == "__main__":
    unittest.main()
