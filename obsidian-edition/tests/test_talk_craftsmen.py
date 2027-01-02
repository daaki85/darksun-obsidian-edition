"""The Weaver, the Dyer and the Potter of Draj's market: three short lists of questions, walked on every road through them."""
import unittest
from itertools import combinations

from tests.test_draj_people import MAPS, listed, people

MARKET = MAPS["draj-market.json"]
# What the story can have made so when the party comes to one of the three, in any order.
GEM = "the obelisk's gem in hand"
STORY = ("News", "Met Ylakez", "Basin done", "Obelisk lit", "Grain opened", GEM, "Met Citlali")
WORLDS = [frozenset((*some, *out)) for n in range(len(STORY) + 1) for some in combinations(STORY, n)
          for out in ((), ("Walked out",), ("Walked out", "Braxat gone"))]  # (out of the arena: the Dyer and the Potter say so once)
QUESTIONS = {  # (each one's own, and the lines that answer it: only there is it missing)
    "Weaver": {"Why is there no thread?": {"thread"}, "What do you weave here?": {"robes", "late", "back", "denied"}},
    "Dyer": {"Your dye runs into the sewers.": {"sewer", "climbed"}, "Who buys all this green?": {"army", "beat", "no"},
             "It stinks in here.": {"stink", "yellow"}},
    "Potter": {"What's happening in the city?": {"city", "why", "stay"}, "Why doesn't anybody want pots?": {"want", "sacks"},
               "What's that stone by the west wall?": {"stone", "gem", "hums", "put-back"}, "Your pots look cheap.": {"cheap", "city"}}}


def named(test):
    """A test as one of the world's facts: the gem in somebody's pack is the only one that is no saved fact."""
    return test if isinstance(test, str) else {"obelisk-gem": GEM}[test["has"]["item"]]


def holds(node, facts):
    return {named(t) for t in listed(node)} <= facts and not {named(t) for t in listed(node, "unless")} & facts


def shown(line, facts):
    return [a for a in line.get("answers", []) if holds(a, facts)]


def visits(talk, facts):
    """Every line that can come up over any number of visits, with FACTS so at the start: (what is so by then, the line, its replies)."""
    lines = {line["id"]: line for line in talk if "id" in line}
    todo, seen = [(facts, None)], set()
    while todo:
        facts, at = state = todo.pop()
        if state in seen:
            continue
        seen.add(state)
        line = lines[at] if at else next(line for line in talk if holds(line, facts))
        facts |= {action["set"] for action in line.get("actions", []) if "set" in action}
        replies = shown(line, facts)
        yield facts, line, [a["text"].strip() for a in replies]
        todo += [(facts, a.get("next")) for a in replies] + [(facts, None)]  # (any talk can be left at any line)


