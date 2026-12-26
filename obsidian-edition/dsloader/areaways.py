"""Can the party miss a story spot? Finds the ways round a layout's walk-in scenes.

A trigger that spans a street, a stair or a doorway is there to be walked into. Shut its squares and
see whether the party still gets from one side of it to the other. Each creature that speaks first is
tried the same way, with the squares it sees the party on. A trigger in the open is a find, not a gate,
and is left alone, as is one marked "missable". So is a creature whose words nothing else waits for: the
party can still go and talk to it.
"""
import math
from collections import deque
from typing import NamedTuple

from . import areahooks, areas, areastory
from .areas import COLS, ROWS

NEAR = 2  # squares round a spot in which its two sides must be apart for it to span the way
SIDE = 4  # squares: less ground than this beside a spot is a corner, not somewhere to go
END = 4  # squares from a spot: a way round that stays this near just steps past its end
STRIP = 4  # squares: a trigger this long and thin is drawn across a way
SCENES = {"message", "say", "talk", "ambush", "fight", "xp", "give", "money", *areastory.REVEALS}
STEPS = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


class Way(NamedTuple):
    square: tuple  # the spot's own
    by: tuple  # a square on the way round it
    steps: int
    beside: bool  # the way runs just past the spot's end
    trigger: int = None
    actor: int = None


class Spot(NamedTuple):
    cells: frozenset
    square: tuple
    node: dict
    strip: bool
    trigger: int = None
    actor: int = None


def _nodes(node):
    return [node, *areastory.branches(node)]


def _acts(node):
    return [action for branch in _nodes(node) for action in branch.get("actions", []) if isinstance(action, dict)]


def _flags(node, key):
    return {action[key] for action in _acts(node) if isinstance(action.get(key), str)}


def _blocked_by(node):
    """The flags that stop a scene that has been seen."""
    return {test for negate, test in areastory.conditions(node) if negate and isinstance(test, str)}


def neighbours(cell, ground):
    x, y = cell
    return [(x+i, y+j) for i, j in STEPS if (x+i, y+j) in ground]


def spread(ground, starts):
    """{each square that can be walked to: the one before it}."""
    before = {s: None for s in starts if s in ground}
    todo = deque(before)
    while todo:
        at = todo.popleft()
        for pos in neighbours(at, ground):
            if pos not in before:
                before[pos] = at
                todo.append(pos)
    return before


def parts(cells):
    left, found = set(cells), []
    while left:
        group = set(spread(left, [min(left)]))
        found.append(group)
        left -= group
    return found


def spots(layout, ground):
    """The scenes the party walks into, those that share a flag that stops them as one."""
    rows = []
    for i, trigger in enumerate(layout.get("triggers", [])):
        if trigger.get("missable") or not any(SCENES & action.keys() for action in _acts(trigger)):
            continue
        x, y, w, h = trigger["rect"]
        cells = frozenset((x+i, y+j) for i in range(w) for j in range(h)) & ground
        rows.append(Spot(cells, (x, y), trigger, max(w, h) >= STRIP and max(w, h) >= 3*min(w, h), i))
    for i, actor in enumerate(layout.get("actors", [])):
        node = actor.get("sight")
        if not node or node.get("missable") or not needed(layout, node):
            continue
        x, y = actor["at"][0]//16, actor["at"][1]//16
        far = node.get("range", 5)
        cells = frozenset((a, b) for a in range(x-far, x+far+1) for b in range(y-far, y+far+1)) & ground
        rows.append(Spot(cells, (x, y), node, False, None, i))
    return rows


