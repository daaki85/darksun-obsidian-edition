"""The area editor's item list: every item with its picture, the games' own, the mod's and other maps'."""
import struct
import tkinter as tk
from tkinter import messagebox, ttk
from typing import NamedTuple

from PIL import Image, ImageTk

from . import areaitems, areanames, dataitems, gff, regionmap as art
from .editormenu import AMBER, INK, NIGHT, WELL

SIZE = 26  # pixels a row
SLOT = 24  # the widest and tallest picture a pack or a loot window takes (Balk's Staff): a larger one shows garbled
ERRORS = (OSError, ValueError, KeyError, IndexError, struct.error, gff.GffError)


class Elsewhere(NamedTuple):
    """An item another map defines. Picking it copies its definition into the open map."""
    file: str
    key: str
    spec: dict


class Shown(list):
    """The items of the rows on show. One of another map's becomes the open map's own as it is taken from here."""

    def __init__(self, data):
        super().__init__()
        self.data = data

    def __getitem__(self, i):
        value = super().__getitem__(i)
        return {"item": areaitems.adopt(self.data, value.key, value.spec)} if isinstance(value, Elsewhere) else value


def fits(stock, n):
    """Whether item N's picture goes in an item slot. One that can't be read stays in the list."""
    try:
        picture = stock.objects["BMP ", struct.unpack_from("<H", stock.objects["OJFF", n], 12)[0]]
        return max(struct.unpack_from("<HH", picture, struct.unpack_from("<I", picture, 6)[0])) <= SLOT
    except (KeyError, struct.error):
        return True


