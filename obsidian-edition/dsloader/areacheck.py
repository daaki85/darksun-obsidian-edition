"""Advisory checks on a layout. Never change the layout or allocate save words."""
import operator
import re
import struct
from dataclasses import dataclass

from . import areacasts, areahooks, arealights, areaquests, areas, areastory, areatalk, carried, dataitems, game, isles, islesart, kalzith, \
    ravager, usable

COMPARE = {"==": operator.eq, "!=": operator.ne, ">": operator.gt, "<": operator.lt,
           ">=": operator.ge, "<=": operator.le}

LONGEST_REPLY = 50  # characters, its two spaces among them: the games cut a longer one to 49 (areahooks)


@dataclass(frozen=True)
class Finding:
    text: str
    square: tuple = ()
    actor: int = None
    line: int = None
    trigger: int = None
    neighbour: int = 0  # (the number of the map the square is on, at the other end of a door)


def open_square(value):
    """Whether a grid byte lets the party through."""
    return value < 192 and not 64 <= value < 96


def walkable(grid, x, y):
    return 0 <= x < areas.COLS and 0 <= y < areas.ROWS and open_square(grid[y*areas.COLS + x])


USES = 15  # Where in an item's type its other flag byte is: what USE does (areaart.WORKS, OPENS).


def item_flags(stock, n, byte=usable.TYPE_FLAGS, objects=None):
    """A flag byte of an item's type, by its place in Shattered Lands' types. OBJECTS: the game's with an area's own."""
    record = dataitems.records((stock.objects if objects is None else objects)["RDFF", n])[0][0]
    kind, = struct.unpack_from("<H", record.data, game.ITEM_TYPE)
    if stock.game == "wotr":  # (its 15-byte types leave out four of Shattered Lands' first eight bytes)
        table, size, flags = stock.objects[ravager.TYPES_CHUNK], ravager.TYPE_SIZE, byte - 4
    else:
        table, size, flags = stock.scripts["IT1R", 1], game.ITEM_TYPE_SIZE, byte
    at = kind*size + flags
    return table[at] if at < len(table) else 0  # (SL's traps have a type past the table)


def fixture(stock, n):
    """An object with an item's record that is part of the place and not to be picked up: a door, a torch,
    a well. False for a chest or a body that holds things."""
    records = dataitems.records(stock.objects["RDFF", n])[0]
    if records[0].kind != dataitems.ITEM or dataitems.top_items(records):
        return False
    return bool(item_flags(stock, n) & usable.SCENERY)


# Scenery for each 100 open squares: the least to aim for, and what half the game's own maps pass.
SCENERY = {"sl": (3, 5), "wotr": (5, 10)}


def scenery(stock, layout, region):
    """Pieces of scenery for each 100 open squares, people and containers left out."""
    acting = {(a["at"][0], a["at"][1]) for a in layout.get("actors", [])}
    pieces = 0
    for x, y, _, _, ref in areas.OBJECT.iter_unpack(region["ETAB", layout["area"]]):
        thing = stock.objects.get(("RDFF", abs(ref)))
        pieces += (x, y) not in acting and not (thing and dataitems.records(thing)[0][0].kind in (1, 2, 5))
    grid = region["GMAP", layout["area"]]
    floor = sum(walkable(grid, x, y) for x in range(areas.COLS) for y in range(areas.ROWS))
    return 100 * pieces / floor if floor else 0


def flood(grid, starts, exits):
    reached = set()
    todo = list(starts)
    while todo:
        x, y = todo.pop()
        if (x, y) in reached or not walkable(grid, x, y):
            continue
        reached.add((x, y))
        if (x, y) not in exits:
            todo.extend(((x+1, y), (x-1, y), (x, y+1), (x, y-1)))
    return reached


def squares(rect):
    x, y, w, h = rect
    return {(i, j) for i in range(max(0, x), min(areas.COLS, x+w))
            for j in range(max(0, y), min(areas.ROWS, y+h))}


def counts(changes):
    """Overestimate possible totals. A repeatable action may run any number of times."""
    seen = {0}
    todo = [0]
    while todo:
        n = todo.pop()
        for op, k in changes:
            v = k if op == "setcount" else max(0, min(32767, n + (k if op == "add" else -k)))
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


