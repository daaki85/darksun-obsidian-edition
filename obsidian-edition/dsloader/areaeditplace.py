"""Doors and triggers drawn on the map: a box for the ground the party walks on, a click for where it arrives.
A door is four of these, two on each map, and goes in as one step for Undo."""
from tkinter import messagebox

from . import areacheck, areaeditmaps, areas
from .areaeditcliff import Cliffs
from .areas import COLS, ROWS, SQ
from .editormenu import GOLD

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


def within(square, rect):
    return rect[0] <= square[0] < rect[0] + rect[2] and rect[1] <= square[1] < rect[1] + rect[3]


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
        """A new trigger goes in, and its page opens to say what happens."""
        editor = self.editor
        if not self.open_ground(rect):
            return self.refuse("Nobody can walk there. Drag the box over open ground.")
        self.stop()
        editor.before()
        rows = editor.layout.setdefault("triggers", [])
        rows.append({"rect": rect, "actions": [{"message": "Welcome."}]})
        if editor.commit():
            editor.scripts("Triggers", len(rows) - 1)


class DrawDoor(Placing):
    NAME = "Doorway"

    def __init__(self, editor):
        super().__init__(editor)
        self.other, self.found = None, {}

    # ---- the window ----
    def choose(self, errors):
        """What to do about the door, or straight to drawing one."""
        editor, menu = self.editor, self.editor.menu
        if "door" not in editor.layout:
            return self.begin(errors)
        window, panel = menu.dialog(editor.root, "Doorway")
        there = areaeditmaps.label(editor.stock.game, editor.layout["door"]["from"])
        menu.label(panel, f"This map's door leads to area {there}", GOLD).pack(padx=16, pady=(0, 10))

        def chose(action):
            window.destroy()
            action()
        for text, action in (("Show it on the map", editor.locate), ("Draw it again", lambda: self.begin(errors)),
                             ("Set it by numbers", editor.door), ("Remove it", editor.remove_door),
                             ("Close", lambda: None)):
            menu.button(panel, text, lambda a=action: chose(a), width=230).pack(pady=3)
        menu.show(window)

    def begin(self, errors):
        editor = self.editor
        stock, layout = editor.stock, editor.layout
        numbers = [n for n in editor.numbers() if n != layout["area"]]
        first = layout.get("door", {}).get("from", layout["source"])
        other = areaeditmaps.pick(editor.menu, editor.root, stock, "Doorway", "Which map does the door lead to?",
                                  numbers, first, errors)
        if other is not None:
            self.other, self.found, self.active = other, {}, True
            self.turn()

    # ---- on the map ----
    def step(self):
        return STEPS[len(self.found)]

    def abroad(self):
        """The other map's number while its half is being drawn."""
        return self.other if self.active and self.step()[1] == "there" else None

    def turn(self):
        """Show the map the next mark goes on."""
        editor = self.editor
        if editor.neighbour != bool(self.abroad()):
            editor.neighbour = bool(self.abroad())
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
        if not self.found:
            return self.stop()
        self.found.popitem()
        self.turn()

    def stop(self):
        editor = self.editor
        self.active, self.points, self.found = False, [], {}
        editor.map.delete("cliff", "sketch")
        if editor.neighbour:
            editor.neighbour = False
            editor.draw()
        editor.hint()

    def lay(self, rect, errors):
        key = self.step()[0]
        if key in ("enter", "leave"):
            rect = rect[:2]
            if within(rect, self.found["inside" if key == "enter" else "outside"]):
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
        old = editor.layout.get("door", {})
        if old.get("from") == self.other:  # ("cleanup", which has no mark here, is for that neighbour)
            door = {**old, **door}
        try:
            areas.doorway(dict(editor.stock.scripts), dict(editor.layout, door=door))
        except errors as error:
            return messagebox.showerror("Check the doorway", str(error))
        editor.before()
        editor.layout["door"] = door
        if editor.commit():
            editor.locate()
            editor.status.set("The door is in. Drag its marks to move them, or use Undo to take it out.")
