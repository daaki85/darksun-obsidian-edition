"""The editor's What's here switch: marks over one of the game's own maps, and a panel that says
what a mark, a person, a chest or a trigger is and does (areaview, areaexplain). While it is on,
clicks on the map only look. Nothing here touches the layout."""
import tkinter as tk
from tkinter import ttk

from . import areaview, regionmap as art
from .areas import FREE, OBJECT, SQ
from .editormenu import AMBER, GOLD, INK, NIGHT, WELL

EXIT, TRIGGER, UNKNOWN = "#78e7ff", "#ffaf68", "#ff9a94"
# The badge over a figure or a thing: its letter and colour.
BADGES = {"foe": ("!", "#ff5a52"), "talk": ("T", "#fff36a"), "use": ("U", "#c99cff"), "chest": ("C", "#6cf08c")}
LEGEND = (("foe", "Foe"), ("talk", "Talk"), ("use", "Use"), ("chest", "Holds things"))
HINT = "What's here   |   Click an exit, a trigger, a person or a thing. Nothing you click changes the map."
FONT = ("Helvetica", -15)


class View:
    def __init__(self, editor):
        self.editor = editor
        self.atlas = areaview.Atlas(editor.stock)
        self.on = False
        self.found = None
        self.window = None

    def offered(self):
        """One of the game's own maps is showing."""
        editor = self.editor
        if editor.neighbour:
            return editor.neighbour not in FREE[editor.stock.game]
        return editor.layout["area"] == editor.layout["source"]

    def active(self):
        return self.on and self.offered()

    def toggle(self):
        if self.on:
            self.close()
        else:
            self.editor.let_go()  # (a door's other end closes with it: the map may be one with no marks now)
        self.on = not self.on and self.offered()
        self.editor.select(None)
        self.editor.refresh_map()
        self.editor.view_controls()
        self.editor.hint()

    def close(self):
        if self.window:
            self.window.destroy()
        self.window = None

    def controls(self, bar):
        if not self.offered():
            return
        menu = self.editor.menu
        menu.button(bar, "What's here", self.toggle, active=self.on).pack(side="left", padx=(6, 1))
        if self.on:
            menu.button(bar, "On arrival", self.arrival).pack(side="left", padx=1)
            legend = tk.Frame(bar, bg=NIGHT)
            legend.pack(side="bottom", fill="x", before=bar.winfo_children()[0], padx=4, pady=(3, 0))
            for letter, colour, text in (*((*BADGES[mark], text) for mark, text in LEGEND), ("+", INK, "Brought in"),
                                         ("  ", EXIT, "Exit"), ("  ", TRIGGER, "Trigger")):
                tk.Label(legend, text=letter, bg=colour, fg="#100e23", font=("Helvetica", -13, "bold"), padx=4,
                         bd=0).pack(side="left", padx=(6, 4))
                tk.Label(legend, text=text, bg=NIGHT, fg=INK, font=FONT).pack(side="left", padx=(0, 8))

    # ---- the marks ----
    def draw(self):
        editor = self.editor
        editor.map.delete("here")
        self.found = None
        if not self.active():
            self.close()
            return
        area = editor.number
        rows = list(OBJECT.iter_unpack(editor.shown["ETAB", area])) if editor.neighbour else editor.placed
        # Small places last, so they stay on top of the large ones they lie in.
        self.places = sorted(self.atlas.places(area), key=lambda p: -p.rect[2] * p.rect[3])
        self.found = self.atlas.things(area, rows)
        self.taken, self.labels, self.badges = [], [], []
        for place in self.places:
            self.outline(place)
        for thing in self.found:
            if thing.marks or thing.index is None:
                self.badge(thing)
        for place in sorted(self.places, key=lambda p: not p.leads):
            self.name(place)

    def outline(self, place):
        size = SQ * self.editor.zoom
        x, y, w, h = place.rect
        colour = EXIT if place.leads else TRIGGER
        for line, width in (("#100e23", 4), (colour, 2)):
            self.editor.map.create_rectangle(x*size+1, y*size+1, (x+w)*size-2, (y+h)*size-2, outline=line, width=width,
                                             dash=() if place.leads or line != colour else (6, 3), tags="here")

    def free(self, box):
        a, b, c, d = box
        width, height = art.W*self.editor.zoom, art.H*self.editor.zoom
        return a >= 0 and b >= 0 and c <= width and d <= height and not any(
            a < g and c > e and b < h and d > f for e, f, g, h in self.taken)

    def name(self, place):
        """An exit's words, or a trigger's T beside its squares where there is room."""
        canvas, size = self.editor.map, SQ * self.editor.zoom
        x, y, w, h = place.rect
        left, top, right, bottom = x*size, y*size, (x+w)*size, (y+h)*size
        colour = EXIT if place.leads else TRIGGER
        label = canvas.create_text(0, 0, text=self.atlas.title(place), font=("Helvetica", -14, "bold"), fill=colour,
                                   anchor="nw", tags="here")
        a, b, c, d = canvas.bbox(label)
        wide, high = c-a+10, d-b+4
        middle, centre = (left+right-wide)//2, (top+bottom-high)//2
        spots = [(middle, top-high-2), (middle, bottom+2), (right+3, centre), (left-wide-3, centre)]
        # An exit is always named, further off if it must be.
        spots += [(u, v+step) for step in range(high, high*5, high) for u, v in ((middle, bottom), (middle, top-2*step))]
        edge = art.W*self.editor.zoom - wide, art.H*self.editor.zoom - high
        spots = [(max(0, min(edge[0], u)), max(0, min(edge[1], v))) for u, v in spots]
        spot = next((s for s in spots if self.free((*s, s[0]+wide, s[1]+high))), None)
        if spot is None:
            if not place.leads:
                canvas.delete(label)  # (its dashed outline still shows and answers a click)
                return
            spot = spots[0]
        u, v = spot
        box = (u, v, u+wide, v+high)
        canvas.coords(label, u+5, v+2)
        canvas.tag_lower(canvas.create_rectangle(*box, fill=WELL, outline=colour, tags="here"), label)
        self.taken.append(box)
        self.labels.append((box, place))

    def badge(self, thing):
        """Its letters in a row over its head, moved up past any already there."""
        editor, z = self.editor, self.editor.zoom
        x, y, height, flags, obj = thing.row
        try:
            dx, dy, frame = art.object_frame(editor.showing, obj)
            top, middle = y - dy - height, x - dx + frame.w//2
        except KeyError:
            top, middle = y, x
        letters = [BADGES[mark] for mark in thing.marks]
        if thing.index is None:
            letters.append(("+", INK))
        wide, high = 17*len(letters), 17
        left = max(0, min(art.W*z - wide, middle*z - wide//2))
        up = max(0, min(art.H*z - high, top*z - high))
        spots = [(left + side, max(0, up + step)) for step in (0, -18, 18, -36, 36) for side in (0, wide+1, -wide-1)]
        left, up = next((s for s in spots if self.free((*s, s[0]+wide, s[1]+high))), (left, up))
        self.taken.append((left, up, left+wide, up+high))
        self.badges.append((self.taken[-1], thing))
        for i, (letter, colour) in enumerate(letters):
            editor.map.create_rectangle(left+17*i, up, left+17*i+16, up+16, fill=colour, outline="#100e23", width=2,
                                        tags="here")
            editor.map.create_text(left+17*i+8, up+8, text=letter, font=("Helvetica", -13, "bold"), fill="#100e23",
                                   tags="here")

    # ---- what a click means ----
    def at(self, x, y):
        """The trigger or thing at a pixel of the map: a label, then a badge, a figure, a square."""
        z = self.editor.zoom
        for boxes in (self.badges, self.labels):
            for (a, b, c, d), target in reversed(boxes):
                if a <= x*z < c and b <= y*z < d:
                    return target
        placed = [thing.row for thing in self.found]
        index = self.editor.nearest(x, y, placed, self.editor.showing)
        thing = self.found[index] if index is not None else None
        # Floors and walls are placements too: they give way to a trigger lying on them.
        if thing and (thing.kind != "thing" or thing.marks):
            return thing
        for place in reversed(self.places):
            left, top, w, h = place.rect
            if left <= x//SQ < left+w and top <= y//SQ < top+h:
                return place
        return thing

    def press(self, x, y):
        target = self.at(x, y)
        if target is None:
            self.editor.hint()
        elif isinstance(target, areaview.Place):
            self.panel(*self.atlas.about_place(self.editor.number, target), (x, y))
        else:
            self.panel(*self.atlas.about_thing(self.editor.number, target), (x, y))

    def hover(self, x, y):
        target = self.at(x, y)
        if target is None:
            return HINT
        if isinstance(target, areaview.Place):
            return f"{self.atlas.title(target)}     Squares {target.rect[0]}, {target.rect[1]}     Click to read it."
        name = self.editor.stock.names.get(abs(target.row[4]), "Scenery")
        return f"{name}     Object {abs(target.row[4])}     Click to read it."

    def arrival(self):
        self.panel(*self.atlas.about_arrival(self.editor.number))

    # ---- the panel ----
    def panel(self, title, rows, clicked=None):
        """The same window for each click: it stays where the user put it, unless it would hide
        what was clicked."""
        editor = self.editor
        spot = None
        if self.window and self.window.winfo_exists():
            spot = self.window.winfo_x(), self.window.winfo_y()
            self.window.destroy()
        self.window, body = editor.menu.dialog(editor.root, title)
        frame = tk.Frame(body, bg=NIGHT)
        frame.pack()
        text = tk.Text(frame, width=52, height=26, bg=WELL, fg=INK, wrap="word", font=FONT, relief="flat",
                       padx=10, pady=8, spacing1=2, cursor="arrow")
        scroll = ttk.Scrollbar(frame, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        text.pack(side="left")
        scroll.pack(side="left", fill="y")
        text.tag_configure("heading", foreground=GOLD, font=(*FONT, "bold"), spacing1=12, spacing3=3)
        text.tag_configure("unknown", foreground=UNKNOWN)
        for row in rows:
            if row.depth is None:
                text.insert("end", row.text + "\n", "heading")
                continue
            # Deep talks would run off the right side: they stop moving in after ten steps.
            depth = min(row.depth, 10)
            text.tag_configure(f"depth{depth}", lmargin1=18*depth, lmargin2=18*depth+14)
            text.insert("end", row.text + "\n", (f"depth{depth}",) + (() if row.known else ("unknown",)))
        text.configure(state="disabled")
        self.text = text
        editor.menu.label(body, "Notes and numbers last until the script ends.", AMBER).pack(pady=(8, 0))
        editor.menu.label(body, "Flags and saved numbers go into the save.", AMBER).pack(pady=(2, 6))
        editor.menu.button(body, "Close", self.close).pack()
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.window.bind("<Escape>", lambda e: self.close())
        self.window.update_idletasks()
        self.window.geometry("+%d+%d" % self.spot(spot, clicked))

    def spot(self, spot, clicked):
        """Where the panel goes. First over the tiles, which wait while the map is only looked at."""
        root, canvas, z = self.editor.root, self.editor.map, self.editor.zoom
        wide, high = self.window.winfo_reqwidth(), self.window.winfo_reqheight()
        left = root.winfo_rootx() + 4
        right = min(root.winfo_rootx() + root.winfo_width(), root.winfo_screenwidth()) - wide - 24
        top = max(0, min(root.winfo_rooty() + 150, root.winfo_screenheight() - high - 48))
        x, y = spot or (left, top)
        if clicked:
            u = canvas.winfo_rootx() + clicked[0]*z - canvas.canvasx(0)
            v = canvas.winfo_rooty() + clicked[1]*z - canvas.canvasy(0)
            if x - 40 < u < x + wide + 40 and y < v < y + high:
                x = left if u > left + wide + 40 else max(left, right)
        return x, y
