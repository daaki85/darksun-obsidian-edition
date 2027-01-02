"""Lines of the Grey Isles and Draj that are said only while they are true (issues #1464 and #1465), and the words
for a world gift that new items off replaces with a plain piece ("without gifts")."""
import copy
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from dsloader import areastory
from tests.test_isles_quest_order import LAYOUTS, World, layout


def said(name):
    """Every line and message of a layout, as one text."""
    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("text", "say", "message") and isinstance(value, str):
                    yield value
                elif key != "without gifts":
                    yield from walk(value)
        elif isinstance(node, list):
            for value in node:
                yield from walk(value)
    return "\n".join(walk(name))


class Conditions(unittest.TestCase):
    def test_the_watcher_thanks_only_for_a_dead_stone(self):
        talk = layout("collapsed-tunnel.json")["actors"][0]["talk"]
        woken, dead = World({"Stone stirred"}), World({"Stone stirred"}, gone={"Stone"})
        self.assertIn("Get back!", talk[woken.greeting(talk)]["text"])
        self.assertIn("You killed that earth elemental!", talk[dead.greeting(talk)]["text"])

    def test_the_watcher_hears_of_a_bite_once_toma_showed_his(self):
        talk = layout("collapsed-tunnel.json")["actors"][0]["talk"]
        bitten = {"text": "  Someone's been bitten. Can you help?"}
        reply = next(a for a in talk[1]["answers"] if a["text"] == bitten["text"])
        self.assertFalse(World().shows(reply))
        self.assertTrue(World({"Found Toma"}).shows(reply))

    def test_guests_find_the_house_gate_shut_for_the_night(self):
        gate = next(t for t in layout("merchants-isle.json")["triggers"] if t["rect"] == [62, 30, 3, 1])

        def result(actions, world):
            for action in actions:
                if "when" not in action:
                    return action
                node = action["when"]
                return result(node["actions"] if world.shows(node) else node.get("else", []), world)
        self.assertIn("No thieves", result(gate["actions"], World({"Pens freed"}))["message"])
        self.assertEqual(result(gate["actions"], World({"Pens freed", "Let in", "Night"}))["message"],
                         "The gate is barred for the night.")
        self.assertIn("move", result(gate["actions"], World({"Pens freed", "Let in"})))

    def test_the_druid_is_not_asked_about_what_he_never_named(self):
        talk = next(
            a["talk"] for a in layout("druids-isle.json")["actors"]
            if any("What was it you wanted?" in line["text"] for line in a.get("talk", [])))
        back = next(line for line in talk if "What was it you wanted?" in line["text"])
        self.assertNotIn("shapechangers", json.dumps(back["answers"]))

    def test_the_queens_advice_ends_with_the_high_templar(self):
        queen = next(a for a in layout("draj-pyramid.json")["actors"] if a.get("sheet", {}).get("name") == "Tionaca")
        asks = [a for line in queen["talk"] for a in line.get("answers", []) if "get rid of the basin" in a["text"]]
        self.assertTrue(asks)
        for reply in asks:
            self.assertTrue(World({"Queen trusted"}).shows(reply))
            self.assertFalse(World({"Queen trusted"}, gone={"High templar"}).shows(reply))

    def test_the_captives_name_pehtucl_only_while_he_lives(self):
        captive = next(a for a in layout("draj-pens.json")["actors"] if a.get("group") == "Old captives")["talk"]
        for flags, next_line in (((), "key"), (("Izel has letter",), "new-key"),
                                 (("Izel has letter", "Old master dead"), "new-key-dead")):
            for line in captive:
                keys = [a["next"] for a in line.get("answers", []) if "Who has the key?" in a["text"]
                        and World(flags).shows(a)]
                self.assertIn(keys, ([], [next_line]))
        self.assertNotIn("Pehtucl", next(line for line in captive if line.get("id") == "new-key-dead")["text"])


class WithoutGifts(unittest.TestCase):
    def found(self, data, on):
        story = areastory.Story(SimpleNamespace(game="sl"), data, {}, None)
        story.imports = SimpleNamespace()
        with patch.object(story, "gift_object", lambda ref: 29999 if on else areastory.GIFTS[ref["gift"]]):
            return story.found_words()

    def test_every_map_has_words_for_both(self):
        named = 0
        for path in sorted(LAYOUTS.glob("*.json")):
            data = json.loads(path.read_bytes())
            for gift, changes in data.get("without gifts", {}).items():
                given = copy.deepcopy(data)
                del given["without gifts"]
                self.assertIn(json.dumps({"gift": gift}), json.dumps(given), path.name)  # (the map gives it)
                on, off = said(self.found(data, True)), said(self.found(data, False))
                for old, new in changes.items():
                    named += 1
                    self.assertIn(old, on)
                    self.assertNotIn(old, off)
                    self.assertIn(new, off)
        self.assertEqual(named, 9)

    def test_words_that_no_line_says_are_refused(self):
        data = {"version": 1, "game": "sl", "area": 19, "actors": [{"say": "A lamp!"}],
                "without gifts": {"Arrowbane": {"A circlet!": "Arrows!"}}}
        with self.assertRaisesRegex(ValueError, "No line says"):
            self.found(data, True)


if __name__ == "__main__":
    unittest.main()
