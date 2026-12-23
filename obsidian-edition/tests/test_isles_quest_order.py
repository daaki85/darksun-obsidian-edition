"""Grey Isles quests that must close in any order the party does things (issues 1453, 1454, 1456, 1458, 1459).

Each test walks the layouts' own talk and triggers with a small model of the flags: a node shows
when its `if` tests all hold and none of its `unless` tests do, and a talk opens on the first node
whose tests hold. Only flags, `has` and `gone` are modelled; that is all these scenes use.
"""
import json
import unittest
from pathlib import Path

LAYOUTS = Path(__file__).resolve().parents[1] / "areas/sl"


def layout(name):
    return json.loads((LAYOUTS / name).read_bytes())


def person(data, name, group=None):
    return next(a for a in data["actors"] if isinstance(a["at"][2], dict)
                and a["at"][2].get("stats", {}).get("name") == name and (group is None or a.get("group") == group))


def conditions(value):
    return value if isinstance(value, list) else [] if value is None else [value]


class World:
    """Flags that are set, items the party holds and groups that are gone from the map."""

    def __init__(self, flags=(), items=(), gone=(), full_pack=False):
        self.flags, self.items, self.gone, self.full_pack = set(flags), set(items), set(gone), full_pack

    def holds(self, test):
        if isinstance(test, str):
            return test in self.flags
        if "has" in test:
            return test["has"].get("item") in self.items
        if "gone" in test or "dead" in test:  # (every one of the group fallen, for these scenes)
            return (test.get("gone") or test.get("dead")) in self.gone
        raise AssertionError(f"not modelled: {test}")

    def shows(self, node):
        return (all(self.holds(t) for t in conditions(node.get("if")))
                and not any(self.holds(t) for t in conditions(node.get("unless"))))

    def run(self, actions):
        for action in actions or ():
            if "set" in action:
                self.flags.add(action["set"])
            elif "give" in action and "item" in action["give"] and not self.full_pack:
                self.items.add(action["give"]["item"])
            elif "take" in action and isinstance(action["take"], dict):
                self.items.discard(action["take"].get("item"))
            elif "when" in action and self.shows(action["when"]):
                self.run(action["when"]["actions"])

    def greeting(self, talk):
        return next(i for i, node in enumerate(talk) if self.shows(node))

    def replies(self, talk, index):
        return [a["text"].strip() for a in talk[index].get("answers", []) if self.shows(a)]

    def answer(self, talk, index, text):
        """Pick the reply `text` at node `index`; returns the node it leads to (None when the talk ends)."""
        reply = next(a for a in talk[index]["answers"] if a["text"].strip() == text and self.shows(a))
        self.run(reply.get("actions"))
        if "next" not in reply:
            return None
        target = reply["next"] - 1
        if not self.shows(talk[target]):  # a node whose tests fail ends the talk (a full pack's cord)
            return None
        self.run(talk[target].get("actions"))
        return target