def openers(layout):
    """[(the squares a script runs from, the squares it opens)]. None: it can run from the start."""
    found = []

    def add(node, where):
        opened = {tuple(action["unblock"]) for action in _acts(node) if "unblock" in action}
        if opened:
            found.append((where, opened))
    for trigger in layout.get("triggers", []):
        x, y, w, h = trigger["rect"]
        add(trigger, {(x+i, y+j) for i in range(w) for j in range(h)})
    for actor in layout.get("actors", []):
        x, y = actor["at"][0]//16, actor["at"][1]//16
        where = {(x+i, y+j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        for mode in ("use", "switch", "door", *areastory.EVENTS):
            if mode in actor:
                add(actor[mode], where)
        for line in actor.get("talk", []):
            for node in (line, *line.get("answers", [])):
                add(node, where)
    for node, _ in areahooks.nodes(layout):
        add(node, None)
    return found


def reach(ground, start, gates):
    """What the party can walk to, opening the gates it comes to."""
    ground, gates = set(ground), list(gates)
    while True:
        seen = spread(ground, [start])
        turned = [gate for gate in gates if gate[0] is None or gate[0] & seen.keys()]
        if not turned:
            return seen, ground
        for gate in turned:
            ground |= gate[1]
            gates.remove(gate)


def plan(layout, grid):
    """(the open squares, where the party arrives, what scripts open)."""
    from .areacheck import open_square
    ground = {(x, y) for x in range(COLS) for y in range(ROWS) if open_square(grid[areas.square(x, y)])}
    starts = [tuple(at) for at in layout.get("arrivals", [])]
    if layout.get("door", {}).get("enter"):
        starts.append(tuple(layout["door"]["enter"]))
    return ground, starts, openers(layout)


def shut_in(layout, grid):
    """Squares that scripts open, when the party needs them open first to reach any of those scripts."""
    ground, starts, gates = plan(layout, grid)
    if not starts:
        return []
    got = set().union(*(reach(ground, start, gates)[0] for start in starts))
    opened = set().union(*(squares for where, squares in gates if where is None or where & got))
    return sorted(set().union(*(squares for _, squares in gates)) - opened)


def needed(layout, node):
    """The flags only NODE sets that some other script waits for."""
    mine, others, asked = _flags(node, "set"), set(), set()

    def look(value):
        if value is node:
            return
        if isinstance(value, dict):
            if isinstance(value.get("set"), str):
                others.add(value["set"])
            tests = value.get("if") or []
            asked.update(test for test in (tests if isinstance(tests, list) else [tests]) if isinstance(test, str))
            value = list(value.values())
        if isinstance(value, list):
            for part in value:
                look(part)
    look([layout.get(key, []) for key in ("actors", "triggers", "encounter", "questions", "hooks", "shifts")])
    return sorted(mine & asked - others)


def warnings(layout, grid):
    """[(text, square, trigger, actor)] for Check area."""
    rows = []
    for way in ways_round(layout, grid):
        node = layout["triggers"][way.trigger] if way.actor is None else layout["actors"][way.actor]["sight"]
        x, y = way.by
        if way.beside:
            text = f"Warning: the party can step past the end of this trigger, by {x}, {y}"
        elif way.actor is None:
            text = f"Warning: there is a way round this trigger, by {x}, {y} ({way.steps} squares)"
        else:
            text = f"Warning: there is a way round this creature's sight, by {x}, {y} ({way.steps} squares)"
        if flags := needed(layout, node):
            text += f". Only it sets {' and '.join(flags)}, which other scripts wait for"
        rows.append((text, way.square, way.trigger, way.actor))
    rows += [(f"Nothing the party can reach opens {x}, {y}", (x, y), None, None) for x, y in shut_in(layout, grid)]
    return rows


def line(before, at):
    path = []
    while at is not None:
        path.append(at)
        at = before[at]
    return path


def ways_round(layout, grid):
    """Every scene that spans a way the party can also walk round. GRID is the built map's."""
    ground, starts, gates = plan(layout, grid)
    whole = ground.union(*(gate[1] for gate in gates))
    rows = spots(layout, whole)
    found = []
    for spot in rows:
        stops = _flags(spot.node, "set") & _blocked_by(spot.node)
        group = [other for other in rows if other is not spot
                 and stops & _flags(other.node, "set") & _blocked_by(other.node)]
        shut = spot.cells.union(*(other.cells for other in group))
        ways = [_round(each, whole - shut, starts, ground - shut, [
            (where, opened - shut) for where, opened in gates if where is None or where - shut])
            for each in [spot, *group]]
        # A scene drawn across several ways holds while one of them does: past the rest there is only that one.
        if all(ways):
            found.append(ways[0])
    return found


def _round(spot, whole, starts, ground, gates):
    if not spot.cells:
        return None
    rim = {pos for cell in spot.cells for pos in neighbours(cell, whole)}
    xs, ys = [x for x, _ in spot.cells], [y for _, y in spot.cells]
    if spot.strip:
        # Its long sides. Pillars along it would cut either into parts of its own.
        at = 1 if max(xs) - min(xs) >= max(ys) - min(ys) else 0
        low, high = min(p[at] for p in spot.cells), max(p[at] for p in spot.cells)
        sides = [{p for p in rim if p[at] < low}, {p for p in rim if p[at] > high}]
    else:
        window = {(x, y) for x, y in whole
                  if min(xs)-NEAR <= x <= max(xs)+NEAR and min(ys)-NEAR <= y <= max(ys)+NEAR}
        sides = [part & rim for part in parts(window) if len(part) >= SIDE and part & rim]
    if len(sides) < 2 or not all(sides):
        return None
    best = None
    for start in starts:
        seen, opened = reach(ground, start, gates)
        got = [side & seen.keys() for side in sides]
        got = [side for side in got if side]
        if len(got) < 2:
            continue
        # The shortest way from one side to another.
        for n, side in enumerate(got):
            before = spread(opened, sorted(side))
            for other in got[n+1:]:
                path = min((line(before, p) for p in sorted(other) if p in before), key=len, default=None)
                if path and (best is None or len(path) < len(best)):
                    best = path
    if best is None:
        return None
    def off(square):
        return min(math.dist(square, cell) for cell in spot.cells)
    by = max(best, key=off)
    return Way(spot.square, by, len(best), spot.actor is None and off(by) <= END, spot.trigger, spot.actor)
