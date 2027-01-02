"""Run with python -m dsloader.editor [game folder]. Pillow is only needed to edit."""
import copy
import json
import struct
import subprocess
import sys
import tempfile
import tkinter as tk
import traceback
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, ttk

from PIL import Image, ImageTk

from . import areaart, areablank, areacheck, areaeditmaps, areaeditnames, areaeditpages, areaeditrecovery, arealimits, areanames, areapiece, arearenumber, areas, areaset, areastory, areatest, gff, isles, islesart, launch, layoutfile, ownfiles, ssiart, terrain, regionmap as art
from .areaeditstory import StoryDialog
from .areaeditcliff import Cliffs
from .areaeditcompare import Compare
from .areaeditmenus import Bar
from .areaeditscatter import Scatter
from .areaeditsteps import Steps, keys
from .areaeditwalls import Walls
from .areaeditpiece import Pieces
from .areaeditplace import DrawDoor, DrawTrigger
from .areaeditview import View, HINT
from .editormenu import Menu, Page, NIGHT, WELL, INK, GOLD, AMBER, EDGE
from .areas import COLS, ROWS, SQ, OBJECT, anchor

CROSS = "#78e7ff"
SHORT = {"sl": "SL", "wotr": "WotR", "isles": "Isles"}
SSI_SOURCE = {**SHORT, "dso": "DSO", "obsidian": "Obsidian"}
MODES = ("Ground", "Blocking", "Objects")
ERRORS = areas.ERRORS
ASKED = 5  # times a save asks about a file that keeps changing


def change(rows, key, *values):
    """Replace one keyed edit. A layout only contains differences from stock."""
    rows[:] = [r for r in rows if r[:len(key)] != key]
    if values:
        rows.append(key + list(values))


