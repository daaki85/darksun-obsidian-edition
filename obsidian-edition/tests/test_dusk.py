"""Night falls or day breaks with the party on a map: the lanes bring the night's people and send the day's away
(Codex's 1512: waiting in the tribe's village till night brought nobody, since the game places people on arrival)."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areastory  # noqa: E402
from tests import test_areahooks  # noqa: E402
from tests.test_areahooks import GAMES, build, ops  # noqa: E402

LAYOUTS = Path(__file__).resolve().parents[1] / "areas/sl"
# How far a lane lies from everyone it brings or sends away: a step on it, with the party there, should show
# nobody coming or going (the game's view is some 18 squares across and 11 down).
FAR_ACROSS, FAR_DOWN = 12, 9


def layout(name):
    return json.loads((LAYOUTS / name).read_bytes())


def gated(data):
    """Each person the lanes bring or send away: in an every encounter with a test, at their square."""
    names = {name for e in areastory.encounters(data) if e.get("every") and ("if" in e or "unless" in e)
             for name in areastory.group_names(e["group"])}
    return [(a["group"], a["at"][0] // 16, a["at"][1] // 16) for a in data["actors"] if a.get("group") in names]


class Lanes(unittest.TestCase):
    MAPS = ("tribe-village.json", "draj-market.json")

    def test_out_of_sight_on_floor_and_apart_from_other_triggers(self):
        for name in self.MAPS:
            data = layout(name)
            floor = {(x, y) for x, y, v in data["grid"] if v == 0}
            people = gated(data)
            self.assertTrue(people)
            self.assertIn(data["dusk"]["flag"], data["flags"])
            for x0, y0, w, h in data["dusk"]["lanes"]:
                cells = {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
                with self.subTest(map=name, lane=[x0, y0, w, h]):
                    self.assertTrue(cells & floor)
                    self.assertEqual([g for g, px, py in people for x, y in cells
                                      if abs(px - x) < FAR_ACROSS and abs(py - y) < FAR_DOWN], [])
                    for trigger in data["triggers"]:
                        tx, ty, tw, th = trigger["rect"]
                        self.assertFalse({c for c in cells if tx <= c[0] < tx + tw and ty <= c[1] < ty + th})

    def test_the_village_cannot_be_crossed_without_a_lane(self):
        """The west lanes, Kivssan's hollow and the fire are each walled off from the others by a lane."""
        data = layout("tribe-village.json")
        floor = {(x, y) for x, y, v in data["grid"] if v == 0}
        lanes = {(x, y) for x0, y0, w, h in data["dusk"]["lanes"] for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        where = {g: (x, y) for g, x, y in gated(data)}

        def region(start):
            seen, todo = {start}, [start]
            while todo:
                x, y = todo.pop()
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        n = (x + dx, y + dy)
                        if n in floor and n not in lanes and n not in seen:
                            seen.add(n)
                            todo.append(n)
            return seen
        for a, b in (("Lane watch", "Spirit"), ("Lane watch", "Fire mask"), ("Spirit", "Fire mask")):
            with self.subTest(a=a, b=b):
                self.assertNotIn(where[b], region(where[a]))


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Builder(unittest.TestCase):
    def test_lanes_roll_again_out_of_a_fight(self):
        actors = [{"at": [x * 16, 160, 213], "mood": "peaceful", "group": g} for x, g in ((10, "Watch"), (12, "Folk"))]
        rows = [[*a["at"][:2], 0, 14, -a["at"][2]] for a in actors]
        places = [{"visit": "Pact", "every": True, "if": "Told", "chance": 100, "group": "Watch"},
                  {"visit": "Rolled", "every": True, "unless": "Told", "chance": 100, "group": "Folk"}]
        dusk = {"flag": "Shown", "night": "Told", "lanes": [[20, 20, 3, 1], [30, 5, 1, 4]]}
        flags = {"Rolled": {"number": 189, "bit": 2}, "Shown": {"number": 189, "bit": 3}}
        with mock.patch.dict(test_areahooks.FLAGS, flags):
            stock, scripts = build("sl", objects=rows, actors=actors, encounter=places, dusk=dusk)
            code = [ops(scripts, n) for kind, n in scripts if kind == "GPL " and (kind, n) not in stock.scripts]
            fight = ("expr", [("var", 0x89, areastory.IN_FIGHT), "==", ("n", 0)])
            steps = [part for part in code if part[1].code == 0x18 and part[1].args[0] == fight
                     and any(op.code == 0x14 for op in part)]
            self.assertEqual(len(steps), 2)
            # (the turn's routine: each group placed if gone, or sent away)
            turn = [part for part in code if sum(op.code == 0x25 for op in part) == 2 and sum(op.code == 0x5E for op in part) == 2]
            self.assertTrue(turn)
            # (a sight order given on arrival to somebody not there yet is lost: whoever the turn places gets it again)
            foes = [dict(a, mood="hostile") if a["group"] == "Folk" else a for a in actors]
            stock, scripts = build("sl", objects=rows, actors=foes, encounter=places, dusk=dusk)
            orders = [op.args for kind, n in scripts if kind == "MAS " for op in test_areahooks.ops_of(scripts, (kind, n)) if op.code == 0x1B]
            placed = [(op, after) for kind, n in scripts if kind == "GPL " and (kind, n) not in stock.scripts
                      for code in [ops(scripts, n)] for op, after in zip(code, code[1:])
                      if op.code == 0x25 and after.code == 0x1B]
            self.assertEqual(len(placed), 1)
            place, order = placed[0]
            self.assertEqual(order.args[2], place.args[0])
            self.assertIn(order.args, orders)
            for bad in ({"flag": "Shown", "night": "Told", "lanes": []}, {"flag": "Shown", "lanes": [[1, 1, 1, 1]]}):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    build("sl", objects=rows, actors=actors, encounter=places, dusk=bad)


if __name__ == "__main__":
    unittest.main()
