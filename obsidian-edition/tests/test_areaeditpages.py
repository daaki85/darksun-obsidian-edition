"""The story window's pages for a map's sky, neighbours, visits and hours, on the players' real game files."""
import copy
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areacheck, areaeditflags, areaeditpages, areaeditstory, areas, areastory, layoutfile  # noqa: E402
from tests.test_areahooks import GAMES  # noqa: E402

STAGED = areastory.STAGED[0] / "sl"


class Text(unittest.TestCase):
    def test_squares_and_stats(self):
        self.assertEqual(areaeditpages.squares("14 94, 63 32"), [[14, 94], [63, 32]])
        self.assertEqual(areaeditpages.squares_text([[14, 94], [63, 32]]), "14 94, 63 32")
        with self.assertRaisesRegex(ValueError, "14 94, 63 32"):
            areaeditpages.squares("14 94 63")
        values = {"hp": 65, "ac": -2, "name": "The Ruler"}
        self.assertEqual(areaeditpages.stats(areaeditpages.stats_text(values)), values)

    def test_named_lines(self):
        words = ("Line Hello.\nAnswer @news   Any news?\nAnswer end   Goodbye.\n\n"
                 "Line @news The well is dry.\nif Told\nAnswer @news   Again?\n")
        talk = areaeditstory.parse(words, True)
        self.assertEqual(talk[1]["id"], "news")
        self.assertEqual(talk[0]["answers"][0]["next"], "news")
        self.assertEqual(areaeditstory.parse(areaeditstory.conversation(talk), True), talk)
        lines = areastory.numbered(talk)
        self.assertEqual([a.get("next") for line in lines for a in line["answers"]], [2, None, 2])
        self.assertNotIn("id", lines[1])
        for bad, message in (([{"id": "a", "text": ""}] * 2, "one name"), ([{"id": "a b", "text": ""}], "one word"),
                             ([{"text": "", "answers": [{"text": "", "next": "x"}]}], "No line named x")):
            with self.assertRaisesRegex(ValueError, message):
                areastory.numbered(bad)

    def test_an_offer_in_words(self):
        words = ("Line My letter! Take these.\noffer 1500, @pin\ntake 30061\nset Told\nelse\n"
                 "say Then make room.\nend\nAnswer end Goodbye.")
        talk = areaeditstory.parse(words, True)
        offer = {"give": [1500, {"item": "pin"}], "actions": [{"take": 30061}, {"set": "Told"}],
                 "else": [{"say": "Then make room."}]}
        self.assertEqual(talk[0]["actions"], [{"offer": offer}])
        self.assertEqual(areaeditstory.parse(areaeditstory.conversation(talk), True), talk)
        for bad in ("Line A.\noffer 1500\nif Told\nend", "Line A.\noffer 1500\ntake 5"):
            with self.assertRaisesRegex(ValueError, "[Oo]ffer"):
                areaeditstory.parse(bad, True)
        # (the check counts what it takes on the way it goes through, and not on the other)
        self.assertEqual(areacheck.paths([{"xp": 5}, {"offer": offer}]),
                         [[{"xp": 5}, *offer["actions"]], [{"xp": 5}, *offer["else"]]])

    def test_what_could_not_be_shown_again_is_refused(self):
        for bad, message in (("when\nmessage Hello\nend", "test, or a question"), ("when\nelse\nmessage Hello\nend", "test, or a question"),
                             ("when ask Ready?\nif Seen\nend", "not both"), ("if", "after if"), ("unless flag", "after unless"),
                             ("when\nif\nend", "after if"), ("spawn Guards at 4", "X Y, X Y"), ("spawn Guards at 4 5, 6", "X Y, X Y"),
                             ("spawn Guards at 4 5 6", "X Y, X Y"), ("spawn Guards", "X Y, X Y"), ("spawn 4 5", "X Y, X Y"),
                             ("send Guards", "AREA X Y"), ("send Guards to 5 1", "AREA X Y")):
            for talk in False, True:
                with self.subTest(bad, talk=talk), self.assertRaisesRegex(ValueError, message):
                    areaeditstory.parse("Line Hello.\n" * talk + bad, talk)
        for good in ("when if Seen\n  message Hello\nend", "when ask Ready?\n  message Hello\nend",
                     "spawn Guards at 4 5, 6 7 as foe", "send Guards to 5 1 2"):
            with self.subTest(good):
                self.assertEqual("\n".join(areaeditstory.instructions(areaeditstory.parse(good, False))), good)
        self.assertEqual(areaeditstory.parse("when\nif Seen\nmessage Hello\nend", False),
                         areaeditstory.parse("when if Seen\nmessage Hello\nend", False))

    def test_one_file_format(self):
        layout = {"version": 1, "tiles": [[n, 0, 2, 2] for n in range(40)], "grid": [],
                  "actors": [{"at": [1, 2, {"art": "a"}], "talk": [{"text": "Hello. " * 20}]}]}
        text = layoutfile.text(layout)
        self.assertEqual(json.loads(text), layout)
        self.assertLess(max(map(len, text.splitlines())), 180)
        self.assertEqual(text.count("\n"), 21)


