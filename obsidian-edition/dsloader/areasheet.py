"""Editable fields in a placement's local RDFF. Keep unknown bytes and child records."""
import struct
from typing import NamedTuple

from . import game, ravager, tables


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
        "spell set": Field(m, True, 0x3e, "B", 0, 8),
        "psionic set": Field(m, True, 0x46, "B", 0, 9),
        "damage resistance class": Field(m, False, 0x17, "B", 0, 17),
        "race": Field(a, True, 24, "B", 0, 16),
        "monster kind": Field(c, False, 0x16, "B", 0, 41),
        "sex": Field(a, True, 25, "B", 0, 4),
        "class flags": Field(a, True, game.SHEET_FLAGS, "H", 0, 65535),
        "kit": Field(a, True, 67, "B", 0, 3),
        "alignment": Field(a, True, 26, "B", 0, 9),
        "xp": Field(a, True, 0, "I", 0, 2147483647),
        "award": Field(a, True, 4, "I", 0, 2147483647),
        "hp": Field(c, False, 0, "h", 1, 32767),
        "max hp": Field(c, True, 8, "h", 1, 32767),
        "rolled hp": Field(c, True, 10, "h", 1, 32767),
        "ac": Field(c, False, 26, "b", -20, 20),
        "base ac": Field(c, True, 39, "b", -20, 20),
        "move": Field(c, False, 27, "B", 0, 48),
        "base move": Field(c, True, 40, "B", 0, 48),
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


def power_sets(stock):
    """Read the stock AI's lists in selection order. Repeated powers weight a roll."""
    from . import ravlog
    exe = stock.files["DSUN.EXE"].read_bytes()
    start = 16 * struct.unpack_from("<H", exe, 8)[0]
    spells, powers = [], []
    if stock.game == "wotr":
        def table(address, count, width):
            result = []
            for off, seg in struct.iter_unpack("<HH", exe[address:address + 4*count]):
                pos = start + 16*seg + off
                row = []
                for _ in range(64):
                    n, = struct.unpack_from("<b" if width == 1 else "<h", exe, pos)
                    if n == -1:
                        break
                    record = stock.resources["DATA", n + (ravlog.RAV_PSIONIC_FIRST if width == 1 else 0)]
                    row.append(game.title(record[32:64].split(b"\0")[0].decode("latin1").strip()))
                    pos += width
                else:
                    raise ValueError("Unterminated NPC power list")
                result.append(row)
            return result
        spells = table(0x47BD4, 13, 2)
        powers = [[]] + table(0x47A43, 8, 1)
    else:
        ds = start + 16*0x4356
        names = exe[ds+game.SPELL_NAMES:ds+game.SPELL_NAMES_END].split(b"\0")
        powers.append([])
        for row in struct.iter_unpack("<10B", exe[0x3D31C:0x3D376]):
            powers.append([game.title(names[i].decode("cp437")) for i in row])
        for row in struct.iter_unpack("<7h", exe[0x450A0:0x4511E]):
            spells.append([])
            for n in row:
                if n < 1:
                    continue
                off = start + game.SPELL_INFO_OFF + (n-1)*game.SPELL_INFO_SIZE
                ptr, = struct.unpack_from("<H", exe, off+5)
                spells[-1].append(game.title(exe[ds+ptr:ds+ptr+48].split(b"\0")[0].decode("cp437")))
    return {"spell set": spells, "psionic set": powers}


def field_for(name, rav):
    f = FIELDS[name]
    if rav and name == "monster kind":
        return f._replace(high=20)
    if rav and name == "spell set":
        return f._replace(high=12)
    if rav and name == "psionic set":
        return f._replace(high=8)
    return f


def read(records, rav):
    if len(records) < 2:
        raise ValueError("This creature has no character sheet")
    c, s = records[:2]
    if c.kind != 2 or s.kind != (3 if rav else 4):
        raise ValueError("This placement has no character sheet")
    if len(c.data) < (49 if rav else 58) or len(s.data) < (66 if rav else 71):
        raise ValueError("Incomplete creature record or character sheet")
    at = 33 if rav else 40
    result = {"name": c.data[at:at+16].split(b"\0")[0].decode("cp437")}
    for name, f in FIELDS.items():
        if not rav and name == "damage resistance class":
            continue
        result[name], = struct.unpack_from("<"+f.fmt, (s if f.sheet else c).data, f.address(rav))
    return result


