"""Gifts that no longer fall to the ground without a word (the games' scripts, both games; the playtests of 2026-12-27).

A person's gift is the script command 39h: so many items of an object, into the pack of the one talking, from
the giver or new. When it returns 0 (that pack is full, or the giver hasn't got it), most scripts leave the item on the ground (25h), many without a
word, and at night a gem is a few dark dots there. In the Loader's copy such a gift tries the other members' packs
next (things 0 to 3 of the map are the party's). Only with every pack full does it fall as before, and where the
script says nothing of it a line does. A place whose giver says so keeps its words.

Shattered Lands only:

- The Red Sands Sage's wand and gem were given from his own things, but his record holds neither, so both always
  fell. They are new items now, and so is the scroll that the Undead's zombie hands over (GPL 51), which nobody ever got.
- MADE: what the script makes for the party and only laid at its feet goes into a pack too.

Both games: a few gifts were never looked at, so with that pack full the thing was gone for good (UNSEEN), and two
scripts laid down something else than what they had failed to give (MIS_LAID: #1859).
"""

from typing import Dict, Iterator, List, NamedTuple, Optional, Tuple

from . import gpl
from .scriptfixes import ACTOR, ELSE, IF, JUMP, ENDIF, PRINT, TEST, Repair, flow, repaired

GIVE, DROP, HIS_DROP = 0x39, 0x25, 0x2F  # (2Fh: the giver lays down what he has: how many, what, who)
ELSE_SIZE = 3  # (the command and where it goes when its IF was true)
NEW, PARTY = ("n", 9999), ("n", 32766)  # (from nobody: a new item; to the party)
MEMBERS = 4  # (things 0 to 3 of the map)
NARRATOR = ("n", 98)
NARRATES, FACE = 0x2A, 0x54  # (the box is the narrator's; a person's, with the face)
MORE, CLEAR = ("var", 0x86, 2), ("var", 0x86, 3)  # (printed: a wait for a click, the box cleared)
ENDS = (0x15, 0x19, 0x31)  # (what a part of a script ends with)
FULL = "Your packs are full, so {} stays on the ground. "


class Made(NamedTuple):
    script: int
    at: int  # the script's DROP
    item: int  # its object
    name: str
    before: str = ""  # what the script never said of it


MADE = {False: (
    Made(178, 0x12D, 30109, "the rod"),  # (from the forge)
    Made(178, 0x253, 1552, "the extract", "You mix the pith with the concoctions by the wall."),  # (Father Garyn's)
    Made(187, 0x2117, 1189, "the shield"),  # ("Yes, I have it right here.")
    Made(29, 0xE09, 1069, "the wine"),  # ("Here is the wine I promised." Two of them)
    Made(35, 0x8A2, 1013, "the sword"),  # ("Here, I'll give you this sword")
    Made(88, 0x9C, 2011, "the statue piece"),  # (bought from the ssurrans)
), True: ()}

# {(script, its test of the gift): (the giver, the item, its name)}: a giver who doesn't have it
NOT_HIS = {False: {(211, 0xAF): (-78, 30120, "the wand"), (211, 0xF7): (-78, 1348, "the gem")}, True: {}}

# {(script, its gift that nothing asks after): (the object, its name)}. With no room it falls now, its line said.
UNSEEN = {False: {
    (51, 0xA67): (30055, "the scroll"),  # (the Undead's zombie: from his own things, where there is none)
    (66, 0x1408): (30029, "the bottle"),  # (the genie's)
    (101, 0xBE6): (30029, "the bottle"),
    (141, 0x1875): (30119, "the water pot"),  # (bought: the ceramics were gone too)
    (184, 0x46F): (31018, "the fruit"),  # (for a jar any member carried)
}, True: {
    (38, 0xF6B): (31981, "the fruit"),  # (Dariya's)
    (38, 0xF78): (31972, "the fruit"),
    (72, 0x73E): (1705, "the tapestry"),  # (asked back from the weaver)
    (241, 0x415): (3018, "the egg"),
}}

# {(script, its DROP): (its start, and what it should have been)}, where it laid down something else than it had failed to give
MIS_LAID = {False: {
    (178, 0x7A6): (bytes.fromhex("259108e28f01"), bytes.fromhex("259108e28f06")),  # (the archery prize: six arrows, and one fell)
}, True: {  # (Zydeko's: the party's glass sphere, 3108, came back as glass powder, 3104: #1859)
    (231, 0x1001): (bytes.fromhex("25910c208f01"), bytes.fromhex("25910c248f01")),
}}

