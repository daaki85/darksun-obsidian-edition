"""The patriarch of House Tsalaxa's talk: a list of questions to work through, a bargain over the raid's pay, and a
thousand ceramic that can be turned down to his face. Every road through it, from every state the story can bring."""
import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_isles_quest_order import World, layout, person  # noqa: E402

MET, HIRED, FOUGHT, PAID, BETTER = "Met the patriarch", "Hired", "Raid fought", "Paid for the raid", "Better price"
OFFERED, GREEDY, CAUGHT, DARED = "Heard his offer", "Asked too much", "Caught him out", "Dared"
WIFE, GIRL, SON = "Matriarch dead", "Daughter dead", "Heir dead"
SAW, KEPT, REFUSED, FREED, DEAD, HEARD = ("Saw the pens", "Kept the secret", "Refused his money", "Pens freed", "Young dead",
                                          "Heard the raider")
WORK = ([], [MET], [MET, HIRED], [MET, HIRED, BETTER], [MET, HIRED, FOUGHT, HEARD], [MET, HIRED, BETTER, FOUGHT], [MET, HIRED, BETTER, FOUGHT, HEARD],
        [MET, HIRED, FOUGHT, PAID], [MET, HIRED, BETTER, FOUGHT, HEARD, PAID])
CAGES = ([], [SAW], [SAW, DEAD], [SAW, FREED], [SAW, OFFERED], [SAW, OFFERED, REFUSED], [SAW, OFFERED, KEPT], [SAW, OFFERED, REFUSED, KEPT], [SAW, OFFERED, KEPT, DEAD], [SAW, OFFERED, DEAD],
         [SAW, OFFERED, KEPT, FREED], [DARED], [DARED, SAW, OFFERED], [WIFE], [GIRL], [SON], [WIFE, SAW, OFFERED, KEPT], [GIRL, SAW, DEAD],
         [WIFE, SAW], [GIRL, SAW], [GIRL, SAW, OFFERED], [SON, SAW], [SON, SAW, OFFERED], [DARED, GIRL], [DARED, SAW], [DARED, SAW, FREED],
         [DARED, SAW, OFFERED, KEPT, FREED], [DARED, SAW, DEAD], [DARED, SAW, OFFERED, DEAD], [DARED, SAW, OFFERED, KEPT, DEAD])
STARTS = [(*work, *cages) for work, cages in itertools.product(WORK, CAGES) if MET in work or not {OFFERED} & set(cages)]
ASKED = "About the young in your cellar...."
ABOUT_CAGES = {"We've seen your pens.", "About the young in your cellar....", "They want their children back!", "They came for their children!"}


class Hall(World):
    """The world, with a fact taken back and the ceramic he pays added up."""
    ceramic = 0

    def run(self, actions):
        super().run(actions)
        self.flags -= {a["clear"] for a in actions or () if "clear" in a}
        self.ceramic += sum(a["money"] for a in actions or () if "money" in a)


