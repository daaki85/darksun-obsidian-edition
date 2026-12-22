"""The area editor's window: a map maker's work kept through odd orders of clicks, in both games."""
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areacoast, areas

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
COPY = {"sl": (2, 12), "wotr": (50, 53)}  # a map with people on it, and a free number


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Window(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {game: areas.Stock(folder, game, GAMES["wotr" if game == "sl" else "sl"])
                      for game, folder in GAMES.items()}

    root = None

    def close(self):
        if self.root:
            self.root.destroy()
        self.root = None

    def open(self, game, path=None, **more):
        import tkinter as tk
        from dsloader import editor
        self.close()  # (Pillow's pictures go to the first window there is)
        try:
            root = self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(self.close)
        source, area = COPY[game]
        window = editor.Editor(root)
        window.start(self.stocks[game], {"game": game, "source": source, "area": area, "version": 1, **more}, path)
        root.update()
        return window

    def test_a_thing_below_a_drawn_rim_is_the_one_that_moves(self):
        from dsloader import editor
        window = self.open("wotr")
        window.switch("Objects")
        window.cliffs.use = areacoast.grounds(window.stock, window.layout)
        window.cliffs.lay([(40, 40), (60, 40), (60, 60), (40, 60)], editor.ERRORS)
        rims = window.layout["rims"]
        self.assertTrue(rims)
        below = max(row[1] for row in rims) * 16 + 40
        index = next(i for i, row in enumerate(window.placed) if row[1] > below and row[4] not in
                     window.borrowed.rims.values())
        others = window.placed[:index] + window.placed[index+1:]
        thing = window.placed[index]
        moved = (thing[0] - 1, *thing[1:])
        window.select(index)
        window.replace(list(moved))
        self.assertEqual(window.placed[window.selected], moved)
        self.assertEqual(window.placed[:index] + window.placed[index+1:], others)
        window.delete()
        self.assertEqual(window.placed, others)

    def person(self, window):
        """Select someone on the map."""
        from dsloader import dataitems
        objects = window.stock.objects
        window.switch("Objects")
        window.select(next(i for i, row in enumerate(window.placed) if ("RDFF", abs(row[4])) in objects and
                           dataitems.records(objects["RDFF", abs(row[4])])[0][0].kind == 2))

    def scripts(self, window):
        from dsloader import areaeditstory, editor
        return areaeditstory.StoryDialog(window, editor.ERRORS)

    def press(self, dialog, label):
        import tkinter as tk
        todo = [dialog]
        while todo:
            widget = todo.pop(0)
            if isinstance(widget, tk.Button) and widget["text"] == label:
                return widget.invoke()
            todo.extend(widget.winfo_children())
        self.fail(f"No button {label}")

    def test_the_map_waits_while_a_dialog_is_up(self):
        import tkinter as tk
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game, tiles=[[1, 1, COPY[game][0], 5]])
                window.before()
                window.layout["tiles"].append([2, 1, COPY[game][0], 5])
                window.commit()
                self.person(window)
                page = self.scripts(window)
                self.press(page.window, "Peaceful")
                self.press(page.window, "Sheet")
                sheet, = (w for w in page.window.winfo_children() if isinstance(w, tk.Toplevel))
                self.assertEqual(str(window.root.tk.call("grab", "current", ".")), str(sheet))
                sheet.destroy()  # (as Escape and the close button do)
                self.assertEqual(str(window.root.tk.call("grab", "current", ".")), str(page.window))
                layout = copy.deepcopy(window.layout)
                with patch.object(window, "save") as save, patch.object(window.root, "bell"), \
                        patch.object(window, "discard", return_value=True):
                    window.map.focus_force()
                    for key in ("<Control-z>", "<Control-s>"):
                        window.map.event_generate(key)
                    window.root.tk.call(window.root.protocol("WM_DELETE_WINDOW"))
                    self.assertTrue(page.window.winfo_exists())
                    save.assert_not_called()
                self.assertEqual(window.layout, layout)
                page.window.destroy()
                window.map.focus_force()
                window.map.event_generate("<Control-z>")
                self.assertNotEqual(window.layout, layout)


if __name__ == "__main__":
    unittest.main()
