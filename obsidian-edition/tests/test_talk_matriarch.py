"""The Matriarch of House Tsalaxa (tsalaxa-outpost.json): her talk is a list to work through, in every state the story can bring
the party to her in. The model of the flags is test_isles_quest_order's."""
import re
import unittest

from test_isles_quest_order import World, layout, person

# What the party can have done when it comes to her: name -> (facts, items).
SEEN, KEPT, REFUSED = {"Saw the pens"}, {"Saw the pens", "Kept the secret"}, {"Saw the pens", "Refused his money"}
FREED = {"Saw the pens", "Pens freed", "House fought"}
UNMASKED = {"Saw a false face", "Patriarch unmasked"}
PLEA = KEPT | {"Asked for the Druid", "Plea heard", "Let in"}
FLOWER = PLEA | {"Flower wanted"}
BREWED = FLOWER | {"Cure brewed"}
CURED = BREWED | {"Heir cured"}
PAID = CURED | {"Debt named"}
HOME = PAID | {"Heir home"}
RING = UNMASKED | {"Signet given"}
FALLEN = HOME | RING | {"Ruler fallen"}
PACT = FALLEN | {"Told of the ruler", "Pact"}
STATES = {
    "a stranger": (set(), ()), "seen the cages": (SEEN, ()), "young killed": (SEEN | {"Young dead"}, ()),
    "took his money": (KEPT, ()), "refused his money": (REFUSED, ()), "refused, then took it": (REFUSED | KEPT, ()),
    "freed the young": (FREED, ()), "took his money and freed them": (KEPT | FREED, ()),
    "her daughter killed": ({"Daughter dead"}, ()), "her daughter killed, took his money": (KEPT | {"Daughter dead"}, ()),
    "her daughter killed, cages open": (FREED | {"Daughter dead", "Grief"}, ()),
    "her son killed, a stranger": ({"Heir dead"}, ()), "her son killed after the plea": (PLEA | {"Heir dead"}, ()),
    "her son killed, a false face seen": (PLEA | {"Heir dead", "Saw a false face"}, ()),
    "both her children killed": (PLEA | {"Heir dead", "Daughter dead"}, ()),
    "he fell before the plea": (UNMASKED, ()), "he fell before the plea, a full pack": (UNMASKED, ("full",)),
    "he fell, and her daughter": (UNMASKED | {"Daughter dead"}, ()), "he fell, and her son": (UNMASKED | {"Heir dead"}, ()),
    "asked, then he fell": (KEPT | UNMASKED | {"Asked for the Druid"}, ()),
    "said yes": (PLEA, ()), "said yes to the messenger": (FREED | {"Plea heard", "Let in"}, ()),
    "said yes, a false face seen": (PLEA | {"Saw a false face"}, ()), "said yes, he fell": (PLEA | RING, ()),
    "a flower wanted": (FLOWER, ()), "a flower wanted, a false face seen": (FLOWER | {"Saw a false face"}, ()),
    "the Druid killed": (FLOWER | {"Druid dead"}, ()), "the Druid killed, the cure in the pack": (BREWED | {"Druid dead", "Saw a false face"}, ("cure",)),
    "the Druid killed, he fell": (BREWED | RING | {"Druid dead"}, ("cure",)),
    "the cure lost": (BREWED, ()), "the cure": (BREWED, ("cure",)), "the cure, one drink given": (BREWED | {"Toma cured"}, ("cure",)),
    "the last drink": (BREWED | {"Toma cured", "Third measure"}, ("cure",)), "the cure, cages open": (BREWED | FREED, ("cure",)),
    "the cure, young killed": (BREWED | {"Young dead"}, ("cure",)), "the cure, a false face seen": (BREWED | {"Saw a false face"}, ("cure",)),
    "the cure, her daughter killed": (BREWED | {"Daughter dead"}, ("cure",)), "the cure, he fell": (BREWED | RING, ("cure",)),
    "the cure and nothing said": (BREWED - PLEA | {"Plea heard", "Let in"} | FREED, ("cure",)),
    "cured": (CURED, ()), "cured, cages open": (CURED | FREED, ()), "paid": (PAID, ()), "paid, a false face seen": (PAID | {"Saw a false face"}, ()),
    "home": (HOME, ()), "home, a false face seen": (HOME | {"Saw a false face"}, ()), "home, he fell": (HOME | RING, ()),
    "home, then killed": (HOME | {"Boy dead"}, ()), "home, the Druid killed": (HOME | {"Druid dead"}, ()),
    "her daughter killed after the cure": (HOME | {"Daughter dead"}, ()),
    "the hall called": (PAID | {"Saw a false face", "Hall called"}, ()),
    "the hall called, her son killed": (PLEA | {"Saw a false face", "Hall called", "Heir dead"}, ()),
    "the ruler killed": (FALLEN, ()), "the ruler killed, bones found": (FALLEN | {"True bones"}, ()),
    "the ruler killed, cages open": (FALLEN | FREED, ()), "the ruler killed, young killed": (FALLEN | {"Young dead"}, ()),
    "the ruler killed, the shaman killed": (FALLEN | {"Shaman dead"}, ()), "the ruler killed, her son killed": (FALLEN - CURED | PLEA | {"Heir dead"}, ()),
    "the ruler killed, her son sick": (PLEA | RING | {"Ruler fallen"}, ()), "the ruler killed, a full pack": (FALLEN, ("full",)),
    "the pact": (PACT | {"Ironbulwark given"}, ()), "the pact, her son sick": (PLEA | RING | {"Ruler fallen", "Told of the ruler", "Pact", "Ironbulwark given"}, ()),
    "the pact, her son sick, a flower wanted": (FLOWER | RING | {"Ruler fallen", "Told of the ruler", "Pact", "Ironbulwark given"}, ()),
    "the pact, her daughter killed": (PACT | {"Ironbulwark given", "Daughter dead"}, ()),
    "the ruler killed before the plea": (RING | {"Ruler fallen"}, ()), "the ruler and the shaman killed before the plea": (RING | {"Ruler fallen", "Shaman dead"}, ()),
    "the Druid killed before the plea": (RING | {"Druid dead"}, ()), "both her children killed, no plea": (FREED | {"Heir dead", "Daughter dead"}, ()),
    "both her children killed, the hall called": (FREED | {"Heir dead", "Daughter dead", "Saw a false face", "Hall called"}, ()),
    "both her children killed, a false face seen": (FREED | {"Heir dead", "Daughter dead", "Saw a false face"}, ()),
    "her daughter killed after the cure, a false face seen": (HOME | {"Daughter dead", "Saw a false face"}, ()),
    "her son killed after he fell": (PLEA | RING | {"Heir dead"}, ()), "both her children killed after he fell": (PLEA | RING | {"Heir dead", "Daughter dead"}, ()),
    "her daughter and the Druid killed": (PLEA | {"Daughter dead", "Druid dead"}, ()),
    "the pact, her daughter killed, the shield left": (PACT | {"Daughter dead"}, ()),
    "the pact, one child left": (PACT - (CURED - PLEA) | {"Daughter dead", "Ironbulwark given"}, ()),
    "the pact, one child left, no plea": (RING | {"Ruler fallen", "Told of the ruler", "Pact", "Daughter dead", "Ironbulwark given"}, ()),
    "the pact, one child left, a flower wanted": (FLOWER | RING | {"Ruler fallen", "Told of the ruler", "Pact", "Daughter dead", "Ironbulwark given"}, ()),
    "the Druid met before the plea": (RING | {"Flower wanted"}, ()), "asked, the Druid met before the yes": (RING | {"Asked for the Druid", "Flower wanted"}, ()),
    "the pact, one child left, the Druid met before the plea": (RING | {"Flower wanted", "Ruler fallen", "Told of the ruler", "Pact", "Daughter dead", "Ironbulwark given"}, ()),
    "the ruler killed, asked": (RING | {"Asked for the Druid", "Ruler fallen"}, ()), "the ruler killed, asked, the Druid met": (RING | {"Asked for the Druid", "Ruler fallen", "Flower wanted"}, ()),
    "the ruler and the Druid killed, asked": (RING | {"Asked for the Druid", "Ruler fallen", "Druid dead"}, ()),
    "the ruler and the shaman killed, asked": (RING | {"Asked for the Druid", "Ruler fallen", "Shaman dead"}, ()),
    "a flower wanted, he fell": (FLOWER | RING, ()), "the ruler killed, a flower wanted": (FLOWER | RING | {"Ruler fallen"}, ()), "the ruler and the shaman killed, a flower wanted": (FLOWER | RING | {"Ruler fallen", "Shaman dead"}, ()),
    "the pact, her son killed": (PLEA | RING | {"Ruler fallen", "Told of the ruler", "Pact", "Heir dead"}, ()),
    "her son killed, cages open": (FREED | {"Heir dead"}, ()), "her son killed, cages open, a false face seen": (FREED | {"Heir dead", "Saw a false face"}, ()),
    "her pilot killed, took his money": (KEPT | {"Pilot dead"}, ()), "her pilot killed after the plea": (PLEA | {"Pilot dead"}, ()),
    "her pilot killed, he fell": (PLEA | RING | {"Pilot dead"}, ()), "her pilot killed, he fell before the plea": (RING | {"Pilot dead"}, ()),
    "her pilot and her son killed, he fell": (RING | {"Pilot dead", "Heir dead"}, ()), "her pilot killed, the cure": (BREWED | {"Pilot dead"}, ("cure",)),
}
YES = "We'll find the Druid."


