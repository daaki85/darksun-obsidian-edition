"""Tk script pages and their line-oriented editing format. JSON keeps structured values."""
import copy
import tkinter as tk
from tkinter import messagebox, ttk

from . import isles, areaart, areas, areastory, dataitems, gpl
from .editormenu import NIGHT, WELL, INK, GOLD, AMBER


def anchor(record, refs=None):
    obj = record[4]
    if isinstance(obj, int):
        obj = (refs or {}).get(abs(obj), abs(obj))
    return [record[0], record[1], obj]


def item_id(value):
    if isinstance(value, dict):
        return f"{value['game']}/{value['object']}"
    return str(value)


def parse(text, talk):
    lines, node = [], None if talk else {}
    for row in text.splitlines():
        if not row.strip():
            continue
        key, _, value = row.strip().partition(" ")
        key, value = key.lower(), value.strip()
        if talk and key == "line":
            node = {"text": value}
            lines.append(node)
        elif node is None:
            raise ValueError("Start with Line followed by the speaker's words.")
        elif talk and key == "answer":
            target, _, reply = value.partition(" ")
            node = {"text": reply}
            if target.lower() != "end":
                node["next"] = int(target)
            lines[-1].setdefault("answers", []).append(node)
        elif key in ("if", "unless"):
            if "if" in node or "unless" in node:
                raise ValueError("Use one condition per line, reply or trigger.")
            node[key] = value
        else:
            if key in ("give", "take") and "/" in value:
                game, obj = value.split("/", 1)
                value = {"game": game.lower(), "object": int(obj)}
            elif key in ("xp", "money", "give", "take"):
                value = int(value)
            elif key == "move":
                value = list(map(int, value.split()))
            elif key in ("reveal", "reveal-ruler") and not value:
                value = "self"
            elif key == "leave" and not value:
                value = True
            elif key not in ("set", "clear", "message", "fight", "reveal", "reveal-ruler"):
                raise ValueError(f"Unknown instruction {row}")
            node.setdefault("actions", []).append({key: value})
    return lines if talk else node


def instructions(node):
    for key in ("if", "unless"):
        if key in node:
            yield key + " " + node[key]
    for action in node.get("actions", []):
        key, value = next(iter(action.items()))
        if key in ("give", "take"):
            value = item_id(value)
        if key == "move":
            value = " ".join(map(str, value))
        yield key if key == "leave" else f"{key} {value}"


def conversation(lines):
    rows = []
    for line in lines:
        rows.extend(["Line " + line["text"], *instructions(line)])
        for answer in line.get("answers", []):
            rows.extend([f"Answer {answer.get('next', 'end')} {answer['text']}", *instructions(answer)])
        rows.append("")
    return "\n".join(rows)


STEPS = {
    0x08: "Hunt", 0x09: "Locate", 0x0c: "Give money", 0x13: "Call step", 0x15: "Return",
    0x18: "Test", 0x19: "Begin", 0x1b: "On sight", 0x21: "Give experience", 0x22: "Run action",
    0x24: "Open shop", 0x25: "Create", 0x31: "End", 0x33: "Find", 0x35: "Start combat",
    0x39: "Give item", 0x3c: "Walk to", 0x3e: "If false skip to", 0x3f: "Otherwise skip to",
    0x40: "Set field", 0x4f: "Say", 0x59: "Check ability", 0x5c: "Take item",
    0x63: "Exit loop at", 0x64: "Repeat from", 0x67: "End condition", 0x6a: "Watch rectangle",
    0x6d: "On use", 0x6e: "On talk", 0x6f: "When idle", 0x80: "Distance",
}
EVENTS = (0x1b, 0x6d, 0x6e, 0x6f)


def describe(term):
    if isinstance(term, str):
        return term
    if isinstance(term, tuple) and term:
        if term[0] == "n":
            return "party" if term[1] == gpl.PARTY else str(term[1])
        if term[0] == "str":
            return repr(term[1])
        if term[0] == "var":
            kind = term[1] & 127
            if kind == 9 and term[2] in (37, 39, 42):
                return {37: "active character", 39: "speaker", 42: "party money"}[term[2]]
            label = {6: "text", 7: "global", 13: "flag", 14: "local"}
            return f"{label.get(kind, f'variable {kind}.')} {term[2]}"
        if term[0] == "expr":
            return " ".join(map(describe, term[1]))
    if isinstance(term, gpl.Op):
        return step(term)
    if isinstance(term, (tuple, list)):
        return " ".join(map(describe, term))
    if isinstance(term, dict):
        return "  ".join(str(k) + " " + describe(v) for k, v in term.items() if v)
    return str(term)


