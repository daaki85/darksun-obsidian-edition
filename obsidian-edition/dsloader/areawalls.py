"""Walls drawn on a layout with the games' own kits: rooms and passages in a dungeon (areadungeon), ruined brick walls
(arearuins), and a town's cut-away houses (areahouses). Each stroke goes in as ordinary edits, so the map stays the game's own tiles and wall pictures.

  room      a box of floor, with the wall round it
  passage   a line of floor, three squares wide
  rock      a box of solid rock, which closes what lies in it
  wall      a line of brick wall, straight or with one corner
  house     four brick walls round a box
  breach    a box where the brick walls fall away
  home      a town house: four walls round a box, with its floor
  inner     a line of house wall, straight
  door      a box where a house wall opens
  paving    a box of paving, or of the map's own ground again
  path      a street of trodden earth, three squares wide

draw(stock, layout, shape, points, use) gives a Drawn. POINTS are the squares the pointer went over. A dungeon is read
back from its tiles. Brick walls overlap too much for that, so the layout lists them: "ruins": [[...], ...]. The
builder takes no notice of that list. A town's strokes are listed the same way, under "town".
"""
import copy
import math
from collections import Counter
from typing import NamedTuple

from . import areacoast, areahouses, areapiece, arearecast, arearuins
from .areacoast import WALL, Drawn, key
from .areacheck import open_square
from .areadungeon import BLOCKED, FACES, HEIGHT, RIMS, SOLID, TOPS, Dungeon
from .areas import COLS, ROWS, square

ROOMS = "room", "passage", "rock"
BRICK = "wall", "house", "breach"
TOWN = {"home": "house", "inner": "wall", "door": "door", "paving": "ground", "path": "path"}  # a stroke's name in Town
KITS = {**dict.fromkeys(ROOMS, "dungeon"), **dict.fromkeys(BRICK, "ruins"), **dict.fromkeys(TOWN, "houses")}
BLACK = 1  # area 28's tile for what lies behind the walls
WIDE = 1  # a passage's squares each side of its middle
PATCH = 200  # The most squares of another floor laid inside a room, such as a carpet.
NEAR = 2, 1, 0, -1, -2


class Colours(NamedTuple):
    """The rock or brick, dark to light, then the dungeon's floor or the four tiles the brick stands on. A town has a
    floor as well: its paving and trodden earth."""
    ramp: list
    ground: list
    floor: list = None


def own(layout, name):
    """Whether the map is made from the kit's own area, whose walls need no new colours."""
    return layout["source"] == arearecast.key(layout["game"], name)


