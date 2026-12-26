"""Draj after a killing: the dead stay dead, nobody speaks of them as alive, and a quest that hung on them ends
(issues #1489 and #1490, and what a walk through everybody who can be killed found, 2026-12-23)."""
import itertools
import json
import unittest

from dsloader import sizes
from tests.test_draj_kalkin import SLAIN, greets, holds, replies, there
from tests.test_draj_people import MAPS, listed, nodes, people
from tests.test_draj_told import one, walk

MARKET, VILLA, PYRAMID, PENS, HOME = (MAPS[f"draj-{name}.json"]
                                      for name in ("market", "villa", "pyramid", "pens", "teaquetzl"))
WON, DAY, NIGHT = {"fact": 138}, {"hour": [6, 18]}, {"hour": [18, 6]}
SERF = HOME["actors"][0]


def said(names, dead, *worlds, later=()):
    """Every word the party can come upon in the talks of NAMES ({name: actor}) with DEAD holding."""
    return {words for world in worlds or ((),) for _, words, _ in walk(names, (*dead, *world), frozenset(), later)}


def done(actions, true):
    """The plain actions of ACTIONS that run while only the tests in TRUE hold; a question ("ask") counts as one, not answered."""
    for action in actions:
        when = action.get("when")
        if when is None:
            yield action
        elif "ask" in when:
            yield {"ask": when["ask"]}
        else:
            yield from done(when["actions"] if holds(when, true) else when.get("else", []), true)


def starts(words, line):
    return any(word.startswith(line) for word in words)


class StayDead(unittest.TestCase):
    """An "every" encounter puts back whoever is missing, the killed too: a flag of theirs has to keep them away."""

    def test_whoever_matters_does_not_come_back(self):
        for layout, group, flag, *true in (
                (MARKET, "Izel", "Izel dead", DAY), (MARKET, "Smith", "Smith dead", DAY),
                (MARKET, "Fruit seller", "Fruit seller dead", DAY), (MARKET, "Cloak seller", "Cloak seller dead", DAY),
                (MARKET, "Keeper", "Xicotencatl dead", NIGHT), (MARKET, "Tavern", "Cuetzal dead", NIGHT),
                (VILLA, "Office", "Cuetzal dead", DAY), (VILLA, "School", "Tlotipec dead", NIGHT),
                (PYRAMID, "Cage keeper", "Xicotencatl dead", "Keeper inside"),
                (PYRAMID, "Alliance", "Alliance gone"), (PYRAMID, "Sick", "Alliance gone"),
                (PENS, "Old captives", "Cell hurt", WON), (HOME, "Messenger", "Serf dead", WON),
                (HOME, "Pen folk", "Pen folk hurt", "Folk come", "Pen freed"),
                (HOME, "Cell folk", "Cell folk hurt", "Folk come", "Old pens freed"),
                (HOME, "Garden folk", "Garden folk hurt", "Folk come", "Captives freed"),
                (HOME, "Alliance folk", "Alliance gone", "Folk come", "Basin carried")):
            with self.subTest(group=group):
                self.assertIn(group, there(layout, *true))
                self.assertNotIn(group, there(layout, *true, flag))
                for actor in (actor for actor in layout["actors"] if actor.get("group") == group):
                    if group != "School" or actor["sheet"]["name"] == "Tlotipec":  # (without him his pupils stay away too)
                        self.assertIn({"set": flag}, actor.get("killed", {}).get("actions", []))

    def test_balints_knives_do_not_come_for_a_dead_man(self):
        knives, = [place for place in MARKET["encounter"] if "Knives done" in listed(place, "unless")]
        self.assertIn("Balint dead", listed(knives, "unless"))

    def test_kurzak_is_gone_from_his_chains_and_from_his_post(self):
        for actor in people("Kurzak"):
            self.assertEqual(actor["killed"]["actions"],
                             [{"clear": flag} for flag in ("Kurzak spared", "Kurzak has keys", "Met Kurzak")])
        master = one("Pehtucl", "Old master")
        first = next(line for line in master["talk"] if line["text"].startswith("You got out of here"))
        self.assertEqual(replies(first, "Kurzak asked")["Where's Kurzak?"], "kurzak-dead")


