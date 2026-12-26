"""Cliffs drawn on a layout, in both games, and the editor's Cliffs window."""
import copy
import json
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areacoast, areas, ravshine, regionmap
from dsloader.areacliffs import FACE, LAND, Terrain
from dsloader.areas import COLS, ROWS

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
GROUND = {"sl": (33, [166, 167, 175, 176], [151, 152, 173, 159]), "wotr": (65, [2, 3, 4, 5], [6, 7, 8, 9])}


def oval(col, row, across, down):
    return [(x, y) for y in range(ROWS) for x in range(COLS) if math.hypot((x-col)/across, (y-row)/down) <= 1]


def silt(stock):
    """A map of low ground alone, and its grounds."""
    source, land, low = GROUND[stock.game]
    count = len(stock.region(source)["ETAB", source]) // areas.OBJECT.size
    layout = {"game": stock.game, "source": source, "area": min(areas.FREE[stock.game]), "version": 1, "name": "Coast",
              "fill": low[0], "objects": [[i, None] for i in range(count)],
              "tiles": [[x, y, source, low[x % 2 + y % 2 * 2]] for y in range(ROWS) for x in range(COLS)],
              "grid": [[x, y, 64] for y in range(ROWS) for x in range(COLS)]}
    land, low = ([[source, t] for t in four] for four in (land, low))
    return layout, areacoast.Grounds(land, low, areacoast.rock_ramp(stock, layout))


class Lines(unittest.TestCase):
    def test_slabs_keep_to_one_row_a_pair_and_cover_the_outline(self):
        squares = oval(60, 40, 40, 24)
        slabs = areacoast.slabs(squares)
        self.assertGreater(len(slabs), 3)
        self.assertGreater(len({north[0] for north, _, _ in slabs}), 3)  # notched, not one straight side
        for north, south, ends in slabs:
            self.assertEqual(ends, "LR")
            for line in (north, south):
                self.assertTrue(all(abs(a[1] - b[1]) <= 1 for a, b in zip(line, line[1:])))
            self.assertTrue(all(a[1] < b[1] for a, b in zip(north, south)))
        self.assertNotEqual([n[0][1] for n, _, _ in slabs], [n[-1][1] for n, _, _ in slabs])  # no mirror image

    def test_an_outline_over_the_edge_runs_off_the_map(self):
        ends = {ends for _, _, ends in areacoast.slabs([(x, y) for x in range(40) for y in range(30)])}
        self.assertEqual(ends, {"-R"})

    def test_a_steep_coast_reaches_the_edge_of_the_map(self):
        for squares in ([(x, y) for y in range(10, 60) for x in range(min(COLS, (60-y)*2))],
                        [(x, y) for y in range(10, 50) for x in range(COLS - 1 - (y-10)*2, COLS)]):
            for shape in ("ground", "crag"):
                land = Terrain()
                areacoast.lay(land, shape, squares)
                self.assertGreater(sum(kind == FACE for row in land.kind for kind in row), 40)

    def test_ground_leaves_nothing_of_a_face_it_covers(self):
        land = Terrain()
        areacoast.lay(land, "ground", oval(60, 40, 40, 24))
        for x, y in [(x, y) for y in range(1, ROWS-1) for x in range(COLS) if land.kind[y][x] == LAND]:
            if land.kind[y+1][x] == LAND:
                self.assertFalse(land.rock[y][x], (x, y))
                if not land.wall[y-1][x]:
                    self.assertFalse(land.shut[y][x], (x, y))

    def test_ground_joined_to_open_ground_leaves_nothing_shut(self):
        land = Terrain()
        for y in range(60):
            for x in range(COLS):
                land.put(x, y, LAND)
        areacoast.lay(land, "ground", oval(60, 30, 30, 16))
        self.assertEqual({(kind, shut) for y in range(59) for kind, shut in zip(land.kind[y], land.shut[y])}, {(LAND, False)})

    def test_too_small(self):
        for shape in (oval(40, 40, 3, 3), [(40, 40)]):
            with self.assertRaisesRegex(ValueError, "Too narrow"):
                areacoast.slabs(shape)
        with self.assertRaisesRegex(ValueError, "Too short"):
            areacoast.track([(4, 4), (5, 4)], True, (True, True))

    def test_a_line_follows_the_pointer_either_way(self):
        path = [(x, 30 + round(4*math.sin(x/9))) for x in range(20, 80)]
        first, line = areacoast.track(path, True, (True, True))
        self.assertEqual((first, len(line), line[0][0], line[-1][0]), (10, 30, "L", "R"))
        self.assertEqual(areacoast.track(path[::-1], True, (True, True)), (first, line))
        self.assertTrue(all(abs(y - path[2*n][1]) <= 3 for n, (_, y) in enumerate(line)))


