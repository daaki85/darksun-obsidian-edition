"""The scripts' sums go left to right: "clock > last + 20" is "(clock > last) + 20", always true. The places where that was a
fault, mended: Alhena's call in Wake of the Ravager and Shattered Lands' Wand of Metal Detection."""

import unittest

from dsloader import gpl, ravscripts, scriptfixes

SUMS = {">": lambda a, b: int(a > b), "<": lambda a, b: int(a < b), "+": lambda a, b: a + b,
        "-": lambda a, b: a - b, "*": lambda a, b: a * b}


def reckon(tokens, values):
    """An expression as the game works it out: left to right, brackets first."""
    def run(at):
        total, sign = None, None
        while at < len(tokens) and tokens[at] != ")":
            t = tokens[at]
            if t == "(":
                value, at = run(at + 1)
            elif t in SUMS:
                sign, at = t, at + 1
                continue
            else:
                value = t[1] if t[0] == "n" else values[t[1:]]
            total = value if total is None else SUMS[sign](total, value)
            at += 1
        return total, at
    return run(0)[0]


def expression(code):
    return gpl.op_at(code, 0).args[0][1]


class LeftToRightTests(unittest.TestCase):
    def test_alhena_waits_twenty_seconds_between_calls(self):
        fixes = [f for name, f in ravscripts.SCRIPT_FIXES.items() if name.startswith("alhena_waits_")]
        self.assertEqual(4, len(fixes))
        for script, _, was, now in fixes:
            self.assertEqual((56, len(was)), (script, len(now)))
            for since in (0, 1, 20, 21, 500):
                clock = {(137, 41): 90000 + since, (138, 5): 90000}
                self.assertEqual(since > 20, bool(reckon(expression(now), clock)), since)
            self.assertTrue(reckon(expression(was), {(137, 41): 90000, (138, 5): 90000}))  # (the fault)

    def test_the_wand_names_the_way_the_metal_lies(self):
        tests = {r.at: expression(r.now) for r in scriptfixes.REPAIRS if r.script == 85 and r.at > 0x229 and r.now[0] == scriptfixes.TEST}
        west, east, south, north = (tests[at] for at in (0x27A, 0x291, 0x2A8, 0x2C0))
        for dx in range(-9, 10):  # (the metal from the wand's user; a map's rows go down, so more is south)
            for dy in range(-9, 10):
                at = {(130, 0): 50 + dx, (130, 1): 50 + dy, (130, 2): 50, (130, 3): 50}
                for margin in (0, 1, 2):
                    at[130, 4] = at[130, 5] = margin
                    self.assertEqual([dx < -margin, dx > margin, dy > margin, dy < -margin],
                                     [bool(reckon(e, at)) for e in (west, east, south, north)], (dx, dy, margin))


if __name__ == "__main__":
    unittest.main()
