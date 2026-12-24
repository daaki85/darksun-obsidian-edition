"""The game's own scripts in plain words, step by step.

Reader(stock) turns a part of a script (a talk, a trigger, a use) into Lines: short sentences,
indented under their tests, with the parts it calls written out where they are called. No Tk here.
A command nobody has worked out yet is shown as "Step 5Bh (meaning not known)" and never guessed.
What each command does, and how sure that is: DEVELOPMENT-AREAS.md, What's here.
"""
from collections import Counter
from dataclasses import dataclass, field, replace
from functools import cached_property

from . import areahooks, game, gpl, journal, quests, ravlog

NOBODY, EVERY = 9999, 32767
OFF_MAP = 255  # Command 5Eh's area for a figure taken off the map.
MORE, CLEAR = ("var", 0x86, 2), ("var", 0x86, 3)
TOLD = 98  # Command 4Fh's window for narration. 115 is speech.
STEPS_BELOW, STOP = "Does these steps:", "Stops here."
DEEPEST, LONGEST = 8, 900  # calls inside calls, and lines in one explanation

TEXT, LOCAL, BIG, FIXED, NUMBER, SPECIAL, BIG_SAVED, FLAG, YES = 1, 2, 5, 6, 7, 9, 10, 13, 14
BOOLEANS = (FLAG, YES)
SPECIALS = {
    32: "a fight is on", 33: "the found column", 34: "the found row", 36: "the area number",
    37: "the active character", 38: "the one this runs for", 39: "the one spoken to or used",
    40: "the one just made", 41: "the clock (seconds)", 42: "the party's money", 43: "the item looked at",
    44: "the one just found"}
OBJECTS = {0: "the active character", 0x8025: SPECIALS[37], 0x8026: SPECIALS[38], 0x8027: SPECIALS[39], 0x8028: SPECIALS[40],
           0x802B: SPECIALS[43], 0x802C: SPECIALS[44]}
OPPOSITE = {"==": "!=", "!=": "==", ">": "<=", "<=": ">", "<": ">=", ">=": "<"}
COMPARED = {"==": "is", "!=": "is not", ">": "is more than", "<": "is less than", ">=": "is at least",
            "<=": "is at most"}
ORDERS = {11: "following someone", 15: "walking somewhere", 18: "hunting the party"}
SIDES = {"sl": {1: "the party's side", 2: "the foes' side", 4: "no side"},
         "wotr": {1: "the party's side", 7: "the foes' side"}}
SEXES = {1: "male", 2: "female"}

# {field: its name} of a creature or thing. Those left out are shown by number.
FIELDS = {
    "sl": {(19,): "name", (72,): "kind", (0,): "kind", (74,): "side", (71, 17): "classes", (71, 20): "race",
           (71, 21): "sex", **{(23+i,): name for i, name in enumerate(gpl.ABILITIES)}},
    "wotr": {(34,): "name", (0,): "kind", (25,): "own number", (15, 40): "classes", (15, 41): "race",
             (15, 42): "sex", **{(26+i,): name for i, name in enumerate(gpl.ABILITIES)}}}

BLOCKS = (0x15, 0x17, 0x18, 0x19, 0x27, 0x29, 0x31, 0x3E, 0x3F, 0x61, 0x63, 0x64, 0x67)
SILENT = {0x2A, 0x2B, 0x51}  # the narration window, its Press continue, and a new line in it
VERBS = {0x01: "Divides {1} by {0}", 0x11: "Multiplies {1} by {0}"}
EVENTS = {0x1B: "When {2} sees the party", 0x1C: "When {2} loses sight of the party",
          0x65: "When {2} is attacked", 0x66: "When {2} is looked at", 0x6C: "When {2} is picked up",
          0x6D: "When {2} is used", 0x6E: "When {2} is talked to", 0x6F: "When {2} has nothing to do"}
AT_PLACE = (0x68, 0x69, 0x6A, 0x6B)  # A square, a square's door, a box, a box's door.
ALL_ACTIONS = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20}
ACTIONS = {"sl": ALL_ACTIONS | {16}, "wotr": ALL_ACTIONS | {16, 21, 23, 24, 26, 27, 28, 29, 30, 33, 34, 37, 38, 40,
                                                          44, 45, 46, 47, 48, 49, 50}}
TRIED = (0x25, 0x2F, 0x39, 0x5C)  # these act, and answer whether they could
ANSWERS = (0x0F, 0x10, 0x1A, 0x1E, 0x1F, 0x20, 0x33, 0x3D, 0x49, 0x52, 0x59, 0x5A, 0x5B, 0x80)
KNOWN = {*BLOCKS, *SILENT, *VERBS, *EVENTS, *AT_PLACE, 0x02, 0x03, 0x06, 0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0E, 0x0F,
         0x10, 0x12, 0x13, 0x14, 0x16, 0x1A, 0x1D, 0x1E, 0x1F, 0x20, 0x21, 0x22, 0x24, 0x25, 0x2D, 0x2F, 0x30, 0x33,
         0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x3C, 0x3D, 0x40, 0x41, 0x42, 0x48, 0x49, 0x4F, 0x50, 0x52, 0x54,
         0x59, 0x5A, 0x5B, 0x5C, 0x5D, 0x5E, 0x70, 0x76, 0x77, 0x78, 0x79, 0x7A, 0x7B, 0x7C, 0x7D, 0x7E, 0x7F, 0x80}


