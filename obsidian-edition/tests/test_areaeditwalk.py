"""Every box of every page of the area editor's Scripts window, typed in and left in each way there is: what was typed
is kept, or the player is told (#1705, #1731 to #1736). The pages come from the window itself, so a new one is walked
too, and the test fails until STATES opens it with its boxes."""
import copy
import itertools
import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaeditsteps, areaeditstory, areas, areastory, dataitems, editormenu  # noqa: E402
from tests.test_areaeditor import COPY, GAMES  # noqa: E402

SAVED = [(Path("east.json"), {"area": 200, "flags": {"Bridge": 1, "Gate": 2}}), (Path("west.json"), {"area": 201, "flags": {"Well": 3}})]
SAY = {"actions": [{"message": "Hello."}]}
TALK = [{"text": "Hello.", "answers": [{"text": "Goodbye."}]}]
RUN = {"group": "Gang", "every": True, "chance": 50, "visit": "Here"}
DUSK = {"flag": "Seen", "night": {"hour": [19, 6]}, "lanes": [[10, 10, 2, 1]]}
PERSON, THING = 2, 1  # the kinds of object a page is about

# (the tab, a page under it by its button, what the layout holds, who the actor at the picked spot is)
STATES = [
    ("Rest", None, {}, None),
    ("Rest", None, {"rest": {"chance": 20, "group": "Gang"}}, None),
    ("Rest", None, {"rest": {"allowed": False}}, None),
    ("This map", None, {}, None),
    ("This map", None, {"shared": {"Bridge": "east.json"}, "requires": ["east.json"], "arrivals": [[14, 94]]}, None),
    ("This map", None, {"requires": ["gone.json"]}, None),
    ("Visits", None, {}, None),
    ("Visits", None, {"encounter": {**RUN, "if": "Told"}}, None),
    ("Visits", None, {"encounter": [{**RUN, "pack": [[10, 10], [20, 20]]}]}, None),
    ("Visits", None, {"encounter": [{"group": "Gang", "chance": 50, "visit": "Here", "appeared": "Seen"}]}, None),
    ("Nightfall", None, {}, None),
    ("Nightfall", None, {"dusk": DUSK}, None),
    ("Nightfall", None, {"dusk": {**DUSK, "night": {"hour": [18, 6]}}}, None),
    ("Hours", None, {"shifts": [{"object": 500, "hours": [6, 18], "flag": "Seen", "left": "Hides"}]}, None),
    ("Hours", None, {"shifts": [{"object": [500], "if": "Told"}]}, None),
    ("Quests", None, {"quests": [{"name": "Hunt", "ended": "Done.", "done": ["Told"]}]}, None),
    ("Quest flags", None, {}, None),
    ("Items", None, {}, None),
    ("Items", None, {"items": {"pin": {"name": "Pin", "base": 1033}}}, None),
    ("Triggers", None, {}, None),
    ("Triggers", None, {"triggers": [{"rect": [10, 10, 2, 2], **SAY}]}, None),
    ("Original scenes", None, {"questions": [{"menu": 5, "beside": "Bye.", "question": "Why?", "answer": "So."}]}, None),
    ("Original scenes", None, {"hooks": [{"script": 5, "before": "Welcome", **SAY}]}, None),
    ("Read scripts", None, {}, None),
    *(("Placement", None, {}, (PERSON, {"mood": mood, "group": "Gang", **more})) for mood, more in (
        ("peaceful", {}), ("talk", {"talk": TALK}), ("hostile", {}), ("merchant", {"shop": [1033]}))),
    *(("Placement", None, {}, (THING, node)) for node in (
        {"use": SAY}, {"use": {"if": "Told", "actions": [{"xp": 5}], "pick": "Locked."}}, {"switch": SAY}, {"loot": [1033]})),
    *(("Placement", label, {}, (PERSON, {"mood": "peaceful", **more})) for event, label in areaeditstory.REACTIONS.items()
      for more in ({}, {event: {**SAY, "range": 7} if event == "sight" else SAY})),
    ("Placement", "Talk before the shop", {}, (PERSON, {"mood": "merchant", "shop": [1033]})),
    ("Placement", "Talk before the shop", {}, (PERSON, {"mood": "merchant", "shop": [1033], "talk": TALK}))]

