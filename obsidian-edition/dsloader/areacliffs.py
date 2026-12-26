"""High ground laid the way Shattered Lands' areas 2 to 5 lay it, from one kit of rock faces and rims.

The game builds those coasts and crags on pairs of columns, the first of each pair even. Over a pair a cliff keeps
its row or goes one row down or up, never more, so a line of cliff is a list of steps, one letter a pair:

  south side (rock face, tiles)        north side (rim, wall pictures 1 to 12)
  L  the west end                      l  the west end
  D  one row down, going east          u  one row up, going east
  F  level                             f  level
  U  one row up                        d  one row down
  R  the east end                      r  the east end

Next to an end only one step fits the pictures: D after L, U before R, u after l and d before r.

A slab is a piece of high ground: a rim to the north, a face to the south, ground between. Lay slabs from north to
south. A later one covers the face of an earlier one, and that is how the game's coasts get their notches. The kit's
tile numbers are in art/grey-isles/recast/NAME.json; arearecast.py draws them over a layout's own ground.
"""
from . import arearecast
from .areas import COLS, ROWS

LOW, LAND, FACE, TOP = range(4)  # silt or sand, ground to walk on, rock face, the top of a crag
BLOCKED = 64


class Terrain:
    """A map's high ground: what stands on each square, its rock tile and rim picture, and what the rock shuts."""

    def __init__(self, kit="cliffs"):
        self.kit = arearecast.kit(kit)
        self.kind = [[LOW] * COLS for _ in range(ROWS)]
        self.rock = [[0] * COLS for _ in range(ROWS)]
        self.wall = [[0] * COLS for _ in range(ROWS)]
        self.shut = [[False] * COLS for _ in range(ROWS)]

    def put(self, x, y, kind, tile=0):
        if 0 <= x < COLS and 0 <= y < ROWS:
            self.kind[y][x], self.rock[y][x], self.wall[y][x] = kind, tile, 0
            self.shut[y][x] = kind != LAND

    def slab(self, north, south, crag=False, ends="LR"):
        """Lay one piece from the corners of its two sides, (column, row) from west to east.

        The rows are the rim's and the top of the face's. A CRAG stands on the ground: its face ends in rubble and
        its top can't be reached. ENDS says how the west and east ends look: "L" and "R" end in rock, "l" and "r"
        end on a beach, and anything else runs on, off the map or into another slab.
        """
        first, last = north[0][0] // 2, north[-1][0] // 2
        if (south[0][0] // 2, south[-1][0] // 2) != (first, last):
            raise ValueError("Both sides of a slab start and end at the same columns")
        rim = steps(north, "l" if ends[0] == "L" else "", "r" if ends[1] == "R" else "", "fud")
        face = steps(south, "L" if ends[0] in "Ll" else "", "R" if ends[1] in "Rr" else "", "FUD")
        for pair, ((_, top), (step, row)) in enumerate(zip(rim, face), first):
            for y in range(max(0, top + 1), row + (step == "D")):
                for x in (2 * pair, 2 * pair + 1):
                    self.put(x, y, TOP if crag else LAND)
            if not crag:
                self.uncorner(2 * pair, top)
        rows = [top for _, top in rim]
        self.lay_face(first, face, crag, (ends[0] == "l", ends[1] == "r"), rows)
        self.lay_rim(first, rim, crag)

    def uncorner(self, x, y):
        """Clear the corner of an older face from a pair of columns, once ground has covered the face below it."""
        if 0 <= y < ROWS and any(self.rock[y][at] and self.kind[y][at] == LAND for at in (x, x + 1)):
            for at in (x, x + 1):
                self.put(at, y, LAND)
                self.shut[y][at] = bool(y and self.wall[y-1][at])

    def lay_face(self, first, face, crag=False, beach=(False, False), rims=None):
        """Lay a line of (step, row) from pair FIRST on. RIMS: the rows north of which it must not reach."""
        for n, (step, row) in enumerate(face):
            x, above = 2 * (first + n), rims[n] if rims else -1
            grounded = crag or step == "L" and beach[0] or step == "R" and beach[1]
            pieces = self.kit["foot" if grounded else "face"]["f" if step == "F" and (first + n) % 4 == 1 else step]
            top = row + (step == "D")
            if top - 1 > above and step in "DU":  # a corner of the slope is on the square before it
                self.put(x + (step == "U"), top - 1, TOP if crag else LAND, self.kit["corner"][step])
                for side in (x, x + 1):
                    if 0 <= side < COLS and 0 <= top - 1 < ROWS:
                        self.shut[top - 1][side] = True
            for y, (west, east) in enumerate(pieces, top):
                if y > above:
                    self.put(x, y, FACE, west)
                    self.put(x + 1, y, FACE, east)

    def lay_rim(self, first, rim, crag=False):
        """Lay a line of (step, row) from pair FIRST on. Where it meets higher ground it isn't drawn."""
        for pair, (step, y) in enumerate(rim, first):
            pictures = self.kit["rim"][step][pair % len(self.kit["rim"][step])]
            for x, picture in zip((2 * pair, 2 * pair + 1), pictures):
                if 0 <= x < COLS and 0 <= y < ROWS and (crag or self.kind[y][x] != LAND):
                    self.wall[y][x] = picture
                    if y + 1 < ROWS and self.kind[y + 1][x] == LAND:
                        self.shut[y + 1][x] = True


def steps(corners, first, last, letters):
    """(step, row) for each pair along a line of corners, with its end pieces and at most one row a pair.

    LETTERS are the level, up and down steps. An up step is drawn on the row it rises to, a face's one excepted.
    """
    level, up, down = letters
    is_face = level == "F"
    start, pairs = corners[0][0] // 2, corners[-1][0] // 2 - corners[0][0] // 2
    row, goal = corners[0][1], corners[-1][1]
    line = []

    def go(way):
        nonlocal row
        line.append((level if way == 0 else down if way > 0 else up, row - (way < 0 and not is_face)))
        row += way

    ends = 1 if is_face else -1  # a face's ends stand higher than the line between them, a rim's lower
    if first:
        line.append((first, row))
        go(ends)
    aim = goal + ends if last else goal
    count = pairs - (2 if last else 0)
    while len(line) < count:
        left = count - len(line) - 1
        there = min(max(row_at(corners, start + len(line) + 1), aim - left), aim + left)
        go((there > row) - (there < row))
    if last:
        go(-ends)
        line.append((last, row))
    if row != goal or len(line) != pairs:
        raise ValueError(f"A cliff can't get from row {corners[0][1]} to row {goal} in {pairs} pairs of columns")
    return line


def row_at(corners, pair):
    for (x, y), (to_x, to_y) in zip(corners, corners[1:]):
        if 2 * pair <= to_x:
            return round(y + (to_y - y) * (2 * pair - x) / (to_x - x))
    return corners[-1][1]
