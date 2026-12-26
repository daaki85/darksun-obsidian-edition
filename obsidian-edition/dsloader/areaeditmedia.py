"""The area editor's choosers for a talk's face, a script's sound and a map's music."""
import os
import struct
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from . import areamusic, areasounds, art, gff, isles, speakers, ssiart, wotrart
from .editormenu import GOLD, INK, NIGHT, WELL

COLUMNS = 6
CELL = 130, 118  # a face's square, its name under it
ERRORS = (OSError, ValueError, KeyError, IndexError, struct.error, gff.GffError)


def face_rows(stock):
    """[(what a layout calls it, who it is, picture chunk)]: the mod's own faces, then the game's."""
    rows = []
    for name in isles.FACES:
        chunks = dict(stock.scripts)
        rows.append((name, name.replace("-", " ").capitalize(), chunks["PORT", isles.portrait(stock, chunks, name)]))
    first = speakers.RAV_PORTRAITS if stock.game == "wotr" else 0
    for n in sorted(n for kind, n in stock.scripts if kind == "PORT"):
        who = speakers.named(first + n) or speakers.shared(first + n)
        rows.append((n, who or ("Never used" if n in ssiart.FACES[stock.game] else "Unknown"), stock.scripts["PORT", n]))
    return rows


def face_picture(stock, chunk):
    wake = stock.game == "wotr"
    palette = stock.resources[art.SEQUEL_PORTRAIT_PALETTE] if wake else stock.scripts["PAL ", art.PORTRAIT_PALETTE]
    colours = art.palette_colours(palette)
    rows = wotrart.decode_plnr(chunk) if wake else art.decode_frame(chunk)[2]
    image = Image.new("RGBA", (len(rows[0]), len(rows)))
    image.putdata([(0, 0, 0, 0) if i is None else (*colours[i], 255) for row in rows for i in row])
    return image if wake else image.resize((image.width * 2, image.height * 2), Image.Resampling.NEAREST)


