"""The Druid of the isles lets himself be questioned: his talk is a list, true in every state the story can bring.

One walk goes over every road through his talk, any number of visits, with what the party does on the other isles
between two visits: the flower, the giants, the cure given away or lost, the boy, his sister or his mother killed.
"""
import json
import unittest

from dsloader import areastory
from tests.test_isles_quest_order import World, layout, person

HEART = "Is he alive?"
ALIVE, SCALES = "He's alive, but he's very sick.", "Yes, but scales are growing on his arm."
DEAD, WORD = {"He's dead. Scales grew on his arm.", "He's dead. They couldn't cure him."}, "Your son is dead."
LADY = "Do you know the lady of House Tsalaxa?"
HEARD = {"Heard he is sick", "Plea heard", "Asked for the Druid", "Matriarch dead", "Heir dead"}  # any of them: the party knows of the boy
NOTHING = {"We don't know. We've never asked.", "We haven't asked her yet."}
ACCEPT, HOME, THANKS = "We'll wait to be asked.", "He came here to stay.", "Thank you. We'll take it."
PARTS = {"plain-helm", "earth", "water", "air", "fire"}


def between_visits(flags, items):
    """What can happen before the next visit: (facts, things) for each."""
    def goes(holds, facts=(), found=(), lost=()):
        if holds:
            yield flags | set(facts), (items | set(found)) - set(lost)
    yield from goes(not flags & {"Heir dead", "Heir cured"}, {"Heir dead"})
    yield from goes("Matriarch dead" not in flags, {"Matriarch dead"})
    yield from goes(not flags & {"Matriarch dead", "Heir dead", "Plea heard"}, {"Plea heard"})
    looking = "Flower wanted" in flags and "Flower cut" not in flags
    yield from goes(looking and not flags & {"Warned", "Giants fought"}, {"Warned"})
    yield from goes(looking and "Giants fought" not in flags, {"Giants fought"})
    yield from goes(looking and not flags & {"Welcomed", "Giants fought"}, {"Welcomed"})
    yield from goes(looking, {"Flower cut"}, {"bloom"})
    yield from goes("Heir home" in flags and not flags & {"Helm asked"}, (), {"plain-helm"})  # (the thief's bones can be found first)
    yield from goes("cure" in items, (), (), {"cure"})
    for drink in ("Toma cured", "Third measure", "Heir cured"):
        lives = drink != "Heir cured" or not flags & {"Heir dead", "Matriarch dead"}
        last = {"Heir cured", "Toma cured", "Third measure"} <= flags | {drink}
        yield from goes("cure" in items and drink not in flags and lives, {drink}, (), {"cure"} if last else ())
    yield from goes("Helm asked" in flags and not flags & {"Helm made"} and not items & PARTS, (), PARTS)


