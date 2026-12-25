"""The shape of a talk: what a line's menu can show, and what asking one question does to the others."""
import json
from functools import lru_cache

from . import areastory

SHOWN = 5  # replies the box has room for: the rest wait under MORE
ROLLS = {"chance", "check", "skill"}  # rolled afresh each time they are asked, so one tells nothing of the next
CLOSED = 2  # questions one answer may not close: with a single one lost the talk has only moved on
NUMBERS = {"count": 32767, "quantity": 32767, "has": 32767, "purse": 32767, "hour": 23}
COMPARE = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b, ">": lambda a, b: a > b, "<": lambda a, b: a < b,
           ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}


def written(value):
    return json.dumps(value, sort_keys=True)


@lru_cache(maxsize=4096)
def subject(fact):
    """What FACT (a test, as `written`) asks about: two tests of one subject can settle each other."""
    test = json.loads(fact)
    if isinstance(test, str):
        return "flag", test
    key, value = next(iter(test.items()))
    if key == "count":
        return key, value[0]
    if key in ("has", "quantity"):
        return "item", written(value if key == "has" else value[0])
    return (key,) if key in ("purse", "hour", "race") else (key, written(value))


@lru_cache(maxsize=4096)
def amount(fact):
    """(most, holds, marks) of a FACT about a number: the values worth trying lie at its MARKS."""
    test = json.loads(fact)
    if isinstance(test, str):
        return None
    key, value = next(iter(test.items()))
    if key not in NUMBERS:
        return None
    if key == "hour":
        first, last = value
        return NUMBERS[key], lambda n: (n - first) % 24 < (last - first) % 24, range(24)
    _, op, limit = value if key in ("count", "quantity") else (None, ">=", 1 if key == "has" else value)
    return NUMBERS[key], lambda n: COMPARE[op](n, limit), (0, limit - 1, limit, limit + 1)


@lru_cache(maxsize=4096)
def agree(facts):
    """Whether FACTS, a frozenset of (negated, a test) about one subject, can all be so at once."""
    if any((not negate, fact) in facts for negate, fact in facts):
        return False
    numbers = [(negate, amount(fact)) for negate, fact in facts]
    if all(number for _, number in numbers):
        marks = {n for _, (most, _, near) in numbers for n in near if 0 <= n <= most}
        return any(all(holds(n) != negate for negate, (_, holds, _) in numbers) for n in marks)
    # (nobody is of two races)
    return subject(next(iter(facts))[1]) != ("race",) or sum(not negate for negate, _ in facts) < 2


def possible(facts):
    about = {}
    for negate, fact in facts:
        about.setdefault(subject(fact), set()).add((negate, fact))
    return all(len(each) == 1 or agree(frozenset(each)) for each in about.values())


def tests(node):
    """NODE's tests as facts, but for the rolls."""
    return frozenset((negate, written(test)) for negate, test in areastory.conditions(node)
                     if not (isinstance(test, dict) and ROLLS & test.keys()))


def touched(action):
    """The subjects that ACTION may change, and the facts that are so once it is done."""
    key, value = next(iter(action.items()))
    if key in ("set", "clear"):
        return {("flag", value)}, {(key == "clear", written(value))}
    if key in ("add", "sub", "setcount"):
        after = {(False, written({"count": [value[0], "==", value[1]]}))} if key == "setcount" else set()
        return {("count", value[0])}, after
    if key in ("give", "take"):
        return {("item", written(value))}, set()
    if key in ("money", "pay", "heal"):
        return {("purse",)}, set()
    if key == "rest":
        return {("hour",)}, set()
    return set(), set()


def after(facts, node):
    """What is known once NODE's actions are done, FACTS being so before."""
    for action in node.get("actions", []):
        branch = areastory.branched(action)
        if branch is None:
            changed, so = touched(action)
        else:  # (either way may have been taken: nothing is known of what one of them changes)
            changed, so = {("item", written(thing)) for thing in branch.get("give", ())}, set()
            for each in (branch, *areastory.branches({"actions": [action]})):
                for one in each.get("actions", []):
                    if areastory.branched(one) is None:
                        changed |= touched(one)[0]
        facts = frozenset(fact for fact in facts if subject(fact[1]) not in changed) | so
    return facts


def most_together(answers, facts):
    """The most of ANSWERS that can show at once when FACTS are so, as a list of them."""
    best = []

    def add(rest, held, facts):
        nonlocal best
        if len(held) > len(best):
            best = held
        for i, answer in enumerate(rest):
            if len(held) + len(rest) - i <= len(best):
                return
            more = facts | tests(answer)
            if possible(more):
                add(rest[i+1:], [*held, answer], more)
    add(answers, [], facts)
    return best


