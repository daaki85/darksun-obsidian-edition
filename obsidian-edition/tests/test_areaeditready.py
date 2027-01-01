"""Ready-made people and chests: what each makes is a map both games' builders take, with nothing left to add by hand."""
import copy
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import areaart, areaeditready, areaeditstory, areaquests, areas, areastory, dataitems  # noqa: E402
from tests.test_areaeditor import COPY, GAMES  # noqa: E402

ITEM = {"sl": 1183, "wotr": 603}


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Made(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {game: areas.Stock(folder, game, GAMES["wotr" if game == "sl" else "sl"]) for game, folder in GAMES.items()}

    def open(self, game, kind):
        """The Placement page of somebody, with another one in a group of foes."""
        import tkinter as tk
        from dsloader import editor
        self.doCleanups()
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        main = editor.Editor(root)
        stock, (source, area) = self.stocks[game], COPY[game]
        main.start(stock, {"game": game, "source": source, "area": area, "version": 1})
        main.switch("Objects")
        found = [i for i, row in enumerate(main.placed) if ("RDFF", abs(row[4])) in stock.objects and
                 dataitems.records(stock.objects["RDFF", abs(row[4])])[0][0].kind == kind]
        people = [i for i, row in enumerate(main.placed) if ("RDFF", abs(row[4])) in stock.objects and
                  dataitems.records(stock.objects["RDFF", abs(row[4])])[0][0].kind == 2]
        other = next(i for i in people if i != found[0])
        main.select(found[0])
        main.layout["actors"] = [{"at": areas.anchor(main.placed[other], main.borrowed.refs), "mood": "hostile", "group": "Raiders"}]
        return areaeditstory.StoryDialog(main, editor.ERRORS)

    def ready(self, page, title, **values):
        """Choose TITLE in the window and press Make it."""
        import tkinter as tk
        opened = []
        start = areaeditready.Ready.__init__
        with patch.object(areaeditready.Ready, "__init__", lambda ready, *a: opened.append(ready) or start(ready, *a)):
            todo = [page.body]
            for widget in todo:
                todo += widget.winfo_children()
            next(b for b in todo if isinstance(b, tk.Button) and b["text"] == "Ready-made").invoke()
        window, = opened
        window.names.selection_clear(0, "end")
        window.names.selection_set([kind.title for kind in window.kinds].index(title))
        window.choose()
        for key, value in values.items():
            field = window.form.fields[key]
            if hasattr(field, "set"):
                field.set(value)
            else:
                entry = getattr(field, "entry", field)
                entry.delete(0, "end")
                entry.insert(0, value)
        window.fill()
        return window

    def built(self, page):
        """Build the map as Apply does."""
        data = copy.deepcopy(page.data)  # (the build adds counters of its own)
        borrowed = areaart.Imports(page.stock)
        region, _ = page.stock.build(data, borrowed=borrowed)
        chunks = dict(page.stock.scripts)
        areas.doorway(chunks, data)
        areastory.compile_story(borrowed, region, chunks, page.taken)

    def test_each_one_builds_in_both_games(self):
        for game in GAMES:
            for kind in areaeditready.KINDS:
                with self.subTest(game, kind=kind.title):
                    page = self.open(game, kind.of)
                    values = {"item": ITEM[game], "group": "Raiders", "box": "20 20 3 2", "lock": "with a new key", "trap": "Yes", "reward": ITEM[game]}
                    keys = {key for key, *_ in kind.fields}
                    if kind.title == "Lies in ambush":
                        del values["group"]
                    window = self.ready(page, kind.title, **{k: v for k, v in values.items() if k in keys})
                    with patch.object(areaeditready.messagebox, "showerror", side_effect=lambda *a, **k: self.fail(a[1])):
                        window.make()
                    self.built(page)
                    self.assertFalse(window.window.winfo_exists())
                    if kind.title.startswith("Wants"):
                        made, = areaquests.compiled(page.data)
                        self.assertTrue(made.told and made.ended and made.name)
                    page.undo()
                    self.assertEqual([a.get("group") for a in page.data["actors"]], ["Raiders"])
                    self.assertFalse(page.data.get("quests") or page.data.get("triggers") or page.data.get("items"))

    def test_the_journal_says_who_and_the_villager(self):
        page = self.open("sl", 2)
        number = abs(page.editor.placed[page.editor.selected][4])
        for name, said in ("Villager", "the villager"), ("Arant", "Arant"), ("Silt Runner", "the silt runner"):
            with patch.dict(page.stock.names, {number: name}):
                self.assertEqual(areaeditready.called(page, {}), said)
        self.assertEqual(areaeditready.called(page, {"sheet": {"name": "Hadrak"}}), "Hadrak")

    def test_the_words_follow_the_boxes_until_changed(self):
        page = self.open("sl", 2)
        window = self.ready(page, "Wants an item brought back", item=1183)
        fields = window.form.fields
        self.assertEqual(fields["waiting"].get(), "Did you find my axe?")
        self.assertEqual(fields["thanks"].get(), "You found my axe! Here are 50 ceramic pieces.")
        fields["waiting"].delete(0, "end")
        fields["waiting"].insert(0, "Well?")
        fields["money"].delete(0, "end")
        fields["money"].insert(0, "0")
        window.fill()
        self.assertEqual((fields["waiting"].get(), fields["thanks"].get()), ("Well?", "You found my axe!"))

    def test_the_talk_goes_as_it_should(self):
        page = self.open("sl", 2)
        self.ready(page, "Wants a group beaten", group="Raiders").make()
        talk = areastory.numbered(next(a for a in page.data["actors"] if a.get("mood") == "talk")["talk"])
        self.assertEqual(areastory.reachable(talk), set(range(1, len(talk) + 1)))
        self.assertEqual(list(areastory.greetings(talk)), [1, 2, 3])
        for line in talk:
            for answer in line.get("answers", []):
                self.assertLessEqual(len(answer["text"]), 48)
                self.assertEqual(answer["text"].startswith("  "), "next" in answer)


if __name__ == "__main__":
    unittest.main()
