"""The Add window of a script box: every instruction by what it does, with boxes to fill in, and the line it makes.

STEPS is the whole list. The line goes below the one the cursor is on, as if typed there, and can be changed by hand."""
import re
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, NamedTuple, Union

from . import areaeditmaps, areaeditmedia, areaeditnames, areaeditsquares, areanames, areas, areastory, carried, festivals, game, gpl, isles
from .editormenu import GOLD, INK, NIGHT, WELL

THIS = "This creature"
ENDS, NEW = "The talk ends", "They say something new"
HOW = {"Go on only if this is so": "if", "Go on only if this is not so": "unless",
       "One thing if this is so, another if not": "when"}


class Step(NamedTuple):
    title: str
    rows: Union[str, Callable]  # the lines it makes, from its fields' words
    fields: tuple = ()          # (a key, its label, its kind, more for that kind)
    where: str = ""             # the boxes it works in: all of these words are in the box's `places`
    note: str = ""


def both(*groups):
    return ", ".join(filter(None, groups))


GROUP = ("group", "Who", "group")
FIGHTERS = ("group", "Who", "group", "self")
PLACE = (("map", "Which map", "map"), ("at", "Square", "square", "map"))
MESSAGE = ("words", "Words", "text", 240)
STEPS = {
    "Talk": (
        Step("A line they say", "\nLine {words}", (MESSAGE,), "talk", "It goes at the end of the talk. An answer leads to it by its number."),
        Step("An answer for the party", lambda v: f"Answer {v['next']} {'' if v['next'] == 'end' else '  '}{v['words']}",  # (as the games set them out)
             (("words", "The party says", "text", 48), ("next", "Then", "next"), ("new", "What they say then", "text?", 240)), "talk",
             "It goes under the line the cursor is on."),
        Step("Open the shop", "shop", (), "talk merchant"),
        Step("Open the creature's talk", "talk", (), "creature quiet", "Put it last."),
        Step("Open somebody's talk", "talk {group}", (GROUP,), "quiet", "Put it last. The first of the group who has a talk speaks."),
    ),
    "Words and sounds": (
        Step("Show a message", "message {words}", (MESSAGE,)),
        Step("This creature says something", "say {words}", (MESSAGE,), "creature quiet"),
        Step("Somebody who isn't here speaks", "voice {face} {words}", (("face", "Face", "face"), MESSAGE)),
        Step("Play a sound", "sound {n}", (("n", "Sound", "sound"),)),
        Step("Ask the player yes or no", "when ask {words}\n  \nelse\n  \nend", (("words", "Question", "text", 240),), "",
             "Add what happens on yes below when, and on no below else."),
    ),
    "People": (
        Step("Start a fight", lambda v: "fight " + both(v["group"], v["more"]),
             (FIGHTERS, ("more", "And with them", "group?"))),
        Step("Ambush the party", "unless {flag}\nset {flag}\nambush {group}",
             (GROUP, ("flag", "Flag that it has happened", "flag")), "walked",
             "The group stays off the map until then. Place each where it should appear."),
        Step("Bring a group onto the map", "spawn {group} at {at} as {side}",
             (GROUP, ("at", "Squares", "squares"), ("side", "They come as", "choice", {"foes": "foe", "friends": "ally"})), "",
             "Click a square for each of them."),
        Step("Send a group to another map", "send {group} to {map} {at}", (GROUP, *PLACE)),
        Step("This creature walks to a square", "walk {at}", (("at", "Square", "square"),), "creature"),
        Step("This creature leaves the map", "leave", (), "creature"),
        Step("A group leaves the map", "leave {group}", (GROUP,)),
        Step("Show a crowd", "show {group}", (GROUP,), "", "For a group that is only a picture."),
        Step("Hide a crowd", "hide {group}", (GROUP,), "", "For a group that is only a picture."),
        Step("Drop a disguise and fight", lambda v: "reveal " + both(v["group"], v["more"]),
             (FIGHTERS, ("more", "And with them", "group?")), "", "They turn into doppelgangers."),
    ),
    "The party": (
        Step("Give an item", "give {item}", (("item", "Item", "item"),)),
        Step("Take an item", "take {item}", (("item", "Item", "item"),)),
        Step("Give an item, if there is room", "offer {item}\n  \nelse\n  message {words}\nend",
             (("item", "Item", "item"), ("words", "With no room, say", "text", 240)), "talk",
             "Add what happens once it is given below offer."),
        Step("Scatter an item on the ground", "scatter {item}", (("item", "Item", "item"),), "sl"),
        Step("Give ceramic pieces", "money {n}", (("n", "How many", "number", 1, 32767),)),
        Step("Take a payment", "pay {n}", (("n", "Ceramic pieces", "number", 1, 32767),)),
        Step("Give experience", "xp {n}", (("n", "For each of the party", "number", 1, 1000000),)),
        Step("Heal the party for a fee", "heal {n}", (("n", "Ceramic pieces", "number", 1, 32767),), "acting"),
        Step("Hurt the party", "{how} {n}", (("n", "Most hit points lost by each", "number", 1, 100),
                                             ("how", "It can", "choice", {"kill": "hurt", "never kill": "graze"})), "sl"),
        Step("Rest", "rest {n}", (("n", "Hours", "number", 1, 8),)),
        Step("Move the party", "move {map} {at}", PLACE),
    ),
    "The map": (
        Step("Open a door", "open {at}", (("at", "Square", "square"),), "", "One set up as Door on the Placement page."),
        Step("Close a door", "close {at}", (("at", "Square", "square"),), "", "One set up as Door on the Placement page."),
        Step("Open a blocked square", "unblock {at}", (("at", "Square", "square"),)),
        Step("Block a square", "block {at}", (("at", "Square", "square"),)),
        Step("Take a thing away", "remove {at}", (("at", "Square", "square"),), "", "One with a script on the Placement page."),
        Step("Change a thing's picture", "toggle {at}", (("at", "Square", "square"),), "", "One with two pictures, such as a lever. Again changes it back."),
    ),
    "Flags and counters": (
        Step("Set a flag", "set {flag}", (("flag", "Flag", "flag"),), "", "A flag remembers that something has happened."),
        Step("Clear a flag", "clear {flag}", (("flag", "Flag", "flag"),)),
        Step("Add to a counter", "add {counter} {n}", (("counter", "Counter", "counter"), ("n", "How many", "number", 1, 32767))),
        Step("Take from a counter", "sub {counter} {n}", (("counter", "Counter", "counter"), ("n", "How many", "number", 1, 32767))),
        Step("Set a counter", "setcount {counter} {n}", (("counter", "Counter", "counter"), ("n", "To", "number", 0, 32767))),
    ),
}
COMPARE = ("least", "How many", "compare")
TESTS = (
    Step("A flag is set", "{flag}", (("flag", "Flag", "flag"),)),
    Step("The party has an item", "has {item}", (("item", "Item", "item"),)),
    Step("The party has several of an item", "quantity {item} {least} {n}", (("item", "Item", "item"), COMPARE, ("n", "Number", "number", 0, 32767))),
    Step("The party has ceramic pieces", "purse {n}", (("n", "At least", "number", 1, 32767),)),
    Step("A counter has reached a number", "count {counter} {least} {n}", (("counter", "Counter", "counter"), COMPARE, ("n", "Number", "number", 0, 32767))),
    Step("A group has been killed", "dead {group}", (GROUP,)),
    Step("A group is not on the map", "gone {group}", (GROUP,), "", "Killed, gone or not here yet."),
    Step("One of the game's people is here", "here {who}", (("who", "Who", "local"),), "", "Alive and on this map."),
    Step("It is a certain time", "hour {first} {last}", (("first", "From hour", "number", 0, 23), ("last", "Until hour", "number", 0, 23)), "",
         "18 until 6 is the night."),
    Step("It is a festival", "festival {name}", (("name", "Festival", "choice", {"Any": "any", **{k: k for k in festivals.KINDS}}),)),
    Step("By chance", "chance {n}", (("n", "Percent", "number", 1, 100),)),
    Step("Somebody in the party has a class", "member {name}", (("name", "Class", "choice", tuple(game.CREATION_CLASS_NAMES.values())),)),
    Step("Whoever does this has a class", "class {name}", (("name", "Class", "choice", tuple(game.CREATION_CLASS_NAMES.values())),), "acting"),
    Step("Whoever does this is of a race", "race {name}",
         (("name", "Race", "choice", tuple(name.capitalize() for name in game.RACE_NAMES.values())),), "acting"),
    Step("An ability check", "check {ability} {n} {more}", (("ability", "Ability", "choice", gpl.ABILITIES),
         ("n", "At least", "number", 0, 25), ("more", "Bonus to the roll", "number", -20, 20, 0)), "acting",
         "The ability must be that high, and a d20 must not roll over it."),
    Step("A thief's skill works", "skill {name}", (("name", "Skill", "choice", gpl.SKILLS),), "acting"),
    Step("The party stopped a letter", "letter {n}", (("n", "Messenger", "number", 1, 4),), "sl"),
    Step("Something done in Shattered Lands", "past {name}", (("name", "What", "choice", tuple(carried.FACTS)),), "wotr"),
    Step("One of the game's numbers is on", "fact {n}", (("n", "Number", "number", 1, 755),)),
)
ASK = ("how", "What it does", "choice", HOW)


