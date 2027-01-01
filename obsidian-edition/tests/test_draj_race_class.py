"""The City of Draj's people react to the race and class of the character talking (2026-12-26): every new road is walked
for each race and class that opens it, and what it changes in play is checked."""
import unittest

from dsloader import areastory, game
from tests.test_isles_quest_order import layout
from tests.test_talk_lists import Party, personal, personal_lines, screens, talk_of

CLASSES = [f"class {name}" for name in game.CREATION_CLASS_NAMES.values() if name]
RACES = ["race " + r for r in ("Human", "Dwarf", "Elf", "Half-elf", "Half-giant", "Halfling", "Mul", "Thri-kreen")]


def each(*flags, gone=((),)):
    """Every race, then every class, a cleric and druid of two classes, and none, in each story state of FLAGS."""
    return [((*state, *who, *roll), (), g) for state in flags for g in gone for roll in ((), ("check passes", "skill passes"))
            for who in [(), ("class Cleric", "class Druid"), *((w,) for w in RACES + CLASSES)]]


# (file, name, group): the story states whose talk asks about race or class.
TALKS = {
    ("draj-market.json", "Drajian Guard", "Avenue guards"): each((), ("Guard passed",)),
    ("draj-market.json", "Drajian Guard", "Night watch"): each((), ("Guard passed",)),
    ("draj-market.json", "Drajian Guard", "Gate guards"): each((), ("Izel has letter",)),
    ("draj-market.json", "Drajian Guard", "Pen guards"): each((), ("Pen hurt",)),
    ("draj-market.json", "Xicotencatl", "Keeper"): each((), ("Sickness known",), ("Fed the hungry",), ("Met Xicotencatl",),
                                                       ("Basin done",), ("Pen hurt", "Sickness known")),
    ("draj-market.json", "Bartender", None): each((), ("Basin done",), ("Brother known",), ("fact 551",)),
    ("draj-market.json", "Fruit Seller", None): each((), ("Grain opened",)),
    ("draj-market.json", "Cloak Seller", None): each((), ("Braxat gone",)),
    ("draj-market.json", "Izel", "Izel"): each((), ("Tally",), ("Basin done",)),
    ("draj-market.json", "Ylakez", None): each((), ("Met Ylakez", "Sickness known"), ("Met Ylakez", "Father known"), ("Basin done",), ("Xicotencatl dead",)),
    ("draj-teaquetzl.json", None, 0): each((), ("News",), ("News", "Met Ylakez"), ("News", "Death told", "Ylakez dead"), ("Ylakez dead",), ("Met Ylakez",)),
    ("draj-pyramid.json", "Chimali", "Alliance"): each((), ("Xicotencatl dead",), ("Met Chimali",), ("Raam news",)),
    ("draj-pyramid.json", "Cocoton", "Alliance"): each(()),
    ("draj-pens.json", "Captive", 3): each((), ("Izel has letter",), ("Izel has letter", "Old master dead"), ("Basin done",), gone=((), ("Pens guards",))),
    ("draj-pens.json", "Pehtucl", "Old master"): each(
        *((*killed, *freed, *more) for killed in ((), ("fact 218",)) for freed in ((), ("Old pens freed",))
          for more in ((), ("fact 551",), ("Kurzak asked",), ("Kurzak asked", "Kurzak spared")))),
    ("draj-pens.json", "Kurzak", "Kurzak in chains"): each(()),
    ("draj-arena.json", None, 2): each((), ("Heard of braxat",)),
    ("draj-villa.json", "House Guard", "Door guards"): each(()),
    ("draj-villa.json", "Tlotipec", "School"): each((), ("Met Ydris", "Sickness known"), ("Met Ydris", "Sickness known", "Met Xicotencatl")),
}


