"""Copying a piece of one of the games' own maps onto a layout, on the players' real game files."""
import copy
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areacheck, areacoast, areapiece, areas, regionmap as art  # noqa: E402
from tests.test_areacoast import oval, silt  # noqa: E402
from tests.test_areahooks import GAMES  # noqa: E402

SL, WOTR = GAMES["sl"], GAMES["wotr"]
HOUSE = 3, (22, 20, 18, 18)  # a stone house of area 3, its walls in the grid
HUT = 50, (0, 30, 15, 17)  # a house in Tyr, its walls all scenery


def blank(game, source, area, fill=1):
    return {"game": game, "source": source, "area": area, "version": 1, "name": "Test", "fill": fill}


def drawn(stock, layout):
    imports = areaart.Imports(stock)
    region, extra = stock.build(layout, borrowed=imports)
    return region, art.render(art.Files(chunks=[region, extra, imports.chunks, stock.objects]), tint_alpha=0)


def shown_walls(stock, layout):
    """{square: its wall picture}."""
    region, extra = stock.build(layout)
    grid = region["GMAP", layout["area"]]
    return {i: extra["WALL", layout["area"]*100 + (v & 31) - 1] for i, v in enumerate(grid) if v & 31}


@unittest.skipUnless(SL, "needs Shattered Lands")
class ShatteredLands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl", WOTR)

    def test_same_picture_on_a_map_of_the_same_colours(self):
        """Every pixel of the bare walls and floor, with the wall pictures under new numbers."""
        area, rect = HOUSE
        piece = areapiece.lift(self.stock, area, rect)
        layout = blank("sl", 2, 12)
        before = copy.deepcopy(layout)
        put = areapiece.place(self.stock, layout, piece, 40, 40)
        self.assertEqual(layout, before)
        self.assertEqual(len(put.squares), 18*18)
        self.assertNotIn("remap tiles", put.layout)
        region, picture = drawn(self.stock, put.layout)
        wanted = areapiece.pictured(self.stock, area)
        x, y = rect[:2]
        # The house's west side and front, clear of what overhangs from outside the box and of the villager.
        for box in ((1, 1, 6, 13), (2, 13, 9, 17)):
            a, b, c, d = (n*16 for n in box)
            self.assertEqual(picture.crop((640+a, 640+b, 640+c, 640+d)).tobytes(),
                             wanted.crop((x*16+a, y*16+b, x*16+c, y*16+d)).tobytes())
        grid, own = region["GMAP", 12], self.stock.region(3)["GMAP", 3]
        for col in range(18):
            for row in range(18):
                self.assertEqual(grid[areas.square(40+col, 40+row)] & 0xe0, own[areas.square(x+col, y+row)] & 0xe0)
        self.assertLessEqual(put.left, 255 - len(put.tiles))
        self.assertEqual(put.left, 255 - len(areapiece.designs(self.stock, put.layout)))

    def test_the_designs_counted_are_the_designs_built(self):
        """On Merchants' Isle a set lies over a ground of one tile, on the village's over grounds of four."""
        for name in ("merchants-isle", "tribe-village"):
            layout = json.loads((Path(__file__).parents[1] / "areas/sl" / (name + ".json")).read_bytes())
            layout.pop("shadows")  # A shaded square's own picture is not a design.
            borrowed = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=borrowed)
            # Past 240 the build shows the likest as one (areatiles.fold); each is still a design.
            built = len(set(region["RMAP", layout["area"]])) + len(borrowed.folded)
            self.assertEqual(len(areapiece.designs(self.stock, layout)), built, name)

    def test_trimmed_keeps_the_room_and_drops_the_ground_round_it(self):
        area, rect = HOUSE
        whole = areapiece.lift(self.stock, area, rect)
        piece = whole.trimmed()
        self.assertIn((7, 10), piece.ground)  # the floor inside
        self.assertNotIn((17, 17), piece.ground)
        self.assertNotIn((14, 1), piece.ground)
        self.assertEqual(whole.toggled(piece, (7, 10)).ground.keys(), piece.ground.keys() - {(7, 10)})
        self.assertIn((17, 17), whole.toggled(piece, (17, 17)).ground)
        self.assertEqual(whole.toggled(whole.toggled(piece, (7, 10)), (7, 10)), piece)

    def test_other_colours(self):
        """Onto pale sand: the tiles, wall pictures and scenery all take the nearest of its colours."""
        area, rect = HOUSE
        put = areapiece.place(self.stock, blank("sl", 9, 36), areapiece.lift(self.stock, area, rect), 40, 40)
        self.assertTrue(put.layout["remap tiles"])
        self.assertTrue(put.layout["recolour"]["3"])
        _, picture = drawn(self.stock, put.layout)
        wanted = areapiece.pictured(self.stock, area).crop((22*16, 20*16, 40*16, 38*16))
        got = picture.crop((640, 640, 640+18*16, 640+18*16))
        # The same without the change: green and purple stones.
        plain = {k: v for k, v in put.layout.items() if k not in ("remap tiles", "recolour")}
        raw = drawn(self.stock, plain)[1].crop((640, 640, 640+18*16, 640+18*16))

        def away(picture):
            return sum(abs(a-b) for p, q in zip(picture.getdata(), wanted.getdata()) for a, b in zip(p, q))
        self.assertLess(away(got) * 2, away(raw))

    def test_older_imports_keep_their_colours(self):
        layout = dict(blank("sl", 9, 36), tiles=[[1, 1, 3, 2]])
        put = areapiece.place(self.stock, layout, areapiece.lift(self.stock, 3, (22, 20, 4, 4)), 40, 40)
        self.assertNotIn("remap tiles", put.layout)
        self.assertTrue(any("colours" in note for note in put.notes))

    def test_your_scenery_under_it_goes_and_people_stay(self):
        layout = blank("sl", 2, 12)
        layout["objects"] = [[None, [45*16, 45*16, 0, 0, -9013]], [None, [60*16, 60*16, 0, 0, -9013]],
                             [None, [46*16, 45*16, 0, 0, -9013]]]
        layout["actors"] = [{"at": [46*16, 45*16, 9013], "use": {"text": "Hello."}}]
        put = areapiece.place(self.stock, layout, areapiece.lift(self.stock, 3, (22, 20, 18, 18)), 40, 40)
        self.assertEqual([row[1][:2] for row in put.layout["objects"][:2]], [[960, 960], [736, 720]])
        kept = areapiece.place(self.stock, layout, areapiece.lift(self.stock, 3, (22, 20, 18, 18)), 40, 40, clear=False)
        self.assertEqual(kept.layout["objects"][:3], layout["objects"])

    def test_a_wall_brush_leaves_the_maps_other_walls(self):
        layout, use = silt(self.stock)
        layout = areacoast.draw(self.stock, layout, "ground", oval(40, 40, 20, 12), use).layout
        at = areas.square(3, 3)
        before = shown_walls(self.stock, layout)
        for area, n in ((10, 1), (5, 1), (layout["source"], 1)):
            value = areapiece.wall_value(self.stock, layout, area, 192 + n)
            layout["grid"] = [r for r in layout["grid"] if r[:2] != [3, 3]] + [[3, 3, value]]
            after = shown_walls(self.stock, layout)
            self.assertEqual({i: chunk for i, chunk in after.items() if i != at}, before)
            if area == 10:
                self.assertEqual(after[at], self.stock.scripts["WALL", area*100 + n - 1])
        self.assertEqual(len(layout["walls"]), len({tuple(r) for r in layout["walls"]}))

    def test_refusals(self):
        piece = areapiece.lift(self.stock, 3, (22, 20, 18, 18))
        with self.assertRaisesRegex(ValueError, "runs off"):
            areapiece.place(self.stock, blank("sl", 2, 12), piece, 120, 40)
        with self.assertRaisesRegex(ValueError, "new tile pictures"):
            areapiece.place(self.stock, {"game": "sl", "source": 33, "area": 33, "version": 1},
                            areapiece.lift(self.stock, 9, (50, 10, 40, 40)), 40, 40)
        with self.assertRaisesRegex(ValueError, "inside the map"):
            areapiece.lift(self.stock, 3, (120, 20, 18, 18))

    def test_what_comes_along(self):
        self.assertTrue(areacheck.fixture(self.stock, 2191))  # a door
        self.assertFalse(areapiece.stays(self.stock, 9013, False))  # a cactus, no record at all
        self.assertTrue(areapiece.stays(self.stock, 2191, True))
        self.assertFalse(areapiece.stays(self.stock, 2191, False))
        whole = areapiece.lift(self.stock, 3, (0, 0, 128, 98))
        people = [r for r in areas.OBJECT.iter_unpack(self.stock.region(3)["ETAB", 3])
                  if areapiece.stays(self.stock, abs(r[4]), False)]
        self.assertEqual(whole.left_out, len(people))
        self.assertGreater(len(people), 5)


