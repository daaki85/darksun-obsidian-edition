"""Feyrs in the streets of Tyr after dark (Wake of the Ravager; Daaki's pick, 2026-12-22).

"Normal feyrs stalk the streets at night" (Monstrous Manual, Feyr: urban, active at night, 1-4 of them).
The game tells of feyrs seen about the city and has them only in Kalak's Pyramid and the Crypt, all of
them great ones. With Day and night on, the party meets the common feyr in Tyr's streets:

- From 18:00 to 06:00, the first of three streets the party walks (STREETS: before the Pyramid, the
  middle street and the south road) has 1-4 of them at its far end. One pack a night.
- Every third night one Great Feyr comes in their place (16 hit dice; "great feyrs are the combination of lesser
  feyrs"; Daaki's yes to the plan of 2026-12-31), never as the first pack. It is the game's own (GREAT). Sunlight does it
  no harm, but it "seeks to retreat into a hidden lair during daylight hours": by day it is gone, without a word.
- They end when the Mistress of the Garden is dead (flag 188, which the game sets there, and which thins
  the Pyramid's own feyrs too).
- "Common feyrs are slain by direct sunlight": any still about by day are gone as the party arrives, or
  as it comes near them, with no experience.

The creature is the book's (SHEET), its figure our Great Feyr's made small (small_bank). Its fear is the
game's own for its race. The night of the last pack is the saved number NIGHT. The Loader's copy of
Tyr's master script (area 50) sets the streets, and a script of our own (SCRIPT) does the rest: it stays,
doing nothing, with Day and night off, as a game saved in Tyr still calls it.
"""

import struct
from collections import Counter
from typing import List, Tuple

from . import art, dataitems, game, gff, gpl, kalzith, nighthunters, sequelicons, stealth
from .nighthunters import CLOCK

SKIP = "tyr_feyrs"  # (left out whole)
STILL = "tyr_feyrs_still"  # (Day and night off: none come, and any about are gone)

AREA, SCRIPT = 50, 340
OBJECT, GREAT = 7000, 401  # its object, and the Great Feyr's it is made from
NUMBER = 197  # the saved number: the night of the last pack, from 1
GREAT_NIGHTS = 3  # one night in so many
SETTLED = 188  # the flag: the Mistress of the Garden is dead
AT = 0x59A  # the master script's last box, whose command ours run before
BOX = bytes.fromhex("6a8f4f8f058f038f0100a3008e8f00")

# Each street: the box the party walks into (column, row, columns, rows), and the square the feyrs come from
STREETS = (((108, 36, 14, 11), (99, 35)),  # before the Pyramid
           ((71, 48, 8, 9), (75, 37)),  # the street between the tall houses
           ((92, 77, 12, 5), (112, 79)))  # the south road

# Monstrous Manual, Feyr: AC 2, move 12, 4 hit dice, THAC0 17, one bite for 1-4, magic resistance 10%, 975
# XP; hit points the dice's average; saves a 4th-level warrior's (tables.class_saves)
SHEET = {"name": "Feyr", "hp": 18, "max hp": 18, "rolled hp": 18, "ac": 2, "base ac": 2, "move": 12,
         "base move": 12, "thac0": 17, "level 1": 4, "prior 1": 4, "attacks x2": 2, "halves 1": 2, "dice 1": 1,
         "sides 1": 4, "resistance": 10, "xp": 975, "award": 975, "save death": 13, "save wand": 15,
         "save petrify": 14, "save breath": 16, "save spell": 16}
SHEET_ID = 14  # the sheet's own object word: two creatures with one word share a sheet

# WRITING-STYLE.md's checklist run on both, 2026-12-22 (the eyes, the hump and the tentacles: the book's)
COMING = "Golden eyes open in the dark. Something low and hunched creeps out of the shadows on two tentacles!"
FADING = "The thing in the street comes apart in the sunlight, like a bad dream."

