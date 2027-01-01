"""Eleven talks made into lists (issue 1580): ask, get the answer, and the other questions are still there. Every screen
that a visit can bring up in a story state is walked: at most six replies, no reply twice, the way out last."""
import json
import unittest

from dsloader import areastory
from tests.test_isles_quest_order import World, conditions, layout

CURED = {"Heir cured", "Third measure"}
PROMISED = ("Found Toma", "Met Toma", "Saw the bite", "Cord given")
# (file, name, group): the states the party can come in, as (flags, items, groups gone).
TALKS = {
    ("cliff.json", "Toma", None): [
        ((), (), ()), (("Asked about Toma",), (), ()), ((), ("cure",), ()), (("Asked about Toma", "Hadra dead"), ("cure",), ()),
        *((("Asked about Toma", *PROMISED, *more), items, ()) for items in ((), ("cure",)) for more in (
            ("Told Hadra",), ("Told Hadra", "Hadra dead"), ("Told Hadra", "Hadra dead", "Toma cured"))),
        (("Found Toma", "Met Toma", "Saw the bite"), ("toma-tally",), ()), (CURED, ("cure",), ())],
    ("collapsed-tunnel.json", "Old Watcher", None): [
        (("Stone stirred", *more), items, ("Stone",)) for items in ((), (1601,)) for more in (
            (), ("Found Toma",), ("Found Toma", "Toma dead"), ("Promised", "Crawlway open"), ("Promised", "Crawlway open", "Met the brother"),
            ("Promised", "Crawlway open", "Met the brother", "Brother's word"), ("Promised", "Crawlway open", "Gardener dead"))],
    ("tribe-village.json", "Shaman", None): [
        (more, items, ()) for items in ((), ("cure",)) for more in (
            (), ("Saw the pens",), ("Saw the pens", "Kept the secret"), ("Saw the pens", "Young dead"), ("Saw the pens", "Pens freed"),
            ("Kivssan spoke",), ("Kivssan spoke", "Tribe gathered"), ("Kivssan spoke", "Dirssa unmasked"),
            ("Kivssan spoke", "Dirssa unmasked", "Saw the pens", "Pens freed", "Told Laussa of Kivssan"), ("Saw the pens", "Pens freed", "Pact"),
            ("Saw the pens", "Kivssan spoke", "Night", "Saw the lane watch", "Saw the fire hunter"))],
    ("tribe-village.json", "Kivssan", None): [
        (more, (), ()) for more in ((), ("Shaman dead",), ("Tribe gathered",), ("Kept the secret", "Saw the pens"), ("Dirssa unmasked",),
                                    ("Dirssa unmasked", "Told Laussa of Kivssan"))],
    ("tribe-village.json", "Dirssa", None): [
        (more, (), gone) for gone in ((), ("Champion",)) for more in (
            (), ("Saw the pens",), ("Saw the pens", "Young dead"), ("Pens freed",), ("Kept the secret",), ("Tribe gathered", "Kivssan spoke"),
            ("Tribe gathered", "Kivssan spoke", "Heard of the egg"), ("Kivssan spoke", "Shaman dead"))],
    ("merchants-isle.json", "Daughter", None): [(("Pens freed",), (), ()), (("Pens freed", "Patriarch unmasked"), (), ())],
    ("tsalaxa-outpost.json", "Captain", "Barracks"): [
        (more, (), ()) for more in ((), ("Hired",), ("Hired", "Raid fought"), ("Hired", "Raid fought", "Paid for the raid"),
                                    ("Patriarch unmasked",), ("Patriarch unmasked", "Matriarch dead"))],
    ("giants-isle.json", "Giant Chief", None): [
        (more, (), gone) for more, gone in (((), ()), (("Cove fight",), ("Horror",)), (("Giants fought",), ()), (("Giants fought", "Warned"), ()), (("Camp roused",), ()))],
    ("draj-market.json", "Izel", "Izel"): [
        (more, items, ()) for more in ((), ("Tally",), ("Old master dead",), ("Old pens freed",), ("Met Kurzak",), ("Tally", "Met Kurzak"), ("Basin done",), ("Balint gone",),
                                         ("Izel has letter", "Izel settled"), ("Izel has letter", "Izel settled", "Count dead"), ("Izel has letter", "Izel settled", "Old master dead"),
                                         ("Izel has letter", "Izel settled", "Count dead", "Old master dead"),
                                         ("Hem",), ("Hem", "Tally", "Met Kurzak"), ("Hem", "Izel has letter", "Izel settled", "Old master dead"))
        for items in ((), (30058,), (30063,), (30058, 30063))],
    ("draj-pens.json", "Kurzak", "Kurzak in chains"): [
        (more, (), ()) for more in ((), ("Izel has letter",), ("Izel dead",), ("Pehtucl has letter",), ("Old master dead",), ("Met Kalkin",), ("Count dead",))],
    ("draj-villa.json", "Kalkin", "Count"): [
        (more, items, ()) for more in ((), ("letter 1",), ("letter 2",), ("letter 3",), ("letter 1", "letter 2", "letter 3"), ("Basin done", "Met Kalkin"), ("Pehtucl has letter",),
                                                    ("Pehtucl has letter", "Old master dead"))
        for items in ((), (30058,), (30060, 30061), (30058, 30060, 30061, 30062), (30063,), ("kalkin-necklace",))],
}


