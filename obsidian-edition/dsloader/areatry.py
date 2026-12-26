"""A talk run as the game would run it, away from the game: the area editor's Try the talk."""
import copy
from collections import namedtuple

from . import areastory, areatalk

FULL = "You can't carry any more!"
POOR = "You do not have enough money."
NO_REST = "You cannot rest here."
MOST = 32767

Control = namedtuple("Control", "kind key words value")  # one thing the window lets the player change
Reply = namedtuple("Reply", "words answer")  # ANSWER: a line's answer by its place, "end" for the game's Goodbye, or yes or no


class Asked(Exception):
    """A question the player has not answered yet."""


class World:
    """What is so while a talk runs. Every test it can't work out for itself is a tick."""

    def __init__(self, game, hour=8, flags=(), money=100, rest=True):
        self.game, self.hour, self.money, self.full = game, hour, money, False
        self.rest = rest  # (whether the map lets the party rest)
        self.flags, self.counts, self.items, self.ticks = set(flags), {}, {}, set()

    def item(self, ref):
        """One name for an item however the talk writes it."""
        if isinstance(ref, dict) and ref.get("game") == self.game:
            ref = ref["object"]
        return areatalk.written(ref)

    def holds(self, test):
        if isinstance(test, str):
            return test in self.flags
        key, value = next(iter(test.items()))
        if key == "has":
            return self.items.get(self.item(value), 0) > 0
        if key in ("count", "quantity"):
            name, compare, limit = value
            held = self.counts.get(name, 0) if key == "count" else self.items.get(self.item(name), 0)
            return areatalk.COMPARE[compare](held, limit)
        if key == "purse":
            return self.money >= value
        if key == "hour":
            first, last = value
            return (self.hour - first) % 24 < (last - first) % 24
        return areatalk.written(test) in self.ticks

    def passes(self, node):
        return all(self.holds(test) != negate for negate, test in areastory.conditions(node))

    def value(self, kind, key):
        if kind in ("flag", "tick"):
            return key in (self.flags if kind == "flag" else self.ticks)
        if kind in ("count", "item"):
            return (self.counts if kind == "count" else self.items).get(key, 0)
        return getattr(self, kind)

    def change(self, kind, key, value):
        if kind in ("flag", "tick"):
            held = self.flags if kind == "flag" else self.ticks
            if value and kind == "tick" and areatalk.subject(key) == ("race",):  # (nobody is of two)
                held -= {other for other in held if areatalk.subject(other) == ("race",)}
            (held.add if value else held.discard)(key)
        elif kind in ("count", "item"):
            (self.counts if kind == "count" else self.items)[key] = max(0, min(MOST, value))
        else:
            setattr(self, kind, value)


def nodes(lines):
    for line in lines:
        for node in (line, *line.get("answers", [])):
            yield node
            yield from areastory.branches(node)


TICKS = {"race": "The one talking is of race: {}", "class": "The one talking is a {}", "member": "A {} is in the party",
         "skill": "The try to {} works", "chance": "The {}% chance comes up", "dead": "The party has killed all of: {}",
         "gone": "Nobody is left of: {}", "fact": "The game's own fact {}", "letter": "The party stopped letter {}",
         "past": "In Shattered Lands: {}", "festival": "Festival today: {}"}


def tick_words(test, names):
    key, value = next(iter(test.items()))
    if key == "check":
        ability, limit, bonus = value
        return f"The {ability.upper()} {limit} check passes" + (f" ({bonus:+})" if bonus else "")
    if key == "here":
        return f"Alive on this map: {names.get(value, value)}"
    return TICKS[key].format(value) if key in TICKS else f"{key} {value}"


def controls(lines, world, item_words=str, names=None):
    """What the talk asks about or changes, each thing once: flags, then numbers, then the rest in the talk's order."""
    found = {}

    def add(kind, key, words):
        found.setdefault((kind, key), words)

    def item(ref):
        add("item", world.item(ref), f"Carried: {item_words(ref)}")
    for node in nodes(lines):
        for _, test in areastory.conditions(node):
            if isinstance(test, str):
                add("flag", test, test)
                continue
            key, value = next(iter(test.items()))
            if key == "count":
                add("count", value[0], value[0])
            elif key in ("has", "quantity"):
                item(value if key == "has" else value[0])
            elif key == "purse":
                add("money", None, "The party's ceramics")
            elif key == "hour":
                add("hour", None, "Hour of the day, 0 to 23")
            else:
                add("tick", areatalk.written(test), tick_words(test, names or {}))
        for action in node.get("actions", []):
            key, value = next(iter(action.items()))
            if key in ("set", "clear"):
                add("flag", value, value)
            elif key in ("add", "sub", "setcount"):
                add("count", value[0], value[0])
            elif key in ("give", "take", "offer"):
                for ref in value["give"] if key == "offer" else (value,):
                    item(ref)
                if key != "take":
                    add("full", None, "The pack is full")
            elif key in ("money", "pay", "heal"):
                add("money", None, "The party's ceramics")
    order = ("flag", "count", "item", "money", "hour", "tick", "full")
    return [Control(kind, key, words, world.value(kind, key))
            for (kind, key), words in sorted(found.items(), key=lambda each: order.index(each[0][0]))]