class Editor:
    tried = {}  # {path: the last bytes this editor began to write there}

    def __init__(self, root):
        self.root = root
        root.title("Dark Sun  -  Area editor")
        root.minsize(940, 620)
        root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")
        try:
            root.state("zoomed")
        except tk.TclError:
            root.attributes("-zoomed", True)
        self.layout = self.stock = self.path = None
        self.saved = None
        self.steps = Steps()
        self.recovery = areaeditrecovery.Recovery(root, lambda text: self.status.set(text))
        self.mode = tk.StringVar(value=MODES[0])
        self.donor = tk.StringVar()
        self.show_shadows = True
        self.shadow_brush = "full"
        self.grid = tk.BooleanVar()
        self.blocks = tk.BooleanVar()
        self.brush = tk.StringVar(value="0")
        self.tool = tk.StringVar(value=terrain.SINGLE)
        self.status = tk.StringVar(value="Choose a game folder to begin.")
        self.prompt = None  # What to do on the map, shown above it while a tool waits for a click.
        self.status.trace_add("write", self.asked)
        self.selected = self.pending = self.door_drag = None
        self.test, self.testing = {"hour": areatest.DEFAULT_HOUR, "on": []}, False  # the last test's choices
        self.testing_game = None
        self.photos = []
        self.x11 = root.tk.call("tk", "windowingsystem") == "x11"
        self.zoom = 1
        self.space = self.panning = False
        self.neighbour = 0  # the number of the map shown in place of this one, at the other end of a door
        self.door_focus = 0  # the door found last, by its place among the layout's
        self.surface = ttk.Frame(root)
        self.surface.pack(expand=True)
        ttk.Label(self.surface, text="Dark Sun area editor", font=("TkDefaultFont", 18, "bold")).pack(pady=10)
        ttk.Label(self.surface, text="Choose your Shattered Lands or Wake of the Ravager folder.").pack(pady=8)
        ttk.Button(self.surface, text="Choose game folder...", command=self.folder).pack(pady=10)
        keys(root, lambda: self.under_dialog() or self.undo(), lambda: self.under_dialog() or self.redo())
        root.bind("<Escape>", lambda e: self.under_dialog() or self.layout and self.escape())
        root.report_callback_exception = self.failed
        root.protocol("WM_DELETE_WINDOW", self.quit)

    def failed(self, kind, error, trace):
        """A fault of the editor's own. Tk only prints it, in a console behind the window or in none: the button then
        seems to do nothing."""
        traceback.print_exception(kind, error, trace)
        messagebox.showerror("Area editor", f"That didn't work ({kind.__name__}: {error}).\n\n"
                             "Undo if the map looks wrong, and save under a new name before you go on.")

    def under_dialog(self):
        """A dialog is up. It keeps the clicks but not this window's keys or its close button, and an Undo or a
        close behind it would lose what is typed there."""
        if not Menu.holding(self.root):
            return False
        self.root.bell()
        return True

    def quit(self):
        if not self.under_dialog() and self.discard():
            self.root.destroy()

    def editable(self):
        """The open map is the one being made, not the one at the other end of its door."""
        return bool(self.layout) and not self.neighbour

    def workspace(self, menu):
        self.prompt = None
        self.surface.destroy()
        self.menu = menu
        self.surface = tk.Frame(self.root, bg=WELL)
        self.surface.pack(fill="both", expand=True)
        title = menu.panel(self.surface, banner=True, height=66)
        title.pack(fill="x")
        title.pack_propagate(False)
        title.logo = ImageTk.PhotoImage(menu.title)
        tk.Label(title, image=title.logo, bg=NIGHT, bd=0).pack(side="left", padx=(50, 24))
        game = "Wake of the Ravager" if menu.rav else "Shattered Lands"
        menu.label(title, game, AMBER).pack(side="left")
        self.heading = menu.label(title, "Area", GOLD)
        self.heading.pack(side="right", padx=(4, 52))
        self.bar = Bar(self.surface, self)
        self.bar.pack(fill="x")
        foot = tk.Frame(self.surface, bg=NIGHT, height=36)
        foot.pack(side="bottom", fill="x")
        foot.pack_propagate(False)
        menu.label(foot, "Space + drag to pan", AMBER).pack(side="right", padx=12)
        tk.Label(foot, textvariable=self.status, bg=NIGHT, fg=INK, anchor="w",
                 font=("Helvetica", -15)).pack(side="left", fill="x", expand=True, padx=12)
        panel = menu.panel(self.surface, width=370)
        panel.pack(side="left", fill="y")
        panel.pack_propagate(False)
        self.tabs = tk.Frame(panel, bg=NIGHT)
        self.tabs.pack(fill="x", pady=3)
        self.controls = tk.Frame(panel, bg=NIGHT)
        self.controls.pack(fill="x", padx=6)
        self.listing = self.scroller(panel, False)
        self.listing.bind("<Button-1>", self.choose)
        self.listing.bind("<Motion>", self.item_hover)
        self.listing.bind("<Leave>", lambda e: self.hint())
        view = menu.panel(self.surface)
        view.pack(fill="both", expand=True)
        self.viewbar = tk.Frame(view, bg=NIGHT)
        self.viewbar.pack(fill="x", pady=3)
        self.prompt = tk.Label(view, bg=WELL, fg=GOLD, font=("Helvetica", -17, "bold"), pady=5)
        self.map = self.scroller(view, True)
        self.map.bind("<Button-1>", self.press)
        self.map.bind("<B1-Motion>", self.drag)
        self.map.bind("<ButtonRelease-1>", self.release)
        self.map.bind("<Motion>", self.hover)
        self.map.bind("<Button-3>", self.pick)
        self.map.bind("<Button-2>", lambda e: self.map.scan_mark(e.x, e.y))
        self.map.bind("<B2-Motion>", lambda e: self.map.scan_dragto(e.x, e.y, gain=1))
        self.map.bind("<Enter>", lambda e: self.map.focus_set())
        self.map.bind("<Leave>", lambda e: self.hint())
        self.map.bind("<Delete>", lambda e: self.editable() and self.mode.get() == "Objects" and self.delete())
        self.map.bind("<KeyPress-space>", lambda e: self.space_key(True))
        self.map.bind("<KeyRelease-space>", lambda e: self.space_key(False))
        self.map.bind("<FocusOut>", lambda e: self.space_key(False))
        for key, dx, dy in (("Left", -1, 0), ("Right", 1, 0), ("Up", 0, -1), ("Down", 0, 1)):
            self.map.bind("<" + key + ">", lambda e, x=dx, y=dy: self.pan(x, y))
        self.map.bind("<Control-MouseWheel>", self.wheel)
        if self.x11:
            # Tk versions disagree about the button number delivered for a wheel event.
            self.map.bind("<Control-Button-4>", lambda e: self.wheel(e, 1))
            self.map.bind("<Control-Button-5>", lambda e: self.wheel(e, -1))
        self.map.bind("<Configure>", lambda e: self.viewport())

    def scroller(self, parent, horizontal):
        frame = tk.Frame(parent, bg=WELL)
        frame.pack(fill="both", expand=True, padx=3, pady=3)
        canvas = tk.Canvas(frame, bg=WELL, highlightthickness=0, width=1, height=1)
        y = ttk.Scrollbar(frame, command=canvas.yview)
        y.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=y.set, yscrollincrement=2)
        if horizontal:
            def scroll(bar, first, last):
                bar.set(first, last)
                self.viewport()
            x = ttk.Scrollbar(frame, orient="horizontal", command=canvas.xview)
            x.pack(side="bottom", fill="x")
            canvas.configure(xscrollcommand=lambda *a: scroll(x, *a), yscrollcommand=lambda *a: scroll(y, *a),
                             xscrollincrement=1, yscrollincrement=1)
        amount = 64 if horizontal else 24
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-amount if e.delta > 0 else amount, "units"))
        if self.x11:
            for button, step in ((4, -amount), (5, amount)):
                canvas.bind(f"<Button-{button}>", lambda e, a=step: canvas.yview_scroll(a, "units"))
        canvas.pack(fill="both", expand=True)
        return canvas

    def space_key(self, down):
        self.space = down
        self.map.configure(cursor="fleur" if down else "")

    def pan(self, dx, dy):
        self.map.xview_scroll(3 * SQ * self.zoom * dx, "units")
        self.map.yview_scroll(3 * SQ * self.zoom * dy, "units")

    def wheel(self, event, step=None):
        if step is None:
            step = 1 if event.delta > 0 else -1
        self.set_zoom(self.zoom + step, event.x, event.y)
        return "break"

    def set_zoom(self, value, x=None, y=None):
        if self.zoom == value or value not in (1, 2, 3) or self.pending or self.door_drag:
            return
        if x is None:
            x, y = self.map.winfo_width() // 2, self.map.winfo_height() // 2
        px, py = self.map.canvasx(x) / self.zoom, self.map.canvasy(y) / self.zoom
        self.zoom = value
        self.refresh_map()
        self.map.xview_moveto((int(px*value) - x) / (art.W*value))
        self.map.yview_moveto((int(py*value) - y) / (art.H*value))
        self.view_controls()

    def viewport(self):
        """Enlarge just the visible pixels, even at 3x on a large map."""
        if not hasattr(self, "bitmap"):
            return
        z = self.zoom
        x, y = int(self.map.canvasx(0)) // z, int(self.map.canvasy(0)) // z
        w, h = self.map.winfo_width() // z + 2, self.map.winfo_height() // z + 2
        box = (x, y, x+w, y+h)
        if box == self.visible:
            return
        self.visible = box
        image = self.bitmap.crop(box)
        if z > 1:
            image = image.resize((w*z, h*z), Image.Resampling.NEAREST)
        self.photo = ImageTk.PhotoImage(image)
        self.map.delete("picture")
        self.map.create_image(x*z, y*z, anchor="nw", image=self.photo, tags="picture")
        self.map.tag_lower("picture")

    def view_controls(self):
        state = (self.grid.get(), self.blocks.get(), self.zoom, self.neighbour, self.layout["area"],
                 [door["from"] for door in areas.doors(self.layout)], self.door_focus, self.view.on)
        if getattr(self.viewbar, "state", None) == state:
            return
        self.viewbar.state = state
        for child in self.viewbar.winfo_children():
            child.destroy()
        for label, var in (("Grid", self.grid), ("Show blocking", self.blocks)):
            self.menu.button(self.viewbar, label, lambda v=var: self.toggle(v),
                             active=var.get()).pack(side="left", padx=1)
        for z in (3, 2, 1):
            self.menu.button(self.viewbar, f"{z}x", lambda n=z: self.set_zoom(n),
                             active=self.zoom == z).pack(side="right", padx=1)
        if here := self.doors_here():
            other = self.layout["area"] if self.neighbour else self.door_in_view()[1]["from"]
            self.menu.button(self.viewbar, f"Back {other}" if self.neighbour else f"View {other}",
                             self.flip, active=bool(self.neighbour)).pack(side="left", padx=(6, 1))
            self.menu.button(self.viewbar, "Next door" if len(here) > 1 else "Locate", self.next_door).pack(side="left")
        self.view.controls(self.viewbar)

    def toggle(self, var):
        var.set(not var.get())
        self.draw()

    def discard(self):
        return self.layout == self.saved or messagebox.askyesno("Unsaved changes", "Discard your unsaved changes?")

    def folder(self, folder=None):
        if not self.discard():
            return
        folder = folder or filedialog.askdirectory(title="Choose a Dark Sun game folder")
        if not folder:
            return
        try:
            game = "sl" if any(p.name.upper() == "SEGOBJEX.GFF" for p in Path(folder).iterdir()) else "wotr"
            stock = areas.Stock(folder, game)
            numbers = sorted(n for n in areas.SLOTS[game] - areas.FREE[game] if stock.filename(n) in stock.files)
            if not numbers:
                raise ValueError("Choose the game folder containing the RGN files.")
            self.start(stock, dict(game=game, source=numbers[0], area=numbers[0], version=1))
            if not self.recover():
                self.free_areas()
        except ERRORS as e:
            messagebox.showerror("Cannot open game", str(e))

    def start(self, stock, layout, path=None, compiled=True):
        borrowed, tried = areaart.Imports(stock), copy.deepcopy(layout)  # (the story gives counters: Save's to keep)
        region, _ = stock.build(tried, borrowed=borrowed)
        chunks = dict(stock.scripts)
        # (a map a door leads to can have been deleted since: this one still opens, and Check area tells)
        areas.put_doors(tried, [door for door in areas.doors(tried) if door["from"] not in areas.FREE[stock.game]
                                or areas.added(stock.game, door["from"])])
        areas.doorway(chunks, tried)
        if compiled:  # (a map brought back may be half made)
            areastory.compile_story(borrowed, region, chunks)
        if self.stock is not stock:
            self.workspace(Menu(stock))
        self.stock, self.layout, self.path = stock, layout, path
        self.saved = copy.deepcopy(layout) if path or layout["area"] == layout["source"] else None
        self.steps.clear()
        self.recovery.forget()
        self.selected = None
        self.collection = None
        self.borrowing = False
        self.donor.set(str(layout["source"]))
        self.mode.set(MODES[0])
        self.zoom = 1
        self.panning = self.space = False
        self.neighbour = self.door_focus = 0
        self.door_drag = self.pending = None
        self.testing = False
        if hasattr(self, "view"):
            self.view.close()
        self.view = View(self)
        self.pieces = Pieces(self)
        self.cliffs, self.walls, self.scattering = Cliffs(self), Walls(self), Scatter(self)
        self.doors, self.trips = DrawDoor(self), DrawTrigger(self)
        self.compare = Compare(self)
        self.map.xview_moveto(0)
        self.map.yview_moveto(0)
        self.draw()
        self.tools()
        if path and areas.doors(self.layout):
            self.root.update_idletasks()
            self.locate()

    def numbers(self, stock=None):
        stock = stock or self.stock
        return sorted(n for n in areas.SLOTS[stock.game] - areas.FREE[stock.game]
                      if stock.filename(n) in stock.files)

    def neighbours(self):
        """The maps a door can lead to: the game's own, and the added ones that are saved."""
        added = {data["area"] for _, data in areas.saved_layouts(self.stock.game, self.path, sure=False, read=areas.read_numbers)}
        return sorted({*self.numbers(), *added & areas.FREE[self.stock.game]} - {self.layout["area"]})

    def map_labels(self, stock):
        return [areaeditmaps.label(stock.game, n) for n in self.numbers(stock)]

    def other_game(self):
        from . import launch
        try:
            return self.stock.other
        except (OSError, ValueError):
            pass
        game = self.stock.other_game
        folder = filedialog.askdirectory(title=f"Choose the {areaart.TITLES[game]} folder")
        if not folder:
            return None
        other = areas.Stock(folder, game)
        if not self.numbers(other):
            raise ValueError(f"Choose a {areaart.TITLES[game]} folder with the area files.")
        other.objects
        other.names
        launch.update_settings({"game_dir" if game == "sl" else "wotr_dir": folder})  # (the Loader may save too: #1649)
        self.stock.other = other
        return other

    def art_source(self, game):
        try:
            catalogue = islesart.catalogue(self.stock) if game == "isles" else None
            if game == "ssi":
                catalogue = ssiart.Catalogue(self.stock, self.pal, self.layout["area"])
            foreign = game == self.stock.other_game
            if foreign and not self.other_game():
                return
            self.collection = catalogue
            self.borrowing = foreign
            self.donor.set(str(self.numbers(self.stock.other)[0] if foreign else self.layout["source"]))
            self.tools()
        except ERRORS as e:
            messagebox.showerror("Cannot open art", str(e))

    def import_dragon(self):
        from . import zdragon
        path = filedialog.askopenfilename(title="Choose Crimson Sands OBJEX.GFF or the client zip",
                                          filetypes=[("Crimson Sands", "*.gff *.GFF *.zip *.ZIP"), ("All files", "*")])
        if not path:
            return
        try:
            zdragon.install(path)
        except ERRORS as e:
            return messagebox.showerror("Cannot import Dragon", str(e))
        self.art_source("ssi")
        if zdragon.NAME in self.source.ids:
            self.brush.set(str(self.source.ids[zdragon.NAME]))
            self.find()

    def art_area(self):
        if self.donor.get() in islesart.DONORS:
            return islesart.DONORS[self.donor.get()]
        n = int(self.donor.get())
        return -n if self.borrowing and self.mode.get() == "Ground" else n

    def sample(self, source):
        self.borrowing = source < 0
        if source >= 256:
            self.art_source("isles")
            self.donor.set(islesart.SETS[source-256])
        else:
            self.collection = None
            self.donor.set(str(abs(source)))
        self.tools()

    def area_label(self, area):
        if area >= 256:
            return islesart.SETS[area-256]
        return f"{SHORT[self.stock.other_game]} {abs(area)}" if area < 0 else str(area)

    def open_area(self, new=False):
        if not self.stock or not self.discard():
            return
        numbers = self.numbers()
        src = areaeditmaps.pick(self.menu, self.root, self.stock, "New map" if new else "Open a game map",
                                "Which map should yours start from?" if new else "Which map do you want to see?",
                                numbers, self.layout["source"], ERRORS,
                                ("Start blank", "Start blank keeps its colors and plain ground, with nothing on it.") if new else None)
        if src is None:
            return
        if new:
            return self.free_areas(*src)
        self.start(self.stock, dict(game=self.stock.game, source=src, area=src, version=1))

    def free_areas(self, source=None, blank=False):
        choosing = source is not None
        rows = areas.slots(self.stock)
        free = [s.number for s in rows if s.free]
        title = f"{'Blank' if blank else 'New'} from area {source}" if choosing else "Map numbers"
        window, panel = self.menu.dialog(self.root, title)
        self.menu.label(panel, "Wake of the Ravager" if self.menu.rav else "Shattered Lands", GOLD).grid(
            row=0, column=0, columnspan=3, pady=(0, 8))
        value = tk.StringVar(value=str(free[-1]) if free else "")  # (from the top: the mod's own later maps start at 46)

        def choose(n):
            value.set(str(n))
            field.focus_set()

        def open_layout(path):
            window.destroy()
            self.load(path)

        def create():
            if value.get().strip() not in map(str, free):
                return messagebox.showerror("Area number", "Choose a free number.", parent=window)
            n = int(value.get())
            window.destroy()
            self.start(self.stock, areablank.layout(self.stock, source, n) if blank else
                       dict(game=self.stock.game, source=source, area=n, version=1))

        row_height = 44
        canvas = tk.Canvas(panel, bg=NIGHT, highlightthickness=0, width=1, height=1)
        canvas.grid(row=1, column=0)
        listing = tk.Frame(canvas, bg=NIGHT)
        canvas.create_window(0, 0, anchor="nw", window=listing)
        runs = []  # (free numbers in a row share a line: "46 to 98")
        for slot in rows:
            if slot.free and runs and runs[-1][-1].free and runs[-1][-1].number + 1 == slot.number:
                runs[-1].append(slot)
            else:
                runs.append([slot])
        for i, (slot, *more) in enumerate(runs, 1):
            last = more[-1].number if more else slot.number
            listing.rowconfigure(i, minsize=row_height)
            colour = "#a19ab0" if choosing and not slot.free else INK
            words = f"{slot.number} to {last}" if more else str(slot.number)
            label = self.menu.label(listing, words, GOLD if slot.free else colour)
            label.grid(row=i, column=0, padx=14, pady=4)
            state = self.menu.shortened(listing, slot.state, colour, min(850, window.winfo_screenwidth()-235))
            state.grid(row=i, column=1, sticky="w", padx=8)
            if slot.free and choosing:
                for widget in (label, state):
                    widget.configure(cursor="hand2")
                    widget.bind("<Button-1>", lambda e, n=last: choose(n))
            if slot.path and not choosing:
                self.menu.button(listing, "Open", lambda p=slot.path: open_layout(p)).grid(row=i, column=2)
        bottom = tk.Frame(panel, bg=NIGHT)
        bottom.grid(row=2, column=0, columnspan=3, pady=(10, 0))
        if choosing and free:
            self.menu.label(bottom, "Area").pack(side="left")
            field = self.menu.entry(bottom, 4, value)
            field.pack(side="left", padx=8)
            self.menu.button(bottom, "Create", create).pack(side="left", padx=6)
            window.bind("<Return>", lambda e: create())
        elif not free:
            self.menu.label(bottom, "No free areas", AMBER).pack(side="left", padx=10)
        self.menu.button(bottom, "Close", window.destroy).pack(side="left")
        # Measure the title and action bar separately from the scrollable rows.
        window.update_idletasks()
        w, h = listing.winfo_reqwidth(), listing.winfo_reqheight()
        room = self.menu.available_height(window) - window.winfo_reqheight()
        height = min(h, max(1, room//row_height)*row_height)
        canvas.configure(width=w, height=height, scrollregion=(0, 0, w, h), yscrollincrement=row_height)
        if h > height:
            bar = ttk.Scrollbar(panel, command=canvas.yview)
            bar.grid(row=1, column=1, sticky="ns")
            canvas.configure(yscrollcommand=bar.set)
            # Toplevel bindings also receive wheel events over labels and Open.
            window.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1 if e.delta > 0 else 1, "units"))
            if self.x11:
                window.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
                window.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
        self.menu.show(window)

    def new(self):
        self.open_area(True)

    def load(self, path=None):
        if not self.stock or not self.discard():
            return
        if not path:  # (where Save puts them)
            folder = areas.LAYOUTS / self.stock.game
            path = filedialog.askopenfilename(initialdir=str(folder if folder.is_dir() else areas.LAYOUTS),
                                              filetypes=[("Area layout", "*.json")])
        if path:
            try:
                layout = json.loads(Path(path).read_text(encoding="utf-8"))
                if areaart.needs_other(layout) and not self.other_game():
                    return
                self.start(self.stock, layout, Path(path))
                self.renumber()
            except ERRORS as e:
                messagebox.showerror("Cannot open layout", str(e))

    def renumber(self, path=None):
        """Offer free numbers to a map just opened, or to be saved at PATH, where another map has its own by now: neither
        Save nor the Loader takes it so. Whether it has numbers of its own then."""
        path = path or self.path
        owner, names = arearenumber.clashes(self.stock, self.layout, path)
        used = [f"area number {self.layout['area']}, which {owner} has"] * bool(owner) + [
            f"{len(names)} quest flags or counters" if len(names) > 1 else "a quest flag or counter"] * bool(names)
        if not used:
            return True
        if not messagebox.askyesno(
                "Numbers in use", f"Other maps have taken numbers that {path.name if path else 'this map'} uses: {', and '.join(used)}. "
                "The Loader leaves the map out until it has numbers of its own.\n\nGive it free ones?" + (
                    f" Any map of yours that leads to area {self.layout['area']} must then lead to the new number. A game "
                    f"saved on this map would go on in {owner}: load it as before, leave the map and save, then change the number."
                    if owner else "") + (" Saved games forget those flags and counters: what was done with them is undone."
                                         if names else "")):
            return False
        layout = arearenumber.renumbered(self.stock, self.layout, path)
        self.before()
        self.layout = layout
        if not self.commit():
            return False
        self.status.set(f"The map is area {layout['area']}, with numbers of its own. Save it to keep them.")
        return True

    def check_area(self, dialog=None):
        if not self.layout:
            self.status.set("Open an area first.")
            return
        try:
            if dialog:
                dialog.kept()
            layout = dialog.data if dialog else self.layout
            others = {path.name: data for path, data in areas.saved_layouts(self.stock.game, self.path, sure=False)}
            file = self.path.name if self.path else None
            issues = areacheck.check(self.stock, areas.entered(layout, others.values()), self.region,
                                     areaset.abroad({**others, file: layout}, file))
        except ERRORS as error:
            messagebox.showerror("Check area", str(error))
            return
        try:
            usage = arealimits.preview(self.stock, layout)
            memory = areastory.memory(self.stock, layout, areastory.reservations(self.stock.game, self.path))
            usage.append(arealimits.Usage("Saved numbers in use, all maps", memory.total - memory.free, memory.total,
                                          tip="They hold the quest flags and counters of every map. One holds 16 flags."))
        except ERRORS as error:
            # Keep navigable findings even while the story is incomplete.
            usage = []
            issues.append(areacheck.Finding(f"Cannot measure area  {error}"))
        def visit(issue):
            self.visit(issue, layout, dialog)
        window, foot, page = self.findings("Check area", issues, visit, usage)
        if not dialog:
            self.menu.button(foot, "Check all maps", lambda: (window.destroy(), self.check_all())).pack(side="left", padx=10)
        self.menu.button(foot, "Close", window.destroy).pack(side="left", padx=10)
        page.fit()
        self.menu.show(window)
        return window

    def check_all(self):
        """Every map of this game together, shipped and staged, with this one as it stands."""
        self.root.update()  # (the map drawn where Check area or a menu closed: that stayed blank for the whole check)
        paths = areaset.files(self.stock.game)
        try:
            layouts, damaged = areaset.read(paths)
            here = self.path.name if self.path and self.path.name in paths else None
            if here:
                layouts[here] = self.layout
                damaged.pop(here, None)
            elif self.layout["area"] in areas.FREE[self.stock.game]:
                layouts["(this map)"] = self.layout

            def progress(name):
                self.status.set(f"Checking {name}")
                self.root.update_idletasks()
            rows = areaset.unread(damaged) + areaset.check(self.stock, layouts, progress)
        except ERRORS as error:
            messagebox.showerror("Check all maps", str(error))
            return
        used, total = areaset.words(self.stock, layouts)
        self.status.set(f"{len(layouts)} maps checked" + (f", {len(damaged)} not read" if damaged else ""))

        def visit(row):
            if row.file in paths and row.file != here:
                self.load(paths[row.file])
                if self.path != paths[row.file]:
                    return
            if row.file:
                self.visit(row.finding, self.layout)
        window, foot, page = self.findings("Check all maps", rows, visit)
        self.menu.label(foot, f"{len(layouts)} maps together    {total - used} of {total} saved numbers free",
                        GOLD).pack()
        self.menu.button(foot, "Close", window.destroy).pack(pady=6)
        page.fit()
        self.menu.show(window)
        return window

    def test_here(self):
        """Play the map as it stands, from the square clicked next."""
        if not self.layout or self.neighbour:
            self.status.set("Open the area you want to test first.")
            return
        self.let_go()
        self.testing = True
        self.ask("Test from here. Click the square where the party should start. Escape to go back.")

    def test_page(self, col, row):
        if not areacheck.walkable(self.region["GMAP", self.layout["area"]], col, row):
            self.status.set(f"{col}, {row} is blocked. Choose Test from here again and click open ground.")
            return
        try:
            names = areatest.choices(self.layout, self.stock.game)
        except ERRORS as error:
            messagebox.showerror("Test from here", str(error))
            return
        window, panel = self.menu.dialog(self.root, "Test from here")
        top = tk.Frame(panel, bg=NIGHT)
        top.pack(pady=4)
        self.menu.label(top, f"Start at {col}, {row}    Hour (0 to 23)").pack(side="left", padx=8)
        hour = self.menu.entry(top, 4)
        hour.insert(0, str(self.test["hour"]))
        hour.pack(side="left")
        ticked = {name: tk.BooleanVar(window, name in self.test["on"]) for name in names}
        if names:
            self.menu.label(panel, "Tick what has already happened", GOLD).pack(pady=(8, 2))
            grid = tk.Frame(panel, bg=NIGHT)
            grid.pack(padx=8)
            columns = 1 + (len(names)-1) // 14
            for i, (name, on) in enumerate(ticked.items()):
                tk.Checkbutton(grid, text=name, variable=on, bg=NIGHT, fg=INK, selectcolor=WELL, anchor="w",
                               activebackground=NIGHT, activeforeground=GOLD, highlightthickness=0,
                               font=("Helvetica", -15)).grid(row=i//columns, column=i%columns, sticky="w", padx=6)
        for line in ("Load any save and take one step. The step brings you here.",
                     "Every other flag of this map starts off.",
                     "Your own saves come back when the game closes.",
                     "Saves you make in the test move to a folder beside the Loader:",
                     "area-test-saves/made-in-test"):
            self.menu.label(panel, line, GOLD).pack(pady=2)

        def start():
            on = [name for name, value in ticked.items() if value.get()]
            try:
                self.test = {"hour": areas.number(int(hour.get()), 0, 23), "on": on}
                self.start_test((col, row))
            except ERRORS as error:
                messagebox.showerror("Test from here", str(error), parent=window)
                return
            window.destroy()
        row_of = tk.Frame(panel, bg=NIGHT)
        row_of.pack(pady=8)
        self.menu.button(row_of, "Cancel", window.destroy).pack(side="left", padx=10)
        self.menu.button(row_of, "Start the game", start, active=True).pack(side="left", padx=10)
        self.menu.show(window)
        return window

    def start_test(self, square):
        """Write the plan and start the game on it (areatest.py), in a Loader of its own."""
        if self.testing_game and self.testing_game.poll() is None:
            raise ValueError("Close the game of the last test first")
        paths = areaset.files(self.stock.game)
        layouts, damaged = areaset.read(paths)
        file = self.path.name if self.path and self.path.name in paths else "this-map.json"
        damaged.pop(file, None)
        for name, why in damaged.items():
            raise ValueError(f"{name} can't be read ({why}). Mend it, or move it out of {paths[name].parent}")
        self.compiled(self.path, *self.built())
        layouts[file] = self.layout
        plan = areatest.write(Path(tempfile.gettempdir(), "dsun-area-test"), self.stock.game, layouts, file, square, **self.test)
        folder = ["--ravager" if self.stock.game == "wotr" else "--game-dir", str(self.stock.folder)]
        self.testing_game = subprocess.Popen([sys.executable, "-m", "dsloader", "play", *folder, "--area-test", str(plan)],
                                             cwd=launch.HERE)
        self.status.set("The game is starting. Load any save and take one step.")

    def findings(self, title, issues, visit, usage=()):
        """The window of a check, not shown yet: it, the frame for its buttons and the page to fit once they are in."""
        window, panel = self.menu.dialog(self.root, title)
        foot = tk.Frame(panel, bg=NIGHT)
        foot.pack(side="bottom")
        page = Page(window, panel)
        panel = page.body
        for row in usage:
            label = self.menu.label(panel, str(row), AMBER if row.level else INK)
            label.pack(anchor="w", padx=12)
            if row.tip:
                self.menu.tip(label, row.tip)
        if usage:
            self.menu.label(panel, "Point at a line to see what it counts. The picture counts include a sample party "
                                   "and the pictures for fights.", GOLD).pack(pady=4)
        self.menu.label(panel, f"{len(issues)} findings    Click a row to visit it" if issues
                        else "No other findings", GOLD).pack(pady=6)
        body = tk.Frame(panel, bg=NIGHT)
        body.pack()
        listing = StoryDialog.listing(body, [issue.text for issue in issues], 88, 10)
        if issues:  # (the list cuts a long one short)
            whole = tk.Label(panel, bg=NIGHT, fg=INK, font=("Helvetica", -15), wraplength=700, height=3, justify="left")
            whole.pack(fill="x", padx=12)
            listing.bind("<Motion>", lambda e: whole.configure(text=issues[listing.nearest(e.y)].text))

        def clicked(event):
            if issues:
                issue = issues[listing.nearest(event.y)]
                window.destroy()
                visit(issue)
        self.map.delete("finding")
        listing.bind("<ButtonRelease-1>", clicked)
        return window, foot, page

    def visit(self, issue, layout, dialog=None):
        if not issue.square:
            if not dialog and areas.doors(layout):
                self.draw_with(self.doors)
            return
        if self.neighbour != issue.neighbour:
            self.flip(issue.neighbour)
        if issue.actor is not None:
            self.switch("Objects")
            at = layout["actors"][issue.actor]["at"]
            self.select(next((i for i, row in enumerate(self.placed)
                              if anchor(row, self.borrowed.refs) == at), None))
        x, y = issue.square
        self.map.xview_moveto(((x+.5)*SQ - self.map.winfo_width()/self.zoom/2) / art.W)
        self.map.yview_moveto(((y+.5)*SQ - self.map.winfo_height()/self.zoom/2) / art.H)
        size = SQ*self.zoom
        self.map.create_rectangle(x*size, y*size, (x+1)*size, (y+1)*size,
                                  outline=GOLD, width=3, tags="finding")
        self.status.set(issue.text)
        if issue.actor is not None or issue.trigger is not None:
            page = dialog or StoryDialog(self, ERRORS)
            if dialog and issue.actor is not None:
                page.switch(page.placement)
            if issue.trigger is not None:
                page.switch(lambda: page.triggers(issue.trigger))
            elif issue.line:
                if layout["actors"][issue.actor].get("mood") == "merchant":
                    page.switch(lambda: areaeditpages.counter_talk(page, layout["actors"][issue.actor]["at"]))
                page.jump(issue.line)

    def scripts(self, page="Placement", drawn=None):
        if self.editable():
            StoryDialog(self, ERRORS, page, drawn)
        else:
            self.status.set("Open the area you want to script first.")

    def built(self):
        borrowed = areaart.Imports(self.stock)
        region, art_chunks = self.stock.build(self.layout, borrowed=borrowed)
        chunks = dict(self.stock.scripts)
        areas.apply_art(chunks, self.layout, art_chunks)
        areas.doorway(chunks, self.layout)
        return borrowed, region, chunks

    def compiled(self, path, borrowed, region, chunks):
        """The map's story built as the Loader will build it, so a fault shows here."""
        taken = areastory.reservations(self.stock.game, path) if areas.in_play(self.stock.game, path) else {}
        areastory.validate_flags(self.stock, self.layout.get("flags", {}), taken, self.layout.get("counters", {}))
        edits = areastory.compile_story(borrowed, region, chunks, taken)
        arealimits.require_room(arealimits.measure(borrowed, region, chunks, edits))
        if "counters" in borrowed.layout:
            self.layout["counters"] = borrowed.layout["counters"]

    def save(self, choose=False):
        if not self.layout:
            return
        try:
            made = self.built()
            path = self.path
            if not path or choose:
                folder = areas.LAYOUTS / self.stock.game
                folder.mkdir(parents=True, exist_ok=True)
                name = filedialog.asksaveasfilename(initialdir=str(folder), defaultextension=".json",
                                                    initialfile=f"area-{self.layout['area']}.json",
                                                    filetypes=[("Area layout", "*.json")])
                if not name:
                    return
                path = Path(name)
            there = None if path == self.path else ownfiles.read(path)  # (the window that asked for the name asked about it)
            if path.suffix.lower() != ".json":
                raise ValueError("Save a .json layout")
            numbers = json.dumps(self.layout)
            if areas.in_play(self.stock.game, path):  # (a copy in a folder of one's own takes no number from any map)
                if not self.renumber(path):
                    self.status.set("Not saved. The map needs numbers of its own, or a folder of your own (Save as).")
                    return
                areas.check_slot(self.stock, self.layout, path)
            self.compiled(path, *(made if json.dumps(self.layout) == numbers else self.built()))
            if not self.write(path, there):
                self.status.set("Not saved. Save as, in a folder of your own, keeps both.")
                return
            self.saved, self.path = copy.deepcopy(self.layout), path
            self.recovery.forget()
            self.status.set(f"Saved {path}")
        except ERRORS as e:
            messagebox.showerror("Cannot save layout", str(e))

    def write(self, path, there):
        """The map written to PATH. THERE: what the player has said may go (its bytes, None: no file). Anything else is
        asked about first, but for this map as it was opened or saved: also what another program puts there while this one
        asks or writes. False: not to be written."""
        text = layoutfile.text(self.layout).encode()
        for _ in range(ASKED):
            now = ownfiles.read(path)
            if now != there and now != self.tried.get(path) and not (path == self.path and self.is_saved(now)):
                if not messagebox.askyesno(
                        "Changed file", f"{path.name} was changed outside the editor since you opened it. "
                        "Save over those changes?"):
                    return False
                there = now
            if now is not None and not path.stat().st_mode & 0o222:
                raise ValueError(f"{path.name} is read-only. Use Save as, or allow writing to it.")
            self.tried = {path: text}  # (in its place, and the disk can still say that it failed: this map's all the same)
            try:
                if now is None and not path.is_symlink():
                    gff.write_new(str(path), text)
                else:
                    gff.write_save(str(path), text, now)
                return True
            except (gff.Changed, FileExistsError):
                pass
        raise ValueError(f"Another program keeps changing {path.name}")

    def is_saved(self, there):
        """THERE, a file's bytes, is the layout as opened or saved here last, or nothing."""
        if self.saved is None or there is None:
            return True
        try:
            return json.loads(there) == json.loads(json.dumps(self.saved))
        except ValueError:
            return False

    def draw(self):
        if not self.layout:
            return
        self.borrowed, self.region, self.files = areapiece.drawn(self.stock, self.layout)
        n = self.layout["area"]
        self.pal = self.files.get("PAL ", n)
        self.placed = list(OBJECT.iter_unpack(self.region["ETAB", n]))
        # Keep stock numbers in selection, move, script and save operations.
        if self.borrowed.fountains:
            sign = -1 if self.stock.game == "sl" else 1  # Shattered Lands places scenery by negative numbers.
            originals = {sign*v: sign*k for k, v in self.borrowed.fountains.items()}
            self.placed = [(*row[:4], originals.get(row[4], row[4])) for row in self.placed]
        shown = self.files
        abroad = self.doors.abroad()
        if not abroad and self.neighbour not in [door["from"] for door in areas.doors(self.layout)]:
            self.neighbour = 0
        if self.neighbour:
            n = self.neighbour
            shown = areapiece.shown(self.stock, n)
        elif not self.show_shadows and hasattr(self.borrowed, "lit_ground"):
            lit = dict(self.region)
            lit.update(self.borrowed.lit_tiles)
            lit[self.stock.ground, n] = self.borrowed.lit_ground
            shown = art.Files(chunks=[lit, *self.files.chunks[1:]])
        self.showing = shown
        self.shown = shown.region()
        self.ground = self.shown[self.stock.ground, n]
        if not self.neighbour:
            self.ground = getattr(self.borrowed, "lit_ground", self.ground)
        self.number = n
        self.bitmap = art.render(shown, self.blocks.get(), self.grid.get(), tint_alpha=42,
                                 wake_shadows=self.show_shadows)
        if self.mode.get() == "Shadows":
            self.tools()
        self.refresh_map()
        name = self.shown.get(("RNME", n), b"").rstrip(b"\0").decode("cp437")
        if not self.neighbour:
            name = self.layout.get("name") or name
        if not name and (self.neighbour or n == self.layout["source"]):
            name = areaeditmaps.name(self.stock.game, n)
        label = "Neighbour" if self.neighbour else "Area"
        self.menu.caption(self.heading, f"{label} {n}   {name}".rstrip(), GOLD)
        self.root.title(f"Dark Sun  -  {self.stock.filename(n)}   |   From area {self.layout['source']}")
        self.view_controls()
        self.tile_refs = {(x, y): (a, t) for x, y, a, t in self.stock.tiles(self.layout)}

    def refresh_map(self):
        self.map.delete("all")
        self.visible = None
        self.map.configure(scrollregion=(0, 0, art.W*self.zoom, art.H*self.zoom))
        self.viewport()
        self.mark_door()
        if self.doors.active:
            self.doors.sketch()
        self.view.draw()
        if self.selected is not None and not self.neighbour:
            self.select(self.selected)

    def door_keys(self):
        return ("outside", "leave") if self.neighbour else ("inside", "enter")

    def doors_here(self):
        """[(its place among the layout's, the door)] of those with an end on the map that shows."""
        return [(i, door) for i, door in enumerate(areas.doors(self.layout)) if self.neighbour in (0, door["from"])]

    def door_in_view(self):
        here = self.doors_here()
        return next(((i, door) for i, door in here if i == self.door_focus), here[0])

    def next_door(self):
        here = self.doors_here()
        self.door_focus = next((i for i, _ in here if i > self.door_focus), here[0][0])
        self.view_controls()
        self.locate()

    def flip(self, to=None):
        """Show the other end of the door found last, or the map TO (0: this one)."""
        if to is None:
            to = 0 if self.neighbour else self.door_in_view()[1]["from"]
        try:
            if to:
                areapiece.shown(self.stock, to)
        except ERRORS as error:
            return messagebox.showerror(f"Map {to}", str(error))
        self.let_go()
        self.neighbour = to
        self.selected = None
        self.draw()
        self.locate()
        self.hint()

    def locate(self):
        rect, point = self.door_keys()
        self.door_focus, door = self.door_in_view()
        x, y, w, h = door[rect]
        u, v = door[point]
        cx = (min(x, u) + max(x+w, u+1)) / 2
        cy = (min(y, v) + max(y+h, v+1)) / 2
        self.map.xview_moveto((cx*SQ - self.map.winfo_width()/self.zoom/2) / art.W)
        self.map.yview_moveto((cy*SQ - self.map.winfo_height()/self.zoom/2) / art.H)
        self.map.focus_set()

    def mark_door(self):
        self.map.delete("door")
        self.door_labels = {}
        markers = []
        several = len(areas.doors(self.layout)) > 1
        for i, door in self.doors_here() if not self.doors.active else ():
            for key, text, colour in zip(self.door_keys(), ("Door", "Arrival"), ("#5affda", "#fff36a")):
                markers.append(((key, i), f"{text} {i+1}" if several else text, colour, door[key]))
        if not self.neighbour:
            for i, trigger in enumerate(self.layout.get("triggers", []), 1):
                markers.append((i, f"Trigger {i}", "#ffaf68", trigger["rect"]))
            for i, lane in enumerate(self.layout.get("dusk", {}).get("lanes", []), 1):
                markers.append((("lane", i), f"Night lane {i}", "#a9b8ff", lane))
        self.marks = {key: coords for key, _, _, coords in markers}
        size = SQ*self.zoom
        for key, text, colour, coords in markers:
            x, y, *dims = coords
            w, h = dims or (1, 1)
            left, top, right, bottom = x*size, y*size, (x+w)*size-1, (y+h)*size-1
            for line, width in (("#100e23", 4), (colour, 2)):
                self.map.create_rectangle(left, top, right, bottom, outline=line, width=width, tags="door")
            if not dims:
                self.map.create_oval(left+4, top+4, right-4, bottom-4, fill=colour, tags="door")
            cy = top-14 if (dims and y >= 2) or y >= ROWS-2 else bottom+14
            cx = max(40, min(art.W*self.zoom-40, (left+right)//2))
            label = self.map.create_text(cx, cy, text=text, font=("Helvetica", -14, "bold"), fill=colour, tags="door")
            a, b, c, d = self.map.bbox(label)
            box = self.map.create_rectangle(a-5, b-2, c+5, d+2, fill=WELL, outline=colour, tags="door")
            self.map.tag_lower(box, label)
            self.door_labels[key] = (a-5, b-2, c+5, d+2)

    def door_at(self, x, y):
        col, row = x//SQ, y//SQ
        for key, coords in self.marks.items():
            left, top, *dims = coords
            w, h = dims or (1, 1)
            if left <= col < left+w and top <= row < top+h:
                return key
        for key, (a, b, c, d) in self.door_labels.items():
            if a <= x*self.zoom <= c and b <= y*self.zoom <= d:
                return key

    def drag_door(self, col, row):
        key, dx, dy = self.door_drag
        mark = self.marks[key]
        w, h = mark[2:] or (1, 1)
        mark[:2] = [max(0, min(COLS-w, col-dx)), max(0, min(ROWS-h, row-dy))]
        self.mark_door()
        label = {"inside": "door", "outside": "door", "lane": "night lane"}.get(key[0], "arrival") if isinstance(key, tuple) else "trigger"
        self.status.set(f"Moving {label} to square {mark[0]}, {mark[1]}")

    def drop_door(self):
        self.door_drag = None
        if not self.nothing_done():
            try:
                areas.doorway(dict(self.stock.scripts), self.layout)
                areas.apart(self.layout)
            except ERRORS as e:
                self.take_back()
                return messagebox.showerror("Check the doorway", str(e))
            self.keep()
        self.hint()

    def before(self):
        """The layout is about to change: a step for Undo."""
        self.steps.mark(self.layout)

    def nothing_done(self):
        """Drop the step just marked if it changed nothing."""
        same = self.steps.same(self.layout)
        if same:
            self.steps.drop()
        return same

    def take_back(self):
        """Leave out the change just marked, as one that can't stand. It isn't there to redo."""
        self.put_back(self.steps.drop())

    def undo(self):
        if self.under_way():
            return
        self.travel(self.steps.back, "undo")

    def redo(self):
        if not self.under_way():
            self.travel(self.steps.on, "redo")

    def travel(self, way, word):
        found = way(self.layout) if self.layout else None
        if not found:
            self.root.bell()
            return self.status.set(f"Nothing to {word}.")
        self.put_back(found[0])
        self.keep()
        self.status.set(f"{len(self.steps.past)} to undo   |   {len(self.steps.future)} to redo")

    def under_way(self):
        """Let go of a stroke or a drag that the button still holds."""
        if self.drawing and self.drawing.points:
            self.drawing.points = []
            self.map.delete("cliff")
        elif self.door_drag or self.pending and self.mode.get() != "Objects":
            self.take_back()  # (these mark their step at the press)
        elif self.doors.active and self.doors.found:
            self.doors.back(ERRORS)
        elif self.pending:
            self.pending = None
            self.map.delete("preview")
        else:
            return False
        return True

    def put_back(self, layout):
        self.door_drag = self.pending = None
        self.selected = None
        self.layout = layout
        brush = self.tool.get()
        self.draw()
        if self.mode.get() == "Shadows":
            return
        self.catalogue()
        self.tool.set(brush)
        self.brush_hint()

    def commit(self):
        try:
            self.draw()
        except ERRORS as e:
            self.take_back()
            messagebox.showerror("Cannot make this change", str(e))
            return False
        if not self.nothing_done():
            self.keep()
        return True

    def keep(self):
        """A copy for after a crash (areaeditrecovery)."""
        self.recovery.later(lambda: (self.path, self.layout, self.saved))

    def recover(self):
        """Offer what an editor that was cut off had not saved. True if it is on the screen."""
        for file, held in areaeditrecovery.left(self.stock.game, lambda text: messagebox.showwarning("Unsaved map", text)):
            layout, path = held["layout"], held["path"] and Path(held["path"])
            name = f"{path.name if path else 'a new map'}, area {layout['area']}"
            try:
                if not messagebox.askyesno("Unsaved map", f"The area editor closed with unsaved changes to {name}. "
                                           "Bring them back?\n\nNo deletes them."):
                    areaeditrecovery.discard(file)
                    continue
                if areaart.needs_other(layout) and not self.other_game():
                    continue
                self.start(self.stock, layout, path, compiled=False)
            except ERRORS as e:  # (one that can't be drawn mustn't stand in the way of the others)
                messagebox.showwarning("Unsaved map", f"The unsaved changes to {name} can't be brought back now ({e}). "
                                       f"They are still in {file.name}.")
                continue
            self.saved = held["saved"]
            self.recovery.adopt(file)
            self.keep()
            self.status.set("Your unsaved map is back. Save it to keep it.")
            try:
                self.renumber()
            except ERRORS as e:  # (none free: Save says it again)
                messagebox.showwarning("Unsaved map", str(e))
            return True
        return False

    def rename(self):
        """The map's name: Wake of the Ravager's own, shown in its game menu, and what the Journal calls a map in either game."""
        most, old = (15 if self.menu.rav else 30), self.layout.get("name", "")
        if self.menu.rav and not old:
            old = self.files.get("RNME", self.layout["area"]).rstrip(b"\0").decode("cp437")
        name = self.menu.ask(self.root, "Map name", f"Name (up to {most} characters)", old)
        if name is None:
            return
        name = name.strip()
        try:
            if len(name.encode("cp437")) > most or self.menu.rav and not name:
                raise ValueError
        except ValueError:  # (a letter the game doesn't have is one, too)
            return messagebox.showerror("Map name", f"Use {'1 to' if self.menu.rav else 'up to'} {most} plain letters, numbers and spaces.")
        self.before()
        self.layout.pop("name", None)
        if name:
            self.layout["name"] = name
        self.commit()

    def colour(self):
        def edit(event):
            i = (event.y // 24) * 16 + event.x // 24
            rgb, _ = colorchooser.askcolor(colors[i], parent=window)
            if rgb:
                self.before()
                change(self.layout.setdefault("palette", []), [i], *(min(63, round(v / 4)) for v in rgb))
                self.commit()
                self.catalogue()
                window.destroy()
        window, panel = self.menu.dialog(self.root, "Choose a colour to edit")
        box = tk.Canvas(panel, width=384, height=384, highlightthickness=0)
        box.pack()
        colors = ["#%02x%02x%02x" % c for c in struct.iter_unpack("BBB", art.colours(self.pal))]
        for i, colour in enumerate(colors):
            x, y = i % 16 * 24, i // 16 * 24
            box.create_rectangle(x, y, x+24, y+24, fill=colour)
        box.bind("<Button-1>", edit)
        self.menu.show(window)

    def remove_door(self, index=0):
        self.before()
        areas.put_doors(self.layout, [door for i, door in enumerate(areas.doors(self.layout)) if i != index])
        self.commit()
        self.hint()

    def put_door(self, layout, index):
        """LAYOUT, this map with its door at INDEX drawn or changed, in place of it. Whether it could be built."""
        self.before()
        self.layout = layout
        if done := self.commit():
            self.door_focus = index
            self.view_controls()
            self.locate()
        return done

    @staticmethod
    def door_numbers(label, text):
        """The numbers typed in the Doorway window's box called LABEL."""
        name, _, wanted = label.partition(" (")
        needs = {"": (1, "one number"), "x y)": (2, "two numbers: x and y"),
                 "x y width height)": (4, "four numbers: x, y, width and height")}
        count, words = needs[wanted]
        try:
            numbers = list(map(int, text.split()))
        except ValueError:
            numbers = []
        if len(numbers) != count:
            raise ValueError(f"{name} needs {words}")
        return numbers

    def door(self, index=0):
        """The numbers of the door at INDEX, or of a new one."""
        if not self.layout:
            return
        fields = {"from": "Neighbour area", "outside": "Door there (x y width height)",
                  "enter": "Arrival here (x y)", "inside": "Door here (x y width height)",
                  "leave": "Arrival there (x y)"}
        doors = areas.doors(self.layout)
        values = doors[index] if index < len(doors) else {"from": self.layout["source"]}
        window, panel = self.menu.dialog(self.root, "Two-way doorway")
        inputs = {}
        for i, (key, label) in enumerate(fields.items()):
            self.menu.label(panel, label).grid(row=i, column=0, padx=8, pady=6, sticky="w")
            widget = inputs[key] = self.menu.entry(panel, 18)
            widget.grid(row=i, column=1, padx=8)
            value = values.get(key, [])
            widget.insert(0, str(value) if key == "from" else " ".join(map(str, value)))

        def apply(remove=False):
            if remove:
                if index < len(doors):
                    self.remove_door(index)
                return window.destroy()
            else:
                try:
                    door = {k: self.door_numbers(fields[k], v.get()) for k, v in inputs.items()}
                    door["from"], = door["from"]
                    layout = areas.with_door(self.layout, index, door)
                    areas.doorway(dict(self.stock.scripts), layout)
                    areas.apart(layout)
                except ERRORS as e:
                    return messagebox.showerror("Check the doorway", str(e), parent=window)
            window.destroy()
            self.put_door(layout, index)
            self.hint()
        self.menu.button(panel, "Remove", lambda: apply(True)).grid(row=5, column=0, pady=8)
        self.menu.button(panel, "Apply", apply).grid(row=5, column=1)
        self.menu.asks(window, lambda: [box.get() for box in inputs.values()])
        self.menu.show(window)
        inputs["from"].focus_set()

    def switch(self, mode):
        self.let_go()
        self.mode.set(mode)
        self.tools()

    def copy_piece(self):
        if not self.layout or self.neighbour:
            self.status.set("Open the area you want the piece in first.")
            return
        if self.view.on:
            self.view.toggle()
        self.testing = False
        self.put_down()
        return self.pieces.choose(ERRORS)

    def ask(self, text):
        """What the next click on the map is for. The status line soon shows the square under the pointer, so it
        also stands above the map until that tool is put down."""
        self.status.set(text)
        if self.waiting():
            self.prompt.configure(text=text)
            self.prompt.pack(fill="x", after=self.viewbar)

    def waiting(self):
        return bool(self.testing or self.pieces.carried or self.drawing)

    def asked(self, *_):
        if self.prompt and not self.waiting():
            self.prompt.pack_forget()

    @property
    def drawing(self):
        """The tool that has the map's clicks."""
        return next((tool for tool in (self.cliffs, self.walls, self.scattering, self.doors, self.trips)
                     if tool.active), None)

    def put_down(self):
        if self.drawing:
            self.drawing.stop()

    def let_go(self):
        """Another tool was chosen: the next click on the map is no longer for the one that had it."""
        self.testing = False
        if self.pieces.carried:
            self.pieces.drop()
        self.put_down()

    def draw_with(self, tool):
        if not self.layout or self.neighbour:
            self.status.set("Open the area you want to draw on first.")
            return
        if self.view.on:
            self.view.toggle()
        self.let_go()
        try:
            return tool.choose(ERRORS)
        except ERRORS as error:
            tool.stop()
            messagebox.showerror(tool.NAME, str(error))

    def escape(self):
        """Put down whatever the pointer holds."""
        if self.testing:
            self.testing = False
            self.hint()
        if self.pieces.carried:
            self.pieces.drop()
        if self.drawing:
            self.drawing.back(ERRORS)

    def hint(self):
        if self.pieces.carried:
            self.pieces.hint()
        elif self.drawing:
            self.drawing.hint()
        elif self.view.active():
            self.status.set(HINT)
        elif self.neighbour:
            self.status.set("Neighbour preview. Drag the door or arrival square. Switch back to edit terrain.")
        else:
            self.status.set({
                "Shadows": ("Click fixed scenery to add or remove its shadow." if self.shadow_brush == "scenery"
                            else "Shadows   |   Drag to shade the floor. Ctrl-drag fills a rectangle."),
                "Ground": "Ground   |   Drag to paint. Ctrl-drag fills a rectangle. Right-click to sample a tile.",
                "Blocking": "Blocking   |   Drag to paint the value you chose. Ctrl-drag fills a rectangle. "
                            "Right-click to copy a square's value.",
                "Objects": "Objects   |   Choose a picture to place it. Click a placement to select or drag to move.",
            }[self.mode.get()])

    def shadow_controls(self):
        self.listing.delete("all")
        self.items = []
        options = self.layout.get("shadows", {})

        def pair(*choices):
            row = tk.Frame(self.controls, bg=NIGHT)
            row.pack(fill="x", pady=3)
            for label, action, active in choices:
                self.menu.button(row, label, action, width=152, active=active).pack(side="left", expand=True)

        def preview():
            self.show_shadows = not self.show_shadows
            self.draw()

        def walls():
            self.before()
            self.layout.setdefault("shadows", {})["walls"] = not options.get("walls")
            self.save_shadows()

        def choose(kind):
            self.shadow_brush = kind
            self.tools()

        def text(label, colour=INK):
            self.menu.label(self.controls, label, colour).pack(pady=3)

        text("Floor shadows", GOLD)
        pair(("Preview on" if self.show_shadows else "Preview off", preview, self.show_shadows),
             ("Scenery", lambda: choose("scenery"), self.shadow_brush == "scenery"))
        if self.menu.rav:
            text("Wake shades walls in play.", AMBER)
        else:
            pair(("Auto walls", walls, options.get("walls", False)))
        for line in ((("Shade", "full"), ("Erase", "erase")),
                     (("West half", "west"), ("North half", "north")),
                     (("Restore", "restore"),)):
            pair(*[(label, lambda k=kind: choose(k), self.shadow_brush == kind) for label, kind in line])
        text("Erase cuts out added shadows.")
        text("Restore follows the objects.")
        text(f"Scenery selected   {len(options.get('scenery', []))}", AMBER)
        text(f"Shadow tiles   {getattr(self.borrowed, 'shadow_tiles', 0)}", AMBER)
        self.hint()

    def save_shadows(self):
        self.show_shadows = True
        settings = {k: v for k, v in self.layout["shadows"].items() if v}
        if settings:
            self.layout["shadows"] = settings
        else:
            del self.layout["shadows"]
        self.commit()

    def tools(self, event=None):
        if not self.stock:
            return
        for widget in self.controls.winfo_children() + self.tabs.winfo_children():
            widget.destroy()
        mode = self.mode.get()
        for name in MODES:
            self.menu.button(self.tabs, name, lambda m=name: self.switch(m), width=112,
                             active=name == mode).pack(side="left", expand=True)
        self.selected = None
        self.map.delete("selected")
        self.brush.set("0")
        self.tool.set(terrain.SINGLE)
        if mode == "Shadows":
            self.shadow_controls()
            return
        if self.menu.rav:
            row = tk.Frame(self.controls, bg=NIGHT)
            row.pack(fill="x", pady=2)
            for text, command in (("Map name", self.rename), ("Palette", self.colour)):
                self.menu.button(row, text, command, width=152).pack(side="left", expand=True)
        if mode == "Blocking":
            self.borrowing = False
        if mode == "Blocking" or mode != "Objects" and isinstance(self.collection, ssiart.Catalogue):
            self.collection = None
        self.source = self.collection or (self.stock.other if self.borrowing else self.stock)
        if mode in ("Ground", "Objects"):
            row = tk.Frame(self.controls, bg=NIGHT)
            row.pack(fill="x", pady=2)
            for game in SHORT:
                label = "Isles tiles" if mode == "Ground" and game == "isles" else SHORT[game] + " art"
                self.menu.button(row, label, lambda g=game: self.art_source(g),
                                 width=106, active=self.source.game == game).pack(side="left", expand=True)
        if mode == "Ground" or mode == "Blocking" and self.stock.game == "sl":
            row = tk.Frame(self.controls, bg=NIGHT)
            row.pack(fill="x", pady=5)
            self.menu.label(row, "Art from").pack(side="left")
            values = islesart.SETS if self.collection else (self.numbers(self.source) if mode == "Ground" else sorted(areas.SLOTS["sl"]))
            called = {str(v): v if self.collection else areaeditmaps.label(self.source.game, v) for v in values}
            if self.donor.get() not in map(str, values):
                self.donor.set(str(values[0]))
            donor = ttk.Combobox(row, values=list(called.values()), width=16, state="readonly", font=("Helvetica", -15))
            donor.set(called[self.donor.get()])
            donor.pack(side="left", padx=10)
            donor.bind("<<ComboboxSelected>>", lambda e: (self.donor.set(str(values[donor.current()])), self.catalogue()))
            self.origin = self.menu.label(row, "Local", GOLD)
            self.origin.pack(side="right")
            if self.collection:
                row = tk.Frame(self.controls, bg=NIGHT)
                row.pack(fill="x", pady=2)
                self.menu.label(row, "Brush").pack(side="left")
                self.shapes = ttk.Combobox(row, textvariable=self.tool, state="readonly",
                                           font=("Helvetica", -16), width=21)
                self.shapes.pack(side="left", padx=10, expand=True, fill="x")
                self.shapes.bind("<<ComboboxSelected>>", self.brush_hint)
        if mode == "Objects":
            row = tk.Frame(self.controls, bg=NIGHT)
            row.pack(fill="x", pady=2)
            unused = self.source.game == "ssi"
            self.menu.button(row, "Unused SSI art", lambda: self.art_source("ssi"),
                             width=200, active=unused).pack(side="left", expand=True)
            if unused:
                row = tk.Frame(self.controls, bg=NIGHT)
                row.pack(fill="x", pady=2)
                self.menu.button(row, "Import Dragon", self.import_dragon, width=176).pack(side="left", expand=True)
            if unused and len(self.source.refs) < len(self.source.pictures):
                def borrow():
                    try:
                        if self.other_game():
                            self.art_source("ssi")
                    except ERRORS as e:
                        messagebox.showerror("Cannot open art", str(e))
                self.menu.button(row, "Add " + SHORT[self.stock.other_game], borrow,
                                 width=112).pack(side="left", expand=True)
            row = tk.Frame(self.controls, bg=NIGHT)
            row.pack(fill="x", pady=2)
            for label, action in (("Mirror", self.mirror), ("Delete", self.delete), ("Edit", self.properties)):
                self.menu.button(row, label, action, width=104).pack(side="left", expand=True)
            self.page = tk.IntVar(value=1)
            row = tk.Frame(self.controls, bg=NIGHT)
            row.pack(fill="x")
            self.menu.button(row, "Prev", lambda: self.catalogue(-1)).pack(side="left")
            self.menu.button(row, "Next", lambda: self.catalogue(1)).pack(side="right")
            self.paging = self.menu.label(row, "Page")
            self.paging.pack(expand=True)
        elif mode == "Blocking":
            self.blocks.set(True)
            self.draw()
            legend = tk.Frame(self.controls, bg=NIGHT)
            legend.pack(fill="x", pady=4)
            for i, (colour, text) in enumerate((("#98b5a3", "Open  0"), ("#ffe051", "Object  64-95"),
                                                ("#ff7470", "Blocked  192+"), ("#78c5ff", "Edge/door 1-31"))):
                self.menu.label(legend, text, colour).grid(row=i//2, column=i%2, sticky="w", padx=4, pady=2)
        row = tk.Frame(self.controls, bg=NIGHT)
        row.pack(fill="x", pady=6)
        self.menu.label(row, {"Ground": "Tile", "Blocking": "Grid byte",
                              "Objects": "Name or ID"}[mode]).pack(side="left")
        self.number_field = field = self.menu.entry(row, 8, self.brush)
        field.pack(side="left", padx=8, ipady=3, fill="x", expand=True)
        if mode == "Objects":
            self.menu.button(row, "Find", self.find).pack(side="right")
            field.bind("<Return>", lambda e: self.find())
        self.catalogue()
        self.hint()

    def brush_hint(self, event=None):
        if self.tool.get() == terrain.SINGLE:
            self.number_field.configure(state="normal", textvariable=self.brush)
            self.hint()
        else:
            self.listing.delete("focus")
            self.number_field.configure(state="normal", textvariable="")
            self.number_field.delete(0, "end")
            self.number_field.insert(0, "13 to 16" if self.tool.get() == terrain.STAMP else "Automatic edges")
            self.number_field.configure(state="readonly", readonlybackground=WELL)
            if self.tool.get() == terrain.STAMP:
                self.status.set("Click to place tiles 13 to 16. The pointer marks the upper left corner.")
            else:
                self.status.set("Drag to blend the edges. Ctrl-drag fills a rectangle. Pick a tile to leave the brush.")

    def find(self):
        query = self.brush.get().strip().casefold()
        try:
            index = self.ids.index(abs(int(query)))
        except ValueError:
            matches = [i for i, n in enumerate(self.ids)
                       if query and query in self.source.names.get(n, "").casefold()]
            if not matches:
                return messagebox.showinfo("Objects", "No matching name or object number.")
            index = next((i for i in matches if self.source.names[self.ids[i]].casefold() == query), matches[0])
        self.page.set(index // 48 + 1)
        self.catalogue()
        self.highlight(index % 48)
        self.listing.yview_moveto((index % 48 // self.columns) / self.rows)
        self.status.set(self.description(self.ids[index], self.source))

    def description(self, n, source=None):
        if source and source.game == "ssi":
            game, bmp, _ = source.pictures[source.refs[n]["art"]]
            if bmp is None:
                return f"{source.names[n]}   |   {SSI_SOURCE[game]} Edition"
            return f"{source.names[n]}   |   {SSI_SOURCE[game]} picture {bmp}"
        if source is None:
            ref = self.borrowed.refs.get(abs(n))
            if ssiart.key(ref) and ("RDFF", abs(n)) not in self.borrowed.chunks:
                return ssiart.label(ref["art"])
            if scenery := islesart.scenery(ref):
                return islesart.label(scenery)
            if ref and "art" in ref:
                return f"{isles.stats(self.stock, ref)['name']}   |   {ref['art']}"
            source = self.stock.other if ref else self.stock
            if ref:
                n = ref["object"]
        return f"{source.names.get(abs(n), 'Scenery')}   |   {SHORT[source.game]} object {n}"

    def catalogue(self, step=0):
        if self.mode.get() == "Shadows":
            return self.tools()
        if isinstance(self.collection, ssiart.Catalogue) and self.collection.palette != self.pal:
            self.source = self.collection = ssiart.Catalogue(self.stock, self.pal, self.layout["area"])
        self.listing.delete("all")
        self.listing.yview_moveto(0)
        self.photos.clear()
        self.items = []
        self.wall = None
        mode = self.mode.get()
        donor = self.art_area()
        imported = donor != self.layout["source"]
        if mode == "Objects":
            self.ids = sorted(n for k, n in self.source.objects if k == "OJFF" and (
                not self.borrowing or ("BMP ", struct.unpack_from("<H", self.source.objects[k, n], 12)[0])
                in self.source.objects))
            local = areaart.fountain_art(self.stock, self.pal) if self.source is self.stock else {}
            objects = art.Files(chunks=[local, self.source.objects])
            pages = (len(self.ids) + 47) // 48
            self.page.set(max(1, min(pages, self.page.get() + step)))
            self.menu.caption(self.paging, f"{self.page.get()} / {pages}", GOLD)
            start = (self.page.get() - 1) * 48
            self.items = self.ids[start:start + 48]
        elif mode == "Ground":
            if self.collection:
                self.shapes.configure(values=tuple(terrain.brushes(self.donor.get())))
                self.items = islesart.tile_numbers(self.stock.game, donor)
            else:
                self.items = sorted(n for k, n in self.source.region(abs(donor)) if k == "TILE")
            self.tile_sources = [donor] * len(self.items)
            # Imported pictures stay available after reopening the JSON.
            if not imported:
                for area, tile in sorted(set(self.tile_refs.values())):
                    if area != donor:
                        self.items.append(tile)
                        self.tile_sources.append(area)
        else:
            self.items = [0, 64, 128, 192] if self.stock.game == "wotr" else [0, 64, 192]
            if not self.menu.rav:
                self.items += [192 + w for w in range(1, 32) if ("WALL", donor*100+w-1) in self.stock.scripts]
        if mode == "Ground" or mode == "Blocking" and not self.menu.rav:
            self.menu.caption(self.origin, "Import" if imported else "Local", CROSS if donor < 0 else AMBER if imported else GOLD)
        self.columns = {"Ground": 4, "Blocking": 3, "Objects": 2}[mode]
        self.rows = (len(self.items)+self.columns-1)//self.columns
        self.width = width = 328 // self.columns
        self.row_height = height = {"Ground": 88, "Blocking": 102, "Objects": 116}[mode]

        def picture(img, x, y):
            photo = ImageTk.PhotoImage(img)
            self.photos.append(photo)
            self.listing.create_image(x, y, image=photo)

        for i, n in enumerate(self.items):
            area = self.tile_sources[i] if mode == "Ground" else donor
            x, y = i % self.columns * width + width//2, i // self.columns * height
            self.listing.create_rectangle(x-width//2+2, y+2, x+width//2-2, y+height-2,
                                          outline="#464363", fill="#1b1933")
            frame = None
            if mode == "Objects":
                try:
                    frame = art.object_frame(objects, n)[2]
                    if self.borrowing:
                        # object_frame shares its cached first frame with every open map.
                        frame = copy.copy(frame)
                        frame.pix = frame.pix.point(list(self.stock.mapping(self.pal, self.stock.other.homes.get(n)).values()))
                except KeyError:
                    pass  # Some OJFFs have no map picture.
            elif mode == "Ground":
                chunk = self.stock.tile(area, n, self.pal, self.layout.get("remap tiles"))
                frame = art.first_frame(chunk)
            elif n > 192:
                frame = art.first_frame(self.stock.scripts["WALL", donor*100+n-193])
            mid = y + (height-24)//2
            if frame:
                img = art.picture(frame, self.pal)
                scale = 3 if mode == "Ground" else 2
                img = img.resize((img.width*scale, img.height*scale), Image.Resampling.NEAREST)
                # Leave a line above the SSI thumbnails for the game and picture number.
                heading = 20 if mode == "Objects" and self.source.game == "ssi" else 0
                mid += heading // 2
                img.thumbnail((width-12, height-34-heading), Image.Resampling.NEAREST)
                picture(img, x, mid)
            else:
                labels = {0: "Open", 64: "Object", 128: "80h", 192: "Block"}
                label = labels.get(n, "-") if mode == "Blocking" else "-"
                picture(self.menu.text(label), x, mid)
            if mode == "Objects":
                name = self.source.names.get(n, "Scenery")
                foreign = self.borrowing
                tag = (SHORT[self.source.game] + " " if foreign else "") + str(n)
                if self.source.game == "ssi":
                    origin, bmp, _ = self.source.pictures[self.source.refs[n]["art"]]
                    foreign = origin not in (self.stock.game, "obsidian")
                    tag = SSI_SOURCE[origin] if bmp is None else f"{SSI_SOURCE[origin]} {bmp}"
                lettering = self.menu.text(name, CROSS if foreign else INK)
                if lettering.width > width-10:
                    lettering = lettering.resize((width-10, lettering.height), Image.Resampling.LANCZOS)
                picture(lettering, x, y+height-15)
                self.listing.create_text(x-width//2+9, y+7, text=tag,
                                         anchor="nw", font=("Helvetica", -14, "bold"), fill=CROSS if foreign else GOLD)
            else:
                foreign = mode == "Ground" and area != self.layout["source"]
                label = f"{self.area_label(area)}/{n}" if foreign and area != donor else str(n)
                picture(self.menu.text(label, CROSS if area < 0 else AMBER if foreign else INK), x, y+height-15)
        self.listing.configure(scrollregion=(0, 0, width*self.columns, height*self.rows))
        if mode == "Ground":
            self.highlight(0)

    def item_index(self, event):
        if not self.items:
            return
        col = event.x // self.width
        row = int(self.listing.canvasy(event.y)) // self.row_height
        index = row * self.columns + col
        if 0 <= col < self.columns and 0 <= index < len(self.items):
            return index

    def item_hover(self, event):
        index = self.item_index(event)
        if index is None:
            return
        n = self.items[index]
        if self.mode.get() == "Objects":
            self.status.set(self.description(n, self.source))
        elif self.mode.get() == "Ground":
            self.status.set(f"Tile {n} from area {self.area_label(self.tile_sources[index])}")
        else:
            self.status.set(f"Grid byte {n}")

    def choose(self, event):
        index = self.item_index(event)
        if index is not None:
            self.let_go()
            if self.mode.get() == "Ground" and self.tile_sources[index] != self.art_area():
                tile = self.items[index]
                self.sample(self.tile_sources[index])
                index = self.items.index(tile)
                self.listing.yview_moveto(index // self.columns / self.rows)
            self.highlight(index)
            self.status.set(self.description(self.items[index], self.source) if self.mode.get() == "Objects"
                            else f"{self.mode.get()}   |   Brush {self.items[index]}")

    def highlight(self, index):
        if self.tool.get() != terrain.SINGLE:
            self.tool.set(terrain.SINGLE)
            self.brush_hint()
        value = self.items[index]
        self.brush.set(str(value))
        self.wall = value if self.mode.get() == "Blocking" and value > 192 else None
        self.select(None)
        self.listing.delete("focus")
        row, col = divmod(index, self.columns)
        self.listing.create_rectangle(col*self.width+2, row*self.row_height+2, (col+1)*self.width-2,
                                      (row+1)*self.row_height-2, outline=AMBER, width=2, tags="focus")

    def point(self, event):
        return int(self.map.canvasx(event.x)) // self.zoom, int(self.map.canvasy(event.y)) // self.zoom

    def hover(self, event):
        if not self.layout:
            return
        x, y = self.point(event)
        if self.pieces.carried and not self.neighbour:
            self.pieces.hover(x, y)
        elif 0 <= x < art.W and 0 <= y < art.H:
            i = areas.square(x//SQ, y//SQ)
            tile = self.ground[i]
            block = self.shown["GMAP", self.number][i]
            info = f"Square {x//SQ}, {y//SQ}     Pixel {x}, {y}     Tile {tile}     GMAP {block}"
            key = self.door_at(x, y)
            if self.view.active():
                info = f"Square {x//SQ}, {y//SQ}     {self.view.hover(x, y)}"
            elif key:
                info += "     Drag to move. Shift-click to edit beneath."
            elif self.mode.get() == "Objects" and not self.neighbour:
                index = self.nearest(x, y)
                if index is not None:
                    info += "     " + self.description(self.placed[index][-1])
            elif not self.neighbour:
                donor, t = self.tile_refs.get((x//SQ, y//SQ), (self.layout["source"], tile))
                if donor != self.layout["source"]:
                    info += f"     Imported from area {self.area_label(donor)}, tile {t}"
            self.status.set(info)

    def nearest(self, x, y, placed=None, files=None):
        candidates = []
        rims = self.borrowed.rims.values() if placed is None else ()  # part of the ground, drawn by Cliffs
        for i, (ox, oy, z, flags, n) in enumerate(self.placed if placed is None else placed):
            if n in rims:
                continue
            distance = (ox-x)**2 + (oy-y)**2
            if distance <= 64:
                candidates.append((distance, i))
                continue
            try:
                dx, dy, frame = art.object_frame(files or self.files, n)
            except KeyError:
                continue
            u, v = x-ox+dx, y-oy+dy+z
            if flags & 128:
                u = frame.w - 1 - u
            if 0 <= u < frame.w and 0 <= v < frame.h and frame.mask.getpixel((u, v)):
                candidates.append((distance, i))
        return min(candidates)[1] if candidates else None

    def pick(self, event):
        if self.neighbour or not self.layout:
            return
        x, y = self.point(event)
        if not (0 <= x < art.W and 0 <= y < art.H):
            return
        n = self.layout["area"]
        col, row = x//SQ, y//SQ
        i = areas.square(col, row)
        if self.mode.get() == "Ground":
            source, tile = self.layout["source"], self.ground[i]
            source, tile = self.tile_refs.get((col, row), (source, tile))
            self.sample(source)
            if tile in self.items:
                index = self.items.index(tile)
                self.highlight(index)
                self.listing.yview_moveto(index // self.columns / self.rows)
        elif self.mode.get() == "Blocking":
            self.wall = None
            self.brush.set(str(self.region["GMAP", n][i]))
        elif self.mode.get() == "Objects":
            self.select(self.nearest(x, y))

    def select(self, index):
        self.selected = index
        self.map.delete("selected")
        if index is not None:
            x, y, z, flags, obj = self.placed[index]
            ref = self.borrowed.refs.get(abs(obj))
            game = self.stock.game
            if ref:
                game = "ssi" if ssiart.key(ref) else ref.get("game", "isles")
            if self.source.game != game:
                self.art_source(game)
                self.selected = index
            if self.collection:
                source_id = self.collection.ids[ssiart.key(ref) or islesart.scenery(ref) or isles.key(ref)]
            else:
                source_id = ref["object"] if ref else abs(obj)
            self.brush.set(str(source_id))
            self.status.set(f"{self.description(obj)} at {x}, {y}     Height {z}     Flags {flags:#04x}")
            x, y, r = x*self.zoom, y*self.zoom, 7*self.zoom
            self.map.create_oval(x-r, y-r, x+r, y+r, outline="cyan", width=2, tags="selected")
            name = self.source.names.get(source_id)
            if self.collection and not islesart.scenery(ref) and ("RDFF", abs(obj)) in self.borrowed.chunks:
                name = isles.stats(self.stock, ref)["name"]
            if name:
                label = self.map.create_text(x, y+r+14, text=name, font=("Helvetica", -14, "bold"),
                                             fill=INK, tags="selected")
                a, b, c, d = self.map.bbox(label)
                box = self.map.create_rectangle(a-4, b-1, c+4, d+1, fill=WELL, outline=EDGE, tags="selected")
                self.map.tag_lower(box, label)

    def press(self, event):
        if not self.layout:
            return
        x, y = self.point(event)
        if not (0 <= x < art.W and 0 <= y < art.H):
            return
        self.map.focus_set()
        if self.space:
            self.panning = True
            self.map.scan_mark(event.x, event.y)
            return
        if self.pieces.carried and not self.neighbour:
            self.pieces.press(x, y, ERRORS)
            return
        if self.drawing and (self.doors.active or not self.neighbour):
            self.drawing.press(x, y, ERRORS)
            return
        if self.testing:
            self.testing = False
            self.hint()
            self.test_page(x//SQ, y//SQ)
            return
        if self.view.active():
            self.view.press(x, y)
            return
        col, row = x//SQ, y//SQ
        key = self.door_at(x, y)
        if key and not getattr(event, "state", 0) & 1:
            self.before()
            left, top = self.marks[key][:2]
            self.door_drag = key, col-left, row-top
            return
        if self.neighbour:
            self.hint()
            return
        if self.mode.get() == "Shadows" and self.shadow_brush == "scenery":
            index = self.nearest(x, y)
            if index is not None:
                self.before()
                at = anchor(self.placed[index], self.borrowed.refs)
                entries = self.layout.setdefault("shadows", {}).setdefault("scenery", [])
                if at in entries:
                    entries.remove(at)
                else:
                    entries.append(at)
                self.save_shadows()
            return
        if self.mode.get() == "Objects":
            index = self.nearest(x, y)
            if index is not None:
                self.select(index)
                self.pending = x, y
                return
            try:
                n = abs(int(self.brush.get()))
                if not n:
                    return
                if self.collection:
                    if n not in self.collection.refs:
                        raise ValueError
                    n = self.collection.refs[n]
                elif self.borrowing:
                    n = {"game": self.source.game, "object": n}
                elif self.stock.game == "sl":
                    n = -n
                self.before()
                self.layout.setdefault("objects", []).append([None, [x, y, 0, 0, n]])
                self.selected = None
                self.commit()
                self.select(self.nearest(x, y))
            except ValueError:
                messagebox.showerror("Object", "Enter an object number.")
            return
        self.before()
        self.pending = x, y
        self.rectangle = bool(getattr(event, "state", 0) & 4)
        self.stroke = {}
        self.drag(event)

    def drag(self, event):
        if self.panning:
            self.map.scan_dragto(event.x, event.y, gain=1)
            return
        if self.drawing and self.drawing.points:
            self.drawing.drag(*self.point(event))
            return
        if self.door_drag:
            x, y = self.point(event)
            self.drag_door(x//SQ, y//SQ)
            return
        if self.pending is None:
            return
        x, y = self.point(event)
        if not (0 <= x < art.W and 0 <= y < art.H):
            return
        if self.mode.get() == "Objects":
            self.map.delete("preview")
            self.map.create_line(*(p*self.zoom for p in (*self.pending, x, y)),
                                 fill="cyan", width=2, tags="preview")
            return
        size = SQ*self.zoom
        start = self.pending[0]//SQ, self.pending[1]//SQ
        end = x//SQ, y//SQ
        if self.rectangle or self.tool.get() == terrain.STAMP:
            if self.tool.get() == terrain.STAMP:
                start = end
                end = end[0]+1, end[1]+1
            self.bounds = terrain.box(start, end)
            self.map.delete("preview")
            self.map.create_rectangle(*(n*size for n in self.bounds), outline="#68ffc6",
                                      width=2, tags="preview")
            return
        for a, b in terrain.line(start, end):
            if (a, b) not in self.stroke:
                self.stroke[a, b] = None
                self.map.create_rectangle(a*size, b*size, (a+1)*size-1, (b+1)*size-1,
                                          outline="#68ffc6", tags="preview")
        self.pending = x, y

    def finish_stroke(self):
        brush = self.tool.get()
        cells = self.stroke
        if self.rectangle or brush == terrain.STAMP:
            x, y, u, v = self.bounds
            cells = ((a, b) for b in range(y, v) for a in range(x, u))
        if self.mode.get() == "Shadows":
            settings = self.layout.setdefault("shadows", {})
            paint = {(x, y): kind for x, y, kind in settings.get("paint", [])}
            for pos in cells:
                if self.shadow_brush == "restore":
                    paint.pop(pos, None)
                else:
                    paint[pos] = self.shadow_brush
            settings["paint"] = [[*pos, kind] for pos, kind in paint.items()]
            return
        donor = self.art_area()
        most = 999 if self.mode.get() == "Ground" and donor >= 256 else 255
        value = areas.number(int(self.brush.get()), 0, most) if brush == terrain.SINGLE else None
        if self.mode.get() == "Blocking":
            if self.wall == value:
                value = areapiece.wall_value(self.stock, self.layout, donor, value)
            terrain.paint(self.layout, "grid", cells, [value])
            return
        bank = self.donor.get() if donor >= 256 else None
        if bank:
            tile = [{"art": "grey-isles/" + bank, "tile": value}]
        elif donor < 0:
            tile = [{"game": self.source.game, "area": -donor, "tile": value}]
        else:
            tile = [donor, value]
        terrain.paint(self.layout, "tiles", cells, tile, bank, brush)

    def release(self, event):
        if self.panning:
            self.panning = False
            return
        if self.drawing and self.drawing.points:
            self.drawing.release(ERRORS)
            return
        if self.door_drag:
            self.drag(event)
            self.drop_door()
            return
        if self.pending is None:
            return
        if self.mode.get() != "Objects":
            self.drag(event)
        x0, y0 = self.pending
        self.pending = None
        self.map.delete("preview")
        if self.mode.get() != "Objects":
            try:
                self.finish_stroke()
            except ValueError as e:
                self.take_back()
                return messagebox.showerror("Brush", str(e))
            if self.mode.get() == "Shadows":
                self.save_shadows()
            else:
                self.commit()
        elif self.selected is not None:
            x, y = self.point(event)
            if (x, y) != (x0, y0):
                record = list(self.placed[self.selected])
                record[0] += x-x0
                record[1] += y-y0
                self.replace(record)

    def replace(self, record):
        """Resolve a preview row back to a stock index or an addition."""
        self.before()
        if record and type(record[-1]) is int and abs(record[-1]) in self.borrowed.refs:
            record[-1] = self.borrowed.refs[abs(record[-1])]
        previous = anchor(self.placed[self.selected], self.borrowed.refs)
        scenery = self.layout.get("shadows", {}).get("scenery", [])
        if previous in scenery:
            scenery.remove(previous)
            if record:
                scenery.append(anchor(record))
        for actor in self.layout.get("actors", []):
            if actor["at"] == previous:
                if record is None:
                    self.layout["actors"].remove(actor)
                else:
                    actor["at"] = anchor(record)
                break
        edits = self.layout.setdefault("objects", [])
        src = self.layout["source"]
        items = {i: obj for i, obj in enumerate(OBJECT.iter_unpack(self.stock.region(src)["ETAB", src]))}
        for i, (key, value) in enumerate(edits):
            if value is None:
                items.pop(key)
            else:
                items[key if key is not None else -1-i] = value

        def placement_keys():
            # Match the stable Y sort in Stock.build, starting in ETAB insertion order.
            if src != self.layout["area"]:
                return sorted(items, key=lambda k: items[k][1])
            return list(items)

        def ours():
            # The preview lists the rims Cliffs and Walls drew among the placements. They have no edits here.
            rims = set(self.borrowed.rims.values())
            return [i for i, row in enumerate(self.placed) if row[4] not in rims]

        key = placement_keys()[ours().index(self.selected)]
        if key >= 0:
            change(edits, [key], record)
        elif record is None:
            del edits[-1-key]
        else:
            edits[-1-key][1] = record
        self.selected = None
        if self.commit() and record:
            items[key] = record
            self.select(ours()[placement_keys().index(key)])

    def delete(self):
        if self.selected is not None:
            self.replace(None)

    def mirror(self):
        if self.selected is not None:
            obj = list(self.placed[self.selected])
            obj[3] ^= 128
            self.replace(obj)

    def properties(self):
        if self.selected is None:
            return
        obj = self.placed[self.selected]
        ref = self.borrowed.refs.get(abs(obj[-1]))
        if ref and "art" in ref and (islesart.scenery(ref) or ("RDFF", abs(obj[-1])) not in self.borrowed.chunks):
            line = self.menu.ask(self.root, self.description(obj[-1]),
                                 "Pixel x, y, height, flags", " ".join(map(str, obj[:4])))
            if line is not None:
                try:
                    x, y, height, flags = map(int, line.split())
                    self.replace([x, y, height, flags, ref])
                except ValueError:
                    messagebox.showerror("Placement", "Use four numbers separated by spaces.")
            return
        if ref and "art" in ref:
            return self.creature_properties(obj, ref)
        label = SHORT[ref["game"]] + " object" if ref else "signed object"
        shown = (*obj[:4], ref["object"] if ref else obj[-1])
        line = self.menu.ask(self.root, "Placement", f"Pixel x, y, height, flags, {label} number",
                             " ".join(map(str, shown)))
        if line is not None:
            try:
                x, y, height, flags, n = map(int, line.split())
                self.replace([x, y, height, flags, dict(ref, object=n) if ref else n])
            except ValueError:
                messagebox.showerror("Placement", "Use five numbers separated by spaces.")

    def creature_properties(self, obj, ref):
        window, panel = self.menu.dialog(self.root, "Creature stats")
        values = isles.stats(self.stock, ref)
        rules = isles.profile(ref)
        if rules and len(rules.strikes) > 1:
            self.menu.label(panel, "Last attack does 1d4 at the default rate.").grid(
                row=13, columnspan=2, padx=8, pady=4)
        labels = {"name": "Name (15 letters)", "level": "Level / hit dice", "hp": "Hit points",
                  "ac": "Armour class", "thac0": "THAC0", "attacks": "Half attacks per round",
                  "dice": "Damage dice", "sides": "Sides per die", "bonus": "Damage bonus",
                  "xp": "XP value", "side": "Side"}
        inputs = {}
        for i, (key, label) in enumerate(labels.items()):
            if key in isles.LIMITS and key != "side":
                low, high = isles.LIMITS[key]
                label += f"  ({low} to {high})"
            self.menu.label(panel, label).grid(row=i, column=0, padx=8, pady=3, sticky="w")
            if key == "side":
                widget = inputs[key] = areaeditnames.Pick(panel, areanames.SIDES[self.stock.game], values[key], 18)
            else:
                widget = inputs[key] = self.menu.entry(panel, 18)
                widget.insert(0, str(values[key]))
            widget.grid(row=i, column=1, padx=8)
        row = len(labels)
        self.menu.label(panel, "Pixel x, y, height, flags").grid(row=row, column=0, padx=8, sticky="w")
        position = self.menu.entry(panel, 18)
        position.insert(0, " ".join(map(str, obj[:4])))
        position.grid(row=row, column=1, padx=8)

        def apply():
            try:
                x, y, height, flags = map(int, position.get().split())
                edits = {k: v.get() if k == "name" else int(v.get()) for k, v in inputs.items()}
                # The window has no ability fields: keep the layout's own, if it set any.
                if "abilities" in ref.get("stats", {}):
                    edits["abilities"] = ref["stats"]["abilities"]
                stats = isles.stats(self.stock, dict(ref, stats=edits))
                if "abilities" not in edits:
                    del stats["abilities"]
            except ERRORS as e:
                return messagebox.showerror("Check creature", str(e), parent=window)
            window.destroy()
            self.replace([x, y, height, flags, dict(ref, stats=stats)])

        self.menu.button(panel, "Cancel", window.destroy).grid(row=row+1, column=0, pady=8)
        self.menu.button(panel, "Apply", apply).grid(row=row+1, column=1)
        self.menu.asks(window, lambda: [box.get() for box in (*inputs.values(), position)])
        self.menu.show(window)
        inputs["name"].focus_set()


if __name__ == "__main__":
    window = tk.Tk()
    editor = Editor(window)
    window.after_idle(lambda: editor.folder(sys.argv[1] if len(sys.argv) > 1 else None))
    window.mainloop()
