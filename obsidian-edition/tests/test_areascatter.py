"""Plants, stones and bones thrown on a layout in clumps, in both games, and the editor's Scatter window."""
import copy
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dsloader import arealook, areas, areascatter, areawalls
from dsloader.areas import SQ, square
from test_areawalls import SL, WOTR, field

HOME = {"sl": 33, "wotr": 66}


class Ways(unittest.TestCase):
    def test_a_gap_stays_open(self):
        lane = {(x, 5) for x in range(20)}
        self.assertFalse(areascatter.keeps_ways(lane, {(8, 5)}))
        wide = lane | {(x, 6) for x in range(20)}
        self.assertTrue(areascatter.keeps_ways(wide, {(8, 5)}))
        self.assertFalse(areascatter.keeps_ways(wide - {(9, 6)}, {(8, 5)}))


@unittest.skipUnless(SL and WOTR, "needs both games")
class Games(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = areas.Stock(SL, "sl", WOTR), areas.Stock(WOTR, "wotr", SL)

    @staticmethod
    def foot(picks, row):
        x, y, _, _, ref = row
        pick = next(p for p in picks if p.ref == ref)
        return ((x - pick.left + pick.frame.w//2) // SQ,
                (y - pick.top + pick.frame.h - areascatter.FOOT) // SQ)

    def test_clumps_on_open_ground(self):
        inside = [(x, y) for x in range(4, 90) for y in range(4, 80)]
        for stock in self.stocks:
            layout = areawalls.draw(stock, field(stock), "house", [(20, 20), (50, 50)]).layout
            layout["arrivals"] = [[70, 40]]
            before = copy.deepcopy(layout)
            picks = areascatter.loose(stock, HOME[stock.game])[:5]
            thrown = areascatter.scatter(stock, layout, inside, picks, 4, seed=3)
            self.assertEqual(layout, before)
            self.assertGreater(thrown.count, 200)
            rows = [row for i, row in thrown.layout["objects"] if i is None]
            added = [row for row in rows if any(p.ref == row[4] for p in picks)]
            self.assertEqual(len(added), thrown.count)
            self.assertEqual(len(rows) - len(added), sum(bool(p.half) for row in added for p in picks if p.ref == row[4]))
            old, new = (stock.build(one)[0]["GMAP", layout["area"]] for one in (layout, thrown.layout))
            feet = [self.foot(picks, row) for row in added]
            for col, row in feet:
                self.assertLess(old[square(col, row)], 64)
                self.assertGreater(max(abs(col - 70), abs(row - 40)), 2)
            blocking = {p.ref for p in picks if p.habit.blocks}
            self.assertTrue(blocking)
            for (*_, ref), at in zip(added, feet):
                if ref in blocking:
                    self.assertGreaterEqual(new[square(*at)], 64)
            # Everywhere reached before but what a piece stands on is reached still.
            place = arealook.layout_map(stock, thrown.layout)
            whole = arealook.open_ground(arealook.layout_map(stock, layout))
            shut = sum(v >= 64 for v in new) - sum(v >= 64 for v in old)
            self.assertGreater(len(arealook.open_ground(place)), len(whole) - shut - 30)
            self.assertFalse([text for text, _ in arealook.warnings(stock, thrown.layout)
                              if any(words in text for words in ("evenly", "hides a wall", "half of a pair", "mirror"))])

    def test_a_cactus_comes_with_its_shadow(self):
        sl = self.stocks[0]
        # The five-finger shadow of area 33's tall cactus is an object of its own there, and no Pick.
        offered = {p.name: p for p in areascatter.loose(sl, 33)}
        self.assertNotIn("10178", offered)
        self.assertEqual(offered["9382"].half[0], -10178)
        layout = field(sl)
        thrown = areascatter.scatter(sl, layout, [(x, y) for x in range(30, 60) for y in range(30, 60)],
                                     [offered["9382"]], 4, seed=1).layout
        rows = [row for i, row in thrown["objects"] if i is None]
        self.assertEqual([row[4] for row in rows], [-9382, -10178] * (len(rows) // 2))
        self.assertFalse(arealook.unlike(arealook.layout_map(sl, thrown), arealook.customs(sl)))

    def test_no_piece_reaches_over_a_trigger(self):
        for stock, number in zip(self.stocks, (9263, 11319)):
            layout = dict(field(stock), triggers=[{"rect": [41, 40, 1, 1], "actions": [["message", "Here."]]}])
            pick = [p for p in areascatter.loose(stock, HOME[stock.game]) if abs(p.ref) == number]
            self.assertEqual(len(pick), 1)
            strip = [(x, 40) for x in range(36, 47)]
            shut = set()
            for seed in range(30):
                thrown = areascatter.scatter(stock, layout, strip, pick, 40, seed=seed)
                grid = stock.build(thrown.layout)[0]["GMAP", layout["area"]]
                shut |= {x for x in range(34, 49) if grid[square(x, 40)] >= 64}
            self.assertNotIn(41, shut)
            self.assertTrue({40, 42} <= shut)

    def test_from_the_other_game_and_the_isles(self):
        inside = [(x, y) for x in range(30, 60) for y in range(30, 60)]
        for stock, other in zip(self.stocks, reversed(self.stocks)):
            picks = areascatter.loose(stock, -HOME[other.game])[:2] + areascatter.isles(stock)[:2]
            thrown = areascatter.scatter(stock, field(stock), inside, picks, 8, seed=1)
            refs = [row[4] for i, row in thrown.layout["objects"] if i is None]
            self.assertTrue(any("game" in ref for ref in refs) and any("art" in ref for ref in refs))
            stock.build(thrown.layout)

    def test_both_games_offer_the_same_isles_pieces(self):
        for stock in self.stocks:
            self.assertEqual([p.name for p in areascatter.isles(stock)], list(areascatter.ISLES))

    def test_the_isles_pieces_shut_what_they_stand_on(self):
        """On ground with blocking of its own, and on a game's map as it comes, where the builder sees to it."""
        inside = [(x, y) for x in range(30, 90) for y in range(20, 80)]
        for stock in self.stocks:
            crate = [p for p in areascatter.isles(stock) if p.name == "crate"]
            mine = field(stock)
            theirs = {k: mine[k] for k in ("game", "area", "version", "name")} | {"source": HOME[stock.game]}
            for layout in (mine, theirs):
                thrown = areascatter.scatter(stock, layout, inside, crate, 4, seed=1).layout
                old, new = (stock.build(one)[0]["GMAP", layout["area"]] for one in (layout, thrown))
                shut = {(i % areas.COLS, i // areas.COLS) for i, v in enumerate(new) if v >= 64 > old[i]}
                rows = [row for i, row in thrown["objects"] if i is None]
                self.assertEqual(shut, {(x//SQ, y//SQ) for x, y, *_ in rows}
                                 | {((x+i)//SQ, y//SQ) for x, y, *_ in rows for i in (-4, 4)})

    def test_the_games_own_people_are_not_shut_in(self):
        for stock, source in zip(self.stocks, (4, 57)):
            layout = {"game": stock.game, "source": source, "area": min(areas.FREE[stock.game]), "version": 1}
            people = arealook.stock_map(stock, source).people
            at = {(x//SQ, y//SQ) for x, y in people}
            near = [(x+i, y+j) for x, y in at for i in range(-2, 3) for j in range(-2, 3)]
            picks = [p for p in areascatter.loose(stock, HOME[stock.game]) if p.habit.blocks]
            old = stock.build(layout)[0]["GMAP", layout["area"]]
            new = stock.build(areascatter.scatter(stock, layout, near, picks, 60, seed=1).layout)[0]["GMAP", layout["area"]]
            self.assertFalse([one for one in at if old[square(*one)] < 64 <= new[square(*one)]])

    def test_a_piece_whose_own_point_is_past_the_edge(self):
        """Object 3550 of the sequel hangs from a point 15 below its foot: on the last row the map couldn't be
        built (#1530)."""
        stock = self.stocks[1]
        layout = field(stock)
        pick = next(p for p in areascatter.loose(stock, 54) if p.ref == 3550)
        ground = areascatter.Ground(stock, layout, [(40, 97)])
        self.assertTrue(ground.takes(pick, 40*SQ + 8, 1552))
        self.assertFalse(ground.takes(pick, 40*SQ + 8, 1553))
        for seed in range(5):
            try:
                stock.build(areascatter.scatter(stock, layout, [(40, 97)], [pick], 4, seed=seed).layout)
            except ValueError as e:
                self.assertIn("Nothing fits there", str(e))

    def test_every_piece_along_the_edges(self):
        for stock in self.stocks:
            layout = field(stock)
            edge = [(x, y) for x in range(areas.COLS) for y in range(areas.ROWS)
                    if x in (0, areas.COLS - 1) or y in (0, 1, 2, areas.ROWS - 1)]
            for area in (HOME[stock.game], 54 if stock.game == "wotr" else 41):
                picks = areascatter.loose(stock, area)
                for seed in range(3):
                    stock.build(areascatter.scatter(stock, layout, edge, picks, 60, seed=seed).layout)

    def test_a_way_through_a_marked_square_stays(self):
        stock = self.stocks[0]
        layout = field(stock)
        layout["grid"] = [[x, y, 64 if y != 40 else 128 if x == 40 else 0] for x, y, _ in layout["grid"]]
        ground = areascatter.Ground(stock, layout, [(x, 40) for x in range(30, 50)])
        crate = next(p for p in areascatter.isles(stock) if p.name == "crate")
        self.assertFalse(ground.takes(crate, 39*SQ + 8, 40*SQ + 14))
        self.assertNotIn((40, 40), ground.free)

    def test_nothing_fits_in_a_wall(self):
        stock = self.stocks[0]
        layout = areawalls.draw(stock, field(stock), "rock", [(20, 20), (50, 50)]).layout
        picks = areascatter.loose(stock, 33)[:1]
        with self.assertRaisesRegex(ValueError, "Nothing fits"):
            areascatter.scatter(stock, layout, [(30, 30), (31, 30)], picks, 4)
        with self.assertRaisesRegex(ValueError, "Choose what"):
            areascatter.scatter(stock, layout, [(5, 5)], [], 4)

    def test_window(self):
        try:
            import tkinter as tk
            root = tk.Tk()
        except (ImportError, RuntimeError) as error:
            self.skipTest(f"No Tk: {error}")
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        from dsloader.editor import Editor
        for stock in self.stocks:
            editor = Editor(root) if stock.game == "sl" else editor
            editor.start(stock, field(stock))
            window = editor.draw_with(editor.scattering)
            window.start()  # nothing chosen, so the window stays
            self.assertTrue(window.winfo_exists())
            for area in (0, -HOME[stock.other_game], HOME[stock.game]):
                window.show(area)
                window.click(SimpleNamespace(x=20, y=20))
            self.assertEqual(len(editor.scattering.picks), 3)
            window.click(SimpleNamespace(x=20, y=20))
            self.assertEqual(len(editor.scattering.picks), 2)
            window.start()
            before = copy.deepcopy(editor.layout)
            at = [SimpleNamespace(x=x, y=y, state=0) for x, y in ((200, 200), (700, 210), (690, 600), (210, 590))]
            editor.press(at[0])
            for event in at[1:]:
                editor.drag(event)
            editor.release(at[-1])
            self.assertIn("pieces set down", editor.status.get())
            editor.undo()
            self.assertEqual(editor.layout, before)
            editor.escape()
            self.assertIsNone(editor.drawing)


if __name__ == "__main__":
    unittest.main()
