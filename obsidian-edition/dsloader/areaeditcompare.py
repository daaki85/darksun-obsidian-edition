"""The editor's Compare: the open map next to one of the games' own, with a few figures for each. Whole maps, or
full size with both sides moving together. Nothing here changes the layout."""
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from . import areaart, areaeditmaps, areapiece, arealook, regionmap as art
from .areas import COLS, ROWS, SQ
from .editormenu import AMBER, GOLD, INK, NIGHT, WELL


def figures(place):
    """[(what, its figure in words)] for a map as arealook reads it."""
    ground = arealook.open_ground(place)
    black = sum(t in place.black for t in place.ground)
    land = COLS*ROWS - black
    near = [t for t in place.things if (t[0]//SQ, t[1]//SQ) in ground]
    even = arealook.evenness(place, ground)
    return [
        ("Open ground", f"{len(ground) * 100 // max(1, land)}% of the map" + (
            f", {black * 100 // (COLS*ROWS)}% is black" if black * 20 > COLS*ROWS else "")),
        ("Different ground pictures", str(len(set(place.ground) - {0}))),
        ("Scenery for each 100 open squares", f"{len(near) * 100 / max(1, len(ground)):.1f}"),
        ("Different scenery pictures", str(len({t[6] for t in place.things}))),
        ("Scenery's spacing", "too little to tell" if even is None else f"{even:.2f}" + (
            " in clumps" if even < .8 else " by chance" if even < 1.15 else " evenly spread")),
        ("People and creatures", str(len(place.people))),
    ]


class Compare:
    def __init__(self, editor):
        self.editor = editor
        self.area = None  # the area shown last, negative for the other game's
        self.whole = True

    def show(self, errors):
        editor, menu = self.editor, self.editor.menu
        stock = editor.stock
        window, panel = menu.dialog(editor.root, "Compare")
        bar = tk.Frame(panel, bg=NIGHT)
        bar.pack(fill="x", pady=(0, 6))
        frame = tk.Frame(panel, bg=NIGHT)
        frame.pack()
        width = min(art.W, (window.winfo_screenwidth() - 130) // 2)
        height = min(width * art.H // art.W, menu.available_height(window) - 330)
        width = min(width, height * art.W // art.H)
        sides, table = [], tk.Frame(panel, bg=NIGHT)
        for column in (0, 1):
            canvas = tk.Canvas(frame, bg=WELL, highlightthickness=0, width=width, height=height,
                               scrollregion=(0, 0, width, height))
            canvas.grid(row=0, column=column, padx=4)
            sides.append(canvas)
        table.pack(pady=(8, 4))
        menu.button(panel, "Close", window.destroy).pack(pady=(4, 0))
        mine = editor.bitmap.convert("RGB")
        state = {"theirs": None, "drag": None}

        def tell(place):
            for child in table.winfo_children():
                child.destroy()
            here = figures(arealook.layout_map(stock, editor.layout))
            tk.Label(table, text="", bg=NIGHT).grid(row=0, column=0)
            for column, title in ((1, "This map"), (2, f"Area {abs(self.area)}")):
                tk.Label(table, text=title, bg=NIGHT, fg=AMBER, font=("Helvetica", -15, "bold")).grid(
                    row=0, column=column, sticky="w", padx=14)
            window.rows = list(zip(here, figures(place)))
            for row, ((what, ours), (_, theirs)) in enumerate(window.rows, 1):
                for column, (text, colour) in enumerate(((what, INK), (ours, GOLD), (theirs, GOLD))):
                    tk.Label(table, text=text, bg=NIGHT, fg=colour, font=("Helvetica", -15)).grid(
                        row=row, column=column, sticky="w", padx=14)

        def paint():
            window.photos = []
            for canvas, picture in zip(sides, (mine, state["theirs"])):
                if self.whole:
                    picture = picture.resize((width, height), Image.Resampling.BOX)
                window.photos.append(ImageTk.PhotoImage(picture))
                canvas.delete("all")
                canvas.create_image(0, 0, anchor="nw", image=window.photos[-1])
                canvas.configure(scrollregion=(0, 0, *picture.size))
            controls()

        def show(area):
            try:
                source = areapiece.donor(stock, area)
                state["theirs"] = areapiece.pictured(stock, area).convert("RGB")
                self.area = area
                tell(arealook.stock_map(source, abs(area)))
            except errors as error:
                messagebox.showerror("Compare", str(error), parent=window)
                return
            paint()

        def game(sign):
            if sign < 0 and not editor.other_game():
                return
            show(sign * editor.numbers(stock.other if sign < 0 else stock)[0])

        def size():
            self.whole = not self.whole
            paint()

        def controls():
            for child in bar.winfo_children():
                child.destroy()
            menu.button(bar, "Full size", size, active=not self.whole).pack(side="left", padx=4)
            if not self.whole:
                menu.label(bar, "Drag either map. Both move.", GOLD).pack(side="left", padx=8)
            pick = ttk.Combobox(bar, values=editor.map_labels(stock if self.area > 0 else stock.other), width=22,
                                state="readonly", font=("Helvetica", -16))
            pick.set(areaeditmaps.label((stock if self.area > 0 else stock.other).game, abs(self.area)))
            pick.pack(side="right", padx=4)
            pick.bind("<<ComboboxSelected>>", lambda e: show(areaeditmaps.number(pick.get()) * (1 if self.area > 0 else -1)))
            menu.label(bar, "Area").pack(side="right", padx=(8, 4))
            for sign, name in ((-1, stock.other_game), (1, stock.game)):
                menu.button(bar, areaart.TITLES[name], lambda s=sign: game(s), active=self.area*sign > 0).pack(
                    side="right", padx=2)

        def press(event):
            state["drag"] = event.x, event.y, sides[0].canvasx(0), sides[0].canvasy(0)

        def drag(event):
            if self.whole or not state["drag"]:
                return
            x, y, left, top = state["drag"]
            for canvas in sides:
                canvas.xview_moveto((left + x - event.x) / art.W)
                canvas.yview_moveto((top + y - event.y) / art.H)
        for canvas in sides:
            canvas.bind("<Button-1>", press)
            canvas.bind("<B1-Motion>", drag)
        source = editor.layout["source"]
        show(self.area if self.area and (self.area > 0 or stock.other_folder) else source)
        window.pick, window.size, window.sides = show, size, sides
        menu.show(window)
        return window
