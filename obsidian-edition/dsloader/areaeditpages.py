"""The story window's pages for a whole map: its sky and neighbours, its visits, people's hours and its quests."""
import copy
import tkinter as tk
from tkinter import ttk

from . import areaeditflags, areaeditmaps, areaeditnames, areaeditsquares, arealights, areanames, areaquests, areas, areastory
from .areaeditsteps import writes
from .editormenu import GOLD, INK, NIGHT, WELL

CLOCKS = {"night flag": "Set at night", "starlight flag": "Set on moonless nights"}


def squares(text):
    """`14 94, 63 32` as a list of squares."""
    pairs = [list(map(int, pair.split())) for pair in text.split(",") if pair.strip()]
    if any(len(pair) != 2 for pair in pairs):
        raise ValueError("Write squares as 14 94, 63 32")
    for x, y in pairs:
        areas.square(x, y)
    return pairs


def squares_text(pairs):
    return ", ".join(f"{x} {y}" for x, y in pairs)


def stats(text):
    """`hp 65, ac 0, name Dirssa` as a figure's stats."""
    result = {}
    for part in filter(str.strip, text.split(",")):
        key, _, value = part.strip().partition(" ")
        if not value.strip():
            raise ValueError("Write stats as hp 65, ac 0")
        result[key.lower()] = value.strip() if key.lower() == "name" else int(value)
    return result


def stats_text(values):
    return ", ".join(f"{key} {value}" for key, value in values.items())


def whole_flags(layout):
    return [name for name, place in layout.get("flags", {}).items() if type(place) is int]


def choice(parent, values, value, width=24, state="readonly"):
    box = ttk.Combobox(parent, values=values, state=state, width=width)
    box.set(value)
    return box


def form(dialog, rows):
    """A column of labelled fields. ROWS: (label, a function that makes the field in its parent)."""
    frame = tk.Frame(dialog.body, bg=NIGHT)
    frame.pack(pady=4)
    fields = []
    for row, (label, make) in enumerate(rows):
        dialog.menu.label(frame, label).grid(row=row, column=0, sticky="w", padx=6, pady=3)
        fields.append(make(frame))
        fields[-1].grid(row=row, column=1, sticky="w")
    return fields


def entry(dialog, value, width=24):
    def make(parent):
        field = dialog.menu.entry(parent, width)
        field.insert(0, str(value))
        return field
    return make


def squares_entry(dialog, value, width=24, area=None):
    """A field for squares, with the button that chooses them on the map."""
    return lambda parent: areaeditsquares.Squares(dialog, parent, value, width, "squares", squares, squares_text, area)


def put(node, key, value):
    """Set KEY, or take it out when there is nothing to say."""
    if value in (None, "", [], {}):
        node.pop(key, None)
    else:
        node[key] = value


def tests_box(dialog, node):
    """The if and unless lines of NODE, and what reads them back."""
    from . import areaeditstory as story
    dialog.menu.label(dialog.body, "Only when   (if Pact, unless Told, if hour 6 18, one a line)").pack()
    text = tk.Text(dialog.body, width=55, height=4, bg=WELL, fg=GOLD, insertbackground=INK)
    text.pack()
    text.insert("1.0", "\n".join(story.instructions({k: node[k] for k in ("if", "unless") if k in node})))
    writes(text, dialog.undo, dialog.redo)

    def read():
        found = story.parse(text.get("1.0", "end"), False)
        if found.keys() - {"if", "unless"}:
            raise ValueError("Only if and unless lines go here")
        return found
    return read


