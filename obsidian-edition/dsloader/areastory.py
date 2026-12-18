"""Compile editor descriptions, without depending on Tk or Pillow at game start."""
import struct
from functools import lru_cache

from . import (areas, celgor, dataitems, festivals, gpl, haysneak, isles, journal, kalzith,
               ravgear, ravlog, ravscripts, scriptfixes)

# All SL bit flags are in use. Keep quest booleans in saved global words.
# Stock GPLDATA cannot tell us about words used by the Loader (including
# haysneak's four skill checks and rolls). Reserve them from their owners.
LOADER_WORDS = {
    "sl": {scriptfixes.MIRLON_SENT, celgor.RESULT, celgor.WAITED, festivals.NUMBER[False],
           *festivals.GIVEN.values(), festivals.GIVEN_KING, haysneak.HIDE_NEED, haysneak.QUIET_NEED,
           haysneak.HIDE_ROLL, haysneak.QUIET_ROLL, *journal.NUMBERS},
    "wotr": {ravscripts.POTION_CLOCK_NUMBER, *(n for n, _ in ravscripts.CRAFT_CLOCKS.values()),
             ravscripts.SHELF_READ, ravlog.CERAMICS_PAID, festivals.NUMBER[True], *journal.NUMBERS},
}
POOLS = {game: set(range(first, journal.NUMBER_COUNT)) - LOADER_WORDS[game]
         for game, first in (("sl", 137), ("wotr", 151))}


def variables(tree):
    if isinstance(tree, dict):
        tree = tree.values()
    elif isinstance(tree, (list, tuple)):
        if len(tree) == 3 and tree[0] == "var":
            yield tree[1] & 0x7f, tree[2]
    else:
        return
    for part in tree:
        yield from variables(part)


@lru_cache(maxsize=2)
def _pool(path, modified, size, game):
    scripts, fields = gpl.load_scripts(path.read_bytes())
    used = {n for script in scripts.values() for kind, n in variables(gpl.decode(script, fields))
            if kind == 7}
    return sorted(POOLS[game] - used)


def pool(stock):
    path = stock.files["GPLDATA.GFF"]
    info = path.stat()
    return _pool(path, info.st_mtime_ns, info.st_size, stock.game)


def reservations(game, exclude=None):
    result = {}
    for path, data in areas.saved_layouts(game, exclude):
        flags = data.get("flags")
        if isinstance(flags, dict):
            for name, n in flags.items():
                if type(n) is int:
                    result[n] = f"{path.name} ({name})"
    return result


def validate_flags(stock, flags, taken):
    if not isinstance(flags, dict):
        raise ValueError("Expected named flags")
    seen = set()
    for name, n in flags.items():
        if not isinstance(name, str) or not name.strip() or type(n) is not int or n not in pool(stock) or n in seen:
            raise ValueError(f"Invalid or repeated quest number {n} for {name}")
        if n in taken:
            raise ValueError(f"Quest number {n} is already used by {taken[n]}")
        seen.add(n)


def item(objects, n):
    areas.number(n, 1, 32767)
    record = dataitems.records(objects["RDFF", n])[0][0]
    if record.kind != dataitems.ITEM:
        raise ValueError(f"Object {n} is not an item")
    return record.data


def clone(stock, objects, actor, original, number, custom=False):
    """A private object for this placement, even if the same picture occurs elsewhere."""
    rav = stock.game == "wotr"
    records, end = dataitems.records(objects["RDFF", original])
    first = records[0]
    data = bytearray(first.data)
    creature = first.kind == 2
    struct.pack_into("<h", data, 6 if creature else 0, -number)
    if creature:
        mood = actor.get("mood", "peaceful")
        if mood not in ("peaceful", "talk", "hostile") or "loot" in actor:
            raise ValueError("Choose peaceful, talk or hostile for a creature")
        if (mood == "talk") != bool(actor.get("talk")):
            raise ValueError("Only a talking creature needs a conversation")
        if not custom:
            data[0x15 if rav else 0x1d] = 1 if rav else 4
    elif first.kind != dataitems.ITEM or "loot" not in actor or "talk" in actor or "mood" in actor:
        raise ValueError("Choose a container for loot or a creature for conversation")
    records[0] = first._replace(data=bytes(data))
    if not creature:
        records = [r for r in records if r.level == 1 or r.level == dataitems.ATTRIBUTE and r.of == 0]
    result = dataitems.chunk(records, end)
    if not creature:
        loot = actor["loot"]
        if not isinstance(loot, list) or len(loot) > 40:
            raise ValueError("Choose up to 40 items")
        add = ravgear.with_pack_items if rav else dataitems.with_items
        result = add(result, [item(objects, n) for n in loot])
    return {("OJFF", number): objects["OJFF", original], ("RDFF", number): result}