@dataclass
class Line:
    depth: int
    text: str
    known: bool = True
    part: tuple = None  # ("GPL ", script, offset) when the lines under this one are that part's


@dataclass
class Block:
    kind: str  # if, loop or switch
    line: int  # where its first line went
    subject: object = None
    case: bool = False
    end: int = 0  # the offset its first test skips to


@dataclass
class Walk:
    """One explanation under way."""
    lines: list = field(default_factory=list)
    seen: set = field(default_factory=set)
    again: set = field(default_factory=set)
    said: list = None  # [depth, window, words] not written yet: speech comes in pieces


def constant(term):
    return term[1] if isinstance(term, tuple) and term[0] == "n" else None


def unknown(op, game_name):
    """The name of a command (or of 22h's action) whose meaning isn't known, else None."""
    if op.code not in KNOWN:
        return f"Step {op.code:02X}h"
    if op.code == 0x22:
        action = constant(op.args[0])
        if action not in ACTIONS[game_name]:
            return f"Action {action}" if action is not None else "Action set by a number"
    return None


def fold(parts):
    """An expression's tokens as (left, operator, right) trees, left to right as the brackets say."""
    at = 0

    def term():
        nonlocal at
        part = parts[at]
        at += 1
        if part == "(":
            inner = group()
            at += 1  # its closing bracket
            return inner
        return fold(part[1]) if isinstance(part, tuple) and part[0] == "expr" else part

    def group():
        nonlocal at
        left = term()
        while at < len(parts) and parts[at] != ")":
            operator = parts[at]
            at += 1
            left = (left, operator, term())
        return left
    return group()


WORDS = {"+": "plus", "-": "minus", "*": "times", "/": "divided by", "&": "masked by", "|": "joined with",
         "^": "crossed with"}


def split(tree):
    return tree if isinstance(tree, tuple) and len(tree) == 3 and tree[1] in gpl.OPERATORS else None


def capital(text):
    return text[:1].upper() + text[1:]


def tidy(walk):
    """The lines with a called part's own heading only where a later line or an early stop needs it."""
    lines, dropped = walk.lines, []  # the depths of the headings left out around this line
    for i, line in enumerate(lines):
        while dropped and line.depth <= dropped[-1]:
            dropped.pop()
        body = []
        for below in lines[i+1:]:
            if below.depth <= line.depth:
                break
            body.append(below)
        text = line.text
        if line.part in walk.again:
            text = f"{text.removesuffix(':')} (part {line.part[2]} of script {line.part[1]}):"
        elif text == STEPS_BELOW and not any(below.text == STOP for below in body):
            dropped.append(line.depth)
            continue
        if not body:
            text = text.removesuffix(":")
        yield replace(line, depth=line.depth - len(dropped), text=text)


