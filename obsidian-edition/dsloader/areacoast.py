"""Cliffs drawn on a layout: an outline or a line, laid by the games' rules (areacliffs) as ordinary edits.

  ground   high ground inside an outline: rims along the north, rock faces along the south, notched ends
  crag     the same, standing on the ground, with rubble at its foot and a top nobody reaches
  front    one line of rock face, the high ground north of it
  back     one line of rim, the high ground south of it

draw(stock, layout, shape, squares) gives a Drawn, with a new layout. The map's own two grounds show above and
below the rock. grounds() finds them, and "recast" keeps them with the rock's colours.
"""
import copy
from collections import Counter
from typing import NamedTuple

from . import areapiece, areas, arearecast, ravshine
from .areacliffs import BLOCKED, FACE, LAND, LOW, TOP, Terrain, steps
from .areas import COLS, ROWS

SHAPES = "ground", "crag", "front", "back"
KIT = "cliffs"
# The points of a coast stand this many rows apart, about as in the games' own.
NEAR, FAR = 6, 12
WALL = 31
SMALL = 5  # pairs of columns: two for each end and one between


class Drawn(NamedTuple):
    layout: dict
    squares: list  # the squares that changed
    left: int  # tile numbers the map has left


class Grounds(NamedTuple):
    """The four tiles of the ground above and below the rock, as a layout names them, and the rock's colours."""
    land: list
    low: list
    ramp: list


def own(layout):
    """Whether the map is made from the kit's own area, whose cliffs need no new colours."""
    return layout["source"] == arearecast.key(layout["game"], KIT)


def rock_tile(layout, tile):
    """A rock tile as a layout names it."""
    area = arearecast.kit(KIT)["area"]
    return [area, tile] if layout["game"] == "sl" else [{"game": "sl", "area": area, "tile": tile}]


def shown(stock, layout):
    """Each square's tile as a layout names it: [area, tile], or an art reference."""
    region, src = stock.region(layout["source"]), layout["source"]
    base = areas.filled(layout) if "fill" in layout else region[stock.ground, src]
    found = [[src, t] for t in base]
    for x, y, *ref in layout.get("tiles", []):
        found[areas.square(x, y)] = ref if len(ref) == 2 else ref[0] if isinstance(ref[0], dict) else [src, ref[0]]
    return found


def key(ref):
    return tuple(ref) if isinstance(ref, list) else tuple(sorted(ref.items()))


def block(tiles, col, row):
    """The four tiles of the repeating ground at a square, in reading order from an even corner."""
    x, y = min(col, COLS-2) & ~1, min(row, ROWS-2) & ~1
    return [tiles[areas.square(x+dx, y+dy)] for dy in (0, 1) for dx in (0, 1)]


def rock_ramp(stock, layout):
    """The map's colours nearest to the kit's rock, dark to light."""
    first, last = arearecast.kit(KIT)["rock"]
    nearest = arearecast.nearest(stock, arearecast.key(stock.game, KIT), arearecast.palette_of(stock, layout))
    return [nearest.get(c, c) for c in range(first, last+1)]


def ramps(stock, layout, least=8):
    """Runs of the map's palette that go steadily from dark to light, for the rock: the nearest to the kit's first."""
    palette = arearecast.palette_of(stock, layout)
    cycling = ravshine.CYCLED if stock.game == "wotr" else ravshine.SL_CYCLED
    light = [sum(palette[3*c:3*c+3]) for c in range(256)]
    found, start = [], 24
    for c in range(25, 241):
        way = light[c] - light[c-1]
        run = light[c-1] - light[start]
        if c == 240 or cycling & {c-1, c} or abs(way) > 24 or way == 0 or (run and (way > 0) != (run > 0)):
            if c - start >= least and abs(run) >= 45:
                line = list(range(start, c))
                found.append(line if run > 0 else line[::-1])
            start = c
    return [rock_ramp(stock, layout)] + found


