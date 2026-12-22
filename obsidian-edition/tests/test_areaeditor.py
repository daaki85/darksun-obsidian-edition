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

    def open(self, game, path=None, **more):
        import tkinter as tk
        from dsloader import editor
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(lambda: root.children and root.destroy())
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


if __name__ == "__main__":
    unittest.main()