class Party(World):
    """A letter stopped is a flag here, and the offers are all taken."""

    def holds(self, test):
        for kind in ("letter", "fact"):
            if isinstance(test, dict) and kind in test:
                return f"{kind} {test[kind]}" in self.flags
        return True if isinstance(test, dict) and "purse" in test else super().holds(test)  # (the party can pay)

    def run(self, actions):
        for action in actions or ():
            if "offer" in action:
                self.items -= {n for n in conditions(action["offer"].get("take")) if isinstance(n, int)}
                self.run(action["offer"].get("actions"))
            elif "take" in action:
                self.items.discard(action["take"].get("item") if isinstance(action["take"], dict) else action["take"])
            else:
                super().run([action])


def talk_of(file, name, group):
    """The talk of the first NAME in FILE's GROUP (None: any; a number: the place in the file's list of actors)."""
    if isinstance(group, int):
        return layout(file)["actors"][group]["talk"]
    named = ((a, {**a.get("sheet", {}), **(a["at"][2].get("stats", {}) if isinstance(a["at"][-1], dict) else {})}) for a in layout(file)["actors"])
    return next(a["talk"] for a, sheet in named if "talk" in a and sheet.get("name") == name and group in (None, a.get("group")))


def screens(talk, states):
    """Every (party, line, replies) of any number of visits that start in one of the STATES, (flags, items, groups gone) each."""
    todo, seen = [((frozenset(f), frozenset(i)), None, g) for f, i, g in states], set()
    while todo:
        at = todo.pop()
        if at in seen:
            continue
        seen.add(at)
        (flags, items), line, gone = at
        party = Party(flags, items, gone)
        if line is None:
            line = party.greeting(talk)
            party.run(talk[line].get("actions"))
            todo.append(((frozenset(party.flags), frozenset(party.items)), line, gone))
            continue
        replies = party.replies(talk, line)
        yield party, talk[line], replies
        for reply in replies or [None]:
            after = Party(flags, items, gone)
            to = after.answer(talk, line, reply) if reply else None
            todo.append(((frozenset(after.flags), frozenset(after.items)), to, gone))


def personal(node):
    """Whether NODE (a line or a reply) is there for one race or class."""
    return any(isinstance(test, dict) and test.keys() & {"race", "class"} for test in conditions(node.get("if")))


def personal_lines(talk):
    """The places in TALK, as numbered, of the lines that only a race or class can bring up (walked in test_draj_race_class.py)."""
    led_to = {a["next"] - 1 for line in talk for a in line.get("answers", ()) if "next" in a}
    todo, common = [n for n, line in enumerate(talk) if n not in led_to and not personal(line)], set()
    while todo:
        at = todo.pop()
        if at not in common:
            common.add(at)
            todo += [a["next"] - 1 for a in talk[at].get("answers", ()) if "next" in a and not personal(a)]
    return set(range(len(talk))) - common