class Told(unittest.TestCase):
    """Nobody speaks of the dead as alive, however the party goes round."""

    def check(self, names, dead, wrong, right=(), worlds=((),), later=()):
        alive, now = said(names, (), *worlds, later=later), said(names, dead, *worlds, later=later)
        for line in wrong:
            self.assertTrue(starts(alive, line), line)  # (it does come up while they live)
            self.assertFalse(starts(now, line), line)
        for line in right:
            self.assertFalse(starts(alive, line), line)
            self.assertTrue(starts(now, line), line)

    def test_ylakez(self):
        """#1489: the serf went on asking after her, and could be told that she was fine."""
        self.check({"Serf": SERF}, ["Ylakez dead"],
                   ["You again! Have you seen Ylakez yet?", "She's fine.", "Where is she?", "In Draj, with the weavers",
                    "Who is Ylakez?"],
                   ["She's dead.", "Ylakez is dead.", "Dead? Then the templars caught her!", "Please, go back to Draj!"],
                   later=("Met Ylakez",))
        self.check({"Weaver": one("Weaver")}, ["Ylakez dead"],
                   ["Not so loud! She asks me about", "My guest is still in the back.", "We're looking for Ylakez."],
                   ["Ylakez fed half this street"], (("News",),))
        self.check({"Cuetzal": one("Cuetzal", "Tavern"), "Balint": one("Balint", "Stores")}, ["Ylakez dead"],
                   ["You're Ylakez's brother.", "Your daughter told us about you."],
                   worlds=(({"purse": 2}, "Brother known", "Father known"),))

    def test_the_serf_hears_it_once_and_her_messenger_ends(self):
        talk = {line.get("id"): line for line in SERF["talk"]}
        for world in (("News",), ("News", "Met Ylakez")):
            self.assertTrue(greets(SERF, "Ylakez dead", *world).startswith("Did you find Ylakez?"))
            self.assertTrue(greets(SERF, "Ylakez dead", "Death told", *world).startswith("Please, go back"))
        self.assertIn({"set": "Death told"}, talk["dead"]["actions"])
        self.assertIn({"set": "News"}, talk["brother"]["actions"])
        for name in ("news", "who"):
            self.assertEqual(replies(talk[name], "Ylakez dead")["Ylakez is dead."], "dead")
            self.assertNotIn("Ylakez is dead.", replies(talk[name], "Ylakez dead", "Death told"))
        # (the good news comes before anything else)
        self.assertTrue(greets(SERF, "Ylakez dead", "Death told", "News", "Basin done").startswith("Is it true?"))

    def test_her_brother(self):
        """With Cuetzal dead by the party's hand nobody is sent to look for him, and his chest is there to be opened."""
        self.check({"Ylakez": one("Ylakez")}, ["Cuetzal dead", "Cuetzal told"],
                   ["Can you prove it?", "You will? Then find my brother Cuetzal first."])
        for actor in people("Cuetzal"):
            self.assertIn({"set": "Cuetzal told"}, actor["killed"]["actions"])
        where = next(line for line in one("Cuetzal", "Tavern")["talk"] if line.get("id") == "where")
        self.assertIn({"set": "Grain asked"}, where["actions"])  # (his death alone starts no quest)

    def test_ydris(self):
        """#1490: Tlotipec still said that Ydris thought he had left the city."""
        self.check({"Tlotipec": one("Tlotipec", "School")}, ["Ydris dead"],
                   ["Does Ydris know you're here?", "He thinks I left Draj"], worlds=(("Met Ydris",),))
        self.check({"Cook": one("Cook")}, ["Ydris dead"], ["Mine! The house is Ydris's."], ["Mine! The house was Ydris's."])

    def test_tlotipec_and_xicotencatl(self):
        slave = next(actor for actor in VILLA["actors"] if actor.get("sheet", {}).get("name") == "Slave" and "cup" in
                     {line.get("id") for line in actor.get("talk", [])})
        self.check({"Slave": slave}, ["Tlotipec dead"], ["An old man. He comes after dark"], ["An old man. He used to come"])
        self.check({"Tlotipec": one("Tlotipec", "School")}, ["Xicotencatl dead"],
                   ["The man at the temple gate knows about you now.", "The man at the temple gate won't let us in.",
                    "We'll stop it."],
                   worlds=(("Sickness known",), ("Sickness known", "Met Xicotencatl"), ("Met Tlotipec", "Tlotipec vouches")))
        self.check({"Captive": one("Captive", "Pen captives")}, ["Xicotencatl dead"],
                   ["A man at the temple has a friend in here."], worlds=(("Met Xicotencatl",),))
        self.check({"Xicotencatl": one("Xicotencatl", "Keeper")}, ["Tlotipec dead"], ["Tlotipec told me about you."],
                   ["Don't stand under that wall."], worlds=(("Sickness known", "Tlotipec vouches"),))
        self.check({"Chimali": one("Chimali", "Alliance")}, ["Xicotencatl dead"], ["So Xicotencatl trusts you."],
                   ["Somebody trusts you, or you wouldn't have found us."])

    def test_izel(self):
        """The robes, the hall, the pens and her own chest go by her."""
        self.check({"Cuetzal": one("Cuetzal", "Tavern")}, ["Izel dead"],
                   ["The guards don't look at faces. They look at robes. If a priest asks, say Izel sent you."],
                   ["The guards don't look at faces. They look at robes. Wait here"],
                   worlds=(({"purse": 2}, "Sickness known"),))
        self.check({"Priest": one("Moon Priest", "Hall priests")}, ["Izel dead"], ["Her again!"], ["Izel? Somebody killed Izel!"],
                   worlds=(("Robes",),))
        self.assertIn("nobody tells us anything", greets(one("Arena Guard", "Pens guards"), "Izel has letter", "Izel dead"))
        killed = one("Izel")["killed"]["actions"]
        self.assertIn({"set": "Alarm"}, list(nodes(killed)))
        key, = [node["when"] for node in killed if "when" in node and "Izel has letter" in listed(node["when"])]
        self.assertEqual(key["unless"], ["Pens key", "Old pens freed"])
        self.assertIn({"set": "Pens key"}, key["actions"])
        chest, = [actor["use"] for actor in MARKET["actors"] if "Izel looks up." in actor.get("use", {}).get("closed", "")]
        self.assertEqual(chest["if"], {"gone": "Izel"})  # (at night, or for good)

    def test_the_queen(self):
        guards = [one("Jaguar Warrior", group) for group in ("Stair guards", "Garden guards")]
        for name, actor in (("Stair", guards[0]), ("Garden", guards[1]), ("Maxtlixoco", one("Maxtlixoco", "High templar"))):
            wrong = "The queen wants your basin gone." if name == "Maxtlixoco" else "The queen is plotting"
            self.check({name: actor}, ["Queen dead"], [wrong], worlds=(("Queen's wish",),))
        self.assertIn({"clear": "Queen trusted"}, one("Tionaca")["killed"]["actions"])
        # (what she told the party still turns the bowl, whatever has become of her)
        bowl, = [node["when"] for node in nodes(PYRAMID["actors"]) if "Bowl known" in listed(node.get("when", {}), "unless")]
        self.assertIn("won't turn", bowl["actions"][0]["message"])

    def test_the_high_templars_bed(self):
        """Chimali may be asked about the garden with Maxtlixoco dead and the bowl still standing."""
        above = next(line for line in one("Chimali", "Alliance")["talk"] if line.get("id") == "above")
        self.assertNotIn("sleeps", above["text"])

    def test_the_wizards_fight_for_one_another(self):
        """A sick wizard falls at the first blow, before "attacked" can rouse anybody (played, 2026-12-23)."""
        for layout, group in ((PYRAMID, "Alliance"), (PYRAMID, "Sick"), (HOME, "Alliance folk")):
            for actor in (actor for actor in layout["actors"] if actor.get("group") == group):
                self.assertIn({"fight": "Alliance folk" if layout is HOME else "Alliance"}, actor["killed"]["actions"])

    def test_the_villas_guards_fight_for_the_dead(self):
        """Kalkin fell to the arrows that opened the fight, and his guards stood by his body (played, 2026-12-24)."""
        for name, groups in (("Kalkin", ("Count",)), ("Ydris", ("Court", "Study")), ("Balint", ("Stores", "Night office"))):
            for group in groups:
                self.assertIn({"fight": group}, one(name, group)["killed"]["actions"], (name, group))

    def test_nobody_in_the_crowd_may_be_dead(self):
        """The dyer and the weaver stay dead when killed, so nobody by those names stands at the grate."""
        here = {actor["sheet"]["name"] for actor in MARKET["actors"] if "talk" in actor and "group" not in actor}
        crowd = {actor["sheet"]["name"] for actor in MARKET["actors"] if actor.get("group") == "Crowd"}
        self.assertTrue(crowd)
        self.assertFalse(here & crowd)

    def test_the_wizards_leave_when_one_is_killed(self):
        self.assertTrue(greets(one("Xicotencatl", "Cage keeper"), "Alliance gone", "Passage shown").startswith("I sent you to Chimali"))
        carry = [node["when"] for node in nodes(PYRAMID["actors"]) if "Met Chimali" in listed(node.get("when", {}))
                 and "ask" in next(iter(node["when"]["actions"]), {}).get("when", {})]
        self.assertEqual([listed(ask, "unless") for ask in carry], [["Alliance gone"]] * 2)  # (the bowl, and its foot)
        captive, = [actor for actor in people("Captive", "Captives") if "talk" in actor]
        self.check({"Captive": captive}, ["Alliance gone"], ["Behind the kitchen. Friends will hide you."],
                   worlds=((({"gone": "Moon priests"}), "Met Chimali"),))


