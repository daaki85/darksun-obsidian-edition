"""The Loader's own creatures in Shattered Lands' arena (Wake of the Ravager has no arena of this kind).

- The second visit's fight (two Wild Muls and two halfling Renegades) also brings a pair of silt runners: one
  bare-handed (two claws and a bite), one with a bone polearm and an obsidian javelin (Daaki's, 2026-12-22).
- The waves the arena makes at random bring the mod's beasts too. The game has two wave makers, each picking foe
  after foe from a list of its own: RANDOM's (the visits past the fifth, and a day's extra fights from the fifth
  on) and STRONG's (past the fifteenth visit). Each pick is one of ours one time in CHANCE. A wave keeps to one
  kind of ours, so it takes one of the seven kinds of creature the script lets into a wave, and the number of
  foes stays the game's.

The creatures are objects of the Loader's own (FOES), with the Isles' figures (isles.py) and the numbers the Isles'
maps give them. They are in the objects' copy whatever the switches, and the script names them only then.
"""

import struct
from types import SimpleNamespace
from typing import Dict, NamedTuple, Optional, Tuple

from . import gpl, monsters

FIRST, FIRST_PICTURE = 2770, 3160  # (the object numbers run on from FIRST; two pictures each, walking and fighting)


class Foe(NamedTuple):
    art: str
    stats: Dict[str, object]  # (what differs from islesrules.PROFILES)
    kind: Optional[int] = None  # (its monster kind here, where the Isles' has a book's attack too much for a young party's wave)


# In order of strength: RANDOM draws from all but the last, STRONG from the last two (script_part)
FOES = (
    Foe("silt-runner", {"name": "Silt Runner", "hp": 11}),
    Foe("silt-spearman", {"name": "Silt Runner", "hp": 11}),
    Foe("kank", {"name": "Soldier Kank", "level": 3, "hp": 13, "thac0": 17, "sides": 8, "xp": 175}),
    Foe("erdlu", {"name": "Erdlu"}),
    Foe("silt-spawn", {"name": "Silt Spawn"}),
    Foe("floater", {"name": "Floater"}, 0),
    Foe("wall-walker", {"name": "Wall-Walker"}, 27),
    Foe("giant", {"name": "Giant"}, 0),
)
PAIR = RUNNER, SPEARMAN = FIRST, FIRST + 1  # (the two in the second visit's fight)
LAST = FIRST + len(FOES) - 1
OBJECTS = tuple(range(FIRST, LAST + 1))
POLEARM_TYPE = 19  # (worldgear.BONE_POLEARM: the game's, of bone)


def with_kind(chunk: bytes, kind: Optional[int]) -> bytes:
    """A creature's RDFF with monster kind KIND, or as it is for None."""
    if kind is None:
        return chunk
    at = monsters.RDFF_CREATURE + monsters.CREATURE_KIND
    return chunk[:at] + struct.pack("<H", kind) + chunk[at + 2:]


def object_chunks(chunks) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of SEGOBJEX: the arena's creatures and their pictures; none if a number is taken or
    something they are made from is missing."""
    from . import champions, dataitems, isles, worldgear
    pictures = range(FIRST_PICTURE, FIRST_PICTURE + 2 * len(FOES))
    if any(n in OBJECTS or n in pictures for kind, n in chunks if kind in ("OJFF", "RDFF", "BMP ", "SCMD")):
        return {}
    stock = SimpleNamespace(game="sl", objects=chunks)
    out: Dict[Tuple[str, int], bytes] = {}
    try:
        for number, picture, foe in zip(OBJECTS, pictures[::2], FOES):
            ref = {**isles.reference(stock, foe.art), "stats": foe.stats}
            out["RDFF", number] = with_kind(isles.creature(stock, chunks, ref, number), foe.kind)
            x, y = isles.bank(foe.art)["base"][0]
            out["OJFF", number] = struct.pack("<Hhh6xHH", 16, x, y, picture, picture)
            out["BMP ", picture] = isles.picture(foe.art, "base", False)
            out["BMP ", picture + 1] = isles.picture(foe.art, "combat", False)
            out["SCMD", picture] = isles.motion(foe.art, False)
        polearm = champions.game_item(chunks, POLEARM_TYPE)
        if polearm is None:
            return {}
        out["RDFF", SPEARMAN] = dataitems.with_items(
            out["RDFF", SPEARMAN], [polearm, worldgear.weapon(worldgear.JAVELIN)], worldgear.header_numbers(chunks))
    except (KeyError, ValueError, IndexError, StopIteration, OSError, struct.error):
        return {}
    return out


# ---------------------------------------------------------------------------------------------
# The arena's script

SCRIPT = 2
SET, INC, SWITCH, CALL, RETURN, GOTO = 0x16, 0x06, 0x17, 0x13, 0x15, 0x64
RND, NAME_OF = 82, 30  # (expression commands: a number from 0 to N; the creature kind of an object, negated)
GROUP_SUB = 9301  # puts in COUNT of the kind KIND
KINDS, KIND, COUNT, OURS = 11, 12, 13, 15  # its word locals: the wave's kinds so far, the next group, and one free
OURS_IN = 28  # a local flag of its own, free: the wave has its kind of ours
PAIR_AT = 5688  # the second visit's last group, the two muls: its call to GROUP_SUB
RANDOM, STRONG = (6320, 6463), (8606, 8649)  # each wave maker: its start (KINDS set to 0), and its pick of a foe
CHANCE = 5
NO_CASE = 100  # (added to a pick already filled by one of ours: no case of the game's has it)

_word = lambda n: ("var", 0x82, n)
_to = lambda n: ("var", 2, n)
_roll = lambda n: ("op", gpl.Op(0, RND, [("n", n)]))  # (in brackets but at an expression's end: it takes in what follows)
_kind = lambda number: ("op", gpl.Op(0, NAME_OF, [number]))


def _placeless(term):
    """A term as the ones made here are: a command in it with no place in the script (its AT 0)."""
    return ("op", term[1]._replace(at=0)) if term[0] == "op" else tuple(term)


def _command(ops, at: int, code: int, args) -> int:
    """Where the command after the one at AT is; a ScriptError if that one isn't CODE with ARGS."""
    i = next((i for i, o in enumerate(ops) if o.at == at), None)
    if i is None or ops[i].code != code or [_placeless(a) for a in ops[i].args] != args:
        raise gpl.ScriptError(f"the arena's script isn't the game's at {at}")
    return ops[i + 1].at


