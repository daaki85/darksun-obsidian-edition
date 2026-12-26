"""The area editor's pictures talk.png, lights.png and nightfall.png, taken from the program itself.

Run with a Python that has tkinter, on an Xvfb of 1440x900, from a scratch copy of obsidian-edition/:

    python 2026-12-25-docs-review-editor-pictures.py /tmp/copy/obsidian-edition /tmp/playtest/inst OUT

On an Xvfb of 1440x1100 it takes modal-sl-free.png instead, the list of map numbers, which is too long for the other.
The game folder must have had a Loader start. Nothing is saved: the map lives in the window alone.
"""
import copy
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

MOD, GAME, OUT = sys.argv[1:]
sys.path.insert(0, MOD)
from PIL import Image  # noqa: E402

from dsloader import areas, editor  # noqa: E402
from dsloader.areaeditstory import StoryDialog  # noqa: E402

TALK = """Line Raiders approach. Will you guard the north passage?
Answer 2 I will take the watch.
set The watch
Answer end No. Farewell.

Line Good. Take a weapon from the chest and walk north."""

root = tk.Tk()
window = editor.Editor(root)
window.start(areas.Stock(GAME, "sl"), dict(game="sl", source=2, area=17, version=1))


def settle(ms=150):
    done = tk.BooleanVar(root, False)
    root.after(ms, lambda: done.set(True))
    root.wait_variable(done)
    root.update()


def within(widget, *kinds):
    for child in widget.winfo_children():
        if type(child) in kinds:
            yield child
        yield from within(child, *kinds)


def press(widget, text):
    next(b for b in within(widget, tk.Button) if b.cget("text") == text and b.winfo_viewable()).invoke()
    settle()


def pick(dialog, n, value):
    box = list(within(dialog.body, ttk.Combobox))[n]
    box.set(next(v for v in box.cget("values") if str(v).startswith(value)))


def add(dialog, name, button="Add flag"):
    press(dialog.window, "Quest flags")
    list(within(dialog.body, tk.Entry))[-1].insert(0, name)
    press(dialog.window, button)


def shot(crop=None):
    settle(300)
    subprocess.run(["import", "-window", "root", f"{OUT}/shot.png"], check=True)
    picture = Image.open(f"{OUT}/shot.png").convert("RGB")
    if crop:
        x, y = crop.winfo_rootx(), crop.winfo_rooty()
        picture = picture.crop((x, y, x+crop.winfo_width(), y+crop.winfo_height()))
    return picture


def keep(picture, name):
    picture.quantize(256, dither=Image.Dither.NONE).save(Path(OUT) / name)
    print(name, picture.size)


def scripts():
    """The druid of the guide's first map (object 6) on a new map made from area 2, and Area scripts open on him."""
    window.layout = copy.deepcopy(plain)
    window.commit()
    window.select(window.nearest(379, 386))
    window.map.yview_moveto(0)
    return StoryDialog(window, editor.ERRORS)


settle()
if root.winfo_screenheight() > 1000:
    root.after(600, lambda: (keep(shot(next(within(root, tk.Toplevel))), "modal-sl-free.png"), root.destroy()))
    window.free_areas()
    root.mainloop()
    sys.exit()
press(root, "Objects")
window.brush.set("6")
plain = {**window.layout, "objects": [[None, [379, 386, 0, 0, -6]]]}

page = scripts()
add(page, "The watch")
press(page.window, "Placement")
press(page.window, "Talk")
page.text.delete("1.0", "end")
page.text.insert("1.0", TALK)
page.relist()
keep(shot(), "talk.png")
page.window.destroy()

page = scripts()
add(page, "Night", "Add visit flag")
press(page.window, "Placement")
press(page.window, "Peaceful")
pick(page, 0, "Torch")
above = shot(page.window)
press(page.window, "This map")
for field, value in enumerate(("open", "Night")):
    pick(page, field, value)
pick(page, 3, "Song 18")
below = shot(page.window)
both = Image.new("RGB", (above.width, above.height+below.height), (30, 28, 56))
both.paste(above, (0, 0))
both.paste(below, ((above.width-below.width)//2, above.height))
keep(both, "lights.png")
page.window.destroy()

page = scripts()
for flag, button in (("The watch", "Add flag"), ("Night", "Add visit flag"),
                     ("Watch comes", "Add visit flag"), ("Night rolled", "Add flag")):
    add(page, flag, button)
press(page.window, "Placement")
press(page.window, "Peaceful")
next(within(page.body, tk.Entry)).insert(0, "Night watch")
press(page.window, "Visits")
press(page.window, "New")
next(within(page.body, tk.Text)).insert("1.0", "if hour 18 6")
press(page.window, "Nightfall")
pick(page, 0, "Night rolled")
next(within(page.body, tk.Text)).insert("1.0", "40 40 20 1\n72 30 1 12")
keep(shot(page.window), "nightfall.png")
