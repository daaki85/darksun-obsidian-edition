"""A new map with nothing on it: one of the games' maps with its plain ground laid from edge to edge, open to walk on, and
nobody and nothing there. It keeps that map's colors, tiles and music."""
import random
from collections import Counter, defaultdict

from . import areas

PATTERN = 16  # squares a side, for ground whose tiles lie in no fixed order
OFTEN = 10    # one pair of rows is the ground if it makes up at least 1 in this many of the open blocks
BESIDE = 25   # a tile belongs to the ground if it is at least 1 in this many of the neighbors of its commonest tile


def plain(stock, area):
    """The map's commonest ground, as rows of tile numbers to repeat. Most maps lay a block of 2 by 2. Some of Wake of the
    Ravager's mix their tiles, and those get a larger pattern whose tiles lie beside each other as they do on the map."""
    region = stock.region(area)
    grid, ground = region["GMAP", area], region[stock.ground, area]
    at = {(x, y): ground[y*areas.COLS + x] for y in range(areas.ROWS) for x in range(areas.COLS) if grid[y*areas.COLS + x] == 0}
    blocks = Counter(tuple(at[x+i, y+j] for j in (0, 1) for i in (0, 1)) for y in range(0, areas.ROWS, 2) for x in range(0, areas.COLS, 2)
                     if all((x+i, y+j) in at for j in (0, 1) for i in (0, 1)))
    block, count = blocks.most_common(1)[0]
    if count*OFTEN >= blocks.total():
        return [list(block[:2]), list(block[2:])]
    right, below = defaultdict(Counter), defaultdict(Counter)
    for (x, y), tile in at.items():
        for after, spot in (right, (x+1, y)), (below, (x, y+1)):
            if spot in at:
                after[tile][at[spot]] += 1
    most = Counter(at.values()).most_common(1)[0][0]
    near = Counter()
    for after in right, below:
        near.update(after[most])
        near.update({tile: following[most] for tile, following in after.items()})
    tiles = sorted({tile for tile, n in near.items() if n*BESIDE >= near.total()} | {most})
    chance = random.Random(area)  # (the same ground every time)
    rows = [[most]*PATTERN for _ in range(PATTERN)]
    for y in range(PATTERN):
        for x in range(PATTERN):
            rows[y][x] = chance.choices(tiles, [(right[rows[y][x-1]][t] + .01) * (below[rows[y-1][x]][t] + .01) for t in tiles])[0]
    return rows


def layout(stock, source, area):
    """A blank map numbered AREA with the ground and colors of SOURCE."""
    things = len(stock.region(source)["ETAB", source]) // areas.OBJECT.size
    return dict(game=stock.game, source=source, area=area, version=1, fill=plain(stock, source), open=True,
                objects=[[i, None] for i in range(things)])