# {(script, its test of the gift): the object}, where the script asks for it by a reference it kept (1Eh, 1Fh)
KEPT = {False: {}, True: {(89, 0xCAE): 3139}}  # (the mine crate's ichor, #1860)


def _give(item, to, giver, many=("n", 1)) -> tuple:
    return ("op", gpl.Op(0, GIVE, [many, item, to, giver]))


def _fails(give: tuple) -> bytes:
    return gpl.encode_op((TEST, [("expr", ["(", give, ")", "==", ("n", 0)])]))


def _chain(item, giver, first=None, many=("n", 1)) -> List:
    """The gift tried on each pack (FIRST's before the party's): to "got" once one has it, on from here if none does."""
    parts: List = []
    for to in ([first] if first else []) + [("n", n) for n in range(MEMBERS)]:
        parts += [_fails(_give(item, to, giver, many)), (IF, "got"), bytes([ENDIF])]
    return parts


def _says(text: str) -> bytes:
    return gpl.encode_op((PRINT, [NARRATOR, ("str", text)]))


def _words(name: str, ops: List, i: int) -> bytes:
    """The line on a full pack, as the script's command I fails: in the box a speaker's words stand in, or, with none
    there (after a CLEAR a line alone was never drawn: seen in play), in one of its own, the speaker's face put back after it."""
    line = _says(FULL.format(name))
    said = next((op for op in reversed(ops[:i]) if op.code in (PRINT, NARRATES, *ENDS)), None)
    if said and said.code == PRINT and said.args[1][0] == "str":
        return line
    face = next((op for op in reversed(ops[:i]) if op.code in (NARRATES, FACE)), None)
    return (bytes([NARRATES]) + line + b"".join(gpl.encode_op((PRINT, [NARRATOR, w])) for w in (MORE, CLEAR))
            + (gpl.encode_op((FACE, face.args)) if face and face.code == FACE else b""))


def _asked(op) -> Optional[list]:
    """What the test OP gives, if it is "this couldn't be given": [how many, item, to, giver]."""
    if op.code != TEST or len(op.args) != 1 or op.args[0][0] != "expr":
        return None
    e = list(op.args[0][1])
    if len(e) == 5 and e[0] == "(" and e[2] == ")":
        e[:3] = [e[1]]
    if len(e) != 3 or tuple(e[1:]) not in (("==", ("n", 0)), ("<", ("n", 1))) or not isinstance(e[0], tuple) or e[0][0] != "op":
        return None
    give = e[0][1]
    return give.args if give.code == GIVE and give.args[0][0] == "n" and give.args[2] in (ACTOR, PARTY) else None


def _same(a, b) -> bool:
    return a == b or gpl.encode_expr(a) == gpl.encode_expr(b)  # (a number may be written two ways)


def _laid(op) -> Optional[tuple]:
    """What the command OP lays on the ground: a DROP, the giver's own, or one inside a test (is there room here?)."""
    if op.code == DROP:
        return op.args[0]
    if op.code == HIS_DROP:
        return op.args[1]
    if op.code == TEST and op.args[0][0] == "expr":
        inner = (e[1] for e in op.args[0][1] if isinstance(e, tuple) and e[0] == "op")
        return next((d.args[0] for d in inner if d.code == DROP), None)
    return None


