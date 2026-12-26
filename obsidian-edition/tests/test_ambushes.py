"""An ambush comes once, and the game starts its fight only if somebody of the party's side sees a foe within 24 squares:
a spell cloud between them left the foes standing there for good (Draj's golem and last patrol, played, 2026-12-24).
So every ambush in our maps has its fight called again at a later step while its foes stand there."""

import glob
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from dsloader import areastory  # noqa: E402


def nodes(value):
    if isinstance(value, dict):
        yield value
        value = list(value.values())
    if isinstance(value, list):
        for part in value:
            yield from nodes(part)


def trigger_lists(layout):
    return [node["triggers"] for node in nodes(layout) if isinstance(node.get("triggers"), list)]


def squares(trigger):
    x, y, wide, high = trigger["rect"]
    return {(c, r) for c in range(x, x + wide) for r in range(y, y + high)}


def in_game(triggers):
    """TRIGGERS in the order of the game's list (DSUN.EXE, file CEC0h): each goes in before the first one there with its
    column and its row both the same or higher. (One-square triggers have a list of their own, asked first.)"""
    order = []
    for trigger in triggers:
        x, y, wide, high = trigger["rect"]
        if wide * high > 1:
            place = next((i for i, t in enumerate(order) if t["rect"][0] >= x and t["rect"][1] >= y), len(order))
            order.insert(place, trigger)
    return order


def blocks(node):
    tests = node.get("unless", [])
    return tests if isinstance(tests, list) else [tests]


def ways(node, group, stops=(), spent=()):
    """Each way through NODE to a fight with GROUP: (what stops it, the flags set on it)."""
    stops = [*stops, *blocks(node)]
    spent = {*spent, *(a["set"] for a in node.get("actions", []) if isinstance(a.get("set"), str))}
    if {"fight": group} in node.get("actions", []):
        yield stops, spent
    for part in [a["when"] for a in node.get("actions", []) if "when" in a]:
        yield from ways(part, group, stops, spent)
        yield from ways({"actions": part.get("else", [])}, group, stops, spent)


def again(trigger, group):
    """Whether TRIGGER calls GROUP's fight again while the group is on the map: on a way that nothing set on it closes."""
    return any({"gone": group} in stops and not any(isinstance(test, str) and test in spent for test in stops)
               for stops, spent in ways(trigger, group))


class Ambushes(unittest.TestCase):
    def test_every_ambush_is_called_again(self):
        seen = 0
        for path in sorted(glob.glob(os.path.join(HERE, "areas", "*", "*.json"))):
            with open(path, encoding="utf-8") as file:
                layout = json.load(file)
            for triggers in trigger_lists(layout):
                for trigger in triggers:
                    for group in [node["ambush"] for node in nodes(trigger) if isinstance(node.get("ambush"), str)]:
                        seen += 1
                        with self.subTest(map=os.path.basename(path), group=group):
                            calls = [t for t in triggers if again(t, group)]
                            self.assertTrue(calls)
                            # (in a fight each step would turn its foes on the party again, a charmed one too)
                            self.assertTrue(all(areastory.stops_party(t) for t in calls))
                            # and it is called on squares within two of the ambush's own, or on its own
                            called = set().union(*map(squares, calls))
                            near = {(c + i, r + j) for c, r in squares(trigger) for i in range(-2, 3) for j in range(-2, 3)}
                            self.assertTrue(called & near)
        self.assertGreaterEqual(seen, 15)

    def test_a_trigger_s_other_fights_are_called_again_too(self):
        """Foes who stood there all along: the tunnel's living stone, the druid's golem (issues 1564 and 1565)."""
        seen = 0
        for path in sorted(glob.glob(os.path.join(HERE, "areas", "*", "*.json"))):
            with open(path, encoding="utf-8") as file:
                layout = json.load(file)
            for triggers in trigger_lists(layout):
                for group in {node["fight"] for node in nodes(triggers) if isinstance(node.get("fight"), str)}:
                    seen += 1
                    with self.subTest(map=os.path.basename(path), group=group):
                        self.assertTrue(any(again(trigger, group) for trigger in triggers))
        self.assertGreaterEqual(seen, 18)

    def test_no_walk_trigger_hides_another(self):
        """The game runs one box a step, the first of its list that holds the square: a box with its corner up and left of
        an ambush's own, over the same ground, stopped every ambush of the Isles (played, 2026-12-24)."""
        for path in sorted(glob.glob(os.path.join(HERE, "areas", "*", "*.json"))):
            with open(path, encoding="utf-8") as file:
                layout = json.load(file)
            for triggers in trigger_lists(layout):
                before = set()
                for trigger in in_game(triggers):
                    here = squares(trigger)
                    ambush = any("ambush" in node for node in nodes(trigger))
                    with self.subTest(map=os.path.basename(path), rect=trigger["rect"]):
                        self.assertTrue(here - before)
                        self.assertFalse(ambush and here & before)
                    before |= here


if __name__ == "__main__":
    unittest.main()
