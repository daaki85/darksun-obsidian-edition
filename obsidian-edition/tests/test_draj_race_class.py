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
    ("draj-market.json", "Drajian Guard", "Pen guards"): each(()),
    ("draj-market.json", "Xicotencatl", "Keeper"): each((), ("Sickness known",), ("Fed the hungry",), ("Met Xicotencatl",)),
    ("draj-market.json", "Bartender", None): each((), ("Basin done",), ("Brother known",), ("fact 551",)),
    ("draj-market.json", "Fruit Seller", None): each((), ("Grain opened",)),
    ("draj-market.json", "Cloak Seller", None): each((), ("Braxat gone",)),
    ("draj-market.json", "Izel", "Izel"): each((), ("Tally",), ("Basin done",)),
    ("draj-market.json", "Ylakez", None): each((), ("Met Ylakez", "Father known"), ("Basin done",), ("Xicotencatl dead",)),
    ("draj-teaquetzl.json", None, 0): each((), ("Ylakez dead",), ("Met Ylakez",)),
    ("draj-pyramid.json", "Chimali", "Alliance"): each((), ("Xicotencatl dead",), ("Met Chimali",), ("Raam news",)),
    ("draj-pyramid.json", "Cocoton", "Alliance"): each(()),
    ("draj-pens.json", "Captive", 3): each((), ("Izel has letter",), ("Izel has letter", "Old master dead"), ("Basin done",), gone=((), ("Pens guards",))),
    ("draj-pens.json", "Pehtucl", "Old master"): each(
        *((*killed, *freed, *more) for killed in ((), ("fact 218",)) for freed in ((), ("Old pens freed", "Pens key"))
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
        self.assertLessEqual({"Old pens freed", "Pens key"}, party.flags)  # (the key is no longer for sale)
        party, line = self.road(key, ("class Thief",), reply)
        self.assertNotIn("Old pens freed", party.flags)
        self.assertIn("Pens guards", str(line["actions"]))
        # Nobody asks Pehtucl or his guards for people who are gone.
        for talk, states in ((talk_of("draj-pens.json", "Pehtucl", "Old master"), TALKS["draj-pens.json", "Pehtucl", "Old master"]),
                             (talk_of("draj-pens.json", "Arena Guard", "Pens guards"), [((), (), ())])):
            for party, _, replies in screens(areastory.numbered(talk), [((*f, "Old pens freed"), i, g) for f, i, g in states]):
                self.assertFalse([r for r in replies if r.startswith("We want th")], sorted(party.flags))


if __name__ == "__main__":
    unittest.main()
