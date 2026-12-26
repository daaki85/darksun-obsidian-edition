"""The editor's faces and sounds, a search's boxes and the festival test."""
import io
import tkinter as tk
import unittest
import wave

from tests.test_areahooks import GAMES
from dsloader import areaeditmedia, areaeditpages, areaeditstory, areas, areasounds, areastory, festivals, sounds


def stocks():
    for game, folder in GAMES.items():
        yield game, areas.Stock(folder, game)


class Festival(unittest.TestCase):
    def test_text(self):
        for test in ({"festival": "any"}, {"festival": "Highest Sun"}):
            self.assertEqual(areaeditstory.parse_test(areaeditstory.test_text(test)), test)


class Search(unittest.TestCase):
    def test_boxes_keep_what_was_there(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        self.addCleanup(root.destroy)

        class Menu:
            label = staticmethod(lambda parent, text: tk.Label(parent, text=text))
            entry = staticmethod(lambda parent, width: tk.Entry(parent, width=width))

        class Dialog:
            menu, body = Menu, root

            @staticmethod
            def row():
                frame = tk.Frame(root)
                frame.pack()
                return frame
        full = {"trap": True, "skill_xp": 250, "key_xp": 100, "pick": "It is locked.", "closed": "It is empty."}
        for node in ({}, dict(full)):
            before = dict(node)
            areaeditpages.search_fields(Dialog, node)()
            self.assertEqual({k: v for k, v in node.items() if v not in (None, "")}, before)


@unittest.skipUnless(all(GAMES.values()), "needs the games' files")
class Games(unittest.TestCase):
    def test_sounds(self):
        for game, stock in stocks():
            with self.subTest(game):
                rows = {n: (length, heard, chunk) for n, length, heard, chunk in areaeditmedia.sound_rows(stock)}
                hide = sounds.RAV_HIDE_SOUND if game == "wotr" else sounds.HIDE_SOUND
                self.assertIn("Someone hides", rows[hide][1])
                self.assertGreater(len(rows), 60)
                self.assertGreater(sum(heard != "In no script or spell" for _, heard, _ in rows.values()), len(rows) // 3)
                for length, _, chunk in rows.values():
                    with wave.open(io.BytesIO(areasounds.wav(chunk))) as f:
                        self.assertAlmostEqual(f.getnframes() / f.getframerate(), length, places=2)

    def test_faces(self):
        for game, stock in stocks():
            with self.subTest(game):
                rows = areaeditmedia.face_rows(stock)
                self.assertEqual(len({name for name, _, _ in rows}), len(rows))
                self.assertIn("captain", [name for name, _, _ in rows])
                for name, _, chunk in rows:
                    self.assertGreater(areaeditmedia.face_picture(stock, chunk).width, 30, name)

    def test_festival(self):
        for game, stock in stocks():
            with self.subTest(game):
                story = areastory.Story.__new__(areastory.Story)
                story.stock, story.rav = stock, game == "wotr"
                day = ("var", 0x87, festivals.NUMBER[game == "wotr"])
                self.assertIn(day, story.predicate({"festival": "dessalia"}, False))
                self.assertIn(day, story.predicate({"festival": "any"}, False))
                with self.assertRaises(ValueError):
                    story.predicate({"festival": "Tuesday"}, False)


if __name__ == "__main__":
    unittest.main()
