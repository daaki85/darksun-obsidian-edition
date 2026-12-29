"""Several drawn doors on a map, to the game's own maps and to added ones, on the players' real game files."""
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
from dsloader import areacheck, areaeditmaps, areahooks, areas, areaset, areastory, gff, gpl, kalzith, ravager

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
COPY = {"sl": (2, 3), "wotr": (50, 56)}  # two of the game's own maps


def door(there, x, **more):
    """A door at column X to the map THERE."""
    return {"from": there, "inside": [x, 32, 2, 1], "enter": [x, 30], "outside": [x, 40, 2, 1], "leave": [x, 42], **more}


class Lists(unittest.TestCase):
    def test_one_door_is_no_list(self):
        """As it was written before a map could have several: an older Loader still reads it."""
        layout = {}
        first = areas.with_door(layout, 0, door(20, 40))
        self.assertEqual((layout, first), ({}, {"door": door(20, 40)}))
        both = areas.with_door(first, 1, door(3, 50))
        self.assertEqual(both["door"], [door(20, 40), door(3, 50, id=2)])
        areas.put_doors(both, both["door"][1:])
        self.assertEqual(both["door"], door(3, 50, id=2))  # (what its saves call it stays)
        self.assertEqual(areas.with_door(both, 1, door(3, 60))["door"][1]["id"], 3)
        areas.put_doors(both, [])
        self.assertEqual((both, areas.doors(both)), ({}, []))

    def test_a_door_drawn_again_keeps_its_id(self):
        layout = {"door": [door(20, 40, cleanup=True), door(20, 50, cleanup=True, id=2)]}
        self.assertEqual(areas.with_door(layout, 1, door(20, 60))["door"][1], door(20, 60, cleanup=True, id=2))
        self.assertEqual(areas.with_door(layout, 1, door(3, 60))["door"][1], door(3, 60, id=2))


