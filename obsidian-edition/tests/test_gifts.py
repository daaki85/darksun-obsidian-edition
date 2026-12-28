"""Tests for gifts.py: gifts tried on every pack before they fall to the ground."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gifts, gpl
from dsloader.scriptfixes import ACTOR, ELSE, ENDIF, IF, TEST

GEM, GIVER = ("n", -1348), ("n", -78)
DROP = gpl.encode_op((gifts.DROP, [GEM, ("n", 1), ("var", 130, 0), ("var", 130, 1), ("n", 6), ("n", 0)]))
FIELDS = bytes(256)
SHOWN = {gifts.MORE: "a wait", gifts.CLEAR: "cleared"}
FACE = gpl.encode_op((gifts.FACE, [("n", 49)]))


def script(talk: bytes = b"", giver=GIVER, item=GEM) -> bytes:
    """A gift as the games write it: if it can't be given, TALK and the item on the ground."""
    test = gpl.encode_op((TEST, [("expr", ["(", ("op", gpl.Op(0, gifts.GIVE, [("n", 1), item, ACTOR, giver])), ")", "==", ("n", 0)])]))
    after = len(test) + 3 + len(talk) + len(DROP)
    return test + gpl.encode_op((IF, [("n", after)])) + talk + DROP + bytes([ENDIF, 0x31])


def run(code: bytes, room=(), has=True):
    """What the script does with room in the packs ROOM: who was asked, in order, and what else it did. HAS: whether the
    giver has the item; a new one (from nobody) always is."""
    ops, asked, did = {o.at: o for o in gpl.decode(code, FIELDS)}, [], []
    order = sorted(ops)
    at, true = 0, False
    for _ in range(200):
        op = ops[at]
        following = order[order.index(at) + 1] if at != order[-1] else None
        if op.code == TEST:
            give = op.args[0][1][1][1]
            asked.append(give.args[2])
            true = give.args[2] not in room or not (has or give.args[3] == gifts.NEW)
        elif op.code == IF and not true:
            following = op.args[0][1]
        elif op.code == gifts.JUMP:
            following = op.args[0][1]
        elif op.code == gifts.PRINT:
            did.append(op.args[1][1] if op.args[1][0] == "str" else SHOWN[op.args[1]])
        elif op.code == gifts.DROP:
            did.append("falls")
        elif op.code == 0x31:
            return asked, did
        at = following
    raise AssertionError("the script never ends")


def block(code: bytes, fields: bytes, at: int, room, others: bool):
    """What the script does from AT to the end of the IF there, as the game reads it (B0DBh, B141h: each IF keeps its
    result, and an ELSE runs only after one that was false): the items given to a pack in ROOM, and every other command.
    Tests of anything but a gift come out as OTHERS."""
    ops = gpl.decode(code, fields)
    place = {o.at: i for i, o in enumerate(ops)}
    did, depth, true = [], [], False
    i = place[at]
    for _ in range(3000):
        op = ops[i]
        i += 1
        if op.code == TEST:
            give = gifts._asked(op) or members(op)
            true = others
            if give:
                true = give[2] not in room
                if not true:
                    did.append(("given", plain(give[1])))
        elif op.code == IF:
            depth.append(true)
            if not true:
                i = place[op.args[0][1]]
        elif op.code == ELSE:
            if depth[-1]:
                i = place[op.args[0][1]]
        elif op.code == ENDIF:
            depth.pop()
            if not depth:
                return did
        elif op.code == gifts.JUMP:
            i = place[op.args[0][1]]
        elif op.code == 0x31:
            return did + ["the end"]
        else:
            did.append((op.code, plain(op.args)))
    raise AssertionError("the script never ends")


def plain(args) -> str:
    """A command's values without the places of the commands inside them."""
    return re.sub(r"at=\d+", "", str(args))