def nearest_ramp(stock, layout, name, part="rock"):
    """The map's colours nearest to a kit's, dark to light. Where many of the kit's fall on one of them the pattern
    is lost, so a stretch of the palette that runs from dark to light takes their place."""
    area, palette = arearecast.key(stock.game, name), arearecast.palette_of(stock, layout)
    near, steps = arearecast.nearest(stock, area, palette), [step[0] for step in arearecast.kit(name)[part]]
    found = [near.get(c, c) or 1 for c in steps]
    if len(set(found)) * 3 >= len(steps) * 2:
        return found
    own = areapiece.donor(stock, area).palette(abs(area))
    wanted = sorted((own[3*c:3*c+3] for c in steps), key=sum)
    least = min(len(steps), 5)
    stretches = [run[i:j] for run in areacoast.ramps(stock, layout)[1:]
                 for i in range(len(run)) for j in range(i + least, len(run) + 1)]

    def far(run):
        picked = (run[n * len(run) // len(wanted)] for n in range(len(wanted)))
        return sum(math.dist(palette[3*c:3*c+3], rgb) for c, rgb in zip(picked, wanted))
    return min(stretches, key=far, default=found)


def ramps(stock, layout, name, part="rock"):
    """The colours to offer: the nearest to the kit's, then the runs of the map's palette."""
    return [nearest_ramp(stock, layout, name, part)] + areacoast.ramps(stock, layout)[1:]


def colours(stock, layout, name):
    """The colours the map's walls have now, or the nearest to the kit's and the commonest open ground."""
    rule = layout.get("recast", {}).get(str(arearecast.key(stock.game, name)))
    if name == "dungeon":
        return (Colours(rule["ramp"], rule["floor"]) if rule else
                Colours(nearest_ramp(stock, layout, name), nearest_ramp(stock, layout, name, "floor")))
    near = [rule[part] if rule and part in rule else nearest_ramp(stock, layout, name, colour)
            for part, colour in (("ramp", "rock"), ("floor", "floor"))[:1 + (name == "houses")]]
    if rule and "land" in rule:
        return Colours(near[0], rule["land"], *near[1:])
    grid, found = stock.build(layout)[0]["GMAP", layout["area"]], [Counter() for _ in range(4)]
    names = {}
    for i, ref in enumerate(areacoast.shown(stock, layout)):
        if not grid[i]:
            names[key(ref)] = ref
            found[i % COLS % 2 + i // COLS % 2 * 2][key(ref)] += 1
    if not all(found):
        raise ValueError("The map has no open ground yet. Paint the ground first")
    return Colours(near[0], [names[c.most_common(1)[0][0]] for c in found], *near[1:])


# ---- strokes ----
def box(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


def route(points):
    """A drawn line made straight, or two straight lines with a corner on the side the pointer went round."""
    (x, y), (u, v) = points[0], points[-1]
    across, down = abs(u - x), abs(v - y)
    if min(across, down) <= 3:
        middle = sorted(p[across >= down] for p in points)[len(points) // 2]
        return [((x, middle), (u, middle)) if across >= down else ((middle, y), (middle, v))]
    corner = min(((u, y), (x, v)), key=lambda c: min(abs(p[0]-c[0]) + abs(p[1]-c[1]) for p in points))
    return [((x, y), corner), (corner, (u, v))]


# ---- dungeon ----
def read(stock, layout):
    """The map as a Dungeon: rock wherever its floor doesn't show."""
    area = arearecast.kit("dungeon")["area"]
    names = {key(reference(layout, area, n)): n for n in range(1, 256)}
    walls, grid = held(stock, layout, area), stock.build(layout)[0]["GMAP", layout["area"]]
    tiles = [names.get(key(ref), 0) for ref in areacoast.shown(stock, layout)]
    dungeon = Dungeon()
    for i, tile in enumerate(tiles):
        x, y = i % COLS, i // COLS
        dungeon.rock[y][x] = tile in (0, BLACK, *TOPS) or walls.get((x, y), 0) in RIMS
    for patch in patches(dungeon, {(i % COLS, i // COLS) for i, t in enumerate(tiles) if not t and grid[i] < BLOCKED}):
        for x, y in patch:
            dungeon.rock[y][x] = False
    return dungeon, tiles


def patches(dungeon, others):
    """The small pieces of another floor that lie in a room."""
    while others:
        patch, todo, inside = set(), [others.pop()], False
        while todo:
            x, y = todo.pop()
            patch.add((x, y))
            for at in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if at in others:
                    others.remove(at)
                    todo.append(at)
                elif at not in patch and 0 <= at[0] < COLS and 0 <= at[1] < ROWS and not dungeon.rock[at[1]][at[0]]:
                    inside = True
        if inside and len(patch) <= PATCH:
            yield patch


def slits(dungeon):
    """Holes too narrow for the walls on their two sides."""
    found = []
    for y, row in enumerate(dungeon.rock):
        x = 0
        while x < COLS:
            start = x
            while x < COLS and not row[x]:
                x += 1
            if 0 < x - start < 3 and start and x < COLS:
                found.append((start, y))
            x += 1
    return found


def faults(dungeon):
    return {*dungeon.faults(), *((x, y, "narrow") for x, y in slits(dungeon))}


def carve(dungeon, boxes, rock):
    """The dungeon with these boxes dug out or closed. Edges move a square or two where the walls need it."""
    known = faults(dungeon)
    for at in sorted(((w, n, e, s) for w in NEAR for n in NEAR for e in NEAR for s in NEAR
                      if len(boxes) == 1 or (w, n) == (e, s)), key=lambda at: (sum(map(abs, at)), at)):
        new = Dungeon()
        new.rock = [row[:] for row in dungeon.rock]
        for west, north, east, south in boxes:
            edges = west + at[0], north + at[1], east + at[2], south + at[3]
            if rock:
                for y in range(max(0, edges[1]), min(ROWS, edges[3]+1)):
                    for x in range(max(0, edges[0]), min(COLS, edges[2]+1)):
                        new.rock[y][x] = True
            else:
                new.dig(*edges)
        if faults(new) <= known:
            return new
    raise ValueError("Too close to another wall. Leave three squares between them, or draw it into the other room")


def boxes_of(shape, points):
    """The holes for a stroke. The wall takes three rows north of the floor and a column on each side."""
    if shape == "room":
        west, north, east, south = box(points)
        if east - west < 2 or south - north < 2:
            raise ValueError("Too small for a room. Draw it at least 3 squares wide and high")
        return [(west-1, north-HEIGHT, east+1, south)]
    found = []
    for line in route(points):
        west, north, east, south = box(line)
        found.append((west-WIDE-1, north-WIDE-HEIGHT, east+WIDE+1, south+WIDE))
    return found


def look(dungeon, x, y):
    """What a square shows, the same for pieces that stand in for each other, and None for black."""
    tile, wall = dungeon.tile[y][x], dungeon.wall[y][x]
    if tile in TOPS:
        near = any(not dungeon.is_rock(u, v) for u in (x-1, x, x+1) for v in (y-1, y, y+1))
        return "top" if near else None
    row = next((k for faces in FACES for k, n in enumerate(faces) if n == tile), None)
    return tile if row is None else ("face", row), "rim" if wall in RIMS else wall


def rooms(stock, layout, shape, points):
    old, tiles = read(stock, layout)
    boxes = [box(points)] if shape == "rock" else boxes_of(shape, points)
    new = carve(old, boxes, shape == "rock")
    old.lay()
    new.lay()
    changes = {}
    for y in range(ROWS):
        for x in range(COLS):
            now = look(new, x, y)
            if look(old, x, y) != now or (shape == "rock" and inside(boxes[0], x, y) and new.rock[y][x]
                                          and not tiles[square(x, y)]):
                changes[x, y] = (BLACK, 0, SOLID) if now is None else (
                    new.tile[y][x], new.wall[y][x], new.grid[y][x] & ~WALL)
    for x, y in list(changes):  # the three rows of one column of face go together
        row = new.below(x, y)
        if row and not new.rock[y][x]:
            for v in range(y-row+1, min(ROWS, y-row+1+HEIGHT)):
                if not new.rock[v][x]:
                    changes[x, v] = new.tile[v][x], new.wall[v][x], new.grid[v][x] & ~WALL
    close(stock.build(layout)[0]["GMAP", layout["area"]], changes)
    return changes


def close(grid, changes):
    """Block the tops of the walls south of a floor where open ground is behind them. The games leave these squares
    open, for whoever stands behind the wall, and it is the rock south of them that stops the party."""
    def leads(x, y):
        if not (0 <= x < COLS and y < ROWS):
            return False
        return open_square(changes[x, y][2] if (x, y) in changes else grid[square(x, y)])

    for (x, y), (tile, picture, value) in changes.items():
        if picture and open_square(value) and any(leads(u, y+1) for u in (x-1, x, x+1)):
            changes[x, y] = tile, picture, BLOCKED


def inside(edges, x, y):
    return edges[0] <= x <= edges[2] and edges[1] <= y <= edges[3]


# ---- brick ----
def brick(layout, shape, points, worn, land):
    """The squares a stroke of brick changes, and the walls the layout has then."""
    walls = [arearuins.Wall(*row) for row in layout.get("ruins", [])]
    if shape == "breach":
        after = arearuins.breach(walls, box(points))
        if after == walls:
            raise ValueError("No brick wall there. Draw a box over part of one")
    else:
        after = walls
        for line in arearuins.house(box(points)) if shape == "house" else route(points):
            after = arearuins.add(after, line, worn)
    old, new = arearuins.lay(walls), arearuins.lay(after)
    changes = {}
    for x, y in sorted(old.keys() | new.keys()):
        if old.get((x, y)) == new.get((x, y)) or not (0 <= x < COLS and 0 <= y < ROWS):
            continue
        tile, picture = new.get((x, y), (0, 0))
        was, _ = old.get((x, y), (0, 0))
        if tile:
            changes[x, y] = tile, picture, 0 if tile in arearuins.OPEN else SOLID
        elif was:
            changes[x, y] = land[x % 2 + y % 2 * 2], picture, 0
        else:  # a wall's top over ground that stays
            changes[x, y] = None, picture, None
    return changes, [list(w) for w in after]


# ---- town ----
def town(stock, layout, shape, points, kind):
    """The squares a stroke changes in a town, and its strokes then. KIND: the floor (areahouses.LAND and on)."""
    strokes, name = layout.get("town", []), TOWN[shape]
    if shape == "path":
        after = [*strokes, [name, areahouses.EARTH, *map(list, dict.fromkeys(between(points)))]]
    elif shape in ("home", "inner"):
        edges = box(points)
        if shape == "inner":
            across = abs(points[-1][0] - points[0][0]) >= abs(points[-1][1] - points[0][1])
            edges = ((edges[0], points[0][1], edges[2], points[0][1]) if across else
                     (points[0][0], edges[1], points[0][0], edges[3]))
        after = areahouses.fitted(strokes, name, kind, edges)
    else:
        after = [*strokes, [name, kind, *box(points)]]
    old, new = areahouses.Town(strokes), areahouses.Town(after)
    if shape == "door" and old.walls == new.walls:
        raise ValueError("No house wall there. Draw a box over part of one")
    was, now, land = old.lay(), new.lay(), colours(stock, layout, "houses").ground
    changes = {}
    for x, y in sorted(was.keys() | now.keys()):
        if was.get((x, y)) != now.get((x, y)):
            tile, picture, value = now.get((x, y), (None, 0, 0))
            if tile is None and was.get((x, y), (None,))[0]:
                tile = land[x % 2 + y % 2 * 2]
            changes[x, y] = tile, picture, value
    close(stock.build(layout)[0]["GMAP", layout["area"]], changes)
    return changes, after


def between(points):
    """Every square along the pointer's way."""
    yield points[0]
    for (x, y), (u, v) in zip(points, points[1:]):
        steps = max(abs(u - x), abs(v - y))
        yield from ((round(x + (u - x) * k / steps), round(y + (v - y) * k / steps)) for k in range(1, steps + 1))


# ---- onto the map ----
def reference(layout, area, tile):
    """A kit's tile as a layout names it."""
    return [area, tile] if layout["game"] == "sl" else {"game": "sl", "area": area, "tile": tile}


def held(stock, layout, area):
    """{square: the kit's wall picture on it}."""
    if stock.game == "wotr":
        return {(x, y): n for x, y, n, *owner in layout.get("rims", []) if owner == [area]}
    pictures = {n: n for n in range(1, 32)} if layout["source"] == area else {}
    pictures.update({n: picture if a == area else 0 for n, a, picture in layout.get("walls", [])})
    grid = stock.build(layout)[0]["GMAP", layout["area"]]
    return {(i % COLS, i // COLS): pictures.get(v & WALL, 0) for i, v in enumerate(grid) if v & WALL}


def put(stock, layout, name, rule, changes):
    """Lay CHANGES on a layout: {square: (tile, wall picture, grid value)}. A tile is a number of the kit's area or a
    layout's own reference, and None for a tile or a grid value leaves it alone."""
    area = arearecast.kit(name)["area"]
    if name == "houses" or not own(layout, name):
        layout.setdefault("recast", {})[str(arearecast.key(stock.game, name))] = rule
    grid = stock.build(layout)[0]["GMAP", layout["area"]]
    numbers = {}
    if stock.game == "sl":
        numbers = areapiece.wall_numbers(stock, layout, area, {picture for _, picture, _ in changes.values()} - {0})
    else:
        rims = [r for r in layout.get("rims", []) if (r[0], r[1]) not in changes]
        rims += [[x, y, picture, area] for (x, y), (_, picture, _) in changes.items() if picture]
        layout.pop("rims", None)
        if rims:
            layout["rims"] = rims
    tiles = {(r[0], r[1]): r for r in layout.get("tiles", [])}
    edits = {(r[0], r[1]): r for r in layout.get("grid", [])}
    for (x, y), (tile, picture, value) in changes.items():
        if tile is not None:
            ref = reference(layout, area, tile) if isinstance(tile, int) else tile
            tiles[x, y] = [x, y, *(ref if isinstance(ref, list) else [ref])]
        if value is None:
            value = grid[square(x, y)] & ~WALL
        elif value and stock.game == "wotr":
            value = BLOCKED  # Wake shades the ground beside a 192 by itself, and the kits have their own shade.
        edits[x, y] = [x, y, value | numbers.get(picture, 0)]
    layout["tiles"], layout["grid"] = list(tiles.values()), list(edits.values())


def draw(stock, layout, shape, points, use=None, worn=1, floor=areahouses.PAVED):
    """A copy of LAYOUT with the stroke on it. USE: Colours. WORN: 0 to 2, how much of a brick wall has fallen.
    FLOOR: what a house or the paving brush lays (areahouses.LAND or PAVED).
    Raises ValueError where it doesn't fit."""
    points = [(x, y) for x, y in points if 0 <= x < COLS and 0 <= y < ROWS]
    if not points:
        raise ValueError("Draw it on the map")
    name = KITS[shape]
    use = use or colours(stock, layout, name)
    layout = copy.deepcopy(layout)
    if name == "dungeon":
        rule = {"kit": name, "ramp": list(use.ramp), "floor": list(use.ground)}
        changes = rooms(stock, layout, shape, points)
    elif name == "houses":
        rule = {"kit": name, "land": use.ground}
        if not own(layout, name):
            rule.update(ramp=list(use.ramp), floor=list(use.floor))
        layout.setdefault("recast", {})[str(arearecast.key(stock.game, name))] = rule
        changes, layout["town"] = town(stock, layout, shape, points, floor)
    else:
        rule = {"kit": name, "ramp": list(use.ramp), "land": use.ground}
        changes, layout["ruins"] = brick(layout, shape, points, worn, use.ground)
    put(stock, layout, name, rule, changes)
    count = len(areapiece.designs(stock, layout))
    if count > areapiece.MOST:
        raise ValueError(f"This needs {count - areapiece.MOST} more tile numbers than the map has left")
    return Drawn(layout, sorted(changes), areapiece.MOST - count)
