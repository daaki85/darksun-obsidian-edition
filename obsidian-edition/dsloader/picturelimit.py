"""How large a picture may be. Each game reads a picture (a BMP or CBMP chunk) into its picture store only up to a size
of its own, and draws nothing for a larger one: the figure is there, talks and blocks the way, and can't be seen. (Shattered
Lands compares the chunk's length at 2604Eh and 26622h of its program, Wake of the Ravager at 2A637h, 2A669h, 2AC25h
and 2AC3Ch.) The mod's drawings, longer walks and breath made a few of the sequel's figures larger than that.

  * fits(PICTURE, WAKE);
  * lean(PICTURE, SCRIPTS, FIGHTING): the frames none of SCRIPTS shows, emptied: a figure of the sequel's redrawn with its
    weapon in hand keeps the game's own frames before the new ones, their numbers being the script's;
  * within(OBJECTS, MADE, WAKE): what a copy of the objects' file gets, no picture of it too large to be drawn."""
import struct
from typing import Iterable, Optional, Set

from . import gff
from .idlerounds import CHANCE

LIMIT = {False: 60000, True: 37600}  # (Shattered Lands, Wake: the longest that is drawn)
KINDS = ("BMP ", "CBMP")  # (the sequel's figures have their fighting frames in a CBMP of the same number)
SLOTS, STEP = 36, 8  # (a script: where each stance and walk begins, then its steps)
JUMP, END, IDLE, FIGHTING = 1, 2, 8, 0x20  # (a step's flags; IDLE: idle.py's own, which goes on past its END;
#   FIGHTING: its frame is the fighting picture's)


def fits(picture: bytes, wake: bool) -> bool:
    return len(picture) <= LIMIT[wake]


def shown(script: bytes, fighting: Optional[bool] = None) -> Set[int]:
    """The frames SCRIPT comes to from any of its slots: of the fighting picture, the other one, or (None) either."""
    slots = struct.unpack_from(f"<{SLOTS}H", script)
    made = [script[at:at + STEP] for at in range(2 * SLOTS, len(script) - STEP + 1, STEP)]
    todo, seen = list(slots), set()
    while todo:
        at = todo.pop()
        if at in seen or at >= len(made):
            continue
        seen.add(at)
        frame, flags = made[at][0], made[at][2]
        if flags & JUMP:  # (to one of several, by chance: idlerounds.py)
            todo += {frame + (n & made[at][CHANCE]) for n in range(made[at][CHANCE] + 1)}
        elif not flags & END or flags & IDLE:
            todo.append(at + 1)
    return {made[at][0] for at in seen if not made[at][2] & JUMP and fighting in (None, bool(made[at][2] & FIGHTING))}


def lean(picture: bytes, scripts: Iterable[bytes], fighting: Optional[bool] = None) -> bytes:
    """PICTURE with nothing in the frames that none of SCRIPTS shows (shown), but for the first (a figure's until its
    script begins). They keep their size and their number."""
    count, = struct.unpack_from("<H", picture, 4)
    offsets = struct.unpack_from(f"<{count}I", picture, 6)
    keep = {0}.union(*(shown(script, fighting) for script in scripts))
    ends = dict(zip(sorted(offsets), [*sorted(offsets)[1:], len(picture)]))
    head = 6 + 4 * count
    body, places = bytearray(), []
    for frame, at in enumerate(offsets):
        places.append(head + len(body))
        body += picture[at:ends[at]] if frame in keep else picture[at:at + 4] + b"\xff"
    return struct.pack(f"<IH{count}I", head + len(body), count, *places) + bytes(body)


def slimmed(objects: gff.Chunks, kind: str, number: int, picture: bytes, script: Optional[bytes] = None) -> bytes:
    """PICTURE, for KIND NUMBER of the sequel's OBJECTS, lean by its script (or SCRIPT: always of the picture's number)."""
    script = script or objects.get(("SCMD", number))
    if not script:
        return picture
    return lean(picture, [script], kind == "CBMP" if ("CBMP", number) in objects else None)


def drawn_with(objects: gff.Chunks, number: int) -> Set[int]:
    return {obj for (kind, obj), data in objects.items()
            if kind == "OJFF" and len(data) >= 16 and struct.unpack_from("<H", data, 12)[0] == number}


def within(objects: gff.Chunks, made: gff.Chunks, wake: bool) -> gff.Chunks:
    """MADE, for a copy of OBJECTS: a picture over the game's limit without the frames nobody sees (the sequel's), and one
    that is still over it as OBJECTS has it, with its script and its objects: the figure without what was added to it. (A
    few of the sequel's own are over it as the game ships them, and stay.)"""
    out, after = dict(made), {**objects, **made}
    for (kind, number), picture in made.items():
        stock = objects.get((kind, number))
        if kind not in KINDS or fits(picture, wake) or stock is not None and not fits(stock, wake):
            continue
        less = slimmed(after, kind, number, picture) if wake else picture
        if fits(less, wake):
            out[kind, number] = less
        elif stock is not None:
            for key in [*((k, number) for k in (*KINDS, "SCMD")), *(("OJFF", obj) for obj in drawn_with(made, number))]:
                if key in objects and key in made:
                    out[key] = objects[key]
    return out