def tested(step):
    """STEP, a test, as the lines that go on by it."""
    def rows(values):
        test = step.rows.format(**values)
        if values["how"] == "when":
            return f"when if {test}\n  \nelse\n  \nend"
        return f"{values['how']} {test}"
    return step._replace(rows=rows, fields=(*step.fields, ASK))


STEPS["Only if"] = tuple(map(tested, TESTS))


def offered(places):
    """What the box with these PLACES can do, {group: its steps}."""
    found = {name: [s for s in steps if set(s.where.split()) <= set(places)] for name, steps in STEPS.items()}
    return {name: steps for name, steps in found.items() if steps}


def made(step, values):
    return step.rows(values) if callable(step.rows) else step.rows.format(**values)


def lines_of(text):
    """The lines of a talk, [(what an answer calls it, its words)]."""
    found = [row.strip().partition(" ")[2] for row in text.splitlines() if row.strip().lower().startswith("line ")]
    return [(words.partition(" ")[0], words.partition(" ")[2]) if words.startswith("@") else (str(n), words) for n, words in enumerate(found, 1)]


def put_in(box, rows, talk=False):
    """Write ROWS below the cursor's line of the text BOX, in step with the block that line is in."""
    key = rows.strip().partition(" ")[0].lower()
    if talk and key == "line":
        text = box.get("1.0", "end").rstrip()
        box.replace("1.0", "end", f"{text}\n\n{rows.strip()}" if text else rows.strip())
        box.mark_set("insert", "end-1c")
    elif talk and key == "answer":
        after = int(box.index("insert").split(".")[0]) + 1
        last = int(box.index("end-1c").split(".")[0])
        rows_now = {n: box.get(f"{n}.0", f"{n}.end") for n in range(1, last + 1)}
        stop = next((n for n in range(after, last + 1) if rows_now[n].strip().lower().startswith("line ")), last + 1)
        while stop > 1 and not rows_now[stop - 1].strip():
            stop -= 1
        box.insert(f"{stop - 1}.end", "\n" + rows.strip())
        box.mark_set("insert", f"{stop}.end")
    else:
        now = box.get("insert linestart", "insert lineend")
        indent = now[:len(now) - len(now.lstrip())]
        if now.strip().partition(" ")[0].lower() in ("when", "offer", "else"):
            indent += "  "
        new = "\n".join(indent + row for row in rows.split("\n"))
        if now.strip():
            line = int(box.index("insert").split(".")[0]) + 1
            box.insert("insert lineend", "\n" + new)
        else:
            line = int(box.index("insert").split(".")[0])
            box.replace("insert linestart", "insert lineend", new)
        # (on the one line, or on the first of a block)
        box.mark_set("insert", f"{line if new.lstrip().startswith(('when', 'offer')) else line + new.count(chr(10))}.end")
    box.see("insert")