class Craftsmen(unittest.TestCase):
    def setUp(self):
        self.talks = {name: next(a for a in people(name) if a.get("talk"))["talk"] for name in QUESTIONS}

    def lines(self, name, worlds=WORLDS):
        for world in worlds:
            yield from visits(self.talks[name], world)

    def test_every_answer_leads_back_to_the_questions(self):
        for name, questions in QUESTIONS.items():
            for facts, line, replies in self.lines(name):
                self.assertTrue(3 <= len(replies) <= 6, (line["text"], replies))
                self.assertEqual(len(replies), len(set(replies)))
                self.assertEqual(replies[-1], "Goodbye.")
                for question, answered in questions.items():
                    gone = {"What's happening in the city?": "Basin done", "Why doesn't anybody want pots?": "Basin done",
                            "What's that stone by the west wall?": "Obelisk lit"}.get(question) in facts
                    self.assertEqual(question in replies, not gone and line.get("id") not in answered,
                                     (question, line["text"], sorted(facts)))

    def test_every_line_and_reply_comes_up(self):
        for name, talk in self.talks.items():
            said = [(line["text"], reply) for _, line, replies in self.lines(name) for reply in replies]
            self.assertEqual(set(said), {(line["text"], a["text"].strip()) for line in talk for a in line["answers"]
                                         if line.get("if") != "Ylakez dead"})

    def test_ylakez_is_given_away_only_to_those_who_name_her(self):
        """The weaver owns up to a party that was sent to Ylakez, or has met her without asking: anybody else hears of fleas."""
        for facts, line, replies in self.lines("Weaver"):
            told = "Weaver told" in facts
            self.assertFalse(told and not facts & {"News", "Met Ylakez"})
            self.assertNotIn("Ylakez", line["text"])  # (she never says the name herself, least of all in the front room)
            self.assertEqual("Why do you hide her?" in replies, told and line.get("id") != "why")
            self.assertEqual("She sent a man to find us." in replies, line.get("id") == "denied")
            self.assertFalse(line.get("id") == "denied" and "News" not in facts)
            self.assertEqual("We're looking for Ylakez." in replies,
                             facts >= {"News"} and not facts & {"Met Ylakez", "Weaver told"} and line.get("id") != "denied")
            self.assertEqual("We've met the woman in the back." in replies, "Met Ylakez" in facts and not told)
            self.assertFalse(told and line.get("id") in ("back", "hiding", "secret"))  # (no more fleas)

    def test_who_sleeps_and_who_is_up(self):
        for name in ("Dyer", "Potter"):
            for facts, line, replies in self.lines(name):
                awake = "Basin done" in facts
                self.assertNotIn(line.get("id"), ("sick", "care", "city", "why", "stay") if awake else ("said", "sold", "new"))
                self.assertNotIn("Do you work here alone?" if awake else "What did your sister say?", replies)

    def test_the_news_comes_after_the_joke(self):
        """Once the sleepers wake, whoever jokes first hears the news in the same breath, before the reply that asks about it."""
        for name, news, question in (("Dyer", "My sister's awake", "What did your sister say?"),
                                     ("Potter", "The man next door and his wife", "You sold your neighbor's pot?")):
            jokes = [line for line in self.talks[name] if {"set": f"{name} mocked"} in line.get("actions", [])]
            self.assertEqual(len(jokes), 2)
            for line in jokes:
                told = line["actions"][1]["when"]
                self.assertEqual(told["if"], "Basin done")
                self.assertTrue(told["actions"][0]["say"].startswith(news))
                self.assertEqual(question in [a["text"].strip() for a in shown(line, {"Basin done"})], True)
                self.assertNotIn(question, [a["text"].strip() for a in shown(line, set())])

    def test_the_stone_and_its_gem_are_told_until_it_hums(self):
        """The obelisk's lead: on every road, for as long as there is something to find."""
        potter = {line.get("id"): line for line in self.talks["Potter"]}
        self.assertEqual([potter["stone"]["text"], potter["gem"]["text"]],
                         ["It used to hum, and I'd hum along at my wheel. Then the templars dug a gem out of it.",
                          "To their post, up by the temple. To keep it safe, they said. Safe from who?"])
        for facts, line, replies in self.lines("Potter"):
            lit = "Obelisk lit" in facts
            self.assertFalse(lit and line.get("id") in ("stone", "gem"))
            self.assertEqual("Where did they take the gem?" in replies, line.get("id") == "stone" and GEM not in facts)
            self.assertEqual("That stone by the west wall is humming." in replies, lit and line.get("id") != "hums")

    def test_they_count_nobody_hungry_once_there_is_grain(self):
        for facts, line, _ in self.lines("Potter"):
            self.assertFalse(line.get("id") == ("want" if "Grain opened" in facts else "sacks"))

    def test_the_questions_change_nothing_else(self):
        for name, talk in self.talks.items():
            done = [action for line in talk for node in (line, *line.get("answers", [])) for action in node.get("actions", []) if "when" not in action]  # (what she has heard of the silk trader)
            self.assertEqual(done, [{"set": "Weaver told" if name == "Weaver" else f"{name} mocked"}] * 2)


if __name__ == "__main__":
    unittest.main()
