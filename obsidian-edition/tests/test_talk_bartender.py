"""The Bartender of the Headless Giant: a list of questions to work through, that says only what is so as the story stands."""
import itertools
import json
import unittest

from tests.test_draj_kalkin import holds
from tests.test_draj_people import MAPS, listed, people

SENT, SLAIN = {"fact": 551}, {"fact": 218}  # (Pehtucl sent the party here, and was killed, in the first game)
# What can be so when the party comes in, one choice from each row.
STORY = ([(), (SENT,)], [(), (SLAIN,)], [(), ("Sickness known",), ("Basin done",)],
         [(), ("Brother known",), ("Brother known", "Cuetzal told"), ("Cuetzal dead", "Cuetzal told"), ("Balint gone",)], [(), ("Pen freed",)],
         [(), ("Old master dead",), ("Izel settled",), ("Izel settled", "Old master dead")], [(), ("Count dead",)],
         [(), ("Kurzak spared",), ("Kurzak spared", "Met Kurzak")],
         [(), ("Met Papan",), ("Met Papan", "Braxat beaten"), ("Met Papan", "Braxat gone"), ("Met Papan", "Braxat gone", "Road beaten")], [(), ("Met Citlali",)])
OWN = ("Jar bought", "Jars threatened")
# A reply, and the lines of which the party has to have heard one first.
TOLD = {"Is somebody hiding grain?": {"hungry", "charge"}, "Here's 2 ceramic. Who is it?": {"gate"}, "What does he say about the sacks?": {"name", "name-sold", "here"},
        "Who is he?": {"rich"}, "Where's the villa?": {"rich"}, "What did those people do?": {"pen"}, "We could get them out.": {"pen"},
        "What about the old slave pens?": {"pen", "freed"}, "What do people say it is?": {"others"}, "Didn't your doorman drink pulque?": {"say"},
        "Tell me about the rich.": {"news"}, "Tell me about the hungry.": {"news"}, "Tell me about the pens.": {"news"},
        "Tell me about the arena.": {"news"}, "How do we get in there?": {"arena"},
        "We woke him up.": {"up"}, "Then go and live by the south gate.": {"close"}}


def facts(story):
    return {fact for fact in story if isinstance(fact, str)}