class Druid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        isle = layout("druids-isle.json")
        cls.person = person(isle, "Druid")
        cls.flags, cls.shared, cls.talk = isle["flags"], isle["shared"], cls.person["talk"]
        cls.states = list(cls.walk())

    @classmethod
    def walk(cls):
        """Every (what is so, the line, its replies) the party can see."""
        pending = [(frozenset(known), frozenset(), None, full) for full in (False, True)
                   for known in ((), ("Plea heard",), ("Golem stirred",), ("Golem stirred", "Golem passed"), ("Golem stirred", "Daughter dead"))]
        seen = set()
        while pending:
            state = flags, items, line, full = pending.pop()
            if state in seen:
                continue
            seen.add(state)
            world = World(flags, items, gone={"Golem"} if "Golem stirred" in flags and "Golem passed" not in flags else (), full_pack=full)
            if line is None:
                line = world.greeting(cls.talk)
                world.run(cls.talk[line].get("actions"))
                pending.append((frozenset(world.flags), frozenset(world.items), line, full))
                pending.append((flags, items, None, not full))
                pending.extend((frozenset(f), frozenset(i), None, full) for f, i in between_visits(set(flags), set(items)))
                continue
            replies = world.replies(cls.talk, line)
            yield world, cls.talk[line], replies
            for reply in replies:
                after = World(flags, items, gone=world.gone, full_pack=full)
                to = after.answer(cls.talk, line, reply)
                pending.append((frozenset(after.flags), frozenset(after.items), to, full))

    def each(self, wrong):
        """The first state in which WRONG(what is so, the line, its replies) holds is a fault."""
        for world, line, replies in self.states:
            if wrong(world, line, replies):
                self.fail(f"{line['text']!r} {replies} {sorted(world.flags)} {sorted(world.items)}")

    def ask(self, world, *replies):
        """Come to him, give these replies one after the other; returns the line he ends on (None: the talk is over)."""
        line = world.greeting(self.talk)
        world.run(self.talk[line].get("actions"))
        for reply in replies:
            line = world.answer(self.talk, line, reply)
        return line

    def said(self, world):
        return self.talk[world.greeting(self.talk)]["text"]

    def test_every_menu_offers_a_choice_and_a_way_out(self):
        self.each(lambda w, line, replies: "Boy dead" not in w.flags and not 2 <= len(replies) <= 7)
        self.each(lambda w, line, replies: len(set(replies)) != len(replies) or "Goodbye." not in replies[-1])
        # The builder adds a "Goodbye." of its own to a line whose replies all have conditions (seen in the game, 2026-12-24).
        self.assertEqual([line["text"] for line in self.talk if all({"if", "unless"} & set(a) for a in line["answers"])], [])
        self.assertLessEqual(max(areastory.most_shown(line["answers"]) for line in self.talk), 8)

    def test_every_line_and_reply_can_come_up(self):
        shown = {(line["text"], reply) for _, line, replies in self.states for reply in replies}
        written = {(line["text"], a["text"].strip()) for line in self.talk for a in line["answers"]}
        killed = {pair for pair in written if pair[0].startswith("You cut down my son")}
        self.assertEqual(written - killed, shown)

    def test_a_question_leaves_the_others_open(self):
        lists = ({"Can you cure your son?", "Can you cure him?", "Where does it grow?"}, {"What's a shapechanger?"}, {"What does the bite do?"})
        answers = {"halfling healers": 0, "They take a man's face": 1, "It gets into the blood": 2}
        for start in ("It gets into the blood", "They take a man's face", "The halfling healers", "He's alive! But", "Alive....", "I got as far"):
            line = next(a for a in self.talk if a["text"].startswith(start))
            shown = {a["text"].strip() for a in line["answers"] if World({"Told about the boy"}).shows(a)}
            for n, question in enumerate(lists):
                if answers.get(next((k for k in answers if k in line["text"]), None)) != n:
                    self.assertTrue(question & shown, (start, shown))

    def test_the_party_says_only_what_is_so(self):
        self.each(lambda w, line, replies: "Heir dead" in w.flags and {ALIVE, SCALES, "We'll bring him to you.", "We'll bring your son to you."} & set(replies))
        self.each(lambda w, line, replies: "Heir dead" not in w.flags and (DEAD | {WORD}) & set(replies))
        self.each(lambda w, line, replies: "Matriarch dead" in w.flags and {
            "His mother won't want to wait a year.", "We'll bring him to you.", "We'll bring your son to you."} & set(replies))
        # Who came for the ring alone has heard nothing about the boy (issue 1525).
        self.each(lambda w, line, replies: bool({ALIVE, SCALES, "What's the news worth to you?"} & set(replies)) and not w.flags & HEARD)
        self.each(lambda w, line, replies: bool(NOTHING & set(replies)) and w.flags & HEARD)
        # Only the lady or her daughter spoke of the scales; the guard who comes when she is dead doesn't.
        self.each(lambda w, line, replies: "Daughter dead" in w.flags and {SCALES, "He's dead. Scales grew on his arm."} & set(replies))
        # Nobody asks about a thing before he has named it.
        self.each(lambda w, line, replies: "Told about the boy" not in w.flags and any("shapechanger" in r or "the bite" in r or "cure" in r
                                                                                       and "He's alive, but he needs" not in r and "They c" not in r for r in replies))
        self.each(lambda w, line, replies: "Flower wanted" not in w.flags and any("giants" in r.lower() for r in replies)
                  and not any(word in line["text"] for word in ("the giants' isle", "maze dies", "erdlus", "My thanks", "my sandals", "I can't send", "shout at her")))
        self.each(lambda w, line, replies: ("Warned" in w.flags and "We waited to be asked in." in replies)
                  or ("Warned" not in w.flags and "They threw a rock at us first." in replies))
        self.each(lambda w, line, replies: "Giants fought" in w.flags and any("silt spawn" in r or "the spawn" in r for r in replies))
        self.each(lambda w, line, replies: "bloom" not in w.items and "Can you brew the cure now?" in replies)
        self.each(lambda w, line, replies: "bloom" in w.items and "Will they still give us the flower?" in replies)
        self.each(lambda w, line, replies: "Matriarch dead" not in w.flags and "His mother is dead." in replies)
        self.each(lambda w, line, replies: "plain-helm" not in w.items and "We found the thief. He's dead." in replies)
        self.each(lambda w, line, replies: "Welcomed" in w.flags and {"How do we get to the giants?", "What if the giants don't call us?"} & set(replies))
        self.each(lambda w, line, replies: {"Toma cured", "Third measure"} <= w.flags and any("should have" in r for r in replies))

    def test_only_a_party_she_sent_says_so(self):
        """Nobody claims an errand he was never given; who was sent names her at once."""
        self.each(lambda w, line, replies: not w.flags & {"Plea heard", "Asked for the Druid"}
                  and {"The matriarch sent us.", "Are you sure he's yours?"} & set(replies))
        for sent in ("Plea heard", "Asked for the Druid"):
            replies = World({sent}).replies(self.talk, World({sent}).greeting(self.talk))
            self.assertIn("The matriarch sent us.", replies)
            self.assertNotIn(LADY, replies)

    def test_who_knows_nothing_of_the_boy_is_sent_back_to_ask(self):
        """The patriarch's ring opens the way here too, before the lady has said a word about her son (issue 1525)."""
        for first in ((), ("Goodbye.",), ("She had no right to take him.",)):
            world = World()
            if first == ("Goodbye.",):
                self.assertIsNone(self.ask(world, LADY, *first))
                line = self.ask(world, "We don't know. We've never asked.")
            else:
                line = self.ask(world, LADY, *first, "We don't know. We've never asked.")
            self.assertIn("go and ask her how he is", self.talk[line]["text"])
            self.assertIn("Did you ask my son's mother?", self.said(world))
            self.assertIn("go and ask her how he is", self.talk[self.ask(world, "We haven't asked her yet.")]["text"])
            # (his mother says it before she asks for the Druid: the party may leave her in between)
            world.flags.add("Heard he is sick")
            self.assertIn("a shapechanger bit him", self.talk[self.ask(world, SCALES)]["text"])
            self.assertIn("I keep thinking about my boy", self.said(world))

    def test_whoever_tells_of_the_sickness_gives_the_party_the_news(self):
        for name, start in (("tsalaxa-outpost.json", "My son is sick. Gray scales"), ("merchants-isle.json", "It's my brother. There are gray scales"),
                            ("merchants-isle.json", "She wants you to find the Druid of the isles. Her boy's sick")):
            told, = [line for actor in layout(name)["actors"] for line in actor.get("talk", ()) if line.get("text", "").startswith(start)]
            self.assertIn({"set": "Heard he is sick"}, told["actions"])

    def test_a_dead_mother_pays_nobody(self):
        """He sends the party to her for its pay until he is told; the road to the giants stays open (issue 1526)."""
        road = "Can you cure your son?", "Where does it grow?"
        world = World({"Met the Druid", "Told about the boy"})
        self.assertNotIn("His mother is dead.", world.replies(self.talk, self.ask(world, *road, "What do we get for it?")))
        world.flags.add("Matriarch dead")
        line = self.ask(world, *road, "What do we get for it?", "His mother is dead.")
        self.assertIn("shout at her", self.talk[line]["text"])
        self.assertEqual(world.replies(self.talk, line),
                         ["Then we'll go to the giants.", "Why haven't you gone to the giants?", "What's a shapechanger?", "Goodbye."])
        self.assertNotIn("What do we get for it?", world.replies(self.talk, self.ask(world, *road)))
        self.ask(world, *road, "Then we'll go to the giants.", ACCEPT)
        self.assertIn("Flower wanted", world.flags)
        self.each(lambda w, line, replies: "Told she is dead" in w.flags and "ask the boy's mother" in line["text"])

    def test_he_mourns_once_he_is_told_and_not_before(self):
        his = ("My son needs", "My son comes first", "But my son has to stay")
        self.each(lambda w, line, replies: "Told the boy died" in w.flags and any(words in line["text"] for words in his))
        self.each(lambda w, line, replies: "Told the boy died" not in w.flags and ("Dead...." in line["text"] or "bed is still made" in line["text"]))
        # Told at the first question, or in any later greeting until the cure is given.
        for known, items, word in ((("Heir dead", "Asked about the boy", "Met the Druid"), (), "He's dead. Scales grew on his arm."),
                                   (("Heir dead", "Told about the boy", "Met the Druid"), (), WORD),
                                   (("Heir dead", "Told about the boy", "Flower wanted"), ("bloom",), WORD),
                                   (("Heir dead", "Told about the boy", "Flower wanted", "Cure brewed"), ("cure",), WORD)):
            world = World(known, items)
            self.assertIn("Dead....", self.talk[self.ask(world, word)]["text"])
            self.assertIn("Told the boy died", world.flags)
        # The others who were bitten can still be helped: the flower and the cure come as before.
        world = World({"Heir dead", "Told the boy died", "Told about the boy", "Met the Druid"})
        self.ask(world, "Can you cure somebody else?", "Where does it grow?", "Then we'll go to the giants.", ACCEPT)
        self.assertIn("Flower wanted", world.flags)
        world.items.add("bloom")
        line = self.ask(world, "Can you brew the cure now?", "We'll wait.")
        self.assertIn("Do not wait as long as I did", self.talk[line]["text"])
        self.assertEqual(world.items, {"cure"})

    def test_the_word_is_out_on_every_road_to_the_flower(self):
        """The chief and the gardener are asked about shapechangers, so nobody gets there without the word."""
        for line in self.talk:
            if "Told about the boy" in json.dumps(line.get("actions", [])):
                self.assertIn("shapechanger", line["text"].lower())
        self.each(lambda w, line, replies: "Flower wanted" in w.flags and "Told about the boy" not in w.flags)

    def test_every_no_has_a_way_back(self):
        # He asked whether his son lives, and the party left.
        world = World({"Plea heard"})
        self.assertIsNone(self.ask(world, "The matriarch sent us.", "Goodbye."))
        self.assertIn(HEART, self.said(world))
        self.ask(world, ALIVE, "Goodbye.")
        for no in (("Find someone else to do it.", "Goodbye."), ("Then we'll go to the giants.", "We've changed our minds. Goodbye."),
                   ("What do we get for it?", "Goodbye.")):
            self.assertIsNone(self.ask(world, "Can you cure your son?", "Where does it grow?", *no))
            self.assertNotIn("Flower wanted", world.flags)
        self.ask(world, "Can you cure your son?", "Where does it grow?", "Find someone else to do it.", "All right, we'll go.", ACCEPT)
        self.assertLessEqual({"Flower wanted", "Gate open"}, world.flags)
        # The armor turned down or left lying is offered again, by every greeting after it.
        for known in ((), ("Helm asked",), ("Helm asked", "Helm made"), ("Helm asked", "Helm made", "Helm enchanted")):
            world = World({"Heir home", *known})
            self.ask(world, "We'll take the armor now.")
            self.assertEqual((world.items, "Chest given" in world.flags), ({"chest"}, True))

    def test_facts_and_rewards_come_once_and_where_they_did(self):
        givers = {}
        for line in self.talk:
            for node in (line, *line["answers"]):
                for fact in ("Flower wanted", "Gate open", "Cure brewed", "Heir home", "Helm asked", "Helm enchanted", "Chest given"):
                    if f'{{"set": "{fact}"}}' in json.dumps(node.get("actions", [])):
                        givers.setdefault(fact, set()).add(node["text"].strip())
        self.assertEqual(givers, {
            "Flower wanted": {ACCEPT}, "Gate open": {ACCEPT}, "Cure brewed": {"We'll wait."}, "Heir home": {HOME},
            "Helm asked": {l["text"] for l in self.talk if l["text"].startswith(("Bring me the helm.", "I see you've got the helm."))},
            "Helm enchanted": {"We'll wait.", "It's on the stone, where you left it."},
            "Chest given": {THANKS, next(l["text"] for l in self.talk if l["text"].startswith("Here's the armor."))}})
        self.each(lambda w, line, replies: "Heir home" in w.flags and HOME in replies)
        self.each(lambda w, line, replies: "Flower wanted" in w.flags and ACCEPT in replies)
        self.each(lambda w, line, replies: "Chest given" in w.flags and {"We'll take the armor now.", THANKS} & set(replies))
        self.each(lambda w, line, replies: not PARTS <= w.items and "Here's the helm, and all four jars." in replies)
        self.assertIn("Here's the helm, and all four jars.", {a["text"].strip() for line in self.talk for a in line["answers"]})
        xp = [a["xp"] for line in self.talk for node in (line, *line["answers"]) for a in node.get("actions", []) if "xp" in a]
        self.assertEqual(set(xp), {4000})

    def test_he_keeps_his_word_about_the_news(self):
        """Asked what news of his son is worth, he says everything he's got: the armor is the best of it."""
        for asked, words in ((("What's the news worth to you?",), "Then I'll keep my word"), ((), "bringing him home")):
            world = World({"Plea heard"})
            self.ask(world, "The matriarch sent us.", *asked, ALIVE)
            world.flags |= {"Flower wanted", "Cure brewed", "Heir cured"}
            line = self.ask(world, "He's had the cure.", HOME)
            self.assertIn(words, self.talk[line]["text"])
            self.assertIn("polish", self.talk[world.answer(self.talk, line, THANKS)]["text"])
            self.assertEqual(world.items, {"chest"})

    def test_the_armor_is_all_he_has_left_to_promise(self):
        world = World({"Met the Druid", "Told about the boy", "News for sale"})
        road = "Can you cure your son?", "Where does it grow?", "What do we get for it?"
        self.assertIn("my sandals", self.talk[self.ask(world, *road)]["text"])
        self.assertIn("My thanks", self.talk[self.ask(World({"Met the Druid", "Told about the boy"}), *road)]["text"])

    def test_nobody_asks_how_the_boy_is_the_minute_he_arrives(self):
        self.each(lambda w, line, replies: "How is your son?" in replies and any(
            line["text"].startswith(words) for words in ("Then I'd better", "Then I'll keep", "He's not going", "You'll have to polish", "I made my son a helm")))

    def test_a_promise_is_never_dropped_unsaid(self):
        """Once the party has said it will go, only words that take it back end the talk without the errand."""
        for line in self.talk:
            if any(a["text"].strip() == ACCEPT for a in line["answers"]):
                self.assertEqual(line["answers"][-1]["text"].strip(), "We've changed our minds. Goodbye.")

    def test_only_a_fallen_golem_is_spoken_of_as_lost(self):
        """A cloud can keep its fight from starting (issue 1565): then it still stands in its hedge."""
        for gone, spoken in (((), False), (("Golem",), True)):
            world = World({"Golem stirred", "Met the Druid"}, gone=gone)
            replies = world.replies(self.talk, world.greeting(self.talk))
            self.assertEqual(any("golem" in reply for reply in replies), spoken)

    def test_the_death_line_stays_first(self):
        self.assertEqual(self.talk[0], {"text": "You cut down my son in my own grove! Leave now, or the thorns will have you!",
                                        "if": "Boy dead", "answers": [{"text": "Goodbye."}]})
        self.assertEqual({name: self.flags[name] for name in ("Asked about the boy", "Told about the boy", "Told the boy died", "News for sale")},
                         {name: {"number": 194, "bit": bit} for bit, name in enumerate(
                             ("Asked about the boy", "Told about the boy", "Told the boy died", "News for sale"))})
        self.assertEqual({name: self.flags[name]["bit"] for name in ("Sent to ask", "Heard he is sick")},
                         {"Sent to ask": 5, "Heard he is sick": 6})


if __name__ == "__main__":
    unittest.main()
