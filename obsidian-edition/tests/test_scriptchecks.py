"""Tests for the scripts' ability checks made with their random command (dsloader/scriptchecks.py),
on hand-made scripts."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gff, gpl, scriptchecks

FIELDS = bytes(256)
CHA = ("field", scriptchecks.ACTING, [28])
INT = ("field", scriptchecks.ACTING, [26])


def rand(most: int) -> tuple:
    return ("op", gpl.Op(0, scriptchecks.RANDOM, [("n", most)]))


def script(*conditions) -> bytes:
    """An "if" (18h) for each condition, then a return (15h)."""
    return b"".join(gpl.encode_op((0x18, [("expr", c)])) for c in conditions) + bytes([0x15])


# Chahl's (script 181): "(random(19)) <= CHA", and "(random(19)) <= (CHA - 4)"
SCARS = ["(", rand(19), ")", "<=", CHA]
OTHERS = ["(", rand(19), ")", "<=", "(", CHA, "-", ("n", 4), ")"]
# a secret door (script 69): "((random(19)) + 1) <= (INT - 10)"
DOOR = ["(", "(", rand(19), ")", "+", ("n", 1), ")", "<=", "(", INT, "-", ("n", 10), ")"]
# a guard (script 92): "(((random(10)) + 10) > CHA)", true when the talk fails
GUARD = ["(", "(", "(", rand(10), ")", "+", ("n", 10), ")", ">", CHA, ")"]


class ScriptCheckTests(unittest.TestCase):
    def test_found_by_position(self):
        """Each condition by the position DSCLOG records: past its random command and the N."""
        data = script(SCARS, DOOR)
        found = scriptchecks.find({("GPL ", 181): data}, FIELDS)
        ops = gpl.decode(data, FIELDS)
        rolls = [o.at + scriptchecks.PAST for o in gpl.walk(ops) if o.code == scriptchecks.RANDOM]
        self.assertEqual(sorted(found), sorted(rolls))
        self.assertEqual([(found[at].script, found[at].most, scriptchecks.ABILITIES[found[at].ability])
                          for at in sorted(found)], [("GPL 181", 19, "CHA"), ("GPL 181", 19, "INT")])

    def test_shared_position_left_out(self):
        """Two scripts with a random command at the same position: neither is named."""
        found = scriptchecks.find({("GPL ", 1): script(SCARS), ("GPL ", 2): script(OTHERS)}, FIELDS)
        self.assertEqual(found, {})

    def test_describe(self):
        check = scriptchecks.Check("GPL 181", 19, 5, SCARS)
        self.assertEqual(scriptchecks.describe(check, 12, 14, "Daaki"),
                         ["Daaki CHA check: 0-19 = 12, needs 14 or less (CHA 14) -> success"])
        self.assertEqual(scriptchecks.describe(check, 15, 14, "Daaki")[0][-7:], "failure")
        check = scriptchecks.Check("GPL 181", 19, 5, OTHERS)
        self.assertEqual(scriptchecks.describe(check, 11, 14, "Daaki"),
                         ["Daaki CHA check: 0-19 = 11, needs 10 or less (CHA 14 - 4) -> failure"])
        self.assertIn("always made", scriptchecks.describe(scriptchecks.Check("GPL 181", 19, 5, SCARS), 3, 20, "D")[0])

    def test_die_and_failing_condition(self):
        """A roll plus 1 is a d20; a condition true when the talk fails still says success for a
        roll the score beats."""
        door = scriptchecks.Check("GPL 69", 19, 3, DOOR)
        self.assertEqual(scriptchecks.describe(door, 2, 14, "Cilla"),
                         ["Cilla INT check: d20 = 3, needs 4 or less (INT 14 - 10) -> success"])
        guard = scriptchecks.Check("GPL 92", 10, 5, GUARD)
        self.assertEqual(scriptchecks.describe(guard, 3, 16, "Cilla"),
                         ["Cilla CHA check: 10-20 = 13, needs 16 or less (CHA 16) -> success"])
        self.assertTrue(scriptchecks.describe(guard, 9, 16, "Cilla")[0].endswith("failure"))



class LoadTests(unittest.TestCase):
    """scriptchecks.load reads the file again once it has changed (the Loader writes its copy of
    GPLDATA.GFF at each start: a switch changed moves the scripts' code), and a failed read isn't
    kept for the rest of the session."""

    def test_read_again_when_changed(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "GPLDATA.GFF")
            with open(path, "wb") as f:
                f.write(b"first")
            reads = []

            def found(*_):
                reads.append(1)
                return {len(reads): "check"}
            with mock.patch.object(gpl, "load_scripts", return_value=()), \
                    mock.patch.object(scriptchecks, "find", side_effect=found):
                self.assertEqual(scriptchecks.load(path), {1: "check"})
                self.assertEqual(scriptchecks.load(path), {1: "check"})  # (unchanged: kept)
                with open(path, "wb") as f:
                    f.write(b"the second, longer")
                self.assertEqual(scriptchecks.load(path), {2: "check"})
            with mock.patch.object(gpl, "load_scripts", side_effect=gpl.ScriptError("bad")):
                os.utime(path, (1_000_000, 1_000_000))  # (whole seconds: Windows keeps 100 ns steps)
                self.assertEqual(scriptchecks.load(path), {})
            with mock.patch.object(gpl, "load_scripts", side_effect=OSError("held")):
                os.utime(path, (2_000_000, 2_000_000))
                self.assertEqual(scriptchecks.load(path), {})
            with mock.patch.object(gpl, "load_scripts", return_value=()), \
                    mock.patch.object(scriptchecks, "find", return_value={3: "check"}):
                self.assertEqual(scriptchecks.load(path), {3: "check"})  # (a held file not kept)
            with mock.patch.object(gpl, "load_scripts", side_effect=gff.GffError("cut short")):
                os.utime(path, (3_000_000, 3_000_000))
                self.assertEqual(scriptchecks.load(path), {})
                self.assertEqual(scriptchecks.load(path), {})  # (a bad file: no exception, kept)
        with mock.patch.object(scriptchecks, "game_scripts", return_value=""):
            self.assertEqual(scriptchecks.load(path), {})  # (gone, and no game folder known)
        with tempfile.TemporaryDirectory() as folder:  # (gone: the game's own scripts read instead)
            game = os.path.join(folder, "GAME.GFF")
            with open(game, "wb") as f:
                f.write(b"the game's")
            with mock.patch.object(scriptchecks, "game_scripts", return_value=game), \
                    mock.patch.object(gpl, "load_scripts", return_value=()), \
                    mock.patch.object(scriptchecks, "find", return_value={4: "check"}):
                self.assertEqual(scriptchecks.load(path), {4: "check"})


class SlipTests(unittest.TestCase):
    def check_install(self, env, wake, expected):
        from pathlib import Path
        from dsloader import ravportraits, ravscripts, scriptfixes
        if not os.environ.get(env):
            self.skipTest("needs " + env)
        data = (Path(os.environ[env]) / "GPLDATA.GFF").read_bytes()
        original, fields = gpl.load_scripts(data)
        self.assertEqual(set(scriptchecks.slips(original, fields, wake)), expected)
        if wake:
            patched, _ = ravscripts.script_fixed(data, skip={ravportraits.SKIP})
            scripts, fields = gpl.load_scripts(patched)
        else:
            scripts = original.copy()
            scripts.update(scriptfixes.script_chunks(original, {}))
        self.assertEqual(scriptchecks.slips(scripts, fields, wake), [])

    def test_sl(self):
        self.check_install("DSUN_SL", False, {
            ("GPL 5", 0x705, "random"), ("GPL 69", 0xF61, "xp"), ("GPL 79", 0x914, "xp"),
            ("GPL 80", 0x79C, "mask"), ("GPL 84", 0x19A9, "random"), ("GPL 95", 0xF90, "mask"),
            ("GPL 138", 0x56B, "random"), ("GPL 163", 0x16A, "repeat"), ("GPL 164", 0x266, "random"),
            ("GPL 215", 0x4AE, "random"), ("GPL 215", 0xF5A, "empty"), ("MAS 3", 0x24F, "source")})

    def test_wake(self):
        self.check_install("DSUN_WOTR", True, {
            ("GPL 99", 0x160, "mask"), ("GPL 107", 0x165, "mask"), ("GPL 107", 0x1140, "mask"),
            ("GPL 235", 0x188, "empty"), ("GPL 245", 0x713, "xp"), ("GPL 324", 0xA0A, "xp")})


if __name__ == "__main__":
    unittest.main()
