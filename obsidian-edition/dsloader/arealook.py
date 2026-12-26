"""Does a map look like the games' own? Measures of its layout, held against every map the games shipped.

Each warning names something those maps hardly ever do. From obsidian-edition/, the figures for a layout,
or for every one of a game's own maps:

    python -m dsloader.arealook GAMEFOLDER [LAYOUT.json ...] [--other THE OTHER GAME'S FOLDER]
"""
import argparse
import json
import math
import random
import struct
from collections import Counter
from pathlib import Path
from typing import NamedTuple

from . import areaart, areacheck, areas, dataitems, islesart, regionmap as art
from .areas import COLS, OBJECT, ROWS, SQ

SPECK = 30  # Pixels: a smaller picture is dust, not a piece of scenery.
ROOM = 11  # Squares across a stretch of layout looked for again elsewhere.
BLOCKED = 192
BLACK, DARK = 24, 32  # Of 255: a tile's lightest colour, and its mean colour, for the black past indoor walls.

# What the games' own maps stay within, bar one or two apiece: see the figures this module prints.
BORDER = 8  # squares
MIRROR = .6
REPEATS = .25
EVEN = {"sl": 1.15, "wotr": 1.45}
HIDING = .04
SHOWN = 5  # pieces over walls told one by one
ROW, SLACK, STRIDE = 4, 4, 7*SQ  # figures in an even row, and pixels: off their places, and from one to the next
NEAR, SLIP = 12, 3  # pixels: how far a piece's other half stands at most, and off its usual place


class Look(NamedTuple):
    borders: dict  # {side: squares deep with nothing in them}
    mirror: tuple  # (how far the open ground matches its own mirror image, 1 = wholly, 0 = by chance, and which way)
    repeats: tuple  # (share of the open ground in stretches found three times or more, one such square)
    even: float  # how far apart pieces stand, over what the same number thrown at random would. None: too few
    covering: list  # squares of loose pieces whose pictures hide a wall
    loose: int  # loose pieces there are


class Customs(NamedTuple):
    """How the game's own maps set their scenery down."""
    off_walls: set  # objects they keep off walls: plants, stones, bones. A torch or a shelf is not one
    halves: dict  # {an object they never set down alone: {each one it can stand with: (how far right, down)}}
    unturned: set  # objects they use often and never mirror


class Map(NamedTuple):
    grid: bytes
    ground: bytes
    things: list  # (x, y, left, top, frame, mirrored, object) for each scenery picture
    black: set
    dark: set
    people: tuple = ()  # (x, y) for each person and creature


def living(objects, n):
    """Whether an object is a person or a creature."""
    record = objects.get(("RDFF", abs(n)))
    return bool(record) and dataitems.HEADER.unpack_from(record)[2] in (2, 5)


def read(files, area, ground, objects):
    region = files.region()
    colours = art.colours(files.get("PAL ", area))
    black, dark = {0}, {0}
    for (kind, t), chunk in region.items():
        if kind == "TILE":
            used = art.first_frame(chunk).pix.getcolors()
            if used and max(max(colours[3*i:3*i+3]) for _, i in used) <= BLACK:
                black.add(t)
            if used and sum(n * sum(colours[3*i:3*i+3]) for n, i in used) <= DARK * 3 * sum(n for n, _ in used):
                dark.add(t)
    things, people = [], []
    for x, y, height, flags, obj in OBJECT.iter_unpack(region["ETAB", area]):
        if living(objects, obj):
            people.append((x, y))
            continue
        try:
            dx, dy, frame = art.object_frame(files, obj)
        except (KeyError, struct.error):
            continue
        if frame.mask.convert("L").histogram()[255] >= SPECK and 0 <= x < COLS*SQ and 0 <= y < ROWS*SQ:
            things.append((x, y, x - dx, y - dy - height, frame, bool(flags & 0x80), abs(obj)))
    return Map(region["GMAP", area], region[ground, area], things, black, dark, tuple(people))