END = "end"  # (Trial.edits: once the page has run through)


class Trial:
    """One conversation. `heard` is what the last reply led to, as (kind, words): "said", "voice" (someone else),
    "told" (the message box), "asked" (a yes or no) or "done" (what the game does, in the writer's own
    words). `replies` is what can be answered."""

    def __init__(self, talk, world, merchant=False, item_words=str):
        self.lines, self.world, self.merchant, self.item_words = areastory.numbered(talk), world, merchant, item_words
        for i, line in enumerate(self.lines, 1):
            for answer in line.get("answers", []):
                if not 1 <= answer.get("next", 1) <= len(self.lines):
                    raise ValueError(f"Line {i} leads to line {answer['next']}, which isn't there")
        self.history = []  # what Back goes to: (step, answers, the world before it, the world as it was left, edits)
        self.first = copy.deepcopy(world)
        self.begin()

    # ---- what the window calls ----
    def begin(self):
        """Speak to them, with everything as it now stands."""
        self.edits = {}  # {where on the page (`place`): {thing: what it was changed to there by hand}}
        self.go(None, ())

    def again(self):
        self.history = []
        self.first = copy.deepcopy(self.world)
        self.begin()

    def over(self):
        """From the start, with everything as it was then."""
        self.history = []
        self.world = copy.deepcopy(self.first)
        self.begin()

    def choose(self, reply):
        self.history.append((self.step, self.answers, self.before, copy.deepcopy(self.world),
                             copy.deepcopy(self.edits)))
        if isinstance(reply.answer, bool):
            self.world = copy.deepcopy(self.before)
            self.go(self.step, (*self.answers, (self.asked, reply.answer)))
        else:
            self.edits = {}
            self.go((self.line, reply.answer), ())

    def back(self):
        if self.history:
            step, answers, before, after, self.edits = self.history.pop()
            self.world = copy.deepcopy(before)
            self.go(step, answers)
            self.world = after  # (with what was ticked by hand on that page)
            self.show()

    def change(self, control, value):
        """Make one thing so. The page is worked out again from it, unless the page itself is what changed that thing:
        then only the replies are, or it would change it straight back. Such a change is kept for when the page runs
        again, as it does at a yes or no, and made at the same place on it (#1634)."""
        kind, key, *_ = control
        own = self.before.value(kind, key) != self.world.value(kind, key) or any(
            (kind, key) in each for each in self.edits.values())
        self.world.change(kind, key, value)
        if own:
            self.edits.setdefault(self.place(), {})[kind, key] = value
            return self.show()
        self.before.change(kind, key, value)
        if not self.history:
            self.first.change(kind, key, value)
        self.world = copy.deepcopy(self.before)
        self.go(self.step, self.answers)

    # ---- running ----
    def asking(self):
        """Whether the page waits for a yes or a no."""
        return bool(self.replies) and isinstance(self.replies[0].answer, bool)

    def place(self):
        """Where the page stands: at a question of the talk's, or at the end of a line."""
        return self.asked if self.asking() else (END, self.line)

    def put_edits(self, place):
        self.passed.add(place)
        for (kind, key), value in self.edits.get(place, {}).items():
            self.world.change(kind, key, value)

    def go(self, step, answers):
        """STEP: None to greet, or (a line, the answer picked there). ANSWERS: (a question, yes or no) for those given."""
        self.step, self.before = step, copy.deepcopy(self.world)
        self.heard, self.replies, self.ended = [], [], ""
        self.waiting, self.passed, self.asked = list(answers), set(), None
        self.run(step)
        # (another greeting may have come up: what was answered or changed at a question it doesn't ask is gone, #1635)
        self.answers = tuple(answers[:len(answers) - len(self.waiting)])
        self.edits = {place: made for place, made in self.edits.items() if place in self.passed}

    def run(self, step):
        self.line = self.line if step else None
        try:
            if step is None:
                line = next((i for i in areastory.greetings(self.lines) if self.world.passes(self.lines[i-1])), None)
                if line is None:
                    self.ended = "Nothing happens: no greeting's tests pass."
                    return
            else:
                line, picked = step
                node = {} if picked == "end" else self.lines[line-1]["answers"][picked]
                self.line = line
                self.act(node.get("actions", []))
                line = node.get("next")
                if line is None:
                    self.ended = "The talk ends."
                    return
                if not self.world.passes(self.lines[line-1]):
                    self.ended = f"The talk stops short: line {line}'s own tests don't pass."
                    return
            self.line = line
            node = self.lines[line-1]
            if node.get("text") or not self.merchant:
                self.heard.append(("said", node.get("text", "").strip()))
            self.act(node.get("actions", []))
        except Asked as question:
            self.heard.append(("asked", str(question)))
            self.replies = [Reply("Yes", True), Reply("No", False)]
            return
        self.put_edits((END, self.line))
        self.show()

    def show(self):
        """The replies as things now stand."""
        if self.ended or self.asking():
            return
        answers = self.lines[self.line-1].get("answers", [])
        self.replies = [Reply(answer["text"].strip(), i) for i, answer in enumerate(answers) if self.world.passes(answer)]
        if answers and all(list(areastory.conditions(answer)) for answer in answers):
            self.replies.append(Reply("Goodbye.", "end"))
        if not answers:
            self.ended = "The talk ends."

    def act(self, actions):
        for action in actions:
            key, value = next(iter(action.items()))
            getattr(self, "do_" + key, self.other)(value, action)

    def other(self, value, action):
        from . import areaeditstory
        self.heard.extend(("done", words) for words in areaeditstory.steps([action]))

    def do_when(self, branch, action):
        if "ask" in branch:
            self.put_edits(id(branch))
            if not self.waiting or self.waiting[0][0] != id(branch):
                self.asked = id(branch)
                raise Asked(branch["ask"])
            self.heard.append(("asked", branch["ask"]))
            yes = self.waiting.pop(0)[1]
        else:
            yes = self.world.passes(branch)
        self.act(branch.get("actions" if yes else "else") or [])

    def do_offer(self, offer, action):
        if not self.world.full:
            for ref in offer["give"]:
                self.gain(ref)
        self.act(offer.get("else" if self.world.full else "actions") or [])

    def gain(self, ref):
        key = self.world.item(ref)
        self.world.change("item", key, self.world.value("item", key) + 1)
        self.heard.append(("done", f"The party gets {self.item_words(ref)}"))

    def do_give(self, ref, action):
        if not self.world.full:
            self.gain(ref)
        elif not self.world.value("item", self.world.item(ref)):  # (the game says so only when they have none)
            self.heard.append(("told", FULL))

    def do_take(self, ref, action):
        key = self.world.item(ref)
        if self.world.value("item", key):
            self.world.change("item", key, self.world.value("item", key) - 1)
            self.heard.append(("done", f"The party hands over {self.item_words(ref)}"))

    def do_set(self, name, action):
        self.world.change("flag", name, True)
        self.other(name, action)

    def do_clear(self, name, action):
        self.world.change("flag", name, False)
        self.other(name, action)

    def do_add(self, value, action):
        name, amount = value
        self.world.change("count", name, self.world.value("count", name) + amount)
        self.other(value, action)

    def do_sub(self, value, action):
        name, amount = value
        self.world.change("count", name, self.world.value("count", name) - amount)
        self.other(value, action)

    def do_setcount(self, value, action):
        self.world.change("count", *value)
        self.other(value, action)

    def do_money(self, amount, action):
        self.world.money += amount
        self.other(amount, action)

    def do_pay(self, price, action):
        if self.world.money < price:
            self.heard.append(("told", POOR))
            return
        self.world.money -= price
        self.other(price, action)

    do_heal = do_pay

    def do_rest(self, hours, action):
        if not self.world.rest:
            self.heard.append(("told", NO_REST))
            return
        self.world.hour = (self.world.hour + (8 if hours is True else hours)) % 24
        self.other(hours, action)

    def do_message(self, words, action):
        self.heard.append(("told", words))

    def do_say(self, words, action):
        self.heard.append(("said", words))

    def do_voice(self, value, action):
        self.heard.append(("voice", value["text"]))

    def do_shop(self, value, action):
        self.heard.append(("done", "The shop opens."))