def number(n):
    return ("n", n)


def command(script, code, *args):
    script.op(code, *(number(v) if type(v) is int else v for v in args))


def words(text, limit=240):
    if not isinstance(text, str) or not text.strip() or not text.isascii() or not text.isprintable() or len(text) > limit:
        raise ValueError(f"Use 1 to {limit} printable English keyboard characters")
    return text


def keys(data, allowed):
    if not isinstance(data, dict) or data.keys() - set(allowed.split()):
        raise ValueError(f"Expected only {allowed}")


def compile_story(borrowed, region, chunks):
    """Resolve actor anchors, items and ETAB against the same private object numbers."""
    objects = borrowed.objects
    if borrowed.chunks:
        objects = {**objects, **borrowed.chunks}
    return Story(borrowed.stock, borrowed.layout, chunks, borrowed).build(region, objects)


class Story:
    def __init__(self, stock, layout, chunks, imports=None):
        self.imports = imports
        self.figures = {}
        self.stock = stock
        self.layout = layout
        self.flags = layout.get("flags", {})
        self.groups = {}
        self.chunks = chunks
        self.master = ("MAS ", layout["area"])
        self.foe = 7 if stock.game == "wotr" else 2

    def routine(self, script):
        # Each routine starts just after 19h. Appending a chunk leaves all old
        # branch offsets alone. A saved talk or trigger refers to the GPLI row.
        # Emitting a talk answer can itself register a reveal callback.
        data = b"\x19" + script.bytes(base=1)
        index = 1 + max(i for k, i in self.chunks if k == "GPL ")
        if len(data) > 8192 or index > 32767:
            raise ValueError("Area script too large")
        gpl.decode(data, b"")
        self.chunks["GPL ", index] = data
        self.chunks[kalzith.ENTRIES] = kalzith.with_entry(self.chunks[kalzith.ENTRIES], index)
        return index

    def register(self, script, kind, *args):
        index = self.routine(script)
        if kind == 0x6a:
            hook = areas._command(kind, *args, 1, index, 0)
        else:
            hook = areas._command(kind, 1, index, *args)
        self.append(hook)

    def append(self, hook):
        data = self.chunks[self.master]
        if not data.endswith(b"\x31"):
            raise ValueError("Area script needs an end")
        self.chunks[self.master] = data[:-1] + hook + data[-1:]

    def condition(self, node):
        if "if" in node and "unless" in node:
            raise ValueError("Choose one flag condition")
        for key, value in (("if", 1), ("unless", 0)):
            if key in node:
                return ("expr", [("var", 0x87, self.flags[node[key]]), "==", number(value)])
        return kalzith.ALWAYS

    def fight(self, script, group):
        for obj in group:
            command(script, 0x22, 18, -obj, self.foe, 0)
            command(script, 0x08, -obj)
        command(script, 0x35)

    def reveal(self, script, group, form):
        # Use a short walk for the transformation. The arrival routine replaces
        # the intermediate figures together before the first combat round.
        finish = kalzith._Script()
        foes = []
        for obj in group:
            if obj not in self.figures:
                raise ValueError("Reveal needs a Grey Isles disguise")
            ref, x, y = self.figures[obj]
            if "change" not in isles.bank(isles.key(ref)):
                raise ValueError(f"No change sequence for {ref['art']}")
            shape = isles.build(self.imports, ref, change=True)
            foe = isles.build(self.imports, isles.reference(self.stock, form))
            foes.append(foe)
            command(script, 0x5e, -obj, 255, 99, 99, 0)
            command(script, 0x25, -shape, 1, x, y, 6, 0)
            if self.stock.game == "sl":
                command(script, 0x40, ("field", shape, [75]), 8)
            command(script, 0x3c, x, y+1 if y < areas.ROWS-1 else y-1, -shape)
            command(finish, 0x6f, 0, 0, -shape)
            command(finish, 0x5e, -shape, 255, 99, 99, 0)
            command(finish, 0x25, -foe, 1, x, y, 6, 0)
        self.fight(finish, foes)
        command(script, 0x6f, 1, self.routine(finish), -shape)

    def actions(self, script, node, actor=None):
        actions = node.get("actions", [])
        if not isinstance(actions, list) or len(actions) > 64:
            raise ValueError("Use a list of up to 64 actions")
        for action in actions:
            if not isinstance(action, dict) or len(action) != 1:
                raise ValueError("Each action needs one command")
            key, value = next(iter(action.items()))
            if key in ("set", "clear"):
                command(script, 0x16, int(key == "set"), ("var", 7, self.flags[value]))
            elif key in ("give", "take"):
                item(self.objects, value)
                if key == "give":
                    command(script, 0x39, 1, -value, kalzith.ACTOR, 9999)
                else:
                    command(script, 0x5c, 1, -value, gpl.PARTY, 9999)
            elif key == "money":
                command(script, 0x0c, areas.number(value, 1, 32767))
            elif key == "xp":
                command(script, 0x21, gpl.PARTY, areas.number(value, 1, 1000000))
            elif key == "leave" and actor and value is True:
                command(script, 0x5e, -actor, 255, 99, 99, 0)
            elif key in ("fight", "reveal", "reveal-ruler"):
                if value == "self" and actor:
                    group = [actor]
                elif value in self.groups:
                    group = self.groups[value]
                else:
                    raise ValueError(f"Unknown group {value}")
                if key != "fight":
                    self.reveal(script, group, "ruler" if key == "reveal-ruler" else "doppelganger")
                else:
                    self.fight(script, group)
            elif key == "move":
                area, x, y = value
                areas.square(x, y)
                if areas.number(area, 1, 255) not in areas.SLOTS[self.stock.game]:
                    raise ValueError("Unknown destination")
                command(script, 0x5e, gpl.PARTY, area, x, y, 0)
            elif key == "message":
                script.say(words(value), 98)
                command(script, 0x4f, 98, kalzith.MORE)
                command(script, 0x4f, 98, kalzith.CLEAR)
            else:
                raise ValueError(f"Unknown or misplaced action {key}")

    def guarded(self, script, node, body):
        condition = self.condition(node)
        if condition == kalzith.ALWAYS:
            body()
        else:
            script.when(condition, body)

    def talk(self, actor, obj):
        lines = actor["talk"]
        if not isinstance(lines, list) or not 1 <= len(lines) <= 32:
            raise ValueError("Use 1 to 32 lines")
        script = kalzith._Script()

        def reply(answer):
            def body():
                self.actions(script, answer, obj)
                if answer.get("next"):
                    script.call(f"line {areas.number(answer['next'], 1, len(lines))}")
                script.leave()
            body.leaves = True
            return body

        def line(node):
            script.say(words(node["text"]))
            self.actions(script, node, obj)
            replies = []
            for answer in node.get("answers", []):
                replies.append((words(answer["text"], 52), reply(answer), self.condition(answer)))
            if replies:
                if not any(test == kalzith.ALWAYS for _, _, test in replies):
                    replies.append(("Goodbye.", reply({}), kalzith.ALWAYS))
                script.menu(replies)
            else:
                script.page()

        depths = {}

        def depth(index, path):
            if index in path:
                raise ValueError("A conversation cannot loop")
            if index not in depths:
                node = lines[index-1]
                keys(node, "text answers if unless actions")
                answers = node.get("answers", [])
                if not isinstance(answers, list) or len(answers) > 8:
                    raise ValueError("Use a list of up to eight answers")
                children = []
                for answer in answers:
                    keys(answer, "text next if unless actions")
                    if "next" in answer:
                        target = areas.number(answer["next"], 1, len(lines))
                        children.append(depth(target, path + [index]))
                depths[index] = 1 + max(children, default=0)
            return depths[index]

        if depth(1, []) > 8 or len(depths) != len(lines):
            raise ValueError("Link all lines from the first and end each path within eight lines")
        if "face" in actor:
            face = actor["face"]
            if face in isles.FACES:
                face = isles.portrait(self.stock, self.chunks, face)
            elif (self.stock.game != "sl" or type(face) is not int or
                  face not in (34, 89, 90, 111) or ("PORT", face) not in self.chunks):
                raise ValueError("Unknown talk face")
            command(script, 0x54, face)
        elif obj in self.figures:
            ref, _, _ = self.figures[obj]
            command(script, 0x54, isles.portrait(self.stock, self.chunks, isles.key(ref)))
        script.call("line 1")
        for i, node in enumerate(lines, 1):
            script.sub(f"line {i}", lambda node=node: self.guarded(script, node, lambda: line(node)))
        self.register(script, 0x6e, -obj)

    def build(self, region, objects):
        if objects is None:
            objects = self.stock.objects
        self.objects = objects
        placements = ("ETAB", self.layout["area"])
        entries = list(areas.OBJECT.iter_unpack(region[placements]))
        made, routines = {}, []
        if not all(isinstance(self.layout.get(key, []), list) for key in ("actors", "triggers")):
            raise ValueError("Expected a list of placements and a list of triggers")
        candidates = (n for n in range(20000, 30000)
                      if ("OJFF", n) not in objects and ("RDFF", n) not in objects)
        for actor in self.layout.get("actors", []):
            keys(actor, "at mood group loot talk face")
            x, y, stock_id = actor["at"]
            matches = [i for i, r in enumerate(entries) if (r[0], r[1], abs(r[4])) == (x, y, stock_id)]
            if len(matches) != 1:
                raise ValueError(f"Expected one placement for object {stock_id} at {x}, {y}")
            i, = matches
            entry = entries[i]
            obj = next(candidates, None)
            if obj is None:
                raise ValueError("No object numbers left")
            ref = self.imports.refs.get(stock_id, {}) if self.imports else {}
            if "art" in ref:
                self.figures[obj] = (ref, x//areas.SQ, y//areas.SQ)
            made.update(clone(self.stock, objects, actor, stock_id, obj, obj in self.figures))
            signed = -obj if self.stock.game == "sl" else obj
            # A new editor placement starts with no draw flags.
            draw = (4 if self.stock.game == "wotr" else 12) | (0 if "loot" in actor else 2)
            flags = entry[3] if entry[3] & 0x7f else entry[3] | draw
            entries[i] = (*entry[:3], flags, signed)
            if "group" in actor:
                if "loot" in actor or actor["group"] == "self":
                    raise ValueError("Use a group name for creatures only")
                self.groups.setdefault(words(actor["group"], 40), []).append(obj)
            if actor.get("mood") in ("talk", "hostile"):
                routines.append((actor, obj))
        for actor, obj in routines:
            if actor["mood"] == "talk":
                self.talk(actor, obj)
            else:
                # Hunt orders at map load bring guards across the whole map.
                # Give those orders only when the creature spots the party.
                script = kalzith._Script()
                self.actions(script, {"actions": [{"fight": actor.get("group", "self")}]}, obj)
                self.register(script, 0x1b, -obj, 5)
        for trigger in self.layout.get("triggers", []):
            keys(trigger, "rect if unless actions")
            if not trigger.get("actions"):
                raise ValueError("Give each trigger an action")
            x, y, w, h = trigger["rect"]
            areas.square(x, y)
            areas.number(w, 1, areas.COLS-x)
            areas.number(h, 1, areas.ROWS-y)
            script = kalzith._Script()
            self.guarded(script, trigger, lambda: self.actions(script, trigger))
            self.register(script, 0x6a, x, y, w, h)
        region[placements] = b"".join(areas.OBJECT.pack(*e) for e in entries)
        return made
