"""The Old Pilot's talk on the four isles: sailing first and as it ever was, his questions behind it."""
import os
import unittest
from unittest.mock import patch

from tests.test_isles_quest_order import World, conditions, layout, person
from dsloader import areaart, areas, areastory

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
MAPS = ("merchants-isle.json", "druids-isle.json", "giants-isle.json", "curse-ruins.json")
RIDE = {"move": [49, 66, 49]}
DRUID, GIANTS, RUINS, BACK = "The Druid's isle.", "The giants' isle.", "The black ruins.", "Back to the merchants' isle."
KEYS = ["Signet given", "Relic given"]
# Each map's rides, with what they set or clear on the way.
RIDES = {"merchants-isle.json": ({DRUID, GIANTS, RUINS}, []), "druids-isle.json": ({GIANTS, RUINS, BACK}, [{"clear": "Gate shown"}, {"when": {"if": "Heir cured", "actions": [{"set": "Boy ashore"}]}}]),
         "giants-isle.json": ({DRUID, RUINS, BACK}, []), "curse-ruins.json": ({DRUID, GIANTS, BACK}, [{"clear": "Door shown"}])}
SETS = {DRUID: "Skimmer to the Druid", GIANTS: "Skimmer to the giants", RUINS: "Skimmer to the ruins"}
NEEDS = {GIANTS: ["Flower wanted"], RUINS: KEYS}
INSULTED, SILENT, FORGAVE, HEARD, SORRY = "Pilot insulted", "Pilot won't talk", "Pilot forgave", "Pilot heard", "We're sorry we called you a thief."

ASKED = {"Saw the pens", "Plea heard", "Reached the grove", "Met the Druid", "Flower wanted"}
FACED = {"Patriarch unmasked", *KEYS}
# What can be so when the party comes to him, on the maps where it can be.
STORY = {"a stranger": (set(), MAPS[:1]), "the lady asked for help": ({"Saw the pens", "Plea heard"}, MAPS[:2]),
         "the ring, and no plea": ({"Signet given", "Patriarch unmasked"}, MAPS[:2]), "the flower is wanted": (ASKED, MAPS[:3]),
         "asked in": (ASKED | {"Welcomed"}, MAPS[:3]), "fought the giants": (ASKED | {"Giants fought"}, MAPS[:3]),
         "both keys": (ASKED | FACED, MAPS), "the false face, no flower": ({"Plea heard", "Patriarch unmasked"}, MAPS[:2]),
         "the boy is cured": (ASKED | {"Heir cured"}, MAPS[:3]), "the boy is left ashore": (ASKED | {"Heir cured", "Boy ashore", "Boy seen"}, MAPS[:3]),
         "the Druid is dead, and his son ashore": (ASKED | {"Druid dead", "Heir cured", "Boy ashore", "Boy seen"}, MAPS[:3]),
         "the lady has heard": (ASKED | FACED | {"Heir cured", "Heir home", "Ruler fallen", "Told of the ruler", "Pact"}, MAPS), "the boy is home": (ASKED | FACED | {"Heir cured", "Heir home"}, MAPS),
         "the ruler is dead": (ASKED | FACED | {"Heir cured", "Heir home", "Ruler fallen", "Pact"}, MAPS),
         "he has heard": (ASKED | FACED | {"Heir cured", "Heir home", "Ruler fallen", HEARD}, MAPS),
         "the Druid is dead": (ASKED | {"Druid dead"}, MAPS[:3])}
KILLED = ("Matriarch dead", "Heir dead", "Boy dead", "Daughter dead")
# What the party must have been told, or seen, before it says so.
KNOWS = {"What happened to her husband, a year ago?": "Signet given", "That baby was the Druid's son.": "Flower wanted", "You helped her steal the boy!": "Flower wanted", "Did you know about the cages?": "Saw the pens",
         "Did you know about her husband?": "Patriarch unmasked", "It's dead.": "Ruler fallen", "He's doing well.": "Heir home", SORRY: INSULTED}
STALE = {"What's on the Druid's isle?": "Met the Druid", "What's her husband like?": "Patriarch unmasked", "How do we get to the Druid?": "Reached the grove",
         "How do we get past the giants?": "Welcomed", "Are you coming with us?": "Ruler fallen", "You helped her steal the boy!": "Heir home"}


