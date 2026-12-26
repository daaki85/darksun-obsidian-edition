"""What is on one of the game's own maps: its triggers, ways out, people, chests and things, and
what each does (areaexplain). The area's master script sets them up as the party arrives. The
window that draws this is areaeditview. No Tk here, and nothing here changes a layout."""
import struct
from collections import Counter
from dataclasses import dataclass, field, replace
from functools import cached_property

from . import areaart, areaexplain, areasheet, dataitems, doccreatures, game, gpl, ravitems
from .areas import SLOTS
from .areaexplain import AT_PLACE, EVENTS, OFF_MAP, constant

USED_WITH = 0x70
MOVE, CREATE, HUNT, ACTION, CHANGE_SIDE = 0x5E, 0x25, 0x08, 0x22, 18
IDLE = 0x6F
FOE = {"sl": 2, "wotr": 7}
TALK, USE = 0x6E, (0x6D, USED_WITH)
TITLES = {0x1B: "When it sees the party", 0x1C: "When it loses sight of the party", 0x65: "When attacked",
          0x66: "When looked at", 0x6C: "When picked up", 0x6D: "When used", 0x6E: "When talked to",
          0x6F: "When it has nothing to do"}


@dataclass
class Event:
    """A part of a script that runs when something happens."""
    title: str
    code: int
    part: tuple  # ("GPL ", script, offset), or None when the script works it out
    tests: tuple = ()  # what must hold as the party arrives for it to be set up
    scripts: tuple = ()  # the scripts that set it up later. The area's own does on arrival
    other: int = None  # the object used on it, or that it is used on

    @property
    def key(self):
        """What tells it from the object's other events. One part can serve many pairs of things (Wake's Pot and Scale)."""
        return self.code, self.part, self.other, self.title


@dataclass
class Place:
    """Squares that run something when a character steps on them."""
    rect: tuple
    events: list = field(default_factory=list)
    leads: list = field(default_factory=list)  # (area, x, y) for each way out, None where worked out


@dataclass
class Thing:
    """A placement, or something the area's script brings in as the party arrives."""
    row: tuple  # x, y in pixels, height, flags, object
    index: int = None  # its place among the map's placements. None: brought in
    kind: str = "thing"  # person, chest or thing
    marks: tuple = ()  # of foe, talk, use and chest


@dataclass
class Row:
    """A line of the panel. DEPTH None is a heading."""
    depth: int
    text: str
    known: bool = True