def apply(records, rav, changes):
    if not isinstance(changes, dict) or changes.keys() - FIELDS.keys() - {"name"}:
        raise ValueError("Unknown sheet field")
    values = read(records, rav)
    if changes.keys() - values.keys():
        raise ValueError("Separate resistance classes are only available in Wake")
    values.update(changes)
    buffers = [bytearray(r.data) for r in records[:2]]
    for key, value in changes.items():
        if key == "name":
            if not isinstance(value, str) or not value.strip() or not value.isprintable() or len(value) > 15:
                raise ValueError("Use 1 to 15 printable characters for the creature name")
            at = 33 if rav else 40
            buffers[0][at:at+16] = value.encode("cp437").ljust(16, b"\0")
            continue
        f = field_for(key, rav)
        if type(value) is not int or not f.low <= value <= f.high:
            raise ValueError(f"{key} must be {f.low} to {f.high}")
        struct.pack_into("<"+f.fmt, buffers[f.sheet], f.address(rav), value)
    for key in ("hp", "psp"):
        top = "max "+key
        if changes.keys() & {key, top} and values[key] > values[top]:
            raise ValueError(f"{key} exceeds its maximum")
    for i, buf in enumerate(buffers):
        records[i] = records[i]._replace(data=bytes(buf))


def derived(values):
    """Class baselines, before gear, race, kit, effects or monster overrides."""
    classes = [(values[f"class {i}"], values[f"level {i}"]) for i in range(1, 4)]
    classes = [(c, level) for c, level in classes if c in tables.CLASS_GROUPS and 0 < level <= 30]
    # Both games' DSUN.EXE DEX table (SL 48CF6h, Wake 4D866h).
    dex = values["DEX"]
    ac = values["base ac"]
    if 1 <= dex <= 25:
        ac += min(5, max(0, 7-dex)) - min(4, max(0, dex-14)) - int(dex >= 21) - int(dex >= 24)
    text = f'AC with DEX {ac} (stored {values["ac"]})'
    if classes:
        def thac0(c, level):
            group = tables.CLASS_GROUPS[c]
            if group == 0:
                return tables.priest_thac0(level)
            return 20 - (level-1) // {1: 1, 2: 3, 3: 2}[group]
        hit = min(thac0(*pair) for pair in classes)
        saves = tables.class_saves(classes)
        saved = tuple(values[k] for k in FIELDS if k.startswith("save "))
        text += f'  THAC0 {hit} (stored {values["thac0"]})\nSaves {saves} (stored {saved})'
    return text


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
    sets = power_sets(editor.stock)
    for title in ("Abilities", "Combat", "Magic"):
        pane = tk.Frame(tabs, bg=editormenu.NIGHT)
        tabs.add(pane, text=title)
        keys = [k for k, f in FIELDS.items() if f.page == title and k in original]
        if title == "Abilities":
            keys.insert(0, "name")
        for i, key in enumerate(keys):
            col, row = divmod(i, 12)
            f = field_for(key, rav) if key in FIELDS else None
            hint = f"{f.low}..{f.high}" if f else "1..15 letters"
            menu.label(pane, f"{key}  {hint}").grid(row=row, column=col*2, sticky="w", padx=6, pady=3)
            initial = actor.get("sheet", {}).get(key, original[key])
            if key in sets:
                # Zero disables a repertoire. Keep reserved donor values readable.
                options = [i for i, names in enumerate(sets[key]) if not i or names]
                box = boxes[key] = ttk.Combobox(pane, width=8, state="readonly", values=options)
                box.set(initial)
            else:
                box = boxes[key] = menu.entry(pane, 15 if not f else 10)
                box.insert(0, initial)
            box.grid(row=row, column=col*2+1, padx=4)

    summary = tk.Label(pane, bg=editormenu.NIGHT, fg=editormenu.INK, justify="left", wraplength=540)
    summary.grid(row=12, column=0, columnspan=4, pady=6)

    def show_sets(*_):
        lines = []
        for key, choices in sets.items():
            index = int(boxes[key].get())
            names = ", ".join(choices[index]) or "None" if index < len(choices) else "Reserved stock value"
            lines.append(f"{key.title()} {index}  {names}")
        summary.configure(text="\n".join(lines))
    for key in sets:
        boxes[key].bind("<<ComboboxSelected>>", show_sets)
    show_sets()

    from . import areaeditstory
    pane = tk.Frame(tabs, bg=editormenu.NIGHT)
    tabs.add(pane, text="Gear")
    hostile = actor.get("mood") == "hostile"
    menu.label(pane, "Drops on defeat" if hostile else "Appearance only. No loot or gifts.").grid(
        row=0, column=0, columnspan=4, pady=8)
    menu.label(pane, "Enter an item number or @key. Leave empty for none.").grid(row=1, column=0, columnspan=4)
    gear = {}
    for slot, name in enumerate(game.EQUIP_SLOTS):
        col, row = divmod(slot, 7)
        menu.label(pane, f"{slot}  {name}").grid(row=row+2, column=col*2, padx=8, pady=4, sticky="w")
        entry = gear[str(slot)] = menu.entry(pane, 22)
        entry.grid(row=row+2, column=col*2+1, padx=4)
        if str(slot) in actor.get("gear", {}):
            entry.insert(0, areaeditstory.item_id(actor["gear"][str(slot)]))

    baseline = [menu.label(body, " ") for _ in range(2)]
    for label in baseline:
        label.pack()

    def refresh(*_):
        try:
            lines = derived({k: int(v.get()) for k, v in boxes.items() if k != "name"}).splitlines()
        except ValueError:
            lines = ["Enter whole numbers for the sheet"]
        for label, text in zip(baseline, lines + [" "]):
            menu.caption(label, text)

    for entry in boxes.values():
        entry.bind("<KeyRelease>", refresh)
    refresh()

    def save():
        try:
            values = {k: v.get() if k == "name" else int(v.get()) for k, v in boxes.items()}
            changes = {k: v for k, v in values.items() if v != original[k]}
            equipment = {k: areaeditstory.parse_item(v.get().strip()) for k, v in gear.items() if v.get().strip()}
            apply(records, rav, changes)
        except ValueError as error:
            messagebox.showerror("Check sheet", str(error), parent=window)
            return
        if equipment:
            actor["gear"] = equipment
        else:
            actor.pop("gear", None)
        actor["sheet"] = changes
        window.destroy()
        editor.window.grab_set()

    menu.button(body, "Keep changes", save).pack(pady=5)
    menu.show(window)


