"""The judge in the tomb of the cursed ruins (areas/sl/curse-ruins.json): the talk in every state the party can come in, the
tomb's searches before and after it, and the two together. The party can always give the staff back, the lid always warns
before the staff is touched, and the helm of the Druid's quest never waits for any of it."""
import unittest

from dsloader import areastory
from tests.test_isles_quest_order import conditions, layout
from tests.test_talk_lists import Party, screens

RUINS = layout("curse-ruins.json")
JUDGE = next(a for a in RUINS["actors"] if a.get("group") == "Judge")
GUARDS = [a for a in RUINS["actors"] if a.get("group") == "Court guards"]
TALK = areastory.numbered(JUDGE["talk"])
TOMB = next(a["use"] for a in RUINS["actors"] if a.get("use", {}).get("flag") == "Tomb opened")
HELM = {"item": "plain-helm"}

WOKEN = ("Tomb opened", "Judge seen", "Judge woken")
CRIMES = ((), ("Old grave",), ("Fire taken",), ("Old grave", "Fire taken"))
# The states the judge can speak in: (flags, items, groups gone).
FIRST = [((*WOKEN, *crimes), items, ()) for crimes in CRIMES for items in ((), ("plain-helm",))]
SPARED = [((*flags, "Judge spared"), items, gone) for flags, items, gone in FIRST]
FOUGHT = [((*flags, "Judge fought"), items, gone) for flags, items, gone in FIRST + SPARED]


def every(node):
    """Every action of NODE, those in its branches and its later searches too."""
    return [action for part in (node, *areastory.branches(node)) for action in part.get("actions", [])]


def does(line, key):
    return any(key in action for action in line.get("actions", ()))


MERCY = next(line for line in TALK if does(line, "hurt"))


def answers(line, party):
    """The lines that answer the replies of LINE which PARTY can pick."""
    return [TALK[reply["next"] - 1] for reply in line.get("answers", ()) if "next" in reply and party.shows(reply)]


def leads(line, to, party):
    """Whether a reply of LINE that PARTY can pick is answered by one of the lines TO."""
    return any(at in to for at in answers(line, party))


SENTENCE = [line for line in TALK if leads(line, [MERCY], Party(CRIMES[-1]))]


class Court(Party):
    """The party in the court, with a tomb to search: what it was told, asked and given, in that order."""

    def __init__(self, flags=(), items=(), gone=("Judge", "Court guards"), take=True):
        super().__init__(flags, items, gone)
        self.take, self.told = take, []

    def holds(self, test):
        if isinstance(test, dict) and "ask" in test:
            self.told.append(("ask", test["ask"]))
            return self.take
        return super().holds(test)

    def run(self, actions):
        for action in actions or ():
            (key, value), = action.items()
            if key == "when" and "ask" in value:
                self.run(value["actions"] if self.holds({"ask": value["ask"]}) else value.get("else"))
                continue
            if key != "when":
                self.told.append((key, value))
            if key == "spawn":
                assert value["group"] in self.gone, f"{value['group']} brought in twice"
                self.gone.discard(value["group"])
            elif key == "leave" and value is True:
                self.gone.add("Judge")
            super().run([action])

    def search(self):
        """One search of the tomb. True: the judge now speaks."""
        self.told = []
        if self.holds(TOMB["flag"]):
            self.run(TOMB["again"]["actions"])
        else:
            self.flags.add(TOMB["flag"])
            self.run(TOMB["actions"])
        return ("talk", "Judge") in self.told

    def heard(self, key):
        return [value for kind, value in self.told if kind == key]