class Reactions(unittest.TestCase):
    def setUp(self):
        self.talks = {key: areastory.numbered(talk_of(*key)) for key in TALKS}

    def test_six_replies_and_the_way_out_last(self):
        """A race's or class's reply leaves the menu it joins at six."""
        for key, talk in self.talks.items():
            for party, line, replies in screens(talk, TALKS[key]):
                if any(personal(node) for node in (line, *line.get("answers", ()))):
                    with self.subTest(key=key, line=line["text"], flags=sorted(party.flags)):
                        self.assertLessEqual(len(replies), 6, replies)
                        self.assertEqual(len(replies), len(set(replies)), replies)
                        self.assertTrue(replies[-1].endswith("Goodbye."), replies)

    def test_every_line_about_race_or_class_is_said(self):
        """Each greeting of a race and each answer behind a race's or class's reply comes up for somebody."""
        for key, talk in self.talks.items():
            said = {id(line) for _, line, _ in screens(talk, TALKS[key])}
            theirs = personal_lines(talk)
            with self.subTest(key=key):
                self.assertTrue(theirs or key[1] == "Pehtucl")  # (he is here for the thief's empty cell)
                self.assertEqual([talk[n]["text"] for n in sorted(theirs) if id(talk[n]) not in said], [])

    def test_a_human_is_greeted_as_before(self):
        """No line for a race or class reaches somebody of another."""
        for key, talk in self.talks.items():
            for _, line, _ in screens(talk, [s for s in TALKS[key] if "race Human" in s[0]]):
                self.assertFalse(personal(line), line)

    def road(self, key, flags, *replies, gone=()):
        """The party after picking REPLIES in turn, and the last line's text."""
        talk, party = self.talks[key], Party(flags, (), gone)
        at = party.greeting(talk)
        party.run(talk[at].get("actions"))
        for reply in replies:
            at = party.answer(talk, at, reply)
        return party, talk[at]

    def test_an_elf_pays_the_guards_more_or_leaves(self):
        for group, lie, passed in (("Avenue guards", "Our master sent us to buy bread.", "He sent us to buy bread."),
                                   ("Night watch", "Our master wants his pulque.", "Our master wants his pulque.")):
            key = ("draj-market.json", "Drajian Guard", group)
            for reply in (lie, "Here's 20 ceramic. You never saw us."):
                party, line = self.road(key, ("race Elf",), reply)
                self.assertNotIn("Guard passed", party.flags)
                self.assertNotIn({"pay": 20}, line.get("actions", []))
                party, line = self.road(key, ("race Elf",), reply, "Here's 50 ceramic.")
                self.assertIn({"pay": 50}, line["actions"])
                self.assertIn("Guard passed", party.flags)
                self.assertIn("Guard passed", self.road(key, ("race Elf",), reply, "We're leaving. Goodbye.")[0].flags)
            self.assertIn("Guard passed", self.road(key, ("race Human",), passed)[0].flags)
            self.assertIn("Guard passed", self.road(key, ("race Half-giant",), "We got lost.")[0].flags)

    def test_a_mul_bluffs_the_pens_day_guards(self):
        key, reply = ("draj-market.json", "Drajian Guard", "Pen guards"), "I'm the new overseer. Hand them over."
        self.assertNotIn("Alarm", self.road(key, ("race Mul", "check passes"), reply)[0].flags)
        self.assertIn("Alarm", self.road(key, ("race Mul",), reply)[0].flags)

    def test_a_psionicist_walks_in_at_the_gate(self):
        key = ("draj-market.json", "Drajian Guard", "Gate guards")
        party, line = self.road(key, ("class Psionicist", "Izel has letter"), "The House of the Mind sent us.")
        self.assertIn("Izel settled", party.flags)
        gate = next(t for t in layout("draj-market.json")["triggers"] if t["rect"] == [82, 9, 2, 2])
        self.assertIn(str(line["actions"][-1]), str(gate))  # (where the gate itself leads)

    def test_a_preserver_is_led_in(self):
        party, _ = self.road(("draj-market.json", "Xicotencatl", "Keeper"), ("class Preserver",), "Do you know this sign?", "Lead the way.")
        self.assertIn("Keeper inside", party.flags)

    def test_a_thief_opens_the_old_pens_lock(self):
        key, reply = ("draj-pens.json", "Captive", 3), "Let me try that lock."
        party, _ = self.road(key, ("class Thief", "skill passes"), reply)
        self.assertIn("Old pens freed", party.flags)
        self.assertNotIn("Pens key", party.flags)  # (nobody paid for it, so there is nothing to give back: #1769)
        party, line = self.road(key, ("class Thief",), reply)
        self.assertNotIn("Old pens freed", party.flags)
        self.assertIn("Pens guards", str(line["actions"]))
        # Nobody asks Pehtucl or his guards for people who are gone.
        for talk, states in ((talk_of("draj-pens.json", "Pehtucl", "Old master"), TALKS["draj-pens.json", "Pehtucl", "Old master"]),
                             (talk_of("draj-pens.json", "Arena Guard", "Pens guards"), [((), (), ())])):
            for party, _, replies in screens(areastory.numbered(talk), [((*f, "Old pens freed"), i, g) for f, i, g in states]):
                self.assertFalse([r for r in replies if r.startswith("We want th")], sorted(party.flags))

    def replies(self, key, *flags):
        """The replies of the greeting a party with FLAGS gets."""
        _, _, replies = next(iter(screens(self.talks[key], [(flags, (), ())])))
        return [reply.strip() for reply in replies]

    def test_a_question_asked_first_closes_no_scene(self):
        """The serf's crops and Ylakez's sick man are still there on the way back (#1770, #1771)."""
        serf, ylakez = ("draj-teaquetzl.json", None, 0), ("draj-market.json", "Ylakez", None)
        for state in (("News",), ("News", "Met Ylakez"), ("News", "Ylakez dead", "Death told")):
            self.assertIn("What killed the crops?", self.replies(serf, *state))
        examine = "I'm a healer. Let me see the sleepers."
        for classes in (("class Cleric",), ("class Druid",), ("class Cleric", "class Druid")):
            self.assertEqual(self.replies(ylakez, "Met Ylakez", "Sickness known", *classes).count(examine), 1)
            party, line = self.road(ylakez, ("Met Ylakez", "Sickness known", *classes), examine, "That's no plague. Something's draining him.")
            self.assertNotIn("I asked at every door", line["text"])  # (she has told them that)
        self.assertNotIn(examine, self.replies(ylakez, "Met Ylakez", "Sickness known"))
        self.assertNotIn(examine, self.replies(ylakez, "Met Ylakez", "Sickness known", "Basin done", "class Cleric"))

    def test_xicotencatl_answers_everybody(self):
        """The cart is a question for whoever isn't a preserver, and the hungry woman comes up only once she is fed (#1772)."""
        keeper = ("draj-market.json", "Xicotencatl", "Keeper")
        cart = "What's the meat for?"
        self.assertIn(cart, self.replies(keeper))
        for fed in ((), ("Fed the hungry",)):
            party, line = self.road(keeper, fed, "Who are you?" if fed else cart)
            shown = [reply["text"].strip() for reply in line["answers"] if party.shows(reply)]
            self.assertEqual("That woman was hungry." in shown, bool(fed))

    def test_nobody_is_let_out_after_a_death(self):
        """With one of them killed the captives won't come out: no guard hands them over, nobody asks for them (#1773)."""
        for group in ("Pen guards", "Pen watch"):
            offered = self.replies_of("draj-market.json", "Drajian Guard", group, "Pen hurt", "race Mul")
            self.assertFalse({"I'm the new overseer. Hand them over.", "We've come for the captives.", "Let them out, or you die."} & offered)
        self.assertFalse({"We're going to stop it.", "That woman was hungry."}
                         & self.replies_of("draj-market.json", "Xicotencatl", "Keeper", "Pen hurt", "Sickness known", "Fed the hungry"))
        for flags in (("Cell hurt",), ("Cell hurt", "fact 218")):
            self.assertFalse([reply for reply in self.replies_of("draj-pens.json", "Pehtucl", "Old master", *flags) if reply.startswith("We want the")])
        self.assertNotIn("What about the slaves in the pens?",
                         self.replies_of("draj-market.json", "Izel", "Izel", "Izel has letter", "Cell hurt"))

    def replies_of(self, file, name, group, *flags):
        """Every reply a party with FLAGS can come to in a talk."""
        talk = areastory.numbered(talk_of(file, name, group))
        return {reply.strip() for _, _, replies in screens(talk, [(flags, (), ())]) for reply in replies}

    def test_the_introduction_outlives_the_basin(self):
        """Whoever follows him in after the basin has stopped is still shown the way to the Alliance (#1774)."""
        cages = ("draj-pyramid.json", "Xicotencatl", "Cage keeper")
        talk = areastory.numbered(talk_of(*cages))
        party = Party(("Basin done", "Keeper inside"), (), ())
        at = party.greeting(talk)
        for reply in ("Who are the people you told us about?", "Take us to them."):
            at = party.answer(talk, at, reply)
        self.assertIn("Passage shown", party.flags)
        self.assertEqual(self.replies_of(*cages, "Basin done", "Passage shown"), {"Goodbye."})
        self.assertIn("Do you know this sign?", self.replies(("draj-market.json", "Xicotencatl", "Keeper"), "Basin done", "class Preserver"))


if __name__ == "__main__":
    unittest.main()