class Lists(unittest.TestCase):
    def setUp(self):
        self.talks = {key: areastory.numbered(talk_of(*key)) for key in TALKS}

    def screens(self, key, state=None):
        """Every screen of KEY's talk, from STATE or from each of the talk's."""
        return screens(self.talks[key], [state] if state else TALKS[key])

    def key(self, name):
        return next(key for key in TALKS if key[1] == name)

    def said(self, name, *state):
        """The lines and replies that can come up when the party meets NAME in STATE."""
        flags, items, gone = [*state, (), (), ()][:3]
        seen = list(self.screens(self.key(name), (flags, items, gone)))
        return {line["text"] for _, line, _ in seen}, {r for *_, replies in seen for r in replies}

    def test_six_replies_and_the_way_out_last(self):
        for key in TALKS:
            for party, line, replies in self.screens(key):
                if "answers" in line:
                    with self.subTest(key=key, line=line["text"], flags=sorted(party.flags)):
                        self.assertLessEqual(len(replies), 6, replies)
                        self.assertEqual(len(replies), len(set(replies)), replies)
                        self.assertTrue(replies and replies[-1].endswith("Goodbye."), replies)

    def test_every_line_is_said_somewhere(self):
        for key, talk in self.talks.items():
            said = {line["text"] for _, line, _ in self.screens(key)}
            with self.subTest(key=key):
                theirs = personal_lines(talk)
                left = [line["text"] for n, line in enumerate(talk) if line["text"] not in said and n not in theirs]
                if key[1] == "Toma":  # (a healer's hand is needed)
                    left = [text for text in left if "Careful, healer!" not in text]
                if key[1] == "Old Watcher":  # (the greeting from before the fight, the carving and a priest)
                    left = [text for text in left if not text.startswith(("Get back!", "So the traders", "Sledges!", "I swore"))]
                self.assertEqual(left, [])

    def test_a_question_leaves_the_others(self):
        """Two lines in three that have replies lead back to a menu of three or more."""
        for key in TALKS:
            menus = {line["text"]: 0 for _, line, _ in self.screens(key) if "answers" in line}
            for _, line, replies in self.screens(key):
                if "answers" in line:
                    menus[line["text"]] = max(menus[line["text"]], len(replies))
            with self.subTest(key=key):
                self.assertGreaterEqual(sum(n >= 3 for n in menus.values()) * 3, len(menus) * 2, menus)

    def test_toma_can_be_cured_whatever_was_promised(self):
        for flags in ((), ("Asked about Toma",), ("Asked about Toma", "Hadra dead"), PROMISED, (*PROMISED, "Told Hadra", "Hadra dead")):
            for third in ((), CURED):
                with self.subTest(flags=flags, third=third):
                    ends = [party for party, *_ in self.screens(self.key("Toma"), ((*flags, *third), ("cure",), ())) if "Toma cured" in party.flags]
                    self.assertTrue(ends)
                    self.assertTrue(all(("cure" in party.items) == (not third) for party in ends))  # (the third dose is the last)

    def test_nobody_speaks_of_hadra_before_her_name_is_known(self):
        for party, line, replies in self.screens(self.key("Toma"), ((), ("cure",), ())):
            if any("Hadra" in reply for reply in replies):
                self.assertTrue({"Met Toma", "Asked about Toma", "Found Toma"} & party.flags, line["text"])

    def test_the_dead_young_are_not_promised_or_asked_for(self):
        for name in ("Shaman", "Kivssan", "Dirssa"):
            for more in ((), ("Kept the secret",)):
                lines, replies = self.said(name, ("Saw the pens", "Young dead", *more))
                with self.subTest(name=name, more=more):
                    self.assertFalse({"We'll go back for them.", "What if we free your young?", "When will you fetch your young home?",
                                      "How do we get your young out?", "Your young are alive, under the warehouse."} & replies)

    def test_the_shaman_dead_there_is_still_a_way_to_unmask_dirssa(self):
        self.assertIn("How do we show them?", self.said("Kivssan", ("Shaman dead",))[1])
        for more in ((), ("Kept the secret",)):
            fights = [party for party, line, _ in self.screens(self.key("Dirssa"), (("Kivssan spoke", "Shaman dead", *more), (), ()))
                      if {"reveal": ["self", "Chief's guard"]} in line.get("actions", ())]
            self.assertTrue(fights and all("Dirssa unmasked" in party.flags for party in fights))

    def test_the_girl_tells_whose_son_he_is_before_the_party_goes(self):
        key = self.key("Daughter")
        for party, line, _ in self.screens(key):
            for answer in line.get("answers", ()):
                if party.shows(answer) and "next" not in answer and "Goodbye." not in answer["text"]:
                    self.assertIn("Heard the secret", party.flags)
                    self.assertIn("Plea heard", json.dumps(answer["actions"]))

    def test_kurzak_sends_nobody_to_a_master_who_cannot_be(self):
        for flags in (("Izel dead",), ("Pehtucl has letter",)):
            self.assertFalse(any("Find me a new master" in line for line in self.said("Kurzak", flags)[0]))
        self.assertTrue(any("Find me a new master" in line for line in self.said("Kurzak")[0]))

    def test_izel_wants_no_proof_she_has(self):
        for party, _, replies in self.screens(self.key("Izel")):
            if "Izel has letter" in party.flags:
                self.assertNotIn("Pehtucl wrote this letter.", replies)

    def test_kalkin_asks_about_his_letter_once(self):
        """Denied, he meets the party as usual, and nobody asks for a letter that is in the pack."""
        for at in (("Count denied", "Met Kalkin"), ("Count denied", "Met Kalkin", "Count helped"), ("Count denied", "Met Kalkin", "Count paid")):
            lines, replies = self.said("Kalkin", at, (30063,))
            with self.subTest(at=at):
                self.assertFalse([line for line in lines if line.startswith("My letter!")])
                self.assertFalse(replies & {"What are you writing?", "Give us the letter you're writing."})
        flags = [party.flags for party, line, _ in self.screens(self.key("Kalkin"), ((), (30063,), ())) if line["text"].startswith("Then one of the servants")]
        self.assertTrue(flags and all({"Count denied", "Met Kalkin"} <= set(f) for f in flags))

    def test_kalkin_takes_his_second_letter_with_the_first_refused(self):
        """No room for two gems: letter 3 stays in the pack, and letter 2 can still be handed over."""
        talk = self.talks[self.key("Kalkin")]
        line = next(i for i, line in enumerate(talk) if line["text"].startswith("My letter to Pehtucl!"))
        self.assertIn("We have a letter of yours.", Party({"Met Kalkin"}, {30060, 30061}, ()).replies(talk, line))

    def test_the_shaman_knows_the_party_after_the_secret(self):
        met = [party.flags for party, line, _ in self.screens(self.key("Shaman"), (("Kept the secret",), (), ())) if line["text"].startswith("Our hunters saw you go")]
        self.assertTrue(met and all("Met the shaman" in flags for flags in met))