class Talk(unittest.TestCase):
    def test_every_line_is_said_somewhere(self):
        said = {id(line) for _, line, _ in screens(TALK, FIRST + SPARED + FOUGHT)}
        self.assertEqual([line["text"] for line in TALK if id(line) not in said], [])

    def test_at_most_six_replies_and_none_twice(self):
        for party, line, replies in screens(TALK, FIRST + SPARED + FOUGHT):
            with self.subTest(line=line["text"], flags=sorted(party.flags)):
                self.assertLessEqual(len(replies), 6, replies)
                self.assertEqual(len(replies), len(set(replies)), replies)
                self.assertNotEqual(len(replies), 1, "one reply is no choice")
                self.assertEqual(bool(replies), "answers" in line)

    def test_every_menu_offers_the_staff_back_and_the_fight(self):
        """Until the sentence is passed a reply gives the staff back, and then a reply takes the blows. No reply ends the
        talk with nothing settled."""
        fights = [line for line in TALK if does(line, "fight")]
        menus = [(party, line) for party, line, replies in screens(TALK, FIRST) if replies]
        self.assertGreaterEqual(len({id(line) for _, line in menus}), 10)
        self.assertEqual(len(SENTENCE), 2)  # (the sentence, and the question about it)
        for party, line in menus:
            with self.subTest(line=line["text"], flags=sorted(party.flags)):
                self.assertTrue(leads(line, [MERCY] if line in SENTENCE else SENTENCE, party))
                self.assertTrue(leads(line, fights, party))
                self.assertTrue(all("next" in answer for answer in line["answers"]))

    def test_every_end_is_the_blows_or_the_fight(self):
        ends = [(party, line) for party, line, replies in screens(TALK, FIRST + SPARED + FOUGHT) if not replies]
        self.assertTrue(ends)
        for party, line in ends:
            with self.subTest(line=line["text"], flags=sorted(party.flags)):
                self.assertNotEqual(does(line, "hurt"), does(line, "fight"))
                if line is MERCY:
                    self.assertIn("Judge spared", party.flags)
                    self.assertNotIn("Judge woken", party.flags)  # (or the tomb would take the judge for dead)
                    self.assertTrue(does(line, "leave"))
                else:
                    self.assertIn("Judge fought", party.flags)
                    self.assertEqual(line["actions"][-1], {"fight": ["self", "Court guards"]})

    def test_no_talk_goes_round_for_ever(self):
        """From every menu the blows are two replies away at most, and the fight one."""
        for party, line, replies in screens(TALK, FIRST):
            at, steps = line, 0
            while at is not MERCY and answers(at, party):  # (no answers: the fight)
                to = answers(at, party)
                at, steps = MERCY if MERCY in to else next(t for t in to if t in SENTENCE), steps + 1
                self.assertLessEqual(steps, 2, line["text"])

    def test_the_other_crimes_are_the_partys_own(self):
        """The grave only to a party that robbed it, the coal only to one that carried it. The helm is asked about only while
        the party has it (the Druid may have it by then)."""
        for state in FIRST:
            said = " ".join(line["text"] for _, line, _ in screens(TALK, [state]))
            with self.subTest(state[0]):
                self.assertEqual("open grave" in said, "Old grave" in state[0])
                self.assertEqual("coal" in said, "Fire taken" in state[0])
                self.assertEqual("It was never his" in said, bool(state[1]))

    def test_ten_blows_cost_three_rolls_of_ten(self):
        """3 to 30 points for each member."""
        self.assertEqual([action["hurt"] for action in MERCY["actions"] if "hurt" in action], [10, 10, 10])

    def test_a_second_try_is_not_talked_about(self):
        """Robbed again or fled from, the judge says one line and fights: a line for each."""
        greetings = []
        for states in (SPARED, FOUGHT):
            lines = [TALK[Party(*state).greeting(TALK)] for state in states]
            self.assertTrue(all(line is lines[0] for line in lines))
            self.assertTrue(does(lines[0], "fight") and "answers" not in lines[0])
            greetings.append(lines[0]["text"])
        self.assertNotEqual(*greetings)

    def test_the_guards_rise_the_same_way_each_time(self):
        """On every road to the fight all of the court's guards come up as foes, once, each on a square of its own. A judge
        fought before has them up already."""
        nodes = [*(line for line in TALK if does(line, "fight")), JUDGE["attacked"]]
        rises = [action["spawn"] for node in nodes for action in node["actions"] if "spawn" in action]
        self.assertEqual(len(rises), len(nodes) - 1)
        for rise in rises:
            self.assertEqual(rise, rises[0])
        self.assertEqual((rises[0]["group"], rises[0]["side"]), ("Court guards", "foe"))
        self.assertEqual(len(rises[0]["at"]), len(GUARDS))
        self.assertEqual(len({tuple(square) for square in rises[0]["at"]}), len(GUARDS))
        self.assertEqual(JUDGE["attacked"]["unless"], "Judge fought")
        for node in nodes:
            if does(node, "spawn"):
                self.assertEqual(node["actions"][0], {"set": "Judge fought"})
            else:
                self.assertEqual(node["if"], "Judge fought")


