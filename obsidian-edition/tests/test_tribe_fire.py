"""The shaman's fire in the tribe's village (the user's bed for the Isles, 2026-12-24): no sleep there before the tribe
trusts the party or after the party has turned on it, and a bed once it does, by any of the three roads."""
import itertools
import unittest

from tests.test_isles_quest_order import World, layout, person

TRUST = ("Young home", "Relic given", "Pact")


def offered(node, world):
    """What a use of the fire comes to: ("message", words) or ("ask", what Yes does)."""
    for action in node["actions"]:
        if "message" in action:
            return "message", action["message"]
        when = action["when"]
        if "ask" in when:
            return "ask", when["actions"]
        found = offered({"actions": when["actions" if world.shows(when) else "else"]}, world)
        if found:
            return found
    return None


class ShamansFire(unittest.TestCase):
    def setUp(self):
        self.village = layout("tribe-village.json")
        self.fire = next(a for a in self.village["actors"] if a["at"][2] == {"art": "grey-isles/lit-fire-pit"})

    def test_three_ways(self):
        for n in range(len(TRUST) + 1):
            for flags in itertools.combinations(TRUST, n):
                with self.subTest(flags=flags):
                    calm = offered(self.fire["switch"], World(flags))
                    self.assertEqual(calm if flags else calm[0], ("ask", [{"rest": True}]) if flags else "message")
                    roused = offered(self.fire["switch"], World({*flags, "Village roused"}))
                    self.assertEqual(roused[0], "message")
                    self.assertNotEqual(roused, calm)

    def test_the_shamans_thanks_open_it(self):
        talk = person(self.village, "Shaman")["talk"]
        world = World({"Pens freed"})
        self.assertEqual(offered(self.fire["switch"], world)[0], "message")
        self.assertIn("sleep by my fire", talk[world.answer(talk, world.greeting(talk), "It was us.")]["text"])
        self.assertEqual(offered(self.fire["switch"], world)[0], "ask")

    def test_one_fire_on_its_picture(self):
        """The fire used is the one drawn: a lit pit of the map stands where the actor is."""
        self.assertIn(self.fire["at"][:2], [o[1][:2] for o in self.village["objects"] if o[1]])


if __name__ == "__main__":
    unittest.main()