class Found(tk.Frame):
    """A box with the button that fills it in."""

    def __init__(self, page, parent, label, find, width=10):
        super().__init__(parent, bg=NIGHT)
        self.entry = page.menu.entry(self, width)
        self.entry.pack(side="left")
        page.menu.button(self, label, lambda: find(page, self.put)).pack(side="left", padx=6)

    def put(self, value):
        self.entry.delete(0, "end")
        self.entry.insert(0, str(value))

    def get(self):
        return self.entry.get()


class Choice(ttk.Combobox):
    """Words to choose from. NAMES: the words alone, or {the words: what the script says}."""

    def __init__(self, parent, names, value=None, width=34, state="readonly"):
        self.names = names if isinstance(names, dict) else {name: name for name in names}
        super().__init__(parent, values=list(self.names), state=state, width=width, height=16)
        self.set(next(iter(self.names), "") if value is None else value)

    def get(self):
        words = super().get()
        return self.names.get(words, words)


class Form:
    """Boxes for FIELDS, rows of (a key, its label, its kind, more for that kind), in `frame`."""

    def __init__(self, page, window, parent, places=(), box=None):
        self.page, self.window, self.places, self.box = page, window, places, box
        self.frame = tk.Frame(parent, bg=NIGHT)
        self.rows, self.fields = (), {}

    def show(self, rows):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.rows, self.fields = rows, {}
        for row, (key, label, kind, *more) in enumerate(rows):
            self.page.menu.label(self.frame, label).grid(row=row, column=0, sticky="w", padx=(0, 10), pady=4)
            self.fields[key] = self.field(self.frame, kind.rstrip("?"), more)
            self.fields[key].grid(row=row, column=1, sticky="w")

    def field(self, parent, kind, more):
        page, data = self.page, self.page.data
        if kind == "text":
            return page.menu.entry(parent, 36)
        if kind == "number":
            entry = page.menu.entry(parent, 8)
            page.menu.explain(entry, f"{more[0]} to {more[1]}")
            entry.insert(0, str(more[2]) if len(more) > 2 else "")
            return entry
        if kind == "choice":
            return Choice(parent, more[0])
        if kind == "compare":
            return Choice(parent, {"at least": ">=", "exactly": "==", "fewer than": "<"})
        if kind == "flag":
            return Choice(parent, sorted({*data.get("flags", {}), *data.get("shared", {})}), "", state="normal")
        if kind == "counter":
            return Choice(parent, sorted(data.get("counters", {})), "", state="normal")
        if kind == "group":
            found = {name: name for name in sorted({a["group"] for a in data.get("actors", []) if a.get("group")})}
            if "self" in more and "creature" in self.places:
                found = {THIS: "self", **found}
            return Choice(parent, found, None if THIS in found else "")
        if kind == "item":
            return areaeditnames.Item(page, parent, self.window, "Item", "")
        if kind == "local":
            return areaeditnames.Pick(parent, areanames.people(page.stock, data["area"]), "", 34, "Choose who")
        if kind == "map":
            numbers = sorted({*page.editor.neighbours(), data["area"]})
            names = {n: areaeditmaps.name(page.stock.game, n) or f"Map {n}" for n in numbers}
            return areaeditnames.Pick(parent, {**names, data["area"]: "This map"}, data["area"], 34)
        if kind in ("square", "squares"):
            there = (lambda: int(self.fields[more[0]].get())) if more else None
            from .areaeditpages import squares, squares_text
            return areaeditsquares.Squares(page, parent, "", 20, kind, squares, squares_text, there)
        if kind == "box":
            from .areaeditpages import lanes, lanes_text
            return areaeditsquares.Squares(page, parent, "", 20, kind, lanes, lanes_text)
        if kind == "sound":
            return Found(page, parent, "Find", areaeditmedia.sounds)
        if kind == "face":
            return Found(page, parent, "Faces", areaeditmedia.faces, 20)
        if kind == "next":
            lines = {f"Line {n}: {words[:40]}".rstrip(": "): n for n, words in lines_of(self.box.get("1.0", "end"))}
            return Choice(parent, {ENDS: "end", NEW: "new", **lines})
        raise ValueError(kind)

    def read(self):
        """The fields' words, each checked. Raises with what is missing."""
        found = {}
        for key, label, kind, *more in self.rows:
            words = found[key] = self.fields[key].get().strip()
            if not words and not kind.endswith("?"):
                raise ValueError({"group": "Choose who. Write a group's name beside its people on the Placement page first.",
                                  "square": "Choose the square on the map.", "box": "Draw the box on the map.", "squares": "Choose the squares on the map.",
                                  "item": "Choose the item with Find."}.get(kind, f"Fill in {label}."))
            if kind.startswith("text") and words:
                areastory.words(words, more[0])
            if kind == "number":
                areas.number(self.whole(words, label, more), *more[:2])
            if kind == "flag" and re.match(r"(Deaths: |Finds )", words):
                raise ValueError("The game keeps that one. Use another name.")
        return found

    @staticmethod
    def whole(words, label, limits):
        if not re.fullmatch(r"[+-]?\d+", words) or not limits[0] <= int(words) <= limits[1]:
            raise ValueError(f"{label}: write a number from {limits[0]} to {limits[1]}.")
        return int(words)


