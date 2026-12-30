"""The way into Draj once the war is won: the game's own yes/no numbers, questions, and the maps that use them."""
import json
import os
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areas, areastory, areaeditstory, dataitems, gff, islesart, launch  # noqa: E402
from tests.test_areahooks import GAMES, build, ops  # noqa: E402
from tests.test_draj_arena import arena  # noqa: E402

DRAJ = Path(__file__).resolve().parents[1] / "areas" / "sl"
MAPS = {path.name: json.loads(path.read_text(encoding="utf-8")) for path in DRAJ.glob("draj-*.json")}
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

    def test_a_voice_keeps_its_face_by_name_or_number(self):
        for face in ("tectuktitlay", 32):
            node = {"actions": [{"voice": {"face": face, "text": "Visitors! Come in."}}]}
            self.assertEqual(areaeditstory.parse("\n".join(areaeditstory.instructions(node)), False), node)


class Maps(unittest.TestCase):
    def test_they_all_ship_together(self):
        for name, layout in MAPS.items():
            # (the villa's master is the Isles patriarch's brother, and asks what the party found there; his bones are
            # in the maze)
            isles = {"merchants-isle.json", "fear-maze.json"} if name == "draj-villa.json" else set()
            self.assertEqual({name, *layout["requires"]}, set(MAPS) | isles, name)

    def test_nothing_opens_before_the_war_is_won(self):
        # The maps themselves can only be reached by the pipe. What stands on the game's own maps asks first.
        self.assertTrue(all(t["if"] == WAR_WON for t in MAPS["draj-sewers.json"]["triggers"]))
        serf, *freed = MAPS["draj-teaquetzl.json"]["encounter"]
        self.assertEqual(serf["if"], WAR_WON)
        self.assertTrue(all("Folk come" in place["if"] for place in freed))  # (the serf has gone home, or he is dead)
        # (one hook only notes whether Kurzak still lives, which the game's own script lets nobody ask later)
        hooks = [h for name in ("draj-arena.json", "draj-pens.json") for h in MAPS[name]["hooks"]]
        # (and one brings the crowd in for the slaves' bouts, which the game's own arena holds until then)
        after = [h for h in hooks if WAR_WON in (h["if"] if isinstance(h.get("if"), list) else [h.get("if")])]
        self.assertEqual([(h["before"], h.get("unless")) for h in hooks if h not in after], [(1, WAR_WON), (0x498, None)])
        self.assertTrue(all(WAR_WON in (e["if"] if isinstance(e["if"], list) else [e["if"]])
                            for e in MAPS["draj-pens.json"]["encounter"]))
        self.assertTrue(all(s["if"] == WAR_WON for s in MAPS["draj-pens.json"]["shifts"]))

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
        self.assertIn(("var", 0x8D, 138), code[3].args[0][1])  # (code[1]: no fight on)
        asked = next(i for i, op in enumerate(code) if op.args and op.args[-1][0] == "str"
                     and op.args[-1][1].strip() == "Do you go up?")
        self.assertEqual([op.code for op in code[asked:asked + 9]], [0x4F, 0x16, 0x4F] + 5 * [0x6A] + [0x18])
        self.assertEqual(code[asked + 1].args[0][1].code, 0x38)

    def test_a_question_comes_once_a_visit(self):
        """The game runs a box at every square of it, so the market's grate asked again a step after a No (issue 2007).
        The question empties its box and lays boxes round it that fill it again; none of them hides another trigger."""
        for game in GAMES:
            if not GAMES[game]:
                continue
            ask = [{"when": {"ask": "Do you go up?", "actions": [{"set": "Told"}]}}]
            triggers = [{"rect": [5, 5, 3, 2], "actions": ask}, {"rect": [8, 6, 2, 2], "actions": [{"message": "Hm."}]}]
            stock, scripts = build(game, triggers=triggers)
            number = lambda n: [v for _, v in n]
            new = {n: [number(op.args) for op in ops(scripts, n) if op.code == 0x6A] for kind, n in scripts
                   if kind == "GPL " and (kind, n) not in stock.scripts}
            (asks, laid), (again, whole) = sorted(((n, boxes) for n, boxes in new.items() if boxes), key=lambda e: -len(e[1]))
            self.assertEqual(whole, [[5, 5, 3, 2, 1, asks, 0]])
            self.assertEqual(laid[0], [5, 5, 0, 0, 1, again, 0])
            self.assertTrue(all(box[4:] == [1, again, 0] for box in laid))
            squares = [(x + i, y + j) for x, y, w, h, *_ in laid for i in range(w) for j in range(h)]
            ring = {(c, r) for c in range(4, 9) for r in range(4, 8)} - {(c, r) for c in (5, 6, 7) for r in (5, 6)}
            self.assertEqual(len(squares), len(set(squares)))
            self.assertEqual(set(squares), ring - {(8, 6), (8, 7)})  # (the other trigger's)

    def test_a_question_that_a_no_answers_is_as_it_was(self):
        """One whose No does something, or on a single square, lays no boxes: that No ends it, or the step does."""
        ask = {"ask": "Do you run?", "actions": [{"set": "Told"}]}
        for rect, node in (([5, 5, 3, 2], {**ask, "else": [{"set": "Told"}]}), ([5, 5, 1, 1], ask)):
            self.assertFalse(areastory.asks_again({"rect": rect, "actions": [{"when": node}]}))
        self.assertTrue(areastory.asks_again({"rect": [5, 5, 3, 2], "actions": [{"when": {**ask, "else": [{"when": ask}]}}]}))

    def test_when_takes_one_kind_of_test(self):
        for branch in ({"actions": []}, {"ask": "Go?", "if": WAR_WON, "actions": []}):
            with self.assertRaises(ValueError):
                build("sl", triggers=[{"rect": [5, 5, 2, 2], "actions": [{"when": branch}]}])

    def test_the_stock_arena_and_its_way_out_wait_for_the_war(self):
        # (the arena's own: the bouts, the west door, the old Announcer's talk, and the corridor up from the pens)
        stock, scripts = arena()
        for script in (2, 3, 4, 137):
            self.waits_for_the_war(stock, scripts, script)

    def waits_for_the_war(self, stock, scripts, script):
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

    def test_a_start_takes_them_all_in(self):
        """The Loader's own start on the real files, with these beside the maps it ships: its patches fill the arena's
        script (GPL 2) almost to the engine's limit, and once that left out all seven (2026-12-22)."""
        with tempfile.TemporaryDirectory() as tmp:
            layouts, dos = Path(tmp, "areas"), Path(tmp, "dos")
            shutil.copytree(areas.LAYOUTS, layouts)
            dos.mkdir()
            for path in DRAJ.glob("draj-*.json"):
                shutil.copy(path, layouts / "sl")
            self.addCleanup(areas.LEFT_OUT.clear)
            with mock.patch.object(areas, "LAYOUTS", layouts), mock.patch.object(launch, "DOS_DIR", str(dos)):
                self.assertIsNone(launch.prepare_patched_game(GAMES["sl"], {}))
            self.assertEqual(areas.LEFT_OUT, [])
            for layout in MAPS.values():
                self.assertTrue((dos / f"RGN{layout['area']:02X}.GFF").exists(), layout["name"])
            # The archive's shelf and the king's bowl, redrawn in the arena's colors, keep names of their own in the Look box.
            objects = gff.read_gff((dos / "SEGOBJEX.GFF").read_bytes())
            entities = gff.read_gff((dos / "RGN30.GFF").read_bytes())["ETAB", 48]
            placed = {struct.unpack_from("<HH", entities, at): -struct.unpack_from("<h", entities, at+6)[0]
                      for at in range(0, len(entities) - 7, 8)}
            for actor in MAPS["draj-pyramid.json"]["actors"]:
                x, y, scenery = actor["at"]
                if "switch" in actor and scenery in (9565, 1309):
                    names = [r.number for r in dataitems.records(objects["RDFF", placed[x, y]])[0] if r.kind == dataitems.NAME]
                    self.assertEqual(names, [islesart.LOOKS[scenery]])


if __name__ == "__main__":
    unittest.main()