class Atlas:
    """Both games' maps are read through this. One for each open game."""

    def __init__(self, stock):
        self.stock = stock
        self.reader = areaexplain.Reader(stock)
        self.rav = stock.game == "wotr"
        self.arrivals = {}

    @cached_property
    def item_names(self):
        return areaart.item_names(self.stock, self.stock.resources)

    # ---- scripts ----
    def arrival(self, area):
        """[(command, tests)] the area's script runs as the party arrives, called parts with it."""
        if area not in self.arrivals:
            found = []
            if self.reader.ops("MAS ", area)[0]:
                self.follow("MAS ", area, 0, (), found, set())
            self.arrivals[area] = found
        return self.arrivals[area]

    def follow(self, kind, n, start, tests, found, seen):
        reader = self.reader
        ops, index = reader.ops(kind, n)
        if (kind, n, start) in seen or start not in index:
            return
        seen.add((kind, n, start))
        blocks = []  # [the test as it stands in this branch, the test, where the branch ends]
        test = None
        for op in ops[index[start]:]:
            code, args = op.code, op.args
            if code == 0x18:
                test, negate = args[0], False
            elif code == 0x0E:
                negate = not negate
            elif code in (0x3E, 0x63):
                blocks.append([reader.truth(test, not negate), test, negate, constant(args[0]) or 0])
            elif code == 0x3F and blocks:
                clause, test, negate, _ = blocks[-1]
                blocks[-1] = [reader.truth(test, negate), test, negate, constant(args[0]) or 0]
            elif code == 0x17:
                blocks.append([f"{reader.value(args[0])} has the right value", None, False, 0])
            elif code in (0x67, 0x64, 0x61) and blocks:
                blocks.pop()
            elif code in (0x15, 0x19, 0x31) and op.at >= max([b[3] for b in blocks], default=0):
                break
            else:
                now = tests + tuple(block[0] for block in blocks)
                found.append((op, now))
                if code == 0x13 and constant(args[0]) is not None:
                    self.follow(kind, n, constant(args[0]), now, found, seen)
                elif code == 0x14 and None not in map(constant, args):
                    self.follow("GPL ", constant(args[1]), constant(args[0]), now, found, seen)

    @staticmethod
    def registered(op):
        """(object, Event's title and part) for a command that ties a script to an object."""
        start, script = op.args[2:4] if op.code == USED_WITH else op.args[:2]
        n, at = constant(script), constant(start)
        return None if n is None or at is None else ("GPL ", n, at)

    @cached_property
    def later(self):
        """{object: {Event.key: [(command, Event)]}} set up by the scripts themselves as the game goes on."""
        found = {}
        for kind, n in sorted(self.stock.scripts):
            if kind == "GPL ":
                for op in gpl.walk(self.reader.ops(kind, n)[0]):
                    for obj, event in self.events_of(op, (), (n,)):
                        if event.part:
                            found.setdefault(obj, {}).setdefault(event.key, []).append((op, event))
        return found

    def events_of(self, op, tests, scripts=()):
        if op.code in EVENTS:
            obj = constant(op.args[-1] if op.code not in (0x1B, 0x1C) else op.args[2])
            part = self.registered(op)
            if obj is not None and part != ("GPL ", 0, 0):
                yield abs(obj), Event(TITLES[op.code], op.code, part, tests, scripts)
        elif op.code == USED_WITH:
            one, other = map(constant, op.args[:2])
            part = self.registered(op)
            if one is not None and other is not None:
                yield abs(one), Event(f"When used on {self.reader.object(other)}", op.code, part, tests, scripts, abs(other))
                yield abs(other), Event(f"When {self.reader.object(one)} is used on it", op.code, part, tests, scripts,
                                        abs(one))

    def events(self, area, obj):
        """Everything that can happen to an object here: what the area sets up, then the rest."""
        found, here = [], set()
        for op, tests in self.arrival(area):
            here.add(id(op))
            found += [event for n, event in self.events_of(op, tests) if n == obj and event not in found]
        last = {event.key: i for i, event in enumerate(found)}
        for key, rows in self.later.get(obj, {}).items():
            scripts = tuple(sorted({n for op, event in rows if id(op) not in here for n in event.scripts}))
            if scripts and key not in last:
                found.append(replace(rows[0][1], scripts=scripts))
            elif scripts and all(event.tests for event in found if event.key == key):
                found[last[key]] = replace(found[last[key]], scripts=scripts)
        # Two doors are both "Door": the same words for different things get their numbers.
        same = Counter(title for title, _ in {(event.title, event.other) for event in found})
        return [event if same[event.title] < 2 else replace(event, title=event.title.replace(
            self.reader.object(event.other), f"{self.reader.object(event.other)} (object {event.other})", 1))
                for event in found]

    # ---- the map ----
    def places(self, area):
        found = {}
        for op, tests in self.arrival(area):
            if op.code not in AT_PLACE:
                continue
            box = op.code in (0x6A, 0x6B)
            rect = tuple(map(constant, op.args[:4 if box else 2])) + (() if box else (1, 1))
            if None in rect:
                continue  # (a square the script works out as it runs)
            start, script = map(constant, op.args[4:6] if box else op.args[2:4])
            part = None if None in (start, script) else ("GPL ", script, start)
            place = found.setdefault(rect, Place(rect))
            place.events.append(Event("When someone steps here", op.code, part, tests))
            for lead in self.leads(area, part):
                if lead not in place.leads:
                    place.leads.append(lead)
        return list(found.values())

    def leads(self, area, part):
        """Where a part can take the party: (area, x, y), None for what it works out as it runs."""
        if part is None:
            return
        ops = self.reader.reached(*part)
        for op in ops:
            if op.code != MOVE or constant(op.args[0]) != gpl.PARTY:
                continue
            other, x, y = map(constant, op.args[1:4])
            if other is None:
                # The part picks the area into a number first. These are all it can put there.
                picked = {constant(o.args[0]) for o in ops if o.code == 0x16 and
                          o.args[1][0] == op.args[1][0] == "var" and
                          (o.args[1][1] & 127, o.args[1][2]) == (op.args[1][1] & 127, op.args[1][2])}
                known = sorted(n for n in picked - {None, area} if n in SLOTS[self.stock.game])
                yield from ((n, None, None) for n in known or (None,))
            elif other not in (area, OFF_MAP):
                yield other, x, y

    def records(self, obj):
        chunk = self.stock.objects.get(("RDFF", abs(obj)))
        if chunk is None:
            return []
        try:
            return dataitems.records(chunk)[0]
        except (ValueError, struct.error):
            return []

    def sheet(self, obj):
        """The creature's values, None for a thing."""
        try:
            return areasheet.read(self.records(obj), self.rav)
        except (ValueError, struct.error, IndexError):
            return None

    def kind(self, obj):
        records = self.records(obj)
        if records and (records[0].kind == 2 or self.rav and records[0].kind == 5):
            return "person"
        return "chest" if records and dataitems.top_items(records) else "thing"

    def thing(self, area, row, index=None):
        obj = abs(row[4])
        kind = self.kind(obj)
        codes = {event.code for event in self.events(area, obj)}
        marks = []
        if kind == "person":
            sheet = self.sheet(obj)
            if sheet and sheet["side"] == FOE[self.stock.game]:
                marks.append("foe")
            if TALK in codes:
                marks.append("talk")
        elif kind == "chest":
            marks.append("chest")
        if codes.intersection(USE):
            marks.append("use")
        return Thing(row, index, kind, tuple(marks))

    def things(self, area, rows):
        """The map's placements ROWS and what its script brings in, as Things."""
        found = [self.thing(area, row, i) for i, row in enumerate(rows)]
        for op, _ in self.arrival(area):
            if op.code == CREATE:
                obj, x, y = (constant(op.args[i]) for i in (0, 2, 3))
                if None not in (obj, x, y) and x < 128 and y < 98:
                    found.append(self.thing(area, (x*16+8, y*16+8, 0, 0, obj)))
        return found

    # ---- the panel ----
    def explained(self, event, obj=None):
        rows = [Row(None, event.title)]
        if event.tests:
            rows.append(Row(0, f"Only if, on arriving here, {' and '.join(event.tests)}."))
        if event.scripts:
            *most, last = map(str, event.scripts)
            who, verb = (f"scripts {', '.join(most)} and {last}", "set") if most else (f"script {last}", "sets")
            rows.append(Row(0, f"{who.capitalize()} {verb} this up later too." if event.tests else
                            f"Not from the start: {who} {verb} this up."))
        if event.part is None:
            return [*rows, Row(0, "The script to run is worked out as the game goes.", False)]
        who = {"runner" if event.code == IDLE else "speaker": obj}
        return rows + [Row(line.depth, line.text, line.known)
                       for line in self.reader.explain(*event.part, **who)]

    def about_place(self, area, place):
        """(title, [Row]) for a trigger or a way out."""
        x, y, w, h = place.rect
        size = "one square" if (w, h) == (1, 1) else f"{w} by {h} squares"
        rows = [Row(0, f"At {x}, {y}, {size}.")]
        for other, u, v in place.leads:
            where = "an area the script works out" if other is None else self.reader.area(("n", other))
            square = f" at {u}, {v}" if None not in (u, v) else ""
            rows.append(Row(0, f"Can lead to {where}{square}."))
        for event in place.events:
            rows += self.explained(event)
        return self.title(place), rows

    def title(self, place):
        if not place.leads:
            return "Trigger"
        areas = sorted({lead[0] for lead in place.leads if lead[0] is not None})
        return "Exit to " + (" or ".join(map(str, areas)) if areas else "elsewhere")

    def about_thing(self, area, thing):
        obj = abs(thing.row[4])
        name = self.stock.names.get(obj, "Scenery")
        x, y = thing.row[0] // 16, thing.row[1] // 16
        rows = [Row(0, f"Object {obj}, at {x}, {y}.")]
        if thing.index is None:
            rows[0].text += " The area's script brings it in as the party arrives."
        sheet = self.sheet(obj)
        if sheet:
            rows += self.stats(sheet, obj)
        carried = self.carried(obj)
        if carried:
            rows += [Row(None, "Carries" if thing.kind == "person" else "Holds")]
            rows += [Row(0, text) for text in carried]
        elif thing.kind == "person":
            rows.append(Row(0, "Carries nothing."))
        rows += self.arriving(area, obj)
        events = self.events(area, obj)
        alike = {}  # things used on it that run the same steps: their headings together, the steps once
        for event in events:
            alike.setdefault((event.code, event.part, event.tests, event.scripts), []).append(event)
        for *others, event in alike.values():
            rows += [Row(None, other.title) for other in others] + self.explained(event, obj)
        if not events:
            rows.append(Row(0, "No script of its own."))
        return name, rows

    def about_arrival(self, area):
        lines = self.reader.explain("MAS ", area, 0) if self.reader.ops("MAS ", area)[0] else []
        return "As the party arrives", [Row(line.depth, line.text, line.known) for line in lines] or \
            [Row(0, "This area has no script of its own.")]

    def arriving(self, area, obj):
        """What the area's script does to the object as the party arrives."""
        rows = []
        for op, tests in self.arrival(area):
            if op.code in EVENTS or op.code in AT_PLACE or op.code == USED_WITH:
                continue
            things = [constant(a) for a in op.args[:3]] if isinstance(op.args, list) else []
            if op.code == ACTION:
                things = things[1:2]
            elif op.code in (MOVE, CREATE, HUNT):
                things = things[:1]
            elif op.code in (0x37, 0x3A):
                things = things[:2]
            elif op.code == 0x3C:
                things = things[2:3]
            else:
                continue
            if -obj in things:
                text = self.reader.sentence(op)
                rows.append(Row(0, f"{text}, if {' and '.join(tests)}" if tests else text,
                                areaexplain.unknown(op, self.stock.game) is None))
        return [Row(None, "As the party arrives"), *rows] if rows else []

    @cached_property
    def turned(self):
        """The objects some script turns into foes."""
        found = set()
        for kind, n in self.stock.scripts:
            if kind in ("GPL ", "MAS "):
                for op in gpl.walk(self.reader.ops(kind, n)[0]):
                    if op.code == HUNT:
                        obj = constant(op.args[0])
                    elif op.code == ACTION and constant(op.args[0]) == CHANGE_SIDE and \
                            constant(op.args[2]) == FOE[self.stock.game]:
                        obj = constant(op.args[1])
                    else:
                        continue
                    if obj is not None:
                        found.add(abs(obj))
        return found

    def stats(self, sheet, obj):
        races = doccreatures.rav_race_name if self.rav else doccreatures.race_name
        levels = [f"{game.CLASS_NAMES.get(sheet[f'class {i}'], 'class ' + str(sheet[f'class {i}']))} "
                  f"{sheet[f'level {i}']}" for i in (1, 2, 3) if sheet[f"class {i}"] and sheet[f"level {i}"]]
        side = sheet["side"]
        if side == FOE[self.stock.game]:
            mood = "A foe from the start."
        elif obj in self.turned:
            mood = "Not a foe at first, but a script can make it one."
        else:
            mood = "Not a foe, and no script names it as one."
        if side not in (1, 4, FOE[self.stock.game]):
            mood = f"On side {side} (meaning not known)." + (" A script can make it a foe." if obj in self.turned
                                                            else "")
        attacks = f", attacks {sheet['attacks x2'] / 2:g}" if sheet["attacks x2"] else ""
        return [Row(0, ", ".join([races(sheet["race"]).capitalize(), *levels]) + "."), Row(0, mood),
                Row(0, f"Hit points {sheet['hp']}, AC {sheet['ac']}, THAC0 {sheet['thac0']}, "
                       f"move {sheet['move']}{attacks}."),
                Row(0, ", ".join(f"{name} {sheet[name]}" for name in game.ABILITY_NAMES) + "."),
                Row(0, f"Worth {sheet['award']} experience.")]

    def carried(self, obj):
        records = self.records(obj)
        at = ravitems.ITEM_NAME if self.rav else game.ITEM_NAME

        def name(i):
            data = records[i].data
            n, = struct.unpack_from("<H", data, at) if len(data) >= at + 2 else (0xFFFF,)
            text = self.item_names[n].split(b"\0")[0].decode("cp437").strip() if n < len(self.item_names) else ""
            inside = [j for j, r in enumerate(records) if r.kind == dataitems.ITEM and r.of == i
                      and r.level == dataitems.FIRST and i]
            kind, = struct.unpack_from("<H", data, game.ITEM_TYPE)
            return (text or f"An item with no name (type {kind})") + (" (with things inside)" if inside else "")
        return [name(i) for i in dataitems.top_items(records)]