class Hurt(unittest.TestCase):
    """Whoever was to be saved wants nothing more from the party that killed one of them."""

    def test_the_others_refuse(self):
        for group, layout, flag, freed in (("Pen captives", MARKET, "Pen hurt", "Pen freed"),
                                           ("Captives", PYRAMID, "Captives hurt", "Captives freed"),
                                           ("Old captives", PENS, "Cell hurt", "Old pens freed")):
            for actor in (actor for actor in layout["actors"] if actor.get("group") == group):
                self.assertIn({"set": flag}, actor["killed"]["actions"])
                if "talk" in actor:
                    first = actor["talk"][0]
                    self.assertEqual((first["if"], [a["text"] for a in first["answers"]]), (flag, ["Goodbye."]), group)
        gate, = [actor["switch"]["actions"][0]["when"] for actor in MARKET["actors"]
                 if any({"set": "Pen freed"} == node for node in nodes(actor.get("switch", {})))]
        self.assertEqual(gate["if"], "Pen hurt")
        self.assertNotIn({"set": "Pen freed"}, list(nodes(gate["actions"])))

    def test_freed_people_come_though_the_serf_is_dead(self):
        self.assertIn({"set": "Folk come"}, SERF["killed"]["actions"])
        self.assertIn({"set": "Folk come"}, next(line for line in SERF["talk"] if line.get("id") == "home")["actions"])


