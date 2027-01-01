"""Ready-made people and things for the Placement page: a few boxes to fill in, and the talk, script, flags and quest come
with them. Everything made is ordinary layout, as if written by hand on the pages it belongs to.

Every line here follows grey-isles/WRITING-STYLE.md. Those a box shows are only its first words, for the map's maker to change."""
import copy
import re
import tkinter as tk
from tkinter import messagebox
from typing import Callable, NamedTuple

from . import areaeditadd, areaeditflags, areastory
from .editormenu import INK, NIGHT

CREATURE, CONTAINER = 2, 1
KEY = {"sl": 2244, "wotr": 2254}  # the games' plain Key
# One-word names of the games' people that say what somebody is, not who.
TRADES = frozenset("""armorer bowyer butler champion citizen convert defiler djinn druid drummer farmer feyr fighter gladiator guard guardian
halfling hermit leader mercenary merchant messenger miner outcast pedestrian preserver prisoner psionicist ranger receptionist renegade runner sage
salesperson scout serf shadow slave slig speaker ssurran tari templar thief thrikreen thug tribesman trustee victim villager visionary
visitor warrior weaponer worker worshipper zombie""".split())
KEEPS = ("group", "sheet", "gear", "light", "spells", "face", "unmasked", "bound", *areastory.EVENTS)


class Kind(NamedTuple):
    title: str
    of: int  # CREATURE or CONTAINER
    note: str
    fields: tuple
    first: Callable  # (page, the actor, what the boxes say) -> {a text box: the words it starts with}
    build: Callable  # (page, the actor, what the boxes say): writes it in page.data


def text(key, label, limit=240):
    return key, label, "text", limit


PAY = (("money", "Ceramic pieces it pays", "number", 0, 32767, 50), ("xp", "Experience for each", "number", 0, 1000000, 500),
       ("reward", "An item it gives", "item?"))
QUEST = (text("greeting", "They call out"), text("request", "They ask"), text("waiting", "While they wait"), text("thanks", "They thank you"),
         text("later", "From then on"))


def called(page, actor):
    """The creature's name, as the quest's notes give it."""
    name = actor.get("sheet", {}).get("name")
    if not name:
        number = abs(page.editor.placed[page.editor.selected][4])
        name = page.stock.names.get(number, "")
    return name if name.istitle() and " " not in name and name.lower() not in TRADES else "the " + name.lower() if name else "somebody"


def thing(page, words, whose="my"):
    """The item WORDS name as a person says it: my axe, El's Drinker."""
    from . import areaeditstory as story
    name = page.item(story.parse_item(words)).partition("   ")[2] if words else ""
    return name if "'s " in name else f"{whose} {name.lower() or 'sword'}"


def paid(page, now):
    """The end of the thanks: what they hand over, by name."""
    money, reward = now.get("money", ""), now.get("reward")
    coins = f" Here are {money} ceramic pieces." if money not in ("", "0", "1") else " Here is a ceramic piece." if money == "1" else ""
    return coins + (f" {'And take' if coins else 'Take'} {thing(page, reward, 'this')}." if reward else "")


def bring_words(page, actor, now):
    mine = thing(page, now.get("item"))
    return {"name": f"The stolen {mine.removeprefix('my ')}", "greeting": "You there! Can you spare a moment?",
            "request": f"Somebody stole {mine}. " + ("Get it back and I'll pay you well." if now.get("money") not in ("", "0", None) else
                                                     "I can't pay you, but I need it back."),
            "waiting": f"Did you find {mine}?", "thanks": f"You found {mine}!{paid(page, now)}",
            "later": f"Nobody steals {mine} again!"}


def beat_words(page, actor, now):
    them = (now.get("group") or "raiders").lower()
    return {"name": f"The {them}", "greeting": "You there! Can any of you fight?",
            "request": f"The {them} take our water whenever they like. Kill them" + (
                " and I'll pay you well." if now.get("money") not in ("", "0", None) else ", or we'll die of thirst."),
            "waiting": f"Are the {them} dead yet?", "thanks": f"Then we can drink in peace!{paid(page, now)}",
            "later": "Help yourselves to water. Nobody takes it from us now."}


