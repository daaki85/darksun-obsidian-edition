"""Tk script pages and their line-oriented editing format. JSON keeps structured values."""
import contextlib
import copy
import functools
import re
import struct
import tkinter as tk
from tkinter import messagebox, ttk

from . import areaeditmaps, areaeditmedia, areaeditnames, areanames, areaeditpages, areaeditpicker, areaeditsheet, areaeditsquares, areaeditstock, areaitems, areasounds, isles, islesart, areaart, areas, areastory, dataitems, gpl, ssiart
from .areaeditsteps import Steps, keys, writes
from .areas import anchor
from .editormenu import Page, NIGHT, WELL, INK, GOLD, AMBER


def item_id(value):
    if isinstance(value, dict):
        if "item" in value:
            return "@" + value["item"]
        if "gift" in value:
            return "gift " + value["gift"]
        if "made" in value:
            return "mod/" + value["made"]
        if "brought" in value:
            ref = value["brought"]
            return "brought " + (f"{ref['area']}/{ref['item']}" if isinstance(ref, dict) else str(ref))
        return f"{value['game']}/{value['object']}"
    return str(value)


def parse_item(value):
    if value.startswith("@"):
        return {"item": value[1:]}
    if value.lower().startswith("mod/"):
        return {"made": value[4:]}
    if value.startswith("gift "):
        return {"gift": value[5:]}
    if value.lower().startswith("brought "):
        area, _, name = value[8:].strip().rpartition("/")
        return {"brought": {"area": int(area), "item": name} if area else int(name)}
    if "/" in value:
        game, obj = value.split("/", 1)
        return {"game": game.lower(), "object": int(obj)}
    return int(value)


def parse_test(value):
    key, _, arg = value.partition(" ")
    key = key.lower()
    if key == "flag":
        return arg
    if key == "has":
        return {key: parse_item(arg)}
    if key in ("chance", "purse", "fact", "here", "letter"):
        return {key: int(arg)}
    if key == "hour":
        first, last = arg.split()
        return {key: [int(first), int(last)]}
    if key in ("race", "class", "member", "dead", "gone", "skill", "festival", "past"):
        return {key: arg}
    if key == "check":
        ability, limit, *extra = arg.split()
        if len(extra) > 1:
            raise ValueError("Use check STR 15 or check STR 15 +2")
        return {key: [ability.upper(), int(limit), int(extra[0]) if extra else 0]}
    if key in ("count", "quantity"):
        name, op, target = arg.rsplit(None, 2)
        if key == "quantity" or name.startswith("@"):
            return {"quantity": [parse_item(name), op, int(target)]}
        return {key: [name, op, int(target)]}
    return value


def parse_group(key, value):
    """The figures of "spawn Name at X Y, X Y as foe" and "send Name to AREA X Y"."""
    if key == "send":
        name, _, to = value.rpartition(" to ")
        if not name.strip() or len(to.split()) != 3:
            raise ValueError("Write send Name to AREA X Y")
        return {"group": name.strip(), "to": list(map(int, to.split()))}
    name, _, places = value.rpartition(" at ")
    places, _, side = places.partition(" as ")
    pairs = [place.split() for place in places.split(",")]
    if not name.strip() or any(len(pair) != 2 for pair in pairs):
        raise ValueError("Write spawn Name at X Y, X Y with two numbers for each square")
    spec = {"group": name.strip(), "at": [list(map(int, pair)) for pair in pairs]}
    return {**spec, "side": side.strip().lower()} if side else spec


def group_text(key, value):
    if key == "send":
        return f"{value['group']} to {' '.join(map(str, value['to']))}"
    side = f" as {value['side']}" if "side" in value else ""
    return f"{value['group']} at {', '.join(f'{x} {y}' for x, y in value['at'])}{side}"


def test_text(test):
    if isinstance(test, str):
        # Preserve old flag names beginning with a newly reserved word.
        key = test.partition(" ")[0].lower()
        if key in ("flag", "has", "count", "quantity", "check", "chance", "purse", "race", "class", "member", "dead", "gone",
                   "skill", "hour", "fact", "festival", "here", "letter", "past"):
            return "flag " + test
        return test
    key, value = next(iter(test.items()))
    if key == "has":
        value = item_id(value)
    if key == "quantity":
        ref, comparison, count = value
        # (count 1011 would ask for a counter of that name)
        word = "count" if item_id(ref).startswith("@") else key
        return f"{word} {item_id(ref)} {comparison} {count}"
    if key in ("count", "hour"):
        value = " ".join(map(str, value))
    if key == "check":
        ability, limit, bonus = value
        value = f"{ability} {limit}" + (f" {bonus:+}" if bonus else "")
    return f"{key} {value}"


def parse_condition(key, value):
    """The test of an if or unless line. One left empty couldn't be shown again."""
    test = parse_test(value)
    if not test:
        raise ValueError(f"Write a test after {key}, such as {key} Told.")
    return test


def parse(text, talk):
    lines, node = [], None if talk else {}
    # Open when blocks: [branch, its actions list]. Rows go to the innermost one.
    blocks = []
    for row in text.splitlines():
        if not row.strip():
            continue
        key, _, value = row.strip().partition(" ")
        key, value = key.lower(), value.strip()
        if key in ("line", "answer") and blocks:
            raise ValueError("Close each when and offer with end before the next line or answer.")
        if talk and key == "line":
            node = {"text": value}
            if value.startswith("@"):
                name, _, words = value.partition(" ")
                node = {"id": name[1:]} | ({"text": words.strip()} if words.strip() else {})  # (none: only opens a shop)
            lines.append(node)
        elif node is None:
            raise ValueError("Start with Line followed by the speaker's words.")
        elif key == "when":
            branch = {}
            target = blocks[-1][1] if blocks else node.setdefault("actions", [])
            target.append({"when": branch})
            branch["actions"] = []
            blocks.append([branch, branch["actions"]])
            if value.lower().startswith("ask "):
                branch["ask"] = value[4:].strip()
            elif value:
                negate, _, rest = value.partition(" ")
                if negate.lower() not in ("if", "unless") or not rest:
                    raise ValueError("Write when if TEST, when unless TEST or when ask QUESTION.")
                branch[negate.lower()] = parse_condition(negate.lower(), rest)
        elif key == "offer":
            branch = {"give": [parse_item(thing.strip()) for thing in value.split(",") if thing.strip()], "actions": []}
            (blocks[-1][1] if blocks else node.setdefault("actions", [])).append({"offer": branch})
            blocks.append([branch, branch["actions"]])
        elif key == "else" and not value:
            if not blocks or "else" in blocks[-1][0]:
                raise ValueError("Use else once, inside a when or offer block.")
            blocks[-1][0]["else"] = blocks[-1][1] = []
        elif key == "end" and not value:
            if not blocks:
                raise ValueError("End closes a when or offer block.")
            branch = blocks.pop()[0]
            if "give" not in branch and ("ask" in branch) == ("if" in branch or "unless" in branch):
                raise ValueError("Give each when block an if or unless test, or a question to ask, and not both.")
            if not branch["actions"]:
                del branch["actions"]
        elif blocks and key in ("if", "unless"):
            branch = blocks[-1][0]
            if "give" in branch:
                raise ValueError("An offer has no tests. Put a test on the line or the answer.")
            if "else" in branch:
                raise ValueError("Put a when block's tests before its else.")
            test = parse_condition(key, value)
            if key in branch:
                previous = branch[key]
                branch[key] = (previous if isinstance(previous, list) else [previous]) + [test]
            else:
                branch[key] = test
        elif talk and key == "answer":
            target, _, reply = value.partition(" ")
            node = {"text": reply}
            if target.lower() != "end":
                node["next"] = target[1:] if target.startswith("@") else int(target)
            lines[-1].setdefault("answers", []).append(node)
        elif key == "missable" and not value and not talk and not blocks:
            node["missable"] = True
        elif key in ("if", "unless"):
            test = parse_condition(key, value)
            if key in node:
                previous = node[key]
                node[key] = (previous if isinstance(previous, list) else [previous]) + [test]
            else:
                node[key] = test
        else:
            if key == "gift":
                key, value = "give", {"gift": value}
            elif key in ("give", "take"):
                value = parse_item(value)
            elif key in ("add", "sub", "setcount"):
                name, amount = value.rsplit(None, 1)
                value = [name, int(amount)]
            elif key in ("xp", "money", "heal", "pay", "sound", "anew"):
                value = int(value)
            elif key in ("move", "walk", "open", "close", "remove", "toggle", "unblock", "block"):
                value = list(map(int, value.split()))
            elif key in ("spawn", "send"):
                value = parse_group(key, value)
            elif key == "scatter":
                value = [parse_item(thing.strip()) for thing in value.split(",") if thing.strip()]
            elif key in areastory.REVEALS and not value:
                value = "self"
            elif key in ("fight", *areastory.REVEALS) and "," in value:
                # reveal self, Hall masks: the speaker and a group change together (or fight).
                value = [name.strip() for name in value.split(",") if name.strip()]
            elif key in ("rest", "leave", "talk", "shop") and not value:
                value = True
            elif key in ("rest", "hurt", "graze"):
                value = int(value)  # the hours, when not the usual eight, or the most points
            elif key == "voice":
                face, _, said = value.partition(" ")
                value = {"face": face if face in isles.FACES else int(face), "text": said}
            elif key not in ("set", "clear", "message", "say", "fight", "ambush", *areastory.REVEALS, "leave", "talk",
                             "show", "hide"):
                raise ValueError(f"Unknown instruction {row}")
            (blocks[-1][1] if blocks else node.setdefault("actions", [])).append({key: value})
    if blocks:
        raise ValueError("Close each when and offer block with end.")
    return lines if talk else node


