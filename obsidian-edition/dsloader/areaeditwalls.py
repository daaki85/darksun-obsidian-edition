"""The editor's Walls: choose a shape and its colours, then draw a dungeon or ruined brick walls on the map
(areawalls). Each stroke goes in as ordinary edits, and Undo takes it out again."""
import tkinter as tk
from tkinter import messagebox

from PIL import ImageTk

from . import areacoast, areawalls
from .areaeditcliff import MARK, Cliffs
from .areas import SQ
from .editormenu import AMBER, GOLD, NIGHT, WELL

SHAPES = (
    ("Room", "room", "Drag a box for the floor. The walls go up round it."),
    ("Passage", "passage", "Draw a line, straight or with one corner. The floor is three squares wide."),
    ("Solid rock", "rock", "Drag a box to close it with rock, black where no wall shows."),
    ("Wall", "wall", "Draw a line. A corner is fine, and it joins other walls."),
    ("Four walls", "house", "Drag a box. A wall goes up on each side."),
    ("Breach", "breach", "Drag a box over part of a brick wall to break it down."),
)
BOXES = "room", "rock", "house", "breach"
WORN = "Whole", "Worn", "Ruined"


class Walls(Cliffs):
    NAME, SHAPES = "Walls", SHAPES

    def __init__(self, editor):
        super().__init__(editor)
        self.uses = {}  # {kit: Colours}, as chosen
        self.worn = 1

    def forget(self):
        super().forget()
        self.uses = {}

    @property
    def kit(self):
        return areawalls.KITS[self.shape]

    def hint(self):
        if self.picking:
            self.editor.status.set("Click a square of the ground the walls stand on. Escape to go back.")
        else:
            super().hint()

    def trace(self, last, at, size):
        if self.shape not in BOXES:
            return super().trace(last, at, size)
        self.editor.map.delete("cliff")
        west, north, east, south = areawalls.box([self.points[0], at])
        self.editor.map.create_rectangle(west*size, north*size, (east+1)*size, (south+1)*size,
                                         outline=MARK, width=3, tags="cliff")

    def lay(self, points, errors):
        editor = self.editor
        if self.shape in BOXES:
            points = points[0], points[-1]
        try:
            drawn = areawalls.draw(editor.stock, editor.layout, self.shape, points, self.use, self.worn)
        except errors as error:
            messagebox.showerror(self.NAME, str(error))
            return
        self.keep(drawn)

    def choose(self, errors):
        editor, menu = self.editor, self.editor.menu
        self.active, self.picking = True, None
        self.fresh()
        window, panel = menu.dialog(editor.root, "Walls")
        rows = [tk.Frame(panel, bg=NIGHT) for _ in range(2)]
        for frame in rows:
            frame.pack(pady=3)
        note = menu.label(panel, self.told(), GOLD)
        note.pack(pady=(5, 10))
        body = tk.Frame(panel, bg=NIGHT)
        body.pack()

        def pick(shape):
            old, self.shape = self.shape, shape
            try:
                self.use = self.uses.get(self.kit) or areawalls.colours(editor.stock, editor.layout, self.kit)
            except errors as error:
                self.shape = old
                messagebox.showerror(self.NAME, str(error))
                return
            menu.caption(note, self.told(), GOLD)
            for frame, kit, title in zip(rows, ("dungeon", "ruins"), ("Dungeon", "Brick")):
                for child in frame.winfo_children():
                    child.destroy()
                menu.label(frame, title, AMBER).pack(side="left", padx=8)
                for name, shape, _ in SHAPES:
                    if areawalls.KITS[shape] == kit:
                        menu.button(frame, name, lambda s=shape: pick(s), active=shape == self.shape).pack(
                            side="left", padx=4)
            for child in body.winfo_children():
                child.destroy()
            (self.dungeon if self.kit == "dungeon" else self.brick)(window, body)
            menu.show(window)

        window.start, window.pick = self.foot(window, panel), pick
        pick(self.shape)
        return window

    def colour(self, **changes):
        self.use = self.uses[self.kit] = self.use._replace(**changes)

    def bars(self, body, title, part, field):
        """The palette's runs to choose from. A map of the kit's own area has the colours already."""
        editor, stock = self.editor, self.editor.stock
        if areawalls.own(editor.layout, self.kit):
            return
        editor.menu.label(body, title, AMBER).pack(pady=(8, 4))
        self.swatches(body, areawalls.ramps(stock, editor.layout, self.kit, part), getattr(self.use, field),
                      lambda ramp: self.colour(**{field: ramp}))

    def dungeon(self, window, body):
        self.bars(body, "The rock's colours", "rock", "ramp")
        self.bars(body, "The floor's colours", "floor", "ground")

    def brick(self, window, body):
        menu = self.editor.menu
        menu.label(body, "The ground the walls stand on", AMBER).pack()
        window.photo = ImageTk.PhotoImage(self.ground(self.use.ground))
        tk.Label(body, image=window.photo, bg=WELL, bd=0).pack(pady=6)

        def sample():
            window.destroy()
            self.picking = "ground"
            self.hint()
        menu.button(body, "Pick on the map", sample).pack()
        self.bars(body, "The brick's colours", "rock", "ramp")
        state = tk.Frame(body, bg=NIGHT)
        state.pack(pady=(10, 0))

        def wear(worn=None):
            self.worn = self.worn if worn is None else worn
            for child in state.winfo_children():
                child.destroy()
            menu.label(state, "New walls are", AMBER).pack(side="left", padx=8)
            for n, name in enumerate(WORN):
                menu.button(state, name, lambda n=n: wear(n), active=n == self.worn).pack(side="left", padx=4)
        wear()

    def press(self, x, y, errors):
        if self.picking:
            tiles = areacoast.shown(self.editor.stock, self.editor.layout)
            self.colour(ground=areacoast.block(tiles, x//SQ, y//SQ))
            return self.choose(errors)
        super().press(x, y, errors)