def _sites(script: int, code: bytes, ops: List, sequel: bool) -> Iterator[Tuple[Repair, Repair]]:
    """Each gift of the script that may fall: the repair, and the same without its words (for a script with little room)."""
    made = {m.at: m for m in MADE[sequel] if m.script == script}
    for i, op in enumerate(ops[:-2]):
        if op.at in made and op.code == DROP and op.args[0] == ("n", -made[op.at].item):
            end = ops[i + 1].at
            drop = code[op.at:end]
            mine = made[op.at]
            for words in (_words(mine.name, ops, i), b""):
                now, relocate = flow(_says(mine.before) if mine.before else b"", *_chain(op.args[0], NEW, ACTOR, many=op.args[1]), words, drop, (JUMP, end),
                                     ("label", "got"), bytes([ENDIF]))
                yield Repair(script, op.at, drop, now, f"gift {script}:{op.at:X}", relocate)
            continue
        asked = _asked(op)
        if asked is None or ops[i + 1].code != IF:
            continue
        many, item, to, giver = asked
        kept = KEPT[sequel].get((script, op.at))
        # (a wait or a cleared box alone is no word of the giver's: the Outcast's silk armor fell unsaid. They come first, then the line)
        waits = i + 2
        while waits < len(ops) and ops[waits].code == PRINT and ops[waits].args[1] in (MORE, CLEAR):
            waits += 1
        body, says = waits, False
        while body < len(ops) and ops[body].code not in (IF, ENDIF) and _laid(ops[body]) is None:
            says = says or ops[body].code == PRINT
            body += 1
        laid = _laid(ops[body]) if body < len(ops) else None
        if laid is None or not _same(laid, ("n", -kept) if kept else item):
            continue
        who, what, name = NOT_HIS[sequel].get((script, op.at), (0, 0, "it"))
        if (giver, item) == (("n", who), ("n", -what)):
            giver = NEW
        was = code[op.at:ops[i + 2].at]
        after = ops[i + 1].args[0][1]  # (where the script goes on with the gift given)
        # (an ELSE there, the next gift or the talk's end, runs only when its IF was false; that one was true here, with
        # the first pack full, so a gift another pack took goes into the ELSE itself. Seen in review, 2026-12-27)
        got = after + ELSE_SIZE if code[after] == ELSE else after
        # (not every guard at the Skull Temple carries the bone crank he hands over, and with packs all but empty it fell
        # as if they were full: what the giver hasn't got is a new one, as on the ground; the playtests of 2026-12-27)
        new = [] if giver == NEW else _chain(item, NEW, to, many)
        first = ops[i + 2].at
        said = b"" if says else code[first:ops[waits].at] + _words(name, ops, waits if waits > i + 2 else i)
        for more, words in ((new, said), (new, b""), ([], b"")):
            now, relocate = flow(_fails(_give(item, to, giver, many)), (IF, after), *_chain(item, giver, many=many), *more, words,
                                 (JUMP, ops[waits].at if words else first), ("label", "got"), bytes([ENDIF]), (JUMP, got))
            yield Repair(script, op.at, was, now, f"gift {script}:{op.at:X}", relocate)


def _unseen(script: int, code: bytes, ops: List, sequel: bool) -> Iterator[Repair]:
    """The gifts that nothing asks after, as new things: to the first pack with room, else said and laid on the ground."""
    for i, op in enumerate(ops[:-1]):
        item, name = UNSEEN[sequel].get((script, op.at), (0, ""))
        if not item or op.code != GIVE or op.args[:2] != [("n", 1), ("n", -item)] or op.args[2] not in (ACTOR, PARTY):
            continue
        end = ops[i + 1].at
        drop = gpl.encode_op((0x09, [ACTOR])) + gpl.encode_op(  # (09h: where they stand, for the DROP)
            (DROP, [("n", -item), ("n", 1), ("var", 137, 33), ("var", 137, 34), ("n", 6), ("n", 0)]))
        for words in (_words(name, ops, i), b""):
            now, relocate = flow(*_chain(("n", -item), NEW, op.args[2]), words, drop, (JUMP, end), ("label", "got"), bytes([ENDIF]))
            yield Repair(script, op.at, code[op.at:end], now, f"gift {script}:{op.at:X}", relocate)


def _laid_right(script: int, code: bytes, sequel: bool) -> bytes:
    """CODE with what it fails to give on the ground, not something else."""
    for (number, at), (was, now) in MIS_LAID[sequel].items():
        if number == script:
            code = repaired(script, code, [Repair(script, at, was, now, f"laid {script}:{at:X}")], len(code))
    return code


def with_gifts(script: int, code: bytes, field_types: bytes, sequel: bool, longest: int) -> bytes:
    """CODE (GPL SCRIPT) with its gifts tried on every pack; those that find no room in the script stay as they are."""
    code = _laid_right(script, code, sequel)
    if bytes([GIVE]) not in code and not any(m.script == script for m in MADE[sequel]):
        return code
    try:
        ops = gpl.decode(code, field_types)
    except gpl.ScriptError:  # (what another change left after the end)
        return code
    done = set()
    sites = list(_sites(script, code, ops, sequel))
    sites += _unseen(script, code, ops, sequel)
    for r in sites:
        if r.at in done:
            continue
        fixed = repaired(script, code, [r], longest)
        if fixed != code:
            code = fixed
            done.add(r.at)
    return code


def script_chunks(chunks, out: Dict[Tuple[str, int], bytes], field_types: bytes, sequel: bool = False,
                  longest: int = 0) -> Dict[Tuple[str, int], bytes]:
    """The scripts whose gifts are mended, each from OUT (the Loader's changes so far) or else CHUNKS (the game's)."""
    if not longest:
        from .pensasks import LONGEST as longest
    changed = {}
    for key in sorted(k for k in chunks if k[0] == "GPL "):
        code = out.get(key, chunks[key])
        fixed = with_gifts(key[1], code, field_types, sequel, longest)
        if fixed != code:
            changed[key] = fixed
    return changed