def quest(page, actor, now, found, ready, told, ended):
    """The talk, the two flags and the Journal's entry of a quest. FOUND: the test that it is done; READY: what the
    party says then; TOLD and ENDED: the Journal's notes."""
    from . import areaeditstory as story
    data, name = page.data, now["name"]
    asked, done = (areaeditflags.make(page, areaeditflags.unused(data, f"{name}: {end}")) for end in ("asked", "done"))
    pay = [f"money {now['money']}"] * (now["money"] != "0") + [f"xp {now['xp']}"] * (now["xp"] != "0")
    pay += [f"give {now['reward']}"] * bool(now["reward"])
    take = [f"take {now['item']}"] if "item" in now else []
    written = [
        f"Line {now['later']}", f"if {done}", "",
        f"Line {now['waiting']}", f"if {asked}", f"Answer @thanks   {ready}", f"if {found}", "Answer end Not yet. Goodbye.", "",
        f"Line {now['greeting']}", "Answer @ask   What do you need?", "Answer end Not now. Goodbye.", "",
        f"Line @ask {now['request']}", f"set {asked}", f"Answer @thanks   {ready}", f"if {found}", "Answer @yes   We'll see to it.",
        "Answer end Find somebody else. Goodbye.", "",
        "Line @yes Good! Come back when it's done.", "",
        f"Line @thanks {now['thanks']}", f"set {done}", *take, *pay]
    actor.update(mood="talk", talk=story.parse("\n".join(written), True))
    data.setdefault("quests", []).append({"name": name, "told": told, "ended": ended, "given": [asked], "done": [done]})


def bring(page, actor, now):
    who, it = called(page, actor), thing(page, now["item"], "the")
    quest(page, actor, now, f"has {now['item']}", "Here it is.", f"Somebody stole {it} from {who}. Bring it back.",
          f"{who[:1].upper()}{who[1:]} has {it} again.")


def beat(page, actor, now):
    who, them = called(page, actor), now["group"].lower()
    quest(page, actor, now, f"dead {now['group']}", "They're dead.", f"{who[:1].upper()}{who[1:]} wants the {them} dead.",
          f"The {them} are dead.")


def ambush_words(page, actor, now):
    groups = {a.get("group") for a in page.data.get("actors", [])}
    free = next(name for n in range(1, len(groups) + 2) if (name := "Ambush" if n == 1 else f"Ambush {n}") not in groups)
    return {"group": actor.get("group") or free, "words": "Something moves behind you. It's an ambush!"}


def ambush(page, actor, now):
    data, group = page.data, now["group"]
    if any(group in areastory.fought_groups(row) for row in data.get("triggers", [])):
        raise ValueError(f"There is a trigger for {group} already. Change it on the Triggers page, or use another name.")
    flag = areaeditflags.make(page, areaeditflags.unused(data, f"{group}: sprung"))
    actor.pop("sight", None)  # (who attacks on sight can have none)
    actor.update(mood="hostile", group=group)
    data.setdefault("triggers", []).append({"rect": [int(n) for n in now["box"].split()], "unless": flag, "actions": [
        {"set": flag}, {"message": now["words"]}, {"ambush": group}]})


def shop_words(page, actor, now):
    return {"greeting": "Come closer! Everything here is for sale."}


def shop(page, actor, now):
    from . import areaeditstory as story
    actor.update(mood="merchant", talk=story.parse(
        f"Line {now['greeting']}\nAnswer @goods   Show me your goods.\nAnswer end Not today.\n\nLine @goods\nshop", True))


def villager_words(page, actor, now):
    return {"greeting": "New faces! We don't get many.", "ask": "What do you do here?", "answer": "I haul water, same as my father did.",
            "ask2": "What lies out there?", "answer2": "Sand, and things that eat you. I stay home."}


def villager(page, actor, now):
    from . import areaeditstory as story
    menu = [f"Answer @one   {now['ask']}", f"Answer @two   {now['ask2']}", "Answer end Goodbye."]
    actor.update(mood="talk", talk=story.parse("\n".join([
        f"Line {now['greeting']}", *menu, "", f"Line @one {now['answer']}", menu[1], menu[2], "",
        f"Line @two {now['answer2']}", menu[0], menu[2]]), True))


def chest_words(page, actor, now):
    return {"key": "Chest Key"}


def chest(page, actor, now):
    from . import areaeditstory as story
    data = page.data
    actor["loot"] = [*actor.get("loot", []), *([story.parse_item(now["item"])] if now["item"] else [])]
    lock = {"skill": "open locks"}
    if now["lock"] == "key":
        limit = 15 if page.stock.game == "wotr" else 24
        if len(now["key"]) > limit:
            raise ValueError(f"Keep the key's name to {limit} letters.")
        items = data.setdefault("items", {})
        plain = re.sub(r"[^a-z0-9]+", "-", now["key"].lower()).strip("-") or "key"
        name = next(words for n in range(1, len(items) + 2) if (words := plain if n == 1 else f"{plain}-{n}") not in items)
        items[name] = {"name": now["key"], "base": KEY[page.stock.game], "quest": True}
        lock = {"has": {"item": name}}
    actor.update(lock=lock)
    actor.pop("trap", None)
    if now["trap"] == "yes":
        actor["trap"] = True