def stock_map(stock, area):
    return read(art.Files(chunks=[stock.region(area), stock.objects, stock.scripts]), area, stock.ground, stock.objects)


def layout_map(stock, layout):
    imports = areaart.Imports(stock)
    region, extra = stock.build(layout, borrowed=imports)
    place = read(art.Files(chunks=[region, extra, imports.chunks, stock.objects]), layout["area"], stock.ground,
                 {**stock.objects, **imports.chunks})
    # A piece in this map's own colours is the game's piece still.
    own = {n: abs(ref) for n, ref in imports.refs.items() if isinstance(ref, int)}
    return place._replace(things=[(*thing, own.get(obj, obj)) for *thing, obj in place.things])


def open_ground(place):
    """The squares to walk on, but for pockets of fewer than 25."""
    left = {(x, y) for x in range(COLS) for y in range(ROWS) if areacheck.walkable(place.grid, x, y)
            and place.ground[y*COLS + x] not in place.black}
    kept = set()
    while left:
        group, todo = set(), [left.pop()]
        while todo:
            x, y = todo.pop()
            group.add((x, y))
            for pos in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if pos in left:
                    left.discard(pos)
                    todo.append(pos)
        if len(group) >= 25:
            kept |= group
    return kept


def empty_borders(place, ground):
    """How deep each side is with nothing but plain ground nobody can walk on. Black is no ground."""
    common = {t for t, n in Counter(place.ground).items() if n >= COLS*ROWS // 100}
    busy = set(ground)
    for x, y, left, top, frame, *_ in place.things:
        busy.update((c, r) for c in range(left//SQ, (left+frame.w-1)//SQ + 1)
                    for r in range(top//SQ, (top+frame.h-1)//SQ + 1))
    for i, t in enumerate(place.ground):
        if t not in common or t in place.dark or place.grid[i] & 31:
            busy.add((i % COLS, i // COLS))
    rows = Counter(y for x, y in busy if 0 <= x < COLS)
    cols = Counter(x for x, y in busy if 0 <= y < ROWS)

    def deep(counts, order, across):
        for n, i in enumerate(order):
            if counts[i] > across * .03:
                return n
        return len(order)
    return {"north": deep(rows, range(ROWS), COLS), "south": deep(rows, range(ROWS-1, -1, -1), COLS),
            "west": deep(cols, range(COLS), ROWS), "east": deep(cols, range(COLS-1, -1, -1), ROWS)}


def mirrored(ground):
    """The best match of the open ground with its own mirror image, axis a few squares either way."""
    if not ground:
        return 0, ""
    xs, ys = [x for x, _ in ground], [y for _, y in ground]
    across, down = min(xs) + max(xs), min(ys) + max(ys)
    # The open ground's box and two squares round it, as far as the map goes.
    frame = (min(COLS, max(xs)+3) - max(0, min(xs)-2)) * (min(ROWS, max(ys)+3) - max(0, min(ys)-2))
    share = len(ground) / frame
    best = 0, ""
    if share == 1:
        return best
    for shift in range(-6, 7):
        for name, image in (("left and right", {(across+shift-x, y) for x, y in ground}),
                            ("top and bottom", {(x, down+shift-y) for x, y in ground})):
            # Ground that fills its box matches by chance alone, so count from there (a correlation).
            best = max(best, ((len(ground & image)/frame - share*share) / (share - share*share), name))
    return best


def repeated(place, ground):
    """The open ground that lies in stretches of the same shape, three or more apart from each other."""
    rows = [sum(1 << x for x in range(COLS) if (x, y) in ground) for y in range(ROWS)]
    window = (1 << ROOM) - 1
    found = {}
    for y in range(ROWS - ROOM + 1):
        for x in range(COLS - ROOM + 1):
            shape = tuple(row >> x & window for row in rows[y:y+ROOM])
            count = sum(bin(row).count("1") for row in shape)
            # Skip bare floor and plain straight walls: the outline must turn several times.
            if not ROOM*ROOM // 5 <= count <= ROOM*ROOM * 4 // 5 or len(set(shape)) < 4:
                continue
            found.setdefault(shape, []).append((x, y))
    inside, at = set(), ()
    for spots in found.values():
        apart = []
        for x, y in spots:
            if all(abs(x-u) >= ROOM or abs(y-v) >= ROOM for u, v in apart):
                apart.append((x, y))
        if len(apart) >= 3:
            at = at or apart[1]
            for x, y in apart:
                inside.update((x+i, y+j) for i in range(ROOM) for j in range(ROOM))
    return len(inside & ground) / max(1, len(ground)), at


def nearest(points):
    """The mean distance from each point to the one next to it."""
    cells = {}
    for p in points:
        cells.setdefault((int(p[0]) // 8, int(p[1]) // 8), []).append(p)
    total = 0
    for x, y in points:
        best, ring = math.inf, 0
        while best > ring*8 - 8 and ring < 18:
            ring += 1
            best = min((math.dist((x, y), q) for i in range(-ring, ring+1) for j in range(-ring, ring+1)
                        for q in cells.get((int(x)//8 + i, int(y)//8 + j), ()) if q != (x, y)), default=math.inf)
        total += min(best, 160)
    return total / len(points)


def evenness(place, ground):
    points = {(x/SQ, y/SQ) for x, y, *_ in place.things
              if any((x//SQ + i, y//SQ + j) in ground for i in (-1, 0, 1) for j in (-1, 0, 1))}
    if len(points) < 12:
        return None
    dice, floor = random.Random(1), sorted(ground)
    thrown = []
    for _ in range(8):
        thrown.append(nearest([(x + dice.random(), y + dice.random()) for x, y in dice.choices(floor, k=len(points))]))
    return nearest(sorted(points)) / (sum(thrown) / len(thrown))


def covering(place, ground):
    """[(object, square, whether a tenth of its picture is over a wall)] of the pieces on open ground."""
    found = []
    for x, y, left, top, frame, flipped, obj in place.things:
        if (x//SQ, y//SQ) not in ground:
            continue
        mask = frame.mask.convert("L")
        over = total = 0
        for col in range(left//SQ, (left+frame.w-1)//SQ + 1):
            for row in range(top//SQ, (top+frame.h-1)//SQ + 1):
                a, c = col*SQ - left, (col+1)*SQ - left
                if flipped:
                    a, c = frame.w - c, frame.w - a
                part = mask.crop((a, row*SQ - top, c, (row+1)*SQ - top)).histogram()[255]
                total += part
                if 0 <= col < COLS and 0 <= row < ROWS and place.grid[row*COLS + col] >= BLOCKED:
                    over += part
        found.append((obj, (x//SQ, y//SQ), over * 10 > total))
    return found


def kept_off(places):
    seen, over = Counter(), Counter()
    for place in places:
        for obj, _, covers in covering(place, open_ground(place)):
            seen[obj] += 1
            over[obj] += covers
    return {obj for obj, n in seen.items() if n >= 4 and over[obj] * 10 < n}


def neighbours(things):
    """[(thing, [(another object, how far right of it, how far down)] for those within NEAR)]."""
    cells = {}
    for thing in things:
        cells.setdefault((thing[0] // SQ, thing[1] // SQ), []).append(thing)
    found = []
    for thing in things:
        x, y, *_, obj = thing
        around = (other for i in (-1, 0, 1) for j in (-1, 0, 1) for other in cells.get((x//SQ + i, y//SQ + j), ()))
        found.append((thing, [(other[-1], other[0] - x, other[1] - y) for other in around
                              if other[-1] != obj and abs(other[0] - x) <= NEAR and abs(other[1] - y) <= NEAR]))
    return found


def met(others, halves):
    """Whether one of a piece's other halves stands in its place."""
    return any(obj in halves and math.dist((x, y), halves[obj]) <= SLIP * 1.5 for obj, x, y in others)


def halves(places):
    """The pieces the game draws in two pictures: a cactus and its shadow, a pillar and its foot. See Customs."""
    seen, spots, beside = Counter(), {}, []
    for place in places:
        for thing, others in neighbours(place.things):
            seen[thing[-1]] += 1
            spots.setdefault(thing[-1], Counter()).update(set(others))
            beside.append((thing[-1], others))
    found = {}
    for obj, counts in spots.items():
        for other in sorted({other for other, _, _ in counts}) if seen[obj] >= 4 else ():
            at = {(x, y): n for (o, x, y), n in counts.items() if o == other}
            count, (x, y) = max((sum(n for (u, v), n in at.items() if abs(u-x) <= SLIP and abs(v-y) <= SLIP), (x, y))
                                for x, y in at)
            # A cactus of two grounds has a shadow for each, so one shadow can go with less than half of them.
            if count * 5 >= seen[obj] * 2:
                found.setdefault(obj, {})[other] = x, y
                found.setdefault(other, {})[obj] = -x, -y
    whole = Counter(obj for obj, others in beside if obj in found and met(others, found[obj]))
    return {obj: others for obj, others in found.items() if seen[obj] >= 4 and whole[obj] * 10 >= seen[obj] * 9}


def unturned(places):
    seen = Counter((thing[-1], thing[5]) for place in places for thing in place.things)
    return {obj for obj, turned in seen if not turned and seen[obj, False] >= 8 and not seen[obj, True]}


def customs(stock):
    """Learnt from the game's own maps, once a game."""
    if not hasattr(stock, "customs"):
        places = [stock_map(stock, n) for n in own_maps(stock)]
        stock.customs = Customs(kept_off(places), halves(places), unturned(places))
    return stock.customs


def own_maps(stock):
    return [n for n in sorted(areas.SLOTS[stock.game] - areas.FREE[stock.game]) if stock.filename(n) in stock.files]


def look(place, off_walls):
    ground = open_ground(place)
    pieces = [(at, covers) for obj, at, covers in covering(place, ground) if obj in off_walls]
    hidden, loose = [at for at, covers in pieces if covers], len(pieces)
    return Look(empty_borders(place, ground), mirrored(ground), repeated(place, ground), evenness(place, ground),
                hidden, loose)


def even_rows(points):
    """[the points of each block with ROW or more in a line, all the same step apart. Rows side by side are one block]."""
    points = sorted(set(points))
    groups = []

    def at(x, y):
        return next((p for p in points if abs(p[0]-x) <= SLACK and abs(p[1]-y) <= SLACK), None)
    for i, a in enumerate(points):
        for b in points[i+1:]:
            dx, dy = b[0] - a[0], b[1] - a[1]
            if not 2*SLACK < max(dx, abs(dy)) <= STRIDE:
                continue
            row = [a, b]
            while (after := at(row[-1][0] + dx, row[-1][1] + dy)) and after not in row:
                row.append(after)
            if len(row) >= ROW:
                joined = [g for g in groups if any(math.dist(p, q) <= STRIDE for p in g for q in row)]
                groups = [g for g in groups if g not in joined] + [set(row).union(*joined)]
    return [sorted(group) for group in groups]


def called(layout):
    """Where the groups wait that a script calls onto the map: nobody sees them stand there."""
    from .areaset import walk
    names = {node["ambush"] for node in walk({k: layout.get(k) for k in ("actors", "triggers", "encounters", "hooks")})
             if isinstance(node.get("ambush"), str)}
    return {tuple(a["at"][:2]) for a in layout.get("actors", []) if a.get("group") in names}


def unlike(place, ways):
    """[(object, square, its missing other half, None if it is mirrored)] of pieces the game sets down otherwise."""
    found = []
    for (x, y, _, _, _, flipped, obj), others in neighbours(place.things):
        if obj in ways.halves and not met(others, ways.halves[obj]):
            found.append((obj, (x//SQ, y//SQ), ways.halves[obj]))
        elif flipped and obj in ways.unturned:
            found.append((obj, (x//SQ, y//SQ), None))
    return found


def told(squares, one, more, shown=SHOWN):
    """The first few of a kind one by one, and the rest as a number."""
    for x, y in squares[:shown]:
        yield f"The piece at {x}, {y} {one}", (x, y)
    if len(squares) > shown:
        yield f"{len(squares) - shown} more pieces {more}", squares[shown]


def warnings(stock, layout):
    """(words, square or None) for each way a map is unlike the ones the game shipped."""
    place, ways = layout_map(stock, layout), customs(stock)
    found = look(place, ways.off_walls)
    wide = {side: n for side, n in found.borders.items() if n > BORDER}
    if wide:
        sides = ", ".join(f"{n} squares on the {side}" for side, n in wide.items())
        yield f"Empty border: {sides}. The game's own maps run to the edge", None
    share, way = found.mirror
    if share > MIRROR:
        yield f"The open ground is nearly the same {way}, a match of {share:.0%}. The game's own maps nearly all stay under 60%", None
    share, at = found.repeats
    if share > REPEATS:
        yield f"{share:.0%} of the open ground repeats the same shapes three times or more. Vary the rooms", at
    if found.even is not None and found.even > EVEN[stock.game]:
        yield ("Scenery is spread evenly. Stand it in clumps by walls and cliffs, and leave ground clear between "
               f"(spacing {found.even:.2f}, where 1 is chance)"), None
    if len(found.covering) > HIDING * found.loose:
        yield from told(found.covering, "hides a wall. Plants, stones and bones stand clear of walls", "hide a wall")
    odd = unlike(place, ways)
    alone = {}
    for obj, at, wanted in odd:
        if wanted:
            alone.setdefault(obj, []).append(at)
    for obj, squares in alone.items():
        others = [f"object {other} with it, {abs(right)} pixels to its {'right' if right > 0 else 'left'}, "
                  f"{abs(down)} {'below' if down > 0 else 'above'}" for other, (right, down) in ways.halves[obj].items()]
        yield from told(squares, f"(object {obj}) is half of a pair, often a thing and its shadow. The game always sets "
                                 + ("one of these: " if len(others) > 1 else "") + "; or ".join(others),
                        f"like it (object {obj}) stand alone", 1)
    yield from told([at for _, at, wanted in odd if not wanted],
                    "is mirrored. The game never mirrors that one, so its light and shadow fall on the wrong side",
                    "are mirrored that the game never mirrors")
    beds = [tuple(row[:2]) for _, row in layout.get("objects", []) if row and (
        islesart.scenery(row[4]) in ("bed", "pallet") or type(row[4]) is int and stock.names.get(abs(row[4])) == "Bed")]
    for points, what in ((set(place.people) - called(layout), "people or creatures"), (beds, "beds")):
        for group in even_rows(points):
            x, y = group[0]
            yield (f"{len(group)} {what} stand in even rows. Move some a step or two. The game's own maps hardly ever "
                   "line up four"), (x//SQ, y//SQ)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("game")
    parser.add_argument("layouts", nargs="*")
    parser.add_argument("--other")
    args = parser.parse_args(argv)
    game = "sl" if any(p.name.upper() == "SEGOBJEX.GFF" for p in Path(args.game).iterdir()) else "wotr"
    stock = areas.Stock(args.game, game, args.other)
    if args.layouts:
        places = [(Path(f).stem, layout_map(stock, json.loads(Path(f).read_text(encoding="utf-8")))) for f in args.layouts]
    else:
        places = [(n, stock_map(stock, n)) for n in own_maps(stock)]
    print(f"{'map':>18}  borders N S W E  mirror  repeats  even  over walls")
    for name, place in places:
        found = look(place, customs(stock).off_walls)
        even = "" if found.even is None else f"{found.even:.2f}"
        print(f"{name:>18}  {' '.join(f'{n:3}' for n in found.borders.values())}  {found.mirror[0]:6.2f}  "
              f"{found.repeats[0]:7.2f}  {even:>4}  {len(found.covering)} of {found.loose}")


if __name__ == "__main__":
    main()