class Tomb(unittest.TestCase):
    def test_the_helm_comes_first(self):
        """The first search gives the helm and touches nothing of the judge's, whatever the party says."""
        for take in (True, False):
            party = Court(take=take)
            self.assertFalse(party.search())
            self.assertIn("plain-helm", party.items)
            self.assertEqual(party.flags, {"Tomb opened"})
            self.assertEqual(party.heard("ask") + party.heard("spawn"), [])
        self.assertIn({"give": HELM}, TOMB["actions"])
        self.assertNotIn("give", {key for action in every(TOMB["again"]) for key in action})

    def test_the_warning_stands_before_the_question(self):
        """Under the helm's man the lid shows what the judge does to thieves, and only then comes the question."""
        for take in (True, False):
            party = Court({"Tomb opened"}, take=take)
            self.assertEqual(party.search(), take)
            kinds = [kind for kind, _ in party.told]
            self.assertEqual(kinds[:4], ["set", "message", "message", "ask"])
            self.assertIn("lid", party.told[2][1])
            self.assertIn("staff", party.told[3][1])
            self.assertIn("Judge seen", party.flags)
            self.assertEqual("Judge woken" in party.flags, take)

    def test_no_leaves_the_judge_in_peace(self):
        """The party can look as often as it likes, and is asked each time."""
        party = Court({"Tomb opened"}, take=False)
        party.search()
        first = party.told
        self.assertEqual(party.flags, {"Tomb opened", "Judge seen"})
        self.assertFalse(party.search())
        self.assertEqual(party.told, first)
        self.assertIn("Judge", party.gone)

    def test_once_spared_the_question_reminds(self):
        party = Court({"Tomb opened", "Judge seen", "Judge spared"}, take=False)
        self.assertFalse(party.search())
        (kind, still), (asked, question), (end, left) = party.told
        self.assertEqual((kind, asked, end), ("message", "ask", "message"))
        self.assertIn("judge", still)
        first = Court({"Tomb opened"}, take=False)
        first.search()
        self.assertNotIn(question, first.heard("ask"))
        self.assertEqual(left, first.heard("message")[-1])

    def test_nobody_is_asked_while_the_judge_stands(self):
        """A talk broken off, or a fight the party fled: the tomb is empty and its owner is there."""
        for flags in (WOKEN, (*WOKEN, "Judge fought"), (*WOKEN, "Judge spared", "Judge fought")):
            party = Court(flags, gone=())
            self.assertFalse(party.search())
            with self.subTest(flags):
                self.assertEqual([kind for kind, _ in party.told], ["message"])
                self.assertIn("owner", party.told[0][1])
                self.assertEqual(party.flags, set(flags))

    def test_once_the_judge_is_gone_the_tomb_is_empty(self):
        for flags in (WOKEN, (*WOKEN, "Judge fought"), (*WOKEN, "Judge spared", "Judge fought", "Judge dead")):
            party = Court(flags)
            self.assertFalse(party.search())
            with self.subTest(flags):
                self.assertEqual(party.heard("message"), [TOMB["closed"]])
                self.assertEqual(party.heard("ask"), [])
                self.assertIn("Judge dead", party.flags)

    def test_the_judge_wakes_the_same_way_each_time(self):
        """Pulled at, the staff wakes the judge, who comes in on nobody's side and speaks. The talk is the search's end. Only
        the first time is told as a surprise."""
        wakes = []
        for flags in ({"Tomb opened"}, {"Tomb opened", "Judge seen", "Judge spared"}):
            party = Court(flags)
            self.assertTrue(party.search())
            told = party.told[[kind for kind, _ in party.told].index("ask") + 1:]
            self.assertEqual(told[0][0], "message")
            wakes.append([what for what in told if what[0] != "message"])
            self.assertEqual(party.told[-1], ("talk", "Judge"))
            (spawn,) = party.heard("spawn")
            self.assertEqual((spawn["side"], len(spawn["at"])), ("ally", 1))
        self.assertEqual(*wakes)