class Reader:
    def __init__(self, stock):
        self.stock = stock
        self.game = stock.game
        self.rav = stock.game == "wotr"
        self.fields = areahooks.fields(stock.scripts)
        self.decoded = {}
        self.speaker = self.runner = None

    # ---- the scripts ----
    def ops(self, kind, n):
        """Script N's commands and {offset: index}."""
        key = (kind, n)
        if key not in self.decoded:
            data = self.stock.scripts.get(key)
            ops = gpl.decode(data, self.fields) if data else []
            self.decoded[key] = ops, {op.at: i for i, op in enumerate(ops)}
        return self.decoded[key]

    @cached_property
    def quest_words(self):
        """{("flag" or "number", n): the quest it belongs to}, from the quest log's tables."""
        found = {}
        for quest in quests.table(self.game):
            for cond in (*quest.given, *quest.done, *quest.steps):
                if cond[0] != "bit" and not quest.ours:
                    found.setdefault(cond[:2], quest.name)
        return found

    @cached_property
    def effects(self):
        # (the sequel's names are read from the running game: its effects go by number here)
        return {} if self.rav else game.EFFECT_NAMES

    # ---- names ----
    def object(self, n):
        if n == gpl.PARTY:
            return "the party"
        if n == NOBODY:
            return "nobody"
        if n == EVERY:
            return "everything"
        name = self.stock.names.get(abs(n))
        return name if name else f"object {abs(n)}"

    def who(self, term):
        n = constant(term)
        if n is not None:
            return self.object(n)
        if term[0] == "var" and term[1] & 127 == SPECIAL and self.known(term[2]):
            return self.object(self.known(term[2]))
        if term[0] == "op" and term[1].code in (0x1E, 0x1F):
            kind = constant(term[1].args[0])
            return self.object(kind) if kind is not None else self.value(term)
        return self.value(term)

    def known(self, special):
        """The object a game value stands for in the part being explained."""
        return {38: self.runner, 39: self.speaker}.get(special)

    def owner(self, n):
        known = self.known({0x8026: 38, 0x8027: 39}.get(n))
        if known:
            return self.object(known)
        return OBJECTS.get(n) or self.object(n - 65536 if n > 32767 else n)

    def field_name(self, path):
        return FIELDS[self.game].get(tuple(path))

    def variable(self, term):
        kind, n = term[1] & 127, term[2]
        if kind == SPECIAL:
            return SPECIALS.get(n, f"game value {n}")
        label = {TEXT: "text", LOCAL: "number", BIG: "big number", FIXED: "fixed text", NUMBER: "saved number",
                 BIG_SAVED: "saved big number", FLAG: "flag", YES: "note"}.get(kind, f"value of kind {kind},")
        quest = self.quest_words.get(({FLAG: "flag", NUMBER: "number"}.get(kind), n))
        return f"{label} {n}" + (f" (quest: {quest})" if quest else "")

    def value(self, term):
        """A number, a text or a thing, as a noun."""
        tree = split(term)
        if tree:
            left, operator, right = tree
            if operator in WORDS:
                # (read left to right, as the game does; "2 plus 3 times 4" alone would mislead)
                plain = {"+": "+-*/", "-": "+-*/", "*": "*/"}.get(operator, "")
                return f"{self.side(left, plain)} {WORDS[operator]} {self.side(right, ())}"
            return f"whether {self.truth(term)}"
        if term[0] == "expr":
            return self.value(fold(term[1]))
        if term[0] == "n":
            return str(term[1])
        if term[0] == "str":
            return f"“{term[1].strip()}”"
        if term[0] == "var":
            return self.variable(term)
        if term[0] == "field":
            name = self.field_name(term[2])
            label = f"the {name}" if name else "field " + ".".join(map(str, term[2]))
            return f"{label} of {self.owner(term[1])}"
        if term[0] == "op":
            return self.result(term[1])
        return "a value"

    def side(self, term, plain):
        """One side of a sum: in brackets when it is a sum of its own, but for the operators PLAIN."""
        while isinstance(term, tuple) and term[0] == "expr":
            term = fold(term[1])
        tree = split(term)
        return f"({self.value(term)})" if tree and tree[1] not in plain else self.value(term)

    # ---- commands that answer ----
    def question(self, op):
        """(what holds, what holds when it fails) for a command that answers yes or no."""
        code, args = op.code, op.args
        if code in TRIED:
            # 0 is its failure: a gift the pack has no room for is then laid on the floor (SL GPL 5 at 12Eh).
            text = self.sentence(op)
            return f"this works ({text})", f"this fails ({text})"
        if code == 0x33:
            who, _, _, tests = args
            if len(tests) == 1 and tests[0][0] in ((0,) if self.rav else (72, 0)) and tests[0][1] == 4 and tests[0][2]:
                who, item = self.who(who), self.who(tests[0][2])
                return f"{who} carries {item}", f"{who} does not carry {item}"
            return f"{self.who(who)} carries something that fits a search", \
                f"{self.who(who)} carries nothing that fits a search"
        if code == 0x38:
            return "the player answers yes", "the player answers no"
        if code == 0x10:
            a, b, squares = self.who(args[0]), self.who(args[1]), self.value(args[2])
            return f"{a} sees {b} within {squares} squares", f"{a} does not see {b} within {squares} squares"
        if code == 0x1A:
            a, b = map(self.who, args)
            return f"{a} is next to {b}", f"{a} is not next to {b}"
        if code == 0x20:
            return self.masked(args[0], args[1])
        if code == 0x59:
            who, bonus, ability = self.who(args[0]), constant(args[1]), constant(args[2])
            name = gpl.ABILITIES[ability] if ability in range(6) else "ability"
            more = f" ({bonus:+})" if bonus else ""
            article = "an" if name == "INT" else "a"
            return f"{who} passes {article} {name} check{more}", f"{who} fails {article} {name} check{more}"
        if code in (0x5A, 0x5B):
            a, b = map(self.value, args)
            return (f"{a} is the same as {b}", f"{a} is not the same as {b}") if code == 0x5A else \
                (f"{a} contains {b}", f"{a} does not contain {b}")
        if code == 0x22 and constant(args[0]) in (3, 24, 45, 50) and not unknown(op, self.game):
            action, who = constant(args[0]), self.who(args[1])
            if action == 3:
                skill, bonus = constant(args[2]), constant(args[3])
                skill = gpl.SKILLS[skill] if skill in range(len(gpl.SKILLS)) else "skill"
                more = f" ({bonus:+})" if bonus else ""
                return f"{who} succeeds at {skill}{more}", f"{who} fails at {skill}{more}"
            if action == 24:
                effect = self.effect(args[2])
                return f"{who} has {effect}", f"{who} does not have {effect}"
            if action == 45:
                return f"{who} is still moving", f"{who} is not moving"
            return "voices are turned on", "voices are turned off"
        return None

    def result(self, op):
        """What a command gives back, as a noun."""
        name = unknown(op, self.game)
        if name:
            return f"the answer of {name.lower()} (meaning not known)"
        code, args = op.code, op.args
        if code == 0x33:
            answer = self.question(op)[0]
            who, _, item = answer.partition(" carries ")
            return f"how many of {item} {who} carries"
        if code in TRIED:
            return f"the answer of this step ({self.sentence(op)})"
        answer = self.question(op)
        if answer:
            return f"whether {answer[0]}"
        if code == 0x80:
            return f"the distance from {self.who(args[0])} to {self.who(args[1])}"
        if code == 0x52:
            most = constant(args[0])
            return f"a random number from 0 to {self.value(args[0]) if most is None else most}"
        if code in (0x1E, 0x1F):
            return self.who(("op", op)) if constant(args[0]) is not None else f"an object of kind {self.value(args[0])}"
        if code == 0x34:
            return "the next party member"
        if code == 0x49:
            return f"the next thing {self.who(args[0])} carries"
        if code == 0x3D:
            return f"the current order of {self.who(args[0])}"
        if code == 0x0F:
            return f"the state of {self.who(args[0])}"
        if code == 0x41:
            return f"{self.who(args[0])} on this map"
        if code == 0x22:
            action = constant(args[0])
            if action == 20:
                return "the number of others on the map"
            if action == 21:
                return "the number of people in the party"
            if action == 48:
                return self.value(("field", self.number(args[1]), [constant(args[2])]))
        return f"the answer of: {self.sentence(op)}"

    def number(self, term):
        """The object number a field is read by, for a term that names a thing."""
        n = constant(term)
        if n is not None:
            return n
        special = {37: 0x8025, 38: 0x8026, 39: 0x8027, 40: 0x8028, 43: 0x802B, 44: 0x802C}
        if term[0] == "var" and term[1] & 127 == SPECIAL and term[2] in special:
            return special[term[2]]
        return self.value(term)

    def effect(self, term):
        n = constant(term)
        return self.effects.get(n, f"effect {n}") if n is not None else f"effect {self.value(term)}"

    # ---- tests ----
    def is_boolean(self, tree):
        parts = split(tree)
        if parts:
            return parts[1] in ("and", "or", *OPPOSITE)
        if tree[0] == "op":
            return tree[1].code not in (0x33,) and self.question(tree[1]) is not None
        return tree[0] == "var" and (tree[1] & 127 in BOOLEANS or tree[1:] == (0x80 | SPECIAL, 32))

    def masked(self, value, mask, every=False):
        """What holds when any bit of MASK is set in VALUE (with EVERY, when all of them are), and what holds when not."""
        n = constant(mask)
        single = n is not None and n > 0 and not n & n - 1
        if every and not single:
            part = f"every bit of {self.value(mask)} in {self.value(value)} is set"
            return part, f"not {part}"
        classes = value[0] == "field" and self.field_name(value[2]) == "classes"
        if classes and n is not None and n < 2048:
            names = ["cleric"] if n & 15 else []
            names += [label.lower() for i, label in game.CREATION_CLASS_NAMES.items() if i > 1 and n & 1 << i + 2]
            who = self.owner(value[1])
            return f"{who} is a {' or '.join(names)}", f"{who} is not a {' or '.join(names)}"
        if not single:
            part = f"bit of {self.value(mask)} in {self.value(value)} is set"
            return f"any {part}", f"no {part}"
        part = f"bit {n} of {self.value(value)}"
        return f"{part} is set", f"{part} is not set"

    def truth(self, tree, yes=True, nested=False):
        """A test as a clause: what holds when TREE is true (or not, with YES false)."""
        parts = split(tree)
        if not parts:
            if tree[0] == "expr":
                return self.truth(fold(tree[1]), yes, nested)
            if tree[0] == "op":
                answer = self.question(tree[1])
                if answer:
                    return answer[not yes]
            if tree[0] == "n":
                return "always" if bool(tree[1]) == yes else "never"
            if self.is_boolean(tree):
                if tree[1] & 127 == SPECIAL:
                    return "a fight is on" if yes else "no fight is on"
                return f"{self.value(tree)} is {'' if yes else 'not '}set"
            return f"{self.value(tree)} is {'not ' if yes else ''}0"
        left, operator, right = parts
        if operator in ("and", "or"):
            word = operator if yes else {"and": "or", "or": "and"}[operator]
            text = f"{self.joined(left, operator, yes)} {word} {self.joined(right, operator, yes)}"
            return f"({text})" if nested else text
        if operator in OPPOSITE:
            return self.compared(left, operator if yes else OPPOSITE[operator], right)
        if operator == "&":
            return self.masked(left, right)[not yes]
        return f"{self.value(tree)} is {'not ' if yes else ''}0"

    def joined(self, tree, operator, yes):
        parts = split(tree)
        return self.truth(tree, yes, bool(parts) and parts[1] in ("and", "or") and parts[1] != operator)

    def compared(self, left, operator, right):
        n = constant(right)
        masked = split(left)
        found = left[0] == "op" and self.question(left[1]) is not None
        if n == 0 and operator in ("==", "!=", ">", "<=") and (self.is_boolean(left) or found or
                                                               masked and masked[1] == "&"):
            return self.truth(left, operator in ("!=", ">"))
        if n == 1 and operator in ("<", ">=") and found:
            return self.truth(left, operator == ">=")
        if n == 1 and operator in ("==", "!=") and self.is_boolean(left):
            return self.truth(left, operator == "==")
        if masked and masked[1] == "&" and operator in ("==", "!=") and right == masked[2]:
            return self.masked(masked[0], masked[2], every=True)[operator == "!="]
        if left[0] == "op" and left[1].code == 0x80:
            a, b = map(self.who, left[1].args)
            if n == 999 and operator in ("==", "!=", "<"):
                return f"{b} is {'not ' if operator == '==' else ''}on the map"
            word = {"==": "exactly ", "!=": "not exactly ", "<": "less than ", "<=": "at most ", ">": "more than ",
                    ">=": "at least "}[operator]
            return f"{a} is {word}{self.value(right)} squares from {b}"
        if left[0] == "op" and left[1].code == 0x33:
            who, _, item = self.question(left[1])[0].partition(" carries ")
            word = {"==": "exactly ", "!=": "a number other than ", "<": "fewer than ", "<=": "at most ",
                    ">": "more than ", ">=": "at least "}[operator]
            return f"{who} carries {word}{self.value(right)} of {item}"
        if left[0] == "op" and left[1].code == 0x3D and operator in ("==", "!=") and n in ORDERS:
            return f"{self.who(left[1].args[0])} is {'' if operator == '==' else 'not '}{ORDERS[n]}"
        return f"{self.value(left)} {COMPARED[operator]} {self.meaning(left, right)}"

    def meaning(self, subject, value):
        """VALUE as SUBJECT is compared with it: a kind of object, a race or a side by its name."""
        n = constant(value)
        name = self.field_name(subject[2]) if subject[0] == "field" else None
        if subject[0] == "op" and subject[1].code == 0x22 and constant(subject[1].args[0]) == 48:
            name = self.field_name([constant(subject[1].args[2])])
        special = subject[0] == "var" and subject[1] & 127 == SPECIAL
        if n is not None:
            if name == "kind" or special and subject[2] in (37, 38, 39, 40, 43, 44):
                return self.object(n)
            if special and subject[2] == 36:
                return self.area(value)
            if name == "race" and n in game.RACE_NAMES:
                return game.RACE_NAMES[n]
            if name == "sex" and n in SEXES:
                return SEXES[n]
            if name == "side" and n in SIDES[self.game]:
                return SIDES[self.game][n]
            return str(n)
        return self.who(value)

    def area(self, term):
        n = constant(term)
        if n is None:
            return f"the area {self.value(term)}"
        name = (ravlog.REGIONS if self.rav else journal.SL_REGIONS).get(n)
        return f"area {n}" + (f" ({name})" if name else "")

    # ---- single steps ----
    def place(self, term_x, term_y):
        return f"{self.value(term_x)}, {self.value(term_y)}"

    def part(self, start, script):
        return f"script {self.value(script)}, part {self.value(start)}"

    def register(self, op):
        code, args = op.code, op.args
        if code in AT_PLACE:
            where = self.place(*args[:2]) + (f" ({self.value(args[2])} by {self.value(args[3])})"
                                             if code in (0x6A, 0x6B) else "")
            at = 2 if code in (0x68, 0x69) else 4
            return f"When someone steps at {where}: {self.part(*args[at:at+2])}"
        if code == 0x70:
            start, script = args[2:4]
            text = f"When {self.who(args[0])} is used on {self.who(args[1])}"
        else:
            start, script = args[:2]
            text = EVENTS[code].replace("{2}", self.who(args[2]))
        if constant(start) == constant(script) == 0:
            return f"Clears what happens {text[0].lower()}{text[1:]}"
        return f"{text}: {self.part(start, script)}"

    def action(self, args):
        n, a, b = constant(args[0]), args[2], args[3]
        x, y = constant(a), constant(b)
        # (most take a thing first; the rest pass anything there)
        who = self.who(args[1])
        if n == 2:
            return f"{'Closes' if x == 1 else 'Opens'} {who}" if x in (0, 1) else f"Opens or closes {who}"
        if n == 16:
            return f"Sets the music to {self.value(a)}" if not self.rav else "Sets the music (does nothing here)"
        if n == 18:
            side = SIDES[self.game].get(x) or f"side {self.value(a)}"
            return f"Puts {who} on {side}"
        if n == 23:
            return f"Gives {who} {self.effect(a)}"
        if n == 40:
            return f"Ends {'some effects' if x == 255 else self.effect(a)} on {who}"
        if n == 49:
            path = [constant(a)]
            subject = ("field", self.number(args[1]), path)
            name = self.field_name(path)
            return f"Sets {f'the {name}' if name else f'field {self.value(a)}'} of {who} to {self.meaning(subject, b)}" + \
                ("" if name else " (meaning not known)")
        if n == 37:
            return "Shows the screen again" if y == 1 else "Blacks out the screen"
        texts = {
            1: "Heals the whole party, the fallen too", 4: "The party rests",
            5: f"Changes the look of {who}", 6: f"Plays cinematic {self.value(a)}",
            7: f"Sets off a trap ({who}) at {self.place(a, b)}", 8: "Brings in wandering monsters",
            9: f"Turns {who} into {self.who(a)}", 10: f"Blocks the way at {self.place(a, b)}",
            11: f"Clears the way at {self.place(a, b)}", 12: f"Blocks the view at {self.place(a, b)}",
            13: f"Clears the view at {self.place(a, b)}", 14: "Sets up an arena fight",
            15: "Gives the player the walking pointer", 17: f"Shows {who} at {self.place(a, b)}",
            19: "Ends the game", 20: "Counts the others on the map", 21: "Counts the party",
            26: "Tints the screen", 27: "Shakes the screen", 28: "Sets the shop's prices",
            29: "Puts this script's numbers aside", 30: "Takes this script's numbers back",
            33: "Sets how far the view may move", 34: "Changes the part of the map in use",
            38: f"Moves the view to {self.place(a, b)}", 44: f"Plays recorded speech {self.value(a)}",
            46: "Shows an effect" + ("" if constant(args[1]) == NOBODY else f" from {who}"), 47: "Sets where the next effect goes",
            48: f"Reads field {self.value(a)} of {who}"}
        if n in texts:
            return texts[n]
        return None

    def assigned(self, value, to):
        n = constant(value)
        if to[0] == "field":
            name = self.field_name(to[2])
            return f"Sets {self.value(to)} to {self.meaning(to, value)}" + ("" if name else " (meaning not known)")
        if to[1] & 127 in BOOLEANS and n in (0, 1):
            return f"{'Sets' if n else 'Clears'} {self.variable(to)}"
        if value[0] == "op":
            answer = self.question(value[1])
            if answer and value[1].code not in (0x33, *TRIED):
                return f"Notes in {self.variable(to)} whether {answer[0]}"
        if to[1] & 127 == SPECIAL and to[2] in (37, 38, 39, 40, 44):
            return f"Makes {self.variable(to)} {self.who(value)}"
        return f"Sets {self.variable(to)} to {self.value(value)}"

    def sentence(self, op):
        """One command in plain words. None for one with nothing to tell."""
        name = unknown(op, self.game)
        if name:
            return f"{name} (meaning not known)"
        code, args = op.code, op.args
        if code in EVENTS or code in AT_PLACE or code == 0x70:
            return self.register(op)
        if code in SILENT:
            return None
        if code == 0x22:
            answer = self.question(op)
            return f"Checks whether {answer[0]}" if answer else self.action(args)
        if code in (0x02, 0x03, 0x06):
            return f"{'Adds 1 to' if code == 0x06 else 'Takes 1 from'} {self.value(args[0])}"
        if code in (0x01, 0x11, *range(0x76, 0x80)):
            return self.arithmetic(code, *args)
        if code == 0x16:
            return self.assigned(*args)
        if code == 0x40:
            return self.assigned(args[1], args[0])
        if code == 0x0B:
            if constant(args[1]) == 1000:
                return f"Kills {self.who(args[0])}"
            return f"Hurts {self.who(args[0])} for {self.value(args[1])} percent of full hit points"
        if code == 0x0C:
            n = constant(args[0])
            if n is None:
                return f"Changes the party's money by {self.value(args[0])}"
            return f"{'Takes' if n < 0 else 'Gives the party'} {abs(n)} ceramic{' from the party' if n < 0 else ''}"
        if code in (0x39, 0x5C):
            return self.handed(code, *args)
        if code == 0x25:
            thing = self.many(args[1], args[0])
            if constant(args[2]) == OFF_MAP:
                return f"Makes {thing}, off the map"
            return f"Brings in {thing} at {self.place(*args[2:4])}"
        if code == 0x5E:
            who, area = self.who(args[0]), constant(args[1])
            if area == OFF_MAP:
                return f"Takes {who} off the map"
            return f"Moves {who} to {self.area(args[1])} at {self.place(*args[2:4])}"
        if code == 0x54:
            n = constant(args[0])
            return "Hides the portrait" if n == 0 else f"Shows portrait {self.value(args[0])}"
        if code == 0x21:
            return f"Gives {self.experience(args[1])} experience to {self.gainer(args[0])}"
        who = [self.who(a) if isinstance(a, tuple) else "" for a in args]
        value = [self.value(a) if isinstance(a, tuple) else "" for a in args]
        texts = {
            0x08: "{0} hunts the party", 0x09: "Finds the square of {0}", 0x0A: "Sets {v0} to {v1}",
            0x0E: "Turns that test around", 0x12: "Goes on at part {v0}", 0x1D: "{0} stops watching for the party",
            0x24: "Opens the shop of {0}", 0x2D: "Takes hit points from {0}: {v1}", 0x2F: "{2} drops {1}",
            0x30: "Minutes of game time pass: {v0}", 0x34: "Takes the next party member", 0x35: "Starts a fight",
            0x36: "{0} runs away", 0x37: "{1} follows {0}", 0x38: "Asks the player yes or no",
            0x3A: "{1} goes to {0}", 0x3C: "{2} walks to {v0}, {v1}", 0x41: "Looks for {0} on this map",
            0x42: "Asks the player to type {v0}", 0x5D: "Plays sound {v0}", 0x13: "Does part {v0}",
            0x14: "Does script {v1}, part {v0}", 0x50: "Says {v1}"}
        if code in texts:
            text = texts[code]
            for i, word in enumerate(value):
                text = text.replace(f"{{v{i}}}", word)
            for i, word in enumerate(who):
                text = text.replace(f"{{{i}}}", word)
            return capital(text)
        if code in ANSWERS:
            return f"Looks up {self.result(op)}"
        return f"Step {code:02X}h, out of its place"

    def gainer(self, term):
        return "the party" if constant(term) == gpl.PARTY else self.who(term)

    def experience(self, term):
        return self.value(term)

    def arithmetic(self, code, first, second):
        """76h to 7Fh: a number, then what it is changed by."""
        if code in (0x01, 0x79, 0x7D):
            return f"Divides {self.value(first)} by {self.value(second)}"
        if code in (0x11, 0x78, 0x7C):
            return f"Multiplies {self.value(first)} by {self.value(second)}"
        if code in (0x76, 0x7A, 0x7E):
            return f"Adds {self.value(second)} to {self.value(first)}"
        return f"Takes {self.value(second)} from {self.value(first)}"

    def many(self, count, thing):
        n, name = constant(count), self.who(thing)
        if n is None:
            return f"{name} (as many as {self.value(count)})"
        return ("every " if n == EVERY else "" if n == 1 else f"{n} ") + name

    def handed(self, code, count, item, who, other):
        thing = self.many(count, item)
        given = "" if constant(other) == NOBODY else self.who(other)
        if code == 0x39:
            return f"Gives {self.who(who)} {thing}" + (f", from {given}" if given else "")
        return f"Takes {thing} from {self.who(who)}" + (f", for {given}" if given else "")

    # ---- whole parts ----
    def explain(self, kind, n, start, speaker=None, runner=None):
        """The Lines of the part of script N starting at START, for the thing SPEAKER that is talked
        to or used, or RUNNER that does something of its own."""
        self.speaker, self.runner = speaker, runner
        walk = Walk()
        walk.seen.add((kind, n, start))
        try:
            self.run(walk, kind, n, start, 0, 0)
            self.flush(walk)
        finally:
            self.speaker = self.runner = None
        if not walk.lines:
            walk.lines.append(Line(0, "Does nothing."))
        return list(tidy(walk))

    def add(self, walk, depth, text, known=True, part=None):
        self.flush(walk)
        if len(walk.lines) < LONGEST:
            walk.lines.append(Line(depth, text, known, part))
        elif len(walk.lines) == LONGEST:
            walk.lines.append(Line(0, "There is more than fits here. Read scripts has all of it."))

    def flush(self, walk):
        if walk.said:
            (depth, window, words), walk.said = walk.said, None
            words = " ".join(words.split())
            if words:
                self.add(walk, depth, f"{'Tells' if window == TOLD else 'Says'}: “{words}”")

    def say(self, walk, depth, op):
        window, text = constant(op.args[0]), op.args[1]
        if text in (MORE, CLEAR):
            self.flush(walk)
            return
        words = text[1] if text[0] == "str" else f"[{self.value(text)}]"
        if walk.said and walk.said[:2] == [depth, window]:
            walk.said[2] += words
        else:
            self.flush(walk)
            walk.said = [depth, window, words]

    def call(self, walk, kind, n, start, depth, calls):
        """Write out a part that another one calls, once: later calls only name it."""
        key = (kind, n, start)
        if start not in self.ops(kind, n)[1]:
            self.add(walk, depth, f"Does script {n}, part {start}.", False)
        elif key in walk.seen:
            walk.again.add(key)
            self.add(walk, depth, f"Does part {start} of script {n}, written out above" if any(
                line.part == key for line in walk.lines) else f"Goes back to the start of script {n}, part {start}")
        elif calls >= DEEPEST or len(walk.lines) >= LONGEST:
            self.add(walk, depth, f"Does part {start} of script {n}")
        else:
            walk.seen.add(key)
            self.add(walk, depth, STEPS_BELOW, part=key)
            first = len(walk.lines)
            self.run(walk, kind, n, start, depth + 1, calls + 1)
            self.flush(walk)
            if len(walk.lines) == first:
                self.add(walk, depth + 1, "Nothing.")

    def menu(self, walk, op, kind, n, depth, calls):
        self.add(walk, depth, "The player can answer:")
        for reply in op.args[0]["replies"]:
            words = reply["text"][1].strip() if reply["text"][0] == "str" else f"[{self.value(reply['text'])}]"
            shown = "" if constant(reply["if"]) else f", if {self.truth(reply['if'])}"
            target = constant(reply["goto"])
            key = (kind, n, target)
            if key in walk.seen or calls >= DEEPEST or target not in self.ops(kind, n)[1]:
                self.add(walk, depth + 1, f"“{words}”{shown}")
                if target in self.ops(kind, n)[1]:
                    self.call(walk, kind, n, target, depth + 2, calls + 1)
                continue
            walk.seen.add(key)
            self.add(walk, depth + 1, f"“{words}”{shown}:", part=key)
            self.run(walk, kind, n, target, depth + 2, calls + 1)
        self.flush(walk)

    def run(self, walk, kind, n, start, depth, calls):
        ops, index = self.ops(kind, n)
        blocks = []
        i = index[start]
        jumped = set()
        while i < len(ops) and len(walk.lines) <= LONGEST:
            op = ops[i]
            i += 1
            code, args = op.code, op.args
            here = depth + sum(2 if block.kind == "switch" and block.case else 1 for block in blocks)
            top = blocks[-1] if blocks else None
            if code in (0x15, 0x19, 0x31):
                # (a few parts leave a test open, and the next part's 19h ends them all the same)
                if not top or code == 0x19 and op.at >= max(block.end for block in blocks):
                    break
                following = ops[i].code if i < len(ops) else None
                # (nothing to skip when the part ends right after)
                if following != 0x67 or ops[i+1].code not in (0x15, 0x31):
                    self.add(walk, here, STOP)
            elif code == 0x18:
                test, turned = args[0], False
                while i < len(ops) and ops[i].code == 0x0E:
                    turned, i = not turned, i + 1
                following = ops[i].code if i < len(ops) else None
                if following == 0x3E:
                    self.add(walk, here, f"If {self.truth(test, not turned)}:")
                    blocks.append(Block("if", len(walk.lines), end=constant(ops[i].args[0]) or 0))
                elif following == 0x63:
                    self.add(walk, here, f"While {self.truth(test, not turned)}, again and again:")
                    blocks.append(Block("loop", len(walk.lines), end=constant(ops[i].args[0]) or 0))
                else:
                    self.add(walk, here, f"Checks whether {self.truth(test, not turned)}")
                    continue
                i += 1
            elif code == 0x3F and not top or code in (0x27, 0x29) and (not top or top.kind != "switch"):
                # Fell out of a branch entered in the middle: on to where it ends.
                target = constant(args[-1])
                if target not in index or target in jumped:
                    break
                jumped.add(target)
                i = index[target]
            elif code == 0x3F:
                self.flush(walk)
                if ops[i].code != 0x67:
                    self.add(walk, here - 1, "Otherwise:")
                top.line, top.end = len(walk.lines), constant(args[0]) or 0
            elif code in (0x67, 0x64):
                self.flush(walk)
                if top:
                    if len(walk.lines) == top.line and code == 0x67:
                        self.add(walk, here, "Nothing.")
                    blocks.pop()
                elif code == 0x64:
                    target = constant(args[0])
                    if target not in index or target in jumped:
                        break
                    jumped.add(target)
                    i = index[target]
            elif code == 0x17:
                self.add(walk, here, f"Depending on {self.value(args[0])}:")
                blocks.append(Block("switch", len(walk.lines), args[0]))
            elif code in (0x27, 0x29):
                self.flush(walk)
                level = here - (2 if top.case else 1) + 1
                subject = split(top.subject) and ("n", 0) or top.subject
                self.add(walk, level, "Anything else:" if code == 0x29 else f"{self.meaning(subject, args[0])}:")
                top.case = True
            elif code == 0x61:
                self.flush(walk)
                if top and top.kind == "switch":
                    blocks.pop()
            elif code in (0x4F, 0x50):
                self.say(walk, here, op)
            elif code == 0x51:
                if walk.said:
                    walk.said[2] += " "
            elif code == 0x48:
                self.menu(walk, op, kind, n, here, calls)
            elif code == 0x13 and constant(args[0]) is not None:
                self.flush(walk)
                self.call(walk, kind, n, constant(args[0]), here, calls)
            elif code == 0x14 and None not in map(constant, args):
                self.flush(walk)
                self.call(walk, "GPL ", constant(args[1]), constant(args[0]), here, calls)
            else:
                text = self.sentence(op)
                if text:
                    self.add(walk, here, text, not any(unknown(o, self.game) for o in gpl.walk(op)))

    def reached(self, kind, n, start):
        """Every command a part can run, with those of the parts it calls."""
        pending, seen, found = [(kind, n, start)], set(), []
        while pending:
            key = pending.pop()
            ops, index = self.ops(*key[:2])
            if key in seen or key[2] not in index:
                continue
            seen.add(key)
            open_blocks = 0
            for op in ops[index[key[2]]:]:
                found.append(op)
                if op.code in (0x3E, 0x63, 0x17):
                    open_blocks += 1
                elif op.code in (0x67, 0x64, 0x61):
                    open_blocks = max(0, open_blocks - 1)
                elif op.code == 0x19 or op.code in (0x15, 0x31) and not open_blocks:
                    break
                elif op.code == 0x13 and constant(op.args[0]) is not None:
                    pending.append((*key[:2], constant(op.args[0])))
                elif op.code == 0x14 and None not in map(constant, op.args):
                    pending.append(("GPL ", constant(op.args[1]), constant(op.args[0])))
                elif op.code == 0x48:
                    pending.extend((*key[:2], constant(r["goto"])) for r in op.args[0]["replies"])
        return found

    def unexplained(self):
        """(commands in all the game's scripts, Counter of those whose meaning isn't known)."""
        total, left = 0, Counter()
        for kind, n in self.stock.scripts:
            if kind in ("GPL ", "MAS "):
                for op in gpl.walk(self.ops(kind, n)[0]):
                    total += 1
                    name = unknown(op, self.game)
                    if name:
                        left[name] += 1
        return total, left