def map_page(dialog):
    data = dialog.data
    whole = ["", *whole_flags(data)]
    rows = []
    if data["game"] == "sl" or data["area"] in areas.FREE["wotr"]:  # (the sky and its clocks are for added maps)
        rows.append(("Sky", lambda p: choice(p, ["", "open", "roofed"], data.get("sky", ""))))
        rows.extend((label, lambda p, key=key: choice(p, whole, data.get(key, ""))) for key, label in CLOCKS.items())
    rows += [("Arrival squares", squares_entry(dialog, squares_text(data.get("arrivals", [])), 36)),
             ("Needs these maps", entry(dialog, ", ".join(data.get("requires", [])), 50))]
    dialog.menu.label(dialog.body, "This map", GOLD).pack()
    fields = form(dialog, rows)
    dialog.menu.label(dialog.body, "Arrival squares are where other maps send the party: 14 94, 63 32.").pack()
    dialog.menu.label(dialog.body, "Needs these maps: their file names. All of them go in the game, or none.").pack()

    from . import areaeditmedia
    store_music = areaeditmedia.music(dialog)
    dialog.menu.label(dialog.body, "Flags kept by another map", GOLD).pack(pady=(10, 0))
    shared = data.get("shared", {})
    box = dialog.listing(dialog.row(), [f"{name}    {owner}" for name, owner in shared.items()], 56, 6)
    maps = {}
    for path, saved in areas.saved_layouts(dialog.stock.game, dialog.editor.path):
        maps.setdefault(path.name, saved.get("flags", {}))  # (the live file before a staged one of its name)

    def store():
        *clocks, arrivals, requires = fields
        was = {key: data.get(key) for key in CLOCKS}
        before = set(was.values())
        for key, field in zip(("sky", *CLOCKS), clocks):
            put(data, key, field.get())
        now = {data[key]: None for key in CLOCKS if key in data}  # (the clock sets it, no script does)
        for key, word in areastory.CLOCK_WORDS[dialog.stock.game].items():
            if data.get(key) != was[key] and data.get(key) in data.get("flags", {}):
                data["flags"][data[key]] = word  # (one number for every map's)
        for name in areastory.misplaced(data):  # (the hour no more: the number it had, or a free one)
            others = {n: value for n, value in data["flags"].items() if n != name}
            claims = areastory.validate_flags(dialog.stock, others, dialog.taken, data.get("counters", {}))
            old = dialog.start.get("flags", {}).get(name)
            if old is None or (old_word := areastory.location(old)[0]) in areastory.CLOCK_WORDS[data["game"]].values() or \
                    any(word == old_word for word, _ in claims):
                old = areastory.free_counter(dialog.stock, dialog.taken, claims)
            data["flags"][name] = old
        external = [name for name in data.get("external", []) if name in now or name not in before]
        put(data, "external", [*external, *(name for name in now if name not in external)])
        put(data, "arrivals", squares(arrivals.get()))
        put(data, "requires", [name.strip() for name in requires.get().split(",") if name.strip()])
        missing = set(data.get("requires", [])) - maps.keys()
        if missing:
            raise ValueError(f"No map file {', '.join(sorted(missing))}")
        put(data, "shared", shared)
        store_music()

    def leave():
        store()
        if flag.get() not in ("", nothing):  # (whichever map is chosen now)
            raise ValueError("Press Use its flag first, or leave that flag empty.")
    dialog.flush = leave
    bar = dialog.row()
    owner = choice(bar, sorted(name for name, flags in maps.items() if flags), "Choose a map")
    owner.pack(side="left", padx=4)
    owner.only_finds = True
    nothing = "Choose a flag"
    flag = choice(bar, [], nothing)
    flag.pack(side="left", padx=4)
    owner.bind("<<ComboboxSelected>>", lambda e: flag.configure(
        values=["", *sorted(set(maps[owner.get()]) - set(data.get("flags", {})))]))

    def add():
        if flag.get() not in maps.get(owner.get(), {}):
            raise ValueError("Choose a map and one of its flags")
        store()
        shared[flag.get()] = owner.get()
        data["shared"] = shared
        if owner.get() not in data.get("requires", []):
            data.setdefault("requires", []).append(owner.get())
        reload(dialog, lambda: map_page(dialog))

    def remove():
        if box.curselection():
            dialog.kept()
            del shared[list(shared)[box.curselection()[0]]]
            put(data, "shared", shared)
            reload(dialog, lambda: map_page(dialog))
    dialog.button(bar, "Use its flag", lambda: dialog.attempt(add))
    dialog.button(bar, "Remove", lambda: dialog.attempt(remove))


