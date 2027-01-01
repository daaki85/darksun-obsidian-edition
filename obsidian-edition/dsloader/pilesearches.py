"""Shattered Lands' searches that shared one count, each place now with a count for itself (Daaki's
choices, 2027-01-01): 6 finds in every junk pile and haystack, 6 searches of every wardrobe, and one
hit in each of the eight holes and grates of the sewer temple.

The game's script 8 has one count for each kind, its global numbers 21 (junk), 22 (hay) and 23
(wardrobes), so six finds in one haystack left every other haystack with nothing. Script 57 has
number 47 for the temple's holes and grates, 7 hits in all. In the Loader's copy the count is the
place's: it is kept in field 86 of the thing being used, which the game's own searches keep their
state in (the sewers' drains, script 124; the hidden finds, script 86) and which a save keeps with
the thing. As a search starts, the number is loaded from the field; once the game has counted the
search, it is stored back. The game's tests of the numbers, and the dice log's reading of them at the
roll (searches.py), stay as they are, and no command moves.

A hole stores the 7 that the game's test ends at, whatever it has counted, so one hit is its last.

The field is the item record's byte +0Eh, and the game's files don't start it at 0 for all of these:
it is 2 or 4 in the haystacks, 3 in the junk and 1 in the wardrobes (what for isn't known). So a
count is kept with COUNTED added, and a lower value means the place hasn't been searched yet, in a
save from before this change too.
"""

from typing import Dict, NamedTuple, Optional, Tuple

from . import gpl
from .kalzith import _Script
from .pensasks import GOTO, LONGEST

SET, INCREASE, TEST, SAY = 0x16, 0x06, 0x18, 0x4F
PILE = ("field", 32807, [86])  # field 86 of the thing being used
COUNTED = 16  # added to a count: more than any value the game's files start with


class Search(NamedTuple):
    start: int  # one of the search's first commands, where its count is loaded
    counts: int  # the command counting it
    number: int  # the global number it counts in
    stored: Optional[int] = None  # the count stored, if not the number's


SEARCHES = {
    8: (Search(0x1E1, 0x27D, 21),  # junk: the question, a find
        Search(0x80D, 0x884, 22),  # hay: the same
        Search(0xB19, 0xB7A, 23)),  # wardrobes: the test for an empty one, a search
    57: (Search(0x862, 0x924, 47, stored=7),),  # the temple's holes and grates: "reaches into", a hit
}


def with_counts(number: int, script: bytes, field_types: bytes) -> bytes:
    """Script NUMBER counting for each place (unchanged if it isn't as expected, or does so already)."""
    ops = gpl.decode(script, field_types)
    index = {o.at: i for i, o in enumerate(ops)}
    s = _Script()
    jumps = []
    for search in SEARCHES[number]:
        first, counted = index.get(search.start), index.get(search.counts)
        if first is None or counted is None or ops[first].code not in (SAY, TEST) or \
                (ops[counted].code, ops[counted].args) != (INCREASE, [("var", 135, search.number)]):
            return script
        count = ("var", 7, search.number)
        load, store = f"load {search.number}", f"store {search.number}"
        s.label(load)
        s.when(("expr", [PILE, "<", ("n", COUNTED)]), lambda: s.op(SET, ("n", 0), count),
               lambda: s.op(SET, ("expr", [PILE, "-", ("n", COUNTED)]), count))
        s.op(ops[first].code, *ops[first].args)  # (the commands the jumps are written over are done here)
        s.op(GOTO, ("n", ops[first + 1].at))
        s.label(store)
        s.op(INCREASE, *ops[counted].args)
        s.op(SET, ("expr", [("var", 135, search.number), "+", ("n", COUNTED)]) if search.stored is None
             else ("n", search.stored + COUNTED), PILE)
        s.op(GOTO, ("n", ops[counted + 1].at))
        jumps += [(search.start, load), (search.counts, store)]
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    if len(out) > LONGEST:
        return script
    try:
        gpl.put_jumps(out, script, field_types, [(at, s.at[name]) for at, name in jumps])
    except gpl.ScriptError:
        return script
    return bytes(out)


def script_chunks(chunks, field_types: bytes, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    """The scripts with the counts, each from OUT (the Loader's changes so far) or else CHUNKS."""
    changed = {}
    for number in SEARCHES:
        key = ("GPL ", number)
        code = out.get(key, chunks.get(key))
        if code is not None and (counting := with_counts(number, code, field_types)) != code:
            changed[key] = counting
    return changed
