"""A map's squares chosen by a click on its picture, for the boxes and script lines that keep them as columns and rows."""
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from . import areacheck, areaeditmaps, areapiece, areas
from .areas import COLS, ROWS, SQ
from .editormenu import GOLD, INK, NIGHT, WELL

VIEW = 62 * SQ, 36 * SQ  # the part of the map that shows
PAINT = "#5affda"
# What is chosen: one square or several, one box or several. A square is a box of one.
ASKS = {"square": "Click the square.", "squares": "Click each square. Click one again to take it back.",
        "box": "Drag a box over the squares.", "boxes": "Drag a box for each. Click one to take it back."}


def box(first, last):
    """[column, row, width, height] of the box dragged between two squares."""
    (a, b), (c, d) = first, last
    return [min(a, c), min(b, d), abs(a-c) + 1, abs(b-d) + 1]


class Picking:
    """The window. `result`: the boxes chosen as [column, row, width, height], or None after Cancel."""

    def __init__(self, page, area, kind, given=(), title="On the map"):
        self.kind, self.result, self.first = kind, None, None
        menu, editor = page.menu, page.editor
        self.window, body = menu.dialog(page.window, title)
        here = area == editor.layout["area"]
        files = editor.files if here else areapiece.shown(page.stock, area)
        self.grid = files.region()["GMAP", area]
        name = (page.data.get("name") if here else "") or areaeditmaps.name(page.stock.game, area) or f"Map {area}"
        menu.label(body, name, GOLD).pack()
        tk.Label(body, text=ASKS[kind] + "  The red squares are blocked.", bg=NIGHT, fg=INK, font=("Helvetica", -15)).pack(pady=(4, 6))
        bottom = tk.Frame(body, bg=NIGHT)
        bottom.pack(side="bottom", pady=(8, 0))
        frame = tk.Frame(body, bg=WELL)
        frame.pack()
        wide = min(VIEW[0], self.window.winfo_screenwidth() - 80)
        high = min(VIEW[1], self.window.winfo_screenheight() - 300)
        self.map = tk.Canvas(frame, width=wide, height=high, bg=WELL, highlightthickness=0, cursor="crosshair",
                             scrollregion=(0, 0, COLS*SQ, ROWS*SQ), xscrollincrement=SQ, yscrollincrement=SQ)
        across, down = ttk.Scrollbar(frame, orient="horizontal", command=self.map.xview), ttk.Scrollbar(frame, command=self.map.yview)
        self.map.configure(xscrollcommand=across.set, yscrollcommand=down.set)
        self.map.grid(row=0, column=0)
        down.grid(row=0, column=1, sticky="ns")
        across.grid(row=1, column=0, sticky="ew")
        self.picture = ImageTk.PhotoImage(self.draw(files), master=self.window)
        self.map.create_image(0, 0, anchor="nw", image=self.picture)
        self.where = tk.Label(bottom, text=" ", bg=NIGHT, fg=GOLD, font=("Helvetica", -15), width=46, anchor="w")
        self.where.pack(side="left", padx=(0, 20))
        menu.button(bottom, "Done", self.done, active=True).pack(side="left", padx=4)
        menu.button(bottom, "Cancel", self.window.destroy).pack(side="left", padx=4)
        self.chosen = [[*spot, 1, 1][:4] for spot in given]
        self.show()
        self.map.bind("<Motion>", self.hover)
        self.map.bind("<Button-1>", self.press)
        self.map.bind("<B1-Motion>", self.drag)
        self.map.bind("<ButtonRelease-1>", self.release)
        for event, turn, way in (("<Button-4>", self.map.yview_scroll, -3), ("<Button-5>", self.map.yview_scroll, 3),
                                 ("<Shift-Button-4>", self.map.xview_scroll, -3), ("<Shift-Button-5>", self.map.xview_scroll, 3)):
            if self.window.tk.call("tk", "windowingsystem") == "x11":
                self.map.bind(event, lambda e, turn=turn, way=way: turn(way, "units"))
        self.map.bind("<MouseWheel>", lambda e: self.map.yview_scroll(-3 if e.delta > 0 else 3, "units"))
        self.map.bind("<Shift-MouseWheel>", lambda e: self.map.xview_scroll(-3 if e.delta > 0 else 3, "units"))
        for key, turn, way in (("Left", self.map.xview_scroll, -2), ("Right", self.map.xview_scroll, 2),
                               ("Up", self.map.yview_scroll, -2), ("Down", self.map.yview_scroll, 2)):
            self.window.bind(f"<{key}>", lambda e, turn=turn, way=way: turn(way, "units"))
        self.window.bind("<Return>", lambda e: self.done())
        self.centre(self.start(editor, here), wide, high)
        menu.show(self.window)
        self.map.focus_set()

    def draw(self, files):
        """The map with the squares nobody can walk on tinted."""
        picture = areapiece.art.render(files)
        mask = Image.new("L", (COLS, ROWS))
        mask.putdata([0 if areacheck.walkable(self.grid, x, y) else 60 for y in range(ROWS) for x in range(COLS)])
        picture.paste("#ff0000", (0, 0), mask.resize(picture.size, Image.Resampling.NEAREST))
        return picture

    def start(self, editor, here):
        """The square to open on: the first one chosen, the spot the editor shows, or open ground near the middle."""
        if self.chosen:
            x, y, w, h = self.chosen[0]
            return x + w//2, y + h//2
        if here:
            size = SQ * editor.zoom
            return [int(at(side/2) // size) for at, side in ((editor.map.canvasx, editor.map.winfo_width()),
                                                             (editor.map.canvasy, editor.map.winfo_height()))]
        open_ground = [(x, y) for y in range(ROWS) for x in range(COLS) if areacheck.walkable(self.grid, x, y)]
        return min(open_ground, key=lambda at: (at[0]-COLS/2)**2 + (at[1]-ROWS/2)**2, default=(COLS//2, ROWS//2))

    def centre(self, at, wide, high):
        self.map.xview_moveto((at[0] - wide/SQ/2) / COLS)
        self.map.yview_moveto((at[1] - high/SQ/2) / ROWS)

    def square(self, event):
        return [max(0, min(most-1, int(at(where)) // SQ)) for at, where, most in
                ((self.map.canvasx, event.x, COLS), (self.map.canvasy, event.y, ROWS))]

    def hover(self, event):
        x, y = self.square(event)
        self.where.configure(text=f"Column {x}, row {y}" + ("" if areacheck.walkable(self.grid, x, y) else "   blocked"))

    def show(self):
        self.map.delete("chosen")
        for n, rect in enumerate(self.chosen, 1):
            self.mark(rect, "chosen")
            if self.kind in ("squares", "boxes"):  # (in the order they are kept)
                self.map.create_text(rect[0]*SQ + 8, rect[1]*SQ - 8, text=str(n), fill=PAINT, font=("Helvetica", -14, "bold"), tags="chosen")

    def mark(self, rect, tag):
        x, y, w, h = rect
        self.map.create_rectangle(x*SQ, y*SQ, (x+w)*SQ, (y+h)*SQ, outline=PAINT, width=3, tags=tag)

    def press(self, event):
        self.first = self.square(event)

    def drag(self, event):
        self.hover(event)
        if self.first and self.kind in ("box", "boxes"):
            self.map.delete("drag")
            rect = box(self.first, self.square(event))
            self.mark(rect, "drag")
            self.where.configure(text=f"Column {rect[0]}, row {rect[1]}, {rect[2]} wide and {rect[3]} high")

    def release(self, event):
        first, self.first = self.first, None
        self.map.delete("drag")
        if first is None:
            return
        last = self.square(event)
        rect = box(first, last) if self.kind in ("box", "boxes") else [*last, 1, 1]
        over = [spot for spot in self.chosen if areas.within(rect[:2], spot)] if rect[2:] == [1, 1] else []
        if self.kind in ("squares", "boxes"):
            self.chosen = [spot for spot in self.chosen if spot not in over] if over else [*self.chosen, rect]
        else:
            self.chosen = [rect]
        self.show()

    def done(self):
        if not self.chosen and self.kind in ("square", "box"):
            return self.window.bell()
        self.result = self.chosen
        self.window.destroy()


def pick(page, area, kind, given=(), title="On the map"):
    """The boxes chosen on AREA's picture, squares as [column, row], or None. PAGE: the scripts window."""
    try:
        picking = Picking(page, area, kind, given, title)
    except page.errors as error:  # (a map of the player's that can't be built)
        return messagebox.showerror("On the map", str(error), parent=page.window)
    page.window.wait_window(picking.window)
    found = picking.result
    return found if found is None or kind in ("box", "boxes") else [spot[:2] for spot in found]


class Squares(tk.Frame):
    """A box for squares (KIND as in ASKS) with the button that chooses them on the map. READ and WRITE: its words as a
    list of squares and back. AREA answers the map's number."""

    def __init__(self, page, parent, value, width, kind, read, write, area=None):
        super().__init__(parent, bg=NIGHT)
        self.page, self.kind, self.read, self.write = page, kind, read, write
        self.area = area or (lambda: page.data["area"])
        self.entry = page.menu.entry(self, width)
        self.entry.insert(0, str(value))
        self.entry.pack(side="left")
        page.menu.button(self, "On the map", self.find).pack(side="left", padx=6)

    def get(self):
        return self.entry.get()

    def find(self):
        try:
            given = self.read(self.get())
        except ValueError:
            given = []  # (half written: choose them afresh)
        found = pick(self.page, self.area(), self.kind, given)
        if found is not None:
            self.entry.delete(0, "end")
            self.entry.insert(0, self.write(found))


def in_line(row, here):
    """The squares a script's line ROW names, as (the map, what to choose, those there now, a function that writes the
    line with others). None for a line without any. HERE: the map being made."""
    indent = row[:len(row) - len(row.lstrip())]
    key, _, rest = row.strip().partition(" ")
    words = rest.split()

    def given(pair):
        return [list(map(int, pair))] if len(pair) == 2 and all(w.isdigit() for w in pair) else []

    def line(*parts):
        return indent + " ".join(map(str, filter(lambda part: part != "", (key, *parts))))
    if key.lower() in ("walk", "open", "close", "remove", "toggle", "block", "unblock"):
        return here, "square", given(words), lambda at: line(*at[0])
    if key.lower() == "move":
        area = int(words[0]) if words and words[0].isdigit() else here
        return area, "square", given(words[1:]), lambda at: line(area, *at[0])
    if key.lower() == "send":
        name, _, to = rest.rpartition(" to ") if " to " in rest else (rest.strip(), "", "")
        words = to.split()
        area = int(words[0]) if words and words[0].isdigit() else here
        return area, "square", given(words[1:]), lambda at: line(name, "to", area, *at[0])
    if key.lower() == "spawn":
        name, _, places = rest.rpartition(" at ") if " at " in rest else (rest.strip(), "", "")
        places, _, side = places.partition(" as ")
        now = [pair for part in places.split(",") for pair in given(part.split())]
        return here, "squares", now, lambda at: line(
            name, "at", ", ".join(f"{x} {y}" for x, y in at), *(("as", side.strip()) if side.strip() else ()))
    return None
