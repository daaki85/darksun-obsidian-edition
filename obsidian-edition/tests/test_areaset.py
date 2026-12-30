"""Check all maps: what one map's own check can't tell, on the players' real game files."""
import copy
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areacheck, areas, areaset, areastory

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


class Paths(unittest.TestCase):
    def test_every_way_through_a_when(self):
        actions = [{"set": "A"}, {"when": {"if": "A", "actions": [{"reveal": "X"}], "else": [{"reveal": "Y"}]}},
                   {"message": "B"}]
        self.assertEqual(areacheck.paths(actions), [
            [{"set": "A"}, {"reveal": "X"}, {"message": "B"}], [{"set": "A"}, {"reveal": "Y"}, {"message": "B"}]])
        self.assertFalse(list(areacheck.mistakes({"actions": actions})))

    def test_known_mistakes(self):
        twice = {"actions": [{"reveal": "X"}, {"when": {"if": "A", "actions": [{"reveal-ruler": "Y"}]}}]}
        self.assertIn("Two reveals", " ".join(areacheck.mistakes(twice)))
        self.assertFalse(list(areacheck.mistakes({"actions": [{"reveal": ["X", "Y"]}]})))
        druid = {"actions": [{"when": {"if": {"class": "Druid"}, "actions": [{"set": "A"}]}}]}
        self.assertFalse(list(areacheck.mistakes(druid)))
        self.assertIn("Use member", " ".join(areacheck.mistakes({**druid, "rect": [1, 1, 1, 1]})))
        self.assertIn("Use gone", " ".join(areacheck.mistakes({"if": {"dead": "X"}}, group_dead_counts=False)))


