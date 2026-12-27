"""Tests for gifts.py: gifts tried on every pack before they fall to the ground."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gifts, gpl
from dsloader.scriptfixes import ACTOR, ENDIF, IF, TEST

GEM, GIVER = ("n", -1348), ("n", -78)
DROP = gpl.encode_op((gifts.DROP, [GEM, ("n", 1), ("var", 130, 0), ("var", 130, 1), ("n", 6), ("n", 0)]))
FIELDS = bytes(256)


def script(talk: bytes = b"", giver=GIVER, item=GEM) -> bytes:
    """A gift as the games write it: if it can't be given, TALK and the item on the ground."""
    test = gpl.encode_op((TEST, [("expr", ["(", ("op", gpl.Op(0, gifts.GIVE, [("n", 1), item, ACTOR, giver])), ")", "==", ("n", 0)])]))
    after = len(test) + 3 + len(talk) + len(DROP)
    return test + gpl.encode_op((IF, [("n", after)])) + talk + DROP + bytes([ENDIF, 0x31])


def run(code: bytes, room=()):
    """What the script does with room in the packs ROOM: who was asked, in order, and what else it did."""
    ops, asked, did = {o.at: o for o in gpl.decode(code, FIELDS)}, [], []
    order = sorted(ops)
    at, true = 0, False
    for _ in range(200):
        op = ops[at]
        following = order[order.index(at) + 1] if at != order[-1] else None
        if op.code == TEST:
            give = op.args[0][1][1][1]
            asked.append(give.args[2])
            true = give.args[2] not in room
        elif op.code == IF and not true:
            following = op.args[0][1]
        elif op.code == gifts.JUMP:
            following = op.args[0][1]
        elif op.code == gifts.PRINT:
            did.append(op.args[1][1])
        elif op.code == gifts.DROP:
            did.append("falls")
        elif op.code == 0x31:
            return asked, did
        at = following
    raise AssertionError("the script never ends")


class Gifts(unittest.TestCase):
    def mended(self, code, script_number=9, sequel=False):
        return gifts.with_gifts(script_number, code, FIELDS, sequel, 0x2C00)

    def test_the_one_talking_first(self):
        self.assertEqual(run(self.mended(script()), room=(ACTOR,)), ([ACTOR], []))

    def test_another_member_with_room(self):
        asked, did = run(self.mended(script()), room=(("n", 2),))
        self.assertEqual((asked, did), ([ACTOR, ("n", 0), ("n", 1), ("n", 2)], []))

    def test_every_pack_full(self):
        for sequel in (False, True):
            asked, did = run(self.mended(script(), sequel=sequel))
            self.assertEqual(len(asked), 5)
            self.assertEqual(did, [gifts.FULL.format("it"), "falls"])

    def test_words_the_giver_has_already(self):
        talk = gpl.encode_op((gifts.PRINT, [("n", 115), ("str", "I will leave it here.")]))
        self.assertEqual(run(self.mended(script(talk)))[1], ["I will leave it here.", "falls"])

    def test_only_a_gift_that_falls_is_touched(self):
        code = script().replace(DROP, b"\x31" * len(DROP))
        self.assertEqual(self.mended(code), code)

    def test_no_room_leaves_the_script_alone(self):
        code = script()
        self.assertEqual(gifts.with_gifts(9, code, FIELDS, False, len(code)), code)

    def test_the_line_fits_what_it_names(self):
        for m in gifts.MADE[False]:
            self.assertTrue(m.name.startswith("the "))


def game(variable: str, *folders: str):
    root = os.environ.get(variable)
    path = os.path.join(root, *folders, "GPLDATA.GFF") if root else ""
    return path if os.path.isfile(path) else None


class RealScripts(unittest.TestCase):
    def check(self, path, sequel, fewest):
        if not path:
            self.skipTest("no game files")
        from dsloader import gff
        with open(path, "rb") as f:
            data = f.read()
        fields = gpl.load_scripts(data)[1]
        changed = gifts.script_chunks(gff.read_gff(data), {}, fields, sequel)
        self.assertGreaterEqual(len(changed), fewest)
        for code in changed.values():
            gpl.decode(code, fields)
        return changed, fields

    def test_shattered_lands(self):
        changed, fields = self.check(game("DSUN_SL"), False, 20)
        for key, at in ((211, 0xAF), (211, 0xF7), (51, 0xA67), (178, 0x12D), (178, 0x253), (187, 0x2117)):
            jumps = [o for o in gpl.decode(changed["GPL ", key], fields) if o.at == at]
            self.assertEqual([o.code for o in jumps], [gifts.JUMP], (key, hex(at)))
        # the Sage's wand is a new item: he holds none
        gives = [e[1].args for o in gpl.decode(changed["GPL ", 211], fields) if o.code == TEST and o.args[0][0] == "expr"
                 for e in o.args[0][1] if isinstance(e, tuple) and e[0] == "op" and e[1].code == gifts.GIVE]
        self.assertNotIn(("n", -78), [g[3] for g in gives if g[1] in (("n", -30120), ("n", -1348))])

    def test_wake_of_the_ravager(self):
        self.check(game("DSUN_WOTR"), True, 15)


if __name__ == "__main__":
    unittest.main()
