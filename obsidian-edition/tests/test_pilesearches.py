"""Each pile, wardrobe and hole with a count for itself (pilesearches.py), on scripts shaped as the
game's: its first command, the count and what follows, at the game's places."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gpl, pilesearches as p
from dsloader.kalzith import _Script
from test_elvenleader import FIELDS

NOTHING = gpl.encode_op((0x2A, []))
QUESTION = (p.SAY, [("n", 98), ("str", "Search through it? ")])


def script(number, count=None):
    """Script NUMBER's searches, each at its places, with one-byte commands between."""
    out = bytearray()
    for search in p.SEARCHES[number]:
        for at, op in ((search.start, QUESTION), (search.counts, (p.INCREASE, [("var", 135, count or search.number)]))):
            out += NOTHING * (at - len(out)) + gpl.encode_op(op)
    return bytes(out + NOTHING * 3) + _Script().bytes(end=True)


class PileSearchTests(unittest.TestCase):
    def run_part(self, code, at, field, number):
        """The commands from AT until they come back into the game's: the field and the number after."""
        ops = {o.at: o for o in gpl.decode(code, FIELDS)}
        order = sorted(ops)
        end, numbers, passed = len(script(self.number)), {number[0]: number[1]}, True

        def value(arg):
            if arg[0] == "expr":
                a, sign, b = (value(x) if isinstance(x, tuple) else x for x in arg[1])
                return {"<": a < b, "+": a + b, "-": a - b}[sign]
            return {"n": lambda: arg[1], "field": lambda: field, "var": lambda: numbers[arg[2]]}[arg[0]]()

        at = ops[at].args[0][1]
        said = []
        while at >= end:
            op, after = ops[at], order[order.index(at) + 1] if at != order[-1] else None
            if op.code == p.GOTO:
                return field, numbers[number[0]], said, op.args[0][1]
            if op.code == p.TEST:
                passed = value(op.args[0])
            elif op.code == 0x3E and not passed or op.code == 0x3F and passed:
                after = op.args[0][1]
            elif op.code == p.SET:
                if op.args[1] == p.PILE:
                    field = value(op.args[0])
                else:
                    numbers[op.args[1][2]] = value(op.args[0])
            elif op.code == p.INCREASE:
                numbers[op.args[0][2]] += 1
            elif op.code == p.SAY:
                said.append(op.args)
            at = after
        self.fail("no way back")

    def searched(self, number, search, field, kind_count):
        """One search that finds something: the pile's field after it and the count at the roll."""
        self.number = number
        stock = script(number)
        code = p.with_counts(number, stock, FIELDS)
        self.assertNotEqual(code, stock)
        ops = gpl.decode(stock, FIELDS)
        after = {a.at: b.at for a, b in zip(ops, ops[1:])}
        kept, count, said, back = self.run_part(code, search.start, field, (search.number, kind_count))
        self.assertEqual((kept, said, back), (field, [QUESTION[1]], after[search.start]))
        kept, _, _, back = self.run_part(code, search.counts, field, (search.number, count))
        self.assertEqual(back, after[search.counts])
        return kept, count

    def test_piles_count_for_themselves(self):
        """Six finds, from 0 whatever the files' value and the kind's count (an old save's) were."""
        for search in p.SEARCHES[8]:
            for field in (0, 1, 2, 3, 4):
                for find in range(6):
                    field, count = self.searched(8, search, field, 6)
                    self.assertEqual(count, find)
                self.assertEqual(self.searched(8, search, field, 0)[1], 6)  # (the game's test: over 5)

    def test_a_hole_has_one_hit(self):
        search, = p.SEARCHES[57]
        field, count = self.searched(57, search, 0, 7)
        self.assertEqual(count, 0)
        self.assertEqual(self.searched(57, search, field, 0)[1], 7)  # (the game's test: over 6)

    def test_nothing_moves(self):
        """The game's commands between stay where they are: the dice log tells the rolls by their places."""
        for number, searches in p.SEARCHES.items():
            stock = script(number)
            code = p.with_counts(number, stock, FIELDS)
            written = {search[i] for search in searches for i in (0, 1)}
            for a, b in zip(gpl.decode(stock, FIELDS), gpl.decode(code[:len(stock)], FIELDS)):
                if a.at in written:
                    break
                self.assertEqual((a.at, a.code), (b.at, b.code))
            self.assertLessEqual(written, {o.at for o in gpl.decode(code, FIELDS) if o.code == p.GOTO})

    def test_once(self):
        code = p.with_counts(8, script(8), FIELDS)
        self.assertEqual(p.with_counts(8, code, FIELDS), code)

    def test_other_script_unchanged(self):
        """A script counting in another number, or too short, is left as it is."""
        for other in (script(8, count=30), NOTHING * 20):
            self.assertEqual(p.with_counts(8, other, FIELDS), other)
        self.assertEqual(p.script_chunks({}, FIELDS, {}), {})
        chunks = {("GPL ", n): script(n) for n in p.SEARCHES}
        self.assertEqual(set(p.script_chunks(chunks, FIELDS, {})), set(chunks))
        mine = {("GPL ", 57): NOTHING * 20}  # (the Loader's changes so far come first)
        self.assertEqual(set(p.script_chunks(chunks, FIELDS, mine)), {("GPL ", 8)})


if __name__ == "__main__":
    unittest.main()
