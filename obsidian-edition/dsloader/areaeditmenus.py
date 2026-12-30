"""The area editor's menus, the keys that do the same, and the short bar of buttons beside them."""
from pathlib import Path
import tkinter as tk
import webbrowser

from .areas import ERRORS
from .editormenu import AMBER, EDGE, GOLD, INK, NIGHT, Page, WELL

GUIDE = Path(__file__).resolve().parents[1] / "area-editor.html"
FONT = ("Helvetica", -16)
STAGE = "The map at the other end of the door"
# The keys with no line in a menu, for Help.
HANDS = (("Arrow keys", "Move round the map"), ("Space and drag", "Move round the map"),
         ("Ctrl and the wheel", "Zoom in and out"), ("Right-click", "Pick up the tile, the block or the thing there"),
         ("Ctrl and drag", "Fill a rectangle with ground or blocking"), ("Escape", "Put down what the pointer holds"))


class Command:
    """One line of a menu. TICK gives whether it is on now, READY whether it can be used now."""

    def __init__(self, label, run, tip, key="", tick=None, ready=None):
        self.label, self.run, self.tip, self.key, self.tick, self.ready = label, run, tip, key, tick, ready


def commands(ed):
    """{menu: its lines, None for a rule between two}"""
    def draws(tool):
        return lambda: ed.draw_with(getattr(ed, tool))

    def paints(mode):
        return dict(run=lambda: ed.switch(mode), tick=lambda: ed.mode.get() == mode and not ed.neighbour)

    def page(label):
        return lambda: ed.scripts(label)

    def story(label, tip, name=None):
        return Command(name or label, page(label), tip, ready=ed.editable)

    chosen = lambda: ed.editable() and ed.mode.get() == "Objects" and ed.selected is not None
    door = lambda: bool(ed.doors_here())
    return {
        "File": [
            Command("New map", ed.new, "Copy one of the game's maps onto a free number", "Ctrl+N"),
            Command("Open my map", ed.load, "Open a map you saved", "Ctrl+O"),
            Command("Open a game map", ed.open_area, "Look at one of the game's own maps, or change it"),
            Command("Map numbers", ed.free_areas, "See which numbers are free and which map has each of the others"),
            None,
            Command("Save", ed.save, "Save this map", "Ctrl+S"),
            Command("Save as", lambda: ed.save(True), "Save this map under another name", "Ctrl+Shift+S"),
            None,
            Command("Change game", ed.folder, "Choose another game folder"),
            Command("Quit", ed.quit, "Close the editor"),
        ],
        "Edit": [
            Command("Undo", ed.undo, "Take back the last change", "Ctrl+Z", ready=lambda: ed.steps.past),
            Command("Redo", ed.redo, "Do again what Undo took back", "Ctrl+Y", ready=lambda: ed.steps.future),
            None,
            Command("Mirror", ed.mirror, "Turn the chosen person or thing the other way", ready=chosen),
            Command("Delete", ed.delete, "Take the chosen person or thing off the map", "Delete", ready=chosen),
            Command("Properties", ed.properties, "Change the chosen person or thing", ready=chosen),
            None,
            Command("Map name", ed.rename, "Name this map for the game and the Loader's Journal", ready=ed.editable),
        ],
        "View": [
            Command("Grid", lambda: ed.toggle(ed.grid), "Show the squares and their numbers", "Ctrl+G", ed.grid.get),
            Command("Show blocking", lambda: ed.toggle(ed.blocks), "Colour the squares nobody can walk on", "Ctrl+B",
                    ed.blocks.get),
            Command("What's here", lambda: ed.view.toggle(), "Click people and things on the game's own maps to see what they do",
                    tick=lambda: ed.view.active(), ready=lambda: ed.view.offered()),
            None,
            *(Command(f"Zoom {z}x", lambda z=z: ed.set_zoom(z), f"Show the map at {z} times its size", f"Ctrl+{z}",
                      lambda z=z: ed.zoom == z) for z in (1, 2, 3)),
            None,
            Command("Compare", lambda: ed.compare.show(ERRORS), "Set this map beside one of the game's own",
                    ready=ed.editable),
            Command("Find the door", ed.next_door, "Go to the next door and its arrival square", ready=door),
            Command("Other end of the door", ed.flip, STAGE, tick=lambda: ed.neighbour, ready=door),
        ],
        "Draw": [
            Command("Ground", tip="Paint the ground one tile at a time", **paints("Ground")),
            Command("Blocking", tip="Paint where nobody can walk", **paints("Blocking")),
            Command("People and things", tip="Place people, creatures, chests and scenery", **paints("Objects")),
            Command("Shadows", tip="Shade the floor", **paints("Shadows")),
            None,
            Command("Cliffs", draws("cliffs"), "Draw high ground, crags and coasts", ready=ed.editable),
            Command("Walls", draws("walls"), "Draw dungeon rooms, ruined brick walls, and a town's houses and streets", ready=ed.editable),
            Command("Scatter", draws("scattering"), "Scatter plants and stones over open ground", ready=ed.editable),
            Command("Copy a piece", ed.copy_piece, "Copy a house or a ruin from any map onto this one",
                    ready=ed.editable),
        ],
        "Story": [
            story("Placement", "What the chosen person or thing says, does and carries", "Person or thing"),
            Command("New trigger", draws("trips"), "Draw a place that does something when the party walks over it",
                    ready=ed.editable),
            story("Triggers", "What each trigger does"),
            Command("Doorway", draws("doors"), "Join this map to another by drawing the door on both", ready=ed.editable),
            None,
            story("Quest flags", "What your story remembers"),
            story("Items", "Make items of your own"),
            story("Rest", "Whether the party can rest here, and what may come"),
            story("Visits", "People who may be there when the party arrives"),
            story("Hours", "When the game's own people are here"),
            story("Quests", "What the Loader's Journal says of your quests"),
            story("This map", "The sky, the night, and the maps this one needs"),
            None,
            story("Original scenes", "What you added to the game's own talks and scenes"),
            story("Read scripts", "Read the game's own scripts, and add to them"),
        ],
        "Test": [
            Command("Check area", ed.check_area, "Look for mistakes on this map", "F6"),
            Command("Check all maps", ed.check_all, "Look for mistakes across every map of the game"),
            None,
            Command("Test from here", ed.test_here, "Start the game on a square of this map", "F5"),
        ],
        "Help": [
            Command("The guide", guide, "Open the area editor guide on this computer", "F1"),
            Command("Keys", lambda: keys_window(ed), "Every key and what it does"),
        ],
    }


