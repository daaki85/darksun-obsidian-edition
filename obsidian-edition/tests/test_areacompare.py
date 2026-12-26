"""The editor's Compare window and the bar that shows how full the story memory is."""
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dsloader import areas, areastory
from test_areawalls import SL, WOTR, field


@unittest.skipUnless(SL and WOTR, "needs both games")
class Games(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = areas.Stock(SL, "sl", WOTR), areas.Stock(WOTR, "wotr", SL)

    def test_story_memory(self):
        for stock in self.stocks:
            words = areastory.pool(stock)
            layout = {"flags": {"A": {"number": words[0], "bit": 0}, "B": {"number": words[0], "bit": 1}},
                      "counters": {"C": words[1]}}
            memory = areastory.memory(stock, layout, {words[2]: "other.json (D)", 1: "not in the pool"})
            places = areastory.places(stock)
            self.assertEqual(memory, (2, 1, len(places), 14))
            self.assertEqual(memory.free, len(places) - 3)

    def test_windows(self):
        try:
            import tkinter as tk
            root = tk.Tk()
        except (ImportError, RuntimeError) as error:
            self.skipTest(f"No Tk: {error}")
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        from dsloader.areaeditstory import StoryDialog
        from dsloader.editor import ERRORS, Editor
        for stock, theirs in zip(self.stocks, (-65, -33)):
            editor = Editor(root) if stock.game == "sl" else editor
            editor.start(stock, field(stock))
            window = editor.compare.show(ERRORS)
            rows = {what: (ours, their) for (what, ours), (_, their) in window.rows}
            self.assertEqual(rows["Open ground"][0], "100% of the map")
            self.assertEqual(rows["Different ground pictures"][0], "4")
            window.pick(theirs)
            self.assertEqual(editor.compare.area, theirs)
            window.size()
            window.update()
            window.sides[0].event_generate("<Button-1>", x=200, y=200)
            window.sides[0].event_generate("<B1-Motion>", x=100, y=150)
            window.update()
            self.assertEqual([side.canvasx(0) for side in window.sides], [100, 100])
            window.destroy()
            before = editor.layout
            dialog = StoryDialog(editor, ERRORS)
            texts = [dialog.gauge.itemcget(i, "text") for i in dialog.gauge.find_all() if dialog.gauge.type(i) == "text"]
            self.assertIn("This map 0", texts[0])
            dialog.window.destroy()
            self.assertIs(editor.layout, before)


if __name__ == "__main__":
    unittest.main()
