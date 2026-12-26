"""Draj, whatever order it is played in: nobody builds on what was never said, what a letter buys fits in the pack or
the letter stays, and a quest ends by every road (issues #1451, #1452, #1455 and #1457, and what they led to)."""
import json
import unittest

from dsloader import areastory, quests
from tests.test_draj_kalkin import greets, holds, replies
from tests.test_draj_people import MAPS, nodes, people

COIN, TALLY = {"purse": 2}, "Tally"


def one(name, group=None):
    """NAME's own talk (in GROUP, when they stand in several places)."""
    return people(name, group)[0]


def walk(actors, true, watched, later=()):
    """Everything the party can come upon talking with ACTORS ({name: actor}) in any order, leaving any talk at any
    line and coming back: (name, the words shown, which of the WATCHED lines were heard before them), with TRUE
    holding from the start and LATER coming true between any two talks."""
    start = (frozenset(json.dumps(t, sort_keys=True) for t in true), frozenset())
    todo, seen = [(start, None, None)], set()
    while todo:
        state = todo.pop()
        if state in seen:
            continue
        seen.add(state)
        (known, heard), name, at = state
        facts = [json.loads(t) for t in known]
        if name is None:  # between talks: whoever is spoken to greets the party
            todo.append(((known | {json.dumps(t, sort_keys=True) for t in later}, heard), None, None))
            for who, actor in actors.items():
                first = next((n for n, line in enumerate(actor["talk"]) if holds(line, facts)), None)
                if first is not None:
                    todo.append(((known, heard), who, first))
            continue
        line = actors[name]["talk"][at]
        yield name, line["text"], heard
        if "id" in line:
            heard |= watched & {f"{name} {line['id']}"}
        for action in line.get("actions", []):
            for key, value in action.items():
                if key == "set":
                    known |= {json.dumps(value)}
                elif key == "clear":
                    known -= {json.dumps(value)}
        facts = [json.loads(t) for t in known]
        todo.append(((known, heard), None, None))
        for answer in line.get("answers", []):
            if holds(answer, facts):
                yield name, answer["text"].strip(), heard
                if "next" in answer:
                    todo.append(((known, heard), name, next(n for n, other in enumerate(actors[name]["talk"])
                                                            if other.get("id") == answer["next"])))