def instructions(node, indent=""):
    if node.get("missable"):
        yield indent + "missable"
    for negate, test in areastory.conditions(node):
        yield indent + ("unless " if negate else "if ") + test_text(test)
    yield from steps(node.get("actions", []), indent)


def steps(actions, indent=""):
    for action in actions:
        key, value = next(iter(action.items()))
        if key in ("when", "offer"):
            tests = list(areastory.conditions(value))
            if key == "offer":
                yield indent + "offer " + ", ".join(str(item_id(thing)) for thing in value["give"])
            elif "ask" in value:
                yield indent + "when ask " + value["ask"]
            else:
                negate, first = tests[0]
                yield indent + "when " + ("unless " if negate else "if ") + test_text(first)
            for negate, test in tests[1:]:
                yield indent + "  " + ("unless " if negate else "if ") + test_text(test)
            yield from steps(value.get("actions", []), indent + "  ")
            if value.get("else"):
                yield indent + "else"
                yield from steps(value["else"], indent + "  ")
            yield indent + "end"
            continue
        if key == "give" and isinstance(value, dict) and "gift" in value:
            yield indent + "gift " + value["gift"]
            continue
        if key in ("give", "take"):
            value = item_id(value)
        if key in ("move", "walk", "open", "close", "remove", "toggle", "unblock", "block",
                   "add", "sub", "setcount"):
            value = " ".join(map(str, value))
        elif key in ("spawn", "send"):
            value = group_text(key, value)
        elif key == "voice":
            value = f"{value['face']} {value['text']}"
        elif key == "scatter":
            value = ", ".join(str(item_id(thing)) for thing in value)
        elif key in ("fight", *areastory.REVEALS) and isinstance(value, list):
            value = ", ".join(value) + "," * (len(value) == 1)  # (a list still: only its first is the ruler)
        yield indent + (key if value is True else f"{key} {value}")


def conversation(lines):
    rows = []
    for line in lines:
        name = f"@{line['id']} " if "id" in line else ""
        rows.extend([f"Line {name}{line.get('text', '')}".rstrip(), *instructions(line)])
        for answer in line.get("answers", []):
            target = answer.get("next", "end")
            if isinstance(target, str) and "next" in answer:
                target = "@" + target
            rows.extend([f"Answer {target} {answer['text']}", *instructions(answer)])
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


REACTIONS = {"sight": "First sight", "attacked": "When attacked", "caught": "Catching a thief", "killed": "When killed"}


SAMPLE = parse("Line Can you help?\nAnswer 2 Yes.\nAnswer end No.\n\nLine Thank you!", True)
HEALER = parse("Line Shall I heal your party for 25 ceramics?\nAnswer end Yes.\nheal 25\nAnswer end No.", True)


CHOICES = {"use": "Search once", "exposed": "Exposed camp", "rest": "Safe camp", "loot": "Choose loot",
           "hostile": "Attack on sight", **{key: key.capitalize() for key in ("switch", "water", "door", "peaceful", "talk", "merchant")}}


def role(actor):
    """What the Placement page's buttons made of ACTOR."""
    if "mood" in actor:
        return actor["mood"]
    if areastory.speaking(actor):
        return "talk"
    return "exposed" if actor.get("rest") == "exposed" else next(
        (key for key in ("rest", "use", "switch", "door", "water") if key in actor), "loot")


# The items page's rules chosen by name. A power is the stock's (areanames.powers), a class a bit.
RULE_NAMES = {"material": areanames.MATERIALS, "slot": areanames.SLOTS, "power": {}, "classes": {}}
PLAIN = SAMPLE, HEALER, {"actions": [{"message": "You search."}]}  # what a choice on the Placement page starts with
STONE = "#6d6590"  # the other maps' part of the story memory's bar


def new_trigger(rect):
    return {"rect": rect, "actions": [{"message": "Welcome."}]}


def holders(data):
    """Every dict and list in DATA, each with what it holds now."""
    found = [data]
    for each in found:
        found += [v for v in (each.values() if isinstance(each, dict) else each) if isinstance(v, (dict, list))]
    return [(each, each.copy()) for each in found]


def put_back(held):
    """Undo what was done to the data since `holders`, in the same dicts and lists: the open page writes to those."""
    for each, was in held:
        each.clear()
        each.update(was) if isinstance(each, dict) else each.extend(was)


def plain(words):
    """WORDS with nothing left of how they are set out: spaces, commas, capitals, leading zeros, the order of lines."""
    return sorted(w.lstrip("0") or "0" if w.isdigit() else w for w in re.split(r"[\s,]+", str(words).casefold()) if w)


@contextlib.contextmanager
def saying(box, words):
    """BOX answers WORDS to whoever reads it. A box typed in keeps its cursor, and what it shows."""
    if isinstance(box, (ttk.Combobox, tk.Checkbutton)):
        now, say = ((box.get(), box.set) if isinstance(box, ttk.Combobox) else
                    (box.getvar(str(box["variable"])), lambda value: box.setvar(str(box["variable"]), value)))
        say(words)
        try:
            yield
        finally:
            say(now)
    else:
        box.get = lambda *where: words
        try:
            yield
        finally:
            del box.get


