"""The editor's Scatter: choose plants, stones and bones, then draw round the ground to throw them on
(areascatter). Each stroke goes in as ordinary edits, and Undo takes it out again."""
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from . import areaart, areaeditmaps, arearecast, areascatter, regionmap as art
from .areaeditcliff import MARK, Cliffs, inside
from .editormenu import AMBER, GOLD, NIGHT, WELL

SHAPES = (("Scatter", "scatter", "Draw round some open ground. They land in clumps, by walls more than in the open."),)
CELL, ACROSS = 84, 8
ISLES = 0  # the area number that stands for the Isles' own scenery


class Scatter(Cliffs):
    NAME, SHAPES = "Scatter", SHAPES

    def __init__(self, editor):
        super().__init__(editor)
        self.forget()
        self.thick = areascatter.THICK[1][1]

    def forget(self):
        super().forget()
        self.area, self.picks = None, []

    def lay(self, points, errors):
        editor = self.editor
        try:
            thrown = areascatter.scatter(editor.stock, editor.layout, inside(points), self.picks, self.thick)
        except errors as error:
            messagebox.showerror(self.NAME, str(error))
            return
        editor.before()
        editor.layout = thrown.layout
        if editor.commit():
            editor.ask(f"{thrown.count} pieces set down. Draw round more ground, or Escape when done.")

    def offered(self, area):
        stock = self.editor.stock
        return areascatter.isles(stock) if area == ISLES else areascatter.loose(stock, area)

    def choose(self, errors):
        editor, menu = self.editor, self.editor.menu
        self.active = True
        self.fresh()
        window, panel = menu.dialog(editor.root, "Scatter")
        menu.label(panel, "Click the pieces to scatter. They stand loose on that area's map.", GOLD).pack(pady=(0, 6))
        bar = tk.Frame(panel, bg=NIGHT)
        bar.pack(fill="x", pady=(0, 6))
        canvas = tk.Canvas(panel, bg=WELL, highlightthickness=0, width=CELL*ACROSS, height=CELL*4)
        canvas.pack()
        chosen = menu.label(panel, "Nothing chosen yet", AMBER)
        chosen.pack(pady=(8, 4))
        foot = tk.Frame(panel, bg=NIGHT)
        foot.pack()
        state = {"offer": []}

        def show(area):
            try:
                state["offer"] = self.offered(area)[:ACROSS*4]
            except errors as error:
                messagebox.showerror(self.NAME, str(error), parent=window)
                return
            self.area = area
            controls()
            paint()

        def controls():
            for child in bar.winfo_children():
                child.destroy()
            stock = editor.stock
            for source, sign in ((stock, 1), (stock.other_game, -1)):
                title = areaart.TITLES[source if sign < 0 else source.game]
                menu.button(bar, title, lambda s=sign: guarded(s), active=self.area*sign > 0).pack(side="left", padx=4)
            menu.button(bar, "Grey Isles", lambda: show(ISLES), active=self.area == ISLES).pack(side="left", padx=4)
            if self.area:
                source = stock if self.area > 0 else stock.other
                menu.label(bar, "Area").pack(side="left", padx=(10, 6))
                pick = ttk.Combobox(bar, values=editor.map_labels(source), width=22, state="readonly", font=("Helvetica", -16))
                pick.set(areaeditmaps.label(source.game, abs(self.area)))
                pick.pack(side="left")
                pick.bind("<<ComboboxSelected>>", lambda e: show(areaeditmaps.number(pick.get()) * (1 if self.area > 0 else -1)))

        def guarded(sign):
            if sign < 0 and not editor.other_game():
                return
            show(sign * editor.numbers(editor.stock.other if sign < 0 else editor.stock)[0])

        def paint():
            canvas.delete("all")
            window.photos = []
            names = {(p.area, p.name) for p in self.picks}
            if not state["offer"]:
                canvas.create_text(CELL*ACROSS//2, CELL*2, text="Nothing stands loose on this map. Choose another area.",
                                   fill=GOLD, font=("Helvetica", -15))
            for i, pick in enumerate(state["offer"]):
                x, y = i % ACROSS * CELL, i // ACROSS * CELL
                photo = ImageTk.PhotoImage(self.picture(pick))
                window.photos.append(photo)
                canvas.create_image(x + CELL//2, y + CELL//2, image=photo)
                if (pick.area, pick.name) in names:
                    canvas.create_rectangle(x+3, y+3, x+CELL-4, y+CELL-4, outline=MARK, width=2)
            menu.caption(chosen, f"{len(self.picks)} chosen" if self.picks else "Nothing chosen yet", AMBER)

        def click(event):
            i = event.y // CELL * ACROSS + event.x // CELL
            if i >= len(state["offer"]):
                return
            pick = state["offer"][i]
            kept = [p for p in self.picks if (p.area, p.name) != (pick.area, pick.name)]
            self.picks = kept if len(kept) < len(self.picks) else kept + [pick]
            paint()

        def amount(thick=None):
            self.thick = thick or self.thick
            for child in foot.winfo_children():
                child.destroy()
            for title, value in areascatter.THICK:
                menu.button(foot, title, lambda v=value: amount(v), active=value == self.thick).pack(side="left", padx=4)
        canvas.bind("<Button-1>", click)
        show(editor.layout["source"] if self.area is None else self.area)
        amount()
        start = self.foot(window, panel)

        def draw():
            if self.picks:
                start()
            else:
                menu.caption(chosen, "Click at least one piece first", GOLD)
        window.draw.configure(command=draw)
        window.bind("<Return>", lambda e: draw())
        window.start, window.show, window.click = draw, show, click
        menu.show(window)
        return window

    def picture(self, pick):
        """A piece in its own map's colours."""
        stock, area = self.editor.stock, pick.area
        source = stock.other if area < 0 else stock
        palette = source.palette(abs(area)) if area else arearecast.palette_of(stock, self.editor.layout)
        image = art.picture(pick.frame, palette)
        if max(image.size) > CELL - 10:
            image.thumbnail((CELL - 10, CELL - 10), Image.Resampling.NEAREST)
        return image
