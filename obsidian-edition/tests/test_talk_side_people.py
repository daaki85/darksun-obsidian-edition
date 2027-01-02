"""The people whose talk lost its other questions after one answer (issue 1580): a question leaves the others in place,
in every state the party can come in. At most six replies, no reply twice, the way out last, and every line can be heard."""
import unittest

from dsloader import areastory
from tests.test_talk_lists import Party, personal_lines, screens, talk_of

WARNED = "Queen's wish"


def states(*flags, items=((),), gone=((),)):
    return [(f, i, g) for f in flags for i in items for g in gone]


# (file, name, group): the states the party can come in, as (flags, items, groups gone).
# What became of Citlali and her silk (the stolen silk story), as far as anybody else can hear of it.
SILK = ((), ("Met Citlali",), *(("Met Citlali", *more) for more in (
    ("Silk shown",), ("Silk shown", "Silk settled"), ("Silk shown", "Silk settled", "Bodies left"), ("Silk settled", "Silk warned"),
    ("Silk settled", "Silk seized"), ("Silk settled", "Back door opened"), ("Silk settled", "Citlali dead"))))
TALKS = {
    ("draj-pyramid.json", "Slave", "Hall priests' slave"): states((), ("Basin done",)),
    ("draj-pyramid.json", "Kitchen Slave", None): states((), ("Basin done",)),
    ("draj-pyramid.json", "Xicotencatl", "Cage keeper"): states((), ("Passage shown",), ("Basin done",), ("Alliance gone",)),
    ("draj-pyramid.json", "Cocoton", None): states(
        (), ("Basin done",), ("Basin done", "Field burnt"), *(("Basin done", "Test over", *more) for more in (
            (), ("Secret known",), ("Secret known", "Secret kept"), ("Secret known", "Secret kept", "Chimali taught")))),
    **{("draj-pyramid.json", "Jaguar Warrior", group): states(
        (), ("Robes",), (WARNED,), (WARNED, "Robes"), (WARNED, "Queen dead"), ("Queen betrayed",), ("Basin done",), gone=((), ("High templar",)))
       for group in ("Stair guards", "Garden guards")},
    ("draj-pyramid.json", "Tionaca", None): states(
        *((*met, *news) for met in ((), ("Met queen",), ("Met queen", WARNED), ("Met queen", WARNED, "Queen trusted"),
                                    ("Met queen", WARNED, "Queen betrayed"), ("Met queen", "Basin done"), ("Golem up",), ("Golem up", "Golem broken"),
                                    ("Met queen", WARNED, "Queen betrayed", "Basin done"))
          for news in ((), ("Raam news",))), gone=((), ("High templar", "Golem", "Golem behind"))),
    ("draj-villa.json", "Cuetzal", "Office"): states(
        (), ("Brother known",), ("Brother known", "Ylakez dead"), ("Cuetzal told",), ("Cuetzal told", "Tally"), ("Tally found",), ("Balint paid",),
        ("Balint gone",), ("Balint gone", "Izel has tally"), ("Balint gone", "Balint dead"),
        ("Balint gone", "Balint dead", "Cuetzal told")),
    ("draj-market.json", "Potter", None): states(
        *((*at, *more) for at in ((), ("Basin done",)) for more in ((), ("Grain opened",), ("Obelisk lit",), ("Walked out",), ("Walked out", "Braxat gone"))), items=((), ("obelisk-gem",))),
    ("draj-villa.json", "Slave", None): states((), ("Tlotipec dead",), ("Knots known",), ("Knots known", "Tlotipec dead"), ("Knots known", "Knots found")),
    ("draj-villa.json", "Tlotipec", None): states(
        *((*met, *more) for met in ((), ("Met Ydris",), ("Met Ydris", "Ydris dead"))
          for more in ((), ("Sickness known",), ("Sickness known", "Met Xicotencatl"), ("Sickness known", "Met Xicotencatl", "Pen freed"),
                       ("Sickness known", "Xicotencatl dead"), ("Sickness known", "Basin done"), ("Sickness known", "Keeper inside")))),
    ("draj-pens.json", "Pehtucl", "Old master"): states(
        *((*killed, *tip, *kurzak, *basin) for killed in ((), ("fact 218",)) for tip in ((), ("fact 551",)) for basin in ((), ("Basin done",))
          for kurzak in ((), ("Kurzak asked",), ("Kurzak asked", "Kurzak spared"), ("Kurzak asked", "Kurzak spared", "Met Kurzak"))),
        ("Old master scared", "Pens key"), ("Old master scared", "Pens key", "Old pens freed"), ("Pehtucl has letter", "Pens key", "Old pens freed"),
        ("Old pens freed",), ("fact 218", "Old pens freed"),  # (a thief has been at the lock)
        items=((), (30063,))),
    ("draj-market.json", "Drajian Guard", "Gate guards"): states((), ("Robes",), ("Alarm",)),
    ("draj-market.json", "Drajian Guard", "Post guards"): states((), ("Grain opened",), ("Izel has tally",), ("Izel dead",), ("Alarm",), ("Alarm", "Izel dead")),
    ("draj-market.json", "Slave", "Folk"): states((), ("Pen freed",)),
    ("draj-market.json", "Deserter", None): states(()),
    ("draj-market.json", "Captive", "Pen captives"): states((), ("Met Xicotencatl",), ("Pen hurt",), gone=((), ("Pen guards", "Pen watch"))),
    ("draj-market.json", "Hungry Woman", None): states((), ("Fed the hungry",), ("Balint paid",), ("Balint paid", "Fed the hungry"), ("Grain opened",)),
    ("draj-market.json", "Obsidian Smith", None): states((), ("Heart forged",), ("Dear told",), items=((), ("golem-heart",), ("stoneheart",))),
    ("draj-market.json", "Fruit Seller", None): states(*((*at, *more) for at in ((), ("Grain opened",), ("Dear told",)) for more in SILK)),
    ("draj-market.json", "Cloak Seller", None): states((), ("Dear told",), ("Braxat gone",)),
    ("draj-market.json", "Cuetzal", "Tavern"): states(
        *((*at, *more) for at in ((), ("Brother known",), ("Brother known", "Ylakez dead"), ("Cuetzal told", "Brother known"),
                                  ("Cuetzal told", "Tally", "Tally found"), ("Cuetzal told", "Tally found"), ("Balint gone",),
                                  ("Balint gone", "Izel has tally"), ("Balint gone", "Balint dead"))
          for more in ((), ("Sickness known",), ("Sickness known", "Izel dead"), ("Sickness known", "Robes")))),
    ("draj-market.json", "Xicotencatl", "Keeper"): states(
        (), ("Sickness known",), ("Fed the hungry",), ("Fed the hungry", "Sickness known"), ("Met Xicotencatl",), ("Met Xicotencatl", "Pen hurt"),
        ("Pen freed",), ("Tlotipec vouches",), ("Basin done",)),
    ("draj-market.json", "Ylakez", None): states(
        *((*at, *more) for at in ((), ("Met Ylakez",), ("Met Ylakez", "Father known"), ("Met Ylakez", "Sickness known"),
                                  ("Met Ylakez", "Sickness known", "Father known"), ("Met Ylakez", "Sickness known", "Father known", "Cuetzal dead"),
                                  ("Basin done",), ("Met Ylakez", "Basin done"), ("Met Ylakez", "Basin done", "Father known"), ("fact 165",), ("fact 165", "News"), ("News",))
          for more in ((), ("Balint gone",), ("Balint gone", "Balint dead"), ("Balint gone", "Balint dead", "Spare asked"),
                       ("Balint gone", "Izel has tally"), ("Cuetzal told",), ("Xicotencatl dead",)))),
    ("merchants-isle.json", "House Guard", "Sent guard"): states(()),
    ("merchants-isle.json", "Relic Trader", None): states(()),
    ("tsalaxa-outpost.json", "Daughter", None): states(
        (), ("Heir dead",), ("Matriarch dead",), ("Heir cured",), ("Heir cured", "Matriarch dead"),
        *(("Heir cured", "Heir home", *more, *end) for more in ((), ("Matriarch dead",)) for end in ((), ("Boy's word",), ("Boy dead",))),
        *((("Daughter called", "Plea heard", *more)) for more in ((), ("Matriarch dead",))), items=((), ("cure",))),
    ("tribe-village.json", "Ssurran warrior", 4): states((), ("Village roused",), ("Pens freed",), ("Shaman dead",), ("Shaman dead", "Pens freed")),
    ("tribe-village.json", "Ssurran tanner", 6): states((), ("Village roused",), ("Dirssa unmasked",), ("Shaman dead",)),
    ("tribe-village.json", "Ssurran hatchling", 7): states((), ("Village roused",), ("Shaman dead",), ("Pens freed",)),
    ("druids-isle.json", "Heir", "Boy"): states((), ("Druid dead",), ("Heir home",), ("Heir home", "Daughter dead")),
    ("giants-isle.json", "Old Gardener", None): states(
        *((*lamp, *fight, *cut) for lamp in ((), ("Promised",), ("Promised", "Met the brother"), ("Promised", "Watcher dead"), ("Promised", "Met the brother", "Watcher dead"))
          for fight in ((), ("Giants fought",), ("Camp roused",)) for cut in ((), ("Flower cut",)))),
}


