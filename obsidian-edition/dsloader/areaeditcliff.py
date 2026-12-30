"""The editor's Cliffs: choose a shape, the two grounds and the rock's colours, then draw on the map
(areacoast). Each stroke goes in as ordinary edits, and Undo takes it out again."""
import tkinter as tk
from tkinter import messagebox

from PIL import Image, ImageDraw, ImageTk

from . import areacoast, arearecast, art
from .areas import COLS, ROWS, SQ
from .areapiece import MOST
from .editormenu import AMBER, GOLD, NIGHT, WELL

MARK = "#68ffc6"
SHAPES = (
    ("High ground", "ground", "Draw round it. A cliff faces south, a rim lies north, and the coast is notched."),
    ("Crag", "crag", "Draw round it. A rock that stands on the ground. Nobody reaches the top."),
    ("Rock face", "front", "Draw a line from side to side. The high ground is north of it."),
    ("Rim", "back", "Draw a line from side to side. The high ground is south of it."),
)
OWN = "This map has these cliffs already, so new ones match them."
SIZE = 4  # How large the window shows the four tiles of a ground.


def inside(points):
    """The squares inside a drawn outline, its last point joined to its first."""
    image = Image.new("1", (COLS, ROWS))
    if len(points) > 2:
        ImageDraw.Draw(image).polygon(points, fill=1, outline=1)
    pixels = image.load()
    return [(x, y) for y in range(ROWS) for x in range(COLS) if pixels[x, y]]


