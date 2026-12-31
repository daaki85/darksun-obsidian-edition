"""Grey Isles quests that must close in any order the party does things (issues 1453, 1454, 1456, 1458, 1459, 1513, 1514).

Each test walks the layouts' own talk and triggers with a small model of the flags: a node shows
when its `if` tests all hold and none of its `unless` tests do, and a talk opens on the first node
whose tests hold. Only flags, `has` and `gone` are modelled. The race and class of the character talking and a roll that
comes up are flags too ("race Elf", "class Thief", "check passes", "skill passes"), so none holds unless a test sets it.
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
            item = test["has"]
            return (item.get("item") if isinstance(item, dict) else item) in self.items
        for kind in ("race", "class"):
            if kind in test:
                return f"{kind} {test[kind]}" in self.flags
        for roll in ("check", "skill"):
            if roll in test:
                return f"{roll} passes" in self.flags
        if "gone" in test or "dead" in test:  # (every one of the group fallen, for these scenes)
            return (test.get("gone") or test.get("dead")) in self.gone
        if "hour" in test:  # (day, unless a test says night)
            return (test["hour"][0] > test["hour"][1]) == ("by night" in self.flags)
        raise AssertionError(f"not modelled: {test}")

    def shows(self, node):
        return (all(self.holds(t) for t in conditions(node.get("if")))
                and not any(self.holds(t) for t in conditions(node.get("unless"))))

    def run(self, actions):
        for action in actions or ():
            if "set" in action:
                self.flags.add(action["set"])
            elif "clear" in action:
                self.flags.discard(action["clear"])
            elif "give" in action and "item" in action["give"] and not self.full_pack:
                self.items.add(action["give"]["item"])
            elif "take" in action and isinstance(action["take"], dict):
                self.items.discard(action["take"].get("item"))
            elif "when" in action:
                self.run(action["when"].get("actions" if self.shows(action["when"]) else "else"))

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
        to = reply["next"]
        target = to - 1 if isinstance(to, int) else next(i for i, node in enumerate(talk) if node.get("id") == to)
        if not self.shows(talk[target]):  # a node whose tests fail ends the talk (a full pack's cord)
            return None
        self.run(talk[target].get("actions"))
        return target


class Order(unittest.TestCase):
    def test_the_tribe_speaks_of_its_killed_shaman(self):
        # Dirssa and the villagers greeted her killer as before (played, 2026-12-29).
        village = layout("tribe-village.json")
        speakers = [a["talk"] for a in village["actors"] if a.get("group") in ("Villagers", "Hatchling") and "talk" in a]
        speakers.append(person(village, "Dirssa")["talk"])
        self.assertEqual(len(speakers), 5)
        lines = [talk[World({"Shaman dead"}).greeting(talk)] for talk in speakers]
        self.assertEqual([line["if"] for line in lines], ["Shaman dead"] * 5)
        self.assertEqual(len({line["text"] for line in lines}), 5)
        # What the party did for him still comes first, and he hears it as before.
        dirssa = person(village, "Dirssa")["talk"]
        for flags, text in (({"Pens freed"}, "Our young are home."), ({"Heard"}, "Be quick.")):
            self.assertIn(text, dirssa[World(flags | {"Shaman dead"}).greeting(dirssa)]["text"])

    def test_the_signet_ring_lies_in_the_hall_only_after_the_fight(self):
        # The box came at every step of the fight, and the ring couldn't be taken (played, 2026-12-29).
        house = layout("tsalaxa-outpost.json")
        ring = next(t for t in house["triggers"] if {"give": {"item": "signet"}} in t["actions"])
        self.assertEqual(person(house, "Patriarch")["group"], "Audience")
        flags = {"Patriarch unmasked", "Matriarch dead"}
        self.assertFalse(World(flags).shows(ring))
        world = World(flags, gone={"Audience"})
        self.assertTrue(world.shows(ring))
        world.run(ring["actions"])
        self.assertIn("Signet given", world.flags)
        self.assertFalse(world.shows(ring))

    def test_1456_bloom_first_still_carries_the_watchers_message(self):
        giants, tunnel = layout("giants-isle.json"), layout("collapsed-tunnel.json")
        gardener = person(giants, "Old Gardener")["talk"]
        watcher = tunnel["actors"][0]["talk"]
        self.assertEqual(tunnel["shared"]["Brother's word"], "giants-isle.json")
        for flower_first in (True, False):
            with self.subTest(flower_first=flower_first):
                world = World({"Promised", "Stone stirred"} | ({"Flower cut"} if flower_first else set()), gone={"Stone"})
                start = world.greeting(gardener)
                self.assertIn("Your brother says his lamp is still lit.", world.replies(gardener, start))
                node = world.answer(gardener, start, "Your brother says his lamp is still lit.")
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

    def test_the_gardener_never_names_his_twin_unasked(self):
        """He can't know that the party has met the Watcher (Daaki, 2026-12-25): the party speaks of him first."""
        gardener = person(layout("giants-isle.json"), "Old Gardener")["talk"]
        for flags in (set(), {"Promised"}, {"Watcher dead"}, {"Flower cut"}, {"Giants fought"}):
            with self.subTest(flags=flags):
                world = World(flags)
                start = world.greeting(gardener)
                self.assertNotRegex(gardener[start]["text"], r"twin|brother|lamp")
                node = world.answer(gardener, start, "We met a ghost with your face.")
                self.assertIn("twin", gardener[node]["text"])
                self.assertIn("Maybe you're a shapechanger.", world.replies(gardener, node))

    def test_1459_toma_cured_before_the_cord_still_sends_it(self):
        cliff, sands = layout("cliff.json"), layout("far-sands.json")
        toma = person(cliff, "Toma")["talk"]
        hadra = person(sands, "Hadra")["talk"]
        self.assertEqual(sands["shared"]["Toma cured"], "druids-isle.json")
        self.assertIn("druids-isle.json", sands["requires"])
        # Found him with a full pack: no cord, no Cord given. Then cured.
        world = World(full_pack=True)
        node = world.greeting(toma)
        for text in ("Who are you?", "Who are you so afraid of?", "What did those guards do?", "Can we do anything for you?"):
            node = world.answer(toma, node, text)
        self.assertIsNone(world.answer(toma, node, "We'll tell her you're alive."))
        self.assertLessEqual({"Found Toma", "Met Toma"}, world.flags)
        self.assertNotIn("Cord given", world.flags)
        self.assertFalse(world.items)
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
        node = world.answer(hadra, world.greeting(hadra), "We found Toma. He sent you this.")
        self.assertEqual(world.replies(hadra, node), ["At the cliff, and he's well.", "At the cliff. Go and see for yourself.", "Goodbye."])
        node = world.answer(hadra, node, "At the cliff, and he's well.")
        self.assertNotIn("Told Hadra", world.flags)
        world.answer(hadra, node, "We'll take it.")
        self.assertIn("Told Hadra", world.flags)
        self.assertEqual(world.items, set())
        # Now she is by him, and his old line is true.
        self.assertIn("Hadra already", toma[world.greeting(toma)]["text"])
        # Before the cure she still hears that he wants her away.
        early = World({"Asked about Toma"}, {"toma-tally"})
        node = early.answer(hadra, early.greeting(hadra), "We found Toma. He sent you this.")
        self.assertEqual(early.replies(hadra, node)[0], "At the cliff. He says to stay away.")

    def test_1513_the_watcher_asks_about_the_bite_only_until_the_cure(self):
        tunnel = layout("collapsed-tunnel.json")
        watcher = tunnel["actors"][0]["talk"]
        self.assertEqual(tunnel["shared"]["Toma cured"], "druids-isle.json")
        self.assertIn("druids-isle.json", tunnel["requires"])  # (else the Loader leaves every Isles map out)
        ask = "Someone's been bitten. Can you help?"
        for cured in (False, True):
            with self.subTest(cured=cured):
                world = World({"Stone stirred", "Found Toma"} | ({"Toma cured"} if cured else set()), gone={"Stone"})
                self.assertEqual(ask in world.replies(watcher, world.greeting(watcher)), not cured)

    def test_1514_no_lamp_hint_once_the_crawlway_is_open(self):
        watcher = person(layout("collapsed-tunnel.json"), "Old Watcher")["talk"]
        asks = {"Which lamp comes first?", "Which lamp was the first again?"}
        for sledge in (False, True):
            for open_ in (False, True):
                with self.subTest(sledge=sledge, open=open_):
                    world = World({"Stone stirred", "Promised"} | ({"Saw the sledge"} if sledge else set())
                                  | ({"Crawlway open"} if open_ else set()), gone={"Stone"})
                    menus = [world.replies(watcher, world.greeting(watcher))]
                    menus += [world.replies(watcher, i) for i, line in enumerate(watcher) if asks & {a["text"].strip() for a in line.get("answers", ())}]
                    self.assertGreater(len(menus), 3)
                    for replies in menus[:1] if not open_ else menus:
                        self.assertEqual(len(asks & set(replies)), 0 if open_ else 1)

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