class Told(unittest.TestCase):
    """What a line or a reply takes for granted, the party has been told on every road to it (checks 18 and 19)."""

    def check(self, actors, told, *worlds, later=()):
        """TOLD: the words, and the lines any one of which has to come first."""
        met = set()
        watched = frozenset(line for lines in told.values() for line in lines)
        for world in worlds or ((),):
            for name, words, heard in walk(actors, world, watched, later):
                for start, lines in told.items():
                    if words.startswith(start):
                        met.add(start)
                        self.assertTrue(heard & set(lines), (name, words, world, sorted(heard)))
        self.assertEqual(met, set(told))  # (each of them does come up)

    def test_ylakez_her_father_and_her_brother(self):
        family = ["Ylakez who", "Ylakez who-was"]
        brother = ["Ylakez prove", "Ylakez find"]
        self.check({"Ylakez": one("Ylakez"), "Cuetzal": one("Cuetzal", "Tavern"), "Balint": one("Balint", "Stores")}, {
            "Tell me about your father.": family, "Have you heard about your father?": family,
            "Have you found anything?": ["Ylakez near"],
            "They say Izel took my father": family, "My father's dead, then.": family,
            "I carried home a whole sack!": family,
            "I heard about my father. I asked you not to": ["Ylakez spare", "Ylakez open"],
            "You're Ylakez's brother.": brother, "She says he hides grain.": ["Ylakez father"],
            "How much grain does your father have?": [*brother, "Cuetzal work", "Cuetzal sacks"],
            "Your daughter told us about you.": family,
        }, (COIN,), (COIN, "Balint gone", "Izel has tally"), (COIN, "Balint gone", "Balint dead"),
            (COIN, "Balint gone"), (COIN, "Basin done"), (COIN, "Basin done", "Balint gone", "Balint dead"),
            later=("Balint gone", "Balint dead"))

    def test_the_news_and_who_sent_it(self):
        self.check({"Ylakez": one("Ylakez"), "Serf": MAPS["draj-teaquetzl.json"]["actors"][0]}, {
            "Did you find Ylakez?": ["Serf news"], "Your man found us.": ["Serf news"],
            "She's fine. She's hiding with the weavers.": ["Serf news"]})
        serf = MAPS["draj-teaquetzl.json"]["actors"][0]
        news = next(line for line in serf["talk"] if line.get("id") == "news")
        self.assertEqual(len(replies(news)), 4)
        asked = set(replies(news, "Met Ylakez"))
        self.assertEqual(asked, {"What killed the crops?", "We'll go. Goodbye."})  # (no way in to ask for)

    def test_the_alliance(self):
        garden = ["Chimali above"]
        self.check({"Chimali": one("Chimali", "Alliance")}, {
            "You're back. Have you been up to the Crystal Garden yet?": garden, "How do we get up there?": garden,
            "Can you hide what we steal from up there?": garden})
        self.check({"Ylakez": one("Ylakez"), "Xicotencatl": one("Xicotencatl", "Keeper")}, {
            "People are falling asleep. We'll stop it.": ["Ylakez near"]}, (), ("Fed the hungry",))

    def test_the_queen(self):
        wish = ["Tionaca want"]
        self.check({"Tionaca": one("Tionaca"), "Warrior": one("Jaguar Warrior", "Stair guards"),
                    "Maxtlixoco": one("Maxtlixoco", "High templar")}, {
            "You again. The basin still drinks": wish, "We'll do it. Send the guards away.": wish,
            "How do we get rid of the basin?": wish, "The queen is plotting against Tectuktitlay.": wish,
            "The queen wants your basin gone.": wish})
        bowl = one("Maxtlixoco", "High templar")["talk"][1]
        self.assertNotIn("Turn the bowl on him!", replies(bowl, "Queen trusted"))
        self.assertIn("Turn the bowl on him!", replies(bowl, "Queen trusted", "Bowl known"))
        turn = next(line for line in one("Tionaca")["talk"] if line.get("id") == "turn")
        self.assertIn({"set": "Bowl known"}, turn["actions"])

    def test_ydris(self):
        price = ["Ydris price", "Ydris still"]
        self.check({"Ydris": one("Ydris", "Court")}, {
            "Here is Balint's tally.": price, "Balint has his tally back. He paid us.": price,
            "We gave the tally to Izel.": price, "Where is your brother?": ["Ydris who"],
        }, (TALLY,), ("Balint paid",), ("Izel has tally", "Balint gone"), ("Patriarch unmasked",))

    def test_the_death_of_his_brother(self):
        """Only those who found the bones know that he is dead."""
        for name in ("bro", "met"):
            line = next(line for line in one("Ydris", "Court")["talk"] if line.get("id") == name)
            told = {words: to for words, to in replies(line).items() if words.startswith("A shapechanger")}
            self.assertEqual(told, {"A shapechanger took his place.": "missing"})
            told = {words: to for words, to in replies(line, "True bones").items()
                    if words.startswith("A shapechanger")}
            self.assertEqual(told, {"A shapechanger took his place. He's dead.": "dead"})
            self.assertIn("What do you want from us?", replies(line))
            self.assertNotIn("What do you want from us?", replies(line, "Ydris refused"))  # (the bargain he took back)

    def test_what_has_happened_since(self):
        office = one("Cuetzal", "Office")
        self.assertIn("before my father comes back", greets(office, "Tally"))
        for since in ("Balint dead", "Balint gone"):
            self.assertIn("My father", greets(office, "Tally", since))
        sleep = next(line for line in one("Tlotipec", "School")["talk"] if line.get("id") == "sleep")
        gate = "The man at the temple gate won't let us in."
        self.assertIn(gate, replies(sleep, "Met Xicotencatl"))
        self.assertNotIn(gate, replies(sleep, "Met Xicotencatl", "Pen freed"))  # (he waits to take them in)

    def test_the_robes(self):
        lends = next(line for line in one("Cuetzal", "Tavern")["talk"] if line.get("id") == "robes")
        self.assertIn("Izel", lends["text"])  # (the name the party gives the priest in the hall)
        self.assertIn("Izel did.", {a["text"].strip() for line in one("Moon Priest", "Hall priests")["talk"]
                                    for a in line.get("answers", [])})
        given = [line for line in one("Cuetzal", "Tavern")["talk"]
                 if "robes" in replies(line, "Sickness known").values()]
        self.assertEqual(len(given), 12)  # (after a jar, bought first or later, and to all but his father's killers)

    def test_the_word_for_the_hall(self):
        """Whoever comes in by the gate hears the jaguars before anybody asks."""
        roar, = [t for t in MAPS["draj-pyramid.json"]["triggers"] if {"set": "Jaguars heard"} in t["actions"]]
        x, y, wide, high = roar["rect"]
        self.assertEqual((x, wide), (79, 9))  # (the whole way between the walls)
        self.assertEqual(roar["unless"], ["Jaguars heard", "Basin done"])
        for actor in people():
            if actor.get("group") in ("Hall priests", "Hall watch") and actor.get("talk"):
                self.assertLess(actor["at"][1] // 16 + actor["sight"]["range"], y + high)


class Quests(unittest.TestCase):
    def test_a_first_meeting_counts_whenever_it_comes(self):
        """Ylakez met only after the basin had stopped was never met (#1457)."""
        ylakez = one("Ylakez")
        for world in ((), ("Basin done",), ("News",), ("News", "Basin done"), ({"fact": 165},),
                      ({"fact": 165}, "Basin done"), ("Basin done", "Balint gone", "Balint dead"),
                      ("Balint gone", "Izel has tally")):
            words = greets(ylakez, *world)
            line = next(line for line in ylakez["talk"] if line["text"] == words)
            self.assertIn({"set": "Met Ylakez"}, line.get("actions", []), world)

    def test_ydris_has_an_end_when_balint_is_dead(self):
        ydris = one("Ydris", "Court")
        back = next(line for line in ydris["talk"] if line["text"].startswith("You're back."))
        for world, to in (((), "price"), (("Balint paid",), "price"), (("Balint dead",), "burned"),
                          (("Balint dead", "Balint paid"), "burned"), (("Balint dead", TALLY), "still")):
            self.assertEqual(replies(back, *world)["What does it cost?"], to, world)
        burned = next(line for line in ydris["talk"] if line.get("id") == "burned")
        self.assertIn({"set": "Tunnel"}, burned["actions"])

    def test_every_way_out_of_the_bargain_ends_it(self):
        """Turned away for good, the party has no business left with him."""
        done = quests.BY_KEY["draj-tsalaxa"].done
        flags = MAPS["draj-villa.json"]["flags"]
        for name in ("Tunnel", "House hostile", "Ydris dead", "Ydris refused"):
            self.assertIn(quests.B(flags[name]["number"], flags[name]["bit"]), done)


class Gifts(unittest.TestCase):
    def test_a_letter_is_kept_till_its_gems_fit(self):
        """Kalkin took it from a speaker with a full pack, gems or no gems (#1455)."""
        kalkin = one("Kalkin", "Count")
        for name, letter, gems in (("give3", 30061, 2), ("give2", 30060, 1)):
            line = next(line for line in kalkin["talk"] if line.get("id") == name)
            (action,), = [line["actions"]]
            offer = action["offer"]
            self.assertEqual(offer["give"], [1500] * gems)
            self.assertIn({"take": letter}, offer["actions"])
            self.assertIn({"set": "Count helped"}, offer["actions"])
            self.assertEqual([list(a) for a in offer["else"]], [["say"]])

    def test_no_other_gift_is_lost_in_a_talk(self):
        """A talk's plain gift goes missing in a full pack: only the smith gives one, and he asks whether it came."""
        plain = [(actor["sheet"]["name"], node["give"]) for layout in MAPS.values()
                 for actor in layout.get("actors", []) for line in actor.get("talk", []) for node in nodes(line)
                 if "give" in node and not isinstance(node["give"], list)]
        self.assertEqual(plain, [("Obsidian Smith", {"item": "stoneheart"})] * 4)  # (at his usual price and a fifth dearer)
        made = next(line for line in one("Obsidian Smith")["talk"] if line.get("id") == "made")
        self.assertEqual(made["if"], {"has": {"item": "stoneheart"}})

    def test_its_ways_are_checked_as_a_whens_are(self):
        offer = {"give": [1500], "actions": [{"set": "Yes"}], "else": [{"say": "No."}]}
        self.assertEqual([part["actions"] for part in areastory.branches({"actions": [{"offer": offer}]})],
                         [offer["actions"], offer["else"]])


if __name__ == "__main__":
    unittest.main()
