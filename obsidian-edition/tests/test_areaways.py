"""Scenes the party can miss: the ways round a trigger, and gates that open only from inside."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areacheck, areas, areaways  # noqa: E402
from dsloader.areaeditstory import instructions, parse  # noqa: E402
from tests.test_areahooks import GAMES  # noqa: E402

ROOMS = ("##################################",
         "#..........#.........#...........#",
         "#..........#.........#...........#",
         "#..........#.........#...........#",
         "#................................#",
         "#..........#.........#...........#",
         "#..........#.........#...........#",
         "#..........#.........#...........#",
         "#..........#.........#...........#",
         "#..........#.........#...........#",
         "#..........#.........#...........#",
         "#..........###########...........#",
         "#..........###########...........#",
         "##################################")


def grid_of(rows, opened=()):
    grid = bytearray([192]) * (areas.COLS * areas.ROWS)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "." or (x, y) in opened:
                grid[areas.square(x, y)] = 0
    return grid


def scene(rect, flag="Seen", **more):
    return {"rect": rect, "unless": flag, "actions": [{"set": flag}, {"ambush": "Foes"}], **more}


def layout(*triggers, **more):
    return {"arrivals": [[2, 2]], "triggers": list(triggers), **more}


class Ways(unittest.TestCase):
    def found(self, layout, *opened):
        return areaways.ways_round(layout, grid_of(ROOMS, opened))

    def test_a_doorway_holds_and_a_second_way_is_told(self):
        door = layout(scene([11, 4, 1, 1]))
        self.assertEqual(self.found(door), [])
        way, = self.found(door, (11, 9))
        self.assertEqual((way.trigger, way.beside), (0, False))
        # A way out of the middle room is no way round its west door.
        self.assertGreater(self.found(door, *((x, 12) for x in range(11, 22)))[0].by[0], 18)

    def test_a_strip_that_stops_short(self):
        self.assertEqual(self.found(layout(scene([15, 1, 1, 10]))), [])
        way, = self.found(layout(scene([15, 1, 1, 9])))
        self.assertTrue(way.beside)
        self.assertLess(abs(way.by[0]-15) + abs(way.by[1]-10), 3)
        # A small one in the open is a find, not a gate.
        self.assertEqual(self.found(layout(scene([15, 3, 1, 1]))), [])

    def test_one_scene_over_both_ways(self):
        both = [scene([11, 4, 1, 1]), scene([11, 9, 1, 1])]
        self.assertEqual(self.found(layout(*both), (11, 9)), [])
        both[1]["unless"] = both[1]["actions"][0]["set"] = "Other"
        self.assertEqual(len(self.found(layout(*both), (11, 9))), 2)

    def test_a_strip_backed_by_another(self):
        """Past the end of the first the party only comes to the second."""
        self.assertEqual(self.found(layout(scene([15, 1, 1, 9]), scene([21, 4, 1, 1]))), [])

    def test_missable_and_exits_are_left_alone(self):
        self.assertEqual(self.found(layout(scene([15, 1, 1, 9], missable=True))), [])
        self.assertEqual(self.found(layout({"rect": [15, 1, 1, 9], "actions": [{"move": [2, 1, 1]}]})), [])
        self.assertEqual(parse("missable\nunless Seen\nset Seen", False)["missable"], True)
        self.assertEqual(list(instructions(scene([1, 1, 1, 1], missable=True)))[0], "missable")

    def test_a_way_that_opens_behind_the_scene_is_none(self):
        """The second doorway is shut until a script in the far room opens it."""
        inside = {"rect": [30, 2, 1, 1], "actions": [{"unblock": [11, 9]}]}
        self.assertEqual(self.found(layout(scene([11, 4, 1, 1]), inside)), [])
        self.assertEqual(len(self.found(layout(scene([11, 4, 1, 1]), dict(inside, rect=[3, 3, 1, 1])))), 1)

    def test_a_gate_opened_only_from_inside(self):
        rows = [row[:21] + "#" + row[22:] for row in ROOMS]
        gate = {"rect": [30, 2, 1, 1], "actions": [{"unblock": [21, 4]}]}
        self.assertEqual(areaways.shut_in(layout(gate), grid_of(rows)), [(21, 4)])
        self.assertEqual(areaways.shut_in(layout(dict(gate, rect=[14, 2, 1, 1])), grid_of(rows)), [])

    def test_a_gate_with_two_scripts(self):
        """One the party can reach opens it: it isn't shut in, whatever else opens it too (#1521)."""
        rows = [row[:21] + "##" + row[23:] for row in ROOMS]  # (a gate of two squares)
        first = {"rect": [14, 2, 1, 1], "actions": [{"unblock": [21, 4]}]}
        inside = {"rect": [30, 2, 1, 1], "actions": [{"unblock": [21, 4]}, {"unblock": [22, 4]}]}
        for pair in ((first, inside), (inside, first)):
            self.assertEqual(areaways.shut_in(layout(*pair), grid_of(rows)), [(22, 4)])
        both = layout(inside, dict(inside, rect=[31, 2, 1, 1]))
        self.assertEqual(areaways.shut_in(both, grid_of(rows)), [(21, 4), (22, 4)])  # (each named once)

    def test_what_waits_for_it(self):
        gap = scene([15, 1, 1, 9])
        text, square, trigger, actor = areaways.warnings(
            layout(gap, {"rect": [30, 2, 1, 1], "if": "Seen", "actions": [{"xp": 5}]}), grid_of(ROOMS))[0]
        self.assertIn("Only it sets Seen", text)
        self.assertEqual((square, trigger, actor), ((15, 1), 0, None))

    def test_a_visit_or_a_question_waits_too(self):
        gap = scene([15, 1, 1, 9])
        for waits in ({"encounter": {"visit": "Roll", "if": "Seen"}}, {"encounter": [{"visit": "Roll", "if": ["Seen"]}]},
                      {"questions": [{"menu": 78, "if": "Seen"}]}):
            self.assertEqual(areaways.needed(layout(gap, **waits), gap), ["Seen"], waits)

    def test_a_creature_that_speaks_first(self):
        guard = {"at": [12*16, 4*16, 1], "mood": "talk", "sight": {"range": 1, "actions": [{"set": "Told"}, {"say": "Halt!"}]}}
        asks = {"rect": [30, 2, 1, 1], "if": "Told", "actions": [{"xp": 5}]}
        self.assertFalse(self.found(layout(asks, actors=[guard])))
        self.assertTrue(self.found(layout(asks, actors=[guard]), (11, 9)))
        self.assertFalse(self.found(layout(actors=[guard]), (11, 9)))  # nothing waits for his words

    def test_pillars_along_a_strip(self):
        rows = [row[:14] + "##" + row[16:] if y in (3, 5) else row for y, row in enumerate(ROOMS)]
        self.assertEqual(areaways.ways_round(layout(scene([15, 1, 1, 10])), grid_of(rows)), [])


@unittest.skipUnless(GAMES["sl"], "Needs Shattered Lands")
class Isles(unittest.TestCase):
    def test_check_area_tells_it_with_its_trigger(self):
        stock = areas.Stock(GAMES["sl"], "sl", GAMES["wotr"])
        path = Path(__file__).resolve().parents[1] / "areas" / "sl" / "giants-isle.json"
        made = json.loads(path.read_text(encoding="utf-8"))

        def told():
            region, _ = stock.build(made, borrowed=areaart.Imports(stock))
            return [f for f in areacheck.check(stock, made, region) if "past the end" in f.text or "way round" in f.text]
        self.assertEqual(told(), [])
        i, strip = next((i, t) for i, t in enumerate(made["triggers"]) if t["rect"] == [62, 66, 4, 1])
        strip["rect"] = [62, 66, 1, 1]
        made["triggers"][i+1]["rect"] = [62, 65, 1, 1]
        found = told()
        self.assertFalse(found and found[0].trigger not in (i, i+1))


if __name__ == "__main__":
    unittest.main()