@unittest.skipUnless(all(GAMES.values()), "needs both games")
class Doors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {game: areas.Stock(GAMES[game], game, GAMES["wotr" if game == "sl" else "sl"]) for game in GAMES}

    def pair(self, game):
        """Two maps: the first has a door to the second and two to the game's own, the second a person who may be there."""
        stock, (source, other) = self.stocks[game], COPY[game]
        first, second = sorted(areas.FREE[game])[-2:]
        word = areastory.pool(stock)[-1]
        who = 105 if game == "sl" else 54
        one = {"version": 1, "game": game, "source": source, "area": first, "name": "One",
               "door": [door(source, 40), door(second, 50, id=2), door(other, 60, id=3)]}
        two = {"version": 1, "game": game, "source": source, "area": second, "name": "Two",
               "flags": {"Roll": {"number": word, "bit": 3}}, "objects": [[None, [800, 500, 0, 0, who]]],
               "actors": [{"at": [800, 500, who], "mood": "peaceful", "group": "guest"}],
               "encounter": {"visit": "Roll", "chance": 50, "group": "guest", "every": True}}
        return one, two

    def install(self, game, tmp, layouts):
        """(the scripts a start makes with LAYOUTS, what it left out)."""
        folder = Path(tmp, game)
        folder.mkdir(exist_ok=True)
        for file in folder.iterdir():
            file.unlink()
        for name, layout in layouts.items():
            (folder / name).write_text(json.dumps(layout))
        stock = self.stocks[game]
        copies = {"GPLDATA.GFF": ravager.SCRIPT_COPY, "OBJEX.GFF": ravager.OBJECTS_COPY} if game == "wotr" else {
            "GPLDATA.GFF": kalzith.SCRIPTS_FILE, "SEGOBJEX.GFF": areas_objects()}
        for source, target in copies.items():
            Path(tmp, target).write_bytes(Path(stock.files[source]).read_bytes())
        with patch.object(areas, "LAYOUTS", Path(tmp)):
            areas.install(stock.folder, tmp, game, stock.other_folder)
        return gff.read_gff(Path(tmp, copies["GPLDATA.GFF"]).read_bytes()), list(areas.LEFT_OUT)

    def ways(self, chunks, area):
        """{a box on AREA: (its row in the table of entries, the map and square it leads to, the flags it clears)}."""
        fields = areahooks.fields(chunks)
        rows = {(at, script): n for n, at, script in kalzith.ENTRY.iter_unpack(chunks[kalzith.ENTRIES])}
        found = {}
        for op in gpl.decode(chunks["MAS ", area], fields):
            if op.code != 0x6A or op.args[5][1] not in (80, 39):
                continue
            x, y, w, h, at, script, _ = (a[1] for a in op.args)
            code = gpl.decode(chunks["GPL ", script], fields)
            here = next((i for i, o in enumerate(code) if o.at == at), None)
            if here is None or (at, script) not in rows:
                continue
            clears = 0
            while code[here].code == 0x16:
                clears, here = clears + 1, here + 1
            if code[here].code == 0x5E:
                found[x, y, w, h] = rows[at, script], tuple(a[1] for a in code[here].args[1:4]), clears
        return found

    def test_doors_to_every_kind_of_map_in_either_order(self):
        for game in GAMES:
            one, two = self.pair(game)
            for names in ("a.json", "b.json"), ("b.json", "a.json"):
                with self.subTest(game, names=names), tempfile.TemporaryDirectory() as tmp:
                    chunks, left = self.install(game, tmp, dict(zip(names, (one, two))))
                    self.assertEqual(left, [])
                    here = self.ways(chunks, one["area"])
                    self.assertEqual({box: to for box, (_, to, _) in here.items()},
                                     {tuple(d["inside"]): (d["from"], *d["leave"]) for d in one["door"]})
                    rows = [row for row, _, _ in here.values()]
                    for d in one["door"]:
                        there = self.ways(chunks, d["from"])[tuple(d["outside"])]
                        rows.append(there[0])
                        self.assertEqual(there[1:], ((one["area"], *d["enter"]), int(d["from"] == two["area"])))
                    self.assertEqual(len(set(rows)), 6)

    def test_a_map_goes_with_the_one_its_door_leads_to(self):
        for game in GAMES:
            one, two = self.pair(game)
            with self.subTest(game), tempfile.TemporaryDirectory() as tmp:
                _, left = self.install(game, tmp, {"a.json": one})
                self.assertEqual(len(left), 1)
                self.assertIn(f"A door leads to map {two['area']}", left[0])
                # (the other is there and can't be built)
                chunks, left = self.install(game, tmp, {"a.json": one, "b.json": {**two, "requires": ["c.json"]}})
                self.assertIn("a.json (requires b.json)", " ".join(left))
                self.assertFalse(self.ways(chunks, COPY[game][0]).get((40, 40, 2, 1)))

    def test_the_other_doors_keep_their_rows(self):
        """A save knows a door's box by its row in the table, so a door taken out may not move the others."""
        for game in GAMES:
            one, two = self.pair(game)
            with self.subTest(game), tempfile.TemporaryDirectory() as tmp:
                before = self.ways(self.install(game, tmp, {"a.json": one, "b.json": two})[0], one["area"])
                fewer = copy.deepcopy(one)
                areas.put_doors(fewer, fewer["door"][1:])
                after = self.ways(self.install(game, tmp, {"a.json": fewer, "b.json": two})[0], one["area"])
                self.assertEqual({box: row for box, (row, *_) in after.items()},
                                 {box: row for box, (row, *_) in before.items() if box != (40, 32, 2, 1)})

    def test_doors_that_would_send_the_party_straight_on(self):
        stock = self.stocks["sl"]
        one, two = self.pair("sl")
        for wrong, says in (([door(2, 40), door(3, 50, id=2, enter=[41, 32])], "outside the doorway"),
                            ([door(2, 40), door(2, 50, id=2, leave=[41, 40])], "outside the doorway"),
                            ([door(2, 40), door(3, 50)], "its own id"),
                            (door(one["area"], 40), "another map"), (door(two["area"], 40), "isn't there")):
            with self.subTest(says), self.assertRaisesRegex(ValueError, says):
                areas.doorway(dict(stock.scripts), {**one, "door": wrong}, find=lambda n: None)

    def test_an_arrival_on_another_maps_door(self):
        """The map built first stays, the other is left out: whichever has the arrival, on an added map or one of the game's."""
        for game in GAMES:
            one, two = self.pair(game)
            source, other = COPY[game]
            clashes = {
                # the first map's door has its far box where the second's own door brings the party in
                "arrival": (one, {**two, "door": door(other, 70, enter=[50, 40])}),
                # the second map's own box lies where the first's door brings the party
                "box": (one, {**two, "door": door(other, 70, inside=[50, 42, 2, 1])}),
                # two maps with a door each on one of the game's maps
                "stock": ({**one, "door": door(source, 40)}, {**two, "door": door(source, 70, leave=[41, 40])}),
            }
            for what, (first, last) in clashes.items():
                for names in ("a.json", "b.json"), ("b.json", "a.json"):
                    with self.subTest(game, what=what, names=names), tempfile.TemporaryDirectory() as tmp:
                        chunks, left = self.install(game, tmp, dict(zip(names, (first, last))))
                        self.assertRegex(left[0], "b.json .*(The arrival square|brings the party to)")
                        a, b = (first, last) if names[0] == "a.json" else (last, first)
                        needs = any(d["from"] == b["area"] for d in areas.doors(a))  # (it goes with the map it leads to)
                        self.assertEqual(len(left), 1 + needs)
                        self.assertEqual(("MAS ", a["area"]) in chunks, not needs)
                saved = lambda game, **_: iter([(Path("a.json"), first), (Path("b.json"), last)])
                with patch.object(areas, "saved_layouts", saved):
                    for layout in first, last:
                        with self.assertRaisesRegex(ValueError, "The arrival square|brings the party to"):
                            areas.apart(layout)
            with patch.object(areas, "saved_layouts", lambda game, **_: iter([(Path("a.json"), one), (Path("b.json"), two)])):
                areas.apart(one)
                areas.apart(two)


    def test_checks_follow_the_doors(self):
        """A map only another's door leads to has a way in, and a blocked end on an added map is told of."""
        for game in GAMES:
            stock = self.stocks[game]
            one, two = self.pair(game)
            source = COPY[game][0]
            grid = stock.region(source)["GMAP", source]
            free = [[i % areas.COLS, i // areas.COLS] for i, v in enumerate(grid) if v == 0]
            wall = next([i % areas.COLS, i // areas.COLS] for i, v in enumerate(grid) if v >= 192)
            for leave, blocked in ((free[0], False), (wall, True)):
                with self.subTest(game, blocked=blocked):
                    way = {"from": two["area"], "inside": [*free[1], 1, 1], "enter": free[0], "outside": [*free[1], 1, 1],
                           "leave": leave}
                    if leave == free[1]:
                        continue
                    rows = areaset.check(stock, {"a.json": {**one, "door": way}, "b.json": two})
                    text = [row.text for row in rows]
                    self.assertFalse([t for t in text if "No way in" in t or "leads nowhere" in t], text)
                    ends = [row.finding.neighbour for row in rows if "Arrival leave" in row.text]
                    self.assertEqual(ends, [two["area"]] * blocked, text)

    def test_a_flag_another_map_tests_is_no_mistake(self):
        one, two = self.pair("sl")
        word = areastory.pool(self.stocks["sl"])[-2]
        one.update(flags={"Seen": {"number": word, "bit": 0}, "Lost": {"number": word, "bit": 1}}, triggers=[
            {"rect": [1, 1, 1, 1], "actions": [{"set": "Seen"}, {"set": "Lost"}]}], arrivals=[[5, 5]])
        two.update(shared={"Seen": "a.json"}, requires=["a.json"], triggers=[
            {"rect": [1, 1, 1, 1], "if": "Seen", "actions": [{"message": "Hello."}]}])
        layouts = {"a.json": one, "b.json": two}
        self.assertEqual(areaset.abroad(layouts, "a.json"), {"Seen"})
        region = self.stocks["sl"].build(one)[0]
        with patch.object(areas, "added", lambda game, n: two if n == two["area"] else None):
            text = [f.text for f in areacheck.check(self.stocks["sl"], one, region, {"Seen"})]
        self.assertEqual([t for t in text if "never tested" in t], ["Trigger at 1, 1  Lost changes but is never tested"])
        text = [row.text for row in areaset.check(self.stocks["sl"], layouts)]
        self.assertEqual([t for t in text if "test" in t], ["a.json  Lost is set, but no map ever tests it"])


@unittest.skipUnless(all(GAMES.values()), "needs both games")
class Drawing(unittest.TestCase):
    """The same in the editor's window."""
    root, pair = None, Doors.pair
    setUpClass = classmethod(Doors.setUpClass.__func__)

    def open(self, game, tmp, layout, name="a.json"):
        import tkinter as tk
        from dsloader import editor
        if self.root:
            self.root.destroy()
            self.root = None
        try:
            root = self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.boxes = []
        for kind in "showerror", "askyesno":
            box = patch.object(editor.messagebox, kind, side_effect=lambda *a, **k: self.boxes.append(a))
            box.start()
            self.addCleanup(box.stop)
        window = editor.Editor(root)
        window.start(self.stocks[game], copy.deepcopy(layout), Path(tmp, game, name))
        root.update()
        return window

    def tearDown(self):
        if self.root:
            self.root.destroy()
            self.root = None

    def folder(self, game, **layouts):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        Path(tmp.name, game).mkdir()
        for name, layout in layouts.items():
            Path(tmp.name, game, name + ".json").write_text(json.dumps(layout))
        place = patch.object(areas, "LAYOUTS", Path(tmp.name))
        place.start()
        self.addCleanup(place.stop)
        return tmp.name

    def widgets(self, window, kind):
        found = [window.root]
        for widget in found:
            found += widget.winfo_children()
        return [w for w in found if type(w).__name__ == kind]

    def button(self, window, label):
        next(w for w in self.widgets(window, "Button") if w["text"] == label).invoke()

    def stroke(self, window, first, last=None):
        window.map.xview_moveto(0)
        window.map.yview_moveto(0)
        at = lambda col, row: SimpleNamespace(x=col*16*window.zoom + 4, y=row*16*window.zoom + 4, state=0)
        window.press(at(*first))
        window.drag(at(*(last or first)))
        window.release(at(*(last or first)))

    def test_a_second_door_to_a_map_of_ones_own(self):
        for game in GAMES:
            with self.subTest(game):
                one, two = self.pair(game)
                one["door"] = first = door(COPY[game][0], 40)
                window = self.open(game, self.folder(game, a=one, b=two), one)
                self.assertIn(two["area"], window.neighbours())
                self.assertNotIn(one["area"], window.neighbours())
                self.assertEqual(areaeditmaps.label(game, two["area"]), f"{two['area']}  Two")
                with patch.object(window.menu, "show"):
                    window.draw_with(window.doors)
                with patch.object(areaeditmaps, "pick", return_value=two["area"]), \
                        patch.object(window.doors, "open_ground", return_value=True):
                    self.button(window, "Draw another door")
                    for step in ((50, 32), (52, 32)), ((50, 30),), ((50, 40), (52, 40)), ((50, 42),):
                        self.stroke(window, *step)
                self.assertEqual((self.boxes, window.layout["door"]), ([], [first, {
                    "from": two["area"], "inside": [50, 32, 3, 1], "enter": [50, 30], "outside": [50, 40, 3, 1],
                    "leave": [50, 42], "id": 2}]))
                self.assertEqual((window.door_focus, window.neighbour), (1, 0))
                self.assertEqual(set(window.marks), {("inside", 0), ("enter", 0), ("inside", 1), ("enter", 1)})
                window.flip()  # (the door just drawn, on the added map as it was saved)
                self.assertEqual((window.number, set(window.marks)), (two["area"], {("outside", 1), ("leave", 1)}))
                self.assertFalse(window.view.offered())
                window.flip()
                window.next_door()
                self.assertEqual(window.door_focus, 0)
                window.flip()
                self.assertEqual(window.number, COPY[game][0])
                window.flip()
                window.remove_door(0)
                self.assertEqual(window.layout["door"]["id"], 2)
                window.undo()
                self.assertEqual(len(window.layout["door"]), 2)

    def test_a_map_whose_neighbour_is_gone_still_opens(self):
        one, two = self.pair("sl")
        window = self.open("sl", self.folder("sl", a=one), one)
        self.assertEqual(window.layout, one)
        window.door_focus = 1
        window.flip()
        self.assertEqual((window.neighbour, len(self.boxes)), (0, 1))
        self.assertTrue([f for f in areacheck.check(window.stock, one, window.region) if "leads nowhere" in f.text])

    def test_a_map_gets_its_name(self):
        for game, long in (("sl", 31), ("wotr", 16)):
            with self.subTest(game):
                one = {**self.pair(game)[1], "name": "Old"}
                window = self.open(game, self.folder(game), one)
                for typed, name in ((None, "Old"), ("x" * long, "Old"), ("Zhak \u2620", "Old"), (" The Pit ", "The Pit")):
                    with patch.object(window.menu, "ask", return_value=typed):
                        window.rename()
                    self.assertEqual(window.layout.get("name"), name)
                self.assertEqual(len(self.boxes), 2)
                window.undo()
                self.assertEqual(window.layout["name"], "Old")
                with patch.object(window.menu, "ask", return_value=""):
                    window.rename()
                self.assertEqual(window.layout.get("name"), None if game == "sl" else "Old")


def areas_objects():
    from dsloader import icons
    return icons.OBJECTS_FILE


if __name__ == "__main__":
    unittest.main()
