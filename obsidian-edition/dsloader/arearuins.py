"""Shattered Lands' ruined brick walls, laid the way area 31 lays them. The numbers are its TILE and WALL numbers.

A wall across the map is two rows of face with its top course drawn over the row above and shade on the row below.
Where it has fallen, only the lower row is left with rubble over it. A wall down the map is three squares wide: its lit
west side, its top and its dark east side, with shade beyond. Walls meet where their lines cross or touch, and the
pieces for that depend on which of the four arms go on.
"""
import random
from typing import NamedTuple

ACROSS, DOWN = "across", "down"
FOOT = 2  # rows a wall down the map runs on past its last
OPEN = {60, 90, 91, 95, 104, 116, 117}  # ground with rubble or shade on it
MEET = 3  # A wall that ends this near another runs on to it.
LEAST = {ACROSS: 3, DOWN: 4}
GAP = 4  # squares of a breach, so that the rubble on both sides leaves a way through
FALLEN = {0: 0, 1: 9, 2: 5}  # squares of whole wall to each fallen stretch


class Wall(NamedTuple):
    """LINE is an ACROSS wall's upper row of face or a DOWN wall's middle column. FIRST and LAST are its ends."""
    way: str
    line: int
    first: int
    last: int
    worn: int = 0


def chance(x, y):
    """The same throw for a square each time, so that a wall keeps its look when another is drawn."""
    return random.Random(x * 131 + y * 9973)


# ---- the list of walls ----
def house(box):
    west, north, east, south = box
    return [((west, north), (east, north)), ((west, south), (east, south)),
            ((west, north), (west, south)), ((east, north), (east, south))]


def add(walls, line, worn):
    """The walls with one more. It joins one in the same line, and runs on to those it nearly meets."""
    (x, y), (u, v) = line
    way = ACROSS if y == v else DOWN
    at, (first, last) = (y, sorted((x, u))) if way == ACROSS else (x, sorted((y, v)))
    walls = list(walls)
    crossing = [w for w in walls if w.way != way]
    for other in [w for w in walls if w.way == way and abs(w.line - at) <= MEET]:
        if other.first - MEET <= last and first <= other.last + MEET:
            walls.remove(other)
            at, first, last = other.line, min(first, other.first), max(last, other.last)
    new = Wall(way, at, first, last, worn)
    for other in crossing:
        a, b = (new, other) if way == ACROSS else (other, new)
        a2, b2 = meet(a, b)
        walls[walls.index(other)] = b2 if way == ACROSS else a2
        new = a2 if way == ACROSS else b2
    if new.last - new.first + 1 < LEAST[way]:
        raise ValueError("Too short for a wall. Draw it longer")
    return walls + [new]


def meet(across, down):
    """The two walls, their ends moved to where their lines cross if they come near it."""
    if not (across.first - MEET <= down.line <= across.last + MEET
            and down.first - MEET <= across.line <= down.last + 1 + MEET):
        return across, down
    if abs(across.first - down.line) <= MEET:
        across = across._replace(first=down.line)
    elif abs(across.last - down.line) <= MEET:
        across = across._replace(last=down.line)
    if abs(down.first - across.line) <= MEET:
        down = down._replace(first=across.line)
    elif abs(down.last + 1 - across.line) <= MEET:
        down = down._replace(last=across.line - 1)
    return across, down


def breach(walls, box):
    """The walls without what stands in a box."""
    west, north, east, south = box
    found = []
    for wall in walls:
        foot = FOOT if wall.way == DOWN else 0
        if wall.way == ACROSS:
            hit, start, end = north <= wall.line + 1 and south >= wall.line - 1, west, east
        else:
            hit, start, end = west <= wall.line + 1 and east >= wall.line - 1, north, south
        if not hit or end < wall.first or start > wall.last + foot:
            found.append(wall)
            continue
        end = max(end, start + GAP - 1)
        start -= foot
        for first, last in ((wall.first, min(wall.last, start - 1)), (max(wall.first, end + 1), wall.last)):
            if last - first + 1 >= LEAST[wall.way]:
                found.append(wall._replace(first=first, last=last))
    return found


# ---- the pieces ----
class Laid:
    def __init__(self):
        self.solid, self.ground, self.tops = {}, {}, {}

    def result(self):
        """{square: (tile, wall picture)}. A top is drawn over open ground alone."""
        found = {at: (n, 0) for at, n in self.solid.items()}
        for at in (self.ground.keys() | self.tops.keys()) - self.solid.keys():
            found[at] = self.ground.get(at, 0), self.tops.get(at, 0)
        return found


def lay(walls):
    laid = Laid()
    across = [w for w in walls if w.way == ACROSS]
    down = [w for w in walls if w.way == DOWN]
    for wall in across:
        lay_across(laid, wall, [d.line for d in down if touches(wall, d)])
    for wall in down:
        lay_down(laid, wall, [a for a in across if touches(a, wall)])
    return laid.result()


