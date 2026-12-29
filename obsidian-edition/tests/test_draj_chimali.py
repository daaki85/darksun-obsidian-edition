"""The wizard who can't, Chimali's side story: every road through its talks and through the fight in the hemp, on the
layouts themselves. She stays the Alliance's leader whatever the party does."""
import json
import os
import unittest
from types import SimpleNamespace

from dsloader import areas, areastory
from tests.test_isles_quest_order import layout
from tests.test_talk_lists import Party, talk_of

HEMP, PYRAMID, TOWN = "draj-hemp.json", "draj-pyramid.json", "draj-teaquetzl.json"
HOMES = (PYRAMID, TOWN)
SCROLLS = (1404, 1413, 1417, 1418)
CURED = ("Basin done", "Met Chimali")
OVER = (*CURED, "Test asked", "Field burnt", "Fight won", "Test over")
WIZARD = "wizard"  # (an item that stands for a Preserver in the party)


class Wizards(Party):
    def holds(self, test):
        if isinstance(test, dict) and "member" in test:
            return WIZARD in self.items
        return super().holds(test)


def walk(talk, states):
    """As test_talk_lists' screens, with a Preserver in the party or none."""
    todo, seen = [((frozenset(f), frozenset(i)), None) for f, i in states], set()
    while todo:
        at = todo.pop()
        if at in seen:
            continue
        seen.add(at)
        (flags, items), line = at
        party = Wizards(flags, items)
        if line is None:
            line = party.greeting(talk)
            party.run(talk[line].get("actions"))
            todo.append(((frozenset(party.flags), frozenset(party.items)), line))
            continue
        replies = party.replies(talk, line)
        yield party, talk[line], replies
        for reply in replies:
            after = Wizards(flags, items)
            to = after.answer(talk, line, reply)
            todo.append(((frozenset(after.flags), frozenset(after.items)), to))


def nodes(tree):
    if isinstance(tree, dict):
        yield tree
        tree = list(tree.values())
    if isinstance(tree, list):
        for part in tree:
            yield from nodes(part)


BAGS = [(), (WIZARD,), (1404,), (1404, 1417), SCROLLS, (WIZARD, *SCROLLS)]
HOME = [(flags, bag) for bag in BAGS for flags in (
    CURED, (*CURED, "Test asked"), OVER, (*OVER, "Traitor named"), (*OVER, "Secret known"),
    (*CURED, "Test asked", "Field burnt"), OVER[:-1], (*OVER, "Ohtli heard"), (*OVER, "Secret known", "First scroll", "Blink given"), (*OVER, "Secret known", "Secret kept"),
    (*OVER, "Secret known", "Secret kept", "Ring given"),
    (*OVER, "Secret known", "Secret kept", "Ring given", "Chimali taught"),
    (*OVER, "Secret known", "Secret kept", "Ring given", "Chimali taught", "Ohtli heard", "Traitor named"))]
FIELD = [((*CURED, "Test asked", *more), ()) for more in (
    (), ("Field burnt", "Fight won"), ("Field burnt", "Fight won", "Ohtli heard"),
    ("Field burnt", "Fight won", "Field betrayed"))]
STATES = {
    **{(file, name, None): HOME for file in HOMES for name in ("Chimali", "Cocoton")},
    **{(file, "Ohtli", "Test ohtli"): [(OVER, ()), ((*OVER, "Chimali taught"), ())] for file in HOMES},
    (PYRAMID, "Nauhyotl", None): [((*OVER, "Nauhyotl shamed", "Traitor named"), ()), (CURED, ())],
    **{(HEMP, name, "Test cell"): FIELD for name in ("Chimali", "Cocoton", "Ohtli")},
}