def reload(dialog, page):
    """Show PAGE without reading back the one it replaces."""
    dialog.flush = None
    dialog.switch(page)


def record_page(dialog, title, rows, index, page, caption, new):
    """The top of a page that edits one of ROWS: which one, New and Remove. The record, or None."""
    dialog.menu.label(dialog.body, title, GOLD).pack()
    bar = dialog.row()

    def add():
        dialog.kept()
        record = new()  # (either refuses first, with the page still there)
        rows().append(record)
        last = len(rows()) - 1
        reload(dialog, lambda: page(dialog, last))
        dialog.known = None  # (nobody has filled it in yet: read back even if nothing is typed)
    dialog.button(bar, "New", lambda: dialog.attempt(add))
    if not rows():
        return None
    pick = choice(bar, [f"{n}  {caption(row)}"[:60] for n, row in enumerate(rows(), 1)], "", 46)
    pick.current(index)
    pick.pack(side="left")

    def select(event):
        chosen = pick.current()
        pick.current(index)
        dialog.switch(lambda: page(dialog, chosen))
    pick.bind("<<ComboboxSelected>>", select)

    def remove():
        if not dialog.lets_go():
            return
        del rows()[index]
        reload(dialog, lambda: page(dialog))
    dialog.button(bar, "Remove", remove)
    return rows()[index]


def pack_places(text):
    """`87 37, 60 30`: the squares where a hunting pack may be, one picked on each visit."""
    try:
        places = [list(map(int, part.split())) for part in text.split(",") if part.strip()]
    except ValueError:
        places = [[]]
    if any(len(place) != 2 for place in places):
        raise ValueError("Write a pack's places as column row, with commas between them")
    for x, y in places:
        areas.square(x, y)
    return places


def visits_page(dialog, index=0):
    """People who turn up as the party arrives: the layout's `encounter`, one or a list of them."""
    data = dialog.data
    groups = sorted({a["group"] for a in data.get("actors", []) if a.get("group")})
    whole = whole_flags(data)
    single = isinstance(data.get("encounter"), dict)

    def rows():
        if isinstance(data.get("encounter"), dict):
            data["encounter"] = [data["encounter"]]
        return data.setdefault("encounter", [])

    def new():
        if not groups:
            raise ValueError("Give the people to bring in a group name first, on the Placement page.")
        free = next((name for name in areaeditflags.idle(data) if name in whole), None)
        if free is None:
            free = areaeditflags.make(dialog, areaeditflags.unused(data, f"Visit: {groups[0]}"), "visit")
        return {"visit": free, "every": True, "chance": 100, "group": groups[0]}
    node = record_page(dialog, "People who may be there when the party arrives", rows, index, visits_page,
                       lambda row: f"{', '.join(areastory.brought(row))}, {row['chance']}%", new)
    if not data["encounter"]:
        del data["encounter"]
    if node is None:
        dialog.menu.label(dialog.body, "None yet. A visit rolls once as the party arrives and brings a group in.").pack(pady=20)
        return
    if "repeat_after" in node:
        dialog.menu.label(dialog.body, "They come again once the party has beaten "
                          f"{node['repeat_after']} and them.").pack()
    once = "appeared" in node
    fields = form(dialog, [
        ("Group", lambda p: choice(p, groups, ", ".join(areastory.group_names(node["group"])))),
        ("Chance %", entry(dialog, node["chance"], 5)),
        ("Visit flag", lambda p: choice(p, whole, node["visit"])),
        *([] if "repeat_after" in node else [
            ("How often", lambda p: choice(p, ["on every visit", "once in the game"],
                                           "once in the game" if once else "on every visit")),
            ("Once: flag set when seen", lambda p: choice(p, ["", *data.get("flags", {})], node.get("appeared", ""))),
            ("A pack: its places", squares_entry(dialog, squares_text(node.get("pack", []))))])])
    read_tests = tests_box(dialog, node) if not once and "repeat_after" not in node else dict

    def store():
        group, chance, visit, *more = (field.get() for field in fields)
        group = [name.strip() for name in group.split(",")]  # (several come together: a list)
        node.update(group=group[0] if len(group) == 1 else group, chance=areas.number(int(chance), 0, 100), visit=visit)
        if single and len(rows()) == 1:
            data["encounter"] = node
        if not more:
            return
        tests = read_tests()
        packed = pack_places(more[2])
        for key in ("every", "appeared", "if", "unless", "pack"):
            node.pop(key, None)
        if more[0] == "on every visit":
            if more[1]:
                raise ValueError("Choose once in the game for that flag, or leave the flag empty")
            node.update(every=True, **tests, **({"pack": packed} if packed else {}))
            if not packed:
                node.pop("more", None)  # (only a pack brings more with it)
        elif packed:
            raise ValueError("A pack hunts on every visit. Take its places out, or choose on every visit")
        elif not more[1]:
            raise ValueError("Choose the flag that remembers they were seen")
        elif tests:
            raise ValueError("Take the if and unless lines out: they only go with every visit")
        else:
            node["appeared"] = more[1]
    dialog.flush = store


