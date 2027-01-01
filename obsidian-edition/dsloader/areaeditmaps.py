"""The games' maps by name for the area editor, and the window that picks one from its picture."""
import tkinter as tk

from PIL import Image, ImageTk

from . import areapiece, areas, ravlog
from .editormenu import GOLD, INK, NIGHT, WELL

# Shattered Lands' maps have numbers alone. These are the places' names as players know them.
SL = {2: "Silt Sea north", 3: "Gedron", 4: "Arant's camp", 5: "Silt Sea south", 6: "Gem fields",
      7: "Red Sands plateau", 8: "Wagon train", 9: "Messenger route", 10: "White sands", 11: "Teaquetzl",
      13: "Wyrm school", 14: "Wyrm's belly", 15: "Ssurran ruins", 18: "Sand oasis", 20: "Elven slavers",
      26: "Elven caravan", 27: "Lava rift", 28: "Upper castle", 29: "Lower castle", 30: "Undermountain",
      31: "Cedrilte", 33: "Salt oasis", 34: "Nazca lines", 35: "Hot springs", 38: "Fields of Draj",
      39: "Dagolar's tunnels", 40: "Sewers", 41: "Slave pens", 42: "Arena", 43: "Korbnor", 44: "Wyrm temple",
      45: "Temple ruins"}
PICTURE = 440, 337


def name(game, area):
    """What the map is called, or "" for one of nobody's."""
    if area in areas.FREE[game]:  # (a map somebody made)
        return next((data.get("name") or "" for _, data in areas.saved_layouts(game, sure=False, read=areas.read_numbers)
                     if data["area"] == area), "")
    if game == "sl":
        return SL.get(area, "")
    called = ravlog.REGIONS.get(area, "")
    called = called.removeprefix("The ")
    return called[:1].upper() + called[1:]


def label(game, area):
    return f"{area}  {name(game, area)}".rstrip()


def number(text):
    """The number in a LABEL."""
    return int(text.split()[0])


def pick(menu, root, stock, title, prompt, numbers, first, errors, other=None):
    """The number of the map chosen from NUMBERS, or None. OTHER, (a second button, what it does): the answer is then
    (the number, whether that button was pressed)."""
    from .areaeditstory import StoryDialog  # (it has the pages that name maps)
    window, body = menu.dialog(root, title)
    menu.label(body, prompt, GOLD).grid(row=0, column=0, columnspan=2, pady=(0, 8))
    side = tk.Frame(body, bg=NIGHT)
    side.grid(row=1, column=0, sticky="n")
    box = StoryDialog.listing(side, [label(stock.game, n) for n in numbers], 24, 17)
    picture = tk.Label(body, bg=WELL, bd=0)
    picture.grid(row=1, column=1, padx=(10, 0), sticky="n")
    made, result = {}, []

    def paint(n):
        if n not in made:
            try:
                made[n] = ImageTk.PhotoImage(areapiece.pictured(stock, n).convert("RGB").resize(
                    PICTURE, Image.Resampling.BOX), master=window)
            except errors:
                made[n] = ImageTk.PhotoImage(Image.new("RGB", PICTURE, WELL), master=window)
        picture.configure(image=made[n])

    def show(event=None):
        if box.curselection():
            paint(numbers[box.curselection()[0]])

    def accept(event=None, second=False):
        if box.curselection():
            n = numbers[box.curselection()[0]]
            result.append((n, second) if other else n)
            window.destroy()
    if other:
        menu.label(body, other[1], INK).grid(row=2, column=0, columnspan=2, pady=(8, 0))
    foot = tk.Frame(body, bg=NIGHT)
    foot.grid(row=3, column=0, columnspan=2, pady=(12, 0))
    menu.button(foot, "Choose", accept, active=True).pack(side="left", padx=8)
    if other:
        menu.button(foot, other[0], lambda: accept(second=True)).pack(side="left", padx=8)
    menu.button(foot, "Cancel", window.destroy).pack(side="left", padx=8)
    at = numbers.index(first) if first in numbers else 0
    box.selection_set(at)
    box.activate(at)
    box.see(at)
    box.bind("<<ListboxSelect>>", show)
    box.bind("<Double-Button-1>", accept)
    window.bind("<Return>", accept)
    show()
    menu.show(window)
    box.focus_set()
    root.wait_window(window)
    return result[0] if result else None