# Equipment class in IT1R or ALL 4 by the inventory slot byte.
EQUIPMENT = (3, 11, 12, 5, 9, 2, 10, 6, 7, 1, 5, 9, 8, 4)


def equipment(gear, objects, scripts, rav):
    from . import areastory
    if not isinstance(gear, dict):
        raise ValueError("Choose gear by slot number")
    table = objects[ravager.TYPES_CHUNK] if rav else scripts["IT1R", 1]
    width = 15 if rav else 20
    both = False
    for key, obj in gear.items():
        if key not in {str(i) for i in range(len(EQUIPMENT))}:
            raise ValueError("Choose a gear slot from 0 to 13")
        slot = int(key)
        record = areastory.item(objects, obj)
        kind, = struct.unpack_from("<H", record, 10)
        typ = table[kind*width:(kind+1)*width]
        if len(typ) != width or typ[5 if rav else 9] != EQUIPMENT[slot]:
            raise ValueError(f"Item {obj} does not fit the {game.worn_slot_name(slot)} slot")
        if slot in game.WEAPON_HANDS and typ[11 if rav else 15] & 0x40:
            both = True
    if both and "3" in gear and "10" in gear:
        raise ValueError("Leave the other hand empty for a two-handed weapon")


def costume(imports, made, objects, number, gear):
    """Composite the fitted Isles layers on a private copy, retaining the actor's own motion."""
    from . import areaitems, art, sprites
    layers = {int(k): imports.inventory.get(str(n), {}).get("worn") for k, n in gear.items()}
    if not any(layers.values()):
        return
    rav = imports.stock.game == "wotr"
    oj = bytearray(made["OJFF", number])
    original = areaitems.word(oj, 12)
    target = imports.allocate(creature=True)
    for combat in (False, True):
        tag, off = ("CBMP", 0) if rav and combat else ("BMP ", int(combat))
        bank = objects.get((tag, original+off))
        if not bank:
            continue
        frames = []
        for index in range(areaitems.word(bank, 4)):
            w, h, rows = art.decode_frame(bank, index)
            for slot in (9, 3, 10):
                layer = layers.get(slot)
                if not layer:
                    continue
                pose = "combat" if combat else "walk"
                extra = areaitems.layer_bank("wr" if rav else "sl", f"300/Warrior/{layer}-{pose}.chunk")
                if not extra or index >= areaitems.word(extra, 4):
                    continue
                width, height, pixels = art.decode_frame(extra, index)
                # Keep feet aligned, without changing the dimensions or SCMD anchors.
                for y, row in enumerate(pixels):
                    dy = y + h - height
                    if 0 <= dy < h:
                        for x, colour in enumerate(row):
                            dx = x + (w-width)//2
                            if colour and 0 <= dx < w and (slot != 9 or rows[dy][dx]):
                                rows[dy][dx] = colour
            frames.append(rows)
        imports.chunks[tag, target+off] = sprites.encode_frames(frames)
    script = areaitems.word(oj, 14) or original
    if ("SCMD", script) in objects:
        imports.chunks["SCMD", target] = objects["SCMD", script]
        if not rav:
            areaitems.put(oj, 14, target)
    areaitems.put(oj, 12, target)
    made["OJFF", number] = bytes(oj)