class Bartender(unittest.TestCase):
    def setUp(self):
        self.talk = people("Bartender")[0]["talk"]
        self.names = {line["id"]: n for n, line in enumerate(self.talk) if "id" in line}

    def roads(self, story, coins, without=()):
        """Every line of every visit while STORY is so, for a party that has COINS and hears none of the lines WITHOUT:
        (his two facts by then, the line, the replies shown)."""
        so = [*story, *({"purse": n} for n in (1, 2, 5) if n <= coins)]
        todo, seen = [(frozenset(), None)], set()
        while todo:
            own, at = todo.pop()
            if at is None:
                at = next(n for n, line in enumerate(self.talk) if holds(line, [*so, *own]))
                own = self.after(own, self.talk[at])
            line = self.talk[at]
            if (own, at) in seen or line.get("id") in without:
                continue
            seen.add((own, at))
            shown = [answer for answer in line.get("answers", []) if holds(answer, [*so, *own])]
            yield own, line, shown
            for answer in shown:
                then, to = self.after(own, answer), self.names.get(answer.get("next"))
                todo.append((then if to is None else self.after(then, self.talk[to]), to))
            if not shown:
                todo.append((own, None))

    @staticmethod
    def after(own, node):
        for action in node.get("actions", []):
            own = own | {action["set"]} if "set" in action else own - {action["clear"]} if "clear" in action else own
        return own

    @staticmethod
    def worlds(together):
        """The states of the story, with at most TOGETHER parts of it moved on at once."""
        for row in itertools.product(*STORY):
            if sum(map(bool, row)) <= together:
                yield [fact for facts in row for fact in facts]

    def test_every_menu_is_a_choice_with_a_way_out(self):
        for story in self.worlds(4):
            for coins in (0, 5):
                for _, line, shown in self.roads(story, coins):
                    words = [a["text"] for a in shown]
                    if "answers" in line:
                        self.assertTrue(2 <= len(words) <= 7, (line["text"], words))
                        self.assertEqual(len(words), len(set(words)))
                        self.assertEqual(words[-1], "Goodbye.")

    def test_a_question_leaves_the_others_open(self):
        rich, hungry, pens, arena = news = ("Tell me about the rich.", "Tell me about the hungry.", "Tell me about the pens.",
                                             "Tell me about the arena.")
        about = {"news": None, "rich": rich, "hungry": hungry, "charge": hungry, "fed": hungry, "who-fed": hungry,
                 "pen": pens, "did": pens, "out": pens, "freed": pens, "arena": arena,
                 "arena-way": arena, "arena-won": arena, "arena-gone": arena}
        for story in self.worlds(2):
            for _, line, shown in self.roads(story, 5):
                words = {a["text"].strip() for a in shown}
                name = line.get("id")
                if name in about:
                    self.assertLessEqual({*news} - {about[name]}, words, line["text"])
                elif words and name not in ("gate", "smell", "money") and "Jars threatened" not in listed(line):
                    self.assertTrue(words & {"Have you heard any rumors?", *news}, line["text"])

    def test_the_party_says_only_what_it_knows(self):
        """A reply that rests on something he said isn't there for a party that hasn't heard it (check 19)."""
        for story in self.worlds(2):
            for told in {frozenset(lines) for lines in TOLD.values()}:
                for _, line, shown in self.roads(story, 5, told):
                    for words in (answer["text"].strip() for answer in shown):
                        self.assertNotEqual(TOLD.get(words), told, (words, line["text"]))
                        self.assertTrue("Cuetzal" not in words or "Brother known" in story, line["text"])
                        self.assertTrue(words != "Pehtucl sent us." or SENT in story, line["text"])
                        self.assertTrue(words != "That was us." or {"Balint gone", "Old master dead", "Braxat beaten"} & facts(story), line["text"])
                        self.assertTrue(words != "We let them out." or {"Pen freed", "Braxat gone"} & facts(story), line["text"])
                        self.assertTrue(words != "Is somebody hiding grain?" or "Brother known" not in story, line["text"])  # (Ylakez has told it who)

    def test_what_he_says_is_so(self):
        """Nobody is sent to a Cuetzal who has nothing left to tell, and those who are gone are spoken of as gone."""
        never = {"name": {"Cuetzal told", "Balint gone", "Brother known"}, "name-sold": {"Cuetzal told", "Balint gone", "Brother known"}, "here": {"Cuetzal told", "Balint gone"}, "gate": {"Cuetzal told", "Balint gone", "Brother known"},
                 "threat": {"Cuetzal told", "Balint gone"}, "hungry": {"Balint gone"}, "charge": {"Balint gone", "Brother known"}, "pen": {"Pen freed"}, "out": {"Pen freed"},
                 "rich": {"Count dead", "Izel settled"}, "rich-who": {"Count dead", "Izel settled"}, "rich-pens": {"Count dead"},
                 "money": {"Old master dead"}, "old": {"Old master dead", "Izel settled"}, "old-again": {"Old master dead", "Izel settled"},
                 "old-izel": {"Old master dead"},
                 "cook": {"Basin done"}, "others": {"Basin done"}, "kurzak": {"Met Kurzak"},
                 "arena": {"Braxat beaten", "Braxat gone"}, "arena-way": {"Met Papan"}, "caravan": {"Road beaten"}}
        only = {"fed": "Balint gone", "freed": "Pen freed", "rich-dead": "Count dead", "rich-pens": "Izel settled", "old-dead": "Old master dead",
                "old-izel": "Izel settled", "up": "Basin done", "month": "Basin done", "bill": "Old master dead", "close": "Sickness known", "kurzak": "Kurzak spared",
                "arena-won": "Braxat beaten", "arena-gone": "Braxat gone", "arena-let": "Braxat gone", "caravan": "Braxat gone", "road-won": "Road beaten"}
        met = set()
        for story in self.worlds(3):
            so = facts(story)
            for _, line, _ in self.roads(story, 5):
                met.add(line.get("id"))
                self.assertFalse(never.get(line.get("id"), set()) & so, (line["text"], so))
                self.assertIn(only.get(line.get("id")), so | {None}, line["text"])
                self.assertTrue("after the fight" not in line["text"] or "Braxat gone" in so, so)  # (the answer to a pen let out, once)
        self.assertLessEqual({*never, *only}, met)
        self.assertEqual({line.get("id") for line in self.talk}, met)  # (and every line of his is said somewhere)

    def test_a_threat_has_its_price_and_a_way_back(self):
        """The name comes for a jar or for a threat. The threat makes a jar cost five, till it is paid or worked off."""
        for story in ((), (SENT, SLAIN), ("Sickness known",)):
            greetings = {}
            for own, line, shown in self.roads(story, 5):
                words = {a["text"].strip(): a for a in shown}
                if line.get("id") == "gate":
                    self.assertLessEqual({"Here's 2 ceramic. Who is it?", "We'll give you 1 ceramic.", "Talk, or we'll break your jars!"}, set(words))
                    self.assertNotIn("Jar bought", own)
                if "id" not in line:
                    greetings[own] = set(words)
                self.assertFalse(len(own) > 1, "he is cross with a good customer")
            self.assertEqual(greetings[frozenset({"Jars threatened"})],
                             {"Here's 5 ceramic. No hard feelings.", "We'll wash your jars instead.", "Goodbye."})
            self.assertEqual(greetings[frozenset()], greetings[frozenset({"Jar bought"})])
        for name in ("forgiven", "wash"):  # (either way he takes it for a jar bought, and gives the name on asking)
            line = self.talk[self.names[name]]
            self.assertEqual(self.after(frozenset({"Jars threatened"}), line), {"Jar bought"})
        costs = {a["text"].strip(): n["pay"] for line in self.talk for a in line.get("answers", [])
                 for n in [*a.get("actions", []), *(self.talk[self.names[a["next"]]].get("actions", []) if "next" in a else [])] if "pay" in n}
        self.assertEqual(costs, {"A jar of pulque. Here's 2 ceramic.": 2, "Here's 2 ceramic. Who is it?": 2, "Here's 5 ceramic. No hard feelings.": 5})
        for line in self.talk:  # (what is paid is asked for first)
            for a in line.get("answers", []):
                if a["text"].strip() in costs:
                    self.assertIn({"purse": costs[a["text"].strip()]}, listed(a))

    def test_he_gives_away_nothing_of_the_story(self):
        """His talk is hearsay: it sets nothing but his own two facts and that the party has heard of the caravan, and names nothing that others keep."""
        text = json.dumps(self.talk)
        done = {value for line in self.talk for node in (line, *line.get("answers", [])) for action in node.get("actions", [])
                for key, value in action.items() if key in ("set", "clear")}
        self.assertEqual(done, {*OWN, "Caravan told"})  # (the caravan is the Journal's)
        for word in ("Ylakez", "Kalkin", "letter", "tally", "Alliance", "Tionaca", "queen", "tunnel", "Tlotipec", "jaguar", "drain", "Ydris"):
            self.assertNotIn(word.casefold(), text.casefold())
        flags = MAPS["draj-villa.json"]["flags"]
        self.assertEqual([flags[name] for name in OWN], [{"number": 214, "bit": 12}, {"number": 214, "bit": 13}])


if __name__ == "__main__":
    unittest.main()
