"""Shattered Lands' cut-away houses, laid the way area 11 lays them. The numbers are its TILE and WALL numbers.

A wall across the map is one row of top with two rows of face below it. The top is a picture over open ground, so that
the party can stand behind it. A wall down the map is a column of top, lit on its west side and dark on its east side,
and where it stops it has the two rows of face too. Below a face and beside a dark side the ground is in shade.

A Town is replayed from its strokes, which the layout lists: "town": [["house", 1, 10, 10, 24, 22], ...]. The builder
takes no notice of that list. Each row is a stroke's name, its floor and its box. A path has squares instead of a box.
"""
import random

from .areas import COLS, ROWS

LAND, PAVED, EARTH = range(3)
TOPS, FACE, FOOT = (4, 65), (11, 8, 9, 10), (67, 68, 69, 18)
OVER, WEST_TIP, EAST_TIP, WEST_END, EAST_END = range(1, 6)  # the wall pictures
SOLID, BLOCKED = 192, 64
HEIGHT = 2
NEAR = 3  # A wall that ends this near another runs on to it.
DOOR = 3  # the fewest squares a doorway leaves
STONES = 93, 81  # paving, and the ring of red stones near its edge

# Each piece over open ground and over paving. Those on open ground have stencils in the kit, so any ground will do.
PIECES = {
    "below": (114, 74), "below, half lit west": (137, 113), "below, lit": (136, 112),
    "lit side": (155, 82), "lit side below": (138, 75), "dark side": (153, 73), "dark side, first": (166, 189),
    "beside": (103, 80), "beside, first": (159, 71),
    "west end": (154, 101), "west foot": (156, 109),
    "east end": (102, 73), "east foot": (111, 70), "east foot, across": (158, 70),
}
LIT = PIECES["below, lit"][0]  # nearly all ground, so a path ends on it as on the ground itself
# A trodden path by the sides where the ground outside it shows: north 1, south 2, west 4, east 8.
PATH = {0: 45, 1: 37, 2: 38, 4: 48, 8: 49, 5: 50, 9: 52, 6: 61, 10: 62}
SIDES = ((0, -1, 1), (0, 1, 2), (-1, 0, 4), (1, 0, 8))


def within(x, y):
    return 0 <= x < COLS and 0 <= y < ROWS


def squares(edges):
    west, north, east, south = edges
    return ((x, y) for y in range(north, south + 1) for x in range(west, east + 1) if within(x, y))