class Order(unittest.TestCase):
    def test_1456_bloom_first_still_carries_the_watchers_message(self):
        giants, tunnel = layout("giants-isle.json"), layout("collapsed-tunnel.json")
        gardener = person(giants, "Old Gardener")["talk"]
        watcher = tunnel["actors"][0]["talk"]
        self.assertEqual(tunnel["shared"]["Brother's word"], "giants-isle.json")
        for flower_first in (True, False):
            with self.subTest(flower_first=flower_first):
                world = World({"Promised", "Stone stirred"} | ({"Flower cut"} if flower_first else set()), gone={"Stone"})
                start = world.greeting(gardener)
                self.assertIn("His lamp never went out.", world.replies(gardener, start))
                node = world.answer(gardener, start, "His lamp never went out.")
                self.assertIn("Met the brother", world.flags)
                # The Watcher wants the brother's own words, not only a meeting.
                self.assertNotEqual(world.greeting(watcher), 0)
                world.answer(gardener, node, "Any word for him?")
                self.assertIn("Brother's word", world.flags)
                self.assertEqual(world.greeting(watcher), 0)
        # Met him, left before asking: either greeting offers the question again.
        for flags in ({"Met the brother"}, {"Met the brother", "Flower cut"}):
            world = World(flags)
            self.assertIn("Any word for your brother?", world.replies(gardener, world.greeting(gardener)))

    def test_1459_toma_cured_before_the_cord_still_sends_it(self):
        cliff, sands = layout("cliff.json"), layout("far-sands.json")
        toma = person(cliff, "Toma")["talk"]
        hadra = person(sands, "Hadra")["talk"]
        self.assertEqual(sands["shared"]["Toma cured"], "druids-isle.json")
        self.assertIn("druids-isle.json", sands["requires"])
        # Found him with a full pack: no cord, no Cord given. Then cured.
        world = World(full_pack=True)
        node = world.greeting(toma)
        for text in ("Who are you?", "What happened out there?", "What did they do?", "Your arm. Is that the bite?"):
            node = world.answer(toma, node, text)
        self.assertIsNone(world.answer(toma, node, "We'll tell your people you're alive."))
        self.assertEqual((world.flags, world.items), ({"Found Toma"}, set()))
        world.flags.add("Toma cured")
        world.full_pack = False
        start = world.greeting(toma)
        self.assertNotIn("Hadra already", toma[start]["text"])
        self.assertIn("We'll tell Hadra you're alive.", world.replies(toma, start))
        world.answer(toma, start, "We'll tell Hadra you're alive.")
        self.assertEqual(world.items, {"toma-tally"})
        self.assertIn("Cord given", world.flags)
        # Holding the cord he says nothing about Hadra having come.
        self.assertNotIn("Hadra already", toma[world.greeting(toma)]["text"])
        # Hadra takes it, with a reply that fits a cured brother, and the quest closes.
        world.flags.add("Asked about Toma")
        replies = world.replies(hadra, world.greeting(hadra))
        self.assertIn("He's at the cliff, and he's well.", replies)
        self.assertNotIn("Toma's at the cliff. He says to stay away.", replies)
        world.answer(hadra, world.greeting(hadra), "He's at the cliff, and he's well.")
        self.assertIn("Told Hadra", world.flags)
        self.assertEqual(world.items, set())
        # Now she is by him, and his old line is true.
        self.assertIn("Hadra already", toma[world.greeting(toma)]["text"])
        # Before the cure she still hears that he wants her away.
        early = World({"Asked about Toma"}, {"toma-tally"})
        self.assertEqual(early.replies(hadra, early.greeting(hadra))[0], "Toma's at the cliff. He says to stay away.")

    def test_1458_the_raid_counts_only_once_the_raiders_are_gone(self):
        isle = layout("merchants-isle.json")
        raid = next(t for t in isle["triggers"] if {"ambush": "Raiders"} in t["actions"])
        hiss = next(t for t in isle["triggers"] if t.get("unless") == "Heard the raider")
        world = World({"Hired", "Night"})
        self.assertTrue(world.shows(raid))
        world.run(raid["actions"])
        self.assertIn("Raid started", world.flags)
        self.assertNotIn("Raid fought", world.flags)
        self.assertFalse(world.shows(raid))  # one ambush
        # (`gone` holds before an ambush brings the group in, so the start flag goes with it.)
        self.assertFalse(World({"Hired", "Night"}, gone={"Raiders"}).shows(hiss))
        raiders = [a for a in isle["actors"] if a.get("group") == "Raiders"]
        self.assertEqual(len(raiders), 6)
        for raider in raiders:  # each killing blow checks for the last one (played: `gone` still fails at that blow)
            self.assertFalse(world.shows(raider["killed"]))
        world.gone.add("Raiders")
        self.assertTrue(world.shows(raiders[-1]["killed"]))
        world.run(raiders[-1]["killed"]["actions"])
        self.assertIn("Raid fought", world.flags)
        # The dying raider's words set it too, for a fight won some other way.
        late = World({"Hired", "Night", "Raid started"}, gone={"Raiders"})
        self.assertTrue(late.shows(hiss))
        late.run(hiss["actions"])
        self.assertIn("Raid fought", late.flags)
        # The patriarch pays on Raid fought alone (outpost), so not before the fight is over.
        house = layout("tsalaxa-outpost.json")
        patriarch = person(house, "Patriarch", "Audience")["talk"]
        paid = [line for line in patriarch if {"money": 500} in line.get("actions", [])]
        self.assertEqual([line["if"] for line in paid], [["Hired", "Raid fought"]])

    def test_1453_a_dead_daughter_sends_nobody_back(self):
        isle, house = layout("merchants-isle.json"), layout("tsalaxa-outpost.json")
        rolls = {e["group"]: e for e in isle["encounter"]}
        self.assertEqual(isle["shared"]["Daughter dead"], "tsalaxa-outpost.json")
        dead = World({"Pens freed", "Daughter dead"})
        alive = World({"Pens freed"})
        self.assertFalse(dead.shows(rolls["Messenger"]))
        self.assertTrue(alive.shows(rolls["Messenger"]))
        self.assertTrue(dead.shows(rolls["Sent guard"]))
        self.assertFalse(alive.shows(rolls["Sent guard"]))
        # The guard brings the plea and opens the gate, as she would have.
        guard = next(a for a in isle["actors"] if a.get("group") == "Sent guard")["talk"]
        node = dead.answer(guard, dead.greeting(guard), "What does she want?")
        node = dead.answer(guard, node, "Why send us?")
        dead.answer(guard, node, "We'll find him.")
        self.assertTrue({"Plea heard", "Let in"} <= dead.flags)
        self.assertFalse(dead.shows(rolls["Sent guard"]))
        # He doesn't know the house's secret: only the daughter and her mother tell it.
        self.assertFalse(any("Father" in line["text"] or "father" in line["text"] for line in guard))
        # Killed on the isle, she is dead in the house too, and the other way round.
        messenger = next(a for a in isle["actors"] if a.get("group") == "Messenger")
        self.assertEqual(messenger["killed"]["actions"], [{"set": "Daughter dead"}])
        daughter = person(house, "Daughter")
        self.assertEqual(daughter["group"], "Daughter")
        roll = next(e for e in house["encounter"] if e["group"] == "Daughter")
        self.assertTrue(roll["every"])
        self.assertFalse(World({"Daughter dead"}).shows(roll))
        self.assertIn({"set": "Daughter dead"}, daughter["killed"]["actions"])

    def test_1454_the_sister_hears_only_what_the_boy_said(self):
        druids, house = layout("druids-isle.json"), layout("tsalaxa-outpost.json")
        boy = person(druids, "Heir", "Boy")["talk"]
        sister = person(house, "Daughter")["talk"]
        self.assertEqual(house["shared"]["Boy's word"], "druids-isle.json")
        world = World({"Heir cured", "Heir home"})
        start = world.greeting(sister)
        self.assertNotIn("He misses you. He's all right.", world.replies(sister, start))
        self.assertIn("He's safe. His arm's getting better.", world.replies(sister, start))
        world.answer(boy, world.greeting(boy), "Do you miss home?")
        self.assertIn("Boy's word", world.flags)
        self.assertIn("He misses you. He's all right.", world.replies(sister, start))
        # The greeting names whom it asks about.
        self.assertIn("brother", sister[start]["text"])


if __name__ == "__main__":
    unittest.main()