def step(op):
    args = list(map(describe, op.args)) if isinstance(op.args, list) else [describe(op.args)]
    if op.code in EVENTS:
        return f"{STEPS[op.code]} for object {args[2]} run script {args[1]} at step {args[0]}"
    if op.code == 0x6a:
        return f"At {args[0]}, {args[1]} ({args[2]} x {args[3]}) run script {args[5]} at step {args[4]}"
    if op.code == 0x4f:
        if op.args[1] == ("var", 0x86, 2):
            return "Wait for a click"
        if op.args[1] == ("var", 0x86, 3):
            return "Clear text"
        return f"Say {args[1]}"
    if op.code == 0x16:
        return f"Set {args[1]} to {args[0]}"
    if op.code == 0x5e:
        return f"Move {args[0]} to area {args[1]} at {args[2]}, {args[3]}"
    if op.code == 0x48:
        return "Offer answers" + "".join(
            f"\n        {describe(r['text'])}  if {describe(r['if'])}  go to {describe(r['goto'])}"
            for r in op.args[0]['replies'])
    return STEPS.get(op.code, f"Command {op.code:02X}h") + "  " + ", ".join(args)


def stock_steps(stock):
    scripts, fields = gpl.load_scripts(stock.files["GPLDATA.GFF"].read_bytes())
    decoded = {k: gpl.decode(v, fields) for k, v in scripts.items()}
    speakers = {}
    for ops in decoded.values():
        for op in gpl.walk(ops):
            if op.code in EVENTS and all(t[0] == "n" for t in op.args[:3]):
                start, script, obj = (t[1] for t in op.args[:3])
                if ("GPL ", script) in decoded:
                    speakers.setdefault(abs(obj), set()).add((script, start, op.code))
    return decoded, speakers