class Add:
    def __init__(self, page, box, places):
        self.page, self.box, self.places, self.step = page, box, places, None
        self.talk = "talk" in places
        menu = page.menu
        self.window, body = menu.dialog(page.window, "Add to the script")
        lists = tk.Frame(body, bg=NIGHT)
        lists.pack()
        self.steps = offered(places)
        self.groups = page.listing(lists, list(self.steps), 20, 13)
        self.names = page.listing(lists, [], 36, 13)
        for listing in self.groups, self.names:
            listing.master.pack(anchor="n")
        side = tk.Frame(lists, bg=NIGHT, width=560, height=300)
        side.pack(side="left", padx=(10, 0), fill="y")
        side.pack_propagate(False)
        self.form = Form(page, self.window, side, places, box)
        self.form.frame.pack(anchor="nw")
        self.note = tk.Label(side, text=" ", bg=NIGHT, fg=INK, font=("Helvetica", -15), wraplength=540, justify="left")
        self.note.pack(anchor="w", pady=(8, 0))
        self.line = tk.Label(side, text=" ", bg=WELL, fg=GOLD, font=("Courier", -14), wraplength=540, justify="left", anchor="w")
        self.line.pack(anchor="w", fill="x", pady=(8, 0))
        bar = tk.Frame(body, bg=NIGHT)
        bar.pack(pady=(10, 0))
        menu.button(bar, "Add", self.add, active=True).pack(side="left", padx=4)
        menu.button(bar, "Cancel", self.window.destroy).pack(side="left", padx=4)
        self.groups.bind("<<ListboxSelect>>", lambda e: self.group())
        self.names.bind("<<ListboxSelect>>", lambda e: self.choose())
        self.window.bind("<Return>", lambda e: self.add())
        self.groups.selection_set(0)
        self.group()
        menu.show(self.window)
        self.timer = None
        self.line.bind("<Destroy>", lambda e: self.window.after_cancel(self.timer))
        self.watch()

    def group(self):
        if self.groups.curselection():
            self.open = list(self.steps.values())[self.groups.curselection()[0]]
            self.names.delete(0, "end")
            self.names.insert("end", *(step.title for step in self.open))
            self.names.selection_set(0)
            self.choose()

    def choose(self):
        if not self.names.curselection():
            return
        self.step = self.open[self.names.curselection()[0]]
        self.form.show(self.step.fields)
        self.note.configure(text=self.step.note or " ")

    def rows(self):
        """What goes in the script, in parts: an answer and the new line it leads to are two."""
        from . import areaeditstory as story
        values = found = self.form.read()
        if found.get("next") == "new" and not found["new"]:
            raise ValueError("Fill in What they say then.")
        if "new" in found and found["new"] and found["next"] != "new":
            raise ValueError(f"Choose {NEW}, or empty What they say then.")
        parts = []
        if values.get("next") == "new":
            values["next"] = str(len(lines_of(self.box.get("1.0", "end"))) + 1)
            parts.append("\nLine " + values["new"])
        parts.insert(0, made(self.step, values))
        for part in parts:
            key = part.strip().partition(" ")[0]
            if key not in ("Line", "Answer"):
                story.parse("\n".join(row for row in part.split("\n") if row.strip()), False)
        return parts

    def watch(self):
        """Show the line as it stands while the boxes are filled in."""
        try:
            words = "\n".join(part.strip("\n") for part in self.rows())
        except (ValueError, KeyError):
            words = " "
        if words != self.line["text"]:
            self.line.configure(text=words)
        self.timer = self.window.after(300, self.watch)

    def add(self):
        try:
            parts = self.rows()
            if self.talk and not parts[0].startswith("\nLine") and not lines_of(self.box.get("1.0", "insert lineend")):
                raise ValueError("Add a line they say first, or click the line this belongs to.")
        except ValueError as error:
            return messagebox.showerror("Add to the script", str(error), parent=self.window)
        for part in parts:
            at = self.box.index("insert")
            put_in(self.box, part, self.talk)
            if part is not parts[0]:
                self.box.mark_set("insert", at)  # (stay with the answer)
        self.window.destroy()
        self.box.focus_set()
        self.box.event_generate("<KeyRelease>")