def paths(actions):
    """The actions of every way through ACTIONS, one list for each choice of its whens and offers."""
    ways = [[]]
    for action in actions:
        branch = areastory.branched(action)
        if branch is not None:
            inner = [*paths(branch.get("actions", [])), *paths(branch.get("else", []))]
        else:
            inner = [[action]]
        # (a script has a handful of whens; past that one long path stands for all)
        ways = [way + more for way in ways for more in inner][:256]
    return ways


def mistakes(node, group_dead_counts=True):
    """What a script asks for that the game does another way, each found in play."""
    ways = paths(node.get("actions", []))
    if any(sum(any(key in areastory.REVEALS for key in action) for action in way) > 1 for way in ways):
        yield "Two reveals in one script change only the last. Name all the groups in one reveal"
    tests = [test for branch in [node, *areastory.branches(node)] for _, test in areastory.conditions(branch)
             if isinstance(test, dict)]
    if "rect" in node:
        for key in ("class", "race"):
            if any(key in test for test in tests):
                yield (f"In a trigger {key} asks about the party's first member only" +
                       (". Use member for anyone" if key == "class" else ""))
    if not group_dead_counts and any("dead" in test for test in tests):
        yield "Deaths on the game's own maps are not counted. Use gone"


def rewards(lines, start):
    todo = [start]
    seen = set()
    while todo:
        node = todo.pop()
        for branch in [node, *areastory.branches(node)]:
            yield from (key for action in branch.get("actions", []) for key in action)
        todo.extend(node.get("answers", []))
        target = node.get("next")
        if target and target not in seen and 1 <= target <= len(lines):
            seen.add(target)
            todo.append(lines[target-1])


def opened(layout):
    """Squares the layout's scripts unblock."""
    scripts = [*layout.get("triggers", []), *(node for node, _ in areahooks.nodes(layout))]
    for actor in layout.get("actors", []):
        scripts += [actor[mode] for mode in ("use", "switch", "door") if mode in actor]
        for line in actor.get("talk", []):
            scripts += [line, *line.get("answers", [])]
    for script in scripts:
        for node in [script, *areastory.branches(script)]:
            for action in node.get("actions", []):
                if "unblock" in action:
                    yield action["unblock"]


# How far a night lane lies from everyone it brings or sends away: a step on it, with the party there, should show nobody
# coming or going (the game's view is some 18 squares across and 11 down).
FAR_ACROSS, FAR_DOWN = 12, 9