def members(op):
    """The mend's own tests, of the packs asked after the first."""
    e = op.args[0][1] if len(op.args) == 1 and op.args[0][0] == "expr" else []
    give = e[1][1] if len(e) == 5 and isinstance(e[1], tuple) and e[1][0] == "op" else None
    return give.args if give and give.code == gifts.GIVE else None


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
            self.assertEqual(asked, [ACTOR, *(("n", n) for n in range(4))] * 2)
            self.assertEqual(did, [gifts.FULL.format("it"), "a wait", "cleared", "falls"])

    def test_a_giver_without_it(self):
        """The bone crank that not every guard at the Skull Temple carries: a new one, to the one talking."""
        asked, did = run(self.mended(script()), room=(ACTOR,), has=False)
        self.assertEqual((asked[-1], did), (ACTOR, []))

    def test_words_the_giver_has_already(self):
        talk = gpl.encode_op((gifts.PRINT, [("n", 115), ("str", "I will leave it here.")]))
        self.assertEqual(run(self.mended(script(talk)))[1], ["I will leave it here.", "falls"])

    def test_a_wait_is_no_word_of_the_givers(self):
        """The Outcast's silk armor (GPL 201, 24B5h): a wait and a cleared box stood before the DROP, and it fell unsaid."""
        wait, clear = (gpl.encode_op((gifts.PRINT, [("n", 115), w])) for w in (gifts.MORE, gifts.CLEAR))
        for talk, before in ((wait + clear, ["a wait", "cleared"]), (clear, ["cleared"])):
            code = self.mended(script(talk))
            self.assertEqual(run(code)[1], [*before, gifts.FULL.format("it"), "a wait", "cleared", "falls"])
            self.assertEqual(run(code, room=(("n", 1),))[1], [])

    def test_other_ways_to_write_it(self):
        """Asked as "less than one", more than one of it, or laid down from the giver's own things."""
        def written(sign, value, many, down):
            test = gpl.encode_op((TEST, [("expr", ["(", ("op", gpl.Op(0, gifts.GIVE, [("n", many), GEM, ACTOR, GIVER])), ")", sign, ("n", value)])]))
            return test + gpl.encode_op((IF, [("n", len(test) + 3 + len(down))])) + down + bytes([ENDIF, 0x31])
        his = gpl.encode_op((gifts.HIS_DROP, [("n", 1), GEM, GIVER]))
        for code in (written("<", 1, 1, DROP), written("==", 0, 6, DROP), written("==", 0, 1, his)):
            self.assertEqual(run(self.mended(code), room=(("n", 1),))[0], [ACTOR, ("n", 0), ("n", 1)])

    def test_the_line_is_seen(self):
        """After a CLEAR a line alone was never drawn: it gets a box, and the speaker's face comes back. Beside words it joins them."""
        said = gpl.encode_op((gifts.PRINT, [("n", 115), ("str", "Here. ")]))
        cleared = b"".join(gpl.encode_op((gifts.PRINT, [gifts.NARRATOR, w])) for w in (gifts.MORE, gifts.CLEAR))
        line = gpl.encode_op((gifts.PRINT, [gifts.NARRATOR, ("str", gifts.FULL.format("it"))]))
        for before, words in ((FACE + said + cleared, bytes([gifts.NARRATES]) + line + cleared + FACE), (FACE + said, line)):
            # (the script's own addresses move by what stands before it)
            code = script()
            jump = code.index(bytes([IF])) + 1
            code = before + code[:jump] + (int.from_bytes(code[jump:jump + 2], "big") + len(before)).to_bytes(2, "big") + code[jump + 2:]
            now = self.mended(code)
            self.assertIn(words, now)
            self.assertEqual(now.count(bytes([gifts.NARRATES]) + line), int(words != line))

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
        self.goes_on(gff.read_gff(data), changed, fields, sequel)
        return changed, fields

    def goes_on(self, chunks, changed, fields, sequel):
        """With the talker's pack full and another's not, each script does all it does with room in the talker's: the next
        gift or the talk's end stood in an ELSE that was passed over (13 places)."""
        chained = 0
        for key in changed:
            code = chunks[key]
            sites = {r.at for r in gifts._sites(key[1], code, gpl.decode(code, fields), sequel)}
            for at in sorted(sites):
                if code[at] != TEST or (not sequel and (key[1], at) in gifts.NOT_HIS[False]):
                    continue
                for others in (False, True):
                    with self.subTest(script=key[1], at=hex(at), others=others):
                        own = block(code, fields, at, (ACTOR, gifts.PARTY), others)
                        self.assertEqual(block(changed[key], fields, at, (("n", 2),), others), own)
                        self.assertEqual(block(changed[key], fields, at, (ACTOR, gifts.PARTY), others), own)
                chained += sum(1 for d in own if d[0] == "given") > 1
        self.assertGreaterEqual(chained, 5)

    def test_shattered_lands(self):
        changed, fields = self.check(game("DSUN_SL"), False, 20)
        for key, at in ((211, 0xAF), (211, 0xF7), (51, 0xA67), (178, 0x12D), (178, 0x253), (187, 0x2117), (29, 0xE09), (35, 0x8A2), (88, 0x9C)):
            jumps = [o for o in gpl.decode(changed["GPL ", key], fields) if o.at == at]
            self.assertEqual([o.code for o in jumps], [gifts.JUMP], (key, hex(at)))
        self.unseen(changed, fields, False)
        for key in (62, 66, 107, 201):  # (only a wait or a cleared box before the DROP: they fell unsaid)
            self.assertIn(gifts.FULL.format("it"), [o.args[1][1] for o in gpl.decode(changed["GPL ", key], fields) if o.code == gifts.PRINT], key)
        arrows = [o.args[1] for o in gpl.decode(changed["GPL ", 178], fields) if o.code == gifts.DROP and o.args[0] == ("n", -2274)]
        self.assertEqual(arrows, [("n", 6)])  # (all of the archery prize falls, not one arrow)
        # the Sage's wand is a new item: he holds none
        gives = [e[1].args for o in gpl.decode(changed["GPL ", 211], fields) if o.code == TEST and o.args[0][0] == "expr"
                 for e in o.args[0][1] if isinstance(e, tuple) and e[0] == "op" and e[1].code == gifts.GIVE]
        self.assertNotIn(("n", -78), [g[3] for g in gives if g[1] in (("n", -30120), ("n", -1348))])

    def test_wake_of_the_ravager(self):
        changed, fields = self.check(game("DSUN_WOTR"), True, 15)
        self.unseen(changed, fields, True)
        # (Zydeko lays down the sphere he was lent, #1859; the crate's ichor is tried on every pack, #1860)
        falls = [o.args[0] for o in gpl.decode(changed["GPL ", 231], fields) if o.code == gifts.DROP]
        self.assertIn(("n", -3108), falls)
        self.assertEqual(falls.count(("n", -3104)), 1)  # (the powder itself, when that is what he had)
        self.assertEqual(changed["GPL ", 89][0xCAE], gifts.JUMP)

    def unseen(self, changed, fields, sequel):
        """A gift nothing asked after: every pack is tried, then it is said and on the ground."""
        for (script, at), (item, name) in gifts.UNSEEN[sequel].items():
            code = changed["GPL ", script]
            self.assertEqual(code[at], gifts.JUMP, (script, hex(at)))
            detour = [o for o in gpl.decode(code, fields) if o.at >= int.from_bytes(code[at + 1:at + 3], "big")]
            words = next(i for i, o in enumerate(detour) if o.code == gifts.PRINT and o.args[1] == ("str", gifts.FULL.format(name)))
            self.assertEqual(next(o.args[0] for o in detour[words:] if o.code == gifts.DROP), ("n", -item))
            self.assertGreaterEqual(len([o for o in detour[:words] if o.code == TEST]), 5)


if __name__ == "__main__":
    unittest.main()