def is_question(answer):
    text = answer.get("text", "").strip()
    return "next" in answer and (text.endswith("?") or text.lower().startswith("tell "))


class Shape:
    """A talk's lines, and what is certain at each of them whichever road led there."""

    def __init__(self, talk):
        self.lines = areastory.numbered(talk)
        self.known = {}  # {a line that can be reached: the facts every road to it has settled}
        todo, before = [], frozenset()
        for i in areastory.greetings(self.lines):
            todo.append((i, before))
            own = tests(self.lines[i-1])
            if len(own) == 1 == len(list(areastory.conditions(self.lines[i-1]))):  # (its one test failed, or it had spoken)
                (negate, fact), = own
                before |= {(not negate, fact)}
        while todo:
            i, facts = todo.pop()
            if not 1 <= i <= len(self.lines) or not possible(facts | tests(self.lines[i-1])):
                continue
            facts = after(facts | tests(self.lines[i-1]), self.lines[i-1])
            if i in self.known:
                facts &= self.known[i]
                if facts == self.known[i]:
                    continue
            self.known[i] = facts
            todo.extend((answer["next"], after(facts | tests(answer), answer)) for answer in self.answers(i) if "next" in answer)

    def answers(self, i):
        """Line I's answers that can show at all."""
        return [answer for answer in self.lines[i-1].get("answers", []) if possible(self.known[i] | tests(answer))]

    def ahead(self, i):
        """Every line that can follow line I, itself among them."""
        found, todo = set(), [i]
        while todo:
            i = todo.pop()
            if i in self.known and i not in found:
                found.add(i)
                todo.extend(answer["next"] for answer in self.answers(i) if "next" in answer)
        return found

    def crowded(self):
        """{line: the most replies it can show}, where something other than the way out is left under MORE."""
        found = {}
        for i, facts in self.known.items():
            answers = self.answers(i)
            shown = most_together(answers, facts)
            if shown and all(list(areastory.conditions(answer)) for answer in answers):
                shown = [*shown, {"text": "Goodbye."}]  # (the game's own, where every answer has a test)
            if len(shown) > SHOWN + 1 or len(shown) == SHOWN + 1 and any(
                    "next" in last and len(most_together(answers[:n], facts | tests(last))) == SHOWN
                    for n, last in enumerate(answers)):  # (some list as long ends with more than the way out)
                found[i] = len(shown)
        return found

    def single(self):
        """The lines whose one reply only leads on to the next line."""
        return sorted(i for i in self.known if len(self.answers(i)) == 1 and "next" in self.answers(i)[0]
                      and not list(areastory.conditions(self.answers(i)[0])))

    def closing(self):
        """{line: (a question, the others beside it that can't be asked any more in this talk once it is)}."""
        found = {}
        for i, facts in self.known.items():
            questions = [answer for answer in self.answers(i) if is_question(answer)]
            for asked in questions if len(questions) > CLOSED else ():
                later = [answer for line in self.ahead(asked["next"]) for answer in self.answers(line)]
                so = after(facts | tests(asked), asked)
                lost = {}
                for other in questions:
                    if other["text"].strip() == asked["text"].strip() or not possible(facts | tests(asked) | tests(other)):
                        continue
                    if not any(other["text"].strip() == answer["text"].strip() or other["next"] == answer.get("next")
                               for answer in later if possible(so | tests(answer))):
                        lost[other["text"].strip()] = True
                if len(lost) >= CLOSED and len(lost) > len(found.get(i, ("", ()))[1]):
                    found[i] = asked["text"].strip(), list(lost)
        return found


def warnings(talk):
    """(line, what is wrong with it) for TALK, each kind once and at its worst line: a long talk would fill the list."""
    shape = Shape(talk)
    if crowded := shape.crowded():
        line = max(crowded, key=lambda i: (crowded[i], -i))
        yield line, (f"Warning: up to {crowded[line]} replies show at once, and the box holds {SHOWN}. Split the list"
                     + too(crowded.keys() - {line}))
    if single := shape.single():
        yield single[0], "Warning: only one reply to choose. Offer another, or let one line say it all" + too(single[1:])
    if closing := shape.closing():
        line = max(closing, key=lambda i: (len(closing[i][1]), -i))
        asked, lost = closing[line]
        yield line, f'Warning: "{asked}" closes {len(lost)} other questions. Lead back to them, such as "{lost[0]}"'


def too(lines):
    """The other LINES a warning is true of."""
    *most, last = map(str, sorted(lines)) if lines else ("",)
    return f" (lines {', '.join(most)} and {last} too)" if most else f" (line {last} too)" if last else ""