class Talks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.talks, cls.walks, cls.ids = {}, {}, {}
        for key, states in STATES.items():
            raw = talk_of(*key)
            cls.ids[key] = [node.get("id", "") for node in raw]
            cls.talks[key] = areastory.numbered(raw)
            cls.walks[key] = list(walk(cls.talks[key], states))

    def at(self, key, line):
        return self.ids[key][next(i for i, node in enumerate(self.talks[key]) if node is line)]

    def test_six_replies_and_the_way_out_last(self):
        for key, walked in self.walks.items():
            for party, line, replies in walked:
                if "answers" in line and self.at(key, line).startswith("gt-"):
                    with self.subTest(key=key, line=line["text"], flags=sorted(party.flags)):
                        self.assertLessEqual(len(replies), 6, replies)
                        self.assertEqual(len(replies), len(set(replies)), replies)
                        self.assertGreater(len(replies), 0)

    def test_every_line_is_said_somewhere(self):
        for key, walked in self.walks.items():
            said = {self.at(key, line) for _, line, _ in walked}
            with self.subTest(key=key):
                self.assertEqual([n for n in self.ids[key] if n.startswith("gt-") and n not in said], [])

    def test_the_test_is_offered_after_the_sickness(self):
        for file in HOMES:
            key = (file, "Chimali", None)
            asked = [party for party, _, _ in self.walks[key] if "Test asked" in party.flags]
            self.assertTrue(asked)
            # (She only comes to Teaquetzl once the sickness has stopped.)
            for basin, wanted in ((("Met Chimali",), file == TOWN), (CURED, True)):
                replies = {r for _, _, found in walk(self.talks[key], [(basin, ())]) for r in found}
                with self.subTest(file=file, flags=basin):
                    self.assertEqual("What will you do now?" in replies, wanted)

    def endings(self, bag, *start):
        """The flags the party can leave Chimali with, from the talk after the fight, over any number of visits."""
        found = set()
        for file in HOMES:
            for party, _, _ in walk(self.talks[file, "Chimali", None], [((*OVER, *start), bag)]):
                if "Secret kept" in party.flags:
                    found.add(("Chimali taught" in party.flags, "Ring given" in party.flags))
        return found

    def test_a_secret_kept_and_a_spell_taught(self):
        """No wizard: her secret comes from Cocoton, and it takes two scrolls to teach her. Every ending gives the ring."""
        self.assertEqual(self.endings(()), set())
        self.assertEqual(self.endings((), "Secret known"), {(False, True)})
        self.assertEqual(self.endings((1404,), "Secret known"), {(False, True)})
        self.assertEqual(self.endings((1404, 1417), "Secret known"), {(False, True), (True, True)})
        self.assertEqual(self.endings((WIZARD,)), {(False, True), (True, True)})

    def test_cocoton_tells_the_secret(self):
        for file in HOMES:
            told = [p for p, _, _ in walk(self.talks[file, "Cocoton", None], [(OVER, ())]) if "Secret known" in p.flags]
            self.assertTrue(told)

    def replies(self, file, name, *flags):
        party, talk = Wizards(frozenset((*OVER, *flags)), frozenset()), self.talks[file, name, None]
        return [r.strip() for r in party.replies(talk, party.greeting(talk))]

    def test_the_informer_can_be_asked_about_whatever_became_of_her_secret(self):
        for file in HOMES:
            for more in ((), ("Secret known",), ("Secret known", "Secret kept", "Ring given"),
                         ("Secret known", "Secret kept", "Ring given", "Chimali taught")):
                replies = self.replies(file, "Chimali", "Ohtli heard", "Traitor named", *more)
                with self.subTest(file=file, more=more):
                    self.assertIn("One of your people told the templars.", replies)
                    self.assertIn("What about the templar who sent Ohtli?", replies)

    def test_cocoton_has_more_to_say_than_goodbye(self):
        for file in HOMES:
            for more in (("Secret kept",), ("Secret kept", "Chimali taught")):
                with self.subTest(file=file, more=more):
                    self.assertGreater(len(self.replies(file, "Cocoton", "Secret known", "Favor used", *more)), 1)

    def test_scrolls_go_one_by_one(self):
        for file in HOMES:
            for party, _, _ in walk(self.talks[file, "Chimali", None], [((*OVER, "Secret known"), SCROLLS)]):
                given = len(set(SCROLLS) - party.items)
                if given:
                    self.assertEqual(given, ("First scroll" in party.flags) + ("Two scrolls" in party.flags))