class StoryDialog:
    def __init__(self, editor, errors):
        self.editor, self.errors = editor, errors
        self.menu, self.stock = editor.menu, editor.stock
        self.data = copy.deepcopy(editor.layout)
        self.window, panel = self.menu.dialog(editor.root, "Area scripts")
        self.tabs = tk.Frame(panel, bg=NIGHT)
        self.tabs.pack()
        self.body = tk.Frame(panel, bg=NIGHT)
        self.body.pack(fill="both", pady=8)
        self.flush = None
        self.taken = areastory.reservations(self.stock.game, editor.path)
        for label, page in (("Placement", self.placement), ("Quest flags", self.flags),
                            ("Triggers", self.triggers), ("Read scripts", self.read)):
            self.button(self.tabs, label, lambda p=page: self.switch(p))
        bottom = tk.Frame(panel, bg=NIGHT)
        bottom.pack()
        self.button(bottom, "Apply", lambda: self.switch(self.apply))
        self.button(bottom, "Cancel", self.window.destroy)
        self.switch(self.placement)

    def button(self, bar, label, command):
        self.menu.button(bar, label, command).pack(side="left", padx=3)

    def row(self):
        bar = tk.Frame(self.body, bg=NIGHT)
        bar.pack(pady=4)
        return bar

    def switch(self, page):
        try:
            if self.flush:
                self.flush()
            if page == self.apply:
                self.apply()
                return
            self.flush = None
            for widget in self.body.winfo_children():
                widget.destroy()
            page()
            self.menu.show(self.window)
        except self.errors as error:
            messagebox.showerror("Check the script", str(error), parent=self.window)

    def apply(self):
        borrowed = areaart.Imports(self.stock)
        region, _ = self.stock.build(self.data, borrowed=borrowed)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, self.data)
        areastory.validate_flags(self.stock, self.data.get("flags", {}), self.taken)
        areastory.compile_story(borrowed, region, chunks)
        if self.editor.layout != self.data:
            self.editor.before()
            self.editor.layout = self.data
            self.editor.commit()
        self.window.destroy()

    @staticmethod
    def listing(parent, values, width=35, height=11):
        frame = tk.Frame(parent, bg=WELL)
        frame.pack(side="left", padx=5)
        box = tk.Listbox(frame, bg=WELL, fg=INK, selectbackground=AMBER, selectforeground=NIGHT,
                         width=width, height=height, font=("Helvetica", -15), exportselection=False)
        scroll = ttk.Scrollbar(frame, command=box.yview)
        box.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        box.pack()
        box.insert("end", *values)
        return box

    def flags(self):
        flags = self.data.setdefault("flags", {})
        available = areastory.pool(self.stock)
        used = {**self.taken, **{n: name for name, n in flags.items()}}
        self.menu.label(self.body, "Saved numbers unused by stock scripts", GOLD).pack()
        self.listing(self.row(), [f"{i}    {used.get(i, 'Free')}" for i in available], 50)
        bar = self.row()
        field = self.menu.entry(bar, 25)
        field.pack(side="left")

        def add():
            name = field.get().strip()
            number = next((n for n in available if n not in used), None)
            if not name or name in flags or number is None:
                return messagebox.showerror("Quest flag", "Use a new name and a free number.", parent=self.window)
            flags[name] = number
            self.switch(self.flags)
        self.button(bar, "Add flag", add)

    def items(self, parent):
        values = []

        def include(stock):
            for kind, n in stock.objects:
                if kind == "RDFF":
                    records, _ = dataitems.records(stock.objects[kind, n])
                    if records and records[0].kind == dataitems.ITEM:
                        values.append(n if stock is self.stock else {"game": stock.game, "object": n})
            values.sort(key=lambda n: self.item(n).partition("   ")[2].casefold())

        include(self.stock)
        frame = tk.Frame(parent, bg=NIGHT)
        frame.pack(side="left")
        search = self.menu.entry(frame, 24)
        search.pack(pady=(0, 2))
        box = self.listing(frame, [], 35, 10)
        shown = []

        def find(event=None):
            needle = search.get().lower().strip()
            shown[:] = [n for n in values if needle in self.item(n).lower()]
            box.delete(0, "end")
            box.insert("end", *(self.item(n) for n in shown))
        def more():
            try:
                other = self.editor.other_game()
                if other:
                    include(other)
                    button.destroy()
                    find()
            except self.errors as error:
                messagebox.showerror("Cannot open items", str(error), parent=self.window)

        try:
            other = self.stock.other
        except (OSError, ValueError):
            button = self.menu.button(frame, "Add " + self.stock.other_game.upper() + " items", more)
            button.pack()
        else:
            include(other)
        search.bind("<KeyRelease>", find)
        find()
        return box, shown

    def item(self, n):
        stock, obj = (self.stock.other, n["object"]) if isinstance(n, dict) else (self.stock, n)
        return f"{item_id(n)}   {stock.names.get(obj, 'Item')}"

    def loot(self, actor):
        self.menu.label(self.body, "Game items                            Contents", GOLD).pack()
        lists = self.row()
        source, ids = self.items(lists)
        loot = actor.setdefault("loot", [])
        contents = self.listing(lists, [self.item(n) for n in loot])

        def add():
            for i in source.curselection():
                loot.append(ids[i])
                contents.insert("end", self.item(ids[i]))

        def remove():
            for i in contents.curselection():
                loot.pop(i)
                contents.delete(i)
        bar = self.row()
        self.button(bar, "Add item", add)
        self.button(bar, "Remove item", remove)
        source.bind("<Double-Button-1>", lambda e: add())

    def placement(self):
        if self.editor.selected is None:
            self.menu.label(self.body, "Select a placed object on the map to edit it.").pack(pady=25)
            return
        placement = self.editor.placed[self.editor.selected]
        at = anchor(placement, self.editor.borrowed.refs)
        number = abs(placement[4])
        self.menu.label(self.body, self.editor.description(number), GOLD).pack()
        actors = self.data.setdefault("actors", [])
        actor = next((a for a in actors if a["at"] == at), None)
        record = self.editor.borrowed.chunks.get(("RDFF", number)) or self.stock.objects.get(("RDFF", number))
        kind = dataitems.records(record)[0][0].kind if record else None
        if kind not in (1, 2):
            self.menu.label(self.body, "Choose a creature or a container.").pack()
            return

        def change(value):
            if actor:
                actors.remove(actor)
            if value:
                new = {"at": at}
                if value != "loot":
                    new["mood"] = value
                    if actor and actor.get("group"):
                        new["group"] = actor["group"]
                actors.append(new)
            self.flush = None
            self.switch(self.placement)

        bar = self.row()
        for label, value in ([("Choose loot", "loot")] if kind == 1 else
                             [("Peaceful", "peaceful"), ("Talk", "talk"), ("Attack on sight", "hostile")]):
            if actor and (value == actor.get("mood") or (value == "loot" and "loot" in actor)):
                self.menu.label(bar, label, AMBER).pack(side="left", padx=8)
            else:
                self.button(bar, label, lambda v=value: change(v))
        self.button(bar, "Restore stock", lambda: change(None))
        if not actor:
            return
        if kind == 1:
            return self.loot(actor)
        bar = self.row()
        self.menu.label(bar, "Group").pack(side="left", padx=8)
        group = self.menu.entry(bar, 25)
        group.pack(side="left")
        group.insert(0, actor.get("group", ""))
        if actor["mood"] == "talk":
            self.menu.label(bar, "Face").pack(side="left", padx=6)
            choices = ["Automatic", *isles.FACES]
            if self.stock.game == "sl":
                choices.extend(["34", "89", "90", "111"])
            face = ttk.Combobox(bar, values=choices, state="readonly", width=14)
            face.set(str(actor.get("face", "Automatic")))
            face.pack(side="left")
            text = self.writer(conversation(actor["talk"]) if "talk" in actor else
                               "Line Can you help?\nAnswer 2 Yes.\nAnswer end No.\n\nLine Thank you!", True)

        def store():
            actor.pop("group", None)
            if group.get().strip():
                actor["group"] = group.get().strip()
            if actor["mood"] == "talk":
                selected = face.get()
                actor.pop("face", None)
                if selected != "Automatic":
                    actor["face"] = int(selected) if selected.isdigit() else selected
                actor["talk"] = parse(text.get("1.0", "end"), True)
        self.flush = store

    def writer(self, initial, talk):
        hint = ("Line text   /   Answer 2 text   /   Answer end text   /   fight self   /   reveal self   /   reveal-ruler self   /   leave" if talk else
                "message text   /   move area column row   /   fight group   /   reveal group")
        for line in (hint, "if name   /   unless name   /   set name   /   clear name   /   xp 50   /   money 10"):
            tk.Label(self.body, text=line, bg=NIGHT, fg=INK).pack()
        bar = self.row()
        text = tk.Text(bar, width=55, height=12, wrap="word", bg=WELL, fg=GOLD, insertbackground=INK)
        text.pack(side="left")
        text.insert("1.0", initial)
        if talk:
            items, ids = self.items(bar)
            bar = self.row()

            def insert(key):
                for i in items.curselection():
                    text.insert("insert lineend", f"\n{key} {item_id(ids[i])}")
                    text.focus_set()
            self.menu.label(bar, "Add below current line").pack(side="left")
            self.button(bar, "Give item", lambda: insert("give"))
            self.button(bar, "Take item", lambda: insert("take"))
        return text

    def triggers(self, index=0):
        rows = self.data.setdefault("triggers", [])

        def add():
            x = min(areas.COLS-2, max(0, self.editor.map.canvasx(40)//(16*self.editor.zoom)))
            y = min(areas.ROWS-2, max(0, self.editor.map.canvasy(60)//(16*self.editor.zoom)))
            rows.append({"rect": [int(x), int(y), 2, 2], "actions": [{"message": "Welcome."}]})
            self.flush = None
            self.switch(lambda: self.triggers(len(rows)-1))

        def remove():
            rows.pop(index)
            self.flush = None
            self.switch(self.triggers)
        bar = self.row()
        self.button(bar, "New trigger", lambda: self.switch(add))
        if not rows:
            return
        choice = ttk.Combobox(bar, values=[f"Trigger {i+1}" for i in range(len(rows))], state="readonly")
        choice.current(index)
        choice.pack(side="left")
        choice.bind("<<ComboboxSelected>>", lambda e: select(choice.current()))

        def select(i):
            choice.current(index)
            self.switch(lambda: self.triggers(i))
        self.button(bar, "Remove", remove)
        node = rows[index]
        bar = self.row()
        self.menu.label(bar, "Column row width height").pack(side="left", padx=5)
        coords = self.menu.entry(bar, 18)
        coords.insert(0, " ".join(map(str, node["rect"])))
        coords.pack(side="left")
        text = self.writer("\n".join(instructions(node)), False)

        def store():
            rows[index] = dict(parse(text.get("1.0", "end"), False), rect=list(map(int, coords.get().split())))
        self.flush = store

    def read(self):
        decoded, speakers = stock_steps(self.stock)
        choices = {f"Area {n}": ("MAS ", n, 0) for k, n in sorted(decoded) if k == "MAS "}
        for n, links in sorted(speakers.items()):
            for script, start, code in sorted(links):
                choices[f"{self.item(n)}  {STEPS[code]} ({script}, {start})"] = ("GPL ", script, start)
        choices.update({f"Script {n}": (k, n, 0) for k, n in sorted(decoded) if k == "GPL "})
        row = self.row()
        box = self.listing(row, choices, 32, 19)
        text = tk.Text(row, width=60, height=24, bg=WELL, fg=INK, wrap="word")
        scroll = ttk.Scrollbar(row, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        text.pack(side="left")
        scroll.pack(side="left", fill="y")

        def show(event=None):
            if box.curselection():
                kind, n, start = choices[box.get(box.curselection()[0])]
                text.configure(state="normal")
                text.delete("1.0", "end")
                for op in decoded[kind, n]:
                    if op.at == start:
                        text.mark_set("entry", "end-1c")
                        text.mark_gravity("entry", "left")
                    text.insert("end", f"{op.at:5}   {step(op)}\n")
                if "entry" in text.mark_names():
                    text.yview("entry")
                    text.mark_unset("entry")
                text.configure(state="disabled")
        box.bind("<<ListboxSelect>>", show)
        box.selection_set(0)
        show()
