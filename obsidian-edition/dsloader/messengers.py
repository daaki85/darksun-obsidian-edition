"""The four messengers of Shattered Lands, each with a letter of his own (Daaki's, 2026-12-23).

The game has one messenger between Templar Pehtucl and Count Kalkin (area 9, object 194) and one scroll, whose words
its script (GPL 58) picks at every reading from how the war stands. So a letter already in the pack could turn into
another, and it could be read only on the Messenger Route. Now each of the four texts, the game's own, has its
messenger and its scroll, and all four scrolls can be read from the pack on any map:

1. the game's messenger and scroll, till the first slave village is settled (Cedrilte or Gedron, joined or lost);
2. from then till the second is: on the Messenger Route too, riding the other way;
3. from then till Teaquetzl's council is spoken to: on White Sands, south of Teaquetzl;
4. from the last battle on: in the Fields of Draj, by the drain to the sewers.

Each comes once. One still alive when his time is over is gone the next time the party comes to his map. The first
reading of each letter gives the party its 1,000 XP, as the game's does.

The fourth can't be missed (Daaki, 2026-12-23). The only way into Draj is the pool in the sewers, so whoever climbs into
the sewers from the fields, by any of their holes, meets him there first, and a party that comes into the sewers another
way (a save made below, the way from the other maps) finds him by the pool itself. His scroll goes into the pack as the
meeting starts, so it doesn't matter whether he gets away. With no room it lies at the party's feet, and the party
that left it there reads it before it goes down.

A messenger does as the game's: he rides on as the party comes near, throws a sphere of blue slaad when it is close and
more at the first wound that leaves him standing. The slavers who meet on the Messenger Route (flag 245) wait for the
road to be clear, as they do in the game, but no longer for a messenger whose time has passed.

Which letters got through is kept too (Daaki, 2026-12-23), for the count's talk in Draj: a letter is intercepted once
the party has killed its messenger, has its scroll or has read it (`intercepted`, one bit each). Any other is
delivered once its time is over, so in Draj, where all four are, a clear bit means that it reached its reader: the
count for the first and the fourth, Pehtucl for the second and the third, which the count wrote.

A fifth paper goes with them: the letter Count Kalkin, in Draj, is writing to Tectuktitlay and doesn't dare to send
(UNSENT). The layouts give it out (areas/sl/draj-villa.json); it is made here because the pack's Use button is only for
the objects 30029 to 30999, and a layout's own items are numbered below them.

A scroll in an older save is letter 1, intercepted if the party has it or has read it. A messenger's state is BITS of a
saved long number (LONG).
"""

import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

from . import areahooks, areastory, dataitems, game, gff, gpl, itemtables, kalzith, quests, worldgear

STOCK_SCRIPT, STOCK_MESSENGER, STOCK_LETTER = 58, 194, 30058
SLAAD, SPHERE = 278, 2039  # the blue slaad; the thing whose trap is the sphere's burst
FIRE_SHIELD_TYPE = 96  # (the spell scroll the game's messenger carries: his alone)
LONG = areastory.MESSENGERS_LONG  # the scripts' long number that is ours
WORD = quests.NUMBER_COUNT + 2 * LONG  # (its low half, as areastory names it)
GONE, THROWN, WOUNDED, READ = range(4)  # each messenger's bits
LEFT_LYING = (WORD, 12)  # the fourth's scroll found no room in the pack
MASTER = ("MAS ", 99)
WAR = ("var", 135, 35)  # villages settled, 3 once the last battle is won: GPL 86 works it out
WAR_SCRIPT = 86
ROAD_CLEAR, SLAVERS_MET = 245, 339  # flags of the slavers' meeting
SLAVERS, SLAVERS_SCRIPT, SLAVERS_SIGHT = 1297, 133, 15
LETTER_READ = 247  # the game's flag: its letter was read
STOCK_DEATH, STOCK_FIRST_READING = 0x99, 0x943  # in the game's script
COUNCIL = 278  # the council has spoken of the army: from then the party can go only to the ruins and the battle
WAR_WON = 138
DRAINS_SCRIPT, DRAINS_FIRST = 60, 0x9BC  # the fields' holes, all three: "Do you wish to enter?"
EASTERN = 50  # squares: past it the drain, before it the two holes in the west
WEST_POST = (28, 86)  # where he comes at them
POOL_ROOM = (120, 40, 6, 1)  # across the room of the sewers' pool, under the way up to Draj
XP = 1000
SEEN, CLOSE = 7, 5  # squares (the game's: 7 and 3, and he often slipped by; played 2026-12-23)