def faces(page, choose):
    """Every face there is, with who speaks with it. A click gives CHOOSE its name or number."""
    window, body = page.menu.dialog(page.window, "Talk face")
    search = page.menu.entry(body, 24)
    search.pack(pady=(0, 4))
    frame = tk.Frame(body, bg=WELL)
    frame.pack()
    board = tk.Canvas(frame, bg=WELL, width=COLUMNS * CELL[0], height=4 * CELL[1], highlightthickness=0)
    scroll = ttk.Scrollbar(frame, command=board.yview)
    board.configure(yscrollcommand=scroll.set, yscrollincrement=CELL[1] // 4)
    board.pack(side="left")
    scroll.pack(side="left", fill="y")
    rows, window.photos, shown = face_rows(page.stock), {}, []

    def find(event=None):
        needle = search.get().strip().lower()
        shown[:] = [row for row in rows if needle in f"{row[0]} {row[1]}".lower()]
        board.delete("all")
        for i, (name, who, chunk) in enumerate(shown):
            x, y = i % COLUMNS * CELL[0] + CELL[0] // 2, i // COLUMNS * CELL[1]
            if name not in window.photos:
                window.photos[name] = ImageTk.PhotoImage(face_picture(page.stock, chunk))
            board.create_image(x, y + 42, image=window.photos[name])
            board.create_text(x, y + 82, text=who, fill=INK, width=CELL[0] - 8, anchor="n", justify="center",
                              font=("Helvetica", -13))
            if isinstance(name, int):
                board.create_text(x - CELL[0] // 2 + 6, y + 4, text=name, fill=GOLD, anchor="nw", font=("Helvetica", -12))
        board.configure(scrollregion=(0, 0, COLUMNS * CELL[0], (len(shown) + COLUMNS - 1) // COLUMNS * CELL[1]))
        board.yview_moveto(0)

    def pick(event):
        i = int(board.canvasy(event.y)) // CELL[1] * COLUMNS + int(event.x) // CELL[0]
        if event.x < COLUMNS * CELL[0] and i < len(shown):
            choose(str(shown[i][0]))
            window.destroy()
    search.bind("<KeyRelease>", find)
    board.bind("<Button-1>", pick)
    board.bind("<MouseWheel>", lambda e: board.yview_scroll(-2 if e.delta > 0 else 2, "units"))
    board.bind("<Button-4>", lambda e: board.yview_scroll(-2, "units"))
    board.bind("<Button-5>", lambda e: board.yview_scroll(2, "units"))
    find()
    page.menu.show(window)


def sound_rows(stock):
    """[(number, seconds, where it is heard, sound file)]"""
    heard = areasounds.heard(stock)
    return [(n, areasounds.seconds(chunk), ", ".join(heard.get(n, ["In no script or spell"])), chunk)
            for n, chunk in sorted(areasounds.recorded(stock).items())]


def sounds(page, choose):
    """Every sound there is, with where the game plays it. CHOOSE is given the number picked."""
    window, body = page.menu.dialog(page.window, "Sounds")
    search = page.menu.entry(body, 24)
    search.pack(pady=(0, 4))
    frame = tk.Frame(body, bg=NIGHT)
    frame.pack()
    ttk.Style(frame).configure("Sounds.Treeview", rowheight=22, background=WELL, fieldbackground=WELL, foreground=INK,
                               font=("Helvetica", -14))
    table = ttk.Treeview(frame, columns=("length", "heard"), height=16, selectmode="browse", style="Sounds.Treeview")
    for column, title, width in (("#0", "Sound", 70), ("length", "Seconds", 70), ("heard", "Where the game plays it", 560)):
        table.heading(column, text=title)
        table.column(column, width=width)
    scroll = ttk.Scrollbar(frame, command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    table.pack(side="left")
    scroll.pack(side="left", fill="y")
    rows, player = {row[0]: row for row in sound_rows(page.stock)}, areasounds.Player()

    def find(event=None):
        needle = search.get().strip().lower()
        table.delete(*table.get_children())
        for n, length, heard, _ in rows.values():
            if needle in f"{n} {heard}".lower():
                table.insert("", "end", iid=str(n), text=str(n), values=(f"{length:.1f}", heard))

    def play(event=None):
        if table.selection():
            try:
                player.play(rows[int(table.selection()[0])][-1])
            except ERRORS as error:
                messagebox.showerror("Cannot play the sound", str(error), parent=window)

    def add():
        if table.selection():
            choose(int(table.selection()[0]))
            window.destroy()
    bar = tk.Frame(body, bg=NIGHT)
    bar.pack(pady=(6, 0))
    for label, command in (("Play", play), ("Add to the script", add), ("Close", window.destroy)):
        page.menu.button(bar, label, command).pack(side="left", padx=3)
    search.bind("<KeyRelease>", find)
    table.bind("<Double-Button-1>", play)
    window.bind("<Destroy>", lambda e: e.widget is window and player.close(), add=True)
    find()
    page.menu.show(window)


def hear(path):
    """Open a track in this computer's own player. Python has none for its kind of file."""
    if sys.platform == "win32":
        os.startfile(path)  # type: ignore[attr-defined]
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(path)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def music(page):
    """The songs a map can play, on the page for the whole map. Returns what stores the choice."""
    data, stock, fields = page.data, page.stock, {}
    recordings = areamusic.recordings(stock)
    page.menu.label(page.body, "Music", GOLD).pack(pady=(10, 0))
    for key, title in zip(areamusic.KEYS, ("On the map", "In fights") if stock.game == "wotr" else ("Song",)):
        try:
            rows = areamusic.choices(stock, data, key)
        except ERRORS as error:
            page.menu.label(page.body, str(error)).pack()
            return lambda: None
        if data.get(key) not in [n for n, _ in rows]:  # (a track this computer's copy lacks: shown, and told of)
            rows.append((data[key], str(data[key])))
        bar = page.row()
        page.menu.label(bar, title).pack(side="left", padx=6)
        box = ttk.Combobox(bar, values=[words for _, words in rows], state="readonly", width=62)
        chosen = [n for n, _ in rows]
        box.current(chosen.index(data.get(key)))
        box.pack(side="left")
        fields[key] = box, chosen

        def play(box=box, chosen=chosen):
            track = chosen[box.current()]
            if track not in recordings:
                raise ValueError("Choose a track to hear it" if track is None else f"No sound file for track {track}")
            hear(recordings[track])
        if recordings:
            page.button(bar, "Hear it", lambda play=play: page.attempt(play))

    def store():
        wanted = {key: chosen[box.current()] for key, (box, chosen) in fields.items()}
        areamusic.settings(stock, {**data, **wanted})
        for key, n in wanted.items():
            if n is None:
                data.pop(key, None)
            else:
                data[key] = n
    return store