def numbers_named(page, row):
    """What the numbers in a script's line ROW stand for, such as `62 is The Dry Well`: maps, items, sounds and faces."""
    words = row.split()
    key = words[0].lower() if words else ""
    if key == "when":
        words = words[1:]
        key = words[0].lower() if words else ""
    rest = " ".join(words[1:])
    found = []

    def area(n):
        here = page.data.get("name") if int(n) == page.data["area"] else None  # (this map may not be saved yet)
        found.append((n, here or areaeditmaps.name(page.stock.game, int(n)) or "a map with no name"))

    def thing(text):
        _, _, name = page.item(parse_item(text)).partition("   ")
        if not text.startswith("gift "):
            found.append((text, name))
    try:
        if key == "move":
            area(words[1])
        elif key == "send":
            area(rest.rpartition(" to ")[2].split()[0])
        elif key in ("give", "take"):
            thing(rest)
        elif key in ("offer", "scatter"):
            for text in rest.split(","):
                thing(text.strip())
        elif key in ("if", "unless") and words[1].lower() == "has":
            thing(" ".join(words[2:]))
        elif key in ("if", "unless") and words[1].lower() == "quantity":
            thing(words[2])
        elif key == "sound":
            found.append((words[1], page.heard.get(int(words[1]), ["in no script or spell"])[0]))
        elif key == "voice" and words[1].isdigit():
            found.append((words[1], page.faces.get(int(words[1]), "a face never used")))
    except (ValueError, KeyError, IndexError, OSError, TypeError):
        pass  # (a line half written, or a number nothing has: Check area says so)
    return "   ".join(f"{n} is {name}" for n, name in found)