def grounds(stock, layout):
    """The grounds and rock the map's cliffs have now, or the commonest open and blocked ground it has."""
    rule = layout.get("recast", {}).get(str(arearecast.key(stock.game, KIT)))
    if rule:
        return Grounds(rule["land"], rule["low"], rule["ramp"])
    tiles, grid = shown(stock, layout), stock.build(layout)[0]["GMAP", layout["area"]]
    counts = [[Counter() for _ in range(4)] for _ in range(2)]
    names = {}
    for i, ref in enumerate(tiles):
        if not grid[i] & WALL:
            names[key(ref)] = ref
            counts[grid[i] >= BLOCKED][i % COLS % 2 + i // COLS % 2 * 2][key(ref)] += 1
    found = [[names[c.most_common(1)[0][0]] for c in four] if all(four) else None for four in counts]
    if not any(found):
        raise ValueError("Choose the high ground and the low ground first")
    land, low = found[0] or found[1], found[1] or found[0]
    return Grounds(land, low, rock_ramp(stock, layout))


# ---- shapes ----
def climb(pairs, seed):
    """How many rows a coast moves over so many pairs: one a pair, with a level step now and then."""
    return pairs - max(0, pairs - 3 + seed % 3) // 5


def smooth(rows, first, last, down):
    """The line round these rows, outside them, that moves one row at most over each pair. ROWS: {pair: row}."""
    pick, sign = (max, -1) if down else (min, 1)
    return {q: pick(row + sign*climb(abs(p-q), row) for p, row in rows.items()) for q in range(first, last+1)}


def fill(rows, top, bottom):
    """Add a point in the widest stretch of coast without one."""
    ends = sorted([top - NEAR//2, *rows, bottom + NEAR//2])
    gap, after = max((b - a, a) for a, b in zip(ends, ends[1:]))
    rows.append(max(top, min(bottom, after + gap//2 + (after % 3 - 1 if gap > NEAR else 0))))
    rows.sort()


def tips(edge):
    """The rows where a side's points stand: where it reaches out furthest, then enough between. EDGE: {row: how
    far in it is}. A coast laid before keeps its points."""
    top, bottom = min(edge), max(edge)
    rows = []
    for y in sorted(edge, key=lambda y: (edge[y], (y*7 + len(edge)) % 5, y)):
        near = [edge[v] for v in range(y-3, y+4) if v in edge]
        if edge[y] == min(near) and all(abs(y-v) >= NEAR for v in rows) and (
                len(edge) < NEAR or min(y - top, bottom - y) >= 2 or edge[y] < max(near)):
            rows.append(y)
    rows = sorted(rows) or [(top + bottom) // 2]
    while max(b - a for a, b in zip([top - NEAR//2, *rows], [*rows, bottom + NEAR//2])) > FAR:
        fill(rows, top, bottom)
    return rows


def slabs(squares):
    """The slabs, north to south, that fill an outline: (north corners, south corners, ends) for Terrain.slab."""
    rows = {}
    for x, y in squares:
        rows.setdefault(y, set()).add(x//2)
    top, bottom = min(rows), max(rows)
    spans = {y: (min(p), max(p)) for y, p in rows.items()}
    if max(b for _, b in spans.values()) - min(a for a, _ in spans.values()) + 1 < SMALL:
        raise ValueError(f"Too narrow for a cliff. Draw it at least {2*SMALL} squares wide")
    north, south = {}, {}
    for y, (a, b) in spans.items():
        for p in range(a, b+1):
            north[p], south[p] = min(y, north.get(p, y)), max(y+1, south.get(p, 0))
    # Off the top or the bottom of the map the ground runs on.
    north = {p: -3 if y == 0 else y for p, y in north.items()}
    south = {p: ROWS+3 if y == ROWS else y for p, y in south.items()}
    wests, easts = tips({y: a for y, (a, _) in spans.items()}), tips({y: -b for y, (_, b) in spans.items()})
    while len(wests) != len(easts):
        fill(min(wests, easts, key=len), top, bottom)
    result, reach = [], {}
    for left, right in zip(wests, easts):
        while left not in spans or right not in spans:
            left, right = (y if y in spans else y-1 for y in (left, right))
        west, east = spans[left][0], spans[right][1] + 1
        if east - west < SMALL:
            continue
        gap = east - west - SMALL
        laid = trimmed(slab(north, south, west, east, left, left + max(-gap, min(gap, right - left))), reach)
        if laid:
            result.append(laid)
            reach.update(laid[1])
    if not result:
        raise ValueError(f"Too narrow for a cliff. Draw it at least {2*SMALL} squares wide")
    return result


def trimmed(slab, reach):
    """A slab without the ends that lie behind the cliff already there, REACH: {column: row}. Its face takes
    over where the two meet."""
    north, south, ends = slab
    ahead = [n for n, (x, y) in enumerate(south) if y >= reach.get(x, 0)]
    if not ahead or ahead[-1] == ahead[0]:
        return None
    first, last = ahead[0], ahead[-1]
    ends = (ends[0] if first == 0 else "-") + (ends[1] if last == len(south)-1 else "-")
    return north[first:last+1], south[first:last+1], ends


def slab(north, south, west, east, left, right):
    """One slab between two pairs of columns, its west end at row LEFT and its east end at row RIGHT."""
    ends = "-" if west == 0 else "L", "-" if east == COLS//2 else "R"
    rim = {p: y for p, y in north.items() if west <= p < east}
    face = {p: y for p, y in south.items() if west <= p < east}
    tips = [(q, way, row) for q, way, row, end in ((west, 1, left, ends[0]), (east, -1, right, ends[1])) if end != "-"]
    for q, way, row in tips:  # room for the end piece and the step beside it
        rim[q+2*way], face[q+2*way] = min(rim.get(q+2*way, ROWS), row-2), max(face.get(q+2*way, 0), row+3)
    up, down = smooth(rim, west, east, False), smooth(face, west, east, True)
    for q in range(west, east+1):
        for at, _, row in tips:
            away = max(0, abs(q-at) - 1)  # the end piece itself keeps its row
            up[q], down[q] = max(up[q], row - away), min(down[q], row + 1 + away)
    return [(2*q, y) for q, y in up.items()], [(2*q, y) for q, y in down.items()], "".join(ends)


def track(squares, face, ends):
    """A line of steps along a drawn stroke: (first pair, [(step, row)]). ENDS: whether it ends in rock."""
    rows = {}
    for x, y in squares:
        rows.setdefault(x//2, []).append(y)
    first, last = min(rows), max(rows) + 1
    if last - first < (2 * sum(ends) or 1):
        raise ValueError("Too short for a cliff. Draw it longer")
    middle = {p: sorted(ys)[len(ys)//2] for p, ys in rows.items()}
    line, row = [], middle[first]
    for q in range(first, last+1):
        goal = middle.get(q, middle.get(q-1, row))
        row += (goal > row) - (goal < row)
        line.append(row)
    away = 1 if face else -1  # the ends of a face stand higher than what is between them, a rim's lower
    if ends[0]:
        line[1] = line[2] - away
        line[0] = line[1]  # an end piece keeps its row
    if ends[1]:
        line[-2] = line[-3] - away
        line[-1] = line[-2]
    corners = [(2*q, y) for q, y in zip(range(first, last+1), line)]
    letters = ("L", "R", "FUD") if face else ("l", "r", "fud")
    return first, steps(corners, letters[0] if ends[0] else "", letters[1] if ends[1] else "", letters[2])


# ---- onto the map ----
def standing(stock, layout, use):
    """The map as a Terrain, so that new cliffs meet the old ones."""
    kit = arearecast.kit(KIT)
    land = Terrain(KIT)
    grid = stock.build(layout)[0]["GMAP", layout["area"]]
    high, low = {key(r) for r in use.land}, {key(r) for r in use.low}
    rock = {t for group in ("face", "foot") for rows in kit[group].values() for pair in rows for t in pair}
    corners = {t for t in kit["corner"].values() if t}
    rocks = {key(rock_tile(layout, t) if stock.game == "sl" else rock_tile(layout, t)[0]): t for t in rock | corners}
    held = {n: picture for n, area, picture in layout.get("walls", []) if area == kit["area"]}
    if own(layout):
        held = {**{n: n for n in range(1, 13)}, **held}
    for i, ref in enumerate(shown(stock, layout)):
        x, y = i % COLS, i // COLS
        name = key(ref)
        if name in rocks:
            land.rock[y][x] = rocks[name]
            land.kind[y][x] = LAND if rocks[name] in corners else FACE
        elif name in high and name not in low or name not in low and grid[i] < BLOCKED:
            land.kind[y][x] = LAND
        if stock.game == "sl":
            land.wall[y][x] = held.get(grid[i] & WALL, 0)
    for x, y, picture, *owner in layout.get("rims", []):
        if not owner:
            land.wall[y][x] = picture
    # A crag's top is the same ground, shut. It shows where rock with rubble at its foot stands before it.
    shut = {(i % COLS, i // COLS) for i, value in enumerate(grid) if value >= BLOCKED}
    shut = {(x, y) for x, y in shut if land.kind[y][x] == LAND}
    for x, y in areapiece.spread([(x, y-1) for (x, y), *_ in rubble(land)], shut):
        land.kind[y][x] = TOP
    for x, y in shut:  # beside a corner of rock, or under a rim
        land.shut[y][x] = bool(land.kind[y][x] == LAND and (land.rock[y][x ^ 1] or y and land.wall[y-1][x]))
    return land


def rubble(land):
    """The columns of rock with rubble at their foot, as a crag's are. Each is a list of squares from the top down."""
    faces = {t for rows in land.kit["face"].values() for pair in rows for t in pair}
    feet = {t for pair in land.kit["foot"].values() for t in pair[-1]} - faces
    found = []
    for x in range(COLS):
        for y in range(ROWS):
            if land.rock[y][x] in feet:
                top = y
                while top and land.rock[top-1][x]:
                    top -= 1
                found.append([(x, row) for row in range(top, y+1)])
    return found


def meets(land, x, row, wall):
    """Whether a line's end at a column runs off the map or into another cliff."""
    if not 0 <= x < COLS:
        return True
    return any(land.wall[y][x] if wall else land.kind[y][x] == FACE
               for y in range(max(0, row-3), min(ROWS, row+4)))


def restore(land, before, x, y):
    for name in ("kind", "rock", "wall", "shut"):
        getattr(land, name)[y][x] = getattr(before, name)[y][x]


def touched(land, squares):
    """Every square of the islands an outline meets, cliffs and rims too, if cliffs close them all round."""
    seen, todo = set(), [(x, y) for x, y in squares if land.kind[y][x] == LAND]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        open_ground = land.kind[y][x] == LAND
        for u, v in [(u, v) for v in range(max(0, y-1), min(ROWS, y+2)) for u in range(max(0, x-1), min(COLS, x+2))]:
            if land.kind[v][u] != LOW or land.wall[v][u]:
                todo.append((u, v))
            elif open_ground and (u == x or v == y):
                return set()
    return seen


def clear(land, island):
    """Take an island away, to lay it again. Gives the squares of the rocks that stand on it."""
    rocks = {(x, y) for x, y in island if land.kind[y][x] == TOP or land.wall[y][x] and land.kind[y][x] == LAND}
    rocks.update(at for column in rubble(land) if column[-1] in island for at in column)
    for x, y in island:
        land.put(x, y, LOW)
        land.shut[y][x] = False
    return rocks


def join(land, before):
    """Where new ground reaches old ground at the same height, take the new cliff between them away."""
    def ground(x, y):
        return 0 <= y < ROWS and before.kind[y][x] == LAND

    for x in range(COLS):
        y = 0
        while y < ROWS:
            start = y
            while y < ROWS and land.rock[y][x]:
                y += 1
            if y == start:
                y += 1
                continue
            old = [row for row in range(start, y) if ground(x, row) and not before.rock[row][x]]
            if old and (ground(x, start) or ground(x, start-1)):
                # The old ground goes on past the new face, to a shore or cliff of its own. The squares at its two
                # ends may be shut for its corner and its rim.
                old = [*range(start, y), *(row for row in (start-1, y) if ground(x, row) and land.shut[row][x])]
            else:  # Old ground in front of the new face, with its rim.
                old += [row-1 for row in old if row > start and before.wall[row-1][x]]
            for row in old:
                restore(land, before, x, row)


def lay(land, shape, squares):
    """Lay a drawn shape on a Terrain."""
    if shape in ("ground", "crag"):
        before = copy.deepcopy(land)
        if shape == "ground" and (island := touched(land, squares)):
            squares = {(x, y) for x, y in island if land.kind[y][x] != FACE} | set(squares)
            standing_on = clear(land, island)
        else:
            standing_on = None
        for north, south, ends in slabs(squares):
            land.slab(north, south, crag=shape == "crag", ends=ends)
        if standing_on is not None:
            for x, y in standing_on:
                if land.kind[y][x] == LAND and not land.shut[y][x]:
                    restore(land, before, x, y)
        elif shape == "ground":
            join(land, before)
        return
    face = shape == "front"
    west, east = min(squares), max(squares)
    ends = [not meets(land, west[0]//2*2 - 1, west[1], not face), not meets(land, east[0]//2*2 + 2, east[1], not face)]
    first, line = track(squares, face, ends)
    if face:
        under = [land.kind[row+6][2*p] == LAND for p, (_, row) in enumerate(line, first) if row+6 < ROWS]
        land.lay_face(first, line, crag=2*sum(under) > len(under))
    else:
        land.lay_rim(first, line, crag=True)


def draw(stock, layout, shape, squares, use=None):
    """A copy of LAYOUT with a cliff on it. SQUARES: those inside the outline, or along the line. USE: Grounds.
    Raises ValueError where it doesn't fit."""
    squares = [(x, y) for x, y in squares if 0 <= x < COLS and 0 <= y < ROWS]
    if not squares:
        raise ValueError("Draw the cliff on the map")
    kit, use = arearecast.kit(KIT), use or grounds(stock, layout)
    layout = copy.deepcopy(layout)
    old = standing(stock, layout, use)
    new = copy.deepcopy(old)
    lay(new, shape, squares)

    squares = [(x, y) for y in range(ROWS) for x in range(COLS)]
    for x, y in squares[COLS:]:  # what an old rim leant over
        if old.wall[y-1][x] and not new.wall[y-1][x] and new.kind[y][x] == LAND and not new.rock[y][x ^ 1]:
            new.shut[y][x] = False
    changed = [(x, y) for x, y in squares if any(
        getattr(new, name)[y][x] != getattr(old, name)[y][x] for name in ("kind", "rock", "wall", "shut"))]
    if not changed:
        raise ValueError("This is high ground already. For a cliff here, choose Draw, Cliffs and pick the low ground on the map.")
    if not own(layout) or "fill" in layout:  # (a blank map has no silt: the kit's own would show at the cliff's foot)
        layout.setdefault("recast", {})[str(arearecast.key(stock.game, KIT))] = {
            "kit": KIT, "ramp": list(use.ramp), "land": use.land, "low": use.low}
    numbers = {}
    if stock.game == "sl":
        numbers = areapiece.wall_numbers(stock, layout, kit["area"], {new.wall[y][x] for x, y in changed} - {0})
    elif rims := [[x, y, new.wall[y][x]] for y in range(ROWS) for x in range(COLS) if new.wall[y][x]] + [
            r for r in layout.get("rims", []) if len(r) > 3]:
        layout["rims"] = rims
    else:
        layout.pop("rims", None)
    tiles = {(r[0], r[1]): r for r in layout.get("tiles", [])}
    edits = {(r[0], r[1]): r for r in layout.get("grid", [])}
    ends = {picture for step in "lr" for pair in kit["rim"][step] for picture in pair}
    # Nobody walks on silt. Round a plateau on a plain they do, and there the low ground stays open.
    grid, low = stock.build(layout)[0]["GMAP", layout["area"]], {key(ref) for ref in use.low}
    lows = [grid[i] < BLOCKED for i, ref in enumerate(shown(stock, layout)) if key(ref) in low and not grid[i] & WALL]
    plain = 2 * sum(lows) > len(lows)
    for x, y in changed:
        kind, wall = new.kind[y][x], new.wall[y][x]
        if new.rock[y][x]:
            tiles[x, y] = [x, y, *rock_tile(layout, new.rock[y][x])]
        elif kind != old.kind[y][x] or old.rock[y][x]:
            ref = (use.low if kind == LOW else use.land)[x % 2 + y % 2 * 2]
            tiles[x, y] = [x, y, *(ref if isinstance(ref, list) else [ref])]
        walk = kind == LAND and not new.shut[y][x] and wall not in ends or plain and kind == LOW and not wall
        edits[x, y] = [x, y, (0 if walk else BLOCKED) | numbers.get(wall, 0)]
    layout["tiles"], layout["grid"] = list(tiles.values()), list(edits.values())
    count = len(areapiece.designs(stock, layout))
    if count > areapiece.MOST:
        raise ValueError(f"This cliff needs {count - areapiece.MOST} more tile numbers than the map has left")
    return Drawn(layout, changed, areapiece.MOST - count)