class TheFourInThePens(unittest.TestCase):
    """The Trustee, on the rack: "They killed everybody except for myself." (GPL 147). So the four in the pens after the war
    were bought after the party got out, and have never seen it (the owner's word, 2026-12-23)."""
    four = [actor for actor in PENS["actors"] if actor.get("group") == "Old captives"]

    def test_none_of_them_knows_the_party(self):
        words = said({n: actor for n, actor in enumerate(self.four)}, ())
        for line in ("It's you!", "You're the ones who got out", "The guards put a new lock on my foot after you left"):
            self.assertFalse(starts(words, line))
        self.assertTrue(starts(words, "You're not guards! Can you get us out?"))
        self.assertTrue(starts(words, "We're the last four. There were fifty of us when we came."))

    def test_what_they_remember(self):
        first, second = self.four[:2]
        self.assertEqual(greets(first, "Cell seen"), "Well? Did you get the key?")
        self.assertEqual(greets(second, "Four got out"), "You know the way out. All we need is the key.")
        for actor in (first, second):
            self.assertEqual(len({greets(actor, "Pens key", *more) for more in ((), ("Cell seen", "Four got out"))}), 1)


class SmallThings(unittest.TestCase):
    """What the bug hunt before 2.22.0 found in Draj (2026-12-24)."""

    def test_pehtucls_purse_holds_only_what_he_was_paid(self):
        """The letter buys the key as well as money does, and he had "Your 1,000 ceramic" in his purse all the same."""
        master = one("Pehtucl", "Old master")
        for true, ceramic in (((), []), (("Pens key",), [1000]), (("Pens key", SLAIN), [2000]),
                              (("Pens key", "Pehtucl has letter"), []), (("Pens key", "Pehtucl has letter", SLAIN), []),
                              (("Pens key", "Old master scared", SLAIN), []),
                              (("Old pens freed",), []), (("Old pens freed", SLAIN), []),  # (a thief opened the locks: #1769)
                              (("Pens key", "Old pens freed"), [1000]), (("Pens key", "Old pens freed", SLAIN), [2000])):
            killed = list(done([{"when": master["killed"]}], true))
            self.assertEqual([action["money"] for action in killed if "money" in action], ceramic, true)
            self.assertEqual(any("in his purse" in action.get("message", "") for action in killed), bool(ceramic), true)

    def test_no_question_comes_twice(self):
        """The villa's back door asked "Do you let them in?" again at a no, with its watch first paid and then killed."""
        for name, layout in MAPS.items():
            for trigger in layout.get("triggers", []):
                tests = {json.dumps(test, sort_keys=True): test for node in nodes(trigger["actions"])
                         for test in listed(node) + listed(node, "unless")}
                for size in range(len(tests) + 1):
                    for true in itertools.combinations(tests.values(), size):
                        asked = [action["ask"] for action in done(trigger["actions"], true) if "ask" in action]
                        self.assertEqual(len(asked), len(set(asked)), (name, trigger["rect"], true))

    def test_the_houses_giants_are_half_giants(self):
        """Their sheets had the monsters' race (12), so they counted as man-sized against weapons and cahulaks."""
        giants = people("House Giant")
        self.assertEqual(len(giants), 9)
        self.assertEqual({sizes.size("House Giant", giant["sheet"]["race"]) for giant in giants}, {"L"})
        self.assertEqual({giant["sheet"]["race"] for giant in giants}, {5})


if __name__ == "__main__":
    unittest.main()
