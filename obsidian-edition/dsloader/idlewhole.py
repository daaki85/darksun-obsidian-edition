"""Keeps a standing figure in one piece while parts of it move by a dot (idlebreath.py, idlepeople.py). A line a dot thick that
crosses the edge of such a part came apart there: a feeler, a plume, a pointed ear, the thong a mace hangs on (#1739). What
has come loose goes after what it hung on."""

from collections import Counter
from typing import Dict, List, Optional, Sequence, Set, Tuple

Rows = List[List[Optional[int]]]
Point = Tuple[int, int]
Placed = Tuple[int, int, int]  # (a dot that knows where it stood: its column, its row and its colour)
Places = List[List[Optional[Placed]]]

AGAIN = 8  # (as often as this at the most: what hangs on something loose comes after it)


def places(rows: Rows) -> Places:
    """ROWS with dots that know where they stand: a frame made of these can be put together again by whole."""
    return [[None if dot is None else (x, y, dot) for x, dot in enumerate(row)] for y, row in enumerate(rows)]


def around(x: int, y: int) -> List[Point]:
    return [(x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]


def parts(dots: Set[Point]) -> List[Set[Point]]:
    """The separate parts of DOTS, the largest first."""
    left, found = set(dots), []
    while left:
        edge = [left.pop()]
        part = set(edge)
        while edge:
            near = left.intersection(around(*edge.pop()))
            left -= near
            part |= near
            edge += near
        found.append(part)
    return sorted(found, key=lambda part: (-len(part), min(part)))


def whole(rows: Rows, frame: Places) -> Rows:
    """The new FRAME of the figure in ROWS (made of its places) in its colours, with nothing loose that wasn't before."""
    return [[dot and dot[2] for dot in row] for row in together(rows, frame)]


def together(rows: Rows, frame: Places) -> Places:
    """FRAME with nothing loose, its dots still knowing where they stood: for a part that isn't done yet."""
    drawn = {(x, y): dot for y, row in enumerate(rows) for x, dot in enumerate(row) if dot is not None}
    now = {(x, y): dot for y, row in enumerate(frame) for x, dot in enumerate(row) if dot is not None}
    for _ in range(AGAIN):
        if not any([joined(part, now, drawn) for part in parts(set(now))[1:]]):
            break
    return [[now.get((x, y)) for x in range(len(row))] for y, row in enumerate(frame)]


def joined(part: Set[Point], now: Dict[Point, Placed], drawn: Dict[Point, int]) -> bool:
    """Whether the loose PART of a frame (NOW, by where each dot is) hung on something in the figure DRAWN: it is put there
    again, or the dot between the two is, if that was left out."""
    shown: Dict[Point, List[Point]] = {}
    for at, (x, y, _) in now.items():
        shown.setdefault((x, y), []).append(at)
    own = {now[at][:2] for at in part}
    ways: Counter = Counter()
    gone = []
    for x, y in sorted(part):
        stood = now[x, y]
        for near in around(*stood[:2]):
            if near not in drawn or near in own:
                continue
            here = x + near[0] - stood[0], y + near[1] - stood[1]  # (where it would be beside the part)
            if near in shown:
                there = min(shown[near], key=lambda at: abs(at[0] - here[0]) + abs(at[1] - here[1]))
                ways[there[0] - here[0], there[1] - here[1]] += 1
            else:
                gone.append((here, (*near, drawn[near])))
    if ways:
        right, down = max(ways, key=lambda way: (ways[way], -abs(way[0]) - abs(way[1]), way))
        for (x, y), dot in [(at, now.pop(at)) for at in part]:
            now.setdefault((x + right, y + down), dot)
        return True
    for here, dot in gone:
        now.setdefault(here, dot)
    return bool(gone)
