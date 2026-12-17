"""Run with python -m dsloader.editor [game folder]. Pillow is only needed to edit."""
import copy
import json
import struct
import sys
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageTk

from . import areas, gff, regionmap as art
from .areas import COLS, ROWS, SQ, OBJECT

MODES = ("Ground", "Blocking", "Objects")
ERRORS = (OSError, ValueError, KeyError, IndexError, AttributeError, TypeError, struct.error, gff.GffError)


def change(rows, key, *values):
    """Replace one keyed edit. A layout only contains differences from stock."""
    rows[:] = [r for r in rows if r[:len(key)] != key]
    if values:
        rows.append(key + list(values))


class Editor:
    def __init__(self, root):
        self.root = root
        root.title("Dark Sun  -  Area editor")
        root.geometry("1140x740")
        root.minsize(900, 600)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", background="#e9edf0", foreground="#162832")
        style.configure("TButton", padding=(6, 5), background="#fafafa")
        style.configure("Title.TLabel", font=("TkDefaultFont", 13, "bold"), padding=(0, 5))
        style.configure("Save.TButton", foreground="white", background="#216959")
        style.map("Save.TButton", background=[("active", "#14483c")])
        self.layout = self.stock = self.path = None
        self.saved = None
        self.history = []
        self.mode = tk.StringVar(value=MODES[0])
        self.donor = tk.StringVar()
        self.grid = tk.BooleanVar()
        self.blocks = tk.BooleanVar()
        self.brush = tk.StringVar(value="0")
        self.status = tk.StringVar(value="Choose a game folder to begin.")
        self.selected = None
        self.photos = []
        self.pending = None
        bar = ttk.Frame(root, padding=7)
        bar.pack(fill="x")
        for label, command in (("Game folder...", self.folder), ("Open area...", self.open_area),
                               ("New from...", self.new), ("Open JSON...", self.load),
                               ("Save", self.save), ("Save as...", lambda: self.save(True)),
                               ("Undo", self.undo), ("Doorway...", self.door)):
            ttk.Button(bar, text=label, command=command, width=-7,
                       style="Save.TButton" if label == "Save" else "TButton").pack(side="left", padx=3)
        ttk.Label(root, textvariable=self.status, anchor="w", padding=5).pack(side="bottom", fill="x")
        panel = ttk.Frame(root, padding=(8, 0, 8, 4), width=264)
        panel.pack(side="left", fill="y")
        panel.pack_propagate(False)
        self.heading = ttk.Label(panel, style="Title.TLabel")
        self.heading.pack(anchor="w", pady=5)
        view = ttk.Frame(panel)
        view.pack(fill="x")
        for label, var in (("Grid", self.grid), ("Blocking", self.blocks)):
            ttk.Checkbutton(view, text=label, variable=var, command=self.draw).pack(side="left", padx=4)
        self.meta = ttk.Frame(panel)
        self.meta.pack(fill="x")
        self.name = ttk.Button(self.meta, text="Rename...", command=self.rename)
        self.palette = ttk.Button(self.meta, text="Palette...", command=self.colour)
        modes = ttk.Combobox(panel, values=MODES, state="readonly", textvariable=self.mode)
        modes.pack(fill="x", pady=6)
        modes.bind("<<ComboboxSelected>>", self.tools)
        self.controls = ttk.Frame(panel)
        self.controls.pack(fill="x")
        self.help = ttk.Label(panel, wraplength=232)
        self.help.pack(fill="x", pady=6)
        self.listing = self.scroller(panel, False)
        self.listing.bind("<Button-1>", self.choose)
        self.map = self.scroller(root, True)
        self.map.bind("<Button-1>", self.press)
        self.map.bind("<B1-Motion>", self.drag)
        self.map.bind("<ButtonRelease-1>", self.release)
        self.map.bind("<Motion>", self.hover)
        self.map.bind("<Button-3>", self.pick)
        self.map.bind("<Button-2>", lambda e: self.map.scan_mark(e.x, e.y))
        self.map.bind("<B2-Motion>", lambda e: self.map.scan_dragto(e.x, e.y, gain=1))
        root.bind("<Control-z>", lambda e: self.undo())
        root.bind("<Control-s>", lambda e: self.save())
        root.protocol("WM_DELETE_WINDOW", lambda: self.discard() and root.destroy())

    @staticmethod
    def scroller(parent, horizontal):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        canvas = tk.Canvas(frame, bg="#20262c", highlightthickness=0, width=1, height=1)
        y = ttk.Scrollbar(frame, command=canvas.yview)
        y.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=y.set, yscrollincrement=16)
        if horizontal:
            x = ttk.Scrollbar(frame, orient="horizontal", command=canvas.xview)
            x.pack(side="bottom", fill="x")
            canvas.configure(xscrollcommand=x.set)
        canvas.pack(fill="both", expand=True)
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-3 if e.delta > 0 else 3, "units"))
        for button, amount in ((4, -3), (5, 3)):
            canvas.bind(f"<Button-{button}>", lambda e, a=amount: canvas.yview_scroll(a, "units"))
        return canvas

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
        except ERRORS as e:
            messagebox.showerror("Cannot open game", str(e))

    def start(self, stock, layout, path=None):
        stock.build(layout)
        if "door" in layout:
            areas.doorway(dict(stock.scripts), layout)
        stock.objects  # Load before replacing the current document.
        self.stock, self.layout, self.path = stock, layout, path
        self.saved = copy.deepcopy(layout) if path or layout["area"] == layout["source"] else None
        self.history.clear()
        self.selected = None
        self.donor.set(str(layout["source"]))
        self.mode.set(MODES[0])
        self.status.set("Drag to paint. Right-click to sample. Middle-drag to pan.")
        for button in (self.name, self.palette):
            if stock.game == "wotr":
                button.pack(side="left", pady=5)
            else:
                button.pack_forget()
        self.map.xview_moveto(0)
        self.map.yview_moveto(0)
        self.draw()
        self.tools()

    def numbers(self):
        return sorted(n for n in areas.SLOTS[self.stock.game] - areas.FREE[self.stock.game]
                      if self.stock.filename(n) in self.stock.files)

    def open_area(self, new=False):
        if not self.stock or not self.discard():
            return
        numbers = self.numbers()
        src = simpledialog.askinteger("Stock area", "Source area (decimal)\n" + ", ".join(map(str, numbers)),
                                      initialvalue=self.layout["source"])
        if src is None:
            return
        if src not in numbers:
            return messagebox.showerror("Unknown area", "Choose one of the listed areas.")
        dst = src
        if new:
            free = sorted(areas.FREE[self.stock.game])
            dst = simpledialog.askinteger("New area", "Free slots\n" + ", ".join(map(str, free)),
                                          initialvalue=free[0])
            if dst is None:
                return
            if dst not in free:
                return messagebox.showerror("Unknown slot", "Choose one of the listed slots.")
        self.start(self.stock, dict(game=self.stock.game, source=src, area=dst, version=1))

    def new(self):
        self.open_area(True)

    def load(self):
        if not self.stock or not self.discard():
            return
        path = filedialog.askopenfilename(filetypes=[("Area layout", "*.json")])
        if path:
            try:
                self.start(self.stock, json.loads(Path(path).read_text(encoding="utf-8")), Path(path))
            except ERRORS as e:
                messagebox.showerror("Cannot open layout", str(e))

    def save(self, choose=False):
        if not self.layout:
            return
        try:
            self.stock.build(self.layout)
            if "door" in self.layout:
                areas.doorway(dict(self.stock.scripts), self.layout)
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
            if path.suffix.lower() != ".json":
                raise ValueError("Save a .json layout")
            gff.write_atomic(str(path), (json.dumps(self.layout, separators=(",", ":")) + "\n").encode())
            self.saved, self.path = copy.deepcopy(self.layout), path
            self.status.set(f"Saved {path}")
        except ERRORS as e:
            messagebox.showerror("Cannot save layout", str(e))

    def draw(self):
        if not self.layout:
            return
        self.region, extra = self.stock.build(self.layout)
        n = self.layout["area"]
        # In SL the builder has already resolved every palette and wall.
        # Falling back to GPLDATA would show the free slot's old pictures.
        self.files = art.Files(chunks=[self.region, extra, self.stock.objects])
        self.pal = self.files.get("PAL ", n)
        self.placed = list(OBJECT.iter_unpack(self.region["ETAB", n]))
        self.photo = ImageTk.PhotoImage(art.render(self.files, self.blocks.get(), self.grid.get()))
        self.map.delete("all")
        self.map.create_image(0, 0, anchor="nw", image=self.photo)
        self.map.configure(scrollregion=(0, 0, art.W, art.H))
        name = self.region.get(("RNME", n), b"").rstrip(b"\0").decode("cp437")
        self.heading.configure(text=f"{self.stock.game.upper()}   {n}   {name}")
        self.root.title(f"Dark Sun  -  {self.stock.filename(n)}   |   From area {self.layout['source']}")
        if "door" in self.layout:
            x, y, w, h = self.layout["door"]["inside"]
            self.map.create_rectangle(x*SQ, y*SQ, (x+w)*SQ, (y+h)*SQ, outline="#63ffc7", width=2)
        if self.selected is not None:
            self.select(self.selected)

    def before(self):
        self.history.append(copy.deepcopy(self.layout))
        self.history = self.history[-40:]

    def undo(self):
        if self.history:
            self.selected = None
            self.layout = self.history.pop()
            self.draw()
            self.catalogue()

    def commit(self):
        try:
            self.draw()
            return True
        except ERRORS as e:
            self.undo()
            messagebox.showerror("Cannot make this change", str(e))
            return False

    def rename(self):
        name = simpledialog.askstring("Area name", "Name (up to 15 characters)",
                                      initialvalue=self.files.get("RNME", self.layout["area"]).rstrip(b"\0").decode("cp437"))
        if name is not None:
            self.before()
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
        window = tk.Toplevel(self.root)
        window.title("Choose a colour to edit")
        box = tk.Canvas(window, width=384, height=384, highlightthickness=0)
        box.pack()
        colors = ["#%02x%02x%02x" % c for c in struct.iter_unpack("BBB", art.colours(self.pal))]
        for i, colour in enumerate(colors):
            x, y = i % 16 * 24, i // 16 * 24
            box.create_rectangle(x, y, x+24, y+24, fill=colour)
        box.bind("<Button-1>", edit)
        window.grab_set()

    def door(self):
        if not self.layout:
            return
        fields = {"from": "Neighbour area", "outside": "Door there (x y width height)",
                  "enter": "Arrival here (x y)", "inside": "Door here (x y width height)",
                  "leave": "Arrival there (x y)"}
        values = self.layout.get("door", {"from": self.layout["source"]})
        window = tk.Toplevel(self.root)
        window.title("Two-way doorway")
        inputs = {}
        for i, (key, label) in enumerate(fields.items()):
            ttk.Label(window, text=label).grid(row=i, column=0, padx=8, pady=6, sticky="w")
            widget = inputs[key] = ttk.Entry(window)
            widget.grid(row=i, column=1, padx=8)
            value = values.get(key, [])
            widget.insert(0, str(value) if key == "from" else " ".join(map(str, value)))

        def apply(remove=False):
            if remove:
                self.before()
                self.layout.pop("door", None)
            else:
                try:
                    door = {k: list(map(int, v.get().split())) for k, v in inputs.items()}
                    door["from"], = door["from"]
                    areas.doorway(dict(self.stock.scripts), dict(self.layout, door=door))
                except ERRORS as e:
                    return messagebox.showerror("Check the doorway", str(e), parent=window)
                self.before()
                self.layout["door"] = door
            window.destroy()
            self.commit()
        ttk.Button(window, text="Remove", command=lambda: apply(True)).grid(row=5, column=0, pady=8)
        ttk.Button(window, text="Apply", command=apply).grid(row=5, column=1)
        window.grab_set()

    def tools(self, event=None):
        if not self.stock:
            return
        for widget in self.controls.winfo_children():
            widget.destroy()
        mode = self.mode.get()
        self.selected = None
        self.map.delete("selected")
        self.brush.set("0")
        if mode == "Ground" or mode == "Blocking" and self.stock.game == "sl":
            row = ttk.Frame(self.controls)
            row.pack(fill="x")
            ttk.Label(row, text="Art from area ").pack(side="left")
            values = self.numbers() if mode == "Ground" else sorted(areas.SLOTS["sl"])
            if int(self.donor.get()) not in values:
                self.donor.set(str(self.layout["source"]))
            donor = ttk.Combobox(row, textvariable=self.donor, values=values, width=6, state="readonly")
            donor.pack(side="left")
            donor.bind("<<ComboboxSelected>>", lambda e: self.catalogue())
        if mode == "Objects":
            row = ttk.Frame(self.controls)
            row.pack()
            for label, action in (("Mirror", self.mirror), ("Delete", self.delete), ("Edit...", self.properties)):
                ttk.Button(row, text=label, width=7, command=action).pack(side="left")
            self.help.configure(text="Click an object to select. Drag to move. Choose a picture and click to place.")
            self.page = tk.IntVar(value=1)
            row = ttk.Frame(self.controls)
            row.pack()
            ttk.Button(row, text="Prev", width=4, command=lambda: self.catalogue(-1)).pack(side="left")
            self.paging = ttk.Label(row)
            self.paging.pack(side="left", padx=5)
            ttk.Button(row, text="Next", width=4, command=lambda: self.catalogue(1)).pack(side="left")
        elif mode == "Blocking":
            self.blocks.set(True)
            self.draw()
            self.help.configure(text="0 open / 64 object / 192 blocked. Type a byte or choose below. Right-click samples.")
        else:
            self.help.configure(text="Drag to paint. Right-click a square to sample its tile. Middle-drag to pan.")
        row = ttk.Frame(self.controls)
        row.pack(fill="x", pady=5)
        ttk.Label(row, text={"Ground": "Tile", "Blocking": "Grid byte", "Objects": "Object"}[mode]).pack(side="left")
        ttk.Entry(row, textvariable=self.brush, width=8).pack(side="left", padx=5)
        if mode == "Objects":
            ttk.Button(row, text="Find", width=6, command=self.find).pack(side="left")
        self.catalogue()

    def find(self):
        try:
            self.page.set(self.ids.index(abs(int(self.brush.get()))) // 48 + 1)
            self.catalogue()
        except ValueError:
            messagebox.showinfo("Objects", "No object with this number.")

    def catalogue(self, step=0):
        self.listing.delete("all")
        self.listing.yview_moveto(0)
        self.photos.clear()
        self.items = []
        self.wall = None
        mode = self.mode.get()
        donor = int(self.donor.get())
        if mode == "Objects":
            self.ids = sorted(n for k, n in self.stock.objects if k == "OJFF")
            pages = (len(self.ids) + 47) // 48
            self.page.set(max(1, min(pages, self.page.get() + step)))
            self.paging.configure(text=f"{self.page.get()} / {pages}")
            start = (self.page.get() - 1) * 48
            self.items = self.ids[start:start + 48]
        elif mode == "Ground":
            tiles = self.stock.region(donor)
            self.items = sorted(n for k, n in tiles if k == "TILE")
            self.brush.set(str(self.items[0]))
        else:
            self.items = [0, 64, 128, 192] if self.stock.game == "wotr" else [0, 64, 192]
            self.items += [192 + w for w in range(1, 32) if ("WALL", donor*100+w-1) in self.stock.scripts]
        self.columns = 4 if mode == "Ground" else 3
        width = 216 // self.columns
        self.row_height = height = 60 if mode == "Ground" else 85
        for i, n in enumerate(self.items):
            x, y = i % self.columns * width + width//2, i // self.columns * height
            frame = None
            if mode == "Objects":
                try:
                    frame = art.object_frame(self.files, n)[2]
                except KeyError:
                    pass  # Some OJFFs have no map picture.
            elif mode == "Ground":
                frame = art.first_frame(tiles["TILE", n])
            elif n > 192:
                frame = art.first_frame(self.stock.scripts["WALL", donor*100+n-193])
            if frame:
                img = art.picture(frame, self.pal)
                if mode == "Ground":
                    img = img.resize((32, 32), Image.Resampling.NEAREST)
                img.thumbnail((width-4, height-22))
                photo = ImageTk.PhotoImage(img)
                self.photos.append(photo)
                self.listing.create_image(x, y + (height-20)//2, image=photo)
            else:
                label = {0: "Open", 64: "Object", 128: "Edge", 192: "Block"}.get(n, "-") if mode == "Blocking" else "-"
                self.listing.create_text(x, y+31, text=label, fill="#b6c6d2")
            self.listing.create_text(x, y+height-12, text=str(n), fill="white")
        self.listing.configure(scrollregion=(0, 0, 216, height*((len(self.items)+self.columns-1)//self.columns)))

    def choose(self, event):
        if not self.layout:
            return
        width = 216 // self.columns
        col = event.x // width
        row = int(self.listing.canvasy(event.y)) // self.row_height
        index = row * self.columns + col
        if col >= self.columns or not 0 <= index < len(self.items):
            return
        value = self.items[index]
        self.brush.set(str(value))
        self.wall = value if self.mode.get() == "Blocking" and value > 192 else None
        self.select(None)
        self.listing.delete("focus")
        self.listing.create_rectangle(col*width+1, row*self.row_height+1, (col+1)*width-1,
                                      (row+1)*self.row_height-1, outline="#69ddc8", tags="focus")

    def point(self, event):
        return int(self.map.canvasx(event.x)), int(self.map.canvasy(event.y))

    def hover(self, event):
        if not self.layout:
            return
        x, y = self.point(event)
        if 0 <= x < art.W and 0 <= y < art.H:
            i = areas.square(x//SQ, y//SQ)
            n = self.layout["area"]
            tile = self.region[self.stock.ground, n][i]
            block = self.region["GMAP", n][i]
            self.status.set(f"Square {x//SQ}, {y//SQ}     Pixel {x}, {y}     Tile {tile}     GMAP {block}")

    def nearest(self, x, y):
        candidates = []
        for i, (ox, oy, z, flags, n) in enumerate(self.placed):
            distance = (ox-x)**2 + (oy-y)**2
            if distance <= 64:
                candidates.append((distance, i))
                continue
            try:
                dx, dy, frame = art.object_frame(self.files, n)
            except KeyError:
                continue
            u, v = x-ox+dx, y-oy+dy+z
            if flags & 128:
                u = frame.w - 1 - u
            if 0 <= u < frame.w and 0 <= v < frame.h and frame.mask.getpixel((u, v)):
                candidates.append((distance, i))
        return min(candidates)[1] if candidates else None

    def pick(self, event):
        if not self.layout:
            return
        x, y = self.point(event)
        if not (0 <= x < art.W and 0 <= y < art.H):
            return
        n = self.layout["area"]
        col, row = x//SQ, y//SQ
        i = areas.square(col, row)
        if self.mode.get() == "Ground":
            source, tile = self.layout["source"], self.region[self.stock.ground, n][i]
            for a, b, donor, t in self.layout.get("tiles", []):
                if (col, row) == (a, b):
                    source, tile = donor, t
            self.donor.set(str(source))
            self.catalogue()
            self.brush.set(str(tile))
        elif self.mode.get() == "Blocking":
            self.wall = None
            self.brush.set(str(self.region["GMAP", n][i]))
        else:
            self.select(self.nearest(x, y))

    def select(self, index):
        self.selected = index
        self.map.delete("selected")
        if index is not None:
            x, y, z, flags, obj = self.placed[index]
            self.brush.set(str(abs(obj)))
            self.status.set(f"Object {obj} at {x}, {y}     Height {z}     Flags {flags:#04x}")
            self.map.create_oval(x-7, y-7, x+7, y+7, outline="cyan", width=2, tags="selected")

    def press(self, event):
        if not self.layout:
            return
        x, y = self.point(event)
        if not (0 <= x < art.W and 0 <= y < art.H):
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
                if self.stock.game == "sl":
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
        self.drag(event)

    def drag(self, event):
        if self.pending is None:
            return
        x, y = self.point(event)
        if not (0 <= x < art.W and 0 <= y < art.H):
            return
        if self.mode.get() == "Objects":
            self.map.delete("preview")
            self.map.create_line(*self.pending, x, y, fill="cyan", width=2, tags="preview")
            return
        try:
            value = areas.number(int(self.brush.get()), 0, 255)
        except ValueError as e:
            self.pending = None
            self.undo()
            return messagebox.showerror("Brush", str(e))
        donor = int(self.donor.get())
        x0, y0 = self.pending
        steps = max(abs(x-x0), abs(y-y0)) // 8 + 1
        for i in range(1, steps+1):
            a, b = (x0+(x-x0)*i//steps)//SQ, (y0+(y-y0)*i//steps)//SQ
            if self.mode.get() == "Ground":
                change(self.layout.setdefault("tiles", []), [a, b], donor, value)
            else:
                change(self.layout.setdefault("grid", []), [a, b], value)
                if self.wall == value:
                    w = value & 31
                    change(self.layout.setdefault("walls", []), [w], donor, w)
            self.map.create_rectangle(a*SQ, b*SQ, a*SQ+15, b*SQ+15, outline="#68ffc6", tags="preview")
        self.pending = x, y

    def release(self, event):
        if self.pending is None:
            return
        x0, y0 = self.pending
        self.pending = None
        self.map.delete("preview")
        if self.mode.get() != "Objects":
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
        edits = self.layout.setdefault("objects", [])
        src = self.layout["source"]
        items = {i: obj for i, obj in enumerate(OBJECT.iter_unpack(self.stock.region(src)["ETAB", src]))}
        for i, (key, value) in enumerate(edits):
            if value is None:
                items.pop(key)
            else:
                items[key if key is not None else -1-i] = value
        keys = list(items)
        if src != self.layout["area"]:
            keys.sort(key=lambda k: items[k][1])
        key = keys[self.selected]
        if key >= 0:
            change(edits, [key], record)
        elif record is None:
            del edits[-1-key]
        else:
            edits[-1-key][1] = record
        self.selected = None
        if self.commit() and record:
            self.select(self.nearest(*record[:2]))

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
        line = simpledialog.askstring("Placement", "Pixel x, y, height, flags, signed object number",
                                      initialvalue=" ".join(map(str, obj)))
        if line is not None:
            try:
                self.replace(list(map(int, line.split())))
            except ValueError:
                messagebox.showerror("Placement", "Use five numbers separated by spaces.")


if __name__ == "__main__":
    window = tk.Tk()
    editor = Editor(window)
    window.after_idle(lambda: editor.folder(sys.argv[1] if len(sys.argv) > 1 else None))
    window.mainloop()