@unittest.skipUnless(SL and WOTR, "Needs both games")
class Maps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = areas.Stock(SL, "sl", WOTR), areas.Stock(WOTR, "wotr", SL)

    def test_an_island_in_both_games(self):
        made = []
        for stock in self.stocks:
            layout, use = silt(stock)
            whole = copy.deepcopy(layout)
            drawn = areacoast.draw(stock, layout, "ground", oval(60, 40, 40, 24), use)
            self.assertEqual(layout, whole)
            region = stock.build(drawn.layout)[0]
            grid = region["GMAP", layout["area"]]
            self.assertLess(grid[areas.square(60, 40)], 64)
            self.assertGreaterEqual(grid[areas.square(5, 5)], 64)
            land = areacoast.standing(stock, drawn.layout, use)
            made.append((land.kind, land.wall, land.rock))
            # The coast closes: nobody walks from the island onto the silt.
            seen, todo = set(), [(60, 40)]
            while todo:
                x, y = todo.pop()
                if (x, y) in seen or not (0 <= x < COLS and 0 <= y < ROWS) or grid[areas.square(x, y)] >= 64:
                    continue
                seen.add((x, y))
                todo += [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
            self.assertTrue(all(land.kind[y][x] == LAND for x, y in seen))
            self.assertGreater(len(seen), 1200)
        self.assertEqual(*made)

    def test_the_maps_own_grounds_show_and_old_cliffs_join(self):
        for stock in self.stocks:
            layout, use = silt(stock)
            first = areacoast.draw(stock, layout, "ground", oval(40, 40, 24, 16), use).layout
            self.assertEqual(areacoast.grounds(stock, first), use)
            both = areacoast.draw(stock, first, "ground", oval(70, 46, 24, 16)).layout
            old, new = (areacoast.standing(stock, m, use) for m in (first, both))
            self.assertEqual(old.kind[40][56], LAND)
            self.assertEqual(new.kind[42][56], LAND)
            lost = [(x, y) for y in range(ROWS) for x in range(COLS) if old.kind[y][x] == LAND != new.kind[y][x]]
            self.assertLess(len(lost), 60)
            # No scrap of an old cliff is left inside: every rock has ground or rock over it.
            self.assertFalse([(x, y) for y in range(1, ROWS) for x in range(COLS) if new.kind[y][x] == FACE
                              and new.kind[y-1][x] == areacoast.LOW and not new.wall[y-1][x]
                              and new.rock[y][x] not in (157, 195, 168, 217)])
            count = len(areacoast.areapiece.designs(stock, both))
            region = stock.build(both)[0]
            own = stock.region(layout["source"])
            self.assertLessEqual(len({t for (kind, t), v in region.items() if kind == "TILE" and v != own.get((kind, t))}),
                                 count)

    def test_the_plain_round_a_plateau_stays_open(self):
        for stock in self.stocks:
            layout, use = silt(stock)
            for value in (0, 64):
                layout["grid"] = [[x, y, value] for x, y, _ in layout["grid"]]
                drawn = layout
                for col, row in ((15, 48), (11, 55)):
                    square = [(x, y) for x in range(col, col+26) for y in range(row, row+22)]
                    drawn = areacoast.draw(stock, drawn, "ground", square, use).layout
                land, grid = areacoast.standing(stock, drawn, use), stock.build(drawn)[0]["GMAP", drawn["area"]]
                self.assertEqual({grid[areas.square(x, y)] for x in range(COLS) for y in range(ROWS)
                                  if land.kind[y][x] == areacoast.LOW and not land.wall[y][x]}, {value})

    def test_an_enlarged_island_keeps_nothing_shut_from_its_old_coast(self):
        for stock in self.stocks:
            layout, use = silt(stock)
            for outline in (oval(40, 54, 17, 17), oval(38, 53, 24, 14)):
                layout = areacoast.draw(stock, layout, "ground", outline, use).layout
            land, grid = areacoast.standing(stock, layout, use), stock.build(layout)[0]["GMAP", layout["area"]]
            unseen = [(x, y) for y in range(1, ROWS) for x in range(COLS) if grid[areas.square(x, y)] >= 64
                      and land.kind[y][x] == LAND and not land.wall[y][x] and not land.wall[y-1][x]
                      and not land.rock[y][x] and not land.rock[y][x ^ 1]]
            self.assertFalse(unseen)

    def test_high_ground_over_a_crag_opens_its_top(self):
        for stock in self.stocks:
            layout, use = silt(stock)
            plain = [(x, y) for y in range(ROWS) for x in range(100)]  # it runs out into the silt without a cliff
            layout["tiles"] += [[x, y, *use.land[x % 2 + y % 2 * 2]] for x, y in plain]
            layout["grid"] += [[x, y, 0] for x, y in plain]
            crag = areacoast.draw(stock, layout, "crag", oval(50, 40, 14, 6), use).layout
            at = areas.square(50, 40)
            self.assertGreaterEqual(stock.build(crag)[0]["GMAP", crag["area"]][at], 64)
            over = areacoast.draw(stock, crag, "ground", oval(50, 40, 30, 20), use).layout
            grid = stock.build(over)[0]["GMAP", crag["area"]]
            self.assertFalse(any(grid[areas.square(x, y)] for x in range(40, 60) for y in range(36, 46)))

    def test_a_crag_and_lines_on_the_ground(self):
        for stock in self.stocks:
            layout, use = silt(stock)
            layout = areacoast.draw(stock, layout, "ground", oval(60, 46, 50, 36), use).layout
            crag = areacoast.draw(stock, layout, "crag", oval(50, 40, 10, 4)).layout
            grid = stock.build(crag)[0]["GMAP", crag["area"]]
            self.assertGreaterEqual(grid[areas.square(50, 40)], 64)
            self.assertLess(grid[areas.square(50, 52)], 64)
            # The crag stays as it is when the ground round it grows.
            grown = areacoast.draw(stock, crag, "ground", oval(110, 50, 14, 10)).layout
            was, now = (areacoast.standing(stock, m, use) for m in (crag, grown))
            for y in range(34, 53):
                self.assertEqual(was.rock[y][36:66], now.rock[y][36:66])
                self.assertEqual(was.wall[y][36:66], now.wall[y][36:66])
            line = [(x, 50) for x in range(50, 80)]
            for shape in ("front", "back"):
                drawn = areacoast.draw(stock, layout, shape, line)
                self.assertGreater(len(drawn.squares), 25)
                self.assertTrue(all(48 <= x < 82 and 44 <= y < 58 for x, y in drawn.squares))
            # A rim on high ground closes the row under it, as AREA-EDITOR.md says, and no other.
            grid = stock.build(drawn.layout)[0]["GMAP", layout["area"]]
            self.assertEqual([grid[areas.square(64, y)] >= 64 for y in range(48, 54)], [False]*3 + [True] + [False]*2)

    def test_wake_rims_are_scenery_in_the_maps_colours(self):
        stock = self.stocks[1]
        layout, use = silt(stock)
        drawn = areacoast.draw(stock, layout, "ground", oval(60, 40, 30, 20), use).layout
        from dsloader import areaart
        imports = areaart.Imports(stock)
        region, _ = stock.build(drawn, borrowed=imports)
        rows = list(areas.OBJECT.iter_unpack(region["ETAB", drawn["area"]]))
        self.assertEqual(len(rows), len(drawn["rims"]))
        self.assertEqual({row[4] for row in rows}, set(imports.rims.values()))
        self.assertFalse([k for k in imports.chunks if k[0] == "RDFF"])
        # The rim the two games share comes out as Wake's own picture of it.
        chunks = [regionmap.Files(chunks=[c]) for c in (stock.objects, imports.chunks)]
        own, ours = (regionmap.object_frame(files, n)[2].mask.convert("1") for files, n in
                     zip(chunks, (11124, imports.rims[-5, 5])))
        self.assertEqual(own.crop(own.getbbox()).tobytes(), ours.crop(ours.getbbox()).tobytes())

    def test_wake_takes_our_own_end_crowns_too(self):
        """The cliff kit's pictures 101 and 102, and a wrong number refused in words (#1587)."""
        from dsloader import areaart, arearecast, art
        stock = self.stocks[1]
        layout, use = silt(stock)
        rule = dict(use._asdict(), kit="cliffs")
        layout.update(recast={"-5": rule}, rims=[[40, 42, 101], [41, 42, 102]])
        imports = areaart.Imports(stock)
        region, _ = stock.build(layout, borrowed=imports)
        rows = list(areas.OBJECT.iter_unpack(region["ETAB", layout["area"]]))
        self.assertEqual([row[4] for row in rows[-2:]], [imports.rims[-5, 101], imports.rims[-5, 102]])
        for picture in (101, 102):
            ours = art.decode_frame(imports.chunks["BMP ", imports.rims[-5, picture]])[2]
            drawn = art.decode_frame(arearecast.edge(5, picture))[2]
            self.assertEqual([[c is None for c in row] for row in ours], [[c is None for c in row] for row in drawn])
            self.assertLessEqual({c for row in ours for c in row} - {None}, set(rule["ramp"]))
        for picture in (0, 32, 103):
            with self.assertRaises(ValueError):
                stock.build(dict(layout, rims=[[40, 42, picture]]))

    def test_a_piece_set_on_a_rim_replaces_it(self):
        from dsloader import areapiece
        for stock in self.stocks:
            layout, use = silt(stock)
            layout = areacoast.draw(stock, layout, "ground", oval(60, 40, 18, 14), use).layout
            was = areacoast.standing(stock, layout, use).wall
            col, row = next((x, y) for y in range(ROWS) for x in range(COLS) if was[y][x] and was[y][x+1])
            source = layout["source"]
            grid = stock.region(source)["GMAP", source]
            x, y = next((x, y) for y in range(ROWS) for x in range(COLS) if not grid[areas.square(x, y)])
            for clear in (True, False):
                put = areapiece.place(stock, layout, areapiece.lift(stock, source, (x, y, 1, 1)), col, row, clear)
                now = areacoast.standing(stock, put.layout, use).wall
                self.assertEqual([(i, j) for j in range(ROWS) for i in range(COLS) if now[j][i] != was[j][i]],
                                 [(col, row)])
                self.assertEqual(now[row][col], 0)
                self.assertFalse([note for note in put.notes if "stand among" in note or "Took away" in note])

    def test_a_map_with_cliffs_alone_goes_in_at_the_start(self):
        """Rims are the only pictures such a map adds to the objects file."""
        from dsloader import icons, kalzith, ravager
        for stock in self.stocks:
            layout, use = silt(stock)
            layout = areacoast.draw(stock, layout, "ground", oval(60, 40, 20, 12), use).layout
            with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
                self.addCleanup(areas.LEFT_OUT.clear)
                rav = stock.game == "wotr"
                dos, layouts = Path(tmp) / "dos", Path(tmp) / stock.game
                dos.mkdir()
                layouts.mkdir()
                (layouts / "coast.json").write_text(json.dumps(layout))
                for name, copied in (("GPLDATA.GFF", ravager.SCRIPT_COPY if rav else kalzith.SCRIPTS_FILE),
                                     ("OBJEX.GFF" if rav else "SEGOBJEX.GFF",
                                      ravager.OBJECTS_COPY if rav else icons.OBJECTS_FILE)):
                    (dos / copied).write_bytes(stock.files[name].read_bytes())
                self.assertIsNone(areas.install(stock.folder, dos, stock.game, stock.other_folder))
                self.assertFalse(areas.LEFT_OUT)
                self.assertTrue((dos / stock.filename(layout["area"], True)).exists())

    def test_the_rock_is_offered_no_moving_colour(self):
        for stock in self.stocks:
            cycling = ravshine.CYCLED if stock.game == "wotr" else ravshine.SL_CYCLED
            for source in [n for n in range(1, 100) if stock.filename(n) in stock.files]:
                for ramp in areacoast.ramps(stock, {"game": stock.game, "source": source}):
                    self.assertFalse(cycling & set(ramp), (stock.game, source))

    def test_a_map_of_the_cliffs_own_area_offers_no_colours(self):
        try:
            import tkinter as tk
            root = tk.Tk()
        except (ImportError, RuntimeError) as error:
            self.skipTest(f"No Tk: {error}")
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        from dsloader.areaeditcliff import OWN
        from dsloader.editor import Editor
        editor = Editor(root)
        for source in (5, 33):
            layout = dict(silt(self.stocks[0])[0], source=source, fill=GROUND["sl"][2][0], tiles=[], objects=[])
            editor.start(self.stocks[0], layout)
            with patch.object(editor.menu, "label", wraps=editor.menu.label) as label, \
                 patch.object(editor.cliffs, "swatches", wraps=editor.cliffs.swatches) as bars:
                window = editor.draw_with(editor.cliffs)
            self.assertEqual(OWN in [call.args[1] for call in label.call_args_list], source == 5)
            self.assertEqual(bars.called, source != 5)
            window.destroy()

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
            layout, use = silt(stock)
            layout = areacoast.draw(stock, layout, "ground", oval(20, 20, 16, 12), use).layout
            editor.start(stock, layout)
            editor.draw_with(editor.cliffs).start()
            root.update()
            self.assertIn("High ground", editor.status.get())
            before = copy.deepcopy(editor.layout)
            path = [(300, 320), (420, 200), (640, 210), (700, 380), (460, 420)]
            at = [SimpleNamespace(x=x, y=y, state=0) for x, y in path]
            editor.press(at[0])
            for event in at[1:]:
                editor.drag(event)
            editor.release(at[-1])
            self.assertIn("drawn", editor.status.get())
            self.assertGreater(len(editor.layout["tiles"]), 0)
            self.assertNotEqual(editor.layout, before)
            editor.undo()
            self.assertEqual(editor.layout, before)
            # Choosing a ground on the map comes back to the window.
            editor.cliffs.picking = "low"
            editor.press(SimpleNamespace(x=800, y=600, state=0))
            self.assertEqual(editor.cliffs.use.low, use.low)
            editor.root.winfo_children()[-1].start()
            editor.escape()
            self.assertFalse(editor.cliffs.active)


if __name__ == "__main__":
    unittest.main()