class Cliffs:
    NAME, SHAPES = "Cliffs", SHAPES

    def __init__(self, editor):
        self.editor = editor
        self.shape = self.SHAPES[0][1]
        self.active = False  # Drawing: the map's clicks are ours.
        self.picking = None  # "land" or "low" while the next click chooses that ground.
        self.use = None
        self.points = []
        self.map = None  # Which map the colours were chosen for.

    def fresh(self):
        """Choose the grounds and colours again once another map is open."""
        now = self.editor.path, *(self.editor.layout[k] for k in ("game", "source", "area"))
        if now != self.map:
            self.forget()
            self.map = now

    def forget(self):
        self.use = None

    # ---- on the map ----
    def hint(self):
        if self.picking:
            name = "high" if self.picking == "land" else "low"
            self.editor.ask(f"Click a square of the {name} ground. Escape to go back.")
            return
        self.editor.ask(f"{self.title()}. {self.told()} Escape when done.")

    def title(self):
        return next(title for title, shape, _ in self.SHAPES if shape == self.shape)

    def told(self):
        return next(text for _, shape, text in self.SHAPES if shape == self.shape)

    def back(self, errors):
        """Escape: from choosing a ground to the window, else out of drawing."""
        if self.picking:
            return self.choose(errors)
        self.stop()

    def stop(self):
        self.active, self.picking = False, None
        self.points = []
        self.editor.map.delete("cliff")
        self.editor.hint()

    def press(self, x, y, errors):
        col, row = x//SQ, y//SQ
        if self.picking:
            tiles = areacoast.shown(self.editor.stock, self.editor.layout)
            self.use = self.use._replace(**{self.picking: areacoast.block(tiles, col, row)})
            self.choose(errors)
            return
        self.points = [(col, row)]

    def drag(self, x, y):
        at = max(0, min(COLS-1, x//SQ)), max(0, min(ROWS-1, y//SQ))
        if not self.points or at == self.points[-1]:
            return
        self.trace(self.points[-1], at, SQ * self.editor.zoom)
        self.points.append(at)

    def trace(self, last, at, size):
        """Show the stroke as it grows."""
        self.editor.map.create_line(*((v+.5)*size for v in (*last, *at)), fill=MARK, width=3, tags="cliff")

    def release(self, errors):
        points, self.points = self.points, []
        self.editor.map.delete("cliff")
        if len(points) > 1:
            self.lay(points, errors)

    def lay(self, points, errors):
        from .terrain import line
        editor = self.editor
        if self.shape in ("ground", "crag"):
            squares = inside(points)
        else:
            squares = [at for a, b in zip(points, points[1:]) for at in line(a, b)]
        try:
            drawn = areacoast.draw(editor.stock, editor.layout, self.shape, squares, self.use)
        except errors as error:
            messagebox.showerror(self.NAME, str(error))
            return
        self.keep(drawn)

    def keep(self, drawn):
        editor = self.editor
        editor.before()
        editor.layout = drawn.layout
        if editor.commit():
            editor.ask(f"{self.title()} drawn. Room for {drawn.left} of {MOST} tile pictures. "
                       "Draw another, or Escape when done.")

    # ---- the window ----
    def choose(self, errors):
        editor, menu = self.editor, self.editor.menu
        self.active = True
        self.picking = None
        self.fresh()
        self.use = self.use or areacoast.grounds(editor.stock, editor.layout)
        window, panel = menu.dialog(editor.root, "Cliffs")
        shapes = tk.Frame(panel, bg=NIGHT)
        shapes.pack(pady=(0, 6))
        note = menu.label(panel, self.told(), GOLD)
        note.pack(pady=(0, 10))

        def pick(shape):
            self.shape = shape
            menu.caption(note, self.told(), GOLD)
            row()

        def row():
            for child in shapes.winfo_children():
                child.destroy()
            for title, shape, _ in SHAPES:
                menu.button(shapes, title, lambda s=shape: pick(s), active=shape == self.shape).pack(side="left", padx=4)

        grounds = tk.Frame(panel, bg=NIGHT)
        grounds.pack(pady=4)
        window.photos = []
        for column, (name, title) in enumerate((("land", "High ground"), ("low", "Low ground"))):
            menu.label(grounds, title, AMBER).grid(row=0, column=column, padx=24)
            photo = ImageTk.PhotoImage(self.ground(getattr(self.use, name)))
            window.photos.append(photo)
            tk.Label(grounds, image=photo, bg=WELL, bd=0).grid(row=1, column=column, pady=6)

            def sample(name=name):
                window.destroy()
                self.picking = name
                self.hint()
            menu.button(grounds, "Pick on the map", sample).grid(row=2, column=column, padx=24)
        menu.label(panel, "The rock's colours", AMBER).pack(pady=(12, 4))
        if areacoast.own(editor.layout):
            menu.label(panel, OWN, GOLD).pack()
        else:
            ramps = areacoast.ramps(editor.stock, editor.layout)
            self.swatches(panel, ramps, self.use.ramp, lambda ramp: setattr(self, "use", self.use._replace(ramp=ramp)))
            if "recast" in editor.layout:
                menu.label(panel, "Every cliff on the map takes these grounds and colours.", GOLD).pack(pady=(8, 0))
        window.start = self.foot(window, panel)
        row()
        window.pick = pick
        menu.show(window)
        return window

    def swatches(self, panel, ramps, now, choose):
        """Bars of the palette's colours to click on. CHOOSE is called with the one clicked."""
        editor = self.editor
        if now not in ramps:
            ramps.insert(0, now)
        bars = tk.Canvas(panel, bg=NIGHT, highlightthickness=0, width=512, height=26 * ((len(ramps)+1) // 2))
        bars.pack()
        palette = arearecast.palette_of(editor.stock, editor.layout)

        def paint(now):
            bars.delete("all")
            for i, ramp in enumerate(ramps):
                x, y = i % 2 * 258, i // 2 * 26
                for n in range(240):
                    c = ramp[n * len(ramp) // 240]
                    bars.create_line(x+6+n, y+4, x+6+n, y+20, fill="#%02x%02x%02x" % tuple(
                        v*255//63 for v in palette[3*c:3*c+3]))
                if ramp == now:
                    bars.create_rectangle(x+3, y+1, x+248, y+22, outline=MARK, width=2)

        def click(event):
            i = event.y // 26 * 2 + event.x // 258
            if i < len(ramps):
                choose(ramps[i])
                paint(ramps[i])
        bars.bind("<Button-1>", click)
        paint(now)
        return bars

    def foot(self, window, panel):
        """The window's Draw and Cancel. Gives what Draw does."""
        menu = self.editor.menu
        foot = tk.Frame(panel, bg=NIGHT)
        foot.pack(side="bottom", pady=(12, 0))

        def start():
            window.destroy()
            self.hint()

        def cancel():
            window.destroy()
            self.stop()
        window.draw = menu.button(foot, "Draw", start, active=True)
        window.draw.pack(side="left", padx=6)
        menu.button(foot, "Cancel", cancel).pack(side="left", padx=6)
        window.protocol("WM_DELETE_WINDOW", cancel)
        window.bind("<Return>", lambda e: start())
        window.bind("<Escape>", lambda e: cancel())
        return start

    def ground(self, refs):
        """A picture of a ground's four tiles, twice across."""
        editor = self.editor
        palette = arearecast.palette_of(editor.stock, editor.layout)
        image = Image.new("P", (4*SQ, 2*SQ))
        image.putpalette(bytes(v*255//63 for v in palette))
        for i, ref in enumerate(refs):
            rows = art.decode_frame(editor.stock.ground_tile(ref, palette))[2]
            tile = Image.new("P", (SQ, SQ))
            tile.putdata([p or 0 for line in rows for p in line])
            for across in (0, 2*SQ):
                image.paste(tile, (across + i % 2 * SQ, i // 2 * SQ))
        return image.convert("RGB").resize((4*SQ*SIZE//2, 2*SQ*SIZE//2), Image.Resampling.NEAREST)
