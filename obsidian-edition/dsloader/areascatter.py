"""Plants, stones and bones thrown down the way the games' own maps have them: in clumps by walls and cliffs, a large
one with small ones round it, and bare ground between.

    picks = loose(stock, 33)[:4]                         # what stands about on area 33, the commonest first
    thrown = scatter(stock, layout, squares, picks, 4)   # 4 pieces for each 100 open squares

A negative area is one of the other game's. Whether a piece blocks its square, faces both ways or lies flat is
counted from the games' own maps, and a shadow drawn as an object of its own comes with its plant. No piece shuts a way through, stands before a wall or on a person's spot.
"""
import copy
import math
import random
import struct
from collections import ChainMap, Counter
from typing import NamedTuple

from . import areaart, areapiece, arealook, areas, islesart, regionmap as art
from .areacheck import open_square
from .areas import COLS, OBJECT, ROWS, SQ, square

BLOCKED = 64
# Scenery of the Isles that stands loose. The builder blocks the squares under it.
ISLES = ("conifer", "olive", "driftweed", "boulder-pile", "grove-stone", "bone-heap", "low-thicket-1", "low-thicket-2",
         "low-thicket-3", "fallen-column", "fallen-shaft", "fallen-drum", "salt-stack", "jars", "crate")
THICK = (("Few", 2), ("Some", 4), ("Many", 8))  # Pieces for each 100 open squares. The games' maps have 1 to 6.
SIZES = 1, 1, 2, 3, 3, 4, 5, 7  # pieces in a clump
APART = 5  # squares from one clump's middle to the next
TRIES = 40
FOOT = 3  # pixels from the bottom of a picture to where it stands


class Habit(NamedTuple):
    """How the games' own maps set an object down."""
    blocks: bool
    mirrored: bool
    flags: int


class Pick(NamedTuple):
    name: str
    ref: object  # as a layout names it
    area: int  # the area whose colours it has, 0 for the Isles'
    frame: art.Frame
    left: int  # from the picture's corner to the spot it stands on
    top: int
    habit: Habit
    half: tuple = ()  # what the game always sets with it, its shadow as a rule: (as a layout names it, right, down)

    def spot(self, x, y):
        """Where the object goes for its picture's foot to stand at a point. Many hang from their top corner."""
        return x - self.frame.w//2 + self.left, y - self.frame.h + FOOT + self.top

    @property
    def size(self):
        return self.frame.w * self.frame.h


class Thrown(NamedTuple):
    layout: dict
    count: int


def habits(stock):
    """{object: Habit} for the pieces the game's own maps set down in the open. Seen once a game."""
    if not hasattr(stock, "loose_habits"):
        loose = arealook.customs(stock).off_walls
        files = art.Files(chunks=[stock.objects])
        shut, turned, flags, seen = Counter(), Counter(), {}, Counter()
        stock.loose_on = {}
        for n in arealook.own_maps(stock):
            region = stock.region(n)
            for x, y, _, flag, obj in OBJECT.iter_unpack(region["ETAB", n]):
                obj = abs(obj)
                if obj not in loose:
                    continue
                dx, dy, frame = art.object_frame(files, obj)
                foot = x - dx + frame.w//2, y - dy + frame.h - FOOT
                seen[obj] += 1
                shut[obj] += any(region["GMAP", n][square(col, row)] >= BLOCKED for col, at in below(frame, *foot)
                                 for row in (at-1, at) if 0 <= col < COLS and 0 <= row < ROWS)
                turned[obj] += bool(flag & 0x80)
                flags.setdefault(obj, Counter())[flag & 0x7f] += 1
                stock.loose_on.setdefault(n, Counter())[obj] += 1
        stock.loose_habits = {obj: Habit(shut[obj]*2 >= seen[obj], turned[obj] > 0, flags[obj].most_common(1)[0][0])
                              for obj in seen}
    return stock.loose_habits


def cut(frame):
    """Whether a picture is part of a larger one: a side of it runs straight down through solid paint."""
    mask = frame.mask.convert("L")
    return frame.h >= 16 and any(mask.crop((x, 0, x+1, frame.h)).histogram()[255] * 2 >= frame.h
                                 for x in (0, frame.w-1))


