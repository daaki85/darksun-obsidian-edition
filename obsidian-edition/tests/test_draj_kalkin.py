"""Count Kalkin and Kurzak in Draj: who says what as the story stands, and what becomes of the letter."""
import json
import unittest

from dsloader import messengers
from tests.test_draj_people import MAPS, listed, nodes, people

VILLA, PENS, MARKET, HOME = (MAPS[f"draj-{name}.json"] for name in ("villa", "pens", "market", "teaquetzl"))
WON, SLAIN = {"fact": 138}, {"fact": 218}  # (the war; Pehtucl killed in the pens before it)
NECKLACE = {"item": "kalkin-necklace"}
LETTERS = (messengers.STOCK_LETTER, *(m.letter for m in messengers.PEOPLE))


def holds(node, true):
    """Whether NODE's tests hold when only those in TRUE do."""
    known = {json.dumps(test, sort_keys=True) for test in true}
    said = [json.dumps(test, sort_keys=True) in known for test in listed(node)]
    return all(said) and not any(json.dumps(test, sort_keys=True) in known for test in listed(node, "unless"))


def greets(actor, *true):
    """The line ACTOR says first."""
    for line in actor["talk"]:
        if holds(line, true):
            return line["text"]


def replies(line, *true):
    return {a["text"].strip(): a.get("next") for a in line.get("answers", []) if holds(a, true)}


def there(layout, *true):
    return {group for place in layout["encounter"] if holds(place, true)
            for group in (place["group"] if isinstance(place["group"], list) else [place["group"]])}


def has(thing):
    return {"has": thing}


def stopped(*letters):
    return [{"letter": n} for n in letters]


class TheCount(unittest.TestCase):
    count, = people("Kalkin", "Count")

    def line(self, name):
        return next(line for line in self.count["talk"] if line.get("id") == name)

    def test_his_first_words(self):
        """He knows the party at sight only if Pehtucl's first letter reached him."""
        for true, words in (((), "I know who you are!"), (stopped(1), "You are not the servants."),
                            (["Met Kalkin", *stopped(1)], "You again?"), (["Met Kalkin", "Basin done"], "I heard Tectuktitlay scream"),
                            (["Met Kalkin", "Count paid"], "I have paid you!"), (["Met Kalkin", "Count helped"], "My friends!"),
                            (["Count helped", "Pehtucl has letter"], "Pehtucl was here."),
                            (["Count helped", "Pehtucl has letter", "Old master dead"], "My letter is gone, and now Pehtucl is dead."),
                            (["Count helped", has(NECKLACE)], "My necklace is gone!"),
                            ([has(NECKLACE), has(messengers.UNSENT)], "My letter!"),
                            (["Count hostile", "Count helped", has(messengers.UNSENT)], "Guards!")):
            self.assertTrue(greets(self.count, *true).startswith(words), (true, words))

    def test_what_he_says_of_the_war_goes_by_the_letters(self):
        why = self.line("why")
        self.assertEqual(replies(why)["Did you fight in the war?"], "war-sent")
        self.assertEqual(replies(why, *stopped(1, 2, 3, 4))["Did you fight in the war?"], "war-lost")
        for letters in ((), (1,), (4,), (1, 4)):  # (nobody told the party what he had written)
            self.assertNotIn("You wanted the villages crushed.", replies(why, *stopped(*letters)))
        for letters in ((2,), (3,), (2, 3)):
            self.assertIn("You wanted the villages crushed.", replies(why, *stopped(*letters)))

    def test_what_the_party_can_say_to_him(self):
        """Nothing about his letters before it can tell who he is, nor about what he has paid for or been thanked for."""
        everything = [*stopped(1, 2, 3, 4), *(has(n) for n in LETTERS)]
        stranger, robbed = (next(line for line in self.count["talk"] if line["text"].startswith(words))
                            for words in ("You are not the servants.", "My necklace is gone!"))
        wrote = {"We have a letter of yours.", "Pehtucl wrote to you.", "Pehtucl wrote to you after the war."}
        for line in (stranger, robbed):
            self.assertFalse({"papers", "give1", "give2", "give3", "give4"} & set(replies(line, *everything).values()))
        self.assertIn("papers", replies(robbed, "Met Kalkin", *everything).values())
        self.assertIn({"set": "Met Kalkin"}, self.line("who")["actions"])
        for number in LETTERS:  # (any one of them is something for him to read)
            self.assertIn("papers", replies(self.line("who"), "Met Kalkin", has(number)).values())
        self.assertNotIn("papers", replies(self.line("who"), "Met Kalkin").values())
        self.assertTrue(wrote <= set(replies(self.line("papers"), *everything)))
        for line in self.count["talk"]:
            if {"set": "Met Kalkin"} not in line.get("actions", []) and "letter" in replies(line).values():
                self.assertNotIn("letter", replies(line, "Count paid").values(), line["text"])
                self.assertNotIn("letter", replies(line, "Count helped").values(), line["text"])
        letter = self.line("letter")
        self.assertNotIn("Does Pehtucl know about it?", replies(letter))
        self.assertIn("Does Pehtucl know about it?", replies(letter, "Met Kalkin"))
        self.assertNotIn("Does Pehtucl know about it?", replies(letter, "Met Kalkin", "Old master dead"))
        self.assertIn("We stopped your messenger.", replies(self.line("war-lost"), *stopped(3)))
        self.assertNotIn("We stopped your messenger.", replies(self.line("war-lost"), *stopped(3), "Count called brave"))
        self.assertNotIn("Can't he read your mind?", replies(self.line("home"), "Necklace missed"))

    def test_no_menu_shows_a_reply_twice(self):
        """Two replies with the same words are for two cases, of which one holds."""
        for letters in range(16):
            true = [*stopped(*(n + 1 for n in range(4) if letters >> n & 1)), *(has(LETTERS[n]) for n in range(4) if letters >> n & 1)]
            for line in self.count["talk"]:
                shown = [a["text"] for a in line.get("answers", []) if holds(a, true)]
                self.assertEqual(len(shown), len(set(shown)), line["text"])

    def test_his_letters_buy_his_thanks_and_nothing_else_does(self):
        thanks = [node for line in self.count["talk"] for node in nodes(line) if {"set": "Count helped"} in node.get("actions", [])]
        self.assertEqual({action["take"] for node in thanks for action in node["actions"] if "take" in action}, {30060, 30061})
        bed, = [t for t in VILLA["triggers"] if t.get("if") == "Count helped"]
        self.assertTrue(any("rest" in node for node in nodes(bed)))

    def test_the_letter_is_never_sold(self):
        """It comes out of his pocket or off his body: no line gives it, and asking for it starts the fight."""
        self.assertIn(messengers.UNSENT, self.count["loot"])
        gives = [node["give"] for layout in MAPS.values() for node in nodes(layout) if "give" in node]
        self.assertNotIn(messengers.UNSENT, gives)
        self.assertEqual({"set": "Count hostile"}, self.line("rob")["actions"][0])

    def test_his_guards(self):
        guards = people("Count's Guard")
        self.assertEqual(len(guards), 2)
        for guard in guards:
            self.assertEqual(guard["sheet"], guards[0]["sheet"])
            self.assertTrue({1013, 1189, 1021, 1033, 1034, 1035} <= set(guard["loot"]))
            for ability, least in (("STR", 17), ("DEX", 17), ("CON", 17)):
                self.assertGreaterEqual(guard["sheet"][ability], least)
        for one in (self.count, *guards):  # (struck, or a hand in a pocket: they fight together)
            self.assertEqual(one["attacked"], {"unless": "Count hostile", "actions": [{"set": "Count hostile"}, {"fight": "Count"}]})

    def test_the_necklace_is_mind_bar(self):
        item, = VILLA["items"].values()
        self.assertEqual(self.count["loot"][0], NECKLACE)
        self.assertEqual((item["base"], item["power"]), (30018, 168))  # (the Silver Necklace; test_ravtransfer names it)