LETTER_USE = 0x399
LETTER_PICK = (0x3CB, bytes.fromhex("178723"), bytes.fromhex("178f00"))  # the game's switch on WAR, held to letter 1
NAMES_AT = (0x399, 0x3CB)  # the script's "Regards," and the two names, which every letter uses
NARRATOR, FACE = 98, 93
FALLS = "A scroll falls from the messenger's jerkin. You snatch it up!"
FALLS_FULL = "A scroll falls from the messenger's jerkin. It lands at your feet, but your packs are full."
LIES = "You go back for the messenger's scroll and read it."
SPHERE_AT, WOUND_AT, PARTING_AT = (0x22D, 0x2D2), (0xD5, 0x105), (0x1E1, 0x208)  # his lines


class Messenger(NamedTuple):
    stage: int  # WAR's value while he rides
    obj: int
    letter: int  # his scroll's object (the pack's Use button is only for objects 30029 to 30999: 8B039h, 8B06Fh)
    text: Tuple[int, int]  # his letter's words in the game's script
    area: int
    post: Tuple[int, int]
    way: Tuple[int, int]  # the square he makes for
    slaad: Tuple[int, int]  # how many in the first sphere, and in the rest
    until: Tuple = ()  # the test that ends his time early
    sure: bool = False  # the party can't miss him, and has his scroll from the start of the meeting


MESSENGERS = (
    Messenger(1, 7016, 30060, (0x502, 0x669), 9, (86, 45), (124, 70), (1, 3)),
    Messenger(2, 7017, 30061, (0x66E, 0x7D3), 10, (44, 15), (32, 94), (2, 3), (("var", 141, COUNCIL), "==", ("n", 0))),
    Messenger(3, 7018, 30062, (0x7E6, 0x934), 38, (103, 69), (67, 4), (2, 3), sure=True),
    Messenger(3, 7018, 30062, (0x7E6, 0x934), 40, (122, 39), (110, 29), (2, 3), sure=True),  # (the same man)
)
PEOPLE = MESSENGERS[:3]
LETTERS = 4
UNSENT, UNSENT_NAME = 30063, 395  # his fifth: its object, and its entry in the NAME chunk (none of islesart.NAMES')
NAMES = {UNSENT_NAME: b"Unsent Letter"}
UNSENT_TEXT = ("To the Mighty and Omnipotent Tectuktitlay: The slaves who led the villages came out of your own pens. "
               "Templar Pehtucl told me so himself, before the last battle. Did he ever tell you? I would have told you "
               "sooner, but")
UNSENT_ENDS = "The letter stops there."
OBJECTS = tuple(m.obj for m in PEOPLE) + tuple(m.letter for m in PEOPLE) + (UNSENT,)
AREAS = tuple(m.area for m in MESSENGERS)
FIELDS, SEWERS = MESSENGERS[2:]
FIRST_SCRIPT = 233
ARRIVE, MEET, THROW, WOUND, RIDE, LETTER, STOP = range(7)  # each messenger's scripts
PARTS = 7
SCRIPTS = range(FIRST_SCRIPT, FIRST_SCRIPT + len(MESSENGERS) * PARTS)
UNSENT_SCRIPT = SCRIPTS.stop
# Rows of the scripts' entry table, which a save names: past the game's and the Loader's others, whose count moves
FIRST_ENTRY = 19000

LEADER, SELF, STRUCK = ("var", 137, 37), ("var", 137, 38), 0x8027
FOUND_X, FOUND_Y = ("var", 137, 33), ("var", 137, 34)
_op = areastory.command