def loose(stock, area):
    """The Picks an area has standing about, the commonest first. A shadow the game draws as an object of its own is no
    Pick: it comes with the plant or stone that throws it."""
    source, foreign = areapiece.donor(stock, area), area < 0
    known, files = habits(source), art.Files(chunks=[source.objects])
    pairs, there = arealook.customs(source).halves, Counter()
    for *_, obj in OBJECT.iter_unpack(source.region(abs(area))["ETAB", abs(area)]):
        there[abs(obj)] += 1
    found = []

    def named(obj):
        return {"game": source.game, "object": obj} if foreign else -obj if stock.game == "sl" else obj
    for obj, _ in source.loose_on.get(abs(area), Counter()).most_common():
        if areapiece.stays(source, obj, foreign):
            continue
        dx, dy, frame = art.object_frame(files, obj)
        if cut(frame):
            continue
        half = ()
        if obj in pairs:
            other = max(pairs[obj], key=lambda n: there[n])  # A plant of two grounds has a shadow for each.
            if art.object_frame(files, other)[2].h > frame.h:
                continue
            half = (named(other), *pairs[obj][other])
        habit = known[obj]
        found.append(Pick(str(obj), named(obj), area, frame, dx, dy, habit._replace(flags=0) if foreign else habit, half))
    return found


def isles(stock):
    """The Isles' own loose scenery, as Picks."""
    collection = islesart.catalogue(stock)
    files, found = art.Files(chunks=[collection.objects]), []
    for name in ISLES:
        dx, dy, frame = art.object_frame(files, collection.ids[name])
        found.append(Pick(name, collection.refs[collection.ids[name]], 0, frame, dx, dy, Habit(True, False, 0)))
    return found


def under(pick, x, y):
    """The squares a piece shuts, its foot at a point."""
    return below(pick.frame, x, y) if pick.area else set(islesart.footprint(*pick.spot(x, y), pick.left))


