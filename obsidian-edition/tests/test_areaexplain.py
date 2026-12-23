"""The game's own maps read back: what is on them, and its scripts in plain words."""
import copy
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaexplain, areas, areaview, gpl  # noqa: E402
from dsloader.gpl import Op  # noqa: E402

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
FLAG, NOTE = ("var", 0x8D, 7), ("var", 0x8E, 3)
# (commands in all the scripts, those not worked out yet). Lower the second as more are.
UNKNOWN = {"sl": (67566, 100), "wotr": (108215, 263)}


def n(value):
    return "n", value


def reader(game="sl", *ops):
    """A reader of one made-up script, GPL 1."""
    made = areaexplain.Reader(SimpleNamespace(game=game, scripts={}, names={5: "Kel", 9: "Rope"}))
    made.decoded["GPL ", 1] = list(ops), {op.at: i for i, op in enumerate(ops)}
    return made


def lines(rows):
    return [(row.depth, row.text) for row in rows]


class Words(unittest.TestCase):
    def test_tests(self):
        read = reader()
        both = ("expr", ["(", FLAG, "==", n(1), ")", "and", "(", NOTE, "==", n(0), ")"])
        self.assertEqual(read.truth(both), "flag 7 is set and note 3 is not set")
        self.assertEqual(read.truth(both, False), "flag 7 is not set or note 3 is set")
        far = ("op", Op(0, 0x80, [("var", 0x89, 37), n(-5)]))
        self.assertEqual(read.truth(("expr", ["(", far, ")", "<", n(6)])),
                         "the active character is less than 6 squares from Kel")
        self.assertEqual(read.truth(("expr", [far, "==", n(999)])), "Kel is not on the map")
        rope = ("op", Op(0, 0x33, [n(gpl.PARTY), 77, 80, [(72, 4, n(-9))]]))
        self.assertEqual(read.truth(("expr", ["(", rope, ")"])), "the party carries Rope")
        self.assertEqual(read.truth(("expr", [rope, "==", n(0)])), "the party does not carry Rope")
        check = ("op", Op(0, 0x59, [("var", 0x89, 37), n(2), n(3)]))
        self.assertEqual(read.truth(check), "the active character passes an INT check (+2)")
        bit = ("expr", ["(", ("var", 0x87, 4), "&", n(8), ")", "!=", n(0)])
        self.assertEqual(read.truth(bit), "bit 8 of saved number 4 is set")
        for mask, cases in ((8, {("!=", 0): "bit 8 of saved number 4 is set", ("==", 8): "bit 8 of saved number 4 is set",
                                 ("==", 0): "bit 8 of saved number 4 is not set", ("!=", 8): "bit 8 of saved number 4 is not set"}),
                            (3, {("!=", 0): "any bit of 3 in saved number 4 is set", ("==", 3): "every bit of 3 in saved number 4 is set",
                                 ("==", 0): "no bit of 3 in saved number 4 is set",
                                 ("!=", 3): "not every bit of 3 in saved number 4 is set"})):
            for (operator, right), said in cases.items():  # (1 has a bit of 3, not both: #1468)
                test = ("expr", ["(", ("var", 0x87, 4), "&", n(mask), ")", operator, n(right)])
                self.assertEqual(read.truth(test), said)
                self.assertEqual(read.truth(test, False), cases[{"==": "!=", "!=": "=="}[operator], right])
        cleric = ("expr", ["(", ("field", 0x8025, [71, 17]), "&", n(15), ")", ">", n(0)])
        self.assertEqual(read.truth(cleric), "the active character is a cleric")

    def test_a_shop(self):
        """Whose shop it is, whether the script names them or takes the one spoken to."""
        made = reader("sl", Op(1, 0x24, [("var", 0x89, 39)]), Op(2, 0x24, [n(-5)]), Op(3, 0x31, []))
        self.assertEqual(lines(made.explain("GPL ", 1, 1, speaker=-5)), [(0, "Opens the shop of Kel")] * 2)
        self.assertEqual(lines(made.explain("GPL ", 1, 1))[0], (0, "Opens the shop of the one spoken to or used"))

    def test_branches_and_calls(self):
        read = reader("sl",
                      Op(1, 0x18, [("expr", [FLAG, "==", n(1)])]), Op(2, 0x3E, [n(5)]),
                      Op(3, 0x4F, [n(115), ("str", "Well ")]), Op(4, 0x4F, [n(115), ("str", "met.")]),
                      Op(5, 0x3F, [n(8)]), Op(6, 0x13, [n(20)]), Op(8, 0x67, []),
                      Op(9, 0x13, [n(20)]), Op(10, 0x31, []),
                      Op(20, 0x35, []), Op(21, 0x15, []))
        self.assertEqual(lines(read.explain("GPL ", 1, 1)), [
            (0, "If flag 7 is set:"), (1, "Says: “Well met.”"), (0, "Otherwise:"),
            (1, "Does these steps (part 20 of script 1):"), (2, "Starts a fight"),
            (0, "Does part 20 of script 1, written out above")])

    def test_a_script_that_calls_itself_ends(self):
        read = reader("sl", Op(1, 0x13, [n(1)]), Op(4, 0x15, []))
        self.assertEqual(len(read.explain("GPL ", 1, 1)), 1)

    def test_what_is_not_known(self):
        for game, op, text in (("sl", Op(1, 0x62, [n(-5)]), "Step 62h (meaning not known)"),
                               ("wotr", Op(1, 0x22, [n(39), n(0), n(4), n(0)]), "Action 39 (meaning not known)"),
                               ("sl", Op(1, 0x22, [n(39), n(0), n(4), n(0)]), "Action 39 (meaning not known)")):
            line, = reader(game, op).explain("GPL ", 1, 1)
            self.assertEqual((line.text, line.known), (text, False))