class Undo(unittest.TestCase):
    def test_steps_go_back_and_on(self):
        from dsloader.areaeditsteps import MOST, Steps
        steps, layout = Steps(), {"at": 0, "ground": [[0] * 9]}
        for x in 1, 2, 3:
            steps.mark(layout, f"page {x}")
            layout["at"] = x
        layout, where = steps.back(layout, "page 4")
        self.assertEqual((layout["at"], where), (2, "page 3"))
        layout, _ = steps.back(layout)
        layout["ground"][0][0] = 7  # (a change after an undo stays out of the other steps)
        layout, _ = steps.on(layout)
        self.assertEqual(layout, {"at": 2, "ground": [[0] * 9]})
        layout, where = steps.on(layout)
        self.assertEqual((layout["at"], where), (3, "page 4"))
        self.assertIsNone(steps.on(layout))
        layout, _ = steps.back(layout)
        steps.mark(layout)
        self.assertTrue(steps.same(layout))
        steps.drop()  # (what came to nothing leaves the redo)
        self.assertEqual(steps.on(layout)[0]["at"], 3)
        steps.back(layout)
        steps.mark(layout)
        self.assertIsNone(steps.on(layout))
        for _ in range(MOST + 5):
            steps.mark(layout)
        self.assertEqual(len(steps.past), MOST)


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Bare(unittest.TestCase):
    def test_a_bare_map_is_told(self):
        stock = areas.Stock(GAMES["sl"], "sl")
        layout = {"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "fill": 1}
        found = [f.text for f in areacheck.check(stock, layout, stock.build(layout)[0]) if "bare map" in f.text]
        self.assertEqual(len(found), 1)
        del layout["fill"]
        self.assertFalse([f for f in areacheck.check(stock, layout, stock.build(layout)[0]) if "bare map" in f.text])


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Pages(unittest.TestCase):
    def open(self, layout, path=None, game="sl"):
        import tkinter as tk
        from dsloader import areaeditstory, editor
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(lambda: root.children and root.destroy())
        errors = patch.object(areaeditstory.messagebox, "showerror", side_effect=AssertionError)
        errors.start()
        self.addCleanup(errors.stop)
        self.window = editor.Editor(root)
        self.window.start(areas.Stock(GAMES[game], game), copy.deepcopy(layout), path)
        return areaeditstory.StoryDialog(self.window, (ValueError,))

    def widgets(self, page, kind):
        import tkinter as tk
        found, todo = [], [page.body]
        while todo:
            widget = todo.pop(0)
            todo.extend(widget.winfo_children())
            if type(widget) is getattr(tk, kind, None) or type(widget).__name__ == kind:
                found.append(widget)
        return found

    def press(self, page, label):
        next(b for b in self.widgets(page, "Button") if b["text"] == label).invoke()

    def test_looking_changes_nothing(self):
        for name in ("tsalaxa-outpost", "fear-maze", "collapsed-tunnel", "far-sands"):
            with self.subTest(name):
                path = STAGED / (name + ".json")
                path = path if path.exists() else areas.LAYOUTS / "sl" / path.name
                layout = json.loads(path.read_text(encoding="utf-8"))
                page = self.open(layout, path)
                before = copy.deepcopy(page.data)
                visits = layout.get("encounter", [])
                for show in (areaeditpages.map_page, areaeditpages.hours_page, *(
                        lambda p, n=n: areaeditpages.visits_page(p, n)
                        for n in range(len(visits) if isinstance(visits, list) else 1))):
                    page.switch(lambda: show(page))
                page.switch(page.placement)
                self.assertEqual({k: v for k, v in page.data.items() if v}, {k: v for k, v in before.items() if v})
                for child in list(self.window.root.children.values()):
                    child.destroy()
                self.window.root.destroy()

    def choose(self, page, area, person):
        """Pick the map and the person on the Hours page, as its lists have them by name."""
        where, who = [w for w in self.widgets(page, "Pick")][:2]
        where.set(area)
        where.event_generate("<<ComboboxSelected>>")
        page.window.update()
        self.assertIn(str(person), who.rows)
        who.set(person)

    def test_a_visit_and_hours(self):
        flags = {"Roll": 197, "Seen": {"number": 178, "bit": 0}, "Away": {"number": 178, "bit": 1}}
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "flags": flags,
                          "counters": {"Alive": 196}})
        page.data["actors"] = [{"at": [1, 1, 1], "mood": "peaceful", "group": "Band"}]
        page.switch(lambda: areaeditpages.visits_page(page))
        self.press(page, "New")
        self.widgets(page, "Text")[0].insert("1.0", "if hour 18 6\nunless Seen")
        page.switch(lambda: areaeditpages.hours_page(page))
        self.assertEqual(page.data["encounter"], [{"visit": "Roll", "group": "Band", "chance": 100, "every": True,
                                                   "if": {"hour": [18, 6]}, "unless": "Seen"}])
        page.switch(lambda: areaeditpages.visits_page(page))
        text = self.widgets(page, "Text")[0]
        text.delete("1.0", "end")
        boxes = [w for w in self.widgets(page, "Combobox") if "once in the game" in w["values"]]
        boxes[0].set("once in the game")
        next(w for w in self.widgets(page, "Combobox") if w.get() == "" and "Seen" in w["values"]).set("Seen")
        page.switch(lambda: areaeditpages.hours_page(page))
        self.assertEqual(page.data["encounter"], [{"visit": "Roll", "group": "Band", "chance": 100, "appeared": "Seen"}])

        self.press(page, "New")
        self.choose(page, 4, 267)
        entries = self.widgets(page, "Entry")
        for entry, words in zip(entries, ("6 18", "91 28")):
            entry.delete(0, "end")
            entry.insert(0, words)
        next(w for w in self.widgets(page, "Combobox") if "Alive" in w["values"]).set("Alive")
        page.switch(page.rest)
        self.assertEqual(page.data["shifts"], [{"object": 267, "area": 4, "hours": [6, 18], "flag": "Away",
                                                "left": "Alive", "away": [[91, 28]]}])

    def test_a_pack_keeps_its_places_and_who_comes_with_it(self):
        self.assertEqual(areaeditpages.pack_places("87 37, 60 30"), [[87, 37], [60, 30]])
        self.assertEqual(areaeditpages.pack_places(""), [])
        for bad in ("87", "87 37 5", "here", "200 5"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                areaeditpages.pack_places(bad)
        row = {"visit": "Roll", "group": "Band", "chance": 35, "every": True, "pack": [[87, 37], [60, 30]], "more": {"Mate": 50}}
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "flags": {"Roll": 197}})
        page.data["encounter"] = [dict(row)]
        page.data["actors"] = [{"at": [x, 1, 1], "mood": "hostile", "group": group} for x, group in ((1, "Band"), (2, "Mate"))]
        page.switch(lambda: areaeditpages.visits_page(page))
        page.switch(page.rest)
        self.assertEqual(page.data["encounter"], [row])
        page.switch(lambda: areaeditpages.visits_page(page))
        places = next(w for w in self.widgets(page, "Entry") if w.get() == "87 37, 60 30")
        places.delete(0, "end")
        page.switch(page.rest)
        self.assertEqual(page.data["encounter"], [{k: v for k, v in row.items() if k not in ("pack", "more")}])

    def test_nightfall_takes_lanes_and_gives_them_up(self):
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test"})
        areaeditflags.make(page, "Rolled")
        page.switch(lambda: areaeditpages.nightfall_page(page))
        text = self.widgets(page, "Text")[0]
        text.insert("1.0", "36 37 72 1\n38 38 1 43")
        page.switch(page.rest)
        self.assertEqual(page.data["dusk"]["flag"], "Nightfall")  # (none chosen: one is made)
        self.assertIn("Nightfall", page.data["flags"])
        page.switch(lambda: areaeditpages.nightfall_page(page))
        self.widgets(page, "Combobox")[0].set("Rolled")
        page.switch(page.rest)
        page.switch(lambda: areaeditpages.nightfall_page(page))
        self.assertEqual(page.data["dusk"], {"flag": "Rolled", "night": {"hour": [18, 6]}, "lanes": [[36, 37, 72, 1], [38, 38, 1, 43]]})
        self.widgets(page, "Text")[0].delete("1.0", "end")
        page.switch(page.rest)
        self.assertNotIn("dusk", page.data)

    def test_new_makes_the_flag_it_needs(self):
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test"})
        page.data["actors"] = [{"at": [1, 1, 1], "mood": "peaceful", "group": "Band"}]
        for open_page, key, name in ((areaeditpages.visits_page, "encounter", "Visit: Band"), (areaeditpages.hours_page, "shifts", "Hours")):
            page.switch(lambda open_page=open_page: open_page(page))
            self.press(page, "New")
            self.assertEqual([row.get("visit") or row["flag"] for row in page.data[key]], [name])
            page.flush = None
        self.assertEqual(areaeditflags.unused(page.data, "Hours"), "Hours 2")
        areastory.validate_flags(page.stock, page.data["flags"], page.taken)

    def test_a_flag_named_in_a_script_is_made(self):
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test"})
        page.data["triggers"] = [{"rect": [1, 1, 2, 2], "unless": "Old one", "actions": [{"message": "Hello."}]}]
        page.unmade = areaeditflags.missing(page.data)
        areaeditflags.make(page, "Told")
        page.switch(page.triggers)
        text, = self.widgets(page, "Text")
        text.insert("end", "\nset Tolds\nadd Hides 1")
        with patch.object(areaeditflags.messagebox, "askyesno", return_value=False) as asked, \
                patch.object(areaeditstory.messagebox, "showerror"):
            page.switch(page.rest)
        self.assertEqual(asked.call_count, 1)  # (not about Old one, which was so before)
        self.assertIn('"Tolds"', asked.call_args.args[1])
        self.assertIn('called "Told"', asked.call_args.args[1])
        self.assertTrue(text.winfo_exists())
        with patch.object(areaeditflags.messagebox, "askyesno", return_value=True) as asked:
            page.switch(page.rest)
        self.assertEqual(asked.call_count, 2)
        self.assertFalse(text.winfo_exists())
        self.assertIn("Tolds", page.data["flags"])
        self.assertIn("Hides", page.data["counters"])
        page.undo()
        self.assertNotIn("Tolds", page.data["flags"])

    def test_new_keeps_the_record_before(self):
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test",
                          "flags": {"Roll": 197, "Again": 196, "Away": {"number": 178, "bit": 0},
                                    "Off": {"number": 178, "bit": 1}}})
        page.data["actors"] = [{"at": [1, 1, 1], "mood": "peaceful", "group": "Band"}]
        page.switch(lambda: areaeditpages.visits_page(page))
        self.press(page, "New")
        self.widgets(page, "Text")[0].insert("1.0", "if hour 18 6")
        self.press(page, "New")
        self.assertEqual([row.get("if") for row in page.data["encounter"]], [{"hour": [18, 6]}, None])
        page.switch(lambda: areaeditpages.hours_page(page))
        self.press(page, "New")
        self.choose(page, 4, 267)
        self.press(page, "New")
        self.assertEqual([row["object"] for row in page.data["shifts"]], [267, 0])

    def test_a_quest_only_looked_at_stays_as_it_was(self):
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test",
                          "flags": {"Hides 3": 194, "Ring, gold": 197}, "counters": {"Hides": 196}})
        for done in (["Hides 3"], [["Hides", 3]], ["Hides 3", ["Hides", 3]], ["Ring, gold"]):
            with self.subTest(done):
                quest = {"name": "Hunt", "ended": "Done.", "done": done}
                page.data["quests"] = [copy.deepcopy(quest)]
                page.switch(lambda: areaeditpages.quests_page(page))
                page.switch(page.rest)
                self.assertEqual(page.data["quests"], [quest])

    def test_a_quest_put_back_after_a_refusal_is_the_one_it_was(self):
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test",
                          "flags": {"First": 194, "Second": 197}})
        quest = {"name": "Hunt", "ended": "Done.", "done": ["First"]}
        page.data["quests"] = [copy.deepcopy(quest)]
        page.switch(lambda: areaeditpages.quests_page(page))
        ended, done = (next(w for w in self.widgets(page, "Entry") if w.get() == words) for words in ("Done.", "First"))

        def write(field, words):
            field.delete(0, "end")
            field.insert(0, words)
        write(done, "Second")
        write(ended, "")
        with patch.object(areaeditstory.messagebox, "showerror") as refused:
            page.switch(page.rest)
        refused.assert_called_once()
        self.assertEqual(page.data["quests"], [quest])
        write(done, "First")
        write(ended, "Done.")
        page.kept()
        self.assertEqual(page.data["quests"], [quest])
        write(done, "Second")  # (read back with the page still open, then put back)
        page.kept()
        self.assertEqual(page.data["quests"][0]["done"], ["Second"])
        write(done, "First")
        page.switch(page.rest)
        self.assertEqual(page.data["quests"], [quest])

    def test_a_shift_joins_people_who_leave_for_good(self):
        path = areas.LAYOUTS / "sl" / "draj-pens.json"
        layout = json.loads(path.read_text(encoding="utf-8"))
        gone, = layout["shifts"]
        self.assertNotIn("flag", gone)
        page = self.open(layout, path)
        page.data["flags"] = {"New shift": {"number": 178, "bit": 0}}
        page.switch(lambda: areaeditpages.hours_page(page))
        self.press(page, "New")
        self.assertEqual(page.data["shifts"][0], {**gone, "area": 41})
        self.assertEqual(page.data["shifts"][1]["hours"], [6, 18])
        self.assertEqual(page.data["shifts"][1]["flag"], "New shift")

    def test_the_map(self):
        page = self.open({"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "flags": {"Dark": 197}})
        page.switch(lambda: areaeditpages.map_page(page))
        sky, night, *_ = self.widgets(page, "Combobox")
        sky.set("open")
        night.set("Dark")
        arrivals = next(w for w in self.widgets(page, "Squares")).entry
        requires = next(w for w in self.widgets(page, "Entry") if w is not arrivals)
        arrivals.insert(0, "14 94, 63 32")
        requires.insert(0, "cliff.json")
        page.switch(page.rest)
        self.assertEqual({k: page.data[k] for k in ("sky", "night flag", "external", "arrivals", "requires")},
                         {"sky": "open", "night flag": "Dark", "external": ["Dark"], "arrivals": [[14, 94], [63, 32]],
                          "requires": ["cliff.json"]})

    @unittest.skipUnless(GAMES["wotr"], "needs Wake of the Ravager")
    def test_the_sequels_added_map_has_a_sky(self):
        layout = {"version": 1, "game": "wotr", "source": 50, "area": 64, "name": "Test", "flags": {"Dark": 152}}
        page = self.open(layout, game="wotr")
        page.switch(lambda: areaeditpages.map_page(page))
        sky, night, stars, *_ = self.widgets(page, "Combobox")
        sky.set("open")
        night.set("Dark")
        page.switch(page.rest)
        self.assertEqual({k: page.data[k] for k in ("sky", "night flag", "external")},
                         {"sky": "open", "night flag": "Dark", "external": ["Dark"]})


if __name__ == "__main__":
    unittest.main()