class Scene(unittest.TestCase):
    """The tomb and the talk together, every road from the shut lid on."""

    def roads(self):
        """{(flags, items, groups gone): the parties it can be next}, for each place any road through the scene stops at."""
        todo, seen = [Court({*crimes}) for crimes in CRIMES], {}
        while todo:
            party = todo.pop()
            at = frozenset(party.flags), frozenset(party.items), frozenset(party.gone)
            if at in seen:
                continue
            seen[at] = after = []
            for take in (True, False):
                party = Court(*at, take=take)
                spoken = party.search()
                after.append(Court(party.flags, party.items, party.gone))  # (a talk broken off leaves the judge standing)
                if spoken:
                    after += self.talked(party)
            if "Judge" not in at[2]:
                after += self.talked(Court(*at))  # (spoken to where it stands)
            todo += after
        return seen

    def talked(self, party):
        """The party after each end of the judge's talk."""
        line = party.greeting(TALK)
        party.run(TALK[line].get("actions"))
        todo, seen, ends = [(party, line)], set(), []
        while todo:
            party, line = todo.pop()
            at = frozenset(party.flags), line
            if at in seen:
                continue
            seen.add(at)
            replies = party.replies(TALK, line)
            if not replies:
                ends += self.fought(party) if does(TALK[line], "fight") else [party]
            for reply in replies:
                after = Court(party.flags, party.items, party.gone)
                todo.append((after, after.answer(TALK, line, reply)))
        return ends

    def fought(self, party):
        """Won, and fled from with the judge still there."""
        won = Court(party.flags, party.items, {*party.gone, "Judge", "Court guards"})
        won.run(JUDGE["killed"]["actions"])
        return [won, Court(party.flags, party.items, party.gone)]

    def test_no_road_loses_the_judge_or_the_way_out(self):
        """Wherever the party stops, the judge lies in the tomb, stands by it or is dead, and the Journal can say which. The
        guards never rise twice (Court.run). A party that takes the staff again is no longer spared, so its quest is open."""
        roads = self.roads()
        self.assertGreater(len(roads), 12)
        for flags, items, gone in roads:
            with self.subTest(sorted(flags)):
                self.assertEqual("Tomb opened" in flags, "plain-helm" in items)
                self.assertEqual("Judge" not in gone, "Judge woken" in flags and "Judge dead" not in flags)
                if "Judge woken" in flags or "Judge spared" in flags:
                    self.assertIn("Judge seen", flags)
                if "Court guards" not in gone:
                    self.assertTrue({"Judge fought"} <= flags)
                self.assertFalse("Judge spared" in flags and {"Judge fought", "Judge dead"} & flags)
        self.assertTrue(any("Judge dead" in flags for flags, *_ in roads))
        self.assertTrue(any("Judge spared" in flags for flags, *_ in roads))

    def test_the_staff_can_be_left_from_everywhere(self):
        """From each place the party stops short of a fight, a road leads to a judge at rest. Only the staff taken again,
        after the judge's last warning, has no way back."""
        for (flags, items, gone), after in self.roads().items():
            if {"Judge fought", "Judge dead"} & flags or {"Judge spared", "Judge woken"} <= flags:
                continue
            with self.subTest(sorted(flags)):
                self.assertTrue(any("Judge" in party.gone and "Judge fought" not in party.flags for party in after))


class Reward(unittest.TestCase):
    def test_the_judge_carries_the_staff_and_the_collar(self):
        """The body holds both, and nothing else gives them away: not the tomb, not the talk."""
        self.assertEqual(JUDGE["loot"], [{"item": "last-word"}, {"item": "judges-collar"}])
        self.assertTrue(areastory.fought(RUINS, JUDGE))
        for actor in RUINS["actors"]:
            if actor is not JUDGE:
                self.assertNotIn("last-word", str(actor))
                self.assertNotIn("judges-collar", str(actor))
        self.assertEqual([guard["loot"] for guard in GUARDS], [[1013, 1189]] * 8)  # (an obsidian long sword and a wooden shield each)

    def test_a_judge_left_in_a_fight_waits(self):
        """Fled from, it speaks again once it sees the party, and that ends in the fight."""
        self.assertEqual((JUDGE["sight"]["if"], JUDGE["sight"]["actions"]), ("Judge fought", [{"talk": True}]))
        party = Court({*WOKEN, "Judge fought"}, gone=())
        self.assertTrue(does(TALK[party.greeting(TALK)], "fight"))
        self.assertEqual([test for _, test in areastory.conditions(JUDGE["sight"])], conditions("Judge fought"))


if __name__ == "__main__":
    unittest.main()