def below(frame, x, y):
    reach = max(0, frame.w//2 - 10)
    return {(col, y//SQ) for col in range((x-reach)//SQ, (x+reach)//SQ + 1)}


def keeps_ways(open_squares, shut):
    """Whether everyone near can still walk round what is SHUT."""
    xs, ys = [x for x, _ in shut], [y for _, y in shut]
    near = {(x, y) for x in range(min(xs)-3, max(xs)+4) for y in range(min(ys)-3, max(ys)+4)} & open_squares
    left = near - shut
    before = [group & left for group in groups(near)]
    after = groups(left)
    return all(any(group <= other for other in after) for group in before if group)


def groups(squares):
    left, found = set(squares), []
    while left:
        group = areapiece.spread([next(iter(left))], left)
        left -= group
        found.append(group)
    return found


class Ground:
    """The map as the pieces find it."""

    def __init__(self, stock, layout, squares):
        borrowed = areaart.Imports(stock)
        region, _ = stock.build(layout, borrowed=borrowed)
        grid = region["GMAP", layout["area"]]
        self.open = {(i % COLS, i // COLS) for i, v in enumerate(grid) if open_square(v)}
        marked = {(x, y) for x, y in self.open if grid[square(x, y)] >= BLOCKED}  # open, and more than plain ground
        objects = ChainMap(borrowed.chunks, stock.objects)
        files, things, people = art.Files(chunks=[objects]), [], set()
        for x, y, _, _, obj in OBJECT.iter_unpack(region["ETAB", layout["area"]]):
            if arealook.living(objects, obj):
                people.update((x//SQ + i, y//SQ + j) for i in (-1, 0, 1) for j in (-1, 0, 1))
            try:
                dx, dy, frame = art.object_frame(files, obj)
            except (KeyError, struct.error):
                continue
            things.append((x - dx + frame.w//2, y - dy + frame.h - FOOT))
        # What stands on open ground shuts only its own foot, and a picture may lean over it.
        self.walls = {(i % COLS, i // COLS) for i, v in enumerate(grid) if not open_square(v)} - {
            (x//SQ + i, y//SQ) for x, y in things for i in (-1, 0, 1)}
        self.standing = [(x, y, 24) for x, y in things]
        self.clear = self.kept(layout) | people | marked
        self.free = (set(squares) & self.open) - self.clear

    @staticmethod
    def kept(layout):
        """Squares to leave clear: people, arrivals, doorways and what a script watches."""
        spots = [tuple(at) for at in layout.get("arrivals", [])]
        spots += [(a["at"][0]//SQ, a["at"][1]//SQ) for a in layout.get("actors", []) if "at" in a]
        doors = areas.doors(layout)
        spots += [tuple(door[end]) for door in doors for end in ("enter", "leave") if door.get(end)]
        rects = [door["inside"] for door in doors if door.get("inside")]
        rects += [t["rect"] for t in layout.get("triggers", []) if "rect" in t and t["rect"][2]*t["rect"][3] <= 60]
        kept = {(x+i, y+j) for x, y in spots for i in range(-2, 3) for j in range(-2, 3)}
        return kept | {(x, y) for a, b, w, h in rects for x in range(a, a+w) for y in range(b, b+h)}

    def takes(self, pick, x, y):
        """Whether a piece's foot can stand at a point."""
        if (x//SQ, y//SQ) not in self.free:
            return False
        left, top = x - pick.frame.w//2, y - pick.frame.h + FOOT
        if left < 0 or top < 0 or left + pick.frame.w > COLS*SQ or top + pick.frame.h > ROWS*SQ:
            return False
        spot = pick.spot(x, y)  # (what the layout keeps, which can lie outside a picture that fits: #1530)
        if not (0 <= spot[0] < COLS*SQ and 0 <= spot[1] < ROWS*SQ):
            return False
        if any(abs(x-u) < (pick.frame.w + w) * .45 and abs(y-v) < 9 for u, v, w in self.standing):
            return False
        over = sum(max(0, min(left+pick.frame.w, (c+1)*SQ) - max(left, c*SQ)) *
                   max(0, min(top+pick.frame.h, (r+1)*SQ) - max(top, r*SQ))
                   for c in range(left//SQ, (left+pick.frame.w-1)//SQ + 1)
                   for r in range(top//SQ, (top+pick.frame.h-1)//SQ + 1) if (c, r) in self.walls)
        if over * 12 > pick.size:
            return False
        shut = under(pick, x, y)
        return not pick.habit.blocks or shut <= self.open - self.clear and keeps_ways(self.open, shut)

    def stand(self, pick, x, y):
        self.standing.append((x, y, pick.frame.w))
        if pick.habit.blocks:
            self.open -= under(pick, x, y)


def middles(ground, dice):
    """Where the clumps go, one after another: more often by a wall than out in the open."""
    free = sorted(ground.free)
    weights = [4 if any((x+i, y+j) in ground.walls for i in range(-2, 3) for j in range(-2, 3)) else 1 for x, y in free]
    taken = []
    for x, y in dice.choices(free, weights, k=len(free) * 2):
        if all(math.dist((x, y), at) >= APART for at in taken):
            taken.append((x, y))
            yield (x + dice.random()) * SQ, (y + dice.random()) * SQ


def scatter(stock, layout, squares, picks, thick, seed=None):
    """A copy of LAYOUT with THICK pieces for each 100 open squares of SQUARES. Raises ValueError if none fits."""
    if not picks:
        raise ValueError("Choose what to scatter first")
    ground, dice = Ground(stock, layout, squares), random.Random(seed)
    wanted = max(1, round(len(ground.free) * thick / 100))
    order = sorted(picks, key=lambda p: -p.size)
    placed = []
    for x, y in middles(ground, dice) if ground.free else ():
        size = min(dice.choice(SIZES), wanted - len(placed))
        for n in range(size):
            # The first of a clump is a large one as a rule, and the rest lie round its foot.
            pick = order[min(int(dice.random()**(2 if n == 0 else .7) * len(order)), len(order)-1)]
            for _ in range(TRIES):
                away, turn = n and dice.uniform(.9, 1.3 + math.sqrt(n)) * SQ, dice.uniform(0, 2*math.pi)
                at = round(x + away*math.cos(turn)), round(y + away*.7*math.sin(turn))
                if ground.takes(pick, *at):
                    ground.stand(pick, *at)
                    placed.append((pick, *at, pick.habit.mirrored and dice.random() < .5))
                    break
        if len(placed) >= wanted:
            break
    if not placed:
        raise ValueError("Nothing fits there. Draw round some open ground")
    return Thrown(put(stock, layout, placed), len(placed))


def put(stock, layout, placed):
    layout = copy.deepcopy(layout)
    grid = stock.build(layout)[0]["GMAP", layout["area"]]
    edits = {(r[0], r[1]): r for r in layout.get("grid", [])}
    for pick, x, y, turned in placed:
        rows, flags, at = layout.setdefault("objects", []), pick.habit.flags | (0x80 if turned else 0), pick.spot(x, y)
        rows.append([None, [*at, 0, flags, pick.ref]])
        if pick.half:
            ref, right, down = pick.half
            rows.append([None, [min(COLS*SQ - 1, max(0, at[0] + right)), min(ROWS*SQ - 1, max(0, at[1] + down)), 0, flags, ref]])
        for at in under(pick, x, y) if pick.habit.blocks else ():
            # The builder shuts the squares under the Isles' own, but for those the layout has a value for.
            if pick.area or at in edits:
                edits[at] = [*at, grid[square(*at)] & 31 | BLOCKED]
    if edits:
        layout["grid"] = list(edits.values())
    for area in {pick.area for pick, *_ in placed} - {0}:
        areapiece.recolour(stock, layout, area, {ref["object"] if isinstance(ref, dict) else abs(ref)
                                                 for p, *_ in placed if p.area == area
                                                 for ref in (p.ref, *p.half[:1])})
    return layout
