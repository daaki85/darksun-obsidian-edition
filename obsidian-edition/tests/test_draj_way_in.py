"""The way into Draj once the war is won: the game's own yes/no numbers, questions, and the staged maps that use them."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areas, areastory, areaeditstory  # noqa: E402
from tests.test_areahooks import GAMES, build, ops  # noqa: E402

DRAJ = Path(__file__).resolve().parents[1] / "draj" / "areas" / "sl"
MAPS = {path.name: json.loads(path.read_text(encoding="utf-8")) for path in DRAJ.glob("*.json")}
WAR_WON = {"fact": 138}  # (SL GPL 62 at 1685h, after the last battle)


def places(node):
    """Every square a move in NODE leads to."""
    if isinstance(node, dict):
        if isinstance(node.get("move"), list):
            yield tuple(node["move"])
        node = node.values()
    if not isinstance(node, (str, int)) and node is not None:
        for value in node:
            yield from places(value)


class Editor(unittest.TestCase):
    def test_a_question_and_a_fact_survive_the_text_form(self):
        node = {"if": WAR_WON, "actions": [{"when": {"ask": "Do you climb down?", "actions": [{"move": [40, 121, 41]}],
                                                    "else": [{"message": "You step back."}]}}]}
        text = "\n".join(areaeditstory.instructions(node))
        self.assertIn("if fact 138", text)
        self.assertIn("when ask Do you climb down?", text)
        self.assertEqual(areaeditstory.parse(text, False), node)
        self.assertEqual(areaeditstory.test_text("fact finder"), "flag fact finder")


class Maps(unittest.TestCase):
    def test_all_five_ship_together(self):
        for name, layout in MAPS.items():
            self.assertEqual({name, *layout["requires"]}, set(MAPS), name)

    def test_nothing_opens_before_the_war_is_won(self):
        # The maps themselves can only be reached by the pipe. What stands on the game's own maps asks first.
        self.assertTrue(all(t["if"] == WAR_WON for t in MAPS["draj-sewers.json"]["triggers"]))
        self.assertEqual(MAPS["draj-teaquetzl.json"]["encounter"]["if"], WAR_WON)
        self.assertTrue(all(h["if"] == WAR_WON for h in MAPS["draj-market.json"]["hooks"]))

    def test_every_way_leads_back_and_clear_of_a_trigger(self):
        by_area = {layout["area"]: layout for layout in MAPS.values()}
        ways = {(layout["area"], *move) for layout in MAPS.values() for move in places(layout.get("triggers", []))}
        self.assertEqual({(a, b) for a, b, _, _ in ways}, {(b, a) for a, b, _, _ in ways})
        for _, area, x, y in ways:
            self.assertIn([x, y], by_area[area]["arrivals"])
            for trigger in by_area[area]["triggers"]:
                left, top, width, height = trigger["rect"]
                self.assertFalse(left <= x < left + width and top <= y < top + height, (area, x, y))


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Game(unittest.TestCase):
    def test_question_as_the_game_asks_it(self):
        _, scripts = build("sl", triggers=[{"rect": [5, 5, 2, 2], "if": WAR_WON, "actions": [
            {"when": {"ask": "Do you go up?", "actions": [{"move": [12, 9, 9]}]}}]}])
        code = ops(scripts, max(n for kind, n in scripts if kind == "GPL "))
        self.assertIn(("var", 0x8D, 138), code[1].args[0][1])
        asked = next(i for i, op in enumerate(code) if op.args and op.args[-1][0] == "str"
                     and op.args[-1][1].strip() == "Do you go up?")
        self.assertEqual([op.code for op in code[asked:asked + 4]], [0x4F, 0x16, 0x4F, 0x18])
        self.assertEqual(code[asked + 1].args[0][1].code, 0x38)

    def test_when_takes_one_kind_of_test(self):
        for branch in ({"actions": []}, {"ask": "Go?", "if": WAR_WON, "actions": []}):
            with self.assertRaises(ValueError):
                build("sl", triggers=[{"rect": [5, 5, 2, 2], "actions": [{"when": branch}]}])

    def test_the_stock_arena_and_its_way_out_wait_for_the_war(self):
        hooks = MAPS["draj-market.json"]["hooks"]
        stock, scripts = build("sl", hooks=hooks, flags=MAPS["draj-market.json"]["flags"])
        for script in (2, 3):
            self.assertGreater(len(scripts["GPL ", script]), len(stock.scripts["GPL ", script]))
            self.assertIn(("var", 0x8D, 138), [v for op in ops(scripts, script) if op.code == 0x18
                                               and op.args[0][0] == "expr" for v in op.args[0][1]])

    def test_the_serf_is_no_part_of_the_map_itself(self):
        # He is put there on the way in, so a save made in the village before the war meets him too.
        stock = areas.Stock(GAMES["sl"], "sl")
        layout = json.loads(json.dumps(MAPS["draj-teaquetzl.json"]))
        imports = areaart.Imports(stock)
        region, _ = stock.build(layout, borrowed=imports)
        before = stock.region(11)["ETAB", 11]
        areastory.compile_story(imports, region, dict(stock.scripts))
        self.assertEqual(len(region["ETAB", 11]), len(before))


if __name__ == "__main__":
    unittest.main()
