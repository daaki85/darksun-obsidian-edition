"""The area editor's window: a map maker's work kept through odd orders of clicks, in both games."""
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import ANY, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areacoast, areas

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
COPY = {"sl": (2, 12), "wotr": (50, 53)}  # a map with people on it, and a free number


class OtherGame(unittest.TestCase):
    def test_its_folder_is_saved_under_the_lock(self):
        """The Loader, another process, may save its settings meanwhile (#1649)."""
        from dsloader import editor, launch
        class Stock:
            @property
            def other(self):
                raise ValueError("no folder yet")
            @other.setter
            def other(self, stock):
                self.found = stock
        for game, key in (("sl", "game_dir"), ("wotr", "wotr_dir")):
            stock = Stock()
            stock.other_game = game
            with patch.object(editor.filedialog, "askdirectory", return_value="/games/other"), \
                    patch.object(editor.areas, "Stock") as made, patch.object(launch, "save_settings") as unlocked, \
                    patch.object(launch, "update_settings") as saved:
                other = editor.Editor.other_game(SimpleNamespace(stock=stock, numbers=lambda _: [1]))
            saved.assert_called_once_with({key: "/games/other"})
            unlocked.assert_not_called()
            self.assertIs(other, made.return_value)
            self.assertIs(stock.found, other)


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
        for kind in "showerror", "askyesno":
            box = patch.object(editor.messagebox, kind, side_effect=AssertionError(kind))  # (a real one waits for a click)
            box.start()
            self.addCleanup(box.stop)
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

    def widgets(self, parent):
        found = [parent]
        for widget in found:
            found += widget.winfo_children()
        return found

    def press(self, dialog, label):
        import tkinter as tk
        next(w for w in self.widgets(dialog) if isinstance(w, tk.Button) and w["text"] == label).invoke()

    def test_spells_of_its_own(self):
        """Sheet, Magic: spells picked for a creature are kept in the layout, in place of a stock set."""
        import tkinter as tk
        from tkinter import ttk
        from dsloader import areacasts, areaeditsheet
        for game, caster in (("sl", 258), ("wotr", 369)):
            with self.subTest(game):
                window = self.open(game)
                actor = {"at": [1, 1, caster], "mood": "hostile"}
                page = MagicMock(window=window.root, menu=window.menu, stock=window.stock)
                def of(title, kind):
                    return [w for w in self.widgets(window.root) if isinstance(w, kind) and w.winfo_toplevel().title() == title]
                def pick(*steps):
                    """Open the window and take STEPS in it."""
                    def drive():
                        every, own = of("Spells of its own", tk.Listbox)
                        for step in steps:
                            step(every, own)
                    window.root.after(50, drive)
                    self.press(sheet, "Spells of its own")
                def add(text):
                    def step(every, own):
                        every.selection_clear(0, "end")
                        every.selection_set(next(i for i, row in enumerate(every.get(0, "end")) if row.endswith(text)))
                        self.press(every.winfo_toplevel(), "Add")
                    return step
                def button(label):
                    return lambda every, own: self.press(every.winfo_toplevel(), label)
                areaeditsheet.dialog(page, actor, window.stock.objects["RDFF", caster])
                sheet, = {w.winfo_toplevel() for w in of("Character sheet", ttk.Notebook)}
                pick(add("Spook"), add("Fireball"), add("Fireball"), button("Keep spells"))
                pick(add("Shield"), button("Cancel"))
                pick(lambda every, own: own.selection_clear(0, "end") or own.selection_set(1), button("Remove"), add("Magic Missile"),
                     button("Keep spells"))
                self.press(sheet, "Keep changes")
                known = areacasts.choices(window.stock)
                self.assertEqual([known[n].name for n in actor["spells"]], ["Spook", "Magic Missile"])
                self.assertNotIn("spell set", actor["sheet"])
                areaeditsheet.dialog(page, actor, window.stock.objects["RDFF", caster])
                sheet, = {w.winfo_toplevel() for w in of("Character sheet", ttk.Notebook)}
                first = lambda every, own: own.selection_clear(0, "end") or own.selection_set(0)  # noqa: E731
                pick(first, button("Remove"), first, button("Remove"), button("Keep spells"))
                self.press(sheet, "Keep changes")
                self.assertNotIn("spells", actor)

    def test_empty_hands_stay_empty(self):
        """An empty gear is a townsman with nothing in his hands. Sheet, and another mood, left it out."""
        from tkinter import ttk
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game)
                self.person(window)
                window.layout["actors"] = [{"at": areas.anchor(window.placed[window.selected]), "mood": "peaceful", "gear": {}}]
                page = self.scripts(window)
                self.press(page.body, "Sheet")
                sheet, = {w.winfo_toplevel() for w in self.widgets(page.window) if isinstance(w, ttk.Notebook)}
                self.press(sheet, "Keep changes")
                self.assertEqual(page.data["actors"][0].get("gear"), {})
                self.press(page.body, "Talk")
                self.assertEqual((page.data["actors"][0]["mood"], page.data["actors"][0].get("gear")), ("talk", {}))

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

    def test_an_empty_chest_is_given_loot(self):
        import tkinter as tk
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game, objects=[[None, [400, 400, 0, 0, {"art": "grey-isles/chest"}]]])
                window.switch("Objects")
                window.select(next(i for i, row in enumerate(window.placed) if abs(row[4]) in window.borrowed.refs))
                page = self.scripts(window)
                self.press(page.window, "Choose loot")
                self.assertIn("Trapped", [w["text"] for w in self.widgets(page.window) if isinstance(w, tk.Checkbutton)])

    def test_a_guard_no_longer_in_a_fight_can_be_kept(self):
        """The page of someone in a fight leaves no empty loot list, and one with loot can have it taken off."""
        import tkinter as tk
        from tkinter import ttk
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game)
                self.person(window)
                at = areas.anchor(window.placed[window.selected])
                guard = {"at": at, "mood": "peaceful", "group": "Guards"}
                window.layout["actors"] = [guard]
                window.layout["triggers"] = [{"rect": [5, 5, 2, 2], "actions": [{"fight": "Guards"}]}]
                page = self.scripts(window)
                next(w for w in self.widgets(page.body) if isinstance(w, ttk.Combobox) and "Torch" in w["values"]).set("Torch")
                self.press(page.window, "Apply")
                guard["light"] = "torch"
                self.assertEqual(window.layout["actors"], [guard])
                loot = next(n for n in window.stock.names if "Dagger" in window.stock.names[n]
                            and ("RDFF", n) in window.stock.objects)
                window.layout["actors"] = [{**guard, "loot": [loot]}]
                self.person(window)
                page = self.scripts(window)
                page.switch(page.triggers)
                self.press(page.window, "Remove")
                page.switch(page.placement)
                contents = next(w for w in self.widgets(page.body) if isinstance(w, tk.Listbox))
                contents.selection_set(0)
                self.press(page.window, "Remove item")
                self.press(page.window, "Apply")
                self.assertEqual(window.layout["actors"], [guard])

    def test_escape_asks_before_it_drops_a_story(self):
        from dsloader import areaeditstory
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game)
                self.person(window)
                page = self.scripts(window)
                self.press(page.window, "Attack on sight")
                self.press(page.window, "Apply")
                before = copy.deepcopy(window.layout)
                with patch.object(areaeditstory.messagebox, "askyesno", return_value=False) as ask:
                    page = self.scripts(window)
                    for label in ("Items", "Quest flags", "Triggers", "Rest", "This map", "Visits", "Hours", "Quests", "Placement"):
                        self.press(page.window, label)
                    self.escape(page.window)
                    ask.assert_not_called()  # (nothing but looking)
                    self.assertFalse(page.window.winfo_exists())
                    page = self.scripts(window)
                    self.press(page.window, "Talk")
                    page.text.insert("1.0", "Line Hours of work.\n")
                    self.escape(page.window)
                    ask.assert_called_once()
                    self.assertTrue(page.window.winfo_exists())
                    page.text.insert("1.0", "half a line\n")  # (nothing the page can read back)
                    self.press(page.window, "Cancel")
                    self.assertEqual(ask.call_count, 2)
                    ask.return_value = True
                    self.press(page.window, "Cancel")
                self.assertFalse(page.window.winfo_exists())
                self.assertEqual(window.layout, before)

    def escape(self, window):
        window.focus_force()
        window.event_generate("<Escape>")

    def test_a_talk_comes_back_after_another_choice(self):
        import tkinter as tk
        from dsloader import areaeditstory
        window = self.open("sl")
        self.person(window)
        page = self.scripts(window)
        self.press(page.window, "Talk")
        page.text.delete("1.0", "end")
        page.text.insert("1.0", "Line Hours of work.")
        actor, = page.data["actors"]
        group = next(w for w in self.widgets(page.body) if type(w) is tk.Entry)
        group.insert(0, "Watch")
        for label in ("Peaceful", "Restore stock", "Merchant", "Talk"):
            self.press(page.window, label)
            if label == "Peaceful":
                self.assertEqual(page.data["actors"], [{"at": actor["at"], "mood": "peaceful", "group": "Watch"}])
        self.assertEqual(page.data["actors"][0]["talk"], [{"text": "Hours of work."}])
        with patch.object(areaeditstory.messagebox, "askyesno", return_value=False) as ask:
            self.press(page.window, "Healer")
        ask.assert_called_once()
        self.assertEqual(page.data["actors"][0]["talk"], [{"text": "Hours of work."}])

    def test_a_healer_asks_before_a_talk_put_by_is_lost(self):
        from dsloader import areaeditstory
        for game in "sl", "wotr":
            for between in "Peaceful", "Restore stock":
                with self.subTest(game, between=between):
                    window = self.open(game)
                    self.person(window)
                    page = self.scripts(window)
                    self.press(page.window, "Talk")
                    page.text.delete("1.0", "end")
                    page.text.insert("1.0", "Line Hours of work.")
                    self.press(page.window, between)
                    with patch.object(areaeditstory.messagebox, "askyesno", return_value=False) as ask:
                        self.press(page.window, "Healer")
                    ask.assert_called_once()
                    self.press(page.window, "Talk")
                    self.assertEqual(page.data["actors"][0]["talk"], [{"text": "Hours of work."}])
                    self.press(page.window, between)
                    with patch.object(areaeditstory.messagebox, "askyesno", return_value=True) as ask:
                        self.press(page.window, "Healer")
                        self.press(page.window, between)
                        self.press(page.window, "Healer")
                    ask.assert_called_once()  # (a healer's own talk is nothing to ask about)
                    self.assertEqual(page.data["actors"][0]["talk"], areaeditstory.HEALER)

    def test_apply_asks_before_a_talk_put_by_is_lost(self):
        """What another choice put by goes as the window closes (#1700): asked about, unless the map has it already."""
        from dsloader import areaeditstory
        for game in "sl", "wotr":
            with self.subTest(game):
                window = self.open(game)
                self.person(window)
                page = self.scripts(window)
                self.press(page.window, "Talk")
                self.press(page.window, "Peaceful")
                self.assertEqual(page.left_out(), [])  # (the talk every person starts with)
                self.press(page.window, "Talk")
                page.text.delete("1.0", "end")
                page.text.insert("1.0", "Line Hours of work.")
                self.press(page.window, "Peaceful")
                with patch.object(areaeditstory.messagebox, "askyesno", return_value=False) as ask:
                    self.press(page.window, "Apply")
                self.assertIn("Talk", ask.call_args.args[1])
                self.assertNotIn("actors", window.layout)
                self.press(page.window, "Undo")  # (the talk as it was typed)
                self.assertEqual(page.data["actors"][0]["talk"], [{"text": "Hours of work."}])
                self.press(page.window, "Apply")  # (in use: nothing asked)
                self.assertEqual(window.layout["actors"][0]["talk"], [{"text": "Hours of work."}])
                page = self.scripts(window)
                self.press(page.window, "Peaceful")
                self.press(page.window, "Apply")  # (the editor's Undo has it)
                self.assertEqual(window.layout["actors"][0]["mood"], "peaceful")
                page = self.scripts(window)
                self.press(page.window, "Talk")
                page.text.delete("1.0", "end")
                page.text.insert("1.0", "Line Hours of work.")
                self.press(page.window, "Peaceful")
                with patch.object(areaeditstory.messagebox, "askyesno", return_value=True) as ask:
                    self.press(page.window, "Healer")
                    self.press(page.window, "Apply")
                ask.assert_called_once()  # (the healer's question was about it)

    def test_what_a_removed_page_said_comes_back(self):
        """Remove on each page of records: Undo brings back the words as they stood, and unfinished ones are asked about."""
        import tkinter as tk
        from dsloader import areaeditstory

        def write(page, words):
            box, = (w for w in self.widgets(page.body) if isinstance(w, tk.Text))
            box.delete("1.0", "end")
            box.insert("1.0", words)
        window = self.open("sl")
        window.layout.update(
            triggers=[{"rect": [1, 1, 2, 2], "actions": [{"message": "Old."}]}],
            hooks=[{"script": 1, "before": 1, "actions": [{"message": "Old."}]}])
        for tab, rows in ("Triggers", "triggers"), ("Original scenes", "hooks"):
            with self.subTest(tab):
                page = self.scripts(window)
                self.press(page.window, tab)
                write(page, "message New.")
                self.press(page.window, "Remove")
                self.assertFalse(page.data.get(rows))
                self.press(page.window, "Undo")
                self.assertEqual(page.data[rows][0]["actions"], [{"message": "New."}])
                write(page, "when if Seen\nmessage No end.")
                for answer in False, True:
                    with patch.object(areaeditstory.messagebox, "askyesno", return_value=answer) as ask:
                        self.press(page.window, "Remove")
                    ask.assert_called_once()
                    self.assertEqual(bool(page.data.get(rows)), not answer)
                page.window.destroy()
        window.layout["flags"] = {"Met": {"number": 1, "bit": 0}}
        page = self.scripts(window)
        self.press(page.window, "Hours")
        self.press(page.window, "New")
        self.press(page.window, "Remove")  # (a new one is unfinished, but nobody wrote in it)
        self.assertFalse(page.data.get("shifts"))

    def test_removing_an_item_asks_about_its_boxes(self):
        import tkinter as tk
        from dsloader import areaeditstory
        window = self.open("sl")
        window.layout["items"] = {"one": {"name": "First", "base": 1013}}
        page = self.scripts(window)
        self.press(page.window, "Items")
        listed, = (w for w in self.widgets(page.body) if type(w) is tk.Listbox)
        listed.selection_set(0)
        listed.event_generate("<<ListboxSelect>>")
        name = [w for w in self.widgets(page.body) if type(w) is tk.Entry][2]
        name.insert("end", " blade")
        with patch.object(areaeditstory.messagebox, "askyesno", return_value=False) as ask:
            self.press(page.window, "Remove")
        ask.assert_called_once()
        self.assertEqual(name.get(), "First blade")
        self.assertIn("one", page.data["items"])

    def test_escape_asks_before_a_sheet_is_dropped(self):
        import tkinter as tk
        from tkinter import ttk
        from dsloader import areaeditsheet, editormenu
        window = self.open("sl")
        page = MagicMock(window=window.root, menu=window.menu, stock=window.stock)

        def sheet():
            areaeditsheet.dialog(page, {"at": [1, 1, 258], "mood": "hostile"}, window.stock.objects["RDFF", 258])
            found, = {w.winfo_toplevel() for w in self.widgets(window.root) if isinstance(w, ttk.Notebook)}
            return found

        def leave(top):
            top.tk.call(top.protocol("WM_DELETE_WINDOW"))
            return not top.winfo_exists()
        self.assertTrue(leave(sheet()))  # (nothing typed: nothing asked)
        top = sheet()
        next(w for w in self.widgets(top) if type(w) is tk.Entry).insert("end", "x")
        for answer in False, True:
            with patch.object(editormenu.messagebox, "askyesno", return_value=answer) as ask:
                self.assertEqual(leave(top), answer)
            ask.assert_called_once()

    def test_an_unfinished_talk_stays_on_the_screen(self):
        from dsloader import areaeditstory
        window = self.open("sl")
        self.person(window)
        page = self.scripts(window)
        self.press(page.window, "Talk")
        words = "Line Hours of work.\nwhen if Seen\nmessage Hello"
        page.text.delete("1.0", "end")
        page.text.insert("1.0", words)
        for label in "Peaceful", "Restore stock":
            with patch.object(areaeditstory.messagebox, "showerror") as error:
                self.press(page.window, label)
            self.assertIn("end", error.call_args.args[1])
            self.assertEqual(page.text.get("1.0", "end").strip(), words)
            self.assertEqual(page.data["actors"][0]["mood"], "talk")
        page.text.insert("end", "\nend")
        self.press(page.window, "Peaceful")
        self.assertEqual(page.data["actors"][0]["mood"], "peaceful")
        with patch.object(areaeditstory.messagebox, "askyesno", return_value=True) as made:  # (a flag called Seen)
            self.press(page.window, "Talk")
        self.assertIn('"Seen"', made.call_args.args[1])
        self.assertIn("message Hello", page.text.get("1.0", "end"))

    def test_a_merchant_may_talk_before_the_shop_opens(self):
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game)
                self.person(window)
                page = self.scripts(window)
                self.press(page.body, "Merchant")
                next(w for w in self.widgets(page.body) if type(w).__name__ == "Combobox" and "Automatic" in w["values"]).set("elder")
                self.press(page.body, "Talk before the shop")
                self.press(page.body, "Put in an example")
                self.press(page.body, "Back")
                actor, = page.data["actors"]
                self.assertEqual((actor["face"], actor["talk"][1]), ("elder", {"id": "goods", "actions": [{"shop": True}]}))
                self.press(page.body, "Talk before the shop")
                page.text.delete("1.0", "end")  # (nothing written: the shop opens at once)
                page.switch(page.placement)
                self.assertNotIn("talk", actor)

    def test_a_talk_is_tried_from_the_writers_box(self):
        from dsloader import areaeditstory, areaedittry
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game, flags={"Met": {"number": 178, "bit": 0}})
                self.person(window)
                page = self.scripts(window)
                self.press(page.body, "Talk")
                page.text.delete("1.0", "end")
                page.text.insert("1.0", "Line Hello.\n" + "".join(f"Answer 2   Question {n}.\n" for n in range(6)) +
                                 "Answer end Bye.\nif Met\n\nLine Yes.")
                before = copy.deepcopy(page.data)
                tried = areaedittry.TryTalk(page, page.data["actors"][0], page.text.get("1.0", "end"))
                self.assertEqual(len(tried.answers.winfo_children()), 6)  # (five and MORE)
                tried.turn()
                self.assertEqual(len(tried.answers.winfo_children()), 6)
                met, = tried.controls()
                tried.set(met, True)
                self.assertEqual(len(tried.trial.replies), 7)
                self.assertTrue(tried.fields["flag", "Met"].get())
                tried.do(tried.trial.choose, tried.trial.replies[1])
                self.assertEqual(tried.where["text"], "Line 2 of 2")
                tried.edit()  # (the writer again, at that line)
                self.assertFalse(tried.window.winfo_exists())
                self.assertTrue(page.text.get("insert linestart", "insert lineend").startswith("Line Yes"))
                self.assertEqual(page.data, before)
                self.assertTrue(tried.trial.world.rest)
                with patch.dict(page.data, rest={"allowed": False}):
                    self.assertFalse(areaedittry.TryTalk(page, page.data["actors"][0], "Line Hello.").trial.world.rest)
                page.text.delete("1.0", "end")
                page.text.insert("1.0", "Answer 2 Hm")
                with patch.object(areaeditstory.messagebox, "showerror") as told:
                    self.press(page.body, "Try the talk")
                told.assert_called_once()

    def test_a_number_typed_counts_before_the_next_click(self):
        """A click on a reply doesn't leave the number's box first (#1623)."""
        from dsloader import areaedittry
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game, counters={"Hides": 200})
                self.person(window)
                page = self.scripts(window)
                self.press(page.body, "Talk")
                tried = areaedittry.TryTalk(page, page.data["actors"][0], "Line Hides?\nAnswer 2 Continue.\nif count Hides < 9\n"
                                            "Answer end Three.\nif count Hides >= 3\n\nLine Ta.")
                typed = tried.fields["count", "Hides"]
                typed.set("3")
                tried.window.update()
                tried.answers.winfo_children()[0].event_generate("<Button-1>")
                self.assertEqual((tried.trial.line, tried.trial.world.value("count", "Hides"), typed.get()), (2, 3, "3"))
                tried.do(tried.trial.back)
                self.assertEqual([reply.words for reply in tried.trial.replies], ["Continue.", "Three.", "Goodbye."])
                typed.set("9")  # (and the reply it takes away isn't given)
                tried.window.update()
                tried.answers.winfo_children()[0].event_generate("<Button-1>")
                self.assertEqual((tried.trial.line, [reply.words for reply in tried.trial.replies]), (1, ["Three.", "Goodbye."]))
                entry = next(w for w in self.widgets(tried.inside) if type(w).__name__ == "Entry")
                typed.set("2")
                entry.focus_force()
                entry.event_generate("<KeyRelease>", keysym="2")
                self.assertEqual([reply.words for reply in tried.trial.replies], ["Continue.", "Goodbye."])

    def test_escape_drops_a_doorway_box_still_being_dragged(self):
        """Letting go of the button after Escape once set the arrival, on the other map (#1612)."""
        for game, door in (("sl", 3), ("wotr", 50)):
            with self.subTest(game):
                window = self.open(game)
                window.doors.other, window.doors.found, window.doors.active = door, {}, True
                window.doors.turn()
                with patch.object(window.doors, "open_ground", return_value=True):
                    at = lambda col, row: SimpleNamespace(x=col*16+8, y=row*16+8, state=0)
                    for step, (first, last) in enumerate((((40, 32), (44, 32)), ((40, 30), (40, 30)), ((35, 30), (37, 30)))):
                        window.map.xview_moveto(0)
                        window.map.yview_moveto(0)
                        window.press(at(*first))
                        window.drag(at(*last))
                        if step == 2:
                            self.assertTrue(window.neighbour)
                            window.escape()
                        window.release(at(*last))
                self.assertEqual(window.doors.found, {"inside": [40, 32, 5, 1]})
                self.assertFalse(window.neighbour)

    def click(self, window, col, row):
        window.map.xview_moveto(0)
        window.map.yview_moveto(0)
        window.press(SimpleNamespace(x=col*16+8, y=row*16+8, state=0))
        window.release(SimpleNamespace(x=col*16+8, y=row*16+8, state=0))

    def test_a_save_asks_before_it_undoes_an_edit_made_elsewhere(self):
        from dsloader import editor
        for game in GAMES:
            with self.subTest(game), tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
                path = Path(tmp, game, "mine.json")
                path.parent.mkdir()
                window = self.open(game, path)
                donor = COPY[game][0]
                with patch.object(editor.messagebox, "askyesno", return_value=False) as ask:
                    window.save()  # (a new file)
                    window.before()
                    window.layout["tiles"] = [[1, 1, donor, 5]]
                    window.save()
                    path.write_text(json.dumps(json.loads(path.read_text()), indent=1))  # (the same map, written another way)
                    window.save()
                    ask.assert_not_called()
                    other = {**json.loads(path.read_text()), "tiles": [[9, 9, donor, 5]]}
                    path.write_text(json.dumps(other))
                    window.save()
                    ask.assert_called_once()
                    self.assertEqual(json.loads(path.read_text()), other)
                    path.write_text("{ half a file")
                    window.save()
                    self.assertEqual(path.read_text(), "{ half a file")
                    ask.return_value = True
                    window.save()
                self.assertEqual(json.loads(path.read_text()), window.layout)

    def test_a_map_whose_numbers_were_taken_gets_free_ones(self):
        """A map from 2.21.7, on an area number and quest flags that maps which ship have now."""
        from dsloader import areastory, arearenumber, editor
        window = self.open("sl")
        stock = window.stock
        taken = areastory.reservations("sl")
        word = next(n for n in areastory.places(stock) if n in taken)
        count = next(n for n in areastory.wholes(stock) if n in taken)
        mine = {"game": "sl", "source": 2, "area": 12, "version": 1,
                "flags": {"Told": {"number": word, "bit": 0}, "Seen": {"number": word, "bit": 1}, "Visit": count},
                "counters": {"Hides": count + 1},
                "triggers": [{"rect": [5, 5, 2, 2], "unless": "Told", "actions": [
                    {"set": "Told"}, {"set": "Seen"}, {"add": ["Hides", 1]}, {"message": "Hello."},
                    {"when": {"if": "Seen", "actions": [{"move": [12, 9, 9]}, {"move": [2, 9, 9]}]}}]}]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "mine.json")
            path.write_text(json.dumps(mine), encoding="utf-8")
            window.saved = window.layout
            with patch.object(editor.messagebox, "askyesno", return_value=False) as asked:
                window.load(path)
                self.assertEqual(asked.call_count, 1)
                self.assertEqual(window.layout, mine)
            with patch.object(editor.messagebox, "askyesno", return_value=True):
                window.load(path)
            made = window.layout
            self.assertEqual(arearenumber.clashes(stock, made, path), (None, []))
            self.assertIn(made["area"], areas.PAST["sl"])
            self.assertEqual(made["triggers"][0]["actions"][-1]["when"]["actions"], [{"move": [made["area"], 9, 9]}, {"move": [2, 9, 9]}])
            window.save()  # (its errors fail here)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), window.layout)
            window.undo()
            self.assertEqual(window.layout, mine)
            with patch.object(editor.messagebox, "askyesno", side_effect=AssertionError):  # (nothing of it clashes now)
                window.saved = window.layout
                window.load(path)
                for shipped in sorted((areas.LAYOUTS / "sl").glob("*.json")):
                    layout = json.loads(shipped.read_text(encoding="utf-8"))
                    self.assertEqual(arearenumber.clashes(stock, layout, shipped), (None, []), shipped.name)

    def test_a_number_taken_while_the_map_was_made(self):
        """Two new maps, both on 98: the second couldn't be saved at all, nor a copy in a folder of the player's own."""
        from dsloader import editor
        window = self.open("sl")
        mine = {"game": "sl", "source": 2, "area": 98, "version": 1}
        with tempfile.TemporaryDirectory() as folder:
            play, own = Path(folder, "areas", "sl"), Path(folder, "mine")
            play.mkdir(parents=True), own.mkdir()
            (play / "first.json").write_text(json.dumps(mine), encoding="utf-8")
            with patch.object(areas, "LAYOUTS", play.parent):
                window.start(window.stock, copy.deepcopy(mine))
                with patch.object(editor.filedialog, "asksaveasfilename", return_value=str(own / "copy.json")), \
                        patch.object(editor.messagebox, "askyesno", side_effect=AssertionError):
                    window.save()
                self.assertEqual(json.loads((own / "copy.json").read_text(encoding="utf-8"))["area"], 98)
                second = play / "second.json"
                for yes in False, True:
                    with patch.object(editor.filedialog, "asksaveasfilename", return_value=str(second)), \
                            patch.object(editor.messagebox, "askyesno", return_value=yes) as asked:
                        window.save(True)
                    self.assertIn("first.json", asked.call_args.args[1])
                    self.assertEqual(second.exists(), yes)
                self.assertNotEqual(json.loads(second.read_text(encoding="utf-8"))["area"], 98)
                self.assertEqual(window.path, second)

    def test_a_test_not_started_is_forgotten(self):
        window = self.open("sl")
        with patch.object(window, "test_page") as page:
            window.test_here()
            self.click(window, 40, 40)
            page.assert_called_once_with(40, 40)
            for leave in (window.escape, lambda: window.start(window.stock, copy.deepcopy(window.layout)),
                          lambda: self.press(window.copy_piece(), "Cancel")):
                window.test_here()
                leave()
                self.click(window, 40, 40)
            page.assert_called_once()
            window.cliffs.active = True  # (a click goes to the test, not to the tool that had the pointer)
            page.reset_mock()
            window.test_here()
            self.click(window, 40, 40)
            page.assert_called_once()

    def test_the_doorway_page_keeps_what_it_does_not_show(self):
        import tkinter as tk
        door = {"from": 20, "outside": [1, 40, 1, 6], "enter": [100, 40], "inside": [120, 40, 1, 6], "leave": [4, 42],
                "cleanup": True}
        window = self.open("sl", door=dict(door))
        for neighbour, kept in ("20", True), ("2", False):
            window.door()
            page, = (w for w in window.root.winfo_children() if isinstance(w, tk.Toplevel))
            field = next(w for w in self.widgets(page) if type(w) is tk.Entry)
            field.delete(0, "end")
            field.insert(0, neighbour)
            self.press(page, "Apply")
            self.assertEqual("cleanup" in window.layout["door"], kept)
            self.assertEqual(window.layout["door"]["from"], int(neighbour))

    def test_a_fault_in_a_button_is_told(self):
        import tkinter as tk
        from dsloader import editor
        window = self.open("sl")
        button = tk.Button(window.root, command=lambda: {}["gone"])
        with patch.object(editor.messagebox, "showerror") as box, patch("traceback.print_exception"):
            window.root.tk.call(button, "invoke")
        self.assertIn("KeyError: 'gone'", box.call_args.args[1])

    def test_a_page_is_not_left_with_words_nothing_uses(self):
        """A name typed on Quest flags and not added yet went without a word at the next tab (#1705), and so did what
        other pages have no use for. The page says so now, and stays."""
        import tkinter as tk
        from tkinter import ttk
        from dsloader import areaeditstory, areastory
        for game in GAMES:
            window = self.open(game)
            self.person(window)
            page = self.scripts(window)
            word = areastory.free_counter(window.stock, page.taken, {})
            seen = next(n for n, _ in areastory.free_flags(window.stock, page.taken) if n != word)
            page.data["flags"] = {"Here": word, "Seen": {"number": seen, "bit": 3}}
            self.press(page.window, "Attack on sight")
            page.data["actors"][0]["group"] = "Gang"
            page.flush = None
            page.switch(page.placement)

            def leaves(told):
                """A press on Triggers is turned down with TOLD, or goes there when that is None."""
                here = page.tab
                with patch.object(areaeditstory.messagebox, "showerror") as box:
                    self.press(page.window, "Triggers")
                self.assertEqual([call.args[1] for call in box.call_args_list], [] if told is None else [ANY])
                if told:
                    self.assertIn(told, box.call_args.args[1])
                self.assertEqual(page.tab == here, told is not None)

            def boxes(kind):
                return [w for w in self.widgets(page.body) if type(w) is kind]

            def write(box, text):
                box.delete(0, "end")
                box.insert(0, text)
            with self.subTest(game, page="Quest flags"):
                self.press(page.window, "Quest flags")
                leaves(None)
                self.press(page.window, "Quest flags")
                write(boxes(tk.Entry)[0], "my_new_quest")
                leaves("Press Add flag")
                self.assertEqual(boxes(tk.Entry)[0].get(), "my_new_quest")
                self.press(page.window, "Add flag")
                self.assertIn("my_new_quest", page.data["flags"])
                self.assertEqual(boxes(tk.Entry)[0].get(), "")
                leaves(None)
            with self.subTest(game, page="Rest"):
                self.press(page.window, "Rest")
                boxes(ttk.Combobox)[0].set("Gang")
                leaves("Set a chance")
                write(boxes(tk.Entry)[0], "20")
                leaves(None)
                self.assertEqual(page.data["rest"], {"chance": 20, "group": "Gang"})
                self.press(page.window, "Rest")
                write(boxes(tk.Entry)[0], "0")
                leaves(None)
                self.assertNotIn("rest", page.data)
            with self.subTest(game, page="Visits"):
                self.press(page.window, "Visits")
                self.press(page.window, "New")
                boxes(ttk.Combobox)[-1].set("Seen")
                leaves("once in the game")
                boxes(ttk.Combobox)[-1].set("")
                leaves(None)
            with self.subTest(game, page="Nightfall"):
                self.press(page.window, "Nightfall")
                night = boxes(tk.Entry)[0]
                write(night, "hour 20 5")
                leaves("Write a lane")
                boxes(ttk.Combobox)[0].set("Seen")
                boxes(tk.Text)[0].insert("1.0", "10 10 2 1")
                leaves(None)
                self.assertEqual(page.data["dusk"]["night"], {"hour": [20, 5]})
                self.press(page.window, "Nightfall")
                boxes(tk.Text)[0].delete("1.0", "end")
                leaves(None)  # (a nightfall taken out)
                self.assertNotIn("dusk", page.data)
            with self.subTest(game, page="First sight"):
                self.press(page.window, "Placement")
                self.press(page.window, "Peaceful")
                self.press(page.window, "First sight")
                write(boxes(tk.Entry)[0], "9")
                leaves("Write what happens")
                boxes(tk.Text)[0].insert("1.0", "say Halt!")
                leaves(None)
                self.assertEqual(page.data["actors"][0]["sight"]["range"], 9)
            with self.subTest(game, page="This map"):
                saved = [(Path("east.json"), {"flags": {"Bridge": 1}})]
                with patch.object(areas, "saved_layouts", return_value=saved):
                    self.press(page.window, "This map")
                    owner, flag = boxes(ttk.Combobox)[-2:]
                    owner.set("east.json")
                    owner.event_generate("<<ComboboxSelected>>")
                    leaves(None)  # (a map looked into, no flag picked)
                    self.press(page.window, "This map")
                    owner, flag = boxes(ttk.Combobox)[-2:]
                    owner.set("east.json")
                    owner.event_generate("<<ComboboxSelected>>")
                    flag.set("Bridge")
                    leaves("Press Use its flag")
                    self.press(page.window, "Use its flag")
                    self.assertEqual(page.data["shared"], {"Bridge": "east.json"})
                    leaves(None)
            page.window.destroy()

    def test_what_one_box_or_button_makes_useless_is_not_dropped(self):
        """#1731 to #1734: a box can lose its use through another box, or through a button. The page stays and says so."""
        import tkinter as tk
        from tkinter import ttk
        from dsloader import areaeditstory, areastory
        saved = [(Path(f"{name}.json"), {"flags": flags, "area": n}) for n, (name, flags) in enumerate(
            (("east", {"Bridge": 1, "Other": 2}), ("west", {"Well": 3})), 200)]
        for game in GAMES:
            window = self.open(game)
            word = areastory.free_counter(window.stock, areastory.reservations(game), {})

            def scripts(label, **holds):
                page = self.scripts(window)
                page.data.update(copy.deepcopy(holds))
                self.press(page.window, label)
                return page

            def boxes(page, kind):
                return [w for w in self.widgets(page.body) if type(w) is kind]

            def stays(page, told, button=None):
                """BUTTON, or another tab, is turned down with TOLD, and so is closing."""
                here, opened = page.typed(), page.shown
                with patch.object(areaeditstory.messagebox, "showerror") as box:
                    self.press(page.window, button or "Triggers")
                box.assert_called_once()
                self.assertIn(told, box.call_args.args[1])
                with patch.object(areaeditstory.messagebox, "askyesno", return_value=False) as box:
                    page.close()
                box.assert_called_once()
                self.assertEqual((page.typed(), page.shown), (here, opened))
                page.window.destroy()
            with self.subTest(game, page="Rest"):
                page = scripts("Rest", rest={"allowed": False})
                boxes(page, tk.Entry)[0].insert("end", "7")
                stays(page, "isn't used")
            with self.subTest(game, page="Nightfall"):
                page = scripts("Nightfall", flags={"Here": word}, dusk={
                    "flag": "Here", "night": {"hour": [18, 6]}, "lanes": [[10, 10, 2, 1]]})
                boxes(page, tk.Text)[0].delete("1.0", "end")
                night = boxes(page, tk.Entry)[0]
                night.delete(0, "end")
                night.insert(0, "hour 20 5")
                stays(page, "hour 20 5")
            with patch.object(areas, "saved_layouts", return_value=saved):
                for name, button in (("Remove", "Remove"), ("another map", None)):
                    with self.subTest(game, page="This map", by=name):
                        page = scripts("This map", shared={"Bridge": "east.json"}, requires=["east.json"])
                        owner, flag = boxes(page, ttk.Combobox)[-2:]
                        owner.set("east.json")
                        owner.event_generate("<<ComboboxSelected>>")
                        flag.set("Other")
                        if button:
                            next(w for w in self.widgets(page.body) if isinstance(w, tk.Listbox)).selection_set(0)
                        else:
                            owner.set("west.json")
                            owner.event_generate("<<ComboboxSelected>>")
                        stays(page, "Press Use its flag", button)

    def test_closing_asks_only_about_a_change(self):
        """#1735 and #1736: changed and changed back, or a page the file itself has a fault on, is nothing to discard."""
        import tkinter as tk
        from dsloader import areaeditstory
        for game in GAMES:
            window = self.open(game)
            with self.subTest(game, case="changed back"):
                page = self.scripts(window)
                self.press(page.window, "Rest")
                for _ in range(2):
                    next(w for w in self.widgets(page.body) if isinstance(w, tk.Checkbutton)).invoke()
                    self.press(page.window, "Triggers")
                    self.press(page.window, "Rest")
                self.assertTrue(page.steps.past)  # (Undo still has both)
                page.close()
                self.assertFalse(page.window.winfo_exists())
            with self.subTest(game, case="a map that isn't there"):
                window.layout["requires"] = ["gone.json"]
                page = self.scripts(window)
                self.press(page.window, "This map")
                self.press(page.window, "Rest")  # (nor is the player held on the page)
                self.press(page.window, "This map")
                page.close()
                self.assertFalse(page.window.winfo_exists())
                page = self.scripts(window)
                self.press(page.window, "This map")
                next(w for w in self.widgets(page.body) if type(w) is tk.Entry).insert(0, "14 94")
                with patch.object(areaeditstory.messagebox, "askyesno", return_value=True) as box:
                    page.close()
                box.assert_called_once()

    def test_an_item_not_kept_is_not_dropped_in_silence(self):
        import tkinter as tk
        from dsloader import areaeditstory
        for game, base in ("sl", "1033"), ("wotr", "813"):
            with self.subTest(game):
                window = self.open(game)
                page = self.scripts(window)
                self.press(page.window, "Items")
                key, number, name = [w for w in self.widgets(page.body) if type(w) is tk.Entry][:3]
                for box, text in (key, "grey"), (number, base), (name, "Grey scale"):
                    box.insert(0, text)
                with patch.object(areaeditstory.messagebox, "showerror") as error:
                    self.press(page.window, "Apply")
                self.assertIn("Keep item", error.call_args.args[1])
                self.assertEqual(name.get(), "Grey scale")
                self.press(page.window, "Keep item")
                self.press(page.window, "Apply")
                self.assertEqual(window.layout["items"], {"grey": {"name": "Grey scale", "base": int(base)}})

    def test_find_picture_leaves_out_what_no_slot_takes(self):
        """Wake's Chains (1017) is 63x43 and showed as noise in the loot window of a map made with it."""
        import tkinter as tk
        from dsloader import areaeditpicker
        window = self.open("sl")
        page = self.scripts(window)
        row = tk.Frame(page.body)
        pictures, every = (areaeditpicker.Items(page, row, True, False, pictures_only=only).values for only in (True, False))
        chains, leg, staff = {"game": "wotr", "object": 1017}, 1038, 30004
        self.assertNotIn(chains, pictures)
        self.assertIn(chains, every)
        for fits in leg, staff, {"game": "wotr", "object": 615}:
            self.assertIn(fits, pictures)

    def test_another_item_is_not_picked_over_one_not_kept(self):
        import tkinter as tk
        from dsloader import areaeditstory
        window = self.open("sl")
        window.layout["items"] = {"one": {"name": "First", "base": 1013}, "two": {"name": "Second", "base": 1033}}
        page = self.scripts(window)
        self.press(page.window, "Items")
        listed, = (w for w in self.widgets(page.body) if type(w) is tk.Listbox)
        key, _, name = [w for w in self.widgets(page.body) if type(w) is tk.Entry][:3]

        def pick(row):
            listed.selection_clear(0, "end")
            listed.selection_set(row)
            listed.event_generate("<<ListboxSelect>>")
        pick(0)
        name.insert("end", " blade")
        for row, told in (1, 1), (0, 0):  # (its own row again changes nothing)
            with patch.object(areaeditstory.messagebox, "showerror") as error:
                pick(row)
            self.assertEqual(error.call_count, told)
            self.assertEqual((listed.curselection(), key.get(), name.get()), ((0,), "one", "First blade"))
        with patch.object(areaeditstory.messagebox, "askyesno", return_value=True) as ask:
            self.press(page.window, "New")
        ask.assert_called_once()
        self.assertEqual((listed.curselection(), key.get(), name.get()), ((), "", ""))
        name.insert(0, "Third")
        with patch.object(areaeditstory.messagebox, "showerror") as error:
            pick(1)
        error.assert_called_once()
        self.assertEqual((listed.curselection(), name.get()), ((), "Third"))
        with patch.object(areaeditstory.messagebox, "askyesno", return_value=True) as ask:
            self.press(page.window, "New")
        ask.assert_called_once()
        pick(1)
        self.assertEqual((key.get(), name.get()), ("two", "Second"))

    def test_a_new_item_does_not_take_anothers_place(self):
        import tkinter as tk
        from dsloader import areaeditstory
        window = self.open("sl")
        items = {"one": {"name": "First", "base": 1013}, "two": {"name": "Second", "base": 1033}}
        window.layout["items"] = {key: dict(spec) for key, spec in items.items()}
        page = self.scripts(window)
        self.press(page.window, "Items")

        def boxes():
            return [w for w in self.widgets(page.body) if type(w) is tk.Entry][:3]

        def refused():
            with patch.object(areaeditstory.messagebox, "showerror") as error:
                self.press(page.window, "Keep item")
            self.assertIn("@two already", error.call_args.args[1])
            self.assertEqual(page.data["items"], items)
        for box, text in zip(boxes(), ("two", "1013", "Third")):
            box.insert(0, text)
        refused()
        for answer, left in (False, ["two", "1013", "Third"]), (True, ["", "", ""]):
            with patch.object(areaeditstory.messagebox, "askyesno", return_value=answer) as ask:
                self.press(page.window, "New")
            ask.assert_called_once()
            self.assertEqual([box.get() for box in boxes()], left)
        self.press(page.window, "New")  # (nothing in the boxes: nothing asked)
        listed, = (w for w in self.widgets(page.body) if type(w) is tk.Listbox)
        listed.selection_set(0)
        listed.event_generate("<<ListboxSelect>>")
        boxes()[0].delete(0, "end")
        boxes()[0].insert(0, "two")
        refused()  # (nor the first one under the second one's key)
        boxes()[0].delete(0, "end")
        boxes()[0].insert(0, "one")
        boxes()[2].insert("end", " blade")
        self.press(page.window, "Keep item")
        self.assertEqual(page.data["items"], {**items, "one": {"name": "First blade", "base": 1013}})

    def test_keep_item_keeps_what_its_boxes_do_not_show(self):
        import tkinter as tk
        window = self.open("sl")
        moonlight = {"name": "Moonlight", "base": 1013, "icon": "moonlight", "type": "moonlight", "bonus": 2}
        window.layout["items"] = {"sword": dict(moonlight)}
        page = self.scripts(window)
        self.press(page.window, "Items")
        listed, = (w for w in self.widgets(page.body) if type(w) is tk.Listbox)
        listed.selection_set(0)
        listed.event_generate("<<ListboxSelect>>")
        self.press(page.window, "Keep item")
        self.press(page.window, "Apply")
        self.assertEqual(window.layout["items"], {"sword": moonlight})

    def test_a_magic_items_shine_is_chosen(self):
        import tkinter as tk
        from dsloader import areaeditnames, areaeditstory
        for game, base in ("sl", "1013"), ("wotr", "2254"):
            with self.subTest(game):
                window = self.open(game)
                page = self.scripts(window)
                self.press(page.window, "Items")
                for box, text in zip([w for w in self.widgets(page.body) if type(w) is tk.Entry], ("sun", base, "Sunblade")):
                    box.insert(0, text)
                color, moves = (next(w for w in self.widgets(page.body) if isinstance(w, areaeditnames.Pick) and word in w["values"])
                                for word in ("Violet", "Running glint"))
                self.assertEqual((color.get(), moves.get()), ("", ""))
                color.set("violet")
                moves.set("color")
                with patch.object(areaeditstory.messagebox, "showerror") as error:
                    self.press(page.window, "Keep item")
                self.assertIn("Only a magic item shines", error.call_args.args[1])
                [w for w in self.widgets(page.body) if type(w) is tk.Entry][5].insert(0, "1")  # (bonus)
                self.press(page.window, "Keep item")
                self.press(page.window, "Apply")
                self.assertEqual(window.layout["items"], {"sun": {"name": "Sunblade", "base": int(base), "bonus": 1,
                                                                  "shine": "violet", "moves": "color"}})

    def test_an_item_of_the_mods_own_kind(self):
        import tkinter as tk
        window = self.open("sl")
        page = self.scripts(window)
        self.press(page.window, "Items")
        boxes = [w for w in self.widgets(page.body) if type(w) is tk.Entry]
        for box, text in zip(boxes, ("sun", "1013", "Sunblade")):
            box.insert(0, text)
        kind, = (w for w in self.widgets(page.body) if type(w).__name__ == "Combobox" and "cloak of protection" in w["values"])
        kind.set("moonlight")
        self.press(page.window, "Keep item")
        self.press(page.window, "Apply")
        self.assertEqual(window.layout["items"], {"sun": {"name": "Sunblade", "base": 1013, "type": "moonlight"}})
        window = self.open("wotr")
        page = self.scripts(window)
        self.press(page.window, "Items")
        self.assertFalse([w for w in self.widgets(page.body) if type(w).__name__ == "Combobox" and "cloak of protection" in w["values"]])

    def test_the_keys_work_with_caps_lock_on(self):
        window = self.open("sl")
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            window.path = Path(tmp, "mine.json")
            window.before()
            window.layout["tiles"] = [[1, 1, 2, 5]]
            window.map.focus_force()
            window.map.event_generate("<Key>", keysym="S", state=4 | 2)  # (Ctrl and Caps Lock)
            self.assertEqual(json.loads(window.path.read_text()), window.layout)
            window.map.event_generate("<Key>", keysym="Z", state=4 | 2)
            self.assertNotIn("tiles", window.layout)

    def paint(self, window, col, row, tile=5):
        window.switch("Ground")
        window.brush.set(str(tile))
        self.click(window, col, row)

    def test_undo_and_redo_take_one_stroke_at_a_time(self):
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game)
                seen = [copy.deepcopy(window.layout)]
                for col in 10, 12, 14:
                    self.paint(window, col, 10)
                    seen.append(copy.deepcopy(window.layout))
                self.paint(window, 14, 10)  # (the same again changes nothing)
                window.map.focus_force()
                for layout in reversed(seen[:-1]):
                    window.map.event_generate("<Control-z>")
                    self.assertEqual(window.layout, layout)
                window.undo()
                self.assertEqual((window.layout, window.status.get()), (seen[0], "Nothing to undo."))
                for layout, key in zip(seen[1:], ("<Control-y>", "<Control-Shift-Z>", "<Control-Y>")):
                    window.map.event_generate(key)
                    self.assertEqual(window.layout, layout)
                window.undo()
                self.paint(window, 13, 10)  # (already the same: the redo stays)
                self.paint(window, 20, 10)
                window.redo()
                self.assertIn("Nothing to redo", window.status.get())
                self.assertIn([20, 10, COPY[game][0], 5], window.layout["tiles"])

    def test_undo_lets_go_of_a_stroke_still_held(self):
        window = self.open("sl")
        self.paint(window, 10, 10)
        self.paint(window, 12, 10)
        window.undo()
        layout = copy.deepcopy(window.layout)
        window.brush.set("5")
        window.press(SimpleNamespace(x=200, y=200, state=0))
        window.undo()
        window.release(SimpleNamespace(x=240, y=200, state=0))
        self.assertEqual(window.layout, layout)
        window.redo()
        self.assertNotEqual(window.layout, layout)

    def test_a_change_that_cannot_stand_is_not_there_to_redo(self):
        from dsloader import editor
        window = self.open("sl")
        window.before()
        window.layout["tiles"] = [[1, 1, 2, 9999]]
        with patch.object(editor.messagebox, "showerror") as error:
            self.assertFalse(window.commit())
        error.assert_called_once()
        window.redo()
        self.assertNotIn("tiles", window.layout)

    def test_the_scripts_window_goes_back_and_on(self):
        import tkinter as tk
        for game in GAMES:
            with self.subTest(game):
                window = self.open(game)
                self.person(window)
                page = self.scripts(window)
                self.press(page.window, "Talk")
                page.text.delete("1.0", "end")
                page.text.insert("1.0", "Line Hours of work.")
                self.press(page.window, "Triggers")
                self.press(page.window, "New trigger")
                self.press(page.window, "New trigger")
                self.assertEqual(len(page.data["triggers"]), 2)
                self.press(page.window, "Undo")
                self.press(page.window, "Undo")
                self.assertFalse(page.data["triggers"])
                self.press(page.window, "Undo")
                self.assertNotEqual(page.data["actors"][0]["talk"], [{"text": "Hours of work."}])
                self.press(page.window, "Undo")
                self.assertFalse(page.data["actors"])
                for _ in range(4):
                    self.press(page.window, "Redo")
                self.assertEqual(page.data["actors"][0]["talk"], [{"text": "Hours of work."}])
                self.assertEqual(len(page.data["triggers"]), 2)
                rect = next(w for w in self.widgets(page.body) if type(w) is tk.Entry)
                self.press(page.window, "Undo")
                rect = next(w for w in self.widgets(page.body) if type(w) is tk.Entry)
                rect.delete(0, "end")
                rect.insert(0, "3 3 4 4")
                self.press(page.window, "Apply")
                self.assertEqual([t["rect"] for t in window.layout["triggers"]], [[3, 3, 4, 4]])
                window.undo()  # (the whole visit)
                self.assertNotIn("triggers", window.layout)
                window.redo()
                self.assertIn("triggers", window.layout)

    def test_a_visit_undone_whole_leaves_nothing_to_ask_about(self):
        from dsloader import areaeditstory
        window = self.open("sl")
        self.person(window)
        page = self.scripts(window)
        self.press(page.window, "Attack on sight")
        self.press(page.window, "When killed")
        page.window.focus_force()
        page.window.event_generate("<Control-z>")
        self.assertFalse(page.data["actors"])
        self.press(page.window, "Redo")
        self.press(page.window, "Undo")
        with patch.object(areaeditstory.messagebox, "askyesno") as ask:
            self.press(page.window, "Cancel")
        ask.assert_not_called()

    def test_the_keys_take_back_typing_first(self):
        window = self.open("sl")
        self.person(window)
        page = self.scripts(window)
        self.press(page.window, "Talk")
        written = page.text.get("1.0", "end")
        page.text.focus_force()
        window.root.update()
        page.text.insert("1.0", "Line Go away.\n")
        page.text.event_generate("<Control-z>")
        self.assertEqual(page.text.get("1.0", "end"), written)
        page.text.event_generate("<Control-y>")
        self.assertEqual(page.text.get("1.0", "1.end"), "Line Go away.")
        page.text.event_generate("<Control-z>")
        self.assertTrue(page.data["actors"])
        page.text.event_generate("<Control-z>")
        self.assertFalse(page.data["actors"])

    def test_a_copy_that_cannot_be_renamed_stays_until_there_is_a_new_one(self):
        from dsloader import areaeditrecovery
        with tempfile.TemporaryDirectory() as tmp, patch.object(areaeditrecovery, "FOLDER", Path(tmp)):
            old = Path(tmp, "area-recovery-999999999-1.json")
            layout = {"game": "sl", "area": 12}
            old.write_text(json.dumps({"path": None, "layout": layout, "saved": None}))
            keeper = areaeditrecovery.Recovery(MagicMock())
            with patch.object(areaeditrecovery.os, "replace", side_effect=OSError):
                keeper.adopt(old)
                keeper.keep(None, layout, None)  # (this write fails too)
            self.assertEqual(list(Path(tmp).glob("*.json")), [old])
            keeper.keep(None, {**layout, "name": "New"}, None)
            self.assertEqual(list(Path(tmp).glob("*.json")), [keeper.file])
            self.assertEqual(areaeditrecovery.left("sl"), [])  # (not offered to another editor)
            keeper.forget()
            keeper.done()  # (and the lock file that says this editor runs)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_an_editor_cut_off_leaves_its_map(self):
        from dsloader import areaeditrecovery, editor
        for game, folder in GAMES.items():
            with self.subTest(game), tempfile.TemporaryDirectory() as tmp, \
                    patch.object(areaeditrecovery, "FOLDER", Path(tmp)):
                path = Path(tmp, "mine.json")
                window = self.open(game, path)
                self.paint(window, 10, 10)
                made = copy.deepcopy(window.layout)
                window.recovery.stop()
                window.recovery.keep(window.path, window.layout, window.saved)
                file, = Path(tmp).glob("area-recovery-*")
                self.assertEqual(areaeditrecovery.left(game), [])  # (that editor still runs)
                kept = file.read_bytes()
                self.close()
                self.assertFalse(file.exists())
                gone = Path(tmp, "area-recovery-999999999-1.json")
                gone.write_bytes(kept)
                window = self.open(game)
                with patch.object(editor.messagebox, "askyesno", side_effect=lambda title, text: title != "Numbers in use") as ask, \
                        patch.object(areaeditrecovery.gff, "write_atomic", side_effect=OSError):  # (a full disk)
                    window.folder(folder)
                    self.assertTrue(any("mine.json" in call.args[1] for call in ask.call_args_list))
                    self.assertEqual((window.layout, window.path), (made, path))
                    self.assertFalse(gone.exists())
                    self.assertEqual([f.read_bytes() for f in Path(tmp).glob("area-recovery-*")], [kept])
                    self.assertNotEqual(window.layout, window.saved)
                gone.write_bytes(kept)
                window.saved = window.layout
                with patch.object(editor.messagebox, "askyesno", return_value=False), \
                        patch.object(window, "free_areas") as free:
                    window.folder(folder)
                free.assert_called_once()
                self.assertEqual(list(Path(tmp).glob("area-recovery-*")), [])

    def test_a_copy_that_cannot_be_built_hides_no_other(self):
        from dsloader import areaeditrecovery, editor
        with tempfile.TemporaryDirectory() as tmp, patch.object(areaeditrecovery, "FOLDER", Path(tmp)):
            window = self.open("sl", Path(tmp, "mine.json"))
            window.recovery.stop()
            good = copy.deepcopy(window.layout)
            bad = {**good, "source": 200}
            files = [Path(tmp, f"area-recovery-999999999-{n}.json") for n in (1, 2)]
            for when, (file, layout) in enumerate(zip(files, (good, bad))):
                file.write_text(json.dumps({"path": None, "layout": layout, "saved": None}))
                os.utime(file, (1000 + when, 1000 + when))
            with patch.object(editor.messagebox, "askyesno", side_effect=lambda title, text: title == "Unsaved map") as ask, \
                    patch.object(editor.messagebox, "showwarning") as told:
                self.assertTrue(window.recover())
            self.assertEqual([call.args[0] for call in ask.call_args_list], ["Unsaved map"] * 2 + ["Numbers in use"])
            self.assertIn(files[1].name, told.call_args.args[1])
            self.assertEqual((window.layout, files[1].exists(), files[0].exists()), (good, True, False))

    def test_the_scripts_window_keeps_its_buttons_on_a_low_screen(self):
        import tkinter as tk
        window = self.open("sl")
        self.person(window)
        with patch.object(type(window.menu), "available_height", staticmethod(lambda w: 520)):
            dialog = self.scripts(window)
            self.press(dialog.body, "Talk")
            window.root.update()
            apply = next(w for w in self.widgets(dialog.window) if isinstance(w, tk.Button) and w["text"] == "Apply")
            self.assertLessEqual(apply.winfo_rooty() + apply.winfo_height(),
                                 dialog.window.winfo_rooty() + dialog.window.winfo_height())
            self.assertTrue(dialog.page.scrollbar.winfo_ismapped())
            dialog.page.canvas.yview_moveto(1)
            window.root.update()
            give = next(w for w in self.widgets(dialog.body) if isinstance(w, tk.Button) and w["text"] == "Add")
            self.assertLessEqual(give.winfo_rooty() + give.winfo_height(), apply.winfo_rooty())
        # (a screen tall enough for the Placement page: at 768 dots it is not, and keeps its scrollbar)
        with patch.object(type(window.menu), "available_height", staticmethod(lambda w: 2000)):
            dialog.open_tab(dialog.placement)
            window.root.update()
            self.assertFalse(dialog.page.scrollbar.winfo_ismapped())

    def test_file_windows_can_be_read(self):
        """Tk draws its file windows and message boxes on Linux in the theme's colours: pale names on white (#1967)."""
        from tkinter import ttk
        for game in self.stocks:
            window = self.open(game)
            style = ttk.Style(window.root)

            def bright(name, option, *state):
                return sum(window.root.winfo_rgb(style.lookup(name, option, state))) / 3 / 65535
            for name, ground, ink, *state in (
                    ("Treeview", "background", "foreground"), ("TEntry", "fieldbackground", "foreground"),
                    ("TEntry", "selectbackground", "selectforeground", "focus"), ("TButton", "background", "foreground"),
                    ("TButton", "background", "foreground", "active"), ("TMenubutton", "background", "foreground", "active")):
                with self.subTest(game, style=name, state=state):
                    self.assertGreater(abs(bright(name, ground, *state) - bright(name, ink, *state)), 0.35)

    def test_the_checks_and_keys_keep_their_buttons_on_a_low_screen(self):
        """At 1280x720 Check area hid Close and Check all maps (#1938)."""
        import tkinter as tk
        from dsloader import areacheck, areaeditmenus, areaset
        for game in self.stocks:
            window = self.open(game)
            row = areaset.Row("one.json", areacheck.Finding("Here " * 40, (5, 5)))
            for name, last, opened in (("Check area", "Check all maps", window.check_area),
                                       ("Walls", "Draw", lambda: window.draw_with(window.walls)),
                                       ("Check all maps", "Close", window.check_all),
                                       ("Keys", "Close", lambda: areaeditmenus.keys_window(window))):
                with (self.subTest(game, window=name), patch.object(areaset, "check", return_value=[row] * 12),
                      patch.object(type(window.menu), "available_height", staticmethod(lambda w: 400))):
                    dialog = opened()
                    window.root.update()
                    self.assertLessEqual(dialog.winfo_height(), 400)
                    for text in {last, "Cancel" if name == "Walls" else "Close"}:
                        button = next(w for w in self.widgets(dialog) if isinstance(w, tk.Button) and w["text"] == text)
                        self.assertLessEqual(button.winfo_rooty() + button.winfo_height(), dialog.winfo_rooty() + dialog.winfo_height())
                    self.assertTrue([w for w in self.widgets(dialog) if w.winfo_class() == "TScrollbar" and w.winfo_ismapped()])
                    dialog.destroy()

    def test_a_broken_map_beside_this_one_is_named(self):
        import tempfile
        from dsloader import areaset, editor
        window = self.open("sl")
        with tempfile.TemporaryDirectory() as folder:
            cut = Path(folder, "cut.json")
            cut.write_text('{"area":')
            with (patch.object(areaset, "files", return_value={"cut.json": cut}), patch.object(areaset, "check", return_value=[]),
                  patch.object(editor.messagebox, "showerror") as told):
                dialog = window.check_all()
                told.assert_not_called()
                self.assertIn("1 not read", window.status.get())
                dialog.destroy()
                with self.assertRaisesRegex(ValueError, "cut.json can't be read"):
                    window.start_test((5, 5))

    def test_the_scripts_window_marks_the_page_that_is_open(self):
        from dsloader.editormenu import AMBER
        window = self.open("sl")
        dialog = self.scripts(window)
        def marked():
            return [b["text"] for b in dialog.tabs.values() if b["highlightbackground"] == AMBER]
        self.assertEqual(marked(), ["Placement"])
        self.press(dialog.window, "Quest flags")
        self.assertEqual(marked(), ["Quest flags"])
        dialog.data["flags"] = {"The watch": {"number": 157, "bit": 0}}
        dialog.note()
        self.press(dialog.window, "Triggers")
        dialog.undo()
        self.assertEqual(marked(), ["Quest flags"])

    def test_the_font_has_an_at_sign_of_its_own(self):
        for game in GAMES:
            font = self.open(game).menu.font
            self.assertNotEqual(font.glyph("@"), font.glyph("%"))
            for sign in "@|":
                width, data = font.glyph(sign)
                self.assertEqual(len(data), width * font.height)

    def test_a_doorway_box_says_which_numbers_it_needs(self):
        from dsloader.editor import Editor
        self.assertEqual(Editor.door_numbers("Door there (x y width height)", "59 57 5 1"), [59, 57, 5, 1])
        for label, text, says in (("Door there (x y width height)", "", "Door there needs four numbers"),
                                  ("Arrival here (x y)", "4 b", "Arrival here needs two numbers"),
                                  ("Neighbour area", "2 3", "Neighbour area needs one number")):
            with self.assertRaisesRegex(ValueError, says):
                Editor.door_numbers(label, text)

    def test_a_talk_names_the_flag_or_counter_that_is_missing(self):
        from dsloader import areaeditstory
        window = self.open("sl")
        self.person(window)
        for line, says in (("set The watch", 'no flag called "The watch"'), ("if The watch", 'no flag called "The watch"'),
                           ("add Blades 1", 'no counter called "Blades"'),
                           ("if count Blades >= 3", 'no counter called "Blades"')):
            dialog = self.scripts(window)
            self.press(dialog.body, "Talk")
            actor = next(a for a in dialog.data["actors"] if "talk" in a)
            actor["talk"] = areaeditstory.parse(f"Line Hello.\nAnswer end Yes.\n{line}\nAnswer end No.", True)
            dialog.flush = None
            with self.assertRaisesRegex(ValueError, says):
                dialog.apply()
            dialog.window.destroy()

    def stroke(self, window, *squares):
        """Press on the first of SQUARES, drag over the others and let go."""
        z = window.zoom * 16
        def at(square):
            return SimpleNamespace(x=square[0]*z + 4 - window.map.canvasx(0), y=square[1]*z + 4 - window.map.canvasy(0), state=0)
        window.press(at(squares[0]))
        for square in squares[1:]:
            window.drag(at(square))
        window.release(at(squares[-1]))

    def test_a_door_is_drawn_on_both_maps_in_one_step(self):
        from dsloader import areaeditmaps, editor
        for game, other in (("sl", 3), ("wotr", 50)):
            window = self.open(game)
            before = copy.deepcopy(window.layout)
            with patch.object(areaeditmaps, "pick", return_value=other):
                window.draw_with(window.doors)
            self.stroke(window, (44, 32), (40, 32))
            self.stroke(window, (42, 32))  # (in the box: asked for again)
            self.assertEqual(list(window.doors.found), ["inside"])
            self.stroke(window, (40, 30))
            self.assertTrue(window.neighbour)
            self.assertEqual(window.number, other)
            self.stroke(window, (59, 57), (63, 57))
            window.undo()  # (one mark back, the layout as it was)
            self.assertEqual(list(window.doors.found), ["inside", "enter"])
            self.stroke(window, (59, 57), (63, 57))
            self.stroke(window, (61, 60))
            self.assertEqual(window.layout["door"], {"from": other, "inside": [40, 32, 5, 1], "enter": [40, 30],
                                                     "outside": [59, 57, 5, 1], "leave": [61, 60]})
            self.assertFalse(window.neighbour or window.drawing)
            window.undo()
            self.assertEqual(window.layout, before)

    def test_a_door_is_not_drawn_where_nobody_can_walk(self):
        from dsloader import areaeditmaps
        window = self.open("sl")
        with patch.object(areaeditmaps, "pick", return_value=3):
            window.draw_with(window.doors)
        self.stroke(window, (0, 0), (2, 1))
        self.assertFalse(window.doors.found)
        self.assertIn("Nobody can walk there", window.prompt.cget("text"))
        self.stroke(window, (40, 32), (44, 32))
        self.stroke(window, (0, 0))
        self.assertEqual(list(window.doors.found), ["inside"])
        self.assertTrue(window.prompt.winfo_manager())
        window.escape()
        window.escape()
        self.assertFalse(window.prompt.winfo_manager())  # (and the line over the map goes with the tool)

    def test_compare_waits_for_the_map_being_made(self):
        """With the other end of the door up, Compare showed that map's picture as "This map"."""
        for game in GAMES:
            with self.subTest(game):
                stock = self.stocks[game]
                there = next(n for n in sorted(areas.SLOTS[game] - areas.FREE[game]) if n not in COPY[game] and
                             stock.filename(n) in stock.files)
                window = self.open(game, door={"from": there, "outside": [10, 10, 2, 2], "enter": [20, 20],
                                               "inside": [24, 24, 2, 2], "leave": [14, 14]})
                compare = next(c for lines in window.commands.values() for c in lines if c and c.label == "Compare")
                self.assertTrue(window.bar.ready(compare))
                window.flip()
                self.assertFalse(window.bar.ready(compare))

    def test_escape_leaves_a_half_drawn_door(self):
        from dsloader import areaeditmaps
        window = self.open("sl")
        before = copy.deepcopy(window.layout)
        with patch.object(areaeditmaps, "pick", return_value=3):
            window.draw_with(window.doors)
        self.stroke(window, (40, 32), (44, 32))
        self.stroke(window, (40, 30))
        for _ in range(3):
            window.escape()
        self.assertFalse(window.neighbour or window.drawing)
        self.assertEqual(window.layout, before)
        self.assertFalse(window.steps.past)

    def test_a_trigger_is_drawn_where_it_belongs(self):
        """Its page opens. Cancel there leaves no trigger, with no question asked, and Apply is one step for Undo."""
        from dsloader import editor
        window = self.open("sl")
        before, real = copy.deepcopy(window.layout), editor.StoryDialog
        for button in ("Cancel", "Apply"):
            pages = []
            with patch.object(editor, "StoryDialog", side_effect=lambda *a: pages.append(real(*a))):
                window.draw_with(window.trips)
                self.stroke(window, (50, 40), (46, 41))
            page, = pages
            self.assertEqual(page.data["triggers"][0]["rect"], [46, 40, 5, 2])
            self.assertEqual(window.layout, before)
            self.press(page.window, button)
            self.assertFalse(page.window.winfo_exists())
            self.assertEqual(len(window.steps.past), button == "Apply")
            self.assertEqual(len(window.layout.get("triggers", [])), button == "Apply")
        window.undo()
        self.assertEqual(window.layout, before)

    def test_every_menu_line_can_be_reached(self):
        for game in GAMES:
            window = self.open(game)
            for name, lines in window.commands.items():
                drop = window.bar.menus[name]
                drop.tk.call(*drop.tk.splitlist(drop["postcommand"]))  # (as opening it does)
                for i, line in enumerate(lines):
                    if line:
                        self.assertTrue(line.tip)
                        self.assertEqual(drop.entrycget(i, "label"), line.label)
                        self.assertEqual(drop.entrycget(i, "state") == "normal", window.bar.ready(line), line.label)

    def test_every_map_has_a_name(self):
        from dsloader import areaeditmaps
        for game in GAMES:
            window = self.open(game)
            for n in window.numbers():
                self.assertTrue(areaeditmaps.name(game, n), n)
                self.assertEqual(areaeditmaps.number(areaeditmaps.label(game, n)), n)


if __name__ == "__main__":
    unittest.main()
