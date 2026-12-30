"""The squares beside a foe that whoever's turn it is can't get to, for the walk to strike it (DSCLOG's FOE_WAY).

Told to strike a foe further off (a click, or Tab and Enter), both games walk to the free square beside it that is nearest in a
straight line, and look for a way there only then (DSUN.EXE 22339h; the sequel's 25EE2h). With that square shut in, between a wall
and somebody else say, the game wrote NO PATH FROM HERE for a moment and nothing more came, though another square beside the same foe
was open (issue 1946). DSCLOG looks each square up in FOE_WAYS as the game measures how far it is, and one listed there counts as
out of reach, so the nearest of the others is taken. FOE_WAYS is in the helper's CLICK_NEAR, past its count: in a fight
clicknear.py's list is empty, and this has its room.

Only the foes that can be got to by another square are listed: for one shut in on every side the game's own words stay.
"""

import struct
from collections import deque
from typing import Dict, Iterable, List, Optional, Set, Tuple

from . import clicknear, squares, stealth

AT = 2  # (from CLICK_NEAR)
MOST = (clicknear.SIZE - AT - 2) // 4 - 1  # squares it has room for, and the FFFFh that ends them
NOBODY = 0xFFFF
SIZE = 2 + (MOST + 1) * 4  # (whose turn it is, then a foe, a column and a row each)

Square = Tuple[int, int]


def reached(walk_map: bytes, start: Square, wanted: Set[Square]) -> Set[Square]:
    """Those of WANTED there is a way to from START, whatever its length."""
    left = set(wanted)
    seen = {start}
    queue = deque(seen)
    while queue and left:
        col, row = queue.popleft()
        left.discard((col, row))
        for dx, dy, _ in squares.STEPS:
            to = col + dx, row + dy
            if to not in seen and squares.free(walk_map, *to):
                seen.add(to)
                queue.append(to)
    return wanted - left


def shut_in(gd, turn: int, at: Square, walk_map: bytes, foes: Iterable[int]) -> List[Tuple[int, int, int]]:
    """(foe, column, row) of each free square beside one of FOES that TURN, standing AT, has no way to, where it has a way to
    another beside the same foe."""
    beside: Dict[int, Set[Square]] = {}
    for foe in foes:
        creature = gd.combatant_creature(foe)
        if creature is None:
            continue
        x0, y0, x1, y1 = stealth.footprint(gd, foe, creature)
        free = {(x, y) for x in range(x0 - 1, x1 + 2) for y in range(y0 - 1, y1 + 2)
                if not (x0 <= x <= x1 and y0 <= y <= y1) and squares.free(walk_map, x, y)}
        if len(free) > 1:
            beside[foe] = free
    if not beside:
        return []
    open_ones = reached(walk_map, at, set().union(*beside.values()))
    return [(foe, *square) for foe, free in beside.items() if free & open_ones for square in sorted(free - open_ones)]


class FoeWays:
    def __init__(self):
        self._asked: Optional[tuple] = None
        self._table: Optional[bytes] = None  # as written

    def update(self, gd, click_near: Optional[int], foes: List[int]) -> None:
        """Keep FOE_WAYS, in CLICK_NEAR, up for the party member whose turn it is in a fight; FOES in the order they matter, should
        there be too many squares."""
        if click_near is None or not gd.in_combat():
            self._table = None  # (clicknear.py's list is there now)
            return
        table = self._made(gd, foes)
        if table == self._table:
            return
        at = click_near + AT
        # whose turn it is goes out first and comes last, so no half-written table is read
        gd.guest.write(at, struct.pack("<H", NOBODY))
        gd.guest.write(at + 2, table[2:])
        gd.guest.write(at, table[:2])
        self._table = table

    def _made(self, gd, foes: List[int]) -> bytes:
        nobody = b"\xff" * SIZE
        now = squares.mover(gd)
        if now is None or not foes:
            return nobody
        turn, walk_map = gd.whose_turn(), squares.walk_map(gd)
        if len(walk_map) < squares.MAP_W * squares.MAP_H:
            return nobody
        asked = turn, now[:2], tuple((foe, stealth.square(gd, foe)) for foe in foes), walk_map
        if self._asked == asked and self._table is not None:
            return self._table
        self._asked = asked
        x0, y0, x1, y1 = stealth.footprint(gd, turn, gd.combatant_creature(turn))
        if (x0, y0) != (x1, y1):  # (a beast on more squares than one: the game measures from other squares)
            return nobody
        rows = shut_in(gd, turn, now[:2], walk_map, foes)[:MOST]
        if not rows:
            return nobody
        return (struct.pack("<H", turn) + b"".join(struct.pack("<HBB", *row) for row in rows)).ljust(SIZE, b"\xff")