@unittest.skipUnless(SL and WOTR, "needs both games")
class BothGames(unittest.TestCase):
    def test_wake_house_between_wake_maps_and_into_shattered_lands(self):
        area, rect = HUT
        wake, sl = areas.Stock(WOTR, "wotr", SL), areas.Stock(SL, "sl", WOTR)
        fill = next(n for kind, n in sorted(wake.region(58)) if kind == "TILE" and n)
        free = min(areas.FREE["wotr"])
        for stock, layout, sign in ((wake, blank("wotr", 58, free, fill), 1), (sl, blank("sl", 9, 36), -1)):
            piece = areapiece.lift(stock, sign*area, rect).trimmed()
            self.assertIn((7, 8), piece.ground)
            self.assertNotIn((7, 0), piece.ground)
            self.assertGreater(len(piece.things), 20)
            put = areapiece.place(stock, layout, piece, 40, 40)
            region, _ = drawn(stock, put.layout)
            self.assertEqual(len(region["ETAB", layout["area"]]) // 8 -
                             len(stock.region(layout["source"])["ETAB", layout["source"]]) // 8, len(piece.things))
            self.assertTrue(put.layout["recolour"][str(sign*area)])

    def test_a_shadow_stays_while_its_decoration_does(self):
        """Two decorations at one pixel: only the one taken away loses its shadow."""
        sl, wake = areas.Stock(SL, "sl", WOTR), areas.Stock(WOTR, "wotr", SL)
        for stock, source, own, ours, at in ((sl, 2, -9000, -9001, [1850, 12]), (wake, 50, 9220, 9221, [1070, 43])):
            rows = list(areas.OBJECT.iter_unpack(stock.region(source)["ETAB", source]))
            index = next(i for i, row in enumerate(rows) if [*row[:2], row[4]] == [*at, own])
            square = at[0]//16, at[1]//16
            shadows = [[*at, abs(own)], [*at, abs(ours)]]
            free = min(areas.FREE[stock.game])

            def cleared(objects, scenery):
                layout = dict(blank(stock.game, source, free), objects=objects, shadows={"scenery": scenery})
                stock.build(layout, borrowed=areaart.Imports(stock))
                areapiece.cleared(stock, layout, {square})
                stock.build(layout, borrowed=areaart.Imports(stock))  # Every shadow left has its decoration.
                return layout["shadows"]["scenery"]
            added = [None, [*at, 0, 0, ours]]
            self.assertEqual(cleared([added], shadows), shadows[:1])
            # A second one like the map's own goes, and the map's own keeps the shadow the two shared.
            self.assertEqual(cleared([[None, [*at, 0, 0, own]]], shadows[:1]), shadows[:1])
            # With the map's own taken away or moved off, nothing is left there to throw it.
            for moved in (None, [at[0], at[1]+64, 0, 0, own]):
                self.assertEqual(cleared([[index, moved], [None, [*at, 0, 0, own]]], shadows[:1]), [])
            # One of the map's own moved here stays, and so does its shadow.
            other = next(i for i, row in enumerate(rows) if i != index and not areapiece.stays(stock, abs(row[4]), False)
                         and abs(row[4]) not in (abs(own), abs(ours)))
            row = [*at, *rows[other][2:]]
            self.assertEqual(cleared([[other, row], added], [[*at, abs(row[4])], shadows[1]]), [[*at, abs(row[4])]])

    def test_wall_pictures_have_no_place_in_wake(self):
        wake = areas.Stock(WOTR, "wotr", SL)
        with self.assertRaisesRegex(ValueError, "wall pictures"):
            areapiece.place(wake, blank("wotr", 50, min(areas.FREE["wotr"])), areapiece.lift(wake, -3, HOUSE[1]), 40, 40)

    def test_window(self):
        try:
            import tkinter as tk
            from tkinter import ttk
            root = tk.Tk()
        except (ImportError, RuntimeError) as error:
            self.skipTest(f"No Tk: {error}")
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        from dsloader.areaeditpiece import HELP
        from dsloader.editor import Editor
        editor = Editor(root)
        editor.start(areas.Stock(SL, "sl", WOTR), blank("sl", 2, 12))
        editor.pieces.last = HOUSE[0]
        told, caption = [], editor.menu.caption  # (what the line under the map says, drawn as a picture)

        def tell(widget, text, *colour):
            if text == HELP or "pieces of scenery" in text:
                told.append(text)
            caption(widget, text, *colour)
        editor.menu.caption = tell
        window = editor.copy_piece()
        root.update()
        x, y, w, h = HOUSE[1]
        canvas = window.canvas
        for name, col, row in (("<Button-1>", x, y), ("<B1-Motion>", x+w-1, y+h-1), ("<ButtonRelease-1>", x+w-1, y+h-1)):
            canvas.event_generate(name, x=int(col*16+8-canvas.canvasx(0)), y=int(row*16+8-canvas.canvasy(0)))
        self.assertIn("pieces of scenery", told[-1])
        # Another map: nothing is marked there, and the count of the first is gone (#1554).
        menus = lambda widget: [found for child in widget.winfo_children() for found in (
            *([child] if isinstance(child, ttk.Combobox) else []), *menus(child))]
        first = menus(window)[0].get()
        for label in (next(label for label in menus(window)[0].cget("values") if label != first), first):
            pick = menus(window)[0]
            pick.set(label)
            pick.event_generate("<<ComboboxSelected>>")
            root.update()
            self.assertEqual(told[-1], HELP)
        for name, col, row in (("<Button-1>", x, y), ("<B1-Motion>", x+w-1, y+h-1), ("<ButtonRelease-1>", x+w-1, y+h-1)):
            canvas.event_generate(name, x=int(col*16+8-canvas.canvasx(0)), y=int(row*16+8-canvas.canvasy(0)))
        window.take()
        self.assertEqual(editor.pieces.carried.piece.rect, HOUSE[1])
        before = copy.deepcopy(editor.layout)
        editor.press(SimpleNamespace(x=320, y=320, state=0))
        self.assertIn("Set down", editor.status.get())
        self.assertGreater(len(editor.layout["tiles"]), 200)
        editor.undo()
        self.assertEqual(editor.layout, before)
        editor.pieces.drop()
        self.assertIsNone(editor.pieces.carried)


if __name__ == "__main__":
    unittest.main()