class Town:
    def __init__(self, strokes=()):
        self.walls, self.floor = set(), {}
        for name, kind, *place in strokes:
            getattr(self, name)(kind, *place)

    # ---- strokes ----
    def house(self, kind, west, north, east, south):
        self.ground(kind, west, north + 1, east, south)
        for line in ((west, north, east, north), (west, south, east, south),
                     (west, north, west, south), (east, north, east, south)):
            self.walls.update(squares(line))

    def wall(self, _, west, north, east, south):
        self.walls.update(squares((west, north, east, south)))

    def ground(self, kind, *edges):
        for at in squares(edges):
            self.floor[at] = kind

    def path(self, kind, *places):
        for x, y in places:
            self.ground(kind, x - 1, y - 1, x + 1, y + 1)

    def door(self, _, *edges):
        found = self.opening(edges)
        for x, y in found:
            if (x, y + 1) not in self.walls and (x, y) in self.floor:  # the floor runs out through the doorway
                self.ground(self.floor[x, y], x, y + 1, x, y + HEIGHT)
        self.walls -= found

    def opening(self, edges):
        """The wall squares a doorway drawn as this box takes out. The box may lie on the wall's face or its side."""
        west, north, east, south = edges
        across = {(x, y) for x, y in self.walls if west <= x <= east and north - HEIGHT <= y <= south
                  and ((x-1, y) in self.walls or (x+1, y) in self.walls)}
        down = {(x, y) for x, y in self.walls if west <= x <= east and north <= y <= south} - across
        if not across and not down:  # only the foot or a side of a wall down the map
            down = {(x, y) for x, y in self.walls if west - 1 <= x <= east + 1 and north - HEIGHT <= y <= south
                    and (x-1, y) not in self.walls and (x+1, y) not in self.walls}
        found = set()
        if across and not (down and south - north > east - west):
            for y in {y for _, y in across}:
                found.update((x, y) for x in range(west, max(east, west + DOOR - 1) + 1))
        for x in {x for x, _ in down} if not found else ():
            # The wall's north part ends in a face of its own.
            found.update((x, y) for y in range(north - HEIGHT, max(south, north + DOOR - 1) + 1))
        return found & self.walls

    # ---- what stands where ----
    def faces(self):
        """{square: 1 for the upper row of a face, 2 for the lower}."""
        return {(x, y + k): k for x, y in self.walls if (x, y + 1) not in self.walls for k in (1, 2)}

    def runs_down(self, x, y):
        return (x, y) in self.walls and (x, y - 1) in self.walls

    def faults(self):
        """The squares where two walls stand too near each other for their pieces."""
        found = set()
        for x, y in self.walls:
            if (x, y + 1) not in self.walls:
                found.update((x, y, "below") for k in (2, 3) if (x, y + k) in self.walls)
            if self.runs_down(x, y):
                found.update((x, y, "beside") for k in (1, 2, 3) if self.runs_down(x + k, y))
        return found

    # ---- the pieces ----
    def lay(self):
        """{square: (tile, wall picture, grid value)}. The tile is None where the ground there stays."""
        self.face, self.tiles, self.pictures, self.grid = self.faces(), {}, {}, {}
        lower = [at for at, row in self.face.items() if row == 2]
        self.shaded = {(x, y + 1) for x, y in lower if self.open(x, y + 1)}
        for x, y in self.shaded:
            self.piece(x, y, "below")
        for (x, y), row in self.face.items():
            self.lay_face(x, y, row)
        for x, y in self.walls:
            if self.runs_down(x, y):
                self.lay_down(x, y)
            elif self.runs_down(x - 1, y) or self.runs_down(x + 1, y):
                self.solid(x, y, TOPS[x % 2])
            else:
                self.pictures[x, y] = OVER
        for (x, y), row in self.face.items():
            if row == 1:
                self.lay_ends(x, y)
        self.lay_grounds()
        return {at: (self.tiles.get(at), self.pictures.get(at, 0), self.grid.get(at, 0))
                for at in self.tiles.keys() | self.pictures.keys() if within(*at)}

    def open(self, x, y):
        return (x, y) not in self.walls and (x, y) not in self.face

    def solid(self, x, y, tile):
        self.tiles[x, y], self.grid[x, y] = tile, SOLID

    def piece(self, x, y, name, solid=False):
        self.tiles[x, y] = PIECES[name][self.floor.get((x, y)) == PAVED]
        self.grid[x, y] = SOLID if solid else 0

    def tip(self, x, y, picture):
        self.pictures[x, y], self.grid[x, y] = picture, BLOCKED

    def lay_face(self, x, y, row):
        west, east = self.runs_down(x - 1, y), self.runs_down(x + 1, y)
        if row == 1:
            self.solid(x, y, 7 if west else 12 if east else FACE[x % 4])
        else:
            self.solid(x, y, (119 if y % 2 else 66) if west else 20 if east else FOOT[x % 4])

    def lay_down(self, x, y):
        self.solid(x, y, TOPS[(x + y) % 2])
        first = not self.runs_down(x, y - 1)
        west, east = x - 1, x + 1
        if self.open(west, y):
            if first and (west, y - 1) not in self.walls:
                self.tip(west, y, WEST_TIP)
            else:
                self.piece(west, y, "lit side below" if (west, y) in self.shaded else "lit side", True)
        if self.open(east, y):
            if first and (east, y - 1) not in self.walls:
                self.tip(east, y, EAST_TIP)
                return
            second = not first and not self.runs_down(x, y - 2) and (east, y - 2) not in self.walls
            self.piece(east, y, "dark side, first" if second else "dark side", True)
            if self.open(east + 1, y) and (east + 1, y) not in self.shaded and not self.runs_down(east + 2, y):
                self.piece(east + 1, y, "beside")

    def lay_ends(self, x, y):
        """Beside the two rows of face where a wall stops: at a doorway, a corner or its foot."""
        down = self.runs_down(x, y - 1)
        if self.free(x + 1, y):
            if down:
                self.piece(x + 1, y, "east end", True)
            else:
                self.tip(x + 1, y, EAST_END)
            self.piece(x + 1, y + 1, "east foot" if down else "east foot, across", True)
            self.under(x + 1, y + 2, "below")
            if self.free(x + 2, y + 1):
                self.under(x + 2, y + 1, "beside" if down else "beside, first")
                self.under(x + 2, y + 2, "beside")
                if down:
                    self.under(x + 2, y, "beside")
        if self.free(x - 1, y):
            if down:
                self.piece(x - 1, y, "west end", True)
            else:
                self.tip(x - 1, y, WEST_END)
            self.piece(x - 1, y + 1, "west foot", True)
            self.under(x - 1, y + 2, "below, lit")
            self.under(x, y + 2, "below, half lit west")

    def free(self, x, y):
        return self.open(x, y) and not self.runs_down(x, y + 1)

    def under(self, x, y, name):
        if self.open(x, y) and not self.grid.get((x, y)):
            self.piece(x, y, name)

    def lay_grounds(self):
        paved = {at for at, kind in self.floor.items() if kind == PAVED and self.open(*at)}
        plain = {at for at in paved | {at for at in self.walls if self.floor.get(at) == PAVED} if at not in self.tiles}
        ring = {(x, y) for x, y in plain
                if any((u, v) not in plain for u in (x-1, x, x+1) for v in (y-1, y, y+1))
                and not any((u, y) in self.face for u in range(x - DOOR, x + DOOR + 1))}
        for x, y in plain:
            self.tiles[x, y] = STONES[(x, y) in ring and not ring.isdisjoint(((x-1, y), (x+1, y), (x, y-1), (x, y+1)))]
        for (x, y), kind in self.floor.items():
            if kind == EARTH and (x, y) not in self.tiles and ((x, y) not in self.walls or not self.runs_down(x, y)):
                bits = sum(bit for u, v, bit in SIDES if self.floor.get((x+u, y+v), LAND) == LAND
                           and self.open(x+u, y+v) and self.tiles.get((x+u, y+v)) in (None, LIT))
                bits &= ~2 if bits & 3 == 3 else ~0  # No piece shows the ground on two sides facing each other.
                bits &= ~8 if bits & 12 == 12 else ~0
                self.tiles[x, y] = (random.Random(x * 131 + y * 9973).choice((45, 45, 45, 44, 46)) if not bits
                                    else PATH[bits])