class Patriarch(unittest.TestCase):
    def setUp(self):
        self.house = layout("tsalaxa-outpost.json")
        self.talk = person(self.house, "Patriarch", "Audience")["talk"]

    def visits(self, start):
        """Every line that can come up from START, over any number of visits: (what is so by then, the line, its replies)."""
        pending, seen = [(frozenset(start), None)], set()
        while pending:
            flags, node = state = pending.pop()
            if state in seen:
                continue
            seen.add(state)
            world = Hall(flags)
            if node is None:
                node = world.greeting(self.talk)
                world.run(self.talk[node].get("actions"))
                pending.append((frozenset(world.flags), node))
                continue
            replies = world.replies(self.talk, node)
            yield world, self.talk[node], replies
            for reply in replies:
                after = Hall(flags)
                line = after.answer(self.talk, node, reply)
                pending.append((frozenset(after.flags), line))

    def say(self, world, *texts):
        """A visit: his greeting, then TEXTS. Gives the last line said, or None when the talk ended on a reply."""
        node = world.greeting(self.talk)
        world.run(self.talk[node].get("actions"))
        for text in texts:
            node = world.answer(self.talk, node, text)
        return None if node is None else self.talk[node]

    def offered(self, world, *texts):
        line = self.say(world, *texts)
        return world.replies(self.talk, self.talk.index(line))

    def test_every_menu_offers_a_choice_and_a_way_out(self):
        for start in STARTS:
            for world, line, replies in self.visits(start):
                if "answers" not in line:
                    continue
                with self.subTest(start=start, line=line["text"], flags=world.flags):
                    self.assertTrue(2 <= len(replies) <= 7, replies)
                    self.assertEqual(len(replies), len(set(replies)))
                    self.assertEqual(replies[-1], "Goodbye.")

    def test_every_line_and_reply_can_come_up(self):
        shown = {(line["text"], reply) for start in STARTS for _, line, replies in self.visits(start) for reply in replies or [None]}
        written = {(line["text"], a["text"].strip() if a else None) for line in self.talk[1:] for a in line.get("answers", [None])}
        self.assertEqual(written - shown, {("I... It was... Enough of this!", None)})

    def test_the_party_says_only_what_is_so(self):
        for start in STARTS:
            for world, line, replies in self.visits(start):
                with self.subTest(start=start, line=line["text"], flags=world.flags):
                    said, so = set(replies), world.flags
                    if SAW not in so or {KEPT, DEAD} & so:  # (never seen, paid for or past helping: nothing more to say of the cages)
                        self.assertFalse(said & {*ABOUT_CAGES, "We'll keep quiet.", "Free the children, or we will."} - ({ASKED} if KEPT in so and DEAD not in so else set()))
                    self.assertFalse("We've seen your pens." in said and OFFERED in so)  # (he heard it the last time)
                    if OFFERED in so:  # (both know what the raiders want, so nobody asks)
                        self.assertFalse(said & {"Why do they raid you?", "What did the raiders want?", "What did they want here?"})
                        self.assertFalse(line["text"].startswith(("Pride!", "My salt")))
                    self.assertFalse("One raider talked about hatchlings." in said and CAUGHT in so)
                    self.assertFalse("A lost skimmer costs you more than that." in said and GREEDY in so)
                    self.assertFalse("One raider talked about hatchlings." in said and (HEARD not in so or SAW in so))
                    self.assertFalse("We'll stop them." in said and HIRED in so)
                    if PAID in so:
                        self.assertFalse(said & {"Why do they raid you?", "How much will you pay?", "That's not enough."})
                    else:
                        self.assertFalse(said & {"What did the raiders want?", "Do you have any more work?"})
                    self.assertFalse("That's not enough." in said and BETTER in so)

    def test_a_question_leaves_the_others_open(self):
        """Why they raid and the pay come back after every answer about the work."""
        # (the pay is agreed once he has a deal)
        asked = {"Ssurrans raid": "What kind of work?", "Pride!": "Why do they raid you?", "Five hundred ceramic": "How much will you pay?"}
        for world, line, replies in self.visits([]):
            for start, question in asked.items():
                if line["text"].startswith(start):
                    left = {"Why do they raid you?", "How much will you pay?"} - {question}
                    self.assertLessEqual(left, set(replies), line["text"])

    def test_the_pay_is_what_was_agreed_and_comes_once(self):
        plain = ("What kind of work?", "How much will you pay?")
        bargain = (*plain, "That's not enough.", "A lost skimmer costs you more than that.", "Six hundred and fifty it is.")
        for road, price in (((*plain, "We'll stop them."), 500), (bargain, 650),
                            ((*plain, "That's not enough.", "We fought in Draj's arena, and lived.", "Is that a threat?", "Five hundred will do."), 500)):
            with self.subTest(road=road):
                world = Hall()
                self.assertIn("Be there when they do", self.say(world, *road)["text"])
                self.assertIn(HIRED, world.flags)
                self.assertEqual((world.ceramic, "wait for them" in self.say(world)["text"]), (0, True))
                world.flags |= {FOUGHT, HEARD}
                self.assertIn("So the raiders are dead.", self.say(world)["text"])
                self.assertIn("dead and paid for", self.say(world)["text"])
                self.assertEqual(world.ceramic, price)

    def test_asking_for_too_much_loses_the_better_price(self):
        for hired in (False, True):  # (the bargain is open until the raid is fought)
            world = Hall([MET, HIRED] if hired else [MET])
            road = ("How much will you pay?",) if hired else ("Tell us about the work.", "How much will you pay?")
            bargain = (*road, "That's not enough.", "A lost skimmer costs you more than that.")
            self.assertIn("Five hundred will do.", self.offered(Hall(world.flags), *bargain, "Make it eight hundred."))
            self.say(world, *bargain, "Make it eight hundred.")
            self.assertEqual((BETTER in world.flags, HIRED in world.flags), (False, hired))
            self.assertIn("Five hundred", self.say(world, *road)["text"])
            # Greed is expensive: the skimmers don't work twice.
            self.assertIn("until you asked for eight", self.say(Hall(world.flags), *road, "That's not enough.")["text"])
            self.assertNotIn("A lost skimmer costs you more than that.", self.offered(world, *road, "That's not enough."))
            world = Hall([MET, HIRED] if hired else [MET])
            # Left at his offer, it stands on the next visit.
            self.assertIsNone(self.say(world, *bargain, "Goodbye."))
            self.assertIn("Six hundred and fifty.", self.say(world, *road)["text"])
            self.assertNotIn("That's not enough.", self.offered(world, *road))
            self.assertEqual(HIRED in world.flags, hired)

    def test_no_is_not_the_last_word(self):
        for no in ("Fight your own battles.", "Goodbye."):
            world = Hall([MET])
            self.say(world, "Tell us about the work.", no)
            self.assertNotIn(HIRED, world.flags)
            self.assertIn("We'll stop them.", self.offered(world, "Tell us about the work."))
        world = Hall([MET, SAW])  # (his thousand, turned down and taken on another day)
        self.say(world, "We've seen your pens.", "You keep children in cages!", "They'll die there!", "Free the children, or we will.",
                 "Keep your thousand.")
        self.assertEqual((REFUSED in world.flags, KEPT in world.flags, world.ceramic), (True, False, 0))
        self.assertIn("Goodbye.", self.offered(world, "Tell us about the work."))  # (the work stays open)
        self.say(world, "About the young in your cellar....", "We'll keep quiet.")
        self.assertEqual((KEPT in world.flags, world.ceramic), (True, 1000))
        self.assertEqual(ABOUT_CAGES & set(self.offered(world)), {ASKED})
        self.assertIn("What young?", self.say(world, ASKED)["text"])  # (paid once)
        self.assertNotIn("We'll keep quiet.", self.offered(world, ASKED))

    def test_only_a_no_to_his_face_refuses_the_money(self):
        refusing = [a for line in self.talk for a in line.get("answers", []) if {"set": REFUSED} in a.get("actions", [])]
        self.assertEqual({a["text"].strip() for a in refusing}, {"Keep your thousand."})
        world = Hall([MET, SAW])
        self.say(world, "We've seen your pens.", "Goodbye.")
        self.assertNotIn(REFUSED, world.flags)
        self.assertIn("About the young in your cellar....", self.offered(world))
        # Nobody else sets it; the matriarch may read it.
        self.assertEqual(str(self.house["actors"]).count("{'set': 'Refused his money'}"), len(refusing))

    def test_the_price_of_silence_needs_no_question(self):
        """A party that hasn't told him what it saw may still ask what the raiders want, and hears a lie."""
        self.assertIn("Pride!", self.say(Hall([MET, HIRED, SAW]), "Why do they raid you?")["text"])
        self.assertIn("My salt", self.say(Hall([MET, HIRED, FOUGHT, PAID, SAW]), "What did the raiders want?")["text"])

    def test_a_slip_is_caught_once(self):
        world = Hall([MET, HIRED, FOUGHT, PAID, HEARD])
        hatchlings = "One raider talked about hatchlings."
        self.assertIn("misheard", self.say(world, hatchlings, "We never said anything about a floor.")["text"])
        self.assertNotIn(hatchlings, self.offered(world))

    def test_the_dead_of_his_house_leave_him_cold(self):
        for facts, words in (([WIFE], "My wife is dead"), ([GIRL], "weeping"), ([SON], "The boy is dead"), ([SAW, DEAD], "ruined goods"), ([WIFE, GIRL, SAW, DEAD], "My wife is dead"),
                             ([SAW, OFFERED, DEAD], "Forget the thousand."), ([SAW, OFFERED, KEPT, DEAD], "what I get for my thousand")):
            for work in ([], [MET], [MET, HIRED], [MET, HIRED, FOUGHT, PAID]):
                self.assertIn(words, self.say(Hall([*work, *facts]))["text"])
            self.assertIn("So the raiders are dead.", self.say(Hall([MET, HIRED, FOUGHT, *facts]))["text"])  # (the pay comes first)

    def test_his_wife_dared_the_party_to_tell_him(self):
        words = "Your son is the Druid's, not yours."
        world = Hall([MET, DARED])
        self.assertIn("never mentioned it", self.say(world, words)["text"])
        self.assertNotIn(words, self.offered(world))
        self.assertNotIn(words, self.offered(Hall([MET])))
        self.assertNotIn(words, self.offered(Hall([MET, DARED, SON])))
        # The dare can be taken up in his bad moods, too.
        for facts, answer in (([GIRL], "never mentioned it"), ([SAW, DEAD], "never mentioned it"), ([SAW, FREED], "Then the Druid can feed him."), ([SAW, OFFERED, KEPT, FREED], "Then the Druid can feed him.")):
            world = Hall([MET, DARED, *facts])
            self.assertIn(answer, self.say(world, words)["text"])
            self.assertNotIn(DARED, world.flags)
        # A dead druid feeds nobody (issue 1527).
        for facts in ([SAW, FREED], [SAW, OFFERED, KEPT, FREED]):
            self.assertNotIn(words, self.offered(Hall([MET, DARED, *facts, "Druid dead"])))

    def test_with_the_cages_open_he_pays_nothing(self):
        for kept in ((), (KEPT,)):
            for paid in ((), (PAID,)):
                world = Hall([MET, HIRED, BETTER, FOUGHT, SAW, FREED, *kept, *paid])
                self.assertIn("thousand" if kept else "Thieves!", self.say(world)["text"])
                owed = "You still owe us for the raiders."
                self.assertEqual(owed in self.offered(world), not paid)
                if not paid:
                    self.say(world, owed)
                self.assertEqual((world.ceramic, PAID in world.flags), (0, bool(paid)))

    def test_he_lives_until_the_unmasking_and_starts_no_fight(self):
        self.assertNotIn("'fight'", str(self.talk))
        reveals = [i for i, line in enumerate(self.talk) if any("reveal" in a for a in line.get("actions", []))]
        self.assertEqual(len(reveals), 1)
        self.assertEqual([i for i, line in enumerate(self.talk) for a in line.get("answers", []) if a.get("next") == reveals[0] + 1], [0])
        self.assertEqual((self.talk[0]["if"], self.talk[0]["unless"]), ("Hall called", ["Patriarch unmasked", "Matriarch dead"]))


if __name__ == "__main__":
    unittest.main()
