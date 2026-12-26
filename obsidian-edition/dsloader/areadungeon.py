"""Shattered Lands' dungeon walls, laid by the rules area 28 keeps to.

A Dungeon starts as solid rock. dig() takes a hole out of it, and lay() works out the tile, the wall picture and
the grid value of every square. The numbers are area 28's TILE and WALL numbers, so a layout can use them there or
borrow them with the kit "dungeon" (arearecast.py).

A hole shows the wall on its north side in three rows of face, and the walls beside it in a column each, so it needs
at least four rows and three columns. Its floor runs one row on, under the top of the wall to the south, which is a
picture drawn over whoever stands behind it. Light comes from the north-west: a wall shades two squares to the
south-east.
"""
import random
from functools import lru_cache

from .areas import COLS, ROWS

TOPS = (2, 9, 16, 22, 27, 28, 29, 30)
RIMS = range(1, 9)  # the wall pictures of a top's north edge
FACES = ((37, 38, 19), (7, 14, 20), (39, 42, 18))  # one column of face, from the top down
HEIGHT = 3
LIT, SHADED, SHADE_BELOW, SHADE_ABOVE = 26, 24, 33, 35  # the floor, and half of it shaded either side of the diagonal
SLOPE = 32


class Side:
    """The walls east (1) or west (-1) of a hole: a wall running down, where it meets a face, and its two ends."""

    def __init__(self, step, down, corner, foot, slope, end, tip):
        self.step, self.down, self.corner, self.foot = step, down, corner, foot
        self.slope, self.end, self.tip = slope, end, tip


SIDES = (Side(1, 25, (8, 15, 21), (41, 44, 46), 34, 9, 11), Side(-1, 23, (3, 10, 17), (40, 43, 45), SLOPE, 10, 12))
SOLID, BLOCKED = 192, 64


@lru_cache(maxsize=4096)
def ends(column):
    """The rows where the rock of a column stops, and those where it starts again."""
    turns = [y for y in range(1, ROWS) if column[y-1] != column[y]]
    return [y for y in turns if column[y-1]], [y for y in turns if column[y]]


class Dungeon:
    def __init__(self, seed=1):
        self.rock = [[True] * COLS for _ in range(ROWS)]
        self.random = random.Random(seed)
        self.tile = self.wall = self.grid = None

    def dig(self, west, north, east, south):
        for y in range(max(0, north), min(ROWS, south + 1)):
            for x in range(max(0, west), min(COLS, east + 1)):
                self.rock[y][x] = False

    def is_rock(self, x, y):
        """Off the map the last square runs on."""
        return self.rock[min(max(y, 0), ROWS - 1)][min(max(x, 0), COLS - 1)]

    def below(self, x, y):
        """How many rows an open square lies below the foot of the rock, if it's part of a face."""
        return next((k for k in range(1, HEIGHT + 1) if y >= k and self.is_rock(x, y - k)), 0)

    def faults(self):
        """The columns where two walls side by side end one or two rows apart, and holes too low for a face."""
        found = []
        columns = [ends(column) for column in zip(*self.rock)]
        for x in range(COLS):
            edges = list(zip(columns[x], columns[min(x + 1, COLS - 1)]))
            for one, other in edges:
                found += [(x, min(a, b)) for a in one for b in other if 0 < abs(a - b) < HEIGHT]
            feet, rims = edges[0][0], edges[1][0]
            found += [(x, a) for a in feet for b in rims if 0 < b - a <= HEIGHT]
        return found

    def lay(self):
        self.tile = [[0] * COLS for _ in range(ROWS)]
        self.wall = [[0] * COLS for _ in range(ROWS)]
        self.grid = [[0] * COLS for _ in range(ROWS)]
        squares = [(x, y) for y in range(ROWS) for x in range(COLS)]
        for x, y in squares:
            if not self.is_rock(x, y):
                self.lay_face(x, y) if self.below(x, y) else self.lay_side(x, y)
        for x, y in squares:
            if self.is_rock(x, y):
                if y and not self.is_rock(x, y - 1) and not self.grid[y-1][x]:
                    self.wall[y][x] = self.grid[y][x] = self.random.choice(RIMS)
                else:
                    self.put(x, y, self.random.choice(TOPS))
        self.shade()

    def put(self, x, y, tile):
        self.tile[y][x], self.grid[y][x] = tile, SOLID

    def lay_face(self, x, y):
        row = self.below(x, y) - 1
        for side in reversed(SIDES):
            if self.is_rock(x + side.step, y):
                return self.put(x, y, side.corner[row])
        if row == 0:
            column = self.random.choice(FACES)
            for k in range(HEIGHT):
                if y + k < ROWS:
                    self.put(x, y + k, column[k])

    def lay_side(self, x, y):
        for side in SIDES:
            beside = x + side.step
            if not 0 <= beside < COLS:
                continue
            if self.is_rock(beside, y):
                self.lay_wall_down(x, y, beside, side)
            elif row := self.below(beside, y):
                foot = y - row
                if foot == 0 or self.is_rock(beside, foot - 1):
                    self.put(x, y, side.foot[row-1])
                elif row == HEIGHT:
                    self.put(x, y, side.slope)
                else:
                    self.lay_end(x, y, side.end, row)

    def lay_wall_down(self, x, y, beside, side):
        start = y
        while start and self.is_rock(beside, start - 1):
            start -= 1
        if start == 0 or y - start > 2:
            self.put(x, y, side.down)
        elif y > start:  # its north end narrows to a point over two rows
            self.lay_end(x, y, side.tip, y - start)

    def lay_end(self, x, y, picture, row):
        """The two shut squares beside a wall's end. A tall picture on the second covers both."""
        self.grid[y][x] = SOLID
        if row == 2:
            self.wall[y][x], self.grid[y][x] = picture, BLOCKED + picture

    def shade(self):
        dark = {}

        def cast(x, y, *halves):
            dark.setdefault((x, y), set()).update(halves)

        for y in range(ROWS):
            for x in range(COLS):
                if not self.tile[y][x] or self.is_height(x, y):
                    continue
                if self.tile[y][x] == SLOPE:
                    cast(x + 1, y, SHADE_BELOW)
                    for down in (1, 2):
                        cast(x, y + down, SHADE_BELOW, SHADE_ABOVE)
                        cast(x + 1, y + down, SHADE_BELOW, SHADE_ABOVE)
                    continue
                for step in (0, 1):
                    cast(x + step + 1, y + step + 1, SHADE_BELOW, SHADE_ABOVE)
                    cast(x + step + 1, y + step, SHADE_BELOW)
                    cast(x + step, y + step + 1, SHADE_ABOVE)
        for y in range(ROWS):
            for x in range(COLS):
                if not self.tile[y][x]:
                    half = dark.get((x, y), ())
                    self.tile[y][x] = SHADED if len(half) == 2 else next(iter(half), LIT)

    def is_height(self, x, y):
        """A face above its foot and the far end of a wall are its height, which casts nothing. Rock below a wall
        running down is no far end: the wall goes on there."""
        if self.is_rock(x, y):
            return any(y >= k and not self.is_rock(x, y - k) and not self.grid[y-k][x] for k in (1, 2))
        return 0 < self.below(x, y) < HEIGHT
