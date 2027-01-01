"""A blank map: one of the games' maps with its plain ground alone, from New map's Start blank."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import areaart, areablank, areacheck, areacoast, areapiece, arearecast, areas, areastory, art  # noqa: E402
from tests.test_areaeditor import COPY, GAMES  # noqa: E402


class Fill(unittest.TestCase):
    def test_rows_repeat_from_the_top_left(self):
        ground = areas.filled({"fill": [[1, 2], [3, 4, 5]]})
        self.assertEqual(len(ground), areas.COLS * areas.ROWS)
        self.assertEqual(tuple(ground[:5]), (1, 2, 1, 2, 1))
        self.assertEqual(tuple(ground[areas.COLS:areas.COLS+5]), (3, 4, 5, 3, 4))
        self.assertEqual(set(areas.filled({"fill": 7})), {7})
        for wrong in [], [[]], [1, 2], [[0]], [[256]]:
            with self.assertRaises(ValueError):
                areas.filled({"fill": wrong})


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Blank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {game: areas.Stock(folder, game, GAMES["wotr" if game == "sl" else "sl"]) for game, folder in GAMES.items()}

    def test_every_map_gives_a_blank_one(self):
        for game, stock in self.stocks.items():
            for source in sorted(set(areas.SLOTS[game]) - set(areas.FREE[game])):
                if not os.path.isfile(os.path.join(stock.folder, stock.filename(source))):
                    continue
                with self.subTest(game, source=source):
                    layout = areablank.layout(stock, source, COPY[game][1])
                    self.assertEqual(layout["fill"], areablank.plain(stock, source))
                    region, _ = stock.build(layout)
                    area = layout["area"]
                    self.assertFalse(region["ETAB", area])
                    self.assertFalse(any(region["GMAP", area]))
                    self.assertLessEqual(len(set(region[stock.ground, area])), 12)

    def test_it_builds_with_a_person_on_it(self):
        for game, stock in self.stocks.items():
            with self.subTest(game):
                who = 73 if game == "sl" else 90
                layout = areablank.layout(stock, *COPY[game])
                layout["objects"].append([None, [808, 808, 0, 0, -who]])
                layout["actors"] = [{"at": [808, 808, who], "mood": "talk", "talk": [{"text": "Hello."}]}]
                imports, scripts = areaart.Imports(stock), dict(stock.scripts)
                region, _ = stock.build(layout, borrowed=imports)
                areas.doorway(scripts, layout)
                areastory.compile_story(imports, region, scripts)
                self.assertEqual(len(region["ETAB", layout["area"]]), areas.OBJECT.size)
                self.assertTrue(areapiece.designs(stock, layout))
                self.assertEqual(len(areacoast.shown(stock, layout)), areas.COLS * areas.ROWS)
                self.assertTrue(any("bare map" in str(row) for row in areacheck.check(stock, layout, region)))

    def test_cliffs_stand_on_its_ground(self):
        """The Silt Sea's cliffs have silt painted at their feet: on a blank map its plain ground shows there."""
        stock, low = self.stocks["sl"], set(arearecast.kit(areacoast.KIT)["low"])
        layout = areablank.layout(stock, 5, COPY["sl"][1])
        hill = [(x, y) for y in range(30, 50) for x in range(30, 60)]
        drawn = areacoast.draw(stock, layout, "ground", hill).layout
        region, _ = stock.build(drawn)
        for tile in set(region[stock.ground, drawn["area"]]):
            self.assertFalse(low & {c for row in art.decode_frame(region["TILE", tile])[2] for c in row}, tile)
        # Silt painted there counts as high ground until it is picked as the low.
        layout["tiles"] = [[x, y, 5, 1] for y in range(20, 60) for x in range(20, 70)]
        with self.assertRaisesRegex(ValueError, "pick the low ground"):
            areacoast.draw(stock, layout, "ground", hill)
        use = areacoast.grounds(stock, layout)._replace(low=[[5, 1]] * 4)
        self.assertTrue(areacoast.draw(stock, layout, "ground", hill, use).squares)

    def test_walls_can_be_drawn_on_it(self):
        from dsloader import areawalls
        for game, source in ("sl", 2), ("wotr", 65):
            with self.subTest(game):
                stock = self.stocks[game]
                layout = areablank.layout(stock, source, COPY[game][1])
                for shape, points in ("home", [(10, 10), (24, 24)]), ("door", [(15, 25), (17, 26)]):
                    layout = areawalls.draw(stock, layout, shape, points).layout
                region, _ = stock.build(layout)
                grid, ground = region["GMAP", layout["area"]], region[stock.ground, layout["area"]]
                self.assertTrue(all(grid[areas.square(16, y)] < 64 for y in range(20, 30)))  # in by the door
                self.assertGreaterEqual(grid[areas.square(10, 16)], 64)
                self.assertEqual(grid[areas.square(60, 60)], 0)
                self.assertEqual(ground[areas.square(60, 60)], layout["fill"][0][0])

    def test_new_map_asks_which_way_to_start(self):
        import tkinter as tk
        from dsloader import areaeditmaps, editor
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        main, stock = editor.Editor(root), self.stocks["sl"]
        main.start(stock, {"game": "sl", "source": 5, "area": 5, "version": 1})

        def press(window, words):
            todo = [window]
            for widget in todo:
                todo += widget.winfo_children()
            next(w for w in todo if isinstance(w, tk.Button) and w["text"] == words).invoke()
        for words, blank in ("Choose", False), ("Start blank", True):
            with self.subTest(words), patch.object(root, "wait_window", lambda window, words=words: press(window, words)), \
                    patch.object(editor.Editor, "free_areas") as asked:
                main.open_area(True)
            asked.assert_called_once_with(5, blank)
        with patch.object(root, "wait_window", lambda window: press(window, "Choose")):
            self.assertEqual(areaeditmaps.pick(main.menu, root, stock, "Map", "Which?", [5], 5, editor.ERRORS), 5)
        main.free_areas(5, True)
        press(root.winfo_children()[-1], "Create")
        self.assertTrue(main.layout["open"])
        self.assertFalse(main.placed)
        main.undo()


if __name__ == "__main__":
    unittest.main()
