"""Doors and triggers drawn on the map: a box for the ground the party walks on, a click for where it arrives.
A door is four of these, two on each map, and goes in as one step for Undo."""
import tkinter as tk
from tkinter import messagebox

from . import areacheck, areaeditmaps, areas
from .areaeditcliff import Cliffs
from .areaeditstory import StoryDialog
from .areas import COLS, ROWS, SQ
from .editormenu import GOLD, NIGHT

# A door's four marks in the order they are drawn: its key, the map it is on, what to do.
STEPS = (("inside", "here", "Drag a box where the party leaves this map"),
         ("enter", "here", "Click the square where the party arrives on this map, clear of the box"),
         ("outside", "there", "Drag a box where the party leaves {there}"),
         ("leave", "there", "Click the square where the party arrives in {there}, clear of the box"))
COLOURS = {True: "#5affda", False: "#fff36a"}  # a box, a square


def box(first, last):
    """[column, row, width, height] of the box dragged between two squares."""
    (a, b), (c, d) = first, last
    return [min(a, c), min(b, d), abs(a-c) + 1, abs(b-d) + 1]


class Placing(Cliffs):
    """What both share: a stroke is a box, shown while it is dragged."""
    COLOUR = COLOURS[True]

    def drag(self, x, y):
        if self.points:
            self.points = [self.points[0], (max(0, min(COLS-1, x//SQ)), max(0, min(ROWS-1, y//SQ)))]
            self.mark(box(*self.points), self.COLOUR, "cliff")

    def release(self, errors):
        points, self.points = self.points, []
        self.editor.map.delete("cliff")
        self.lay(box(points[0], points[-1]), errors)

    def open_ground(self, rect):
        """The party can walk on some of these squares of the map that shows."""
        x, y, w, h = (*rect, 1, 1)[:4]
        grid = self.editor.shown["GMAP", self.editor.number]
        return any(areacheck.walkable(grid, col, row) for row in range(y, y+h) for col in range(x, x+w))

    def refuse(self, why):
        self.editor.root.bell()
        self.editor.ask(why)

    def mark(self, rect, colour, tag):
        size = SQ * self.editor.zoom
        x, y, w, h = rect
        self.editor.map.delete(tag)
        self.editor.map.create_rectangle(x*size, y*size, (x+w)*size-1, (y+h)*size-1, outline=colour, width=3, tags=tag)


class DrawTrigger(Placing):
    NAME, COLOUR = "Trigger", "#ffaf68"

    def choose(self, errors):
        self.active = True
        self.hint()

    def hint(self):
        self.editor.ask("Trigger. Drag a box over the ground that sets it off. Escape when done.")

    def lay(self, rect, errors):
        """The new trigger's page opens to say what happens. Apply there puts it on the map."""
        if not self.open_ground(rect):
            return self.refuse("Nobody can walk there. Drag the box over open ground.")
        self.stop()
        self.editor.scripts("Triggers", rect)


class DrawDoor(Placing):
    NAME = "Doorway"

    def __init__(self, editor):
        super().__init__(editor)
        self.other, self.found, self.index = None, {}, 0

    # ---- the window ----
    def choose(self, errors):
        """What to do about the door, or straight to drawing one."""
        editor, menu = self.editor, self.editor.menu
        doors = areas.doors(editor.layout)
        if not doors:
            return self.begin(errors)
        window, panel = menu.dialog(editor.root, "Doorway")
        menu.label(panel, "This map's doors, and where they lead", GOLD).pack(padx=16, pady=(0, 10))
        rows = [f"Door {i}   to {areaeditmaps.label(editor.stock.game, door['from'])}" for i, door in enumerate(doors, 1)]
        side = tk.Frame(panel, bg=NIGHT)
        side.pack(pady=(0, 10))
        box = StoryDialog.listing(side, rows, 38, min(8, len(rows)))
        box.selection_set(editor.door_in_view()[0])

        def chose(action):
            index = box.curselection()[0] if box.curselection() else 0
            window.destroy()
            action(index)

        def show(index):
            editor.door_focus = index
            editor.view_controls()
            editor.locate()
        box.bind("<Double-Button-1>", lambda e: chose(show))
        for text, action in (("Show it on the map", show), ("Draw it again", lambda i: self.begin(errors, i)),
                             ("Set it by numbers", editor.door), ("Remove it", editor.remove_door),
                             ("Draw another door", lambda i: self.begin(errors, len(doors))), ("Close", lambda i: None)):
            menu.button(panel, text, lambda a=action: chose(a), width=230).pack(pady=3)
        menu.show(window)

    def begin(self, errors, index=0):
        """Draw the door at INDEX among the layout's again, or a new one."""
        editor = self.editor
        doors = areas.doors(editor.layout)
        first = doors[index]["from"] if index < len(doors) else editor.layout["source"]
        other = areaeditmaps.pick(editor.menu, editor.root, editor.stock, "Doorway", "Which map does the door lead to?",
                                  editor.neighbours(), first, errors)
        if other is not None:
            self.other, self.found, self.active, self.index = other, {}, True, index
            try:
                self.turn()
            except errors as error:  # (a map of the player's that can't be built)
                self.stop()
                messagebox.showerror("Doorway", str(error))

    # ---- on the map ----
    def step(self):
        return STEPS[len(self.found)]

    def abroad(self):
        """The other map's number while its half is being drawn."""
        return self.other if self.active and self.step()[1] == "there" else None

    def turn(self):
        """Show the map the next mark goes on."""
        editor = self.editor
        if editor.neighbour != (self.abroad() or 0):
            editor.neighbour = self.abroad() or 0
            editor.selected = None
            editor.draw()
        self.sketch()
        self.hint()

    def sketch(self):
        """The marks made so far on the map that shows."""
        self.editor.map.delete("sketch")
        for i, (key, where, _) in enumerate(STEPS[:len(self.found)]):
            if where == self.step()[1]:
                rect = self.found[key]
                self.mark((*rect, 1, 1)[:4], COLOURS[len(rect) == 4], f"sketch{i}")
                self.editor.map.addtag_withtag("sketch", f"sketch{i}")

    def hint(self):
        there = areaeditmaps.name(self.editor.stock.game, self.other) or f"area {self.other}"
        self.editor.ask(f"Door, {len(self.found) + 1} of 4.  {self.step()[2].format(there=there)}. "
                        "Escape goes back.")

    def drag(self, x, y):
        if self.step()[0] in ("inside", "outside"):
            super().drag(x, y)

    def back(self, errors):
        self.points = []  # (a box still being dragged: letting go of the button lays nothing)
        self.editor.map.delete("cliff")
        if not self.found:
            return self.stop()
        self.found.popitem()
        self.turn()

    def stop(self):
        editor = self.editor
        self.active, self.points, self.found = False, [], {}
        editor.map.delete("cliff", "sketch")
        if editor.neighbour:
            editor.neighbour = 0
            editor.draw()
        editor.hint()

    def lay(self, rect, errors):
        key = self.step()[0]
        if key in ("enter", "leave"):
            rect = rect[:2]
            if areas.within(rect, self.found["inside" if key == "enter" else "outside"]):
                return self.refuse("The party would go straight back through the door. Click a square outside the box.")
            if not self.open_ground(rect):
                return self.refuse("Nobody can stand there. Click a square of open ground.")
        elif not self.open_ground(rect):
            return self.refuse("Nobody can walk there. Drag the box over open ground.")
        self.found[key] = rect
        if len(self.found) < len(STEPS):
            return self.turn()
        editor, door = self.editor, {"from": self.other, **self.found}
        self.stop()
        layout = areas.with_door(editor.layout, self.index, door)
        try:
            areas.doorway(dict(editor.stock.scripts), layout)
            areas.apart(layout)
        except errors as error:
            return messagebox.showerror("Check the doorway", str(error))
        if editor.put_door(layout, self.index):
            editor.status.set("The door is in. Drag its marks to move them, or use Undo to take it out.")