@unittest.skipUnless(SL and WOTR, "needs both games")
class Sets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {"sl": areas.Stock(SL, "sl", WOTR), "wotr": areas.Stock(WOTR, "wotr", SL)}

    def pair(self, game):
        """Two maps of GAME: one flag shared right, one read that nobody sets, moves right and wrong."""
        stock, source = self.stocks[game], 2 if game == "sl" else 50
        first, second = sorted(areas.FREE[game])[-2:]
        grid = stock.region(source)["GMAP", source]
        floor = next(i for i, v in enumerate(grid) if v == 0)
        wall = next(i for i, v in enumerate(grid) if v >= 192)
        self.open, self.shut = ([i % areas.COLS, i // areas.COLS] for i in (floor, wall))
        word = areastory.pool(stock)[-1]
        one = {"version": 1, "game": game, "source": source, "area": first, "name": "One",
               "flags": {"Seen": {"number": word, "bit": 0}, "Lost": {"number": word, "bit": 1}},
               "external": ["Seen", "Lost"], "requires": ["two.json"], "arrivals": [self.open],
               "triggers": [{"rect": [*self.open, 1, 1], "if": "Lost", "actions": [
                   {"set": "Seen"}, {"move": [second, *self.open]}]}]}
        two = {"version": 1, "game": game, "source": source, "area": second, "name": "Two",
               "shared": {"Seen": "one.json"}, "requires": ["one.json"], "arrivals": [self.open],
               "triggers": [{"rect": [*self.open, 1, 1], "if": "Seen", "actions": [
                   {"move": [first, *self.shut]}, {"move": [source, *self.shut]}]}]}
        return {"one.json": one, "two.json": two}

    def rows(self, game, layouts):
        return [row.text for row in areaset.check(self.stocks[game], layouts)]

    def test_flags_and_moves_between_maps(self):
        for game in self.stocks:
            with self.subTest(game):
                layouts = self.pair(game)
                before = copy.deepcopy(layouts), areas.LAYOUTS, list(areas.LEFT_OUT)
                rows = self.rows(game, layouts)
                self.assertEqual((layouts, areas.LAYOUTS, areas.LEFT_OUT), before)
                self.assertEqual(sum("Lost is tested, but no map ever sets it" in row for row in rows), 1, rows)
                self.assertEqual(sum("arrives on blocked ground" in row for row in rows), 2, rows)
                self.assertFalse([row for row in rows if "Seen" in row or "without" in row], rows)

    def test_a_bad_flag_keeps_the_report(self):
        for game in self.stocks:
            with self.subTest(game):
                layouts = self.pair(game)
                layouts["one.json"]["flags"]["Lost"]["bit"] = 16
                layouts["two.json"]["counters"] = {"Tally": areastory.pool(self.stocks[game])[0]}
                self.assertTrue(self.rows(game, layouts))
                self.assertEqual(areaset.words(self.stocks[game], layouts)[0], 2)

    def test_flags_or_counters_that_are_no_table_keep_the_report(self):
        """#1558: the tally stopped on them, so the window with the findings never opened."""
        for game in self.stocks:
            for table in ("flags", "counters"):
                with self.subTest(game, table=table):
                    layouts = self.pair(game)
                    layouts["two.json"]["counters"] = {"Tally": areastory.pool(self.stocks[game])[0]}
                    layouts["one.json" if table == "flags" else "two.json"][table] = []
                    self.assertTrue(any("Expected named flags and counters" in row for row in self.rows(game, layouts)))
                    self.assertEqual(areaset.words(self.stocks[game], layouts)[0], 1)

    def test_a_move_past_the_games_own_areas(self):
        """#1558: a number no map can have stopped the whole check."""
        for game in self.stocks:
            with self.subTest(game):
                layouts = self.pair(game)
                layouts["one.json"]["triggers"][0]["actions"][1]["move"][0] = 99
                rows = self.rows(game, layouts)
                self.assertEqual(sum("No map has this area number" in row for row in rows), 1, rows)
                self.assertEqual(sum("arrives on blocked ground" in row for row in rows), 2, rows)

    def test_a_map_left_out_and_a_move_to_nowhere(self):
        layouts = self.pair("sl")
        layouts["one.json"]["requires"] = []
        layouts["one.json"]["triggers"][0]["actions"].append({"move": [min(areas.FREE["sl"]), 5, 5]})
        layouts["two.json"]["flags"] = {"Clash": layouts["one.json"]["flags"]["Lost"]["number"]}
        rows = self.rows("sl", layouts)
        self.assertTrue(any("start without the area in two.json" in row for row in rows), rows)
        self.assertTrue(any("Add two.json to the maps this one requires" in row for row in rows), rows)
        self.assertTrue(any("No map has this area number" in row for row in rows), rows)

    def test_a_file_that_cant_be_read(self):
        """It is named, and the other maps are checked without it (#1938)."""
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            paths = {name: Path(folder, name) for name in ("cut.json", "good.json", "list.json", "odd.json")}
            for name, text in (("cut.json", '{"area":'), ("good.json", '{"area": 97}'), ("list.json", "[]"), ("odd.json", '{"area": "97"}')):
                paths[name].write_text(text)
            layouts, damaged = areaset.read(paths)
        self.assertEqual((list(layouts), sorted(damaged)), (["good.json"], ["cut.json", "list.json", "odd.json"]))
        rows = areaset.unread(damaged)
        self.assertEqual([row.file for row in rows], [*damaged, ""])
        self.assertIn("line 1 column 9", rows[0].text)
        self.assertIn("between maps may be wrong", rows[-1].text)
        self.assertEqual(areaset.unread({}), [])

    def test_the_isles_build_together(self):
        self.assertFalse(areaset.build(self.stocks["sl"], {
            name: areaset.json.loads(path.read_text()) for name, path in areaset.files("sl").items()}))

    def test_the_window_opens_the_map_of_a_finding(self):
        import tkinter as tk
        from dsloader import editor
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        window = editor.Editor(root)
        paths = areaset.files("sl")
        window.start(self.stocks["sl"], areaset.json.loads(paths["cliff.json"].read_text()), paths["cliff.json"])
        found = areaset.Row("far-sands.json", areacheck.Finding("Here", (60, 40)))
        with patch.object(areaset, "check", return_value=[found]):
            dialog = window.check_all()
        todo = [dialog]
        while todo:
            widget = todo.pop()
            if isinstance(widget, tk.Listbox):
                break
            todo.extend(widget.winfo_children())
        dialog.update()
        widget.event_generate("<ButtonRelease-1>", x=4, y=4)
        self.assertEqual(window.path, paths["far-sands.json"])
        self.assertTrue(window.map.find_withtag("finding"))


if __name__ == "__main__":
    unittest.main()