def _bit(m: Messenger, which: int) -> Tuple[int, int]:
    return WORD, (m.stage - 1) * 4 + which


def _is(m: Messenger, which: int, on: bool = True) -> list:
    return ["(", *areastory.bit_is(*_bit(m, which), on=on), ")"]


def intercepted(letter: int) -> Tuple[int, int]:
    """Where the save keeps that the party stopped LETTER (1 to 4)."""
    return WORD + 1, letter - 1


def _stopped_letter(s, letter: int) -> None:
    areastory.set_bit(s, *intercepted(letter), True)


def _set(s, m: Messenger, which: int) -> None:
    areastory.set_bit(s, *_bit(m, which), True)


def _distance(obj: int) -> list:
    return ["(", ("op", gpl.Op(0, 0x80, [LEADER, ("n", -obj)])), ")"]


def _here(obj: int) -> list:
    return ["(", *_distance(obj), "<", ("n", 999), ")"]


def _away(obj: int) -> list:
    return ["(", *_distance(obj), "==", ("n", 999), ")"]


def _off(s, obj: int) -> None:
    _op(s, 0x5E, -obj, areastory.OFF_MAP, 99, 99, 0)


def script_of(m: Messenger, part: int) -> int:
    return FIRST_SCRIPT + MESSENGERS.index(m) * PARTS + part


def _lines(stock: List[gpl.Op], span: Tuple[int, int]) -> List[gpl.Op]:
    """The game's own commands from SPAN of its messenger's script."""
    ops = [op for op in stock if span[0] <= op.at < span[1]]
    if not ops or ops[0].at != span[0]:
        raise gpl.ScriptError("the messenger's script isn't as expected")
    return ops


def _copy(s, stock, span) -> None:
    for op in _lines(stock, span):
        s.op(op.code, *op.args)


def _by(at: tuple, plus: int) -> tuple:
    return ("expr", ["(", at, "+" if plus >= 0 else "-", ("n", abs(plus)), ")"])


def _ride_on(s, m: Messenger) -> None:
    _op(s, 0x3C, *m.way, -m.obj)
    _op(s, 0x6F, 1, script_of(m, RIDE), -m.obj)


def _clear_road(s) -> None:
    """The slavers' meeting may begin: as where the game sets the flag (scriptfixes.py registers it there too)."""
    def meet():
        s.flag(ROAD_CLEAR, 1)
        s.when(("expr", [("var", 141, SLAVERS_MET), "==", ("n", 0)]),
               lambda: _op(s, 0x1B, 1, SLAVERS_SCRIPT, -SLAVERS, SLAVERS_SIGHT))
    s.when(("expr", [("var", 141, ROAD_CLEAR), "==", ("n", 0)]), meet)


def _done(s, m: Messenger) -> None:
    _set(s, m, GONE)
    if m.area == AREAS[0]:
        _clear_road(s)


def _arrive(s, m: Messenger) -> None:
    """As the party comes to his map: he is there if it is his time, and only then."""
    _op(s, 0x14, 1, WAR_SCRIPT)
    _count(s)
    first = m.area == AREAS[0]
    if first:  # the game's own messenger, whose letter is the first
        s.when(("expr", ["(", WAR, ">", ("n", 0), ")", "and", *_here(STOCK_MESSENGER), "and",
                         "(", ("var", 141, ROAD_CLEAR), "==", ("n", 0), ")"]), lambda: _off(s, STOCK_MESSENGER))
    time = ["(", WAR, "==", ("n", m.stage), ")", "and", *_is(m, THROWN if m.sure else GONE, False)]
    if m.until:
        time += ["and", "(", *m.until, ")"]

    def there():
        s.when(("expr", _away(m.obj)), lambda: _op(s, 0x25, -m.obj, 1, *m.post, 6, 0))
        _op(s, 0x6E, 1, script_of(m, THROW), -m.obj)
        _op(s, 0x65, 1, script_of(m, WOUND), -m.obj)
        _op(s, 0x1B, 1, script_of(m, MEET), -m.obj, SEEN)

    def not_there():  # (a dead one stays where he fell)
        s.when(("expr", [*_is(m, GONE, False), "and", *_here(m.obj)]), lambda: _off(s, m.obj))
    s.when(("expr", time), there, not_there)
    if first:  # no messenger left to come: the area's own script, next, sets the slavers' meeting up
        s.when(("expr", ["(", ("var", 141, ROAD_CLEAR), "==", ("n", 0), ")", "and", *_away(STOCK_MESSENGER), "and",
                         *_away(m.obj)]), lambda: s.flag(ROAD_CLEAR, 1))