def lanes(text):
    """`36 37 72 1`, one lane a line, as a list of boxes."""
    rows = [list(map(int, row.split())) for row in text.splitlines() if row.strip()]
    if any(len(row) != 4 for row in rows):
        raise ValueError("Write each lane as column row width height, one a line")
    return rows


def lanes_text(found):
    return "\n".join(" ".join(map(str, lane)) for lane in found)


def nightfall_page(dialog):
    """Night or day coming while the party is on the map: the layout's `dusk`."""
    from . import areaeditstory as story
    data, menu = dialog.data, dialog.menu
    dusk = data.get("dusk", {})
    menu.label(dialog.body, "When night falls or day breaks with the party here", GOLD).pack()
    turning = [", ".join(areastory.brought(row)) for row in areastory.encounters(data)
               if row.get("every") and ("if" in row or "unless" in row)]
    menu.label(dialog.body, "Who comes and goes: " + ("; ".join(turning) if turning else
                                                      "nobody yet. Add them on Visits, on every visit and with a test")).pack()
    flag, night = form(dialog, [
        ("Flag kept for this", lambda p: choice(p, ["", *data.get("flags", {})], dusk.get("flag", ""))),
        ("It is night if", entry(dialog, story.test_text(dusk.get("night", {"hour": [18, 6]})), 24))])
    opened = night.get()
    menu.label(dialog.body, "Lanes the party walks over   (column row width height, one a line)").pack()
    text = tk.Text(dialog.body, width=30, height=6, bg=WELL, fg=GOLD, insertbackground=INK)
    text.pack()
    text.insert("1.0", lanes_text(dusk.get("lanes", [])))
    writes(text, dialog.undo, dialog.redo)

    def draw():
        try:
            given = lanes(text.get("1.0", "end"))
        except ValueError:
            given = []  # (half written: draw them afresh)
        found = areaeditsquares.pick(dialog, data["area"], "boxes", given, "Lanes")
        if found is not None:
            text.delete("1.0", "end")
            text.insert("1.0", lanes_text(found))
    dialog.button(dialog.row(), "On the map", draw)
    menu.label(dialog.body, "The next step on a lane brings the night's people or the day's, and sends the others away.").pack()
    menu.label(dialog.body, "Lay lanes where those people are out of sight: 12 squares across or 9 down. No lanes: nothing changes.").pack()

    def store():
        rows = lanes(text.get("1.0", "end"))
        if not rows and not dusk and (flag.get() or night.get() != opened):
            raise ValueError(f"Write a lane for that, or leave the flag empty and the night at {opened}")
        if rows and dusk.get("flag") and not flag.get():
            raise ValueError("Choose a flag: nothing else may use it")
        kept = flag.get() or (rows and areaeditflags.make(dialog, areaeditflags.unused(data, areaeditflags.MADE)))
        put(data, "dusk", rows and {"flag": kept, "night": story.parse_test(night.get().strip()), "lanes": rows})
        if not rows and areaeditflags.MADE in areaeditflags.idle(data) and areaeditflags.MADE not in dialog.start.get("flags", {}):
            del data["flags"][areaeditflags.MADE]  # (the one made for the lanes just taken out)
    dialog.flush = store