def turning(layout):
    """Each person whom nightfall or daybreak brings or sends away, in an every encounter with a test: (group, column, row)."""
    names = {name for e in areastory.encounters(layout) if e.get("every") and ("if" in e or "unless" in e)
             for name in areastory.brought(e)}
    packs = {name: e["pack"] for e in areastory.encounters(layout) if "pack" in e for name in areastory.brought(e)}
    return [(a["group"], x, y) for a in layout.get("actors", []) if a.get("group") in names
            for x, y in packs.get(a["group"], [(a["at"][0] // areas.SQ, a["at"][1] // areas.SQ)])]


def pack_faults(layout, grid):
    """Each place of a hunting pack without open ground for all of it within two squares: (words, the square)."""
    for encounter in areastory.encounters(layout):
        names = areastory.brought(encounter)
        size = sum(a.get("group") in names for a in layout.get("actors", []))
        for x, y in encounter.get("pack", []):
            room = sum(walkable(grid, x + i, y + j) for i in range(-2, 3) for j in range(-2, 3))
            if room < size + 4 or not walkable(grid, x, y):
                yield f"Warning: no room for the pack of {', '.join(names)} here", (x, y)


def lane_faults(layout):
    """What is wrong with the lanes of the layout's `dusk`: (words, the lane's first square)."""
    people = turning(layout)
    for n, lane in enumerate(layout.get("dusk", {}).get("lanes", []), 1):
        cells = set(squares(lane))
        near = sorted({group for group, px, py in people
                       if any(abs(px - x) < FAR_ACROSS and abs(py - y) < FAR_DOWN for x, y in cells)})
        if near:
            yield f"Warning: night lane {n} is in sight of {', '.join(near)}. They would appear or vanish before the party's eyes", lane[:2]
        for i, trigger in enumerate(layout.get("triggers", []), 1):
            if cells & set(squares(trigger["rect"])):
                yield f"Warning: night lane {n} lies over trigger {i}. Keep them apart", lane[:2]


def shops(talk):
    """Whether TALK opens a shop anywhere."""
    return any("shop" in action for line in talk for node in (line, *line.get("answers", []))
               for part in (node, *areastory.branches(node)) for action in part.get("actions", []))


def check(stock, layout, region, elsewhere=()):
    """What is wrong with a map alone. ELSEWHERE: the flags of its own that another map sets or tests too."""
    results = []
    placed, checked = set(), set()
    def note(ref, target):
        if isinstance(ref, dict) and isinstance(ref.get("item"), str):
            target.add(ref["item"])
    # Ground a script opens counts as open (the ruins' black door).
    grid = bytearray(region["GMAP", layout["area"]])
    for x, y in opened(layout):
        grid[y*areas.COLS + x] = 0
    if "fill" in layout:  # a map of its own, not a stock one changed here and there
        least, usual = SCENERY[layout["game"]]
        found = scenery(stock, layout, region)
        if found < least:
            results.append(Finding(f"Warning: bare map. {found:.1f} pieces of scenery for each 100 open squares, "
                                   f"where the game's own maps have about {usual}. Aim for {least} or more."))
        from . import arealook
        results += [Finding(f"Warning: {text}", square or ()) for text, square in arealook.warnings(stock, layout)]
    from . import areapiece  # (it imports this module)
    doors = areas.doors(layout)
    starts = []
    for x, y in layout.get("arrivals", []):
        if not walkable(grid, x, y):
            results.append(Finding(f"Arrival at {x}, {y} is blocked", (x, y)))
        starts.append((x, y))
    exits = set()
    for door, point, side in ((door, *ends) for door in doors for ends in (("enter", "inside"), ("leave", "outside"))):
        other = door["from"] if point == "leave" else 0
        if not door.get(point) or not door.get(side):
            results.append(Finding(f"Doorway missing {point} or {side}"))
            continue
        x, y = door[point]
        cells = squares(door[side])
        try:
            here = areapiece.shown(stock, other).region()["GMAP", other] if other else grid
        except areas.ERRORS as error:
            results.append(Finding(f"The door to {other} leads nowhere  {error}", tuple(door["inside"][:2])))
            continue
        if (x, y) in cells or not walkable(here, x, y):
            reason = "inside a door" if (x, y) in cells else "blocked"
            results.append(Finding(f"Arrival {point} at {x}, {y} is {reason}", (x, y), neighbour=other))
        if not other:
            starts.append((x, y))
            exits |= cells
    try:
        areas.apart(layout)
    except areas.ERRORS as error:
        results.append(Finding(str(error)))
    if not starts and layout["area"] != layout["source"]:
        results.append(Finding("No way in, so no paths were checked. To draw one, press Doorway, choose the map it leads to "
                               "and drag a box where the party leaves this one. If a trigger brings the party here, put the "
                               "square in Scripts, This map, Arrival squares"))
    reached = flood(grid, starts, exits) if starts else None
    for door in doors if reached is not None else ():
        if door.get("enter") and door.get("inside") and not squares(door["inside"]) & reached:
            results.append(Finding("No path back to the doorway" + (f" to {door['from']}" if len(doors) > 1 else ""),
                                   tuple(door["inside"][:2])))

    def missing(ref, place, item=True):
        try:
            if item and isinstance(ref, dict) and ref.get("gift") in areastory.GIFTS and stock.game == "sl":
                return
            if isinstance(ref, dict) and "item" in ref and ref["item"] in layout.get("items", {}):
                return
            if item and isinstance(ref, dict) and set(ref) == {"brought"} and stock.game == "wotr":
                if carried.brought(ref["brought"], stock) == carried.NOBODYS:
                    warn(f"Warning: no item called {ref['brought']['item']} in Shattered Lands' map {ref['brought']['area']}. "
                         "Start Shattered Lands with that map first", place)
                elif isinstance(ref["brought"], int) and (own := carried.edited(ref["brought"])):
                    warn(f"Warning: a map of yours changes item {ref['brought']} in Shattered Lands. This finds only the "
                         f"plain one. For the changed one, use brought {own[0]}", place)
                return
            if item and isinstance(ref, dict) and set(ref) == {"made"} and ref["made"] in stock.made[0]:
                return
            source, n = (stock.other, ref["object"]) if isinstance(ref, dict) else (stock, abs(ref))
            if item:
                areastory.item(source.objects, n)
            elif ("OJFF", n) not in source.objects:
                raise ValueError()
        except (ValueError, OSError, TypeError, IndexError, KeyError):
            warn(f"Missing {'item' if item else 'object'} {ref}", place)

    def warn(message, place):
        label, where = place
        results.append(Finding(f"{label}  {message}", **where))

    # Stock scenery includes hundreds of deliberately inaccessible walls.
    # Check new/moved creatures and containers, plus stock placements the
    # author gave a script, once per square.
    # A picture that is only shown and hidden (a crowd) stands where it likes.
    pictures = {(*a["at"][:2],) for a in layout.get("actors", []) if areastory.pictured(a)}
    placements = {(a["at"][0], a["at"][1]) for a in layout.get("actors", [])}
    # Scenery a party uses (a carved stone, a lamp, a seal, a cupboard with something in it) is used from the next square.
    # So is a figure lying in a bed (the heir), which never walks.
    containers = {(a["at"][0], a["at"][1]) for a in layout.get("actors", [])
                  if isinstance(a, dict) and ({"use", "switch", "water", "rest"} & a.keys() or "loot" in a and "mood" not in a
                                              or isles.lying(a["at"][2]))}
    for _, record in layout.get("objects", []):
        if not record:
            continue
        x, y, _, _, ref = record
        # An inert decoration has just an OJFF, like a stock
        # wall. Reeds in the silt and bars in a wall need no path. Actors
        # (including searches and switches) were collected above.
        if name := islesart.scenery(ref):
            if name in ("chest", "crate", "strongbox", "jars") or name in islesart.LAMP_SWITCHES:
                containers.add((x, y))
                placements.add((x, y))
            continue
        if isinstance(ref, dict) and "art" in ref:
            placements.add((x, y))
            continue
        missing(ref, (f"At {x//16}, {y//16}", dict(square=(x//16, y//16))), False)
        try:
            source, n = (stock.other, ref["object"]) if isinstance(ref, dict) else (stock, abs(ref))
            kinds = [r.kind for r in dataitems.records(source.objects["RDFF", n])[0]]
            if kinds[0] in (1, 2, 5) and not fixture(source, n):
                placements.add((x, y))
                if kinds.count(dataitems.ITEM) > 1 and kinds[0] == dataitems.ITEM:  # (a chest with things in it)
                    containers.add((x, y))
        except (ValueError, OSError, TypeError, IndexError, KeyError):
            pass
    if reached is not None:
        for x, y in sorted(placements - pictures):
            pos = (x//16, y//16)
            # The object itself can occupy blocked ground. Look and Use
            # work from the next square. Check the approach in that case.
            if (x, y) in containers and not walkable(grid, *pos):
                if squares([pos[0]-1, pos[1]-1, 3, 3]) & reached:
                    continue
            if pos not in reached:
                results.append(Finding(f"At {pos[0]}, {pos[1]}  No path to placement", pos))

    nodes = []
    triggers = layout.get("triggers", [])
    last = {tuple(trigger["rect"]): i for i, trigger in enumerate(triggers)}
    for i, trigger in enumerate(triggers):
        rect = trigger["rect"]
        x, y, w, h = rect
        place = (f"Trigger at {x}, {y}", dict(square=(x, y), trigger=i))
        cells = squares(rect)
        if not cells or len(cells) != w*h:
            warn("Outside the map", place)
        elif not any(walkable(grid, *cell) for cell in cells):
            warn("All squares blocked", place)
        elif reached is not None and not reached & cells:
            warn("No path to trigger", place)
        if last[tuple(rect)] != i:
            warn(f"Trigger {last[tuple(rect)]+1} covers the same rectangle", place)
        nodes.append((trigger, place))
    for i, actor in enumerate(layout.get("actors", [])):
        x, y, obj = actor["at"]
        pos = (x//16, y//16)
        where = dict(square=pos, actor=i)
        label = f"{pos[0]}, {pos[1]}"
        for ref in actor.get("loot", []) + actor.get("shop", []):
            note(ref, placed)
            missing(ref, (label, where))
        for ref in actor.get("gear", {}).values():
            if actor.get("mood") == "hostile":
                note(ref, placed)
            missing(ref, (label, where))
        for text in (*arealights.warnings(stock, actor), *areacasts.warnings(stock, actor)):
            warn(text, (label, where))
        if "lock" in actor:
            nodes.append(({"if": actor["lock"]}, (label, where)))
        for mode in ("use", "switch", "door"):
            if mode in actor:
                nodes.append((actor[mode], (label, where)))
                if "flag" in actor[mode]:  # (the find sets its own flag, and tests it)
                    own = actor[mode]["flag"]
                    nodes.append(({"actions": [{"set": own}]}, (label, where)))
                    nodes.append(({"unless": own}, (label, where)))
        nodes.extend((actor[event], (f"{label}  {event.capitalize()}", where))
                     for event in areastory.EVENTS if event in actor)
        lines = areastory.numbered(actor.get("talk", []))
        linked = areastory.reachable(lines)
        for j, line in enumerate(lines, 1):
            for k, node in enumerate([line, *line.get("answers", [])]):
                caption = f"{label}  Line {j}" + (f" answer {k}" if k else "")
                place = (caption, dict(where, line=j))
                if not k and j not in linked:
                    warn("No path to this line", place)
                nodes.append((node, place))
                shown = str(node.get("text", "")) if k else ""
                over = len(kalzith.indented(shown) if "next" in node else shown) - LONGEST_REPLY
                if over > 0:
                    warn(f"Warning: the game cuts this reply's end off. Take {over} or more characters away", place)
                for pattern, action in ((r"\b(experience|xp)\b", "xp"),
                                        (r"\d[\d,]*\s*(cp|coins?|ceramics?|pieces|gold)\b", "money")):
                    effects = set(rewards(lines, node))
                    if action == "money" and effects & {"heal", "pay"}:  # (a price)
                        continue
                    if re.search(pattern, node.get("text", ""), re.I) and action not in effects:
                        warn(f"Warning: mentions {action} with no {action} action on any path", place)
        for j, text in areatalk.warnings(lines) if lines else ():
            warn(text, (f"{label}  Line {j}", dict(where, line=j)))
        if lines and actor.get("mood") == "merchant" and not shops(lines):
            warn("Warning: this talk never opens the shop. Put shop on a line or an answer", (f"{label}  Line 1", dict(where, line=1)))
    for text, square in (*lane_faults(layout), *pack_faults(layout, grid)):
        warn(text, (f"{square[0]}, {square[1]}", dict(square=tuple(square))))

    from . import areaways
    for text, square, trigger, actor in areaways.warnings(layout, region["GMAP", layout["area"]]):
        label = f"Trigger at {square[0]}, {square[1]}  " if trigger is not None else f"{square[0]}, {square[1]}  "
        results.append(Finding((label if actor is not None or trigger is not None else "") + text, square, actor,
                               trigger=trigger))

    # An encounter's if and unless are tests too (the isle's dock masks stay away once unmasked).
    for encounter in areastory.encounters(layout):
        tests = {k: encounter[k] for k in ("if", "unless") if k in encounter}
        if tests:
            nodes.append((tests, (f"Encounter {', '.join(areastory.brought(encounter))}", {})))
    for node, place in nodes:
        for text in mistakes(node):
            warn(text, place)
    # What the layout adds to the game's own conversations and scenes.
    for node, label in areahooks.nodes(layout):
        nodes.append((node, (label, {})))
        for text in mistakes(node, group_dead_counts=False):
            warn(text, (label, {}))
    # A when action is a branch with its own tests: check it as a node of its own.
    nodes.extend((branch, place) for node, place in list(nodes) for branch in areastory.branches(node))
    changes, tested, written, possible = {}, {}, {}, {}
    for node, place in nodes:
        for thing in node.get("give", []):  # (an offer's)
            missing(thing, place)
            note(thing, placed)
        for action in node.get("actions", []):
            for op, arg in action.items():
                if op in ("give", "take"):
                    missing(arg, place)
                    if op == "give":
                        note(arg, placed)
                if op in ("add", "sub", "setcount"):
                    name, value = arg
                    changes.setdefault(name, set()).add((op, value))
                    written[name] = place
                if op in ("set", "clear"):
                    written[arg] = place
                    if op == "set":
                        possible[arg] = True
    # A dead test makes the compiler count each death in that group
    # (Story.watched), so the counter can rise by one per death (issue #1189).
    watched = {}
    for node, place in nodes:
        for _, test in areastory.conditions(node):
            if isinstance(test, dict) and isinstance(test.get("dead"), str):
                watched.setdefault(test["dead"], place)
    rest = layout.get("rest", {})
    if isinstance(rest, dict) and rest.get("chance") and rest.get("group") and rest.get("allowed", True):
        watched.setdefault(rest["group"], ("Resting", {}))
    for group, place in watched.items():
        name = areastory.death_counter(group)
        changes.setdefault(name, set()).add(("add", 1))
        written.setdefault(name, place)
        tested.setdefault(name, place)
    try:
        areaquests.compiled(layout)
    except ValueError as error:
        warn(str(error), ("Journal quests", {}))
    for node in layout.get("quests", []):
        for name in areaquests.names(node):
            tested.setdefault(name, (f"Journal quest {node['name']}", {}))
    totals = {name: counts(actions) for name, actions in changes.items()}
    # (set somewhere else: by the Loader, or in the layout that owns a shared flag)
    elsewhere = set(elsewhere) | set(layout.get("external", [])) | set(layout.get("shared", {}))
    # (or by an encounter, as its visit is spent, its people appear or its guards fall)
    elsewhere |= {encounter[k] for encounter in areastory.encounters(layout)
                  for k in ("visit", "appeared", "ready") if k in encounter}
    for node, place in nodes:
        required = {}
        allowed = {}
        for negate, test in areastory.conditions(node):
            if isinstance(test, str):
                tested[test] = place
                if test in required and required[test] != negate:
                    warn(f"Contradictory tests for {test}", place)
                required[test] = negate
                if not negate and test not in possible and test not in elsewhere:
                    warn(f"Cannot run, {test} is never set", place)
            elif "count" in test:
                name, op, n = test["count"]
                tested[name] = place
                values = allowed.get(name, totals.get(name, {0}))
                allowed[name] = {v for v in values if COMPARE[op](v, n) != negate}
                if not allowed[name]:
                    warn(f"Unreachable counter test {name} {op} {n}", place)
            elif "quantity" in test:
                missing(test["quantity"][0], place)
                note(test["quantity"][0], checked)
            elif "has" in test:
                missing(test["has"], place)
                note(test["has"], checked)
    # (a shared flag set here may be read only on the map that owns it, and an external one
    # only on another map: the isle owns the night faces' flags that the outpost and village read)
    for name in sorted(written.keys() - tested.keys() - elsewhere):
        warn(f"{name} changes but is never tested", written[name])
    for name in sorted(tested.keys() - written.keys()):
        if name not in elsewhere and not any(f"{name} is never set" in r.text for r in results):
            warn(f"{name} is tested but never set", tested[name])
    for key, spec in layout.get("items", {}).items():
        if spec.get("shared") and (key in placed or key in checked):
            continue  # The other half belongs to the linked layout.
        if key not in placed and not spec.get("edit"):
            results.append(Finding(f"Item @{key} is never placed or given"))
        if spec.get("quest") and key not in checked:
            results.append(Finding(f"Quest item @{key} is never checked"))
    return results
