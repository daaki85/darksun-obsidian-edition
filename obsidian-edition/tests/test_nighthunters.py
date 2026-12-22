"""Hunters after dark (dsloader/nighthunters.py): the wandering foes' script by the hour."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import game, gpl, kalzith, nighthunters as nh, stealth  # noqa: E402

GPLDATA = os.environ.get("DSUN_GPLDATA") or os.path.join(os.environ.get("DSUN_SL", ""), "GPLDATA.GFF")
RAMPAGER, OTHER = nh.RAMPAGER, 278


def stand_in() -> bytes:
    """A script with the game's two tests at their places, and one-byte commands round them."""
    out = bytearray((gpl.FILL,)) * (nh.PICKED + 20)
    out[nh.ROLL:nh.ROLLED] = nh.ROLL_CODE + gpl.encode_op((nh.ELSE_TO, [("n", 639)]))
    out[nh.PICK:nh.PICKED] = nh.PICK_CODE + gpl.encode_op((nh.ELSE_TO, [("n", 876)]))
    return bytes(out)


class Run:
    """The commands one of the script's two tests now runs, as the game runs them."""

    def __init__(self, script, hour, chance=40, draw=0, rare=OTHER, randoms=()):
        self.ops = {op.at: op for op in gpl.decode(script, b"")}
        self.order = sorted(self.ops)
        self.clock = (hour * 3600 - game.CLOCK_START) % game.DAY + game.DAY
        self.chance, self.draw, self.rare, self.randoms = chance, draw, rare, list(randoms)

    def term(self, x):
        if isinstance(x, tuple) and x[0] == "expr":
            return self.run(list(x[1]))
        if x[0] == "n":
            return x[1]
        if x[0] == "op":
            code, (arg,) = x[1].code, x[1].args
            return self.randoms.pop(0) if code == nh.RANDOM else self.term(arg)  # (1Eh: the object kept)
        return {nh.CLOCK: self.clock, nh.DRAW: self.draw, ("var", 135, nh.CHANCE): self.chance,
                ("var", 135, nh.RARE_CREATURE): -self.rare}[tuple(x)]

    def run(self, parts):
        """Brackets first, then left to right, whole numbers."""
        def one():
            part = parts.pop(0)
            return self.run(parts) if part == "(" else self.term(part)
        total = one()
        while parts:
            sign = parts.pop(0)
            if sign == ")":
                break
            b = one()
            total = {"+": total + b, "-": total - b, "*": total * b, "/": total // (b or 1), "<": int(total < b),
                     ">=": int(total >= b), "==": int(total == b), "and": int(bool(total and b))}[sign]
        return total

    def go(self, at, ends):
        test = True
        while at not in ends:
            op = self.ops[at]
            after = next((n for n in self.order if n > at), None)
            if op.code == nh.IF:
                test = bool(self.term(op.args[0]))
            elif op.code == nh.SET:
                value, where = self.term(op.args[0]), op.args[1]
                if tuple(where) == ("var", 7, nh.CHANCE):
                    self.chance = value
                else:
                    self.draw = value
            at = op.args[0][1] if op.code == nh.GOTO or op.code == nh.ELSE_TO and not test else after
        return at


class Script(unittest.TestCase):
    script = stand_in()

    def setUp(self):
        self.new = nh.with_night(self.script)

    def test_the_rest_stays(self):
        self.assertNotEqual(self.new, self.script)
        same = [(0, nh.ROLL), (nh.ROLL + len(nh.ROLL_CODE), nh.PICK), (nh.PICK + len(nh.PICK_CODE), len(self.script))]
        for a, b in same:
            self.assertEqual(self.new[a:b], self.script[a:b])
        self.assertEqual(nh.with_night(self.new), self.new)  # (once)
        self.assertEqual(nh.with_night(self.script[:-40]), self.script[:-40])  # (another release's)

    def test_the_chance_doubles_at_night(self):
        for hour in range(24):
            for roll in (39, 40, 79, 80):
                run = Run(self.new, hour, chance=40, randoms=[roll])
                hit = run.go(nh.ROLL, (nh.ROLLED, 639)) == nh.ROLLED
                self.assertEqual(hit, roll < (80 if stealth.night_hour(hour) else 40), (hour, roll))

    def pick(self, hour, draw, rare, *randoms):
        run = Run(self.new, hour, draw=draw, rare=rare, randoms=randoms)
        return run.go(nh.PICK, (nh.PICKED, 876)) == nh.PICKED, run.draw

    def test_the_rampager_only_at_night(self):
        for hour in range(24):
            if stealth.night_hour(hour):
                self.assertEqual(self.pick(hour, 49, RAMPAGER, 999), (True, 49))
                self.assertEqual(self.pick(hour, 700, RAMPAGER, nh.TURNED - 1), (True, 0))
                self.assertEqual(self.pick(hour, 700, RAMPAGER, nh.TURNED), (False, 700))
            else:
                for again in (0, nh.REDRAW):
                    self.assertEqual(self.pick(hour, 49, RAMPAGER, again, 0), (False, 50 + again))
                self.assertEqual(self.pick(hour, 700, RAMPAGER, 0), (False, 700))

    def test_other_maps_draws_stay(self):
        for hour in (3, 12):
            self.assertEqual(self.pick(hour, 49, OTHER, 0, 0), (True, 49))
            self.assertEqual(self.pick(hour, 50, OTHER, 0, 0), (False, 50))


@unittest.skipUnless(os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class GameScript(Script):
    @classmethod
    def setUpClass(cls):
        with open(GPLDATA, "rb") as f:
            cls.data = f.read()
        scripts, _ = gpl.load_scripts(cls.data)
        cls.script = scripts["GPL ", nh.SCRIPT]

    def test_the_switch(self):
        key = ("GPL ", nh.SCRIPT)
        self.assertEqual(kalzith.script_chunks(self.data)[key], self.new)
        self.assertNotIn(key, kalzith.script_chunks(self.data, night=False))


if __name__ == "__main__":
    unittest.main()