class Items(ttk.Treeview):
    """Rows as a Tk list box has them, by their place (curselection)."""

    def __init__(self, page, parent, stock_only, local, pictures_only=False, slot=None):
        self.pictures_only, self.slot, self.slots = pictures_only, slot, {}
        self.page, self.stock = page, page.stock
        self.values, self.photos, self.due, self.sight = [], {}, {}, None
        self.shown = Shown(page.data)
        frame = tk.Frame(parent, bg=NIGHT)
        frame.pack(side="left")
        self.search = page.menu.entry(frame, 24)
        self.search.only_finds = True  # (nothing to keep: StoryDialog.typed)
        self.search.pack(pady=(0, 2))
        style = ttk.Style(frame)
        style.configure("Items.Treeview", rowheight=SIZE, background=WELL, fieldbackground=WELL, foreground=INK,
                        font=("Helvetica", -15))
        style.map("Items.Treeview", background=[("selected", AMBER)], foreground=[("selected", NIGHT)])
        table = tk.Frame(frame, bg=WELL)
        table.pack()
        super().__init__(table, columns="from", show="tree", height=9, selectmode="browse", style="Items.Treeview")
        self.column("#0", width=235)
        self.column("from", width=130)
        self.scroll = ttk.Scrollbar(table, command=self.yview)
        self.configure(yscrollcommand=self.scrolled)
        self.scroll.pack(side="right", fill="y")
        self.pack(side="left")
        self.note = page.menu.label(frame, " ")
        self.note.pack()
        self.include(self.stock)
        if not stock_only:
            self.values += [{"item": key} for key in page.data.get("items", {})]
            self.values += [Elsewhere(*row) for row in areaitems.elsewhere(self.stock.game, page.data)]
        if not local:
            try:
                other = self.stock.other
            except (OSError, ValueError):
                self.more = page.menu.button(frame, "Add " + self.stock.other_game.upper() + " items", self.ask_other)
                self.more.pack()
            else:
                self.include(other)
            if "made" in vars(self.stock):
                self.include_made()
            else:  # (some seconds the first time, so the window comes up before it)
                page.menu.caption(self.note, "Reading the mod's items...", INK)
                self.soon(self.include_made, 50)
        self.search.bind("<KeyRelease>", self.find)
        self.bind("<Configure>", lambda e: self.pictures())
        self.find()

    def soon(self, action, wait=1):
        """Do ACTION once in a moment, unless the list has gone by then."""
        if action.__name__ in self.due:
            self.after_cancel(self.due[action.__name__])
        self.due[action.__name__] = self.after(wait, action)

    def destroy(self):
        for call in self.due.values():
            self.after_cancel(call)
        super().destroy()

    def include(self, stock):
        for kind, n in stock.objects:
            if kind == "RDFF":
                records, _ = dataitems.records(stock.objects[kind, n])
                if records and records[0].kind == dataitems.ITEM and (
                        not self.pictures_only or fits(stock, n)):
                    self.values.append(n if stock is self.stock else {"game": stock.game, "object": n})

    def include_made(self):
        try:
            made, _ = self.stock.made
        except ERRORS as error:
            self.page.menu.caption(self.note, f"The mod's items can't be read ({error})", INK)
            return
        self.values += [{"made": label} for label in made]
        self.page.menu.caption(self.note, " ", INK)
        self.find()

    def ask_other(self):
        try:
            other = self.page.editor.other_game()
            if other:
                self.include(other)
                self.more.destroy()
                self.find()
        except self.page.errors as error:
            messagebox.showerror("Cannot open items", str(error), parent=self.page.window)

    def words(self, value):
        """An item's name and where it is from."""
        if isinstance(value, Elsewhere):
            return value.spec.get("name", value.key), value.file.rpartition(".")[0]
        where, _, name = self.page.item(value).partition("   ")
        return name, where

    def worn(self, value):
        """Whether VALUE goes in the slot asked for. One whose slot can't be read stays in the list."""
        if self.slot is None:
            return True
        key = repr(value)
        if key not in self.slots:
            try:
                self.slots[key] = self.slot_of(value)
            except (*ERRORS, TypeError):
                self.slots[key] = self.slot
        return self.slots[key] == self.slot

    def slot_of(self, value):
        """Its type's equipment class (areanames.SLOTS)."""
        if isinstance(value, dict) and "item" in value:
            value = Elsewhere("", value["item"], self.page.data["items"][value["item"]])
        if isinstance(value, Elsewhere):
            kind = value.spec.get("type")
            if kind:
                return areanames.type_slot(self.stock, areaitems.LOADER_TYPES[kind])
            return value.spec.get("slot", areanames.item_rules(self.stock, value.spec["base"])["slot"])
        if isinstance(value, dict) and "made" in value:
            return areanames.type_slot(self.stock, self.stock.made[0][value["made"]].kind)
        if isinstance(value, dict):
            return areanames.item_rules(self.stock.other, value["object"])["slot"]
        return areanames.item_rules(self.stock, value)["slot"]

    def find(self, event=None):
        needle = self.search.get().lower().strip()
        rows = sorted(((*self.words(v), v) for v in self.values if self.worn(v)), key=lambda row: row[0].casefold())
        rows = [row for row in rows if needle in f"{row[1]} {row[0]}".lower()]
        self.shown[:] = [value for *_, value in rows]
        self.delete(*self.get_children())
        for i, (name, where, _) in enumerate(rows):
            self.insert("", "end", iid=str(i), text=" " + name, values=(where,))
        self.soon(self.pictures)

    def curselection(self):
        return tuple(map(int, self.selection()))

    def scrolled(self, first, last):
        self.scroll.set(first, last)
        if (first, last) != self.sight:  # (a picture put in calls this too)
            self.sight = first, last
            self.soon(self.pictures)

    def pictures(self):
        """Draw the pictures of the rows in sight."""
        if not self.shown:
            return
        first = int(self.yview()[0] * len(self.shown))
        for i in range(first, min(len(self.shown), first + int(self.cget("height")) + 2)):
            value = list.__getitem__(self.shown, i)
            key = repr(value)
            if key not in self.photos:
                try:
                    self.photos[key] = ImageTk.PhotoImage(self.picture(value))
                except (*ERRORS, TypeError):
                    self.photos[key] = ""  # (one whose picture can't be read still has its name)
            self.item(str(i), image=self.photos[key])

    def picture(self, value):
        stock, colours = self.stock, None
        if isinstance(value, dict) and "item" in value:
            value = Elsewhere("", value["item"], self.page.data["items"][value["item"]])
        if isinstance(value, Elsewhere):
            value = value.spec.get("icon") or value.spec["base"]
            if value in areaitems.ICONS:
                chunk = areaitems.drawn(stock.game, value)
                return self.fitted(art.first_frame(chunk))
        if isinstance(value, dict) and "made" in value:
            made, objects = stock.made
            return self.fitted(art.object_frame(art.Files(chunks=[objects]), made[value["made"]].picture)[2])
        if isinstance(value, dict):
            stock, value = stock.other, value["object"]
            colours = stock.palette(1)
        return self.fitted(art.object_frame(art.Files(chunks=[stock.objects]), value)[2], colours)

    def fitted(self, frame, colours=None):
        image = art.picture(frame, colours or self.page.editor.pal)
        image = image.crop(image.getbbox())
        image.thumbnail((SIZE - 2, SIZE - 2), Image.Resampling.NEAREST)
        cell = Image.new("RGBA", (SIZE, SIZE))
        cell.paste(image, ((SIZE - image.width) // 2, (SIZE - image.height) // 2))
        return cell
