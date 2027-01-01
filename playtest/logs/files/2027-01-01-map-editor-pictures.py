"""The area editor's pictures talk, add-step, ready-made, sheet, lights, nightfall and trigger (.png), taken from the
program itself. In place of 2026-12-25-docs-review-editor-pictures.py: the pages and the sheet are others since then.

Run with a Python that has tkinter, on an Xvfb of 1440x900, from a scratch copy of obsidian-edition/:

    python 2027-01-01-map-editor-pictures.py /tmp/copy/obsidian-edition /tmp/playtest/inst OUT
    python 2027-01-01-map-editor-pictures.py /tmp/copy/obsidian-edition /tmp/playtest/rav OUT wotr   (trigger.png)

On an Xvfb of 1440x1100 it takes modal-sl-free.png instead, the list of map numbers, which is too long for the other.
The game folder must have had a Loader start. Nothing is saved: the map lives in the window alone.
"""
import copy
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

MOD, GAME, OUT, *WAKE = sys.argv[1:]
sys.path.insert(0, MOD)
from PIL import Image  # noqa: E402

from dsloader import areaeditadd, areaeditready, areaeditsheet, areas, editor  # noqa: E402
from dsloader.areaeditstory import StoryDialog  # noqa: E402

TALK = """Line Raiders approach. Will you guard the north passage?
Answer 2 I will take the watch.
set The watch
Answer end No. Farewell.

Line Good. Take a weapon from the chest and walk north."""

root = tk.Tk()
window = editor.Editor(root)
window.start(areas.Stock(GAME, "wotr" if WAKE else "sl"),
             dict(game="wotr", source=50, area=53, version=1, name="Tyr Gardens") if WAKE else dict(game="sl", source=2, area=17, version=1))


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
    if text in ("Visits", "Nightfall", "Hours", "Rest") and not any(
            b.cget("text") == text and b.winfo_viewable() for b in within(widget, tk.Button)):
        press(widget, "More")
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
if WAKE:
    press(root, "Objects")
    window.map.yview_moveto(1)
    window.map.xview_moveto(.6)
    window.layout["triggers"] = [{"rect": [74, 88, 3, 1], "if": "The watch", "actions": [
        {"message": "You kept your word. The passage is safe."}, {"clear": "The watch"}]}]
    window.layout["flags"] = {"The watch": {"number": 1, "bit": 0}}
    page = StoryDialog(window, editor.ERRORS)
    press(page.window, "Triggers")
    keep(shot(), "trigger.png")
    root.destroy()
    sys.exit()


def opened(kind, make):
    """The window of class KIND that MAKE opens."""
    found, first = [], kind.__init__
    kind.__init__ = lambda self, *a: (found.append(self), first(self, *a))[1]
    make()
    kind.__init__ = first
    settle()
    return found[0]


press(root, "Objects")
window.brush.set("6")
plain = {**window.layout, "objects": [[None, [379, 386, 0, 0, -6]]]}

page = scripts()
press(page.window, "Talk")
page.text.delete("1.0", "end")
page.text.insert("1.0", TALK)
page.relist()
keep(shot(), "talk.png")
page.text.mark_set("insert", "3.0")
steps = opened(areaeditadd.Add, lambda: press(page.window, "Add"))
for box, row in ((steps.groups, "The party"), (steps.names, "Give an item")):
    box.selection_clear(0, "end")
    box.selection_set(box.get(0, "end").index(row))
    box.event_generate("<<ListboxSelect>>")
    settle()
steps.form.fields["item"].set(1183)
keep(shot(steps.window), "add-step.png")
steps.window.destroy()
page.window.destroy()

page = scripts()
ready = opened(areaeditready.Ready, lambda: press(page.window, "Ready-made"))
ready.form.fields["item"].set(1183)
ready.fill()
keep(shot(ready.window), "ready-made.png")
ready.window.destroy()
press(page.window, "Attack on sight")
sheet = opened(areaeditsheet.Sheet, lambda: press(page.window, "Sheet"))
sheet.tabs.select(1)
sheet.fill()
keep(shot(sheet.window), "sheet.png")
sheet.window.destroy()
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