def _slaad(s, count: int, at: Tuple[tuple, tuple]) -> None:
    _op(s, 0x25, -SLAAD, count, *at, 6, 0)


def _count(s) -> None:
    """The letters the party has or has read count as intercepted, however it came by them (a thief's hand, an older
    save): asked on the way to each messenger's map, so always before Draj."""
    s.when(("expr", ["(", ("var", 141, LETTER_READ), "==", ("n", 1), ")", "or", "(", *_carried(STOCK_LETTER), ">",
                     ("n", 0), ")"]), lambda: _stopped_letter(s, 1))
    for m in PEOPLE:
        s.when(("expr", ["(", *_carried(m.letter), ">", ("n", 0), ")"]), lambda: _stopped_letter(s, m.stage + 1))


def _carried(letter: int) -> list:
    """How many scrolls of LETTER the party has (33h, as areastory.Story.carried)."""
    query = [("n", gpl.PARTY), 77, 80, [(72, 4, ("n", -letter)), (72, 3, None)]]
    return ["(", ("op", gpl.Op(0, 0x33, query)), ")"]


def _drop(s, m: Messenger) -> None:
    """The scroll that can't be missed, the first time he does anything."""
    def falls():
        _set(s, m, THROWN)
        _stopped_letter(s, m.stage + 1)
        _op(s, 0x39, 1, -m.letter, LEADER, 9999)

        def full():
            areastory.set_bit(s, *LEFT_LYING, True)
            _op(s, 0x09, LEADER)
            _op(s, 0x25, -m.letter, 1, FOUND_X, FOUND_Y, 6, 0)
            _narrate(s, FALLS_FULL)
        s.when(("expr", [*_carried(m.letter), "==", ("n", 0)]), full, lambda: _narrate(s, FALLS))
    s.when(("expr", _is(m, THROWN, False)), falls)


def _narrate(s, text: str) -> None:
    s.say(text, NARRATOR)
    s.op(0x4F, ("n", NARRATOR), kalzith.MORE)
    s.op(0x4F, ("n", NARRATOR), kalzith.CLEAR)


def _unread(m: Messenger) -> list:
    """The scroll was left lying, and never read."""
    return ["(", *areastory.bit_is(*LEFT_LYING, on=True), ")", "and", *_is(m, READ, False), "and",
            "(", *_carried(m.letter), "==", ("n", 0), ")"]


def _stopped(m: Messenger) -> list:
    """What keeps the party from the way to Draj: the meeting, or the scroll it left."""
    return ["(", ("var", 141, WAR_WON), "==", ("n", 1), ")", "and",
            "(", "(", *_is(m, THROWN, False), ")", "or", "(", *_unread(m), ")", ")"]


def _stop(s, m: Messenger, stock) -> None:
    """The party is on its way down: he comes, wherever he was."""
    def meeting():
        far = ["(", *_distance(m.obj), ">", ("n", SEEN + 2), ")"]

        def comes():
            s.when(("expr", _here(m.obj)), lambda: _off(s, m.obj))

            def made(post):
                return lambda: _op(s, 0x25, -m.obj, 1, *post, 6, 0)
            if m is FIELDS:
                _op(s, 0x09, LEADER)
                s.when(("expr", [FOUND_X, ">", ("n", EASTERN)]), made(m.post), made(WEST_POST))
            else:
                made(m.post)()
            _op(s, 0x65, 1, script_of(m, WOUND), -m.obj)
        s.when(("expr", far), comes)
        _throw(s, m, stock)

    def reading():
        areastory.set_bit(s, *LEFT_LYING, False)
        _narrate(s, LIES)
        _letter(s, m, stock)
    s.when(("expr", _stopped(m)), lambda: s.when(("expr", _is(m, THROWN, False)), meeting, reading))