# ---- strokes that fit ----
def fitted(strokes, name, kind, edges):
    """The strokes with one more. A wall moves a square or two where others stand too near, and runs on to those it
    nearly meets."""
    town = Town(strokes)
    known = town.faults()
    west, north, east, south = edges
    if name == "house" and (east - west < 5 or south - north < 6):
        raise ValueError("Too small for a house. Draw it at least 6 squares wide and 7 high")
    if name == "wall" and max(east - west, south - north) < 2:
        raise ValueError("Too short for a wall. Draw it longer")
    moves = sorted(((w, n) for w in range(-2, 3) for n in range(-2, 3)), key=lambda at: (abs(at[0]) + abs(at[1]), at))
    for w, n in moves:
        moved = west + w, north + n, east + w, south + n
        if not (within(*moved[:2]) and within(*moved[2:])):
            continue  # squares off the map are dropped, so nothing would be wrong with a wall that isn't there
        if name == "wall":
            moved = joined(town.walls, moved)
            if (w or n) and len(set(squares(moved)) - town.walls) < 3:
                continue  # moved on to the wall it was too near
        after = [*strokes, [name, kind, *moved]]
        if Town(after).faults() <= known:
            return after
    raise ValueError("Too close to another wall. Leave three squares between them, or draw it on to the other wall")


def joined(walls, line):
    """A line run on to the walls its two ends nearly meet, or cut back to one they just pass. A short line across a wall
    would be cut back to that wall from both ends: it stays as drawn (#1547)."""
    west, north, east, south = line

    def reach(x, y, u, v):
        for k in range(NEAR + 1):
            if (x + u*k, y + v*k) in walls:
                return x + u*k, y + v*k
        return next(((x - u*k, y - v*k) for k in range(1, NEAR + 1) if (x - u*k, y - v*k) in walls), (x, y))
    if north == south:
        run = reach(west, north, -1, 0)[0], north, reach(east, north, 1, 0)[0], south
    else:
        run = west, reach(west, north, 0, -1)[1], east, reach(east, south, 0, 1)[1]
    return line if run[:2] == run[2:] else run