GOODS = ("Line Looking to buy?\nAnswer @goods   Show me your goods.\nAnswer end Not today.\n\nLine @goods\nshop\n")


def counter_talk(dialog, at):
    """What the merchant placed AT says before the shop opens."""
    from . import areaeditstory as story
    actor = next((a for a in dialog.data.get("actors", []) if a["at"] == at), None)
    if actor is None or actor.get("mood") != "merchant":
        raise LookupError(at)
    bar = dialog.row()
    dialog.menu.label(bar, "Talk before the shop", GOLD).pack(side="left", padx=8)
    dialog.menu.label(dialog.body, "Write shop below a line or an answer to open the shop there. Leave the box empty to open it at once.").pack()
    text = dialog.writer(story.conversation(actor.get("talk", [])), True, places=("merchant",))

    def example():
        if text.get("1.0", "end").strip():
            return dialog.window.bell()
        text.insert("1.0", GOODS)
        dialog.relist()
    dialog.button(bar, "Put in an example", example)
    dialog.button(bar, "Try the talk", lambda: dialog.try_talk(actor, str(actor.get("face", "Automatic"))))
    dialog.button(bar, "Back", lambda: dialog.switch(dialog.placement))

    def store():
        put(actor, "talk", story.parse(text.get("1.0", "end"), True))
    dialog.flush = store


def shift_name(dialog, people):
    if isinstance(people, list):
        return f"{len(people)} kinds of people"
    return dialog.item(people) if people else "Nobody yet"


def who_and_where(dialog, node, make):
    """The two rows of a shift's form: its map, and its people on that map by MAKE(parent, {object: name})."""
    here = node.get("area", dialog.data["area"])
    maps = {n: areaeditmaps.name(dialog.stock.game, n) or f"Map {n}" for n in sorted({*dialog.editor.numbers(), here})}
    made = {}

    def area(parent):
        box = made["area"] = areaeditnames.Pick(parent, maps, here, 30)
        box.bind("<<ComboboxSelected>>", lambda e: made["people"].offer(areanames.people(dialog.stock, int(box.get()))))
        return box

    def people(parent):
        made["people"] = make(parent, areanames.people(dialog.stock, here))
        return made["people"]
    return [("On map", area), ("Who", people)]


def dismissed(dialog, node):
    """Some of the game's own people who leave their map for good once a test holds: a shift with no hours."""
    people = node["object"] if isinstance(node["object"], list) else [node["object"]]
    fields = form(dialog, who_and_where(dialog, node, lambda p, names: areaeditnames.Ticks(
        dialog.menu, p, "Who leaves", names, " ".join(map(str, filter(None, people))), 50, blank="Nobody")))
    read_tests = tests_box(dialog, node)
    dialog.menu.label(dialog.body, "They leave the map for good once the tests hold.").pack()

    def store():
        area, numbers = (field.get() for field in fields)
        numbers = [areas.number(int(n), 1, 32767) for n in numbers.split()]
        tests = read_tests()
        if not numbers or not tests:
            raise ValueError("Choose the people, and write a test for when they go")
        for key in ("if", "unless"):
            node.pop(key, None)
        node.update(object=numbers, area=int(area), **tests)
    dialog.flush = store