class StoryDialog:
    GAUGE = 760  # How wide the story memory's bar is.

    def __init__(self, editor, errors, page="Placement", drawn=None):
        """DRAWN: the box of a trigger just drawn. Its page opens, and Apply puts it on the map."""
        self.editor, self.errors, self.drawn = editor, errors, drawn
        self.menu, self.stock = editor.menu, editor.stock
        self.data = copy.deepcopy(editor.layout)
        if drawn:
            self.data.setdefault("triggers", []).append(new_trigger(drawn))
        self.window, panel = self.menu.dialog(editor.root, "Area scripts")
        tabs = [tk.Frame(panel, bg=NIGHT) for _ in range(2)]
        for bar in tabs:
            bar.pack(pady=2)
        self.gauge = tk.Canvas(panel, bg=NIGHT, highlightthickness=0, width=self.GAUGE, height=40)
        self.gauge.pack(pady=(4, 0))
        bottom = tk.Frame(panel, bg=NIGHT)
        bottom.pack(side="bottom")  # (before the page, so that a small screen cuts the page and never these)
        self.page = Page(self.window, panel)
        self.body = self.page.body
        self.flush = self.known = None
        self.opened = {}
        self.taken = areastory.reservations(self.stock.game, editor.path)
        self.tabs, named = {}, {}
        for bar, pages in zip(tabs, ((
                ("Placement", self.placement), ("Items", self.definitions), ("Quest flags", self.flags),
                ("Triggers", self.triggers), ("Rest", self.rest)), (
                ("This map", lambda: areaeditpages.map_page(self)), ("Visits", lambda: areaeditpages.visits_page(self)),
                ("Nightfall", lambda: areaeditpages.nightfall_page(self)),
                ("Hours", lambda: areaeditpages.hours_page(self)), ("Quests", lambda: areaeditpages.quests_page(self)),
                ("Original scenes", lambda: areaeditstock.page(self)), ("Read scripts", self.read)))):
            for label, tab in pages:
                named[label] = tab
                self.tabs[tab] = self.button(bar, label, lambda p=tab: self.open_tab(p))
        self.button(bottom, "Check area", lambda: editor.check_area(self))
        self.button(bottom, "Undo", self.undo)
        self.button(bottom, "Redo", self.redo)
        self.button(bottom, "Apply", lambda: self.switch(self.apply))
        self.button(bottom, "Cancel", self.close)
        self.window.bind("<Escape>", lambda e: self.close())
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        keys(self.window, self.undo, self.redo)
        self.settled, self.steps = copy.deepcopy(self.data), Steps()
        self.start = copy.deepcopy(self.data)  # what closing would go back to
        self.shown = None  # the page on the screen, the placement selected then and the button it is under
        self.tab = None
        self.put_by = {}  # {(a placement, what it did): its actor}, for changing back
        self.open_tab(named[page])
        if drawn:
            self.switch(lambda: self.triggers(len(self.data["triggers"]) - 1))

    @functools.cached_property
    def heard(self):
        return areasounds.heard(self.stock)

    @functools.cached_property
    def faces(self):
        return {n: who for n, who, _ in areaeditmedia.face_rows(self.stock)}

    def button(self, bar, label, command):
        button = self.menu.button(bar, label, command)
        button.pack(side="left", padx=3)
        return button

    def row(self):
        bar = tk.Frame(self.body, bg=NIGHT)
        bar.pack(pady=4)
        return bar

    def open_tab(self, page):
        self.switch(page, page)

    def switch(self, page, tab=None):
        try:
            self.kept()
            if page == self.apply:
                self.apply()
                return
            self.changed()
            self.show(page, tab or self.tab)
        except self.errors as error:
            messagebox.showerror("Check the script", str(error), parent=self.window)

    def show(self, page, tab):
        if tab != self.tab:
            for each, button in self.tabs.items():
                if each in (tab, self.tab):
                    self.menu.mark(button, each == tab)
            self.tab = tab
        before = copy.deepcopy(self.data)
        for widget in self.body.winfo_children():
            widget.destroy()
        self.flush = lambda: None  # (a page with boxes sets its own; without one, `kept` lets nothing typed pass)
        try:
            page()
        except Exception:
            self.flush = None  # (half a page has nothing to keep)
            raise
        self.settle(before)
        self.opened = self.known = self.typed()  # as the page opened, and as the data has it
        self.shown = page, self.editor.selected, tab
        self.measure()
        self.page.fit()
        self.menu.show(self.window)

    def undo(self):
        self.travel(self.steps.back)

    def redo(self):
        self.travel(self.steps.on)

    def travel(self, way):
        """Undo or Redo here. What was done on the open page since it opened is a step too."""
        try:
            self.kept()
        except self.errors as error:
            return messagebox.showerror("Check the script", str(error), parent=self.window)
        self.changed()
        found = way(self.data, self.shown)
        if not found:
            return self.window.bell()
        self.data, (page, selected, tab) = found
        self.settled = copy.deepcopy(self.data)
        if selected != self.editor.selected:
            self.editor.select(selected)
        try:
            self.show(page, tab)
        except (LookupError, tk.TclError):  # (a page of something that isn't there at this step)
            self.show(tab, tab)

    def note(self):
        """Something changed without a new page: a step of its own."""
        try:
            self.kept()
        except self.errors:
            pass  # (what it can't read back it says when the page is left)
        self.changed()

    def settle(self, before):
        """Take the page as it opens for unchanged. Reading one back can write the same thing another way. BEFORE: the
        data before the page opened. What only opening it changed isn't a change to close over either."""
        held = holders(self.data)
        try:
            if self.flush:
                self.flush()
        except self.errors:
            put_back(held)  # (nobody typed that: it stays as the file has it)
        for key in before.keys() | self.data.keys():
            if (before.get(key) or None) == (self.start.get(key) or None):
                self.start.pop(key, None)
                if key in self.data:
                    self.start[key] = copy.deepcopy(self.data[key])
        self.settled = copy.deepcopy(self.data)

    def typed(self):
        """What each of the page's boxes says now. Those marked `only_finds` search a list and hold nothing to keep."""
        found = [self.body]
        for widget in found:
            found += widget.winfo_children()
        return {w: w.get("1.0", "end") if isinstance(w, tk.Text) else w.get() if isinstance(w, tk.Entry) else
                w.getboolean(w.getvar(str(w["variable"]))) for w in found if isinstance(w, (tk.Text, tk.Entry, tk.Checkbutton)) and
                not hasattr(w, "only_finds") and not (isinstance(w, tk.Text) and w["state"] == "disabled")}

    def kept(self):
        """Read the page back, before anything takes it away: every way off a page, and every button that clears or
        replaces something on it, goes through here. Raises where the page can't be read, or where a box says something
        new that the page has no use for, and the data is then as it was. An untouched page has nothing to say.

        A box is of use if the data would be different with that box as it opened. So no page needs to know which of
        its boxes the others switch off, and a new page is watched from its first day."""
        if not self.flush:
            return  # (its button has dealt with the page)
        now = self.typed()
        if now == self.known:
            return
        new = [box for box, words in now.items() if words != self.opened.get(box)]
        held = holders(self.data)
        try:
            self.flush()
            made, after = copy.deepcopy(self.data), holders(self.data)

            def matters(box, words):
                put_back(held)
                with saying(box, words):
                    try:
                        self.flush()
                    except self.errors:
                        return True
                return self.data != made
            for box in new:
                was = self.opened.get(box, "")
                # (another way to write the same instructions changes nothing either, but without them something would)
                if plain(was) != plain(now[box]) and not matters(box, was) and not (
                        isinstance(box, tk.Text) and matters(box, "\n")):
                    box.focus_set()
                    raise ValueError(self.unused(box, was, now[box]))
            put_back(after)
            self.known = now
        except Exception:
            put_back(held)
            raise

    @staticmethod
    def unused(box, was, now):
        if isinstance(box, tk.Checkbutton):
            return f"{box['text']} does nothing as this page stands. Set it back, or change what it goes with."
        if isinstance(box, tk.Text):
            return "What you wrote in the big box isn't used as this page stands. Put it back as it was, or change what it goes with."
        return (f'"{now.strip()}" isn\'t used as this page stands. ' if now.strip() else "The box you emptied isn't used as this page stands. ") + (
            f'Put "{was}" back there, or change what it goes with.' if was.strip() else "Empty that box, or change what it goes with.")

    def lets_go(self):
        """A button is about to clear this page, or take away what it is about. What was typed becomes a step first, for
        Undo to bring back. What can't be read back yet, or waits for Keep item, is asked about: False if it stays.
        Every button that clears or replaces something here goes through this, or reads the page back itself."""
        try:
            self.kept()
        except self.errors:
            if self.typed() != self.opened and not messagebox.askyesno(
                    "Not kept yet", "What you wrote here isn't kept yet, and Undo can't bring it back. Drop it?",
                    parent=self.window):
                return False
        self.changed()
        return True

    def changed(self):
        """What is new since the last look becomes a step for Undo."""
        if self.data != self.settled:
            self.steps.mark(self.settled, self.shown)
            self.settled = copy.deepcopy(self.data)

    def differs(self):
        """Closing would lose something: the data isn't what this window opened with. Changed and changed back is not."""
        return any((self.data.get(key) or None) != (self.start.get(key) or None)
                   for key in self.data.keys() | self.start.keys())

    def close(self):
        try:
            self.kept()
            lost = self.differs() or bool(self.left_out())
        except self.errors:
            lost = True  # (half-written lines, or words nothing uses)
        self.changed()
        if not lost or messagebox.askyesno("Unsaved changes", "Discard your changes to the scripts?", parent=self.window):
            self.window.destroy()

    def measure(self):
        """The bar that shows how full the story memory is: this map's part, the other maps' and what is free."""
        memory = areastory.memory(self.stock, self.data, self.taken)
        self.gauge.delete("all")
        full = memory.free * 10 < memory.total
        self.gauge.create_text(self.GAUGE//2, 9, text=str(memory), fill=AMBER if full else INK, font=("Helvetica", -14))
        self.gauge.create_rectangle(0, 21, self.GAUGE-1, 37, fill=WELL, outline=INK)
        x = 1
        for count, colour in ((memory.others, STONE), (memory.here, GOLD)):
            wide = round(count * (self.GAUGE-2) / memory.total)
            self.gauge.create_rectangle(x, 22, x+wide, 36, fill=colour, outline="")
            x += wide

    def left_out(self):
        """The choices on the Placement page that hold something written, are not in use and are nowhere else: this window
        alone keeps them (`put_by`), so they go as it closes."""
        now, before = ({str(a["at"]): a for a in data.get("actors", [])} for data in (self.data, self.editor.layout))
        return sorted({value for (at, value), actor in self.put_by.items() if any(
            spec and key not in ("at", "mood", "rest") and spec not in PLAIN and
            all(side.get(at, {}).get(key) != spec for side in (now, before)) for key, spec in actor.items())})

    def apply(self):
        borrowed = areaart.Imports(self.stock)
        region, _ = self.stock.build(self.data, borrowed=borrowed)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, self.data)
        areastory.validate_flags(self.stock, self.data.get("flags", {}), self.taken, self.data.get("counters", {}))
        areastory.compile_story(borrowed, region, chunks, self.taken)
        if "counters" in borrowed.layout:
            self.data["counters"] = borrowed.layout["counters"]
        names = ", ".join(CHOICES.get(value, value) for value in self.left_out())
        if names and not messagebox.askyesno(
                "Not in use", f"What you wrote under {names} isn't in use now, and it goes when this window closes. Apply?",
                parent=self.window):
            return
        if self.differs() or self.drawn:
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
        counters = self.data.get("counters", {})
        claims = areastory.validate_flags(self.stock, flags, self.taken, counters)
        free = areastory.free_flags(self.stock, {**self.taken, **claims})
        self.menu.label(self.body, f"Quest flags available: {len(free)}", GOLD).pack()
        rows = []
        names = []
        clocks = [word for word in areastory.CLOCK_WORDS[self.stock.game].values() if (word, 0) in claims]
        for word in [*areastory.places(self.stock), *clocks]:
            if word in clocks:
                rows.append(f"{word}    The hour, for every map    {claims[word, 0]}")
                names.append(claims[word, 0])
                continue
            if word in self.taken:
                rows.append(f"{word}    Other layout    {self.taken[word]}")
                names.append(None)
                continue
            entries = [claims.get((word, bit)) for bit in range(16)]
            if len(set(entries)) == 1:
                name = entries[0]
                if name in counters:
                    continue
                rows.append(f"{word}    " + (f"Whole number    {name}" if name else "16 free bits"))
                names.append(name)
            else:
                for bit, name in enumerate(entries):
                    rows.append(f"{word}    Bit {bit}    {name or 'Free'}")
                    names.append(name)
        listing = self.listing(self.row(), rows, 56, 9)
        if flags:
            listing.see(names.index(next(reversed(flags))))
        external = self.data.get("external", [])

        def toggle():
            if listing.curselection():
                name = names[listing.curselection()[0]]
                if name:
                    if name in external:
                        external.remove(name)
                    else:
                        external.append(name)
                    self.data["external"] = external
                    self.switch(self.flags)
        self.button(self.row(), "Suppress never-set warning", toggle)
        for i, name in enumerate(names):
            if name in external:
                listing.delete(i)
                listing.insert(i, rows[i] + "  (external)")
                listing.itemconfig(i, fg=AMBER)
        left = len(areastory.free_counters(self.stock, self.taken, claims))
        self.menu.label(self.body, f"Counters: room for {left} more", GOLD).pack()
        self.listing(self.row(), [f"{word}    {name}" for name, word in counters.items()], 56, 4)
        bar = self.row()
        field = self.menu.entry(bar, 25)
        field.pack(side="left")

        def waiting():
            if field.get().strip():
                raise ValueError("Press Add flag, Add counter or Add visit flag first, or empty the name box.")
        self.flush = waiting

        def add(counter=False, visit=False):
            name = field.get().strip()
            if (not name or name in flags or name in counters or
                    name.startswith(("Deaths: ", "Finds ")) or name in areastory.TALK_WORDS):
                return messagebox.showerror("Quest", "Use a new name.", parent=self.window)
            if counter or visit:
                try:
                    word = areastory.free_counter(self.stock, self.taken, claims)
                except ValueError as error:
                    return messagebox.showerror("Quest", str(error), parent=self.window)
                self.data.setdefault("flags" if visit else "counters", {})[name] = word
            elif free:
                word, bit = free[0]
                flags[name] = {"number": word, "bit": bit}
            else:
                return messagebox.showerror("Quest", areastory.NO_FLAGS, parent=self.window)
            self.flush = None  # (the name is in)
            self.switch(self.flags)
        self.button(bar, "Add flag", add)
        self.button(bar, "Add counter", lambda: add(True))
        self.button(bar, "Add visit flag", lambda: add(visit=True))  # (a whole number: the night's too)
        field.bind("<Return>", lambda event: add())
        field.focus_set()

    def definitions(self):
        definitions = self.data.get("items", {})
        bar = self.row()
        box = self.listing(bar, [f"@{k}   {v['name']}" for k, v in definitions.items()], 32, 15)
        panel = tk.Frame(bar, bg=NIGHT)
        panel.pack(side="left", padx=10)
        controls, loaded = {}, {}
        kinds = ["type"] if self.stock.game == "sl" else []  # (the mod's own kinds of item are Shattered Lands')
        fields = ["key", "base", "name", "icon", "worn", "edit", "quest", *kinds, *areaitems.INSTANCE, *areaitems.RULES]
        for i, key in enumerate(fields):
            hint = {"key": "script key", "base": "base item", "name": "name", "edit": "edit stock",
                    "quest": "quest", "icon": "picture", "worn": "worn look", "type": "mod's kind"}.get(key)
            if not hint and key in RULE_NAMES:
                hint = "used by" if key == "classes" else key
            if not hint:
                low, high = areaitems.limits(key, self.stock.game == "wotr")
                hint = f"{key} {low}..{high}"
            col, row = divmod(i, 9)
            self.menu.label(panel, hint).grid(row=row, column=col*2, sticky="w", padx=3)
            choices = {"edit": ("no", "yes"), "quest": ("no", "yes"),
                       "worn": ("base", *areaitems.WORN), "icon": ("base", *areaitems.ICONS),
                       "type": ("base", *areaitems.LOADER_TYPES)}
            if key == "classes":
                control = areaeditnames.Flags(self.menu, panel, "Classes that can use it", areanames.CLASS_BITS,
                                              blank=areanames.ASIS, every="Every class")
            elif key in RULE_NAMES:
                control = areaeditnames.Pick(panel, areanames.powers(self.stock) if key == "power" else RULE_NAMES[key],
                                             blank=areanames.ASIS)
            elif key in choices:
                control = ttk.Combobox(panel, width=13, values=choices[key],
                                       state="normal" if key == "icon" else "readonly")
            else:
                control = self.menu.entry(panel, 13)
            control.grid(row=row, column=col*2+1, pady=3, padx=3)
            controls[key] = control

        def named(event=None):
            """Say which items the base and picture numbers are, and what the base has where a rule is left to it."""
            words = []
            for key, title in ("base", "Base item"), ("icon", "Picture"):
                value = controls[key].get().strip()
                if value and value != "base" and value not in areaitems.ICONS:
                    try:
                        words.append(f"{title}: {self.item(parse_item(value)).partition('   ')[2]}")
                    except (ValueError, KeyError, OSError):
                        words.append(f"{title}: no such item")
            try:
                rules = areanames.item_rules(self.stock, int(controls["base"].get()))
            except (ValueError, KeyError, IndexError, struct.error):
                rules = {}
            for key in RULE_NAMES:
                box = controls[key]
                box.blank = areanames.ASIS
                if key in rules:
                    box.blank = f"As the base: {box.caption_of(rules[key])}"
                box.start = rules.get(key, "")
                box.offer(box.names)
            self.menu.caption(about, ".   ".join(words) or " ")

        def load(key=""):
            spec = definitions.get(key, {})
            for k, control in controls.items():
                if k in ("quest", "edit"):
                    control.set("yes" if spec.get(k) else "no")
                elif k in ("icon", "worn", "type"):
                    control.set(item_id(spec.get(k) or "base"))
                elif k in RULE_NAMES:
                    control.set(spec.get(k, ""))
                else:
                    control.delete(0, "end")
                    control.insert(0, key if k == "key" else spec.get(k, ""))
            named()
            loaded.update({k: c.get() for k, c in controls.items()})
            self.opened = self.known = self.typed()

        def leave():
            if any(c.get() != loaded[k] for k, c in controls.items()):
                raise ValueError("Press Keep item first, or New to drop what is in the boxes.")
        self.flush = leave
        at = None  # the row whose item is in the boxes

        def pick(event):
            nonlocal at
            chosen, = box.curselection() or (None,)
            if chosen in (None, at):
                return
            try:
                leave()
            except ValueError as error:
                box.selection_clear(0, "end")
                if at is not None:
                    box.selection_set(at)
                    box.activate(at)
                return messagebox.showerror("Check the script", str(error), parent=self.window)
            at = chosen
            load(list(definitions)[at])

        def new():
            nonlocal at
            if not self.lets_go():
                return
            at = None
            box.selection_clear(0, "end")
            load()

        def save():
            values = {k: c.get().strip() for k, c in controls.items()}
            key = values["key"]
            if key in definitions and (at is None or key != list(definitions)[at]):
                raise ValueError(f"There is an item @{key} already. Pick it in the list to change it, or write another script key.")
            spec = dict(name=values["name"], base=int(values["base"]))
            if "shared" in definitions.get(key, {}):  # (kept: no box shows it)
                spec["shared"] = definitions[key]["shared"]
            for field in (*areaitems.INSTANCE, *areaitems.RULES):
                if values[field]:
                    spec[field] = int(values[field])
            for field in ("quest", "edit"):
                if values[field] == "yes":
                    spec[field] = True
            if values["worn"] != "base":
                spec["worn"] = values["worn"]
            if values.get("type", "base") != "base":
                spec["type"] = values["type"]
            if values["icon"] != "base":
                icon = values["icon"]
                spec["icon"] = icon if icon in areaitems.ICONS else parse_item(icon)
            trial = dict(self.data, items={**definitions, key: spec})
            self.stock.build(trial)
            self.data["items"] = trial["items"]
            self.flush = None
            self.switch(self.definitions)

        def remove():
            if box.curselection() and self.lets_go():
                del definitions[list(definitions)[box.curselection()[0]]]
                self.flush = None
                self.switch(self.definitions)

        about = self.menu.label(self.body, " ")
        about.pack()
        load()
        for key in "base", "icon":
            controls[key].bind("<KeyRelease>", named)
        controls["icon"].bind("<<ComboboxSelected>>", named)
        box.bind("<<ListboxSelect>>", pick)
        self.menu.label(self.body, "A rule left blank stays as it is in the base item. Picture also accepts a "
                                   "local number, sl/123 or wotr/123.").pack()
        if kinds:
            self.menu.label(self.body, "A mod's kind, such as a javelin, brings its own rules: leave worn look and rules alone.").pack()
        self.menu.label(self.body, "Use @key in talks. Press Keep item here before you press Apply.").pack()
        bar = self.row()
        def choose(field):
            window, body = self.menu.dialog(self.window, "Base item" if field == "base" else "Stock picture")
            lists = tk.Frame(body, bg=NIGHT)
            lists.pack()
            source, ids = self.items(lists, stock_only=True, local=field == "base",
                                     pictures_only=field == "icon")
            if field == "icon":
                self.menu.label(body, "Pictures too big for an item slot are left out.").pack()

            def select(event=None):
                if not source.curselection():
                    return
                ref = ids[source.curselection()[0]]
                if field == "icon":
                    controls[field].set(item_id(ref))
                else:
                    controls[field].delete(0, "end")
                    controls[field].insert(0, ref)
                    if not controls["name"].get():
                        controls["name"].insert(0, self.stock.names.get(ref, ""))
                named()
                window.destroy()

            source.bind("<Double-Button-1>", select)
            window.bind("<Return>", select)
            self.menu.button(body, "Choose", select).pack()
            self.menu.show(window)
            self.window.wait_window(window)

        self.button(bar, "New", new)
        self.button(bar, "Find base", lambda: choose("base"))
        self.button(bar, "Find picture", lambda: choose("icon"))
        self.button(bar, "Keep item", lambda: self.attempt(save))
        self.button(bar, "Remove", remove)

    def attempt(self, action):
        try:
            action()
        except self.errors as error:
            messagebox.showerror("Check the script", str(error), parent=self.window)

    def items(self, parent, stock_only=False, local=False, pictures_only=False):
        """An item list, and what each of its rows is. STOCK_ONLY: none of the maps' own items; LOCAL: this game's alone;
        PICTURES_ONLY: only those whose picture fits an item slot."""
        box = areaeditpicker.Items(self, parent, stock_only, local, pictures_only)
        return box, box.shown

    def item(self, n):
        if isinstance(n, dict) and "gift" in n:
            return f"{item_id(n)}   (moved from the stock game)"
        if isinstance(n, dict) and "item" in n:
            spec = self.data.get("items", {}).get(n["item"], {})
            return f"{item_id(n)}   {spec.get('name', 'Missing item')}"
        if isinstance(n, dict) and "made" in n:
            return f"mod   {n['made']}"
        stock, obj = (self.stock.other, n["object"]) if isinstance(n, dict) else (self.stock, n)
        return f"{item_id(n)}   {stock.names.get(obj, 'Item')}"

    def loot(self, actor):
        if "mood" not in actor:
            options = self.row()
            self.menu.label(options, "Lock").pack(side="left")
            lock = ttk.Combobox(options, values=["", "skill open locks", *(
                "has @" + key for key in self.data.get("items", {}))], width=24)
            lock.pack(side="left", padx=6)
            if "lock" in actor:
                lock.set(test_text(actor["lock"]))
            trapped = tk.BooleanVar(options, value=actor.get("trap", False))
            tk.Checkbutton(options, text="Trapped", variable=trapped, bg=NIGHT, fg=GOLD,
                           selectcolor=WELL).pack(side="left")

            def save_lock():
                actor.pop("lock", None)
                actor.pop("trap", None)
                if lock.get().strip():
                    actor["lock"] = parse_test(lock.get().strip())
                if trapped.get():
                    actor["trap"] = True
            self.flush = save_lock
        self.menu.label(self.body, "Game items                            Contents", GOLD).pack()
        lists = self.row()
        source, ids = self.items(lists)
        trade = actor.get("mood") == "merchant"
        # (a creature without any has no list: once nothing names its group in a fight, even an empty one is refused)
        loot = (actor.setdefault("shop" if trade else "loot", []) if trade or "mood" not in actor
                else actor.get("loot") or [])
        prices = actor.get("prices", [None] * len(loot))

        def label(i):
            text = self.item(loot[i])
            return f"{prices[i]} cp  {text}" if trade and prices[i] is not None else text

        contents = self.listing(lists, [label(i) for i in range(len(loot))])

        def kept():
            if not trade and "mood" in actor:
                areaeditpages.put(actor, "loot", loot)

        def add():
            for i in source.curselection():
                loot.append(ids[i])
                prices.append(None)
                contents.insert("end", self.item(ids[i]))
            kept()
            self.note()

        def remove():
            for i in contents.curselection():
                loot.pop(i)
                prices.pop(i)
                contents.delete(i)
            kept()
            self.note()
        kept()
        bar = self.row()
        self.button(bar, "Add item", add)
        self.button(bar, "Remove item", remove)
        if trade:
            def set_price():
                from tkinter import simpledialog
                for i in contents.curselection():
                    value = simpledialog.askinteger("Shop price", "Ceramics (1 to 9998, 0 for item value)",
                                                    parent=self.window, initialvalue=prices[i] or 0,
                                                    minvalue=0, maxvalue=9998)
                    self.window.grab_set()  # (Tk's own box doesn't give the clicks back)
                    if value is None:
                        return
                    prices[i] = value or None
                    actor["prices"] = prices
                    contents.delete(i)
                    contents.insert(i, label(i))
                    contents.selection_set(i)
                self.note()
            self.button(bar, "Set price", set_price)
        source.bind("<Double-Button-1>", lambda e: add())

    def rest(self):
        policy = self.data.get("rest", {})
        allowed = tk.BooleanVar(self.window, value=policy.get("allowed", True))
        row = self.row()
        tk.Checkbutton(row, text="Allow resting", variable=allowed, bg=NIGHT, fg=GOLD,
                       selectcolor=WELL).pack(side="left")
        self.menu.label(self.body, "Safe camps stay open. At exposed camps a group may attack.").pack()
        row = self.row()
        self.menu.label(row, "Chance %").pack(side="left")
        chance = self.menu.entry(row, 4)
        chance.insert(0, str(policy.get("chance", 0)))
        chance.pack(side="left", padx=6)
        self.menu.label(row, "Group").pack(side="left")
        groups = sorted({a["group"] for a in self.data.get("actors", []) if a.get("group")})
        group = ttk.Combobox(row, values=["", *groups], state="readonly")
        group.set(policy.get("group", ""))
        group.pack(side="left", padx=6)

        def save():
            value = areas.number(int(chance.get()), 0, 100)
            if allowed.get() and value and not group.get():
                raise ValueError("Choose a group for the encounter")
            if allowed.get() and group.get() and not value and "group" not in policy:
                raise ValueError("Set a chance above 0 for that group, or leave the group empty")
            if not allowed.get():
                self.data["rest"] = {"allowed": False}
            elif value:
                self.data["rest"] = {"chance": value, "group": group.get()}
            else:
                self.data.pop("rest", None)
        self.flush = save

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
            kind = 0

        def change(value):
            try:
                self.kept()  # (a group name just typed goes along)
                self.changed()  # (and Undo has the words as they are now)
            except self.errors as error:  # (going on would drop the words that can't be read yet)
                return messagebox.showerror("Check the script", str(error), parent=self.window)
            # (what was written before another choice, such as Peaceful, waits in put_by, and the healer's goes over it)
            written = [node["talk"] for node in (actor, self.put_by.get((str(at), "talk"))) if node and "talk" in node]
            if (value == "healer" and any(talk not in (SAMPLE, HEALER) for talk in written) and not messagebox.askyesno(
                    "Healer", "Replace this conversation with a healer's?", parent=self.window)):
                return
            if actor:
                actors.remove(actor)
                self.put_by[str(at), role(actor)] = actor
            if value == "healer":
                self.put_by.pop((str(at), "talk"), None)  # (asked about above; Undo has it)
            if value:
                # What was written for it before comes back: a talk is long to write and one click away from Peaceful.
                new = self.put_by.get((str(at), value), {"at": at})
                if value in ("rest", "exposed"):
                    new["rest"] = True if value == "rest" else "exposed"
                elif value in ("use", "switch", "door", "water"):
                    new.setdefault(value, {})
                elif value != "loot":
                    new["mood"] = "talk" if value == "healer" else value
                    if value == "healer":
                        new["talk"] = copy.deepcopy(HEALER)
                    for key in ("group", "sheet", "gear", "light", "unmasked", "bound", *areastory.EVENTS) if actor else ():
                        if key != "sight" or "hostile" not in (value, actor.get("mood")):
                            new.pop(key, None)
                            if key in actor:  # (an empty gear says something too: empty hands)
                                new[key] = actor[key]
                actors.append(new)
            self.flush = None
            self.switch(self.placement)

        bar = self.row()
        choices = [("Search once", "use"), ("Switch", "switch"), ("Water", "water"), ("Safe camp", "rest"), ("Exposed camp", "exposed")]
        if (self.stock.names.get(number, "").lower() in ("door", "gate")
                or islesart.scenery(at[-1]) in islesart.DOORS):
            choices.append(("Door", "door"))
        if kind == 1 or islesart.holds(at[-1], self.stock.game):
            choices.append(("Choose loot", "loot"))
        elif kind == 2:
            choices = [("Peaceful", "peaceful"), ("Talk", "talk"), ("Attack on sight", "hostile"),
                       ("Merchant", "merchant"), ("Healer", "healer")]
        pictured = bool(actor) and areastory.speaking(actor)  # (a picture that talks: made in the file, its talk written here)
        if pictured:
            choices.append(("Talk", "talk"))
        for label, value in choices:
            if actor and value == role(actor) and (value != "loot" or value in actor):
                self.menu.label(bar, label, AMBER).pack(side="left", padx=8)
            else:
                self.button(bar, label, lambda v=value: change(v))
        self.button(bar, "Restore stock", lambda: change(None))
        if not actor:
            return
        if areastory.pictured(actor):
            self.menu.label(self.body, f"Only a picture: show {actor['group']} and hide {actor['group']} bring it in and send it away.").pack()
            return
        if "rest" in actor:
            self.menu.label(self.body, "Use the camp to rest. Choose the encounter chance on the Rest page.").pack()
            return
        if "water" in actor:
            self.menu.label(self.body, "Drink here whenever needed. No item is given.").pack()
            return
        mode = next((k for k in ("use", "switch", "door") if k in actor), None)
        if mode:
            hint = {"use": "Once only. Try if skill open locks, if has @key, message, give or set.",
                    "switch": "Repeatable. Use open X Y, close X Y or remove X Y with map squares.",
                    "door": "Opens and closes. Optional if has @key, if flag Gate or if skill open locks."}
            self.menu.label(self.body, hint[mode]).pack()
            instructions_text = "\n".join(instructions(actor[mode]))
            if mode == "use" and not instructions_text:
                instructions_text = "message You search."
            text = self.writer(instructions_text, False)
            keep_search = areaeditpages.search_fields(self, actor[mode]) if mode == "use" else None

            def store_use():
                edited = parse(text.get("1.0", "end"), False)
                node = actor[mode]
                for key in ("if", "unless", "actions"):
                    node.pop(key, None)
                node.update(edited)
                if keep_search:
                    keep_search()
            self.flush = store_use
            return
        if not actor.get("mood") and not pictured:  # (a chest, with loot or none yet)
            return self.loot(actor)
        bar = self.row()
        if not pictured and len(dataitems.records(record)[0]) >= 2:
            self.button(bar, "Sheet", lambda: areaeditsheet.dialog(self, actor, record))
        self.menu.label(bar, "Group").pack(side="left", padx=8)
        group = self.menu.entry(bar, 25)
        group.pack(side="left")
        group.insert(0, actor.get("group", ""))
        for event, label in REACTIONS.items():
            if event == "attacked" if pictured else event != "sight" or actor["mood"] != "hostile":
                self.button(bar, label, lambda e=event: self.switch(lambda: self.reaction(at, e)))
        bar = self.row()
        keep_light = (lambda: None) if pictured else areaeditpages.light_field(self, actor, bar)
        speaks = role(actor) in ("talk", "merchant")
        if speaks:
            self.menu.label(bar, "Face").pack(side="left", padx=(20, 6))
            choices = ["Automatic", *isles.FACES]
            choices.extend(map(str, ssiart.FACES[self.stock.game]))
            face = ttk.Combobox(bar, values=choices, state="readonly", width=14)
            face.set(str(actor.get("face", "Automatic")))
            face.pack(side="left")
            self.button(bar, "Faces", lambda: areaeditmedia.faces(self, face.set))
        if role(actor) == "merchant":
            self.button(bar, "Talk before the shop", lambda: self.switch(lambda: areaeditpages.counter_talk(self, at)))
        # (a guard who talks, or a peaceful guardian, carries what he fights with once a fight or an
        # ambush names his group or his own talk turns on the party; once none does, it is here to be taken off him)
        if role(actor) in ("hostile", "merchant") or actor.get("loot") or areastory.fought(self.data, actor):
            self.loot(actor)
        if role(actor) == "talk":
            self.button(bar, "Try the talk", lambda: self.try_talk(actor, face.get()))
            text = self.writer(conversation(actor["talk"]) if "talk" in actor else
                               conversation(SAMPLE), True)

        art = self.editor.borrowed.refs.get(number)
        disguised = (isinstance(art, dict) and art.get("art", "").split("/")[-1] in isles.FIGURES
                     and "change" in isles.bank(isles.key(art)))
        keep_reveal = areaeditpages.reveal_fields(self, actor) if disguised else None

        def store():
            if keep_reveal:
                keep_reveal()
            keep_light()
            actor.pop("group", None)
            if group.get().strip():
                actor["group"] = group.get().strip()
            if speaks:
                selected = face.get()
                actor.pop("face", None)
                if selected != "Automatic":
                    actor["face"] = int(selected) if selected.isdigit() else selected
            if role(actor) == "talk":
                actor["talk"] = parse(text.get("1.0", "end"), True)
        self.flush = store

    def try_talk(self, actor, face):
        """Click through the talk as it stands in the writer's box."""
        from .areaedittry import TryTalk  # (it imports this module)
        self.attempt(lambda: TryTalk(self, actor, self.text.get("1.0", "end"), face))

    def reaction(self, at, event):
        """What the creature placed AT does on seeing the party, when attacked, on catching a thief or when killed."""
        actor = next((a for a in self.data.get("actors", []) if a["at"] == at), None)
        if actor is None:
            raise LookupError(at)
        node = actor.get(event, {})
        bar = self.row()
        self.menu.label(bar, REACTIONS[event], GOLD).pack(side="left", padx=8)
        if event == "sight":
            self.menu.label(bar, "Squares away").pack(side="left")
            reach = self.menu.entry(bar, 4)
            opened = str(node.get("range", 5))
            reach.insert(0, opened)
            reach.pack(side="left", padx=6)
        self.button(bar, "Back", lambda: self.switch(self.placement))
        self.menu.label(self.body, "say speaks the creature's own words. Leave the box empty for nothing.").pack()
        text = self.writer("\n".join(instructions(node)), False)

        def store():
            edited = parse(text.get("1.0", "end"), False)
            if not edited:
                if event == "sight" and reach.get() != opened:
                    raise ValueError("Write what happens at that distance, or put Squares away back to " + opened + ".")
                actor.pop(event, None)
                return
            if event == "sight":
                edited["range"] = areas.number(int(reach.get()), 1, 20)
            actor[event] = edited
        self.flush = store

    def jump(self, line):
        rows = [i for i, row in enumerate(self.text.get("1.0", "end").splitlines(), 1) if row.strip().lower().startswith("line ")]
        if 1 <= line <= len(rows):
            at = f"{rows[line-1]}.0"
            self.text.mark_set("insert", at)
            self.text.see(at)
            self.text.focus_set()

    def outline(self, parent, text):
        self.text = text
        box = self.listing(parent, [], 22, 12)
        scroll = ttk.Scrollbar(box.master, orient="horizontal", command=box.xview)
        box.configure(xscrollcommand=scroll.set)
        scroll.pack(fill="x")
        box.bind("<<ListboxSelect>>", lambda e: self.jump(box.curselection()[0]+1) if box.curselection() else None)

        def refresh(event=None):
            raw = text.get("1.0", "end")
            box.delete(0, "end")
            try:
                lines = parse(raw, True)
                linked = areastory.reachable(areastory.numbered(lines))
            except ValueError:
                box.insert("end", "Check instructions")
                return
            for i, node in enumerate(lines, 1):
                targets = ", ".join(str(a.get("next", "end")) for a in node.get("answers", []))
                name = f"{i} {node['id']}" if "id" in node else str(i)
                box.insert("end", f"{name}  >  {targets or 'end'}" if i in linked else f"{name}  Unlinked")
                if i not in linked:
                    box.itemconfigure(i-1, fg=AMBER)
        text.bind("<KeyRelease>", refresh)
        self.relist = refresh
        refresh()
        return refresh

    def writer(self, initial, talk, acting=True):
        """The instructions box. ACTING: one character sets it off, whose class and skill it can ask about."""
        hint = ("Line text   /   Answer 2 text   /   Answer end text   /   walk X Y   /   rest   /   fight self   /   reveal self   /   reveal-ruler self   /   leave" if talk else
                "message text   /   sound 72   /   move area column row   /   rest   /   fight group   /   reveal group")
        for line in (hint, "if name   /   unless name   /   set name   /   add Hides 1   /   if count Hides >= 3",
                     "if check STR 15   /   if chance 25   /   if class Ranger   /   if race Elf   /   if dead Raiders"
                     if acting else
                     "if chance 25   /   if member Ranger   /   if has 1234   /   if purse 50   /   if hour 6 18"):
            tk.Label(self.body, text=line, bg=NIGHT, fg=INK).pack()
        named = tk.Label(self.body, text=" ", bg=NIGHT, fg=GOLD, font=("Helvetica", -14), wraplength=900)
        named.pack()
        bar = self.row()
        text = tk.Text(bar, width=45 if talk else 55, height=12, wrap="word", bg=WELL, fg=GOLD, insertbackground=INK)
        scroll = ttk.Scrollbar(bar, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        text.pack(side="left", fill="y")
        scroll.pack(side="left", fill="y")
        text.insert("1.0", initial)
        if talk:
            refresh = self.outline(bar, text)
            items, ids = self.items(bar)
            bar = self.row()

            def insert(key):
                for i in items.curselection():
                    text.insert("insert lineend", f"\n{key} {item_id(ids[i])}")
                    text.focus_set()
                    refresh()
            self.menu.label(bar, "Add below current line").pack(side="left")
            self.button(bar, "Give item", lambda: insert("give"))
            self.button(bar, "Take item", lambda: insert("take"))
            self.button(bar, "If held", lambda: insert("if has"))
        else:
            bar = self.row()

        def add_sound(n):
            text.insert("insert lineend", f"\nsound {n}")
            text.focus_set()

        def add_map():
            n = areaeditmaps.pick(self.menu, self.window, self.stock, "Maps", "Where the party goes",
                                  sorted({*self.editor.neighbours(), self.data["area"]}), self.data["area"], self.errors)
            at = n is not None and areaeditsquares.pick(self, n, "square", title="Where the party arrives")
            if at:
                text.insert("insert lineend", f"\nmove {n} {at[0][0]} {at[0][1]}")
                text.mark_set("insert", "insert lineend")
                text.focus_set()
                name_line()

        def add_square():
            """Choose on the map the squares of the line the cursor is on."""
            found = areaeditsquares.in_line(text.get("insert linestart", "insert lineend"), self.data["area"])
            if not found:
                return named.configure(text="Click a line with a square in it first, such as walk, move, open or spawn.")
            area, kind, given, line = found
            at = areaeditsquares.pick(self, area, kind, given)
            if at:
                text.replace("insert linestart", "insert lineend", line(at))
                text.focus_set()
                name_line()
        self.button(bar, "Sounds", lambda: areaeditmedia.sounds(self, add_sound))
        self.button(bar, "Move to a map", add_map)
        self.button(bar, "Square on the map", add_square)

        def name_line(event=None):
            """Over the box, the names of the numbers in the line the cursor is on."""
            named.configure(text=numbers_named(self, text.get("insert linestart", "insert lineend")) or " ")
        for event in "<KeyRelease>", "<ButtonRelease-1>", "<FocusIn>":
            text.bind(event, name_line, add="+")
        writes(text, self.undo, self.redo, refresh if talk else lambda: None)
        return text

    def triggers(self, index=0):
        rows = self.data.setdefault("triggers", [])

        def add():
            self.kept()
            x = min(areas.COLS-2, max(0, self.editor.map.canvasx(40)//(16*self.editor.zoom)))
            y = min(areas.ROWS-2, max(0, self.editor.map.canvasy(60)//(16*self.editor.zoom)))
            rows.append(new_trigger([int(x), int(y), 2, 2]))
            self.flush = None
            last = len(rows) - 1
            self.switch(lambda: self.triggers(last))

        def remove():
            if not self.lets_go():
                return
            rows.pop(index)
            self.flush = None
            self.switch(self.triggers)
        bar = self.row()
        self.button(bar, "New trigger", lambda: self.attempt(add))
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
        coords = areaeditsquares.Squares(self, bar, " ".join(map(str, node["rect"])), 18, "box", areaeditpages.lanes,
                                         lambda found: " ".join(map(str, found[0])))
        coords.pack(side="left")
        text = self.writer("\n".join(instructions(node)), False, acting=False)

        def store():
            rows[index] = dict(parse(text.get("1.0", "end"), False), rect=list(map(int, coords.get().split())))
        self.flush = store

    def read(self, at=None):
        areaeditstock.read(self, at)