class Party(World):
    """Counts what it is paid, and holds the shield's offer."""

    def __init__(self, flags=(), items=()):
        super().__init__(flags, set(items) - {"full"}, full_pack="full" in items)
        self.paid = []

    def run(self, actions):
        for action in actions or ():
            if "xp" in action or "money" in action:
                self.paid.append(action.get("xp") or action["money"])
            elif "offer" in action and not self.full_pack:
                super().run(action["offer"]["actions"])
            else:
                super().run([action])

    def state(self):
        return frozenset(self.flags), frozenset(self.items | ({"full"} if self.full_pack else set()))


class Matriarch(unittest.TestCase):
    def setUp(self):
        self.house = layout("tsalaxa-outpost.json")
        self.talk = person(self.house, "Matriarch")["talk"]

    def visits(self, name):
        """Every line that can come up from this state on, over any number of visits: (the party by then, the line's index, its replies)."""
        pending, seen = [(*Party(*STATES[name]).state(), None)], set()
        while pending:
            flags, items, node = state = pending.pop()
            if state in seen:
                continue
            seen.add(state)
            party = Party(flags, items)
            if node is None:
                node = party.greeting(self.talk)
                party.run(self.talk[node].get("actions"))
                pending.append((*party.state(), node))
                continue
            replies = party.replies(self.talk, node)
            yield party, node, replies
            for reply in replies or [None]:
                after = Party(flags, items)
                line = after.answer(self.talk, node, reply) if reply else None
                pending.append((*after.state(), line))

    def everywhere(self, check):
        """Runs check(party, the line's index, the line, its replies) on every line of every state."""
        for name in STATES:
            for party, node, replies in self.visits(name):
                with self.subTest(state=name, line=self.talk[node]["text"], flags=sorted(party.flags)):
                    check(party, node, self.talk[node], replies)

    def say(self, party, *replies):
        """Greet her, then pick these; returns the text of the line the talk stands at (None when it has ended)."""
        node = party.greeting(self.talk)
        party.run(self.talk[node].get("actions"))
        for reply in replies:
            node = party.answer(self.talk, node, reply)
        return None if node is None else self.talk[node]["text"]

    def test_every_menu_offers_a_choice_and_a_way_out(self):
        lines, offered = set(), set()

        def check(_, node, line, replies):
            lines.add(node)
            offered.update((node, r) for r in replies)
            if "answers" not in line:
                return
            self.assertTrue(2 <= len(replies) <= 7, replies)
            self.assertEqual(len(replies), len(set(replies)))
            self.assertIn(replies[-1], ("Goodbye.", "Not yet. Goodbye."))
        self.everywhere(check)
        # Between them the states show every line and every reply she has.
        self.assertEqual(set(range(len(self.talk))) - lines, set())
        self.assertEqual({(i, a["text"].strip()) for i, line in enumerate(self.talk) for a in line.get("answers", [])} - offered, set())

    def test_every_reply_leads_somewhere(self):
        """No reply shown leads to a line whose own tests would end the talk."""
        def check(party, node, line, replies):
            for reply in replies:
                a = next(a for a in line["answers"] if a["text"].strip() == reply and party.shows(a))
                self.assertEqual(Party(*party.state()).answer(self.talk, node, reply) is None, "next" not in a, reply)
        self.everywhere(check)

    def test_only_what_is_so_is_said(self):
        needs = {"We've seen what's in your cellar.": "Saw the pens", "The Druid needs a flower for the cure.": "Flower wanted", "We've met the Druid. He needs a flower.": "Flower wanted",
                 "Something's been stealing people's faces.": "Saw a false face", "Your son is safe with his father.": "Heir home",
                 "It's dead. We found your husband's bones.": "True bones", "It's dead. We never found your husband.": "Ruler fallen",
                 "What will Draj say about the pens?": "Pact", "A year, and you didn't know?": "Signet given",
                 "You lived with a false husband for a year?": "Signet given", "Where did your false husband come from?": "Signet given", "What if you're wrong?": "Hall called"}
        without = {"How is your son?": {"Heir dead", "Heir cured"}, "How is your daughter?": {"Daughter dead"}, YES: {"Plea heard", "Druid dead"},
                   "The tribe's shaman is here.": {"Shaman dead"}, "What if we tell your husband?": {"Patriarch unmasked"},
                   "Something's been stealing people's faces.": {"Patriarch unmasked", "Hall called"}, "Your son is safe with his father.": {"Boy dead", "Druid dead"},
                   "The Druid needs a flower for the cure.": {"Druid dead", "Cure brewed"}, "We've met the Druid. He needs a flower.": {"Druid dead", "Cure brewed", "Plea heard"},
                   "What did you tell your husband?": {"Patriarch unmasked"}, "What will you pay us?": {"Druid dead", "Heir cured", "Heir dead"},
                   "Swear it on your son instead.": {"Heir dead", "Boy dead"}, "Give this to your son.": {"Heir cured", "Heir dead", "Druid dead"}}

        def check(party, _, line, replies):
            for reply in replies:
                self.assertTrue(reply not in needs or needs[reply] in party.flags, reply)
                self.assertFalse(without.get(reply, set()) & party.flags, reply)
            if "answers" in line and re.search("before I lose my son|My son is sick|do I sit here and watch him", line["text"]):
                self.assertFalse({"Heir dead", "Heir cured"} & party.flags)
            if "wine" in line["text"]:
                self.assertFalse({"Kept the secret", "Patriarch unmasked"} & party.flags)
        self.everywhere(check)

    def test_no_is_not_the_last_word(self):
        """Refused, doubted, threatened or left standing, she asks again: the next visit still leads to the pilot and the open gate."""
        ask = ("What's making him sick?", "Who is he?", "Your husband isn't his father?", "Why tell us?")
        for state, first in {"took his money": "What is it?", "refused his money": "What do you want?", "freed the young": "What do you want?",
                             "her daughter killed, cages open": "What do you want?"}.items():
            for no in (("We can't help you.",), ("You stole a child?", "Then you had this coming."), ("You stole a child?", "We can't help you."),
                       ("What will you pay us?", "We want more than your word.", "Goodbye."), ("Why should we believe you?", "Goodbye."), ("Goodbye.",)):
                with self.subTest(state=state, no=no):
                    party = Party(*STATES[state])
                    self.say(party, first, *ask, *no)
                    self.assertFalse({"Plea heard", "Let in"} & party.flags)
                    self.assertIn("He waits at the pier", self.say(party, YES))
                    self.assertLessEqual({"Plea heard", "Let in"}, party.flags)
        party = Party(*STATES["took his money"])
        self.assertIn("Go and tell him, then", self.say(party, "What is it?", *ask[:3], "What if we tell your husband?"))
        self.assertIn("Dared", party.flags)  # (and the patriarch can be told)
        self.assertIn("before I lose my son", self.say(party, "What is it?", *ask))

    def test_a_party_that_refused_his_money_is_let_in(self):
        self.assertIn("refuse his thousand ceramic", self.say(Party(*STATES["refused his money"])))
        self.assertIn("close the door", self.say(Party(*STATES["refused, then took it"])))  # (the money counts from then on)
        self.assertIn("If my husband hired you", self.say(Party(*STATES["seen the cages"])))
        self.assertEqual(self.house["flags"]["Refused his money"], {"number": 188, "bit": 10})
        self.assertFalse([a for line in self.talk for n in (line, *line.get("answers", [])) for a in n.get("actions", ())
                          if a.get("set") == "Refused his money"])  # (only her husband can hear it)

    def test_the_plea_is_open_even_once_he_has_fallen(self):
        """Her pilot sails for the plea or for her husband's ring: a party that killed her husband first, or her son, can still be sent."""
        party = Party(*STATES["he fell before the plea"])
        self.assertIn("This was its ring", self.say(party))
        self.assertIn("used to sit by my son's bed", self.say(party))
        self.say(party, "What is it?", "What's making him sick?", "Why can't you ask him?", "Then go and ask him.", "Why tell us?", YES)
        self.assertIn("Plea heard", party.flags)
        party = Party(*STATES["he fell, and her son"])
        self.assertIn("You killed my son in his bed.", self.say(party))  # (once)
        self.assertIn("This was its ring", self.say(party))
        self.assertIn("At the pier", self.say(party, "Where do we look?", "Where is your old pilot?"))
        self.assertNotIn("Plea heard", party.flags)

    def test_the_plea_outlives_the_ruler(self):
        """Told of the ruler's end, she still has a dying son, and says so to a party that never heard of him."""
        party = Party(*STATES["the ruler killed before the plea"])
        self.assertIn("sit with my son", self.say(party, "It's dead. We never found your husband.", "What will you do now?"))
        self.assertIn("My son is sick", self.say(Party(party.flags | {"Pact", "Ironbulwark given"}), "What will you do now?", "What's wrong with him?"))
        self.assertIn("My son is sick", self.say(Party(party.flags | {"Shaman dead"}), "What will you do now?", "What's wrong with him?"))

    def test_nobody_is_sent_to_a_dead_druid(self):
        party = Party(*STATES["the Druid killed before the plea"])
        self.assertIn("He heard you come in", self.say(party, "What is it?", "What's making him sick?", "Who is he?", "Your husband isn't his father?", "Why tell us?",
                                                    "The Druid is dead."))
        self.assertLessEqual({"Plea heard", "Let in"}, party.flags)  # (heard, and never asked again)
        late = Party({"Plea heard", "Asked for the Druid", "Let in", "Druid dead"}, {"cure"})
        self.assertIn("the scales come back", self.say(late, "The Druid's dead, so the cure won't last."))
        self.assertIn("you came to sell me silk", self.say(late))
        late.flags |= {"Saw a false face"}
        self.assertIn("I am not mad", self.say(late, "Something's been stealing people's faces."))

    def test_no_thanks_for_those_who_killed_her_child(self):
        for dead in ("Heir dead", "Daughter dead"):
            party = Party(PACT - (CURED - PLEA - BREWED) | {dead, "Grief", "Mourned her son"})
            self.assertIn("I pay what I owe", self.say(party, "What is it?"))
            self.assertIn("Now go." if dead == "Heir dead" else "You owe me a daughter.", self.say(party))
            self.assertIn("Keep your pity", self.say(Party(FALLEN | {dead, "Grief", "Mourned her son"}), "It's dead. We never found your husband.", "We're sorry."))

    def test_each_debt_is_paid_once(self):
        once = {6000: "Heir cured", 2000: "Debt named", 4000: "Signet given", 10000: "Pact"}

        def check(party, node, _, replies):
            for reply in replies:
                after = Party(*party.state())
                after.answer(self.talk, node, reply)
                for paid in after.paid:
                    self.assertNotIn(once[paid], party.flags)
                    self.assertIn(once[paid], after.flags)
        self.everywhere(check)
        party = Party(*STATES["the last drink"])
        self.assertIn("name your reward", self.say(party, "What will you give us for it?", "Give this to your son.", "The Druid didn't say.",
                                                   "You took him from his father. He goes back.", "A year, until his blood is clear.",
                                                   "Does he know who his father is?", "Tell him first. We'll wait."))
        self.assertEqual((party.items, party.paid), (set(), [6000]))
        self.assertIn("I bought salt", self.say(party, "Five thousand ceramic.", "Two thousand ceramic."))
        self.assertEqual(party.paid, [6000, 2000])
        self.assertNotIn("reward", self.say(party))

    def test_the_pact_can_be_left_and_taken_up_again(self):
        for state, freed in {"the ruler killed": True, "the ruler killed, young killed": False}.items():
            with self.subTest(state=state):
                party = Party(*STATES[state])
                self.say(party, "It's dead. We never found your husband.", "The tribe's shaman is here.", "What about the ones you already sold?", "Goodbye.")
                self.assertIn("still waiting", self.say(party))
                self.say(party, "Ask her. She's standing right there.", "Swear it on your son instead.", "Shaman, will the tribe take that?",
                         "Your house still sells slaves in Draj.", "Goodbye.")
                self.assertEqual((party.paid, "Pens freed" in party.flags), ([10000], freed))
                self.assertIn("iron shield", self.say(party, "What is it?"))
                self.assertIn("Ironbulwark given", party.flags)
                self.assertIn("You are welcome in this house", self.say(party))

    def test_she_speaks_as_a_noble(self):
        for line in self.talk:
            self.assertNotRegex(line["text"], r"n't\b|\b(?i:I|you|we|they|he|she|it|that|there|what|who|let)'\w")


if __name__ == "__main__":
    unittest.main()