def _throw(s, m: Messenger, stock) -> None:
    """The party is close, or speaks to him."""
    mid = (("var", 130, 4), ("var", 130, 5))

    def throw():
        _op(s, 0x54, FACE)
        _copy(s, stock, SPHERE_AT)
        _drop(s, m) if m.sure else _set(s, m, THROWN)
        _op(s, 0x09, LEADER)
        s.op(0x16, FOUND_X, ("var", 2, 0))
        s.op(0x16, FOUND_Y, ("var", 2, 1))
        _op(s, 0x09, -m.obj)
        for axis, found in enumerate((FOUND_X, FOUND_Y)):
            s.op(0x16, ("expr", ["(", ("var", 130, axis), "+", found, ")", "/", ("n", 2)]), ("var", 2, 4 + axis))
        _op(s, 0x22, gpl.ACTION_TRAP, -SPHERE, *mid)
        _slaad(s, m.slaad[0], mid)
        _op(s, 0x22, 18, -SLAAD, 2, 0)
        _ride_on(s, m)
        s.op(0x35)

    def parting():
        def last():
            _copy(s, stock, PARTING_AT)
            s.page()
        s.when(("expr", [*_is(m, WOUNDED), "and", *_away(SLAAD)]), last)
        _ride_on(s, m)
    s.when(("expr", _is(m, THROWN, False)), throw, parting)


def _wound(s, m: Messenger, stock) -> None:
    """A blow at him, a miss too."""
    down = ["(", ("field", STRUCK, [73]), ">", ("n", 2), ")", "and", "(", ("field", STRUCK, [72]), "==",
            ("n", -m.obj), ")"]
    corners = ((2, 3), (-2, -1), (3, 4), (-3, 2))

    def more():
        _set(s, m, WOUNDED)
        _set(s, m, THROWN)
        _copy(s, stock, WOUND_AT)
        _op(s, 0x09, LEADER)
        for dx, dy in ((2, 2), (-2, -2), (3, 3)):
            _op(s, 0x22, gpl.ACTION_TRAP, -SPHERE, _by(FOUND_X, dx), _by(FOUND_Y, dy))
        for dx, dy in corners[:m.slaad[1]]:
            _slaad(s, 1, (_by(FOUND_X, dx), _by(FOUND_Y, dy)))
        _op(s, 0x22, 18, -SLAAD, 2, 0)
        _op(s, 0x08, -SLAAD)
        _op(s, 0x6F, 100, 74, -SLAAD)
        _ride_on(s, m)
        s.op(0x35)
    if m.sure:
        _drop(s, m)

    def falls():
        _stopped_letter(s, m.stage + 1)
        _done(s, m)
    s.when(("expr", _is(m, GONE, False)),
           lambda: s.when(("expr", down), falls,
                          lambda: s.when(("expr", _is(m, WOUNDED, False)), more)))


def _ride(s, m: Messenger) -> None:
    """He has stopped: off the map where he was going, else on."""
    _op(s, 0x09, SELF)
    near = []
    for found, at in zip((FOUND_X, FOUND_Y), m.way):
        near += ["and"] * bool(near) + ["(", found, ">", ("n", at - 4), ")", "and", "(", found, "<", ("n", at + 4), ")"]

    def away():
        _done(s, m)
        _off(s, m.obj)
    s.when(("expr", near), away, lambda: _op(s, 0x3C, *m.way, SELF))


def _letter(s, m: Messenger, stock) -> None:
    _copy(s, stock, NAMES_AT)
    _copy(s, stock, m.text)
    s.op(0x4F, ("n", 98), kalzith.MORE)
    s.op(0x4F, ("n", 98), kalzith.CLEAR)

    def first():
        _set(s, m, READ)
        _stopped_letter(s, m.stage + 1)
        s.op(0x16, ("n", XP), ("var", 7, 16))
        _op(s, 0x14, 135, 74)  # "Each party member receives 1000 experience points!"
    s.when(("expr", _is(m, READ, False)), first)