def with_foes(script: bytes, field_types: bytes = b"") -> bytes:
    """The arena's script with the silt runners in the second visit's fight and our creatures in the random waves.
    Unchanged if a place isn't what it should be, or it would be too long for the game's buffer."""
    from .champions import _longest, _put
    from .kalzith import _Script
    try:
        ops = gpl.decode(script, field_types)
        call = [("n", GROUP_SUB)]
        ends = {PAIR_AT: _command(ops, PAIR_AT, CALL, call)}
        for (start, pick), kinds in ((RANDOM, 29), (STRONG, 8)):
            ends[start] = _command(ops, start, SET, [("n", 0), _to(KINDS)])
            ends[pick] = _command(ops, pick, SWITCH, [_roll(kinds)])
    except (gpl.ScriptError, IndexError):
        return script
    s = _Script()
    jumps = {}

    def hook(at: int, name: str) -> None:
        jumps[at] = name
        s.label(name)

    hook(PAIR_AT, "pair")
    s.op(CALL, *call)
    for number in PAIR:
        s.op(SET, _kind(("n", -number)), _to(KIND))
        s.op(SET, ("n", 1), _to(COUNT))
        s.op(INC, _word(KINDS))
        s.op(CALL, *call)
    s.op(GOTO, ("n", ends[PAIR_AT]))
    for (start, pick), kinds, lowest, others in ((RANDOM, 29, 1 - LAST, len(FOES) - 2), (STRONG, 8, -LAST, 1)):
        hook(start, f"start {start}")
        s.op(SET, ("n", 0), _to(KINDS))
        s.set(OURS_IN, 0)
        s.op(SET, _kind(("expr", [("n", lowest), "+", _roll(others)])), _to(OURS))
        s.op(GOTO, ("n", ends[start]))
        hook(pick, f"pick {pick}")
        s.call("ours")
        s.op(SWITCH, ("expr", [_word(COUNT), "+", _roll(kinds)]))
        s.op(GOTO, ("n", ends[pick]))

    def place() -> None:
        s.when(("expr", [("var", 0x8E, OURS_IN), "==", ("n", 0)]), lambda: (s.op(INC, _word(KINDS)), s.set(OURS_IN, 1)))
        s.op(SET, _word(OURS), _to(KIND))
        s.op(SET, ("n", 1), _to(COUNT))
        s.op(CALL, *call)
        s.op(SET, ("n", NO_CASE), _to(COUNT))

    s.label("ours")  # one of ours, one time in CHANCE: COUNT is then NO_CASE, else 0
    s.op(SET, ("n", 0), _to(COUNT))
    s.when(("expr", ["(", "(", _roll(CHANCE - 1), ")", "==", ("n", 0), ")", "and", "(", _word(KINDS), "<", ("n", 7), ")"]), place)
    s.op(RETURN)
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    for at, name in jumps.items():
        _put(out, at, ends[at] - at, (GOTO, [("n", s.at[name])]))
    return bytes(out) if len(out) <= _longest() else script


def script_chunks(chunks, field_types: bytes, out) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of GPLDATA: the arena's script with our creatures (on OUT's changes)."""
    key = ("GPL ", SCRIPT)
    if key not in chunks:
        return {}
    was = out.get(key, chunks[key])
    changed = with_foes(was, field_types)
    return {key: changed} if changed != was else {}