class Story(World):
    def run(self, actions):
        for action in actions or ():
            if "clear" in action:
                self.flags.discard(action["clear"])
            else:
                super().run([action])


class Pilot(unittest.TestCase):
    def setUp(self):
        self.talks = {name: person(layout(name), "Old Pilot")["talk"] for name in MAPS}

    def screens(self, name, flags):
        """Every screen one visit can bring up with FLAGS so: (what is so by then, the line, its replies)."""
        talk, seen = self.talks[name], set()
        world = Story(flags)
        node = world.greeting(talk)
        world.run(talk[node].get("actions"))
        pending = [(frozenset(world.flags), node)]
        while pending:
            flags, node = state = pending.pop()
            if state in seen:
                continue
            seen.add(state)
            replies = Story(flags).replies(talk, node)
            yield Story(flags), talk[node], replies
            for reply in replies:
                after = Story(flags)
                line = after.answer(talk, node, reply)
                if line is not None:
                    pending.append((frozenset(after.flags), line))

    def visits(self):
        for story, (flags, maps) in STORY.items():
            for name in maps:
                for extra in ((), (INSULTED,), (SILENT,)) if "Flower wanted" in flags else ((),):
                    for screen in self.screens(name, flags | set(extra)):
                        yield (f"{name}, {story} {extra}", *screen)

    def test_he_sails_where_he_always_did(self):
        """The skimmer's ride hangs on these replies: each keeps its test and its actions, and they come together."""
        for name, talk in self.talks.items():
            rides, leave = RIDES[name]
            for line in talk:
                found = {a["text"].strip(): a for a in line.get("answers", []) if RIDE in a.get("actions", [])}
                with self.subTest(map=name, line=line["text"]):
                    self.assertIn(set(found), (set(), rides))
                    for text, answer in found.items():
                        self.assertEqual(answer["actions"], [*leave, *([{"set": SETS[text]}] if text in SETS else []), RIDE])
                        self.assertEqual((conditions(answer.get("if")), conditions(answer.get("unless"))), (NEEDS.get(text, []), []))

    def test_he_is_never_more_than_a_reply_from_sailing(self):
        for where, world, line, replies in self.visits():
            if "Plea heard" not in world.flags or "answers" not in line:
                continue
            with self.subTest(where, line=line["text"]):
                self.assertTrue({DRUID, BACK} & set(replies) or "We're ready to sail." in replies, replies)

    def test_every_menu_offers_a_choice_and_a_way_out(self):
        for where, world, line, replies in self.visits():
            if "answers" in line:
                with self.subTest(where, line=line["text"]):
                    self.assertTrue(2 <= len(replies) <= 6, replies)
                    self.assertEqual(len(replies), len(set(replies)))
                    self.assertIn(replies[-1], ("Goodbye.", "We'll find him. Goodbye.", "We'll see to it. Goodbye."))

    def test_the_party_says_only_what_is_so(self):
        for where, world, line, replies in self.visits():
            with self.subTest(where, line=line["text"]):
                for reply in replies:
                    self.assertTrue(KNOWS.get(reply, "Plea heard") in world.flags or reply not in KNOWS, reply)
                    self.assertNotIn(STALE.get(reply), world.flags, reply)

    def test_a_hard_word_can_be_taken_back(self):
        """Called a thief on the Druid's isle, he answers nothing on any isle till the party is sorry, and still sails."""
        flags = set(ASKED)
        said = [world for world, line, _ in self.screens("druids-isle.json", flags) if INSULTED in world.flags]
        self.assertTrue(said)
        for name in MAPS:
            with self.subTest(name):
                world, talk = Story(flags | FACED | {INSULTED}), self.talks[name]
                node = world.greeting(talk)
                self.assertIn("baby thief", talk[node]["text"])
                self.assertFalse([r for r in world.replies(talk, node) if r.endswith("?") or r.startswith("Tell")])
                node = world.answer(talk, node, SORRY)
                self.assertNotIn(INSULTED, world.flags)
                self.assertTrue([r for r in world.replies(talk, node) if r.endswith("?") or r.startswith("Tell")])
                self.assertNotIn("thief", talk[world.greeting(talk)]["text"])
        # And once is enough: he has said he is sorry, too.
        self.assertFalse([r for _, _, replies in self.screens("druids-isle.json", flags | {FORGAVE}) for r in replies if "steal the boy" in r])

    def test_he_has_nothing_to_say_to_those_who_kill_the_family(self):
        for dead in KILLED:
            flags = ASKED | FACED | {dead} | ({"Heir cured", "Heir home"} if dead == "Boy dead" else set())
            for name in MAPS:
                with self.subTest(dead=dead, map=name):
                    met = list(self.screens("merchants-isle.json", flags))[0][0].flags  # (he is met there before he sails)
                    self.assertIn(SILENT, met)
                    for _, line, replies in self.screens(name, met):
                        self.assertLessEqual(set(replies), {DRUID, GIANTS, RUINS, BACK, "We're ready to sail.", "We'll wait here a while.", "Goodbye."})
        # Nor does he sail for them if the lady never asked him to.
        talk = self.talks["merchants-isle.json"]
        for dead in ("Matriarch dead", "Heir dead", "Daughter dead"):
            self.assertNotIn("answers", talk[Story({dead}).greeting(talk)])

    def test_the_boy_is_aboard_until_he_gets_off(self):
        talk = self.talks["merchants-isle.json"]
        def said(*facts): return talk[Story({*ASKED, "Heir cured", *facts}).greeting(talk)]["text"]
        self.assertIn("asleep under the sail", said())
        self.assertIn("We left the boy", said("Boy ashore"))
        self.assertIn("We left the boy", said("Boy ashore", "Druid dead"))
        self.assertIn("anywhere you ask", said("Boy ashore", "Heir home"))
        isle = layout("druids-isle.json")  # (on foot over the boards, or by a reply: either way home remembers it)
        boards, = [t for t in isle["triggers"] if t["rect"] == [61, 84, 2, 1]]
        self.assertIn({"when": {"if": "Heir cured", "actions": [{"set": "Boy ashore"}]}}, boards["actions"])

    def test_the_boy_jumps_off_once(self):
        talk = self.talks["druids-isle.json"]
        def said(*facts): return talk[Story({*ASKED, "Heir cured", *facts}).greeting(talk)]["text"]
        self.assertIn("jumped off", said())
        for later in (("Boy seen",), ("Boy ashore",), ("Boy seen", "Boy ashore")):
            self.assertIn("still in there somewhere", said(*later))
        self.assertIn("How's the boy today?", said("Boy seen", "Heir home"))

    def test_he_hears_once_that_it_is_dead(self):
        talk = self.talks["curse-ruins.json"]
        world = Story(ASKED | FACED | {"Ruler fallen"})
        node = world.greeting(talk)
        self.assertIn("didn't want to know why", talk[node]["text"])
        for reply in ("Do you want to know now?", "It's dead."):
            node = world.answer(talk, node, reply)
        world.run(talk[node].get("actions"))
        self.assertIn("my shortcut home", talk[world.greeting(talk)]["text"])

    def test_he_gives_nothing_and_settles_nothing(self):
        """He only tells: no quest, reward or fact of the story hangs on his talk."""
        own = {INSULTED, SILENT, FORGAVE, HEARD, *SETS.values()}
        for name, talk in self.talks.items():
            for node in (n for line in talk for n in (line, *line.get("answers", []))):
                for action in node.get("actions", []):
                    with self.subTest(name, node=node["text"]):
                        self.assertLessEqual(set(action), {"set", "clear", "move", "message", "rest", "when"})
                        self.assertIn(action.get("set", INSULTED), own)

    @unittest.skipUnless(SL and WOTR, "needs both games")
    def test_each_talk_fits_one_script(self):
        """A longer one is split, and takes two of the few saved numbers."""
        stock = areas.Stock(SL, "sl", WOTR)
        for name in MAPS:
            data = layout(name)
            for other in data["actors"]:
                if "talk" in other and other is not person(data, "Old Pilot"):
                    other["talk"] = [{"text": "Yes?"}]
            imports = areaart.Imports(stock)
            region, extra = stock.build(data, borrowed=imports)
            scripts = dict(stock.scripts)
            areas.apply_art(scripts, data, extra)
            areas.doorway(scripts, data)
            with self.subTest(name), patch.object(areastory.Story, "automatic", autospec=True, side_effect=areastory.Story.automatic) as numbers:
                areastory.compile_story(imports, region, scripts, {})
                self.assertFalse({call.args[1] for call in numbers.call_args_list} & set(areastory.TALK_WORDS))


if __name__ == "__main__":
    unittest.main()