class TheEggStory(unittest.TestCase):
    """The shaman's story is a second way to show the tribe that its chief is false."""

    def test_the_story_unmasks_dirssa_as_the_song_does(self):
        talk = areastory.numbered(talk_of("tribe-village.json", "Dirssa", None))
        for told in (False, True):
            party = Party(("Tribe gathered", "Kivssan spoke", *(("Heard of the egg",) if told else ())), (), ())
            asked = "Where did the first ssurrans come from?"
            self.assertEqual(asked in party.replies(talk, party.greeting(talk)), told)
        ends = []
        for reply in ("Sing us one of your hunting songs, Dirssa.", asked):
            party = Party(("Tribe gathered", "Kivssan spoke", "Heard of the egg"), (), ())
            ends.append(talk[party.answer(talk, party.greeting(talk), reply)]["actions"])
        self.assertEqual(ends[0], ends[1][-len(ends[0]):])

    def test_the_shaman_tells_it_before_the_tribe_is_called(self):
        talk = areastory.numbered(talk_of("tribe-village.json", "Shaman", None))
        for flags in ((), ("Pens freed", "Met the shaman", "Young home")):
            party = Party(flags, (), ())
            line = party.greeting(talk)
            if not flags:
                line = party.answer(talk, line, "Who are you?")
            party.run(talk[party.answer(talk, line, "Where did the first ssurrans come from?")]["actions"])
            self.assertIn("Heard of the egg", party.flags)


if __name__ == "__main__":
    unittest.main()
