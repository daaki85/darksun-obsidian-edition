"""Whoever the party kills in the Grey Isles, there is still a way on: into the house, and from isle to isle."""
import itertools
import unittest

from tests.test_isles_quest_order import World, layout, person

ISLES = {"The Druid's isle.": 25, "The giants' isle.": 37, "The black ruins.": 12}
HOME = 36
MAPS = {36: "merchants-isle.json", 25: "druids-isle.json", 37: "giants-isle.json", 12: "curse-ruins.json"}
BOARDS = {25: [61, 84, 2, 1], 37: [57, 86, 1, 1], 12: [64, 89, 2, 1]}
FAMILY = ("Daughter dead", "Heir dead", "Matriarch dead")
KEYS = {"Signet given", "Relic given"}


def some(facts):
    return (set(chosen) for n in range(len(facts) + 1) for chosen in itertools.combinations(facts, n))


def goes(world, actions, yes=""):
    """Where ACTIONS move the party (its square with it), or None; it says yes to the question that names YES."""
    for action in actions:
        if "move" in action:
            return action["move"]
        node = action.get("when")
        if node:
            so = bool(yes) and yes in node["ask"] if "ask" in node else world.shows(node)
            to = goes(world, node.get("actions" if so else "else", []), yes)
            if to:
                return to
        world.run([action] if not node else [])
    return None


def trigger(name, rect):
    return next(t for t in layout(name)["triggers"] if t["rect"] == rect)


class Fighters(World):
    """A party with no healer in it."""

    def holds(self, test):
        return super().holds(test) if isinstance(test, str) or "class" not in test else False