class Hadra(unittest.TestCase):
    """Her talk is a list to work through, as the games' own quest givers' are: a question asked leaves the others open."""
    QUESTIONS = {"Who buys your salt?", "What lives out here?"}
    TOLD = "We've seen Toma, down at the cliff."
    CORD = "We found Toma. He sent you this."
    # What the party can know of Toma when it comes to her, by any road through his talk.
    ROADS = {"nothing": ((), ()), "his name": (("Met Toma",), ()), "a full pack": (("Met Toma", "Found Toma"), ()),
             "his cord": (("Met Toma", "Found Toma", "Cord given"), ("toma-tally",)),
             "his cord, and he is cured": (("Met Toma", "Found Toma", "Cord given", "Toma cured"), ("toma-tally",)),
             "cured, a full pack": (("Met Toma", "Found Toma", "Toma cured"), ()),
             "killed, a stranger": (("Toma dead",), ()), "killed, no cord": (("Met Toma", "Found Toma", "Toma dead"), ()),
             "killed for his cord": (("Met Toma", "Found Toma", "Cord given", "Toma dead"), ("toma-tally",)),
             "cured and killed": (("Met Toma", "Found Toma", "Cord given", "Toma cured", "Toma dead"), ("toma-tally",))}
    DEAD = "There's a dead man by a wreck at the cliff."

    def setUp(self):
        self.sands = layout("far-sands.json")
        self.talk = person(self.sands, "Hadra")["talk"]

    def visits(self, road):
        """Every line that can come up on ROAD, over any number of visits: (what is so by then, the line, its replies)."""
        pending, seen = [(frozenset(self.ROADS[road][0]), frozenset(self.ROADS[road][1]), None)], set()
        while pending:
            flags, items, node = state = pending.pop()
            if state in seen:
                continue
            seen.add(state)
            world = World(flags, items)
            if node is None:
                node = world.greeting(self.talk)
                world.run(self.talk[node].get("actions"))
                pending.append((frozenset(world.flags), frozenset(world.items), node))
                continue
            replies = world.replies(self.talk, node)
            yield world, self.talk[node], replies
            for reply in replies or ["(click)"]:
                after = World(flags, items)
                line = after.answer(self.talk, node, reply) if replies else None
                pending.append((frozenset(after.flags), frozenset(after.items), line))

    def test_every_menu_offers_a_choice_and_a_way_out(self):
        for road in self.ROADS:
            for world, line, replies in self.visits(road):
                with self.subTest(road=road, line=line["text"], flags=world.flags):
                    if "answers" not in line:
                        continue
                    self.assertTrue(2 <= len(replies) <= 8, replies)
                    self.assertEqual(len(replies), len(set(replies)))
                    if "our salt money" in line["text"]:
                        self.assertNotIn("Goodbye.", replies)  # (taken or turned down)
                    else:
                        self.assertEqual(replies[-1], "Goodbye.")

    def test_a_question_leaves_the_others_open(self):
        for road in self.ROADS:
            for world, line, replies in self.visits(road):
                if len(replies) < 5 or "Goodbye." not in replies:  # (her cold greeting, the handover)
                    continue
                with self.subTest(road=road, line=line["text"], flags=world.flags):
                    asked = {"House Tsalaxa": "Who buys your salt?", "Gladiators": "Who buys your salt?", "Silt runners": "What lives out here?",
                             "Not House Tsalaxa": "What lives out here?", "Because small traders get scared and sell to the house instead": "What lives out here?"}
                    left = self.QUESTIONS - {asked.get(line["text"].split("!")[0].split(",")[0].split(".")[0])}
                    # (two lines of her brother's leave the small talk out: six replies are enough there)
                    if "ten days ago" in line["text"]:
                        left = set()
                    elif "no haggling" in line["text"]:
                        left.discard("What lives out here?")
                    self.assertLessEqual(left, set(replies))
                    # Her brother comes up in every menu, in the way that fits what the party knows and has said.
                    if "Met Hadra" in world.flags and "Wants proof" not in world.flags and "Asked about Toma" not in world.flags:
                        self.assertEqual(sum(r in (self.TOLD, self.CORD, self.DEAD, "Where is your brother now?", "We'll look for him.",
                                                   "We'll look for Toma.") for r in replies), 1, replies)

    def test_the_party_says_only_what_is_so(self):
        for road, (flags, items) in self.ROADS.items():
            for world, line, replies in self.visits(road):
                with self.subTest(road=road, line=line["text"], flags=world.flags):
                    knows, cord = "Met Toma" in flags, "toma-tally" in world.items
                    if knows:
                        self.assertFalse({"We'll look for him.", "We'll look for Toma.", "Where is your brother now?",
                                          "Where should we look?", "Where should we look for Toma?"} & set(replies))
                        self.assertFalse("Not yet." in replies and "something of Toma's" not in line["text"])
                    if "Toma dead" in flags:  # (nobody is sent to look for him, or pays for him alive: issue 1491)
                        self.assertFalse({"Not yet.", "We'll look for him.", "We'll look for Toma.", "Where should we look?",
                                          "Where should we look for Toma?", self.TOLD} & set(replies))
                        self.assertFalse({"Told Hadra", "Asked about Toma"} & world.flags)
                    if not knows or cord:
                        self.assertNotIn(self.TOLD, replies)
                    self.assertFalse(not cord and self.CORD in replies)
                    if "Met Hadra" not in world.flags:  # (nobody has said who she is)
                        self.assertNotIn(self.CORD, replies)
                    self.assertFalse(set(replies) & {"At the cliff, and he's well."} and "Toma cured" not in flags)

    def test_no_is_not_the_last_word(self):
        """Turned down, politely or not, she still wants him found: the next visit offers the job again."""
        for no in ("We don't have time. Sorry.", "He's your brother. You go!", "Goodbye."):
            with self.subTest(no=no):
                world = World()
                node = world.greeting(self.talk)
                for text in ("Who are you?", "Where is your brother now?", "What will you pay us?", no):
                    node = world.answer(self.talk, node, text)
                self.assertNotIn("Asked about Toma", world.flags)
                node = world.greeting(self.talk)
                rude = no.startswith("He's")
                self.assertEqual("Who buys your salt?" in world.replies(self.talk, node), not rude)  # (rudeness costs the talk)
                world.answer(self.talk, node, "We'll look for him.")
                self.assertIn("Asked about Toma", world.flags)
                self.assertIn("Not yet.", world.replies(self.talk, world.greeting(self.talk)))

    def test_seen_without_the_cord_she_wants_proof(self):
        world = World(*self.ROADS["a full pack"])
        node = world.answer(self.talk, world.greeting(self.talk), "Who are you?")
        world.answer(self.talk, node, self.TOLD)
        self.assertIn("Wants proof", world.flags)
        greeting = self.talk[world.greeting(self.talk)]
        self.assertIn("something of Toma's", greeting["text"])
        self.assertIn("Not yet.", world.replies(self.talk, world.greeting(self.talk)))
        world.items.add("toma-tally")
        node = world.answer(self.talk, world.greeting(self.talk), self.CORD)
        self.assertIsNone(world.answer(self.talk, node, "Goodbye."))  # (she has seen it, and asks at once the next time)
        self.assertIn("You've got Toma's cord!", self.talk[world.greeting(self.talk)]["text"])
        self.assertEqual(world.replies(self.talk, world.greeting(self.talk)), world.replies(self.talk, node))

    def test_killed_she_hears_it_once(self):
        garr = person(self.sands, "Garr")["talk"]
        world = World(*self.ROADS["killed for his cord"])
        node = world.answer(self.talk, world.greeting(self.talk), "Are you Hadra? Your brother sent you this.")
        self.assertEqual(world.replies(self.talk, node), ["He's dead. We're sorry.", "He's dead. What's the cord worth to you?", "Goodbye."])
        world.answer(self.talk, node, "He's dead. We're sorry.")
        self.assertEqual(world.items, set())
        self.assertIn("not cutting salt", self.talk[world.greeting(self.talk)]["text"])
        self.assertIn("won't put that cord down", garr[world.greeting(garr)]["text"])
        world = World(*self.ROADS["killed, no cord"])
        node = world.answer(self.talk, world.greeting(self.talk), "Who are you?")
        self.assertIn("not Toma", self.talk[world.answer(self.talk, node, self.DEAD)]["text"])
        self.assertIn("listening for Toma's skimmer", self.talk[world.greeting(self.talk)]["text"])

    def test_1488_she_goes_to_him_only_once_she_has_the_cord(self):
        cliff = layout("cliff.json")
        toma, sister = person(cliff, "Toma")["talk"], person(cliff, "Hadra")
        self.assertEqual(cliff["shared"]["Told Hadra"], "far-sands.json")
        roll = next(e for e in cliff["encounter"] if e["group"] == sister["group"])
        for cured in ((), ("Toma cured",)):  # (the cord given, then dropped)
            lost = World({"Met Toma", "Found Toma", "Cord given", *cured})
            self.assertFalse(lost.shows(roll))
            self.assertNotRegex(toma[lost.greeting(toma)]["text"], "came anyway|already")
            told = World({"Met Toma", "Found Toma", "Cord given", "Told Hadra", *cured})
            self.assertTrue(told.shows(roll))
            self.assertRegex(toma[told.greeting(toma)]["text"], "came anyway|already")
            told.flags.add("Toma dead")
            self.assertFalse(told.shows(roll))
            self.assertIn("What did you do to Toma?!", sister["talk"][told.greeting(sister["talk"])]["text"])
        self.assertEqual(person(cliff, "Toma")["killed"], {"actions": [{"set": "Toma dead"}]})

    def test_his_name_is_asked_once(self):
        toma, world = person(layout("cliff.json"), "Toma")["talk"], World()
        node = world.answer(toma, world.greeting(toma), "Who are you?")
        self.assertIsNone(world.answer(toma, node, "Goodbye."))
        self.assertEqual(world.replies(toma, world.greeting(toma)), ["Who are you so afraid of?", "Goodbye."])

    def test_her_money_taken_or_not(self):
        garr = person(self.sands, "Garr")["talk"]
        for reply, wages in (("We'll take it.", "gave my wages to you"), ("Keep it. You need it more than we do.", "I got my wages")):
            with self.subTest(reply=reply):
                world = World(*self.ROADS["his cord"])
                node = world.greeting(self.talk)
                for text in ("Are you Hadra? Your brother sent you this.", "At the cliff. He says to stay away.", reply):
                    self.assertEqual(world.items, {"toma-tally"})
                    node = world.answer(self.talk, node, text)
                self.assertEqual((world.items, "Told Hadra" in world.flags), (set(), True))
                self.assertEqual({"money": 300} in self.talk[node]["actions"], reply == "We'll take it.")
                self.assertIn(wages, garr[world.greeting(garr)]["text"])



class GardenerAfterTheGiants(unittest.TestCase):
    def test_he_names_no_witness_the_party_has_killed(self):
        """"Ask the chief who I am.", with the chief dead by the party's hand (2026-12-24)."""
        talk = person(layout("giants-isle.json"), "Old Gardener")["talk"]
        for flags, chief in ((set(), True), ({"Giants fought"}, False)):
            world = World(flags)
            at = world.answer(talk, world.greeting(talk), "We met a ghost with your face.")
            self.assertEqual(world.replies(talk, at).count("Maybe you're a shapechanger."), 1)
            answer = world.answer(talk, at, "Maybe you're a shapechanger.")
            self.assertEqual("Ask the chief" in talk[answer]["text"], chief)
            self.assertIn("Someone's been bitten. We need the flower.", world.replies(talk, answer))


if __name__ == "__main__":
    unittest.main()
