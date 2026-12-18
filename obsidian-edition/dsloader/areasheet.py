"""Editable fields in a placement's local RDFF. Keep unknown bytes and child records."""
import struct
from typing import NamedTuple

from . import game, ravager


class Field(NamedTuple):
    page: str
    sheet: bool
    offset: int
    fmt: str
    low: int
    high: int

    def address(self, rav):
        if not rav:
            return self.offset
        return (ravager.sheet_field if self.sheet else ravager.creature_field)(self.offset)


def fields():
    a, c, m = "Abilities", "Combat", "Magic"
    out = {
        "race": Field(a, True, 24, "B", 0, 255),
        "sex": Field(a, True, 25, "B", 0, 4),
        "alignment": Field(a, True, 26, "B", 0, 9),
        "xp": Field(a, True, 0, "I", 0, 2147483647),
        "award": Field(a, True, 4, "I", 0, 2147483647),
        "hp": Field(c, False, 0, "h", 1, 32767),
        "max hp": Field(c, True, 8, "h", 1, 32767),
        "rolled hp": Field(c, True, 10, "h", 1, 32767),
        "ac": Field(c, False, 26, "b", -20, 20),
        "base ac": Field(c, True, 39, "b", -20, 20),
        "move": Field(c, False, 27, "B", 0, 48),
        "side": Field(c, False, 29, "B", 0, 7),
        "thac0": Field(c, False, 31, "b", -20, 20),
        "footprint": Field(c, True, 61, "B", 0, 20),
        "attacks x2": Field(c, True, 42, "B", 0, 12),
        "psp": Field(m, False, 2, "H", 0, 32767),
        "max psp": Field(m, True, 12, "H", 0, 32767),
        "resistance": Field(m, True, 41, "B", 0, 100),
    }
    for i, name in enumerate(game.ABILITY_NAMES):
        out[name] = Field(a, False, 34+i, "B", 1, 25)
        out["base "+name] = Field(a, True, 27+i, "B", 1, 25)
    for i in range(3):
        for label, offset, limit in (("class", 33, 19), ("level", 36, 30), ("prior", 63, 30),
                                     ("halves", 43, 12), ("dice", 46, 20), ("sides", 49, 100),
                                     ("bonus", 52, 99)):
            signed = label == "bonus"
            out[f"{label} {i+1}"] = Field(a if label in ("class", "level", "prior") else c,
                                         True, offset+i, "b" if signed else "B", -99 if signed else 0, limit)
    for i, name in enumerate(("death", "wand", "petrify", "breath", "spell")):
        out["save "+name] = Field(m, True, 55+i, "b", -20, 30)
    return out


FIELDS = fields()


def read(records, rav):
    c, s = records[:2]
    if c.kind != 2 or s.kind != (3 if rav else 4):
        raise ValueError("This placement has no character sheet")
    at = 33 if rav else 40
    result = {"name": c.data[at:at+16].split(b"\0")[0].decode("cp437")}
    for name, f in FIELDS.items():
        result[name], = struct.unpack_from("<"+f.fmt, (s if f.sheet else c).data, f.address(rav))
    return result


def apply(records, rav, changes):
    if not isinstance(changes, dict) or changes.keys() - FIELDS.keys() - {"name"}:
        raise ValueError("Unknown sheet field")
    values = read(records, rav)
    values.update(changes)
    buffers = [bytearray(r.data) for r in records[:2]]
    for key, value in changes.items():
        if key == "name":
            if not isinstance(value, str) or not value.strip() or not value.isprintable() or len(value) > 15:
                raise ValueError("Use 1 to 15 printable characters for the creature name")
            at = 33 if rav else 40
            buffers[0][at:at+16] = value.encode("cp437").ljust(16, b"\0")
            continue
        f = FIELDS[key]
        if type(value) is not int or not f.low <= value <= f.high:
            raise ValueError(f"{key} must be {f.low} to {f.high}")
        struct.pack_into("<"+f.fmt, buffers[f.sheet], f.address(rav), value)
    for key in ("hp", "psp"):
        top = "max "+key
        if changes.keys() & {key, top} and values[key] > values[top]:
            raise ValueError(f"{key} exceeds its maximum")
    for i, buf in enumerate(buffers):
        records[i] = records[i]._replace(data=bytes(buf))


def dialog(editor, actor, chunk):
    import tkinter as tk
    from tkinter import messagebox, ttk
    from . import dataitems, editormenu
    records, _ = dataitems.records(chunk)
    rav = editor.stock.game == "wotr"
    original = read(records, rav)
    menu = editor.menu
    window, body = menu.dialog(editor.window, "Character sheet")
    tabs = ttk.Notebook(body)
    tabs.pack()
    boxes = {}
    for title in ("Abilities", "Combat", "Magic"):
        pane = tk.Frame(tabs, bg=editormenu.NIGHT)
        tabs.add(pane, text=title)
        keys = [k for k, f in FIELDS.items() if f.page == title]
        if title == "Abilities":
            keys.insert(0, "name")
        for i, key in enumerate(keys):
            col, row = divmod(i, 12)
            f = FIELDS.get(key)
            hint = f"{f.low}..{f.high}" if f else "1..15 letters"
            menu.label(pane, f"{key}  {hint}").grid(row=row, column=col*2, sticky="w", padx=6, pady=3)
            box = boxes[key] = menu.entry(pane, 15 if not f else 10)
            box.insert(0, actor.get("sheet", {}).get(key, original[key]))
            box.grid(row=row, column=col*2+1, padx=4)

    def save():
        try:
            values = {k: v.get() if k == "name" else int(v.get()) for k, v in boxes.items()}
            changes = {k: v for k, v in values.items() if v != original[k]}
            apply(records, rav, changes)
        except ValueError as error:
            messagebox.showerror("Check sheet", str(error), parent=window)
            return
        actor["sheet"] = changes
        window.destroy()
        editor.window.grab_set()

    menu.button(body, "Keep changes", save).pack(pady=5)
    menu.show(window)