def hours_page(dialog, index=0):
    """The game's own people kept to hours: the layout's `shifts`."""
    data = dialog.data

    def rows():
        return data.setdefault("shifts", [])

    def new():
        flag = next(iter(areaeditflags.idle(data)), None)
        if flag is None:
            flag = areaeditflags.make(dialog, areaeditflags.unused(data, "Hours"))
        return {"object": 0, "hours": [6, 18], "flag": flag}
    node = record_page(dialog, "The game's own people by the hour", rows, index, hours_page,
                       lambda row: f"{shift_name(dialog, row['object'])}, map "
                                   f"{areaeditmaps.label(dialog.stock.game, row.get('area', data['area']))}", new)
    if not data["shifts"]:
        del data["shifts"]
    if node is None:
        dialog.menu.label(dialog.body, "None yet. Outside their hours they leave the map or stand elsewhere on it.").pack(pady=20)
        return
    if "hours" not in node:
        dismissed(dialog, node)
        return
    def where():  # (the people's map, as chosen now)
        return int(fields[0].get())
    fields = form(dialog, [
        *who_and_where(dialog, node, lambda p, names: areaeditnames.Pick(p, names, node["object"] or "", 30, "Choose who")),
        ("There from hour, until hour", entry(dialog, " ".join(map(str, node["hours"])), 8)),
        ("Flag kept for this", lambda p: choice(p, list(data.get("flags", {})), node["flag"])),
        ("Counter of those alive", lambda p: choice(p, ["", *data.get("counters", {})], node.get("left", ""))),
        ("Other hours: squares", squares_entry(dialog, squares_text(node.get("away", [])), 30, where)),
        ("Their hours: squares", squares_entry(dialog, squares_text(node.get("at", [])), 30, where))])
    dialog.menu.label(dialog.body, "Everyone of the same kind on that map moves together.").pack()
    dialog.menu.label(dialog.body, "No squares for other hours: off the map. None for their hours: where they stand now.").pack()
    dialog.menu.label(dialog.body, "With a counter, those of a group the party has killed don't come back with the rest.").pack()

    def store():
        area, obj, hours, flag, left, away, at = (field.get() for field in fields)
        hours = list(map(int, hours.split()))
        if len(hours) != 2:
            raise ValueError("Write the hours as 6 18")
        if not obj:
            raise ValueError("Choose who keeps these hours")
        node.update(object=areas.number(int(obj), 1, 32767), area=int(area), hours=hours, flag=flag)
        put(node, "left", left)
        put(node, "away", squares(away))
        put(node, "at", squares(at))
    dialog.flush = store


def flag_names(data):
    """The flags a quest may read: the layout's own, and those another map keeps."""
    return data.get("flags", {}).keys() | data.get("shared", {}).keys()


def quest_words(data, tests):
    """A quest's flags and counters as the page shows them: "Asked, Hides 3". Where a flag is called "Hides 3"
    too, the counter is "Hides >= 3"."""
    def words(test):
        if isinstance(test, str):
            return test
        short = f"{test[0]} {test[1]}"
        return f"{test[0]} >= {test[1]}" if short in flag_names(data) else short
    return ", ".join(map(words, tests))


def quest_tests(data, text):
    """What `quest_words` wrote, read back. A flag's own name may end in a number, and comes first."""
    found, counters = [], data.get("counters", {})
    for words in filter(None, map(str.strip, text.split(","))):
        name, _, least = words.rpartition(" ")
        if name not in counters:
            name = name.removesuffix(">=").rstrip()
        counter = words not in flag_names(data) and name in counters and least.isdigit()
        found.append([name, int(least)] if counter else words)
    return found