NEAR = 12  # squares: they come at the party (the Pyramid's use 15)
AWAY = 999  # the scripts' distance to someone who isn't on the map
LEADER = ("var", 137, 37)
EXIT = 0x31
PACK_ROOM = 294  # (the bytes of the pack's part up to 3.0.6)
NEAR_PART = 1  # where SCRIPT's part for one of them near starts

# The small figure: 5/9 of the Great Feyr (about 21 x 24 pixels; a man is 22 x 27)
SCALE = (5, 9)
CLEAR = 0.6  # a pixel more than this much clear is clear
EYES, LIGHT = (109,), (97, 193, 208, 225)  # colours: the yellow of the eyes; the teeth's and the highlights'
FACE = 0.62  # the eyes are above this much of the picture (the tentacles have a yellow of their own)


def _op(code: int, *args) -> bytes:
    return gpl.encode_op((code, [("n", a) if isinstance(a, int) else a for a in args]))


def _gone(who: int = OBJECT) -> bytes:
    """Every one of them off the map."""
    return _op(0x5E, -who, 255, 99, 99, 0)


def _distance(who: int = OBJECT) -> tuple:
    return ("op", gpl.Op(0, 0x80, [LEADER, ("n", -who)]))


def _about(who: int = OBJECT) -> list:
    return ["(", _distance(who), ")", "<", ("n", AWAY)]


def _tonight() -> list:
    """The night's number: 1 from 18:00 of the first day, 2 from the next 18:00..."""
    hours = 24 + game.CLOCK_START // 3600 - stealth.NIGHT_FROM
    return ["(", "(", "(", CLOCK, "/", ("n", 3600), ")", "+", ("n", hours), ")", "/", ("n", 24), ")"]


def _great_night() -> list:
    """Whether tonight's number is a multiple of GREAT_NIGHTS."""
    return ["(", *_tonight(), "/", ("n", GREAT_NIGHTS), ")", "*", ("n", GREAT_NIGHTS), "==", *_tonight()]


def _day() -> list:
    since = nighthunters.night_test()
    return [*since[:-2], ">=", since[-1]]


def _test(*expr) -> bytes:
    return gpl.encode_op((0x18, [("expr", list(expr))]))


def _hooks(who: int = OBJECT, at: int = NEAR_PART) -> bytes:
    """Near one of them, or one attacked: SCRIPT's part for it."""
    return _op(0x65, at, SCRIPT, -who) + _op(0x1B, at, SCRIPT, -who, NEAR)


def _say(text: str) -> bytes:
    """TEXT as the narrator's, on a page of its own (the game's own way: 4Fh, then its line and page ends)."""
    lines = b"".join(_op(0x4F, 98, ("str", line)) for line in kalzith._lines(text))
    return _op(0x54, 0) + lines + _op(0x4F, 98, ("var", 134, 2)) + _op(0x4F, 98, ("var", 134, 3))