class WayOn(unittest.TestCase):
    def test_the_pilot_or_his_chart_sails_wherever_the_story_goes(self):
        isle = layout(MAPS[HOME])
        talk, (rail,) = person(isle, "Old Pilot")["talk"], [t for t in isle["triggers"] if "chart" in str(t)]
        for leave in ({"Plea heard"}, {"Signet given"}, {"Plea heard", "Signet given"}):
            for more in some(("Flower wanted", "Relic given", *FAMILY)):
                flags = leave | more
                bound = {25} | ({37} if "Flower wanted" in flags else set()) | ({12} if KEYS <= flags else set())
                with self.subTest(sorted(flags)):
                    world, sails, seen = World(flags), set(), set()
                    pending = [world.greeting(talk)]
                    while pending:
                        node = pending.pop()
                        if node in seen:
                            continue
                        seen.add(node)
                        for reply in world.replies(talk, node):
                            sails |= {ISLES[reply]} if reply in ISLES else set()
                            after = World(flags).answer(talk, node, reply)
                            pending += [after] if after is not None else []
                    self.assertEqual(sails, bound, "with him")
                    dead = World(flags | {"Pilot dead"})
                    self.assertTrue(dead.shows(rail))
                    self.assertEqual({to[0] for to in (goes(dead, rail["actions"], name[4:-1]) for name in ISLES) if to}, bound, "without him")
                    self.assertIsNone(goes(dead, rail["actions"]))
        # Before either, nobody sails, he or the party.
        self.assertFalse(World(FAMILY).shows(rail))
        self.assertIsNone(goes(World({"Pilot dead", *FAMILY}), rail["actions"], "isle"))

    def test_the_pilot_dies_once_for_all_four_isles(self):
        for area, name in MAPS.items():
            with self.subTest(name):
                isle = layout(name)
                pilot = person(isle, "Old Pilot")
                self.assertEqual(pilot["killed"], {"actions": [{"set": "Pilot dead"}]})
                roll, = [e for e in isle["encounter"] if e["group"] == pilot["group"]]
                self.assertEqual((roll["every"], roll["unless"], roll["chance"], roll.get("if")), (True, "Pilot dead", 100, None))
                self.assertEqual(sum(a.get("group") == pilot["group"] for a in isle["actors"]), 1)
                if area != HOME:
                    board = trigger(name, BOARDS[area])
                    self.assertEqual(goes(World({"Pilot dead"}), board["actions"]), [HOME, 69, 82])
                    self.assertEqual(goes(World(), board["actions"]), [49, 66, 49])

    def test_the_chart_lands_the_party_where_the_ride_does(self):
        ride = str(layout("skimmer-crossing.json")["actors"])
        sails = [node["actions"][-1] for name in MAPS.values() for node in walk(layout(name)["triggers"])
                 if any("the old pilot's chart across" in action.get("message", "") for action in node.get("actions", []))]
        self.assertGreater(len(sails), 5)
        for move in sails:
            self.assertIn(str(move), ride)

    def test_the_house_opens_again_whoever_is_dead(self):
        """With the cages open the gate is shut, until somebody brings word, or the gate itself lets the party in."""
        isle = layout(MAPS[HOME])
        gate = trigger(MAPS[HOME], [62, 30, 3, 1])
        for dead in some(FAMILY):
            with self.subTest(sorted(dead)):
                world = World({"Pens freed"} | dead)
                comes = [e["group"] for e in isle["encounter"] if e["group"] in ("Messenger", "Sent guard") and world.shows(e)]
                inside = goes(world, gate["actions"])
                self.assertEqual(len(comes) + bool(inside), 1, (comes, inside))
                if inside:
                    self.assertIn("Let in", world.flags)
                self.assertIsNone(goes(World({"Pens freed", "Night"} | dead), gate["actions"]))
                # Whoever comes speaks for a lady who lives, of a boy who lives.
                self.assertFalse(comes and dead & {"Heir dead", "Matriarch dead"})
                self.assertEqual(comes, [] if dead & {"Heir dead", "Matriarch dead"} else ["Sent guard" if dead else "Messenger"])

    def test_hadra_stays_dead(self):
        sands, cliff = layout("far-sands.json"), layout("cliff.json")
        sister = person(cliff, "Hadra", "Sister")
        for her in (person(sands, "Hadra"), sister):
            self.assertEqual(her["killed"], {"actions": [{"set": "Hadra dead"}]})
        roll, = [e for e in cliff["encounter"] if e["group"] == "Sister"]
        self.assertTrue(World({"Told Hadra"}).shows(roll))
        for dead in ("Toma dead", "Hadra dead"):
            self.assertFalse(World({"Told Hadra", dead}).shows(roll))

        def says(data, name, *facts, items=()):
            talk, world = person(data, name)["talk"], Fighters(facts, items)
            node = world.greeting(talk)
            return talk[node]["text"], world.replies(talk, node)
        self.assertIn("Hadra can't pay me now", says(sands, "Garr", "Hadra dead", "Knows he's dead")[0])
        self.assertIn("gone after her brother", says(sands, "Garr", "Hadra dead", "Told Hadra")[0])
        # Killed beside him, he speaks of nothing else, and can still be cured.
        text, replies = says(cliff, "Toma", "Found Toma", "Told Hadra", "Hadra dead", items=("cure",))
        self.assertIn("You killed my sister!", text)
        self.assertEqual(replies, ["Drink this. It's a cure.", "Goodbye."])
        self.assertIn("You killed Hadra!", says(cliff, "Toma", "Found Toma", "Told Hadra", "Hadra dead", "Toma cured")[0])
        # Killed at her camp, nobody promises him to tell her.
        for facts in (("Found Toma", "Met Toma"), ("Found Toma", "Met Toma", "Toma cured")):
            self.assertIn("We'll tell Hadra you're alive.", says(cliff, "Toma", *facts)[1])
            self.assertNotIn("We'll tell Hadra you're alive.", says(cliff, "Toma", *facts, "Hadra dead")[1])

    def test_hadra_sends_nobody_to_a_dead_watcher(self):
        talk = person(layout("cliff.json"), "Hadra", "Sister")["talk"]
        for facts, answer in ((set(), "Ask the lamp keeper"), ({"Watcher dead"}, "Ask on the merchants' isle.")):
            world = World(facts)
            node = world.answer(talk, world.greeting(talk), "Where would we look?")
            self.assertIn(answer, talk[node]["text"])
            self.assertEqual(world.replies(talk, node), ["We'll look for a cure.", "Goodbye."])

    def test_the_lamps_open_the_way_without_their_keeper(self):
        """His word is what the lamps wait for. Killed before he gave it, he can't shut the party out of the isles."""
        tunnel = layout("collapsed-tunnel.json")
        lamps = [a["switch"]["actions"][-1]["when"] for a in tunnel["actors"] if "Lamps" in str(a.get("switch"))]
        self.assertEqual(len(lamps), 5)
        for lamp in lamps:
            self.assertEqual((lamp["if"], lamp["unless"]), ("Promised", "Crawlway open"))
            alone, = lamp["else"]
            self.assertEqual((alone["when"]["if"], alone["when"]["unless"]), ("Watcher dead", ["Promised", "Crawlway open"]))
            self.assertEqual(alone["when"]["actions"], lamp["actions"])
        # (a party that has promised him may have lit some of them)
        last = person(tunnel, "Old Watcher")["killed"]["actions"][1]["when"]["actions"][0]["when"]
        self.assertEqual(last["if"], "Promised")
        self.assertNotIn("waiting", str(last["actions"]))
        self.assertIn("Five others still glow", str(last["else"]))

    def test_the_boy_gets_the_cure_at_his_bed_when_his_mother_is_dead(self):
        talk = person(layout("tsalaxa-outpost.json"), "Heir")["talk"]
        cure = "We've brought you a cure."
        # While she lives she gives it to him herself, and nobody does without a druid for him to go to.
        world = World(items={"cure"})
        self.assertIn("Take it to her...", talk[world.answer(talk, 0, cure)]["text"])
        self.assertEqual((world.flags, world.items), (set(), {"cure"}))
        for facts, items in ((set(), set()), ({"Matriarch dead"}, set()), ({"Matriarch dead", "Druid dead"}, {"cure"})):
            self.assertEqual(World(facts, items).replies(talk, 0), ["We'll let you rest."])
        for others, left in (((), {"cure"}), (("Toma cured",), {"cure"}), (("Third measure",), {"cure"}), (("Toma cured", "Third measure"), set())):
            world = World({"Matriarch dead", *others}, {"cure"})
            node = world.answer(talk, 0, cure)
            self.assertIn("Not yet. Goodbye.", world.replies(talk, node))
            node = world.answer(talk, node, "She's dead.")
            self.assertEqual(world.replies(talk, node), ["Your real father. He's a druid.", "Not yet. Goodbye."])
            self.assertIsNone(world.answer(talk, node, "Your real father. He's a druid."))
            self.assertIn("Heir cured", world.flags)
            self.assertEqual(world.items, left)

    def test_no_raid_for_young_who_are_free(self):
        raid, = [t for t in layout(MAPS[HOME])["triggers"] if {"ambush": "Raiders"} in t["actions"]]
        self.assertTrue(World({"Hired", "Night"}).shows(raid))
        self.assertFalse(World({"Hired", "Night", "Pens freed"}).shows(raid))

    def test_nobody_comes_for_or_speaks_to_a_dead_child(self):
        daughter = person(layout("tsalaxa-outpost.json"), "Daughter")["talk"]
        for more in some(("Daughter called", "Plea heard", "Heir cured")):
            self.assertEqual(World({"Heir dead"} | more).greeting(daughter), 0)
        # With her mother dead she warns nobody that Mother is coming, and still hears how her brother is.
        self.assertIn("Go away before she sees you!", daughter[World().greeting(daughter)]["text"])
        self.assertIn("what you did to Mother", daughter[World({"Matriarch dead", "Daughter called", "Plea heard"}).greeting(daughter)]["text"])
        world = World({"Matriarch dead", "Heir home", "Boy's word"})
        node = world.greeting(daughter)
        self.assertIn("Stay over there!", daughter[node]["text"])
        for reply, answer in (("He misses you. He's all right.", "terrible liar"), ("He's safe. His arm's getting better.", "scared of the dark")):
            self.assertIn(answer, daughter[world.answer(daughter, node, reply)]["text"])
        boy = person(layout("druids-isle.json"), "Heir", "Boy")["talk"]
        for facts in (set(), {"Heir home"}):  # (who stands by when his father is cut down doesn't chat)
            self.assertIn("you killed him", boy[World(facts | {"Druid dead"}).greeting(boy)]["text"])
        for facts, word in ((set(), True), ({"Daughter dead"}, False)):
            world = World(facts | {"Heir home"})
            node = world.answer(boy, world.greeting(boy), "Do you miss home?")
            self.assertEqual("Boy's word" in world.flags, word)
            self.assertIn("my sister", boy[node]["text"])


def walk(node):
    if isinstance(node, dict):
        yield node
    for value in node.values() if isinstance(node, dict) else node if isinstance(node, list) else ():
        yield from walk(value)


if __name__ == "__main__":
    unittest.main()
