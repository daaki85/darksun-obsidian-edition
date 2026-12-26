"""The white jaguar in Draj: what Ular Lael says as the hunt stands, and that nobody in it dies."""
import unittest

from tests.test_draj_kalkin import greets, holds, replies, there
from tests.test_draj_people import MAPS, NIGHT, nodes, people

PENS, HEMP = MAPS["draj-pens.json"], MAPS["draj-hemp.json"]
WON = {"fact": 138}
HUNTERS = ("Ular start", "Tochtli start", "Cipac start", "Ular ahead", "Tochtli ahead", "Cipac ahead", "White jaguar", "Ular's cat",
           "Ular beaten")
FOUND = ["Hunt on", "Trail found", "Jaguar seen"]


def talk(actor, name):
    return next(line for line in actor["talk"] if line.get("id") == name)


def does(node):
    """Every action in NODE, however deep, as (command, value)."""
    return [(key, value) for part in nodes(node) for key, value in part.items()]


class InThePens(unittest.TestCase):
    ular, = people(group="Ular")

    def test_her_first_words(self):
        for true, words in (((), "Go away."), (["Met Ular"], "I was almost asleep."), (["Met Ular", "Jaguar told"], "Did you make up"),
                            (["Hunt agreed"], "Is it dark out already?"), (["Hunt agreed", NIGHT], "It's dark out,"),
                            (["Hunt agreed", "Jaguar free"], "I left the net out"), (["Hunt agreed", "Jaguar caged"], "Not so loud."),
                            (["Hunt agreed", "Hunt lost"], "The jaguar won't come back"),
                            (["Ular refused", "Jaguar free", "Ular beaten"], "My ribs still hurt."),
                            (["Ular refused", "Jaguar free"], "You've got a nerve"), (["Jaguar caged", "Cage empty"], "You let my jaguar out!")):
            with self.subTest(true=true):
                self.assertTrue(greets(self.ular, *true).startswith(words), greets(self.ular, *true))

    def test_who_is_in_the_cage(self):
        self.assertIn("Ular", there(PENS, WON))
        self.assertNotIn("Caged jaguar", there(PENS, WON))
        self.assertIn("Caged jaguar", there(PENS, WON, "Jaguar caged"))
        self.assertFalse({"Ular", "Caged jaguar"} & there(PENS, WON, "Jaguar caged", "Ular gone"))
        self.assertNotIn("Caged jaguar", there(PENS, WON, "Jaguar caged", "Cage empty"))

    def test_the_hunt_starts_after_dark(self):
        self.assertIn("Lead the way.", replies(talk(self.ular, "agree-night")))
        self.assertNotIn("Lead the way.", replies(talk(self.ular, "agree-day")))