def touches(across, down):
    return across.first <= down.line <= across.last and down.first <= across.line <= down.last + 1


def stretches(first, last, stops, worn, seed, least=1):
    """The squares of a wall that have fallen, clear of the STOPS where others meet it."""
    fallen = set()
    if not FALLEN[worn]:
        return fallen
    throw = chance(*seed)
    at = first + throw.randint(2, FALLEN[worn])
    while at < last:
        end = at + least - 1 + throw.randint(1, 2 + worn)
        if end < last - 1 and all(end + 3 < stop or stop < at - 3 for stop in stops):
            fallen.update(range(at, end + 1))
        at = end + throw.randint(3, FALLEN[worn] + 3)
    return fallen


def lay_across(laid, wall, joints):
    _, r, a, b, worn = wall
    west, east = a not in joints, b not in joints  # whether an end stands free
    fallen = stretches(a, b, [a, b, *joints], worn, (a, r))
    fallen |= {a} if west else set()
    fallen |= {b} if east else set()
    run = 0
    for x in range(a, b + 1):
        if x not in fallen:
            face = 67 if x - 1 == a and not west else chance(x, r).randint(68, 70)
            laid.solid[x, r], laid.solid[x, r+1] = face, face + 13
            laid.tops[x, r-1] = 22
            run = 0
            continue
        before, after = x > a and x-1 not in fallen, x < b and x+1 not in fallen
        if before:
            low, top = 86, 23
        elif after:
            low, top = 88, 24
        else:
            k = 2 if x == b and east else run % 3
            low, top = 87 + k, 27 + k
        laid.solid[x, r+1], laid.tops[x, r] = low, top
        run += 1
    for x in range(a + west, b + 1 + east):
        laid.ground.setdefault((x, r+2), 95)
    if west:
        laid.ground[a-1, r+1], laid.tops[a-1, r+1] = 104, 25
        laid.ground[a-1, r+2], laid.ground[a, r+2] = 116, 117
    if east:
        laid.ground[b+1, r+1], laid.tops[b+1, r+1] = 90, 26
        laid.ground[b+2, r+1], laid.ground[b+2, r+2] = 91, 60


def lay_down(laid, wall, met):
    _, m, first, last, worn = wall
    solid, ground, tops = laid.solid, laid.ground, laid.tops
    for y in range(first, last + 1):
        solid[m-1, y], solid[m, y], solid[m+1, y] = 56, 53, 57
        ground.setdefault((m+2, y), 60)
    rows = [a.line for a in met]
    fallen = sorted(stretches(first + 2, last - 1, [first - 1, last + 1, *rows, *(r + 1 for r in rows)], worn, (m, first), 3))
    for y in fallen:
        if y - 1 not in fallen:
            solid[m, y] = 100
            continue
        end = y + 1 not in fallen
        solid[m-1, y], solid[m+1, y] = 108, 128 if end else 110
        solid[m, y] = 127 if end else 109 if y % 2 else 119
    if first not in rows:
        corner(laid, m, first, False, False, False)
    if last + 1 not in rows:
        foot(laid, m, last + 1, False, False)
    for a in met:
        west, east, r = a.first < m, a.last > m, a.line
        if first < r:  # the wall runs on north of it
            if west:
                solid[m-1, r-1] = 53
            if east:
                solid[m+1, r-1] = 53
        if r <= last:
            corner(laid, m, r, west, east, first < r)
        else:
            foot(laid, m, r, west, east)


def corner(laid, m, r, west, east, above):
    """Where a wall down the map starts on a row, or passes a wall across it."""
    solid, ground, tops = laid.solid, laid.ground, laid.tops
    solid[m, r] = solid[m, r+1] = 53
    if not above:
        tops[m, r-1] = 22
    if west:
        solid[m-1, r], solid[m-1, r+1], solid[m-1, r+2] = 92, 101, 111
    elif not above:
        solid.pop((m-1, r), None)
        tops[m-1, r] = 19
    if east:
        solid[m+1, r], solid[m+1, r+1] = 67, 80
        tops.setdefault((m+1, r-1), 22)
        ground.pop((m+2, r), None)
    elif not above:
        solid.pop((m+1, r), None)
        ground.pop((m+2, r), None)
        tops[m+1, r] = 20
        solid[m+1, r+1], ground[m+2, r+1] = 102, 91


def foot(laid, m, r, west, east):
    """Where a wall down the map ends on row R, on a wall across it or standing free."""
    if west and east:
        return
    solid, ground = laid.solid, laid.ground
    solid[m, r], solid[m, r+1] = 96, 105
    if not west:
        solid[m-1, r], solid[m-1, r+1] = 129, 130
        ground[m-1, r+2], ground[m, r+2] = 116, 117
    if not east:
        solid[m+1, r], solid[m+1, r+1] = 97, 106
        for y in range(r, r+3):
            ground.setdefault((m+2, y), 60)
        ground.setdefault((m+1, r+2), 95)
        if west:
            ground.setdefault((m, r+2), 95)
