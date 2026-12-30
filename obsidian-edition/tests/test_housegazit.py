"""The second half of House Gazit's quest (dsloader/housegazit.py): its script, its lines and, with Wake of the
Ravager's files (DSUN_WOTR), the game's own scripts turned to it."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import dataitems, gff, gpl, kalzith, ravager, ravscripts  # noqa: E402
from dsloader import housegazit as hg  # noqa: E402

RAV = os.environ.get("DSUN_WOTR", "")
JUMPS = (0x13, 0x3E, 0x3F, 0x63, 0x64)
SETS = lambda kind, n: ("var", {"flag": 13, "number": 7}[kind], n)  # noqa: E731
LINES = [value for name, value in vars(hg).items() if name.isupper() and isinstance(value, str) and " " in value]


class Lines(unittest.TestCase):
    def test_each_fits_its_box(self):
        """Four lines of 45 characters a box, plain keyboard characters (WRITING-STYLE.md, the boxes and their limits)."""
        self.assertGreater(len(LINES), 20)
        for line in LINES:
            with self.subTest(line):
                self.assertTrue(line.isascii() and line.isprintable())
                self.assertLessEqual(len(line), 170)
                self.assertNotRegex(line, r"!!|--\S|\S--|\"")

    def test_replies(self):
        for reply in (hg.TO_GAZIT, hg.TO_DARK, hg.STAY, hg.COMING, hg.BACK, hg.DIE, hg.ASK_RITUAL, hg.ASK_STOP):
            self.assertLessEqual(len(reply), 48, reply)


class Patch(unittest.TestCase):
    def test_nothing_is_changed_by_halves(self):
        for chunks in ({}, {kalzith.ENTRIES: b""}, {kalzith.ENTRIES: b"", ("GPL ", hg.SCRIPT): b"taken"}):
            before = dict(chunks)
            self.assertEqual(hg.script_chunks(chunks, ravscripts.SEQUEL_LONGEST), {})
            self.assertEqual(chunks, before)

    def test_a_garzak_not_the_games_is_left_alone(self):
        self.assertEqual(hg.object_chunks({}), {})
        self.assertEqual(hg.object_chunks({("RDFF", 229): b"\0" * 12}), {})


@unittest.skipUnless(RAV and os.path.isfile(os.path.join(RAV, ravager.SCRIPT_FILE)), "needs Wake of the Ravager (DSUN_WOTR)")
class Scripts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(RAV, ravager.SCRIPT_FILE), "rb") as f:
            data = f.read()
        fixed, cls.done = ravscripts.script_fixed(data)
        without, cls.left = ravscripts.script_fixed(data, skip={hg.SKIP})
        cls.game, _ = gpl.load_scripts(data)
        cls.scripts, cls.types = gpl.load_scripts(fixed)
        cls.without, _ = gpl.load_scripts(without)
        cls.changed = [key for key, code in cls.scripts.items() if cls.without.get(key) != code]
        cls.tables = [gff.read_gff(x).get(kalzith.ENTRIES) for x in (without, fixed)]

    def ops(self, script, kind="GPL "):
        return gpl.decode(self.scripts[(kind, script)], self.types)

    def test_it_is_in_or_left_out_whole(self):
        self.assertIn(hg.SKIP, self.done)
        self.assertNotIn(hg.SKIP, self.left)
        self.assertNotIn(("GPL ", hg.SCRIPT), self.without)
        self.assertEqual({key for key in self.changed},
                         {("GPL ", hg.SCRIPT)} | {("GPL ", r.script) for r in hg.DETOURS} | {("MAS ", r.script) for r in hg.MASTERS})

    def test_every_jump_lands_on_a_command(self):
        for key in self.changed:
            ops = gpl.decode(self.scripts[key], self.types)
            starts = {op.at for op in ops}
            for op in ops:
                if op.code in JUMPS and op.args and op.args[0][0] == "n":
                    self.assertIn(op.args[0][1], starts, f"{key} at {op.at:X}h")
                for reply in op.args[0]["replies"] if op.code == 0x48 and isinstance(op.args[0], dict) else ():
                    self.assertIn(reply["goto"][1], starts, f"{key} at {op.at:X}h")

    def test_calls_land_on_our_parts(self):
        for key in self.changed:
            for op in gpl.walk(gpl.decode(self.scripts[key], self.types)):
                if op.code in (0x14, 0x1B, 0x65, 0x6D, 0x6E) and op.args[1:2] == [("n", hg.SCRIPT)]:
                    self.assertIn(op.args[0][1], hg.AT.values(), f"{key} at {op.at:X}h")

    def test_the_tables_old_entries_keep_their_numbers(self):
        """A save keeps a trigger by its entry's number: ours come after all others'."""
        before, after = self.tables
        self.assertTrue(after.startswith(before))
        added = [(at, script) for _, at, script in kalzith.ENTRY.iter_unpack(after[len(before):])]
        self.assertCountEqual(added, [(hg.AT[part], hg.SCRIPT) for part in hg.TRIGGERS])

    def test_our_number_and_flag_are_free(self):
        for key, code in self.game.items():
            for op in gpl.walk(gpl.decode(code, self.types)):
                for used in (SETS("number", hg.GARZAK), SETS("flag", hg.PAID), ("var", 135, hg.GARZAK), ("var", 141, hg.PAID)):
                    self.assertNotIn(used, op.args, f"{key} at {op.at:X}h")

    def test_acar_pays_once(self):
        """His reply is offered only while he hasn't paid, and the flag is set before the first gift."""
        ops = self.ops(128)
        paid = next(op.at for op in ops if op.code == 0x16 and op.args[1] == SETS("flag", hg.PAID))
        after = [op for op in ops if op.at > paid]
        self.assertLess(next(i for i, op in enumerate(after) if op.args[:2] == [("n", 0), ("var", 14, 7)]),
                        next(i for i, op in enumerate(after) if op.code == 0x64))  # (gone from the open menu too)
        asks = [op for op in ops if op.code == 0x18 and op.args == [hg._flag(hg.PAID, 0)]]
        self.assertEqual(len(asks), 1)

    def test_the_ending_is_reached(self):
        """The flags SSI's own scripts wait for are set: the psurlons stopped, and the jann gone empties their camp."""
        sets = lambda script, flag: [op for op in gpl.walk(self.ops(script))  # noqa: E731
                                     if op.code == 0x16 and op.args == [("n", 1), SETS("flag", flag)]]
        self.assertEqual(len(sets(hg.SCRIPT, hg.SHUT)), 1)
        self.assertEqual([k for k, code in self.game.items() for op in gpl.walk(gpl.decode(code, self.types))
                          if op.code == 0x16 and op.args[1:] == [SETS("flag", hg.SHUT)]], [])
        gone = [op.args[0] for op in self.ops(74) if op.code == 0x5E and op.args[1] == ("n", hg.NOWHERE)]
        for who in hg.CAMP:
            self.assertIn(("n", who), gone)

    def test_garzaks_own_sheet(self):
        """The adept's dice are his alone: his guards keep theirs."""
        with open(os.path.join(RAV, "OBJEX.GFF"), "rb") as f:
            chunks = gff.read_gff(f.read())
        made = hg.object_chunks(chunks)
        self.assertEqual(list(made), [("RDFF", -hg.GARZAK_OBJ)])
        records, _ = dataitems.records(made[("RDFF", -hg.GARZAK_OBJ)])
        self.assertEqual(records[1].number, hg.SHEET_NUMBER)
        self.assertNotEqual(records[1].data, dataitems.records(chunks[("RDFF", -hg.GARZAK_OBJ)])[0][1].data)


if __name__ == "__main__":
    unittest.main()