def script(night: bool = True) -> Tuple[bytes, List[int], int]:
    """SCRIPT, where each street's part of it starts, and where the part for a Great Feyr near does. First the part for
    one of them near (at NEAR_PART), then the streets', which go on to the one that sends a pack, each with its square.
    With NIGHT off every part ends at once.

    A game saved in Tyr calls the parts where they were: up to 3.0.6 the pack's stood before the streets' (PACK_ROOM
    bytes). It is at the end now, and only a jump to it there, so the streets' keep their places."""
    from .ravscripts import _code
    out = bytearray((0x19,))

    def part(*code) -> int:
        start = len(out)
        body, places = _code(*code)
        out.extend(body)
        for at in places:  # (the addresses _code writes are from its own start)
            at += start
            struct.pack_into(">H", out, at, struct.unpack_from(">H", out, at)[0] + start)
        return start

    near = part(_test(*_day()), "if", _test(*_about()), "if", _gone(), _say(FADING), "endif", "endif",
                _test(*_about()), "if", _op(0x14, 40, 23), "endif", bytes((EXIT,)))  # (the game's own fight)
    assert near == NEAR_PART
    held = len(out)
    out.extend(bytes((EXIT,)) * PACK_ROOM)
    streets = [part(_op(0x16, x, ("var", 2, 0)), _op(0x16, y, ("var", 2, 1)), _op(0x64, held))
               for _, (x, y) in STREETS]
    great = part(_test(*_day()), "if", _test(*_about(GREAT)), "if", _gone(GREAT), "endif", "endif",
                 _test(*_about(GREAT)), "if", _op(0x14, 40, 23), "endif", bytes((EXIT,)))
    here = ("var", 130, 0), ("var", 130, 1)
    some = ("expr", ["(", ("op", gpl.Op(0, 0x52, [("n", 3)])), ")", "+", ("n", 1)])
    came = _op(0x16, ("expr", _tonight()), ("var", 7, NUMBER))
    pack = part(
        _test(*nighthunters.night_test()), "if",
        _test("(", ("var", 141, SETTLED), "==", ("n", 0), ")", "and",
              "(", ("var", 135, NUMBER), "!=", *_tonight(), ")"), "if",
        _test("(", _distance(), ")", "==", ("n", AWAY)), "if",
        _test(("var", 135, NUMBER), "!=", ("n", 0)), "if", _test(*_great_night()), "if",  # (the first pack is small)
        _op(0x25, -GREAT, 1, *here, 6, 0), _op(0x08, -GREAT), _op(0x22, 18, -GREAT, 7, 0), _hooks(GREAT, great), came,
        "endif", "endif",
        _test(("var", 135, NUMBER), "!=", *_tonight()), "if",
        _op(0x25, -OBJECT, some, *here, 6, 0), _op(0x08, -OBJECT), _op(0x22, 18, -OBJECT, 7, 0), _hooks(),
        _test(("var", 135, NUMBER), "==", ("n", 0)), "if", _say(COMING), "endif", came, "endif",
        "endif", "endif", "endif", bytes((EXIT,)))
    jump = _op(0x64, pack)
    out[held:held + len(jump)] = jump
    if not night:
        out[1:] = bytes((EXIT,)) * (len(out) - 1)
    return bytes(out), streets, great


def script_chunks(chunks: gff.Chunks, skip=frozenset()) -> gff.Chunks:
    """GPLDATA.GFF's chunks (the copy's so far) with the feyrs: Tyr's master script and SCRIPT; none for a
    master script not as expected."""
    from . import scriptfixes
    from .ravscripts import SEQUEL_LONGEST, _code
    night = STILL not in skip
    code, streets, great = script(night)
    gone, great_gone = (_test(*_day(), "and", "(", *_about(who), ")") if night else _test(*_about(who))
                        for who in (OBJECT, GREAT))
    boxes = [_op(0x6A, *box, at, SCRIPT, 0) for (box, _), at in zip(STREETS, streets)] if night else []
    now, places = _code(gone, "if", _gone(), "endif", great_gone, "if", _gone(GREAT), "endif",
                        *([_hooks(), _hooks(GREAT, great)] if night else []), *boxes, BOX)
    key = ("MAS ", AREA)
    master = chunks.get(key, b"")
    if kalzith.ENTRIES not in chunks:
        return {}
    entries = chunks[kalzith.ENTRIES]
    for at in (NEAR_PART, *streets, great):  # (a save keeps a part by its entry: without one it is lost at the load)
        entries = kalzith.with_entry(entries, SCRIPT, at)
    fixed = scriptfixes.repaired(AREA, master, [scriptfixes.Repair(AREA, AT, BOX, now, SKIP, places)], SEQUEL_LONGEST)
    if fixed == master or ("GPL ", SCRIPT) in chunks:
        return {}
    return {key: fixed, ("GPL ", SCRIPT): code, kalzith.ENTRIES: entries}


def _eye(pixel: int, row: float) -> bool:
    return pixel in EYES and row < FACE