# The bar: (the menu, its line), a rule where None stands.
BAR = (("File", "Save"), None, ("Edit", "Undo"), ("Edit", "Redo"), None, ("Story", "Doorway"),
       ("Story", "Person or thing", "Scripts"), None, ("Test", "Check area"), ("Test", "Test from here"))


def guide():
    webbrowser.open(GUIDE.as_uri())


def keys_window(ed):
    window, panel = ed.menu.dialog(ed.root, "Keys")
    ed.menu.button(panel, "Close", window.destroy).pack(side="bottom", pady=(10, 0))
    page = Page(window, panel)
    body = page.body
    rows = [(c.key, c.tip) for lines in ed.commands.values() for c in lines if c and c.key]
    for i, (key, what) in enumerate((*rows, *HANDS)):
        tk.Label(body, text=key, bg=NIGHT, fg=GOLD, font=FONT).grid(row=i, column=0, sticky="w", padx=(10, 24), pady=1)
        tk.Label(body, text=what, bg=NIGHT, fg=INK, font=FONT).grid(row=i, column=1, sticky="w", padx=(0, 10))
    page.fit()
    ed.menu.show(window)
    return window


class Bar(tk.Frame):
    """The menus on the left, the buttons used most on the right, or under them in a narrow window."""

    def __init__(self, parent, ed):
        super().__init__(parent, bg=NIGHT, pady=4)
        self.ed, self.menus = ed, {}
        ed.commands = commands(ed)
        self.names, self.buttons = tk.Frame(self, bg=NIGHT), tk.Frame(self, bg=NIGHT)
        for name, lines in ed.commands.items():
            self.menus[name] = self.menu(name, lines)
        found = {(name, c.label): c for name, lines in ed.commands.items() for c in lines if c}
        for entry in BAR:
            if entry is None:
                tk.Frame(self.buttons, bg=EDGE, width=2, height=26).pack(side="left", padx=9)
                continue
            command = found[entry[:2]]
            ed.menu.button(self.buttons, entry[-1], command.run,
                           tip=command.tip + (f"  ({command.key})" if command.key else "")).pack(side="left", padx=2)
        self.rows = 0
        self.bind("<Configure>", lambda e: self.lay(e.width))
        self.bind_keys()

    def lay(self, width):
        rows = 1 if width >= self.names.winfo_reqwidth() + self.buttons.winfo_reqwidth() + 40 else 2
        if rows != self.rows:
            self.rows = rows
            self.names.grid(row=0, column=0, sticky="w", padx=(10, 0))
            self.buttons.grid(row=rows-1, column=rows % 2, sticky="e" if rows == 1 else "w", padx=(4, 10))
            self.columnconfigure(0, weight=1)

    def menu(self, name, lines):
        ed = self.ed
        picture = [ed.menu.lettering(name, colour, 14, 8) for colour in (INK, GOLD)]
        head = tk.Menubutton(self.names, text=name, underline=0, image=picture[0], bg=NIGHT, activebackground=EDGE,
                             bd=0, highlightthickness=0, padx=0, pady=0, cursor="hand2")
        head.pictures = picture
        head.pack(side="left")
        head.bind("<Enter>", lambda e: head.configure(image=picture[1]), add="+")
        head.bind("<Leave>", lambda e: head.configure(image=picture[0]), add="+")
        drop = tk.Menu(head, tearoff=False, bg=WELL, fg=INK, activebackground=EDGE, activeforeground=GOLD,
                       disabledforeground="#6d6a86", selectcolor=AMBER, font=FONT, bd=1, activeborderwidth=3,
                       relief="solid")
        for line in lines:
            if line is None:
                drop.add_separator()
            elif line.tick:
                line.on = tk.BooleanVar(drop)
                drop.add_checkbutton(label=line.label, accelerator=line.key, variable=line.on, command=line.run)
            else:
                drop.add_command(label=line.label, accelerator=line.key, command=line.run)

        def opening():
            for i, line in enumerate(lines):
                if line:
                    if line.tick:
                        line.on.set(bool(line.tick()))
                    drop.entryconfigure(i, state="normal" if self.ready(line) else "disabled")

        def told(event):
            at = drop.index("active")
            if at is not None and lines[at]:
                ed.status.set(lines[at].tip)
        drop.configure(postcommand=opening)
        drop.bind("<<MenuSelect>>", told)
        drop.bind("<Unmap>", lambda e: ed.layout and ed.hint())
        head.configure(menu=drop)
        return drop

    def ready(self, line):
        return bool(self.ed.layout) and (line.ready is None or bool(line.ready()))

    def bind_keys(self):
        """The keys the menus name. Undo, Redo and Delete have theirs in editor.py."""
        ed = self.ed
        found = {}
        for line in (c for lines in ed.commands.values() for c in lines if c and c.key):
            if line.label not in ("Undo", "Redo", "Delete"):
                *held, key = line.key.split("+")
                found.setdefault((bool(held), key.lower() if held else key), {})["Shift" in held] = line
        for (control, key), lines in found.items():
            def pressed(event, control=control, lines=lines):
                line = lines.get(control and bool(event.state & 1))
                if line and not ed.under_dialog() and self.ready(line):
                    line.run()
                return "break"
            for each in {key, key.upper()} if control else {key}:  # (a capital with Shift, or with Caps Lock on)
                ed.root.bind(f"<Control-Key-{each}>" if control else f"<{each}>", pressed)