ENTRY = ("17", "hour 20 5", "14 17", "12 12 3 3", "Told", "hp 65", "west.json", "")
TEXT = ("", "message Halt!", "if Seen", "12 12 3 3", "Line Halt!\nAnswer end Bye.")
# (these open a window of their own, or play a sound: the page stays as it is behind them)
OPENS = {"Sounds", "Move to a map", "Square on the map", "On the map", "Faces", "Find base", "Find picture", "Sheet", "Try the talk", "Hear it",
         "Set price"}


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Walk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tkinter as tk
        from tkinter import ttk
        from dsloader import editor
        cls.tk, cls.ttk, cls.editor = tk, ttk, editor
        cls.stocks = {game: areas.Stock(folder, game, GAMES["wotr" if game == "sl" else "sl"])
                      for game, folder in GAMES.items()}

    def setUp(self):
        self.said = []
        for kind, answer in ("showerror", None), ("askyesno", False):
            box = patch.object(areaeditstory.messagebox, kind, side_effect=lambda *a, answer=answer, **k:
                               self.said.append(a[1]) or answer)
            box.start()
            self.addCleanup(box.stop)
        # (the window's size and its memory bar have no part in this, and take most of the time)
        for part in (patch.object(areas, "saved_layouts", return_value=SAVED),
                     patch.object(areaeditstory.StoryDialog, "measure"), patch.object(editormenu.Page, "fit"),
                     patch.object(self.editor.Menu, "show")):
            part.start()
            self.addCleanup(part.stop)

    def windows(self, game):
        """Each of STATES as (its name, the window open on its page)."""
        try:
            root = self.tk.Tk()
        except self.tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        main = self.editor.Editor(root)
        stock, (source, area) = self.stocks[game], COPY[game]
        main.start(stock, {"game": game, "source": source, "area": area, "version": 1})
        main.switch("Objects")
        spots = {kind: next(i for i, row in enumerate(main.placed) if ("RDFF", abs(row[4])) in stock.objects and
                            dataitems.records(stock.objects["RDFF", abs(row[4])])[0][0].kind == kind)
                 for kind in (PERSON, THING)}
        taken = areastory.reservations(game, None)
        whole = areastory.free_counter(stock, taken, {})
        words = list(dict.fromkeys(word for word, _ in areastory.free_flags(stock, taken) if word != whole))
        plain = {**main.layout, "flags": {"Here": whole, **{
            name: {"number": word, "bit": 3} for name, word in zip(("Seen", "Told"), words)}},
            "counters": {"Hides": words[-1]}}
        for tab, button, holds, actor in STATES:
            main.layout = copy.deepcopy({**plain, **holds})
            main.selected = None
            if actor:
                kind, node = actor
                main.select(spots[kind])
                at = areas.anchor(main.placed[main.selected], main.borrowed.refs)
                main.layout["actors"] = [{"at": at, **copy.deepcopy(node)}]
            elif tab in ("Rest", "Visits", "Nightfall"):  # (someone in the group those pages name)
                at = areas.anchor(main.placed[spots[PERSON]], main.borrowed.refs)
                main.layout["actors"] = [{"at": at, "mood": "hostile", "group": "Gang"}]
            page = areaeditstory.StoryDialog(main, self.editor.ERRORS)
            self.press(page.window, tab)
            if button:
                self.press(page.window, button)
            self.assertEqual(self.said, [], (tab, button, holds))
            yield (tab, button, *holds, str(actor and actor[1])), page
            if page.window.winfo_exists():
                page.window.destroy()

    def widgets(self, parent, kind):
        found = [parent]
        for widget in found:
            found += widget.winfo_children()
        return [w for w in found if isinstance(w, kind)]

    def press(self, parent, label):
        next(b for b in self.widgets(parent, self.tk.Button) if b["text"] == label).invoke()

    def leave(self, page):
        self.press(page.window, "Nightfall" if page.shown[2] == page.tabs_by["Rest"] else "Rest")

    def again(self, page, data, shown):
        """The page as it opened, on DATA."""
        page.flush, page.data = None, copy.deepcopy(data)
        page.put_by.clear()
        page.switch(*shown)
        self.said.clear()

    def values(self, box):
        """What to try in BOX: all it offers, or words of the kinds the pages read."""
        if isinstance(box, self.tk.Checkbutton):
            return [not box.getboolean(box.getvar(str(box["variable"])))]
        if isinstance(box, self.ttk.Combobox):
            # (a list of names answers with the number a layout keeps)
            offers = [v for v in getattr(box, "rows", None) or map(str, box["values"]) if v != box.get()]
            return offers[:2] + offers[2:][-1:]
        return TEXT if isinstance(box, self.tk.Text) else ENTRY

    def put(self, box, words):
        if isinstance(box, self.tk.Checkbutton):
            box.invoke()
        elif isinstance(box, self.ttk.Combobox):
            box.set(words)
            box.event_generate("<<ComboboxSelected>>")
        else:
            start = "1.0" if isinstance(box, self.tk.Text) else 0
            box.delete(start, "end")
            box.insert(start, words)

    def look(self, page, which):
        """Set the lists that only choose what others offer, such as the map whose flags are listed."""
        for box in self.widgets(page.body, self.ttk.Combobox):
            if hasattr(box, "only_finds"):
                self.put(box, box["values"][which])

    def lost(self, page, typed, shown):
        """Those of TYPED, {the box's place on the page: words}, that the page doesn't show when it is opened again."""
        page.switch(*shown)
        boxes = [words.replace("message You search.", "") if isinstance(words, str) else words
                 for words in page.typed().values()]  # (what an empty search is given)
        return {n: words for n, words in typed.items()
                if n >= len(boxes) or areaeditstory.plain(boxes[n]) != areaeditstory.plain(words)}

    def each(self, game):
        for name, page in self.windows(game):
            page.tabs_by = {button["text"]: tab for tab, button in page.tabs.items()}
            self.tabs = set(page.tabs_by)
            yield name, page, copy.deepcopy(page.data), (page.shown[0], page.tab)

    def type(self, page, typed):
        """Write TYPED, {the box's place: words}, and change the lists beside them on the way."""
        self.look(page, 0)
        boxes = list(page.typed())
        for n, words in typed.items():
            self.put(boxes[n], words)
        self.look(page, -1)

    def left(self, page, typed, data, shown):
        """Type TYPED and go to another tab. True if it is all kept, False if the page stays and says why."""
        self.again(page, data, shown)
        self.type(page, typed)
        self.leave(page)
        if self.said:
            self.assertEqual(page.shown[0], shown[0], "The page said why it stays, and went")
            return False
        self.assertEqual(self.lost(page, typed, shown), {}, "Gone without a word")
        return True

    def offers(self, page, data, shown):
        """[(a box's place on the page, words it can be left with)], and those words that are refused."""
        self.again(page, data, shown)
        self.look(page, 0)
        tries = [(n, words) for n, box in enumerate(page.typed()) for words in self.values(box)
                 if areaeditstory.plain(words) != areaeditstory.plain(page.opened[box])]
        good, bad = {}, {}
        for n, words in tries:
            with self.subTest(box=n, words=words):
                (good if self.left(page, {n: words}, data, shown) else bad).setdefault(n, words)
        return good, bad

    def walk(self, game):
        walked = set()
        for name, page, data, shown in self.each(game):
            with self.subTest(game, page=name):
                with self.subTest("nothing typed"):
                    self.leave(page)
                    self.assertEqual(self.said, [])
                good, bad = self.offers(page, data, shown)
                self.again(page, data, shown)
                if page.typed():
                    walked.add(name[0])
                buttons = [b["text"] for b in self.widgets(page.body, self.tk.Button) if b["text"] not in OPENS]
                one = {**bad, **good}
                for a, b in itertools.combinations(one, 2):
                    if name[0] != "Items":  # (all of its boxes wait for one button)
                        with self.subTest("two boxes", typed={a: one[a], b: one[b]}):
                            self.left(page, {a: one[a], b: one[b]}, data, shown)
                for n, button in itertools.product(one, buttons):
                    with self.subTest("a button", box=n, words=one[n], button=button):
                        self.pressed(page, n, one[n], button, data, shown)
                for n, words in good.items():
                    if words in ("", "west.json") or "chance" in str(data.get("rest")):
                        continue  # (one box alone can't bring back what this took out, or a map there is no file of)
                    with self.subTest("changed and changed back", box=n, words=words):
                        self.back(page, n, words, data, shown)
                with self.subTest("nothing typed, closed"):
                    self.again(page, data, shown)
                    page.start = copy.deepcopy(data)
                    page.close()
                    self.assertEqual(self.said, [])
                    self.assertFalse(page.window.winfo_exists())
        return walked

    def pressed(self, page, n, words, button, data, shown):
        """A button that clears or replaces something: what was typed is on the page still, in the data or an Undo away."""
        self.again(page, data, shown)
        page.steps.clear()
        self.type(page, {n: words})
        for box in self.widgets(page.body, self.tk.Listbox):
            box.selection_set(0)
        self.press(page.body, button)
        if self.said:
            return
        wanted = set(areaeditstory.plain(words)) - {"line", "answer", "end", "message", "if"}  # (the data has its own words)
        places = [page.data, *(areaeditsteps.unpack(step) for step, _ in page.steps.past)]
        places = [areaeditstory.plain(re.sub(r'[][{}":]', " ", json.dumps(place))) for place in places]
        self.assertTrue(any(wanted <= set(place) for place in (*places, areaeditstory.plain(" ".join(map(str, page.typed().values()))))),
                        "Gone without a word")

    def back(self, page, n, words, data, shown):
        """What is changed, left, and changed back is no change: closing asks nothing."""
        self.again(page, data, shown)
        page.start = copy.deepcopy(page.data)
        was = list(page.typed().values())[n]
        self.type(page, {n: words})
        self.leave(page)
        self.assertTrue(page.differs())
        page.switch(*shown)
        self.type(page, {n: was})
        self.leave(page)
        self.assertEqual((self.said, page.differs()), ([], False))

    def every(self, game):
        walked = self.walk(game)
        self.assertEqual(walked, self.tabs - {"Read scripts"}, "A page isn't in STATES")  # (nothing is typed there)

    def test_every_box_of_every_page(self):
        self.every("sl")

    def test_every_box_of_every_page_in_the_sequel(self):
        self.every("wotr")


if __name__ == "__main__":
    unittest.main()
