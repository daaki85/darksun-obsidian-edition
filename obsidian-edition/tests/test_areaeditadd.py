"""The Add window of a script box: every line it can make is one the area editor and the builder take."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import areaeditadd, areaeditstory, areas  # noqa: E402
from tests.test_areaeditor import COPY, GAMES  # noqa: E402

LEFT_OUT = {"anew", "reveal-ruler", "reveal-bound"}  # (written by hand: DEVELOPMENT-AREAS.md)
WORDS = {"text": "Hello.", "number": "3", "flag": "Told", "counter": "Hides", "group": "Gang", "item": "1183", "local": "267",
         "map": "42", "square": "10 12", "squares": "10 12, 11 12", "sound": "72", "face": "druid", "next": "end", "compare": ">="}


def filled(step):
    """STEP's fields with something in each."""
    found = {}
    for key, _, kind, *more in step.fields:
        found[key] = list(more[0].values() if isinstance(more[0], dict) else more[0])[0] if kind == "choice" else WORDS[kind.rstrip("?")]
    return found


class Lines(unittest.TestCase):
    def test_every_step_writes_what_the_box_reads_back(self):
        seen = set()
        for steps in areaeditadd.STEPS.values():
            for step in steps:
                hows = areaeditadd.HOW.values() if areaeditadd.ASK in step.fields else (None,)
                for how in hows:
                    with self.subTest(step.title, how=how):
                        rows = areaeditadd.made(step, {**filled(step), "how": how or filled(step).get("how")})
                        talk = rows.strip().startswith(("Line", "Answer"))
                        lines = areaeditstory.parse("Line Hi.\n" + rows if talk else rows, talk)
                        for action in [] if talk else lines.get("actions", []):
                            seen |= action.keys()
        known = {"set", "clear", "add", "sub", "setcount", "give", "take", "money", "pay", "heal", "xp", "sound", "message", "say", "voice",
                 "hurt", "graze", "scatter", "talk", "fight", "ambush", "reveal", "reveal-ruler", "reveal-bound", "leave", "send", "spawn",
                 "show", "hide", "anew", "walk", "move", "open", "close", "remove", "toggle", "block", "unblock", "rest", "shop", "when", "offer"}
        self.assertEqual(seen, known - LEFT_OUT - {"graze"})  # (graze: the same step's other choice)

    def test_a_box_is_offered_what_works_in_it(self):
        def titles(*places):
            return {step.title for steps in areaeditadd.offered(places).values() for step in steps}
        trigger, talk = titles("sl", "quiet", "walked"), titles("sl", "talk", "creature", "acting")
        self.assertIn("Ambush the party", trigger)
        self.assertNotIn("Ambush the party", talk)
        self.assertIn("An answer for the party", talk)
        for title in "An answer for the party", "This creature walks to a square", "A thief's skill works":
            self.assertNotIn(title, trigger)
        self.assertNotIn("Hurt the party", titles("wotr", "quiet"))


@unittest.skipUnless(all(GAMES.values()), "Needs both games")
class Window(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {game: areas.Stock(folder, game, GAMES["wotr" if game == "sl" else "sl"]) for game, folder in GAMES.items()}

    def add(self, game="sl", text="", places=("quiet",), **layout):
        import tkinter as tk
        from dsloader import editor
        self.doCleanups()
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        main = editor.Editor(root)
        source, area = COPY[game]
        main.start(self.stocks[game], {"game": game, "source": source, "area": area, "version": 1})
        main.layout.update(layout)
        page = areaeditstory.StoryDialog(main, editor.ERRORS, "Rest")
        self.box = tk.Text(page.body)
        self.box.insert("1.0", text)
        return areaeditadd.Add(page, self.box, {game, *places})

    def fill(self, window, title, **values):
        """Choose the step TITLE and fill in VALUES."""
        group = next(i for i, steps in enumerate(window.steps.values()) if any(s.title == title for s in steps))
        window.groups.selection_clear(0, "end")
        window.groups.selection_set(group)
        window.group()
        window.names.selection_clear(0, "end")
        window.names.selection_set(next(i for i, s in enumerate(window.open) if s.title == title))
        window.choose()
        for key, value in values.items():
            field = window.form.fields[key]
            if hasattr(field, "set"):
                field.set(value)
            else:
                entry = getattr(field, "entry", field)
                entry.delete(0, "end")
                entry.insert(0, value)

    def test_every_form_opens_in_both_games(self):
        for game in GAMES:
            window = self.add(game, "Line Hi.", ("talk", "creature", "acting", "merchant", "walked", "quiet"))
            for steps in window.steps.values():
                for step in steps:
                    with self.subTest(game, step=step.title):
                        self.fill(window, step.title)
                        self.assertEqual(window.form.fields.keys(), {key for key, *_ in step.fields})

    def test_a_line_goes_below_the_cursor_and_into_a_block(self):
        window = self.add(text="message One.\nwhen if Told\n  \nelse\n  \nend", flags={"Told": {"number": 1, "bit": 0}})
        self.box.mark_set("insert", "1.3")
        self.fill(window, "Play a sound", n="72")
        window.add()
        self.assertEqual(self.box.get("2.0", "2.end"), "sound 72")
        for line, title, values, made in ((3, "Show a message", {"words": "Two."}, "  message Two."),
                                          (7, "Move the party", {"map": 42, "at": "10 12"}, "  move 42 10 12")):
            window = areaeditadd.Add(window.page, self.box, {"sl", "quiet"})
            self.box.mark_set("insert", f"{line}.0")
            self.fill(window, title, **values)
            window.add()
            self.assertIn(made, self.box.get("1.0", "end").splitlines())
        found = areaeditstory.parse(self.box.get("1.0", "end"), False)["actions"]
        self.assertEqual([next(iter(action)) for action in found], ["message", "sound", "when"])
        self.assertEqual(found[2]["when"], {"if": "Told", "actions": [{"message": "Two."}], "else": [{"move": [42, 10, 12]}]})

    def test_a_talk_grows_by_answers(self):
        window = self.add(text="Line Hi.\nAnswer end Goodbye.\n\nLine Well?", places=("talk", "creature", "acting"))
        self.box.mark_set("insert", "1.0")
        self.fill(window, "An answer for the party", words="Who are you?", next=areaeditadd.NEW, new="Nobody.")
        window.add()
        self.assertEqual(areaeditstory.parse(self.box.get("1.0", "end"), True), [
            {"text": "Hi.", "answers": [{"text": "Goodbye."}, {"text": "  Who are you?", "next": 3}]}, {"text": "Well?"}, {"text": "Nobody."}])
        self.assertEqual(self.box.get("insert linestart", "insert lineend"), "Answer 3   Who are you?")

    def test_what_is_missing_is_told(self):
        window = self.add(text="")
        for title, values, said in (("Show a message", {}, "Fill in Words"), ("Start a fight", {}, "Choose who"),
                                    ("Give an item", {}, "with Find"), ("Give ceramic pieces", {"n": "many"}, "from 1 to 32767"),
                                    ("Block a square", {}, "on the map")):
            self.fill(window, title, **values)
            with patch.object(areaeditadd.messagebox, "showerror") as told:
                window.add()
            self.assertIn(said, told.call_args.args[1])
        self.assertEqual(self.box.get("1.0", "end-1c"), "")


if __name__ == "__main__":
    unittest.main()