def _script(body: Callable, called: bool = False) -> bytes:
    """BODY as a script. One another CALLED goes back to it (19h, as elvenevenings._script)."""
    s = kalzith._Script()
    s.op(kalzith.BEGIN)
    body(s)
    if called:
        s.op(kalzith.BEGIN)
    return s.bytes()


def scripts(stock: List[gpl.Op]) -> Dict[int, bytes]:
    """Our scripts by number, each starting at 1. STOCK: the game's messenger's, for its words."""
    out = {}
    for m in MESSENGERS:
        parts = {ARRIVE: lambda s: _arrive(s, m), MEET: lambda s: _ride_first(s, m),
                 THROW: lambda s: _throw(s, m, stock), WOUND: lambda s: _wound(s, m, stock),
                 RIDE: lambda s: _ride(s, m), LETTER: lambda s: _letter(s, m, stock)}
        if m.sure:
            parts[STOP] = lambda s: _stop(s, m, stock)
        for part, body in parts.items():
            called = part == ARRIVE or part == STOP and m is FIELDS
            out[script_of(m, part)] = _script(body, called)
    out[UNSENT_SCRIPT] = _script(_unsent)
    return out


def _unsent(s) -> None:
    for text in UNSENT_TEXT, UNSENT_ENDS:
        _narrate(s, text)


def _ride_first(s, m: Messenger) -> None:
    """The party comes into his sight."""
    _ride_on(s, m)
    _op(s, 0x1B, 1, script_of(m, THROW), -m.obj, CLOSE)


def script_chunks(chunks: gff.Chunks, out: Optional[gff.Chunks] = None) -> gff.Chunks:
    """The scripts' copy with the three new messengers and the four letters, from OUT (the Loader's changes so far) or
    else CHUNKS. None in a copy not as expected: the game's one messenger then stays as he was."""
    work = {**chunks, **(out or {})}
    before = dict(work)
    stock = ("GPL ", STOCK_SCRIPT)
    at, was, now = LETTER_PICK
    if (stock not in work or kalzith.ENTRIES not in work or MASTER not in work
            or any(("GPL ", n) in work for n in (*SCRIPTS, UNSENT_SCRIPT)) or work[stock][at:at + len(was)] != was):
        return {}
    try:
        # (the words at the game's own places: the Loader's repairs add only past a script's end)
        made = scripts(gpl.decode(chunks[stock], areahooks.fields(work)))
        work[stock] = work[stock][:at] + now + work[stock][at + len(was):]
        for n, code in made.items():
            areahooks.store(work, ("GPL ", n), code)
            work[kalzith.ENTRIES] = kalzith.with_entry(work[kalzith.ENTRIES], n, number=FIRST_ENTRY + n - FIRST_SCRIPT)
        table = bytearray(work[itemtables.NAMES_CHUNK])
        for entry, name in NAMES.items():
            at = entry * itemtables.NAME_SIZE
            table.extend(bytes(max(0, at + itemtables.NAME_SIZE - len(table))))
            table[at:at + itemtables.NAME_SIZE] = name.ljust(itemtables.NAME_SIZE, b"\0")
        work[itemtables.NAMES_CHUNK] = bytes(table)
        for m in MESSENGERS:
            key = ("MAS ", m.area)
            hook = kalzith._Script()
            _op(hook, 0x14, 1, script_of(m, ARRIVE))
            areahooks.insert(work, key, gpl.decode(work[key], areahooks.fields(work)), 0, hook)
        for place in STOCK_DEATH, STOCK_FIRST_READING:
            ops = gpl.decode(work[stock], areahooks.fields(work))
            hook = kalzith._Script()
            _stopped_letter(hook, 1)
            areahooks.insert(work, stock, ops, next(i for i, op in enumerate(ops) if op.at == place), hook)
        # The fourth before either way down
        drains = ("GPL ", DRAINS_SCRIPT)
        ops = gpl.decode(work[drains], areahooks.fields(work))
        first = next((i for i, op in enumerate(ops) if op.at == DRAINS_FIRST and op.code == 0x09), None)
        if first is None:
            return {}
        hook = kalzith._Script()

        def stop():
            _op(hook, 0x14, 1, script_of(FIELDS, STOP))
            hook.op(0x31)
        hook.when(("expr", _stopped(FIELDS)), stop)
        areahooks.insert(work, drains, ops, first, hook)
        areahooks.register(work, ("MAS ", SEWERS.area), gpl.encode_op(
            (0x6A, [("n", n) for n in (*POOL_ROOM, 1, script_of(SEWERS, STOP), 0)])))
        for key in sorted(k for k in work if k[0] == "MAS " and k != MASTER):
            readable(work, key)
    except (gpl.ScriptError, KeyError, ValueError, StopIteration):
        return {}
    return {k: v for k, v in work.items() if before.get(k) != v}


