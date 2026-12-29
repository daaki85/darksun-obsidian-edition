"""The area editor's picture doors.png, and those of the pull request: a map with doors to three maps, its list of doors,
an added map at the other end of one, and the maps a door can lead to. Both games.

Run with a Python that has tkinter, on an Xvfb of 1440x900 with a window manager:

    python 2026-12-29-editor-doors-pictures.py /path/to/obsidian-edition SL_FOLDER WOTR_FOLDER OUT

Nothing is saved: the second map lives in a temporary folder beside copies of the maps that ship.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import tkinter as tk
from pathlib import Path

MOD, SL, WOTR, OUT = sys.argv[1:]
sys.path.insert(0, MOD)
from PIL import Image  # noqa: E402

from dsloader import areacheck, areaeditmaps, areas, editor  # noqa: E402

root = tk.Tk()


def shot(name):
    root.update()
    done = tk.BooleanVar(root, False)
    root.after(400, lambda: done.set(True))
    root.wait_variable(done)
    subprocess.run(["import", "-window", "root", f"{OUT}/shot.png"], check=True)
    Image.open(f"{OUT}/shot.png").convert("RGB").quantize(256, dither=Image.Dither.NONE).save(Path(OUT, name))


def clear(stock, area, near):
    """A door box and an arrival square on open ground of AREA, close to the square NEAR."""
    grid = stock.region(area)["GMAP", area]
    free = lambda x, y: areacheck.walkable(grid, x, y)
    spots = [(x, y) for x in range(4, areas.COLS-8) for y in range(4, areas.ROWS-6)
             if all(free(x+i, y+j) for i in range(4) for j in range(4))]
    x, y = min(spots, key=lambda at: abs(at[0]-near[0]) + abs(at[1]-near[1]))
    return [x, y, 4, 1], [x+1, y+3]


with tempfile.TemporaryDirectory() as tmp:
    shutil.copytree(areas.LAYOUTS, tmp, dirs_exist_ok=True)
    areas.LAYOUTS = Path(tmp)
    window = editor.Editor(root)
    for game, folder, other, source, copied, ends in (("sl", SL, WOTR, 2, 3, (2, 98, 20)), ("wotr", WOTR, SL, 50, 56, (50, 91, 56))):
        stock = areas.Stock(folder, game, other)
        mine, second = (97, 98) if game == "sl" else (90, 91)
        Path(tmp, game).mkdir(exist_ok=True)
        Path(tmp, game, "the-pit.json").write_text(json.dumps(
            dict(game=game, source=copied, area=second, version=1, name="The Pit")), encoding="utf-8")
        layout = dict(game=game, source=source, area=mine, version=1, name="Raider Camp")
        for i, (end, near) in enumerate(zip(ends, ((46, 22), (62, 30), (50, 40)))):
            inside, enter = clear(stock, source, near)
            outside, leave = clear(stock, copied if end == second else end, (60, 40))
            layout = areas.with_door(layout, i, dict(zip(("from", "inside", "enter", "outside", "leave"),
                                                         (end, inside, enter, outside, leave))))
        window.start(stock, layout)
        root.geometry("1440x900+0+0")
        root.update()
        window.door_focus = 1
        window.view_controls()
        window.locate()
        window.doors.choose(editor.ERRORS)
        next(w for w in root.winfo_children() if isinstance(w, tk.Toplevel)).geometry("+960+240")  # (clear of the doors)
        shot(f"doors-{game}.png")
        next(w for w in root.winfo_children() if isinstance(w, tk.Toplevel)).destroy()
        window.flip()
        shot(f"doors-{game}-other-end.png")
        window.flip()
        root.after(1500, lambda: (shot(f"doors-{game}-pick.png"),
                                  next(w for w in root.winfo_children() if isinstance(w, tk.Toplevel)).destroy()))
        areaeditmaps.pick(window.menu, root, stock, "Doorway", "Which map does the door lead to?", window.neighbours(), second,
                          editor.ERRORS)
root.destroy()