def small_bank(bank: bytes) -> bytes:
    """A figure bank (the Great Feyr's) at SCALE: each pixel the colour that counts for most in its square, the
    light teeth and the eyes ahead of the rest, so the face stays a face."""
    from .areaitems import word
    frames = []
    for index in range(word(bank, 4)):
        rows = sequelicons.decode(bank, index)
        width, height = len(rows[0]), len(rows)
        wide, high = -(-width * SCALE[0] // SCALE[1]), -(-height * SCALE[0] // SCALE[1])
        out = []
        for y in range(high):
            out.append([_mixed(rows, width, height, x, y) for x in range(wide)])
        frames.append([[p if p and _held(out, x, y) else None for x, p in enumerate(row)] for y, row in enumerate(out)])
    return art.plnr_frames(frames)


def _span(at: int, end: int):
    """The source pixels under the small one AT, each with the share of it covered."""
    step = SCALE[1] / SCALE[0]
    low, high = at * step, min(end, (at + 1) * step)
    return [(i, min(high, i + 1) - max(low, i)) for i in range(int(low), end) if i < high - 1e-9]


def _mixed(rows, width: int, height: int, x: int, y: int):
    share: Counter = Counter()
    for sy, down in _span(y, height):
        for sx, along in _span(x, width):
            pixel = rows[sy][sx]
            weight = (5 if _eye(pixel, sy / height) else 2.2 if pixel in LIGHT else 1) if pixel else 1
            share[pixel or 0] += down * along * weight
    clear = share.pop(0, 0)
    if not share or clear > CLEAR * (SCALE[1] / SCALE[0]) ** 2:
        return None
    return max(sorted(share), key=share.__getitem__)


def _held(rows, x: int, y: int) -> bool:
    """Whether the pixel has a neighbour: one alone is a speck."""
    return any(rows[b][a] for b in range(max(0, y - 1), min(len(rows), y + 2))
               for a in range(max(0, x - 1), min(len(rows[0]), x + 2)) if (a, b) != (x, y))


def small_motion(script_: bytes) -> bytes:
    """The figure's motion script with its anchors at SCALE (the steps as long as they were: the same move)."""
    out = bytearray(script_)
    for at in range(72, len(out) - 7, 8):  # (36 slots, then steps of 8 bytes: the anchor the 6th and 7th)
        out[at + 5], out[at + 6] = (round(v * SCALE[0] / SCALE[1]) for v in out[at + 5:at + 7])
    return bytes(out)


def object_chunks(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's chunks (the copy's so far) for the common feyr, OBJECT; none without the Great Feyr's."""
    from . import areasheet
    try:
        placed = bytearray(chunks["OJFF", GREAT])
        picture, = struct.unpack_from("<H", placed, 12)
        banks = {kind: small_bank(chunks[kind, picture]) for kind in ("BMP ", "CBMP")}
        motion = small_motion(chunks["SCMD", picture])
        records, end = dataitems.records(chunks["RDFF", GREAT])
        areasheet.apply(records, True, SHEET)
    except (KeyError, ValueError, IndexError, struct.error):
        return {}
    if any(kind != "GPL " and number == OBJECT for kind, number in chunks):
        return {}
    struct.pack_into("<H", placed, 12, OBJECT)
    for at in (2, 4):
        struct.pack_into("<h", placed, at, round(struct.unpack_from("<h", placed, at)[0] * SCALE[0] / SCALE[1]))
    sheet = bytearray(records[1].data)
    struct.pack_into("<h", sheet, SHEET_ID, -OBJECT)
    records[1] = records[1]._replace(data=bytes(sheet))
    return {("OJFF", OBJECT): bytes(placed), ("SCMD", OBJECT): motion,
            ("RDFF", OBJECT): dataitems.renumbered(dataitems.chunk(records, end), OBJECT),
            **{(kind, OBJECT): bank for kind, bank in banks.items()}}