def readable(chunks: gff.Chunks, key: Tuple[str, int]) -> None:
    """The letters read from the pack on the map whose script is KEY, once in it. The game has its other papers
    read anywhere from MAS 99, but that runs only as a new game starts, and a save keeps what it set: a letter there
    couldn't be read in an older save. Where the game already reads its own (area 9), the first in the list runs."""
    if ("GPL ", script_of(MESSENGERS[0], LETTER)) not in chunks:
        return  # (they aren't in this copy)
    uses = [(LETTER_USE, STOCK_SCRIPT, STOCK_LETTER), *((1, script_of(m, LETTER), m.letter) for m in PEOPLE),
            (1, UNSENT_SCRIPT, UNSENT)]
    commands = b"".join(gpl.encode_op((0x6D, [("n", place), ("n", n), ("n", -obj)])) for place, n, obj in uses)
    if commands not in chunks[key]:
        areahooks.register(chunks, key, commands)


def object_chunks(chunks: gff.Chunks) -> gff.Chunks:
    """The objects' copy with the three messengers, their scrolls and the count's letter; none if a number is taken or a source missing."""
    if any(n in OBJECTS for kind, n in chunks if kind in ("OJFF", "RDFF")):
        return {}
    out = {}
    try:
        scroll = worldgear.game_object_item(chunks, STOCK_LETTER)
        numbers = worldgear.header_numbers(chunks)
        for m in PEOPLE:
            item = struct.pack("<h", -m.letter) + scroll[2:]
            out["RDFF", m.letter] = dataitems.renumbered(chunks["RDFF", STOCK_LETTER], m.letter)
            out["OJFF", m.letter] = chunks["OJFF", STOCK_LETTER]
            man = chunks["RDFF", STOCK_MESSENGER]
            if m.sure:  # (the party gets it from his script)
                man = dataitems.with_items_removed(man, lambda it: it[:2] == scroll[:2])
            else:
                man = dataitems.with_item_replaced(man, lambda it: it[:2] == scroll[:2], item, numbers)
            man = dataitems.with_items_removed(man, lambda it: it[game.ITEM_TYPE] == FIRE_SHIELD_TYPE)
            out["RDFF", m.obj] = dataitems.renumbered(man, m.obj)
            out["OJFF", m.obj] = chunks["OJFF", STOCK_MESSENGER]
        rows, end = dataitems.records(dataitems.renumbered(chunks["RDFF", STOCK_LETTER], UNSENT))
        paper = bytearray(rows[0].data)
        struct.pack_into("<H", paper, game.ITEM_NAME, UNSENT_NAME)
        rows[0], rows[2] = rows[0]._replace(data=bytes(paper)), rows[2]._replace(number=UNSENT_NAME)
        out["RDFF", UNSENT] = dataitems.chunk(rows, end)
        out["OJFF", UNSENT] = chunks["OJFF", STOCK_LETTER]
    except (KeyError, ValueError, IndexError, TypeError, struct.error):
        return {}
    return out