class SidePeople(unittest.TestCase):
    def setUp(self):
        self.talks = {key: areastory.numbered(talk_of(*key)) for key in TALKS}

    def test_six_replies_and_the_way_out_last(self):
        for key, talk in self.talks.items():
            for party, line, replies in screens(talk, TALKS[key]):
                if "answers" in line:
                    with self.subTest(key=key, line=line["text"], flags=sorted(party.flags)):
                        self.assertLessEqual(len(replies), 6, replies)
                        self.assertEqual(len(replies), len(set(replies)), replies)
                        self.assertTrue(replies and replies[-1].endswith("Goodbye."), replies)

    def test_a_reply_that_always_shows(self):
        """Where every reply has a condition, the game's menu gets a Goodbye of the Loader's own under the talk's."""
        for key, talk in self.talks.items():
            for line in talk:
                if "answers" in line:
                    with self.subTest(key=key, line=line["text"]):
                        self.assertTrue([a for a in line["answers"] if not a.keys() & {"if", "unless"}], line["answers"])

    def test_every_line_is_said_somewhere(self):
        for key, talk in self.talks.items():
            said = {id(line) for _, line, _ in screens(talk, TALKS[key])} | {id(talk[n]) for n in personal_lines(talk)}
            with self.subTest(key=key):
                self.assertEqual([line.get("text") for line in talk if id(line) not in said], [])

    def test_no_answer_is_a_dead_end(self):
        """Asked one of several questions, a person's answer is never followed by the way out alone (or by nothing)."""
        for key, talk in self.talks.items():
            for party, line, replies in screens(talk, TALKS[key]):
                asked = [r for r in replies if r.endswith("?")]
                for reply in asked if len(asked) > 1 else ():
                    after = Party(party.flags, party.items, party.gone)
                    to = after.answer(talk, talk.index(line), reply)
                    if "actions" in talk[to] and "answers" not in talk[to]:  # (Cuetzal goes out for the robes)
                        continue
                    with self.subTest(key=key, line=line["text"], reply=reply):
                        self.assertGreater(len(after.replies(talk, to)), 1, talk[to]["text"])


if __name__ == "__main__":
    unittest.main()
