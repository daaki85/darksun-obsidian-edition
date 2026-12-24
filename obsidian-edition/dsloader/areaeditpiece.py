"""The editor's Copy a piece: choose part of one of the games' own maps, carry it on the pointer and
click to set it down (areapiece). It goes in as ordinary edits, and Undo takes it out again."""
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from . import areaeditmaps, areapiece, regionmap as art
from .areas import COLS, ROWS, SQ
from .editormenu import AMBER, GOLD, NIGHT, WELL

MARK, OUT = "#68ffc6", "#100e23"
HELP = "Drag a box round the piece. Then click single squares to leave them out or put them back."


class Carried:
    """What the pointer holds: the piece and its picture, clear where squares were left out."""
    def __init__(self, piece, picture):
        self.piece = piece
        x, y, w, h = piece.rect
        self.image = picture.crop((x*SQ, y*SQ, (x+w)*SQ, (y+h)*SQ)).convert("RGBA")
        clear = Image.new("RGBA", (SQ, SQ))
        for col in range(w):
            for row in range(h):
                if (col, row) not in piece.ground:
                    self.image.paste(clear, (col*SQ, row*SQ))
        self.image.putalpha(self.image.getchannel("A").point(lambda a: a * 3 // 4))
        self.zoom = None

    def photo(self, zoom):
        if self.zoom != zoom:
            size = self.image.width*zoom, self.image.height*zoom
            self.shown, self.zoom = ImageTk.PhotoImage(self.image.resize(size, Image.Resampling.NEAREST)), zoom
        return self.shown


class Pieces:
    def __init__(self, editor):
        self.editor = editor
        self.carried = None
        self.last = None  # the area chosen last, negative for the other game's

    # ---- on the map ----
    def carry(self, carried):
        self.carried = carried
        self.hint()

    def drop(self):
        self.carried = None
        self.editor.map.delete("carried")
        self.editor.hint()

    def hint(self):
        self.editor.ask("Click to set the piece down. Each click sets down another. Escape when done.")

    def corner(self, x, y):
        """The square of the piece's corner with the pointer at its middle."""
        _, _, w, h = self.carried.piece.rect
        return x//SQ - w//2, y//SQ - h//2

    def hover(self, x, y):
        col, row = self.corner(x, y)
        canvas, z = self.editor.map, self.editor.zoom
        canvas.delete("carried")
        canvas.create_image(col*SQ*z, row*SQ*z, anchor="nw", image=self.carried.photo(z), tags="carried")
        self.editor.status.set(f"Corner at {col}, {row}     Click to set down. Escape when done.")

    def press(self, x, y, errors):
        editor = self.editor
        try:
            put = areapiece.place(editor.stock, editor.layout, self.carried.piece, *self.corner(x, y))
        except errors as error:
            messagebox.showerror("Copy a piece", str(error))
            return
        editor.before()
        editor.layout = put.layout
        if not editor.commit():
            return
        if editor.mode.get() == "Ground":
            editor.catalogue()
        told = [f"Set down. {len(put.tiles)} new tile pictures, room for {put.left} more", *put.notes]
        editor.status.set(".   ".join(told))

    # ---- choosing ----
    def choose(self, errors):
        """The window that shows the games' own maps."""
        editor, menu = self.editor, self.editor.menu
        window, panel = menu.dialog(editor.root, "Copy a piece")
        window.resizable(True, True)
        bar = tk.Frame(panel, bg=NIGHT)
        bar.pack(fill="x", pady=(0, 6))
        width = min(art.W, window.winfo_screenwidth() - 160)
        height = min(art.H, menu.available_height(window) - 220)
        frame = tk.Frame(panel, bg=WELL)
        frame.pack()
        canvas = tk.Canvas(frame, bg=WELL, highlightthickness=0, width=width, height=height,
                           scrollregion=(0, 0, art.W, art.H), xscrollincrement=SQ, yscrollincrement=SQ)
        down = ttk.Scrollbar(frame, command=canvas.yview)
        across = ttk.Scrollbar(frame, orient="horizontal", command=canvas.xview)
        canvas.configure(xscrollcommand=across.set, yscrollcommand=down.set)
        canvas.grid(row=0, column=0)
        down.grid(row=0, column=1, sticky="ns")
        across.grid(row=1, column=0, sticky="ew")
        window.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-4 if e.delta > 0 else 4, "units"))
        if editor.x11:
            window.bind("<Button-4>", lambda e: canvas.yview_scroll(-4, "units"))
            window.bind("<Button-5>", lambda e: canvas.yview_scroll(4, "units"))
        note = menu.label(panel, HELP, GOLD)
        note.pack(pady=6)
        state = {"area": None, "piece": None, "whole": None, "from": None, "trim": True}

        def show(area):
            try:
                state["picture"] = areapiece.pictured(editor.stock, area)
            except errors as error:
                messagebox.showerror("Copy a piece", str(error), parent=window)
                return
            self.last = state["area"] = area
            state["piece"] = state["whole"] = None
            menu.caption(note, HELP, GOLD)  # (what was marked on the map before no longer is)
            window.photo = ImageTk.PhotoImage(state["picture"])
            canvas.delete("all")
            canvas.create_image(0, 0, anchor="nw", image=window.photo)
            controls()

        def switch():
            if state["area"] > 0 and not editor.other_game():
                return
            foreign = state["area"] > 0
            numbers = editor.numbers(editor.stock.other if foreign else editor.stock)
            show(-numbers[0] if foreign else numbers[0])

        def surroundings():
            state["trim"] = not state["trim"]
            if state["whole"]:
                state["piece"] = state["whole"].trimmed() if state["trim"] else state["whole"]
                mark()
            controls()

        def controls():
            for child in bar.winfo_children():
                child.destroy()
            foreign = state["area"] < 0
            source = editor.stock.other if foreign else editor.stock
            title = "Wake of the Ravager" if source.game == "wotr" else "Shattered Lands"
            menu.button(bar, title, lambda: guarded(switch), width=230).pack(side="left", padx=4)
            menu.label(bar, "Area").pack(side="left", padx=(10, 6))
            pick = ttk.Combobox(bar, values=editor.map_labels(source), width=22, state="readonly", font=("Helvetica", -16))
            pick.set(areaeditmaps.label(source.game, abs(state["area"])))
            pick.pack(side="left")
            pick.bind("<<ComboboxSelected>>", lambda e: show(areaeditmaps.number(pick.get()) * (-1 if foreign else 1)))
            menu.button(bar, "Leave out the ground round it", surroundings, active=state["trim"]).pack(side="left", padx=10)
            menu.button(bar, "Cancel", window.destroy).pack(side="right", padx=4)
            menu.button(bar, "Take it", take, active=state["piece"] is not None).pack(side="right", padx=4)

        def guarded(action):
            try:
                action()
            except errors as error:
                messagebox.showerror("Copy a piece", str(error), parent=window)

        def square(event):
            col, row = int(canvas.canvasx(event.x))//SQ, int(canvas.canvasy(event.y))//SQ
            return max(0, min(COLS-1, col)), max(0, min(ROWS-1, row))

        def press(event):
            state["from"] = square(event)

        def box(event):
            (a, b), (c, d) = state["from"], square(event)
            return min(a, c), min(b, d), abs(a-c) + 1, abs(b-d) + 1

        def drag(event):
            if state["from"] is None:
                return
            x, y, w, h = box(event)
            canvas.delete("box")
            if (w, h) != (1, 1):
                canvas.create_rectangle(x*SQ, y*SQ, (x+w)*SQ, (y+h)*SQ, outline=MARK, width=2, tags="box")

        def release(event):
            if state["from"] is None:
                return
            rect = box(event)
            state["from"] = None
            canvas.delete("box")
            if rect[2:] == (1, 1):
                toggle(rect[:2])
            else:
                state["whole"] = areapiece.lift(editor.stock, state["area"], rect)
                state["piece"] = state["whole"].trimmed() if state["trim"] else state["whole"]
            mark()
            controls()

        def toggle(at):
            whole = state["whole"]
            if not whole:
                return
            pos = at[0] - whole.rect[0], at[1] - whole.rect[1]
            if pos in whole.ground:
                state["piece"] = whole.toggled(state["piece"], pos)

        def mark():
            canvas.delete("mark")
            piece = state["piece"]
            if not piece:
                return
            x, y, w, h = piece.rect
            for col in range(w):
                for row in range(h):
                    if (col, row) not in piece.ground:
                        canvas.create_rectangle((x+col)*SQ, (y+row)*SQ, (x+col+1)*SQ, (y+row+1)*SQ, fill=OUT,
                                                outline="", stipple="gray50", tags="mark")
            canvas.create_rectangle(x*SQ, y*SQ, (x+w)*SQ, (y+h)*SQ, outline=MARK, width=2, tags="mark")
            text = f"{len(piece.ground)} squares and {len(piece.things)} pieces of scenery"
            if piece.left_out:
                text += f".  Staying behind: {piece.left_out} (people, chests, loose items)"
            menu.caption(note, text, AMBER)

        def take():
            if not state["piece"] or not state["piece"].ground:
                menu.caption(note, HELP, GOLD)
                return
            window.destroy()
            self.carry(Carried(state["piece"], state["picture"]))
        canvas.bind("<Button-1>", press)
        canvas.bind("<B1-Motion>", drag)
        canvas.bind("<ButtonRelease-1>", release)
        window.bind("<Return>", lambda e: take())
        show(self.last or editor.layout["source"])
        window.canvas, window.take = canvas, take
        menu.show(window)
        return window