def quests_page(dialog, index=0):
    """The map's quests in the Loader's Journal: the layout's `quests`."""
    data = dialog.data

    def rows():
        return data.setdefault("quests", [])
    node = record_page(dialog, "Quests in the Journal", rows, index, quests_page,
                       lambda row: row.get("name") or "New quest", lambda: {"name": ""})
    if not data["quests"]:
        del data["quests"]
    if node is None:
        dialog.menu.label(dialog.body, "None yet. A quest shows on the Loader's Journal tab as its flags are set.").pack(pady=20)
        return
    plain = [("Name", "name", 34), ("Place", "place", 34), ("While open, the Journal says", "told", 60),
             ("Once finished, it says", "ended", 60)]
    held = [("Open once any of these is set", "given"), ("Finished once any of these is set", "done"),
            ("Steps to count", "steps")]
    opened = copy.deepcopy(node)
    shown = {key: quest_words(data, node.get(key, [])) for _, key in held}
    fields = form(dialog, [(label, entry(dialog, node.get(key, ""), width)) for label, key, width in plain] +
                  [(label, entry(dialog, shown[key], 60)) for label, key in held])
    dialog.menu.label(dialog.body, "Flags from the Quest flags page, with commas between: Asked, Ring found.").pack()
    dialog.menu.label(dialog.body, "A counter takes a number after its name: Hides 3 holds from 3 on.").pack()
    dialog.menu.label(dialog.body, "Where a flag is called Hides 3 too, write Hides >= 3 for the counter.").pack()
    dialog.menu.label(dialog.body, "With no flags to open it, the quest shows only once finished. No place: the map's name.").pack()

    def store():
        words = [field.get().strip() for field in fields]
        quest = copy.deepcopy(opened)
        for (_, key, _), text in zip(plain, words):
            put(quest, key, text)
        for (_, key), text in zip(held, words[len(plain):]):
            if text != shown[key].strip():  # (as the page opened, it stays as it was, whatever its flags are called)
                put(quest, key, quest_tests(data, text))
        new = dict.fromkeys(areaeditflags.missing({**data, "quests": [quest]}), {"number": 1, "bit": 0})
        areaquests.compiled({**data, "quests": [quest], "flags": {**data.get("flags", {}), **new}})  # (new ones are made on leaving)
        node.clear()  # (only now: what was refused leaves the quest alone)
        node.update(quest)
    dialog.flush = store


def reveal_fields(dialog, actor):
    """What a disguised figure turns into: its stats once unmasked, and once bound (`reveal-bound`)."""
    bar = dialog.row()
    fields = {}
    for key, label in (("unmasked", "Unmasked"), ("bound", "Bound")):
        dialog.menu.label(bar, label).pack(side="left", padx=6)
        fields[key] = dialog.menu.entry(bar, 30 if key == "unmasked" else 10)
        fields[key].insert(0, stats_text(actor.get(key, {})))
        fields[key].pack(side="left")
    dialog.menu.label(bar, "hp 65, ac 0").pack(side="left", padx=6)

    def store():
        for key, field in fields.items():
            put(actor, key, stats(field.get()))
    return store


def light_field(dialog, actor, bar):
    """What a person carries by night: nothing, or one of arealights' lights."""
    none = "Nothing"
    dialog.menu.label(bar, "Carries a light").pack(side="left", padx=6)
    box = choice(bar, [none, *map(str.capitalize, arealights.KINDS)], actor.get("light", none).capitalize(), 10)
    box.pack(side="left")
    dialog.menu.label(bar, "Shown at night and under a roof").pack(side="left", padx=6)
    return lambda: put(actor, "light", "" if box.get() == none else box.get().lower())


def search_fields(dialog, node):
    """What a search pays, and what it says when it gives nothing."""
    menu = dialog.menu
    bar = dialog.row()
    trapped = tk.BooleanVar(bar, value=node.get("trap", False))
    tk.Checkbutton(bar, text="Trapped", variable=trapped, bg=NIGHT, fg=GOLD, selectcolor=WELL).pack(side="left")
    fields = {}
    for key, label, width in (("skill_xp", "XP for the thief", 7), ("key_xp", "XP for using the key", 7)):
        menu.label(bar, label).pack(side="left", padx=6)
        fields[key] = menu.entry(bar, width)
        fields[key].pack(side="left")
    for key, label in (("pick", "While locked, say"), ("closed", "With nothing to find, say")):
        row = dialog.row()
        menu.label(row, label).pack(side="left", padx=6)
        fields[key] = menu.entry(row, 50)
        fields[key].pack(side="left")
    for key, field in fields.items():
        field.insert(0, str(node.get(key, "")))
    menu.label(dialog.body, "For a lock that a key or a thief can open, fill in While locked, say, and test for "
                            "the key in the box above.").pack()

    def store():
        for key, field in fields.items():
            words = field.get().strip()
            put(node, key, int(words) if words and key.endswith("_xp") else words)
        put(node, "trap", trapped.get() or None)
    return store