class InTheHemp(unittest.TestCase):
    ular, = people(group="Ular ahead")

    def test_the_hunters_are_out_only_for_the_hunt(self):
        self.assertFalse(set(HUNTERS) & there(HEMP))
        self.assertEqual(set(HUNTERS[:3]), set(HUNTERS) & there(HEMP, "Hunt on"))
        self.assertNotIn("Tochtli start", there(HEMP, "Hunt on", "Bait out"))
        self.assertFalse(set(HUNTERS) & there(HEMP, *FOUND))

    def test_nobody_dies(self):
        """Whoever falls is taken off the map by the same script, or a body lies there while the person talks on (played)."""
        for group in ("Ular", "Caged jaguar", *HUNTERS):
            actor, = people(group=group)
            self.assertIn(("leave", True), does(actor["killed"]), group)

    def test_nothing_is_started_after_the_fallen_one_leaves(self):
        """The fight ends with the last foe's leaving, and what was spawned beside it was gone (played, 2026-12-26)."""
        for group in ("Ular", "Ular ahead", "Ular's cat", "White jaguar"):
            actor, = people(group=group)
            self.assertFalse({"spawn", "fight"} & {key for key, _ in does(actor["killed"])}, group)

    def test_the_freed_jaguar_stays_a_friend(self):
        """In Chimali's fight a templar's blow turned it on the party it had come to help (played, 2026-12-26)."""
        actor, = people(group="White jaguar")
        self.assertEqual(["Hunt on"], [action["when"]["if"] for action in actor["attacked"]["actions"]])

    def test_the_cat_springs_wherever_the_fight_ended(self):
        springs = [t["rect"] for t in HEMP["triggers"] if ("fight", "Ular's cat") in does(t)]
        self.assertEqual(springs, [[80, 35, 16, 10], [80, 45, 16, 4]])

    def test_who_can_talk_her_down(self):
        first = talk(self.ular, "leave")
        self.assertNotIn("others", replies(first).values())
        for name in ("Druid", "Ranger"):
            self.assertIn("others", replies(first, {"class": name}).values())
        self.assertEqual("soft", replies(talk(self.ular, "stop"), "Ular swayed")["Then put the net down."])
        self.assertEqual("no", replies(talk(self.ular, "stop"))["Then put the net down."])
        self.assertNotIn("They never stop, do they?", replies(talk(self.ular, "pace"), "Ular asked"))

    def test_every_ending_pays_once(self):
        """5,000 experience with the last line, or on the way out for a party that walks away from it."""
        for group in ("Ular ahead", "Ular beaten"):
            actor, = people(group=group)
            last = [line for line in actor["talk"] if ("set", "Hunt over") in does(line.get("actions", []))]
            self.assertTrue(last)
            for line in last:
                self.assertIn(("xp", 5000), does(line["actions"]))
                self.assertFalse(line.get("answers"))
        way_out, = (t for t in HEMP["triggers"] if t["rect"] == [0, 66, 2, 7])
        self.assertIn(("xp", 5000), does(way_out))

    def test_a_full_pack_leaves_the_collar_for_later(self):
        offers = [v for actor in (*people("Ular Lael"),) for key, v in does(actor["talk"]) if key == "offer"]
        self.assertTrue(offers)
        for offer in offers:
            self.assertEqual({"item": "ulars-collar"}, offer["give"][0])
            self.assertIn({"set": "Collar given"}, offer["actions"])
            self.assertNotIn(("set", "Collar given"), does(offer["else"]))
        line = replies(talk(InThePens.ular, "else2"), "Hunt over", "Jaguar free")
        self.assertIn("We came for your collar.", line)
        self.assertNotIn("We came for your collar.", replies(talk(InThePens.ular, "else2"), "Hunt over", "Jaguar free", "Collar given"))

    def test_an_empty_cage_and_a_collar_still_owed(self):
        """She was attacked, and the jaguar got out: the collar she kept for the party can still be asked for."""
        pens = InThePens.ular
        first = next(line for line in pens["talk"] if line["text"].startswith("You let my jaguar out!"))
        owed = replies(first, "Hunt over", "Jaguar caged", "Cage empty")
        self.assertEqual(owed["We came for your collar."], "collar-empty")
        self.assertIn(("set", "Collar given"), does(talk(pens, "collar-empty")))
        self.assertNotIn("We came for your collar.", replies(first, "Jaguar caged", "Cage empty", "Collar given"))
        for line in pens["talk"]:  # (nor does anybody ask after a jaguar that is gone)
            self.assertNotIn("How's the jaguar?", replies(line, "Jaguar caged", "Cage empty"))

    def test_a_won_plea_is_kept(self):
        """Left before "Thank you, Ular.", the talk comes back to the same answer without another roll (issue 1789)."""
        pace = talk(self.ular, "pace")
        for true, wanted, rolls in (((), "stop", True), (("Ular asked",), None, False), (("Ular asked", "Ular swayed"), "stop", False)):
            with self.subTest(true=true):
                self.assertEqual(replies(pace, *true).get("They never stop, do they?"), wanted)
                shown = [a for a in pace["answers"] if a.get("next") == "stop" and holds(a, true)]
                self.assertEqual(any("check" in part for a in shown for part in nodes(a)), rolls)

    def test_the_net_tears_only_when_it_is_pulled(self):
        """The throw is made as the party takes the net, and tears nothing until somebody pulls (issue 1790)."""
        for line in self.ular["talk"]:
            for answer in line.get("answers", []):
                self.assertEqual(("set", "Net torn") in does(answer), answer.get("next") == "torn", answer["text"])
        hold = talk(self.ular, "hold")
        self.assertEqual(replies(hold, "Net weak")["Pull!"], "torn")
        self.assertEqual(replies(hold)["Pull!"], "caught")


if __name__ == "__main__":
    unittest.main()