class TheLetter(unittest.TestCase):
    izel, = people("Izel")
    master, = people("Pehtucl", "Old master")

    def test_whoever_has_it_keeps_it(self):
        """It is handed over once, to Izel or to Pehtucl, and leaves the pack as it is."""
        takes = [actions for layout in MAPS.values() for node in nodes(layout) for actions in node.values()
                 if isinstance(actions, list) and {"take": messengers.UNSENT} in actions]
        self.assertEqual(sorted(next(a["set"] for a in actions if "set" in a) for actions in takes),
                         ["Izel has letter"] * 3 + ["Pehtucl has letter"])  # (Pehtucl alive, dead, and the tally first)

    def test_izel_gets_the_pens(self):
        letter = has(messengers.UNSENT)
        desk = next(line for line in self.izel["talk"] if line.get("id") == "doc")
        for tally in ([], ["Izel has tally"]):
            first = next(line for line in self.izel["talk"] if holds(line, tally))
            self.assertEqual(replies(first, letter, *tally)["We have something for you to read."], "doc")
            self.assertIn("Read this letter. Count Kalkin wrote it.", replies(desk, letter, *tally))
            self.assertNotIn("We have something for you to read.", replies(first, *tally))
            self.assertNotIn("Read this letter. Count Kalkin wrote it.", replies(desk, *tally))
        self.assertEqual([replies(desk, letter, *dead)["Read this letter. Count Kalkin wrote it."] for dead in ([], ["Old master dead"])],
                         ["read", "read-dead"])
        # (she locks nobody up while the party stands there: every way out of the market sets it)
        self.assertIn("I'm writing to tell the Mighty King", greets(self.izel, "Izel has letter", "Izel has tally"))
        ways = [actions for node in nodes(MARKET) for actions in node.values()
                if isinstance(actions, list) and any(isinstance(a, dict) and "move" in a for a in actions)]
        self.assertGreater(len(ways), 5)
        for actions in ways:
            self.assertIn({"when": {"if": "Izel has letter", "actions": [{"set": "Izel settled"}]}}, actions)
        both = greets(self.izel, "Izel settled", "Izel has letter", "Izel has tally")
        self.assertIn("sharing a cell", both)
        self.assertIn("Pehtucl's in one of the cells", greets(self.izel, "Izel settled", "Izel has letter", "Count dead"))
        self.assertIn("that count's in one of the cells", greets(self.izel, "Izel settled", "Izel has letter", "Old master dead"))
        self.assertIn("you killed everybody", greets(self.izel, "Izel settled", "Izel has letter", "Count dead", "Old master dead"))
        for line in self.izel["talk"]:  # (the grain isn't lost to a party that brings her the letter first)
            if "Izel has letter" in listed(line) or line.get("id") == "mine":
                self.assertIn("Look at Balint's tally.", replies(line, "Tally"))
                self.assertNotIn("Look at Balint's tally.", replies(line, "Tally", "Balint gone"))

    def test_who_stands_in_the_pens(self):
        """Pehtucl in his room or his cell, Kurzak in chains or with his keys, and nobody in two places."""
        won = [WON]
        self.assertEqual(there(PENS, *won), {"Old master", "Old captives", "Pens guards", "Ular"})
        self.assertEqual(there(PENS, *won, "Kurzak spared") - there(PENS, *won), {"Kurzak in chains"})
        after = there(PENS, *won, "Kurzak spared", "Izel has letter")
        self.assertEqual(after, {"Cell", "Count's cell", "Kurzak in chains", "Old captives", "Pens guards", "Ular"})
        self.assertIn("Kurzak", there(PENS, *won, "Kurzak spared", "Izel has letter", "Kurzak has keys"))
        self.assertNotIn("Kurzak in chains", there(PENS, *won, "Kurzak spared", "Izel has letter", "Kurzak has keys"))
        self.assertEqual({"Cell", "Count's cell"} & there(PENS, *won, "Izel has letter", "Count dead", "Old master dead"), set())
        self.assertNotIn("Count", there(VILLA, "Izel has letter"))
        self.assertIn("Count", there(VILLA, "Pehtucl has letter"))
        self.assertFalse(there(PENS, "Kurzak spared", "Izel has letter"))  # (before the war)

    def test_kurzak_is_asked_after_before_the_game_takes_him_away(self):
        """GPL 137 takes object 29 off the map at 733h, on the party's first way back, and no flag tells if he lived."""
        hook = PENS["hooks"][0]
        self.assertEqual((hook["script"], hook["before"]), (137, 0x498))
        self.assertIn({"when": {"if": {"here": 29}, "actions": [{"set": "Kurzak spared"}]}}, list(nodes(hook)))
        first = next(line for line in self.master["talk"] if holds(line, []))
        self.assertNotIn("Where's Kurzak?", replies(first))  # (nobody looked: an older save)
        self.assertEqual(replies(first, "Kurzak asked")["Where's Kurzak?"], "kurzak-dead")
        self.assertEqual(replies(first, "Kurzak asked", "Kurzak spared")["Where's Kurzak?"], "kurzak-cell")
        alive = next(line for line in self.master["talk"] if line["text"].startswith("Tectuktitlay raised me"))
        self.assertIn("Did he raise Kurzak, too?", replies(alive, SLAIN, "Kurzak asked"))

    def test_the_ending_tells_one_fate(self):
        """What the serf's last words say of the two, one line at most."""
        fates = ("Pehtucl sits", "Count Kalkin sits", "Pehtucl and Count Kalkin", "Count Kalkin leaves")

        def told(actions, true):
            for action in actions:
                if "message" in action:
                    yield action["message"]
                elif "when" in action:
                    branch = action["when"]
                    yield from told(branch["actions"] if holds(branch, true) else branch.get("else", []), true)
        end = next(line["actions"] for actor in HOME["actors"] for line in actor.get("talk", [])
                   if {"set": "Serf home"} in line.get("actions", []))
        for true, fate in (((), None), (["Count dead"], None), (["Izel has letter"], 2), (["Izel has letter", "Count dead"], 0),
                           (["Izel has letter", "Old master dead"], 1), (["Izel has letter", "Count dead", "Old master dead"], None),
                           (["Pehtucl has letter"], 3), (["Pehtucl has letter", "Count dead"], None)):
            said = [text for text in told(end, true) if text.startswith(fates)]
            self.assertEqual(len(said), int(fate is not None), true)
            if said:
                self.assertTrue(said[0].startswith(fates[fate]), true)


if __name__ == "__main__":
    unittest.main()