KINDS = (
    Kind("Wants an item brought back", CREATURE, "Brings the talk, two flags and a quest in the Journal. Put the item in a chest, or on somebody as loot.",
         (("item", "The item", "item"), text("name", "The quest's name", 60), *PAY, *QUEST), bring_words, bring),
    Kind("Wants a group beaten", CREATURE, "Brings the talk, two flags and a quest in the Journal. Place the group and name it first.",
         (("group", "The group", "group"), text("name", "The quest's name", 60), *PAY, *QUEST), beat_words, beat),
    Kind("Lies in ambush", CREATURE, "Nobody is there until the party walks into the box. Give others the same group name on the Placement page, and "
         "they come too.", (("box", "Where the party walks in", "box"), text("group", "The group's name", 25), text("words", "The party is told")),
         ambush_words, ambush),
    Kind("Shopkeeper", CREATURE, "Choose the goods on the page afterwards.", (text("greeting", "They say first"),), shop_words, shop),
    Kind("Answers two questions", CREATURE, "", (text("greeting", "They say first"), text("ask", "The party asks", 46), text("answer", "They answer"),
         text("ask2", "The party asks too", 46), text("answer2", "They answer")), villager_words, villager),
    Kind("Locked chest", CONTAINER, "A new key goes on the Items page. Put it in another chest, or on somebody as loot.",
         (("lock", "It opens", "choice", {"to a thief's skill": "skill", "with a new key": "key"}), ("key", "The key's name", "text", 24),
          ("trap", "Trapped", "choice", {"No": "no", "Yes": "yes"}), ("item", "First thing in it", "item?")), chest_words, chest),
)


def offered(kind, number=0):
    return [row for row in KINDS if row.of == kind]


class Ready:
    """The window. AT: where the placement stands; KINDS: what it can be; ROLE: what it is now."""

    def __init__(self, page, at, kinds, role):
        self.page, self.at, self.kinds, self.role = page, at, kinds, role
        self.kind, self.first = None, {}
        menu = page.menu
        self.window, body = menu.dialog(page.window, "Ready-made")
        lists = tk.Frame(body, bg=NIGHT)
        lists.pack()
        self.names = page.listing(lists, [kind.title for kind in kinds], 28, 8)
        self.names.master.pack(anchor="n")
        side = tk.Frame(lists, bg=NIGHT, width=700, height=430 if len(kinds) > 1 else 220)
        side.pack(side="left", padx=(10, 0))
        side.pack_propagate(False)
        self.form = areaeditadd.Form(page, self.window, side)
        self.form.frame.pack(anchor="nw")
        self.note = tk.Label(side, text=" ", bg=NIGHT, fg=INK, font=("Helvetica", -15), wraplength=680, justify="left")
        self.note.pack(anchor="w", pady=(8, 0))
        bar = tk.Frame(body, bg=NIGHT)
        bar.pack(pady=(10, 0))
        menu.button(bar, "Make it", self.make, active=True).pack(side="left", padx=4)
        menu.button(bar, "Cancel", self.window.destroy).pack(side="left", padx=4)
        self.names.bind("<<ListboxSelect>>", lambda e: self.choose())
        self.names.selection_set(0)
        self.timer = None
        self.names.bind("<Destroy>", lambda e: self.timer and self.window.after_cancel(self.timer))
        self.choose()
        menu.show(self.window)
        self.watch()

    def actor(self):
        return next((a for a in self.page.data.get("actors", []) if a["at"] == self.at), {"at": self.at})

    def choose(self):
        if self.names.curselection():
            self.kind, self.first = self.kinds[self.names.curselection()[0]], {}
            self.form.show(self.kind.fields)
            for key, _, kind, *_ in self.kind.fields:
                if kind == "text":
                    self.form.fields[key].configure(width=52)
            self.note.configure(text=self.kind.note or " ")
            self.fill()

    def fill(self):
        """Write the first words of each text box, for what the others say now. One somebody has changed stays."""
        fields = self.form.fields
        for key, words in self.kind.first(self.page, self.actor(), {k: f.get().strip() for k, f in fields.items()}).items():
            if fields[key].get() == self.first.get(key, "") != words:
                fields[key].delete(0, "end")
                fields[key].insert(0, words)
                self.first[key] = words

    def watch(self):
        self.fill()
        self.timer = self.window.after(300, self.watch)

    def make(self):
        page, self.held = self.page, None
        try:
            self.fill()
            now = self.form.read()
            page.kept()
            page.changed()
        except page.errors as error:
            return messagebox.showerror("Ready-made", str(error), parent=self.window)
        old = self.actor()
        from . import areaeditstory as story
        if old.get("talk") and old["talk"] not in (story.SAMPLE, story.HEALER) and not messagebox.askyesno(
                "Ready-made", "Replace what they say now?", parent=self.window):
            return
        before = copy.deepcopy(page.data)
        new = {"at": self.at, **{key: old[key] for key in KEEPS if key in old}}
        actors = page.data.setdefault("actors", [])
        try:
            if old in actors:
                actors.remove(old)
            actors.append(new)
            self.kind.build(page, new, now)
        except page.errors as error:
            page.data = before
            return messagebox.showerror("Ready-made", str(error), parent=self.window)
        self.window.destroy()
        page.flush = None
        page.switch(page.placement)