class Maps:
    """Every stock area of one game."""
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(GAMES[cls.game], cls.game)
        cls.atlas = areaview.Atlas(cls.stock)
        cls.areas = sorted(i for i in areas.SLOTS[cls.game] - areas.FREE[cls.game]
                           if cls.stock.filename(i) in cls.stock.files)

    def rows(self, area):
        return list(areas.OBJECT.iter_unpack(self.stock.region(area)["ETAB", area]))

    def placed(self, area, obj):
        return next(t for t in self.atlas.things(area, self.rows(area)) if abs(t.row[4]) == obj)

    def test_every_area_explains(self):
        for area in self.areas:
            with self.subTest(area=area):
                told = [self.atlas.about_arrival(area)]
                told += [self.atlas.about_place(area, place) for place in self.atlas.places(area)]
                told += [self.atlas.about_thing(area, thing) for thing in self.atlas.things(area, self.rows(area))]
                for title, rows in told:
                    self.assertTrue(title and rows)
                    for row in rows:
                        self.assertTrue(row.text.strip(), title)
                        self.assertNotIn("None", row.text.split("“")[0])

    def test_every_part_explains(self):
        read = self.atlas.reader
        for kind, i in self.stock.scripts:
            if kind != "GPL ":
                continue
            ops, index = read.ops(kind, i)
            for op in ops:
                if op.code == 0x19 and op.at + 1 in index:
                    rows = read.explain(kind, i, op.at + 1)
                    self.assertLessEqual(len(rows), areaexplain.LONGEST + 1)
                    self.assertFalse([r.text for r in rows if "out of its place" in r.text], (i, op.at))

    def test_how_much_is_not_known(self):
        total, left = self.atlas.reader.unexplained()
        self.assertEqual((total, sum(left.values())), UNKNOWN[self.game], left)

    def editor_window(self, layout):
        import tkinter as tk
        from dsloader import editor
        try:
            root = tk.Tk()
        except tk.TclError as e:
            self.skipTest(f"No Tk display: {e}")
        self.addCleanup(root.destroy)
        errors = patch.object(editor.messagebox, "showerror", side_effect=AssertionError)
        errors.start()
        self.addCleanup(errors.stop)
        window = editor.Editor(root)
        window.start(self.stock, layout)
        root.update()
        return window

    def buttons(self, window):
        return {w["text"]: w for w in window.viewbar.winfo_children() if "command" in w.keys()}

    def look(self, area, obj):
        """The switch and the panel, with clicks that must leave the layout as it was."""
        window = self.editor_window(dict(game=self.game, source=area, area=area, version=1))
        layout, saved = copy.deepcopy(window.layout), copy.deepcopy(window.saved)
        self.assertFalse(window.map.find_withtag("here"))
        self.buttons(window)["What's here"].invoke()
        window.root.update()
        self.assertTrue(window.map.find_withtag("here"))
        place = max(window.view.places, key=lambda p: bool(p.leads))
        targets = [(t.row[0], t.row[1] - 1) for t in window.view.found if abs(t.row[4]) == obj][:1]
        targets.append((place.rect[0]*16 + 8, place.rect[1]*16 + 8))
        shown = []
        for x, y in targets:
            window.point = lambda event, at=(x, y): at
            event = SimpleNamespace(x=0, y=0, state=0)
            for step in (window.hover, window.press, window.drag, window.release):
                step(event)
            window.root.update()
            shown.append(window.view.text.get("1.0", "end"))
        self.buttons(window)["On arrival"].invoke()
        self.assertEqual((window.layout, window.saved), (layout, saved))
        self.assertFalse(window.steps.past)
        self.assertTrue(window.discard())
        self.buttons(window)["What's here"].invoke()
        window.root.update()
        self.assertFalse(window.map.find_withtag("here"))
        self.assertIsNone(window.view.window)
        return shown


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class ShatteredLands(Maps, unittest.TestCase):
    game = "sl"

    def test_exits(self):
        ways = {place.rect: place.leads for place in self.atlas.places(10)}
        self.assertEqual(ways[110, 1, 10, 1], [(43, 58, 95)])
        self.assertEqual(ways[32, 1, 9, 1], [(11, 53, 96)])
        self.assertEqual({lead[0] for leads in ways.values() for lead in leads}, {7, 11, 34, 38, 43})

    def test_laussa(self):
        laussa = self.placed(10, 238)
        self.assertEqual((laussa.kind, laussa.marks), ("person", ("talk",)))
        title, rows = self.atlas.about_thing(10, laussa)
        self.assertEqual(title, "Laussa")
        text = [row.text for row in rows]
        self.assertEqual([row.text for row in rows if row.depth is None][:3],
                         ["When it has nothing to do", "When talked to", "When attacked"])
        for line in ("If saved number 65 is less than 2:", "Laussa walks to 43, 18",
                     "Moves Laussa to area 34 at 30, 30", "“Who are you?”, if note 2 is set:",
                     "Says: “I am Laussa, once of the Grey Isles tribe.”"):
            self.assertIn(line, text)

    def test_a_chest_and_a_foe(self):
        chest = self.placed(41, 1571)
        self.assertEqual((chest.kind, chest.marks), ("chest", ("chest",)))
        self.assertEqual(self.atlas.carried(1571)[0], "Sling")
        self.assertIn("foe", self.placed(41, 90).marks)
        self.assertIn("A foe from the start.", [r.text for r in self.atlas.about_thing(41, self.placed(41, 90))[1]])

    def test_the_switch_and_the_panel(self):
        person, way = self.look(10, 238)
        self.assertIn("When talked to", person)
        self.assertIn("Can lead to area", way)

    def test_only_on_the_games_own_maps(self):
        area = max(areas.FREE["sl"])
        layout = dict(game="sl", source=10, area=area, version=1,
                      door={"from": 10, "outside": [50, 40, 1, 1], "enter": [50, 42], "inside": [50, 40, 1, 1],
                            "leave": [50, 42]})
        window = self.editor_window(layout)
        self.assertNotIn("What's here", self.buttons(window))
        window.flip()
        self.buttons(window)["What's here"].invoke()
        window.root.update()
        self.assertIn(238, [abs(t.row[4]) for t in window.view.found])
        self.assertTrue(window.map.find_withtag("here"))
        window.flip()
        self.assertFalse(window.map.find_withtag("here"))
        self.assertEqual(window.layout, layout)


@unittest.skipUnless(GAMES["wotr"], "needs Wake of the Ravager")
class WakeOfTheRavager(Maps, unittest.TestCase):
    game = "wotr"

    def test_exits(self):
        ways = {place.rect: [lead[0] for lead in place.leads] for place in self.atlas.places(50)}
        self.assertEqual((ways[1, 24, 1, 9], ways[70, 96, 10, 1]), ([1], [59]))
        # Here the script picks the area by a number first.
        self.assertIn([65], [[lead[0] for lead in place.leads] for place in self.atlas.places(66)])

    def test_a_chest(self):
        crate = self.placed(58, 5164)
        self.assertEqual(crate.kind, "chest")
        title, rows = self.atlas.about_thing(58, crate)
        text = [row.text for row in rows]
        self.assertEqual((title, text.count("Poison")), ("Crate", 4))
        self.assertIn("Tells: “Cooking poisons -- use sparingly!”", text)

    def test_the_switch_and_the_panel(self):
        person, way = self.look(50, 206)
        self.assertIn("When talked to", person)
        self.assertIn("Can lead to area", way)


if __name__ == "__main__":
    unittest.main()
