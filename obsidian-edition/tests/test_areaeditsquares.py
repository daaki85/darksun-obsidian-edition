"""Squares chosen by a click on the map, in place of a column and a row typed in."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import areaeditpages, areaeditsquares, areaeditstory, areas  # noqa: E402
from tests.test_areaeditor import COPY, GAMES  # noqa: E402


class Lines(unittest.TestCase):
    def test_the_squares_of_a_line(self):
        for row, area, kind, given, at, after in (
                ("walk 10 12", 62, "square", [[10, 12]], [[5, 6]], "walk 5 6"),
                ("  open", 62, "square", [], [[5, 6]], "  open 5 6"),
                ("move 42 10 10", 42, "square", [[10, 10]], [[5, 6]], "move 42 5 6"),
                ("move", 62, "square", [], [[5, 6]], "move 62 5 6"),
                ("send Old guards to 41 5 5", 41, "square", [[5, 5]], [[7, 8]], "send Old guards to 41 7 8"),
                ("send Old guards", 62, "square", [], [[7, 8]], "send Old guards to 62 7 8"),
                ("spawn Gang at 1 2, 3 4 as foe", 62, "squares", [[1, 2], [3, 4]], [[5, 6], [7, 8]], "spawn Gang at 5 6, 7 8 as foe"),
                ("spawn Gang", 62, "squares", [], [[5, 6]], "spawn Gang at 5 6")):
            *found, line = areaeditsquares.in_line(row, 62)
            self.assertEqual(found, [area, kind, given], row)
            self.assertEqual(line(at), after)
            areaeditstory.parse(after, False)
        for row in "", "message Go to 5 6", "Line Hello":
            self.assertIsNone(areaeditsquares.in_line(row, 62))


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Clicks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {game: areas.Stock(folder, game, GAMES["wotr" if game == "sl" else "sl"]) for game, folder in GAMES.items()}

    def story(self, game, page, **layout):
        import tkinter as tk
        from dsloader import editor
        self.doCleanups()  # (one window at a time: pictures belong to the first)
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        main = editor.Editor(root)
        source, area = COPY[game]
        main.start(self.stocks[game], {"game": game, "source": source, "area": area, "version": 1})
        main.layout.update(layout)
        return areaeditstory.StoryDialog(main, editor.ERRORS, page)

    def picking(self, page, *strokes, done=True):
        """Draw STROKES, pairs of squares, in the window the next button opens."""
        def wait(window):
            picking, = (p for p in opened if p.window is window)
            for first, last in strokes:
                spots = [type("Event", (), {"x": x*16 + 8 - picking.map.canvasx(0), "y": y*16 + 8 - picking.map.canvasy(0)}) for x, y in (first, last)]
                picking.press(spots[0])
                picking.drag(spots[1])
                picking.release(spots[1])
            picking.done() if done else window.destroy()
        opened, start = [], areaeditsquares.Picking.__init__

        def watched(picking, *args, **more):
            start(picking, *args, **more)
            opened.append(picking)
        for part in (patch.object(areaeditsquares.Picking, "__init__", watched), patch.object(page.window, "wait_window", wait)):
            part.start()
            self.addCleanup(part.stop)
        return opened

    def button(self, page, label, nth=0):
        import tkinter as tk
        found = [page.body]
        for widget in found:
            found += widget.winfo_children()
        [b for b in found if isinstance(b, tk.Button) and b["text"] == label][nth].invoke()

    def test_the_pages_boxes(self):
        for game in GAMES:
            with self.subTest(game, page="This map"):
                page = self.story(game, "This map", arrivals=[[14, 94], [20, 20]])
                self.picking(page, ((14, 94), (14, 94)), ((30, 40), (30, 40)))
                self.button(page, "On the map")
                page.kept()
                self.assertEqual(page.data["arrivals"], [[20, 20], [30, 40]])
            with self.subTest(game, page="Triggers"):
                page = self.story(game, "Triggers", triggers=[areaeditstory.new_trigger([1, 2, 3, 4])])
                self.picking(page, ((12, 15), (10, 11)))
                self.button(page, "On the map")
                page.kept()
                self.assertEqual(page.data["triggers"][0]["rect"], [10, 11, 3, 5])
            with self.subTest(game, page="Nightfall"):
                page = self.story(game, "Nightfall", flags={"Dark": {"number": 1, "bit": 0}},
                                  dusk={"flag": "Dark", "night": {"hour": [18, 6]}, "lanes": [[10, 10, 2, 1]]})
                self.picking(page, ((40, 40), (43, 41)))
                self.button(page, "On the map")
                self.assertEqual(areaeditpages.lanes(next(box for box in page.typed() if hasattr(box, "mark_set")).get("1.0", "end")),
                                 [[10, 10, 2, 1], [40, 40, 4, 2]])

    def test_cancel_changes_nothing(self):
        page = self.story("sl", "This map", arrivals=[[14, 94]])
        self.picking(page, ((30, 40), (30, 40)), done=False)
        self.button(page, "On the map")
        page.kept()
        self.assertEqual(page.data["arrivals"], [[14, 94]])

    def test_a_scripts_line(self):
        page = self.story("sl", "Triggers", triggers=[{"rect": [1, 2, 3, 4], "actions": [{"open": [5, 5]}]}])
        opened = self.picking(page, ((30, 40), (30, 40)))
        text = next(box for box in page.typed() if hasattr(box, "mark_set"))
        text.mark_set("insert", "1.0")
        self.button(page, "Square on the map")
        self.assertEqual(text.get("1.0", "1.end"), "open 30 40")
        self.assertEqual(opened[0].start(None, True), (30, 40))
        with patch.object(areaeditstory.areaeditmaps, "pick", return_value=42):
            self.button(page, "Move to a map")
        self.assertEqual(text.get("2.0", "2.end"), "move 42 30 40")
        text.insert("insert lineend", "\n")
        self.button(page, "Square on the map")  # (an empty line has none: nothing opens)
        self.assertEqual(len(opened), 2)


if __name__ == "__main__":
    unittest.main()