class Field(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hemp = layout(HEMP)

    def test_chimali_is_never_in_the_fight(self):
        """She, Cocoton and Ohtli are gone from the map before the fight starts, and no blow kills her."""
        scene = next(n["actions"] for n in nodes(self.hemp["actors"]) if n.get("id") == "gt-start")
        kinds = [json.dumps(action) for action in scene]
        left = next(i for i, a in enumerate(kinds) if a == json.dumps({"leave": "Test cell"}))
        self.assertLess(left, min(i for i, a in enumerate(kinds) if '"fight"' in a or "Test clerk" in a))
        for actor in self.hemp["actors"]:
            if actor.get("group") == "Test cell":
                for blow in ("attacked", "killed"):
                    self.assertIn({"leave": "Test cell"}, actor[blow]["actions"])

    def test_who_told_the_priests_is_settled_when_the_test_begins(self):
        """Nauhyotl shamed after the ambush can't have told them of it (issue 1783)."""
        scene = next(n["actions"] for n in nodes(self.hemp["actors"]) if n.get("id") == "gt-start")
        self.assertIn({"when": {"if": "Nauhyotl shamed", "actions": [{"set": "Field betrayed"}]}}, scene)
        ohtli = talk_of(HEMP, "Ohtli", "Test cell")
        self.assertNotIn("Nauhyotl shamed", json.dumps(ohtli))
        self.assertIn("Field betrayed", json.dumps(ohtli))

    def test_the_rule_and_the_mercy_both_end_the_test(self):
        key = (HEMP, "Chimali", "Test cell")
        ends = set()
        for party, _, _ in walk(areastory.numbered(talk_of(*key)), [((*CURED, "Test asked", "Field burnt", "Fight won"), ()),
                                                                     ((*CURED, "Test asked", "Field burnt", "Fight won", "Ohtli heard"), ())]):
            if "Test over" in party.flags:
                ends.add("Ohtli spared" in party.flags)
        self.assertEqual(ends, {True, False})

    def test_the_words_of_the_story_are_its_own(self):
        flags = self.hemp["flags"]
        self.assertEqual(len({(at["number"], at["bit"]) for at in flags.values()}), len(flags))
        for file in HOMES:
            for name in set(flags) & set(layout(file)["shared"]):
                self.assertEqual(layout(file)["shared"][name], HEMP)

    def test_a_ring_in_either_home(self):
        ring = layout(PYRAMID)["items"]["founders-ring"]
        self.assertEqual((ring["bonus"], ring["icon"]), (2, "founders-ring"))
        self.assertEqual(layout(TOWN)["items"]["founders-ring"]["of"], layout(PYRAMID)["area"])


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs DSUN_SL (the game's folder)")
class Scrolls(unittest.TestCase):
    def test_a_whole_scroll_is_taken(self):
        """The game's TAKE reads a scroll's spell as its count (played: Enlarge's 5 less 1 left the scroll in the pack)."""
        stock = areas.Stock(os.environ["DSUN_SL"], "sl")
        story = SimpleNamespace(stock=stock, objects=stock.objects)
        for kind, spell in ((1404, 5), (1413, 6), (1417, 12), (1418, 25), (1500, 1)):
            self.assertEqual(areastory.Story.taken_count(story, kind), spell)
        for kind, spell in ((31018, 70), (31019, 95), (1500, 1)):  # (the maze's two fruits)
            self.assertEqual(areastory.Story.given_count(story, kind), spell)


if __name__ == "__main__":
    unittest.main()
