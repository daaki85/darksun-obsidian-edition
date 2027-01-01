"""Editable fields in a placement's local RDFF. Keep unknown bytes and child records."""
import struct
from typing import NamedTuple

from . import dataitems, game, kitpages, ravager, tables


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
        "race": Field(a, True, 24, "B", 0, 16),
        "monster kind": Field(c, False, 0x16, "B", 0, 41),
        "damage resistance class": Field(m, False, 0x17, "B", 0, 17),
        "spell set": Field(m, True, 0x3e, "B", 0, 8),
        "psionic set": Field(m, True, 0x46, "B", 0, 9),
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
        if i:
            out[f"kit {i+1}"] = out["kit"]
        for label, offset, limit in (("class", 33, 19), ("level", 36, 30), ("prior", 63, 30),
                                     ("halves", 43, 12), ("dice", 46, 20), ("sides", 49, 100),
                                     ("bonus", 52, 99)):
            signed = label == "bonus"
            out[f"{label} {i+1}"] = Field(a if label in ("class", "level", "prior") else c,
                                         True, offset+i, "b" if signed else "B", -99 if signed else 0, limit)
    for i, name in enumerate(("death", "wand", "petrify", "breath", "spell")):
        out["save "+name] = Field(m, True, 55+i, "b", -20, 30)
    return out


KITS = ("kit", "kit 2", "kit 3")
FIELDS = fields()


def power_sets(stock):
    """Stock list IDs, including the empty row 0, in selector order."""
    from . import areapowers
    return {key: list(areapowers.choices(stock, key == "psionic set").values())
            for key in ("spell set", "psionic set")}


def maximum(key, rav):
    if rav:
        return {"spell set": 12, "psionic set": 8, "monster kind": 20}.get(key, FIELDS[key].high)
    return FIELDS[key].high


def kit_sheet(values, raw):
    """Project the few fields kitpages needs into SL order, including on Wake."""
    sheet = bytearray(game.KIT_SHEET+1)
    sheet[game.KIT_SHEET] = raw
    sheet[game.SHEET_RACE] = values["race"]
    sheet[game.SHEET_CLASSES:game.SHEET_CLASSES+3] = bytes(classes(values))
    return sheet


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
    sheet = kit_sheet(result, result["kit"])
    oldest = kitpages.kit_place(sheet)
    for i, name in enumerate(KITS):
        result[name] = 0
        if oldest is not None and i <= oldest and not game.kit_open(sheet):
            result[name] = sheet[game.KIT_SHEET] >> (2*(oldest-i)) & 3
    return result


def classes(values):
    return tuple(values[f"class {i}"] for i in range(1, 4))


def spell_sets(stock):
    """NPCs select a stock list. Party spell books are separate records."""
    rav = stock.game == "wotr"
    lists = {}
    for (kind, n), chunk in stock.objects.items():
        if kind != "RDFF":
            continue
        try:
            records, _ = dataitems.records(chunk)
            values = read(records, rav)
        except (ValueError, struct.error):
            continue
        index = values["spell set"]
        if index:
            lists.setdefault(classes(values), {}).setdefault(index, values["name"] or str(n))
    return lists


def like(records, rav, changes, stock):
    """The records with the sheet of the creature CHANGES name ("like"), and the other changes. People of
    different figures can so share one sheet: the game has room for few (areastory.Story.share_sheet)."""
    changes = dict(changes)
    other = changes.pop("like", None)
    if other is None:
        return records, changes
    if type(other) is not int or ("RDFF", other) not in stock.objects:
        raise ValueError("Choose one of the game's creatures for the sheet")
    lent, _ = dataitems.records(stock.objects["RDFF", other])
    read(lent, rav)  # (it has a sheet)
    return [records[0], records[1]._replace(data=lent[1].data), *records[2:]], changes


def has_own(changes):
    """Whether CHANGES make a character sheet of their own, not just another name or other current values."""
    return bool(changes.keys() & {"like", "specs"}) or any(k != "name" and FIELDS[k].sheet for k in changes if k in FIELDS)


def with_specs(records, rav, names):
    """The records with the weapon specs NAMES (specialize.KINDS'), none with a fighter's mastery (npckits.py)."""
    from . import npckits, specialize
    if not isinstance(names, list) or len(set(map(str, names))) != len(names) or any(n not in specialize.KINDS for n in names):
        raise ValueError("Weapon specs are a list of different weapon kinds")
    if rav:
        raise ValueError("Only Shattered Lands' maps give their people weapon specs")
    sheet = bytearray(records[1].data)
    new = npckits.spec_bytes(names, 9 in classes(read(records, rav)), rav)
    sheet[game.SPEC_SLOTS:game.SPEC_SLOTS+len(new)] = new
    return [records[0], records[1]._replace(data=bytes(sheet)), *records[2:]]


def apply(records, rav, changes, stock=None):
    if not isinstance(changes, dict) or changes.keys() - FIELDS.keys() - {"name", "like", "specs"}:
        raise ValueError("Unknown sheet field")
    records[:], changes = like(records, rav, changes, stock)
    specs = changes.pop("specs", None)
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
        f = FIELDS[key]
        if type(value) is not int or not f.low <= value <= maximum(key, rav):
            raise ValueError(f"{key} must be {f.low} to {maximum(key, rav)}")
        if key not in KITS:
            struct.pack_into("<"+f.fmt, buffers[f.sheet], f.address(rav), value)
    if changes.keys() & set(KITS):
        at = FIELDS["kit"].address(rav)
        sheet = kit_sheet(values, buffers[1][at])
        oldest = kitpages.kit_place(sheet)
        for i, name in enumerate(KITS):
            if name not in changes:
                continue
            if oldest is None or i > oldest:
                if changes[name]:
                    raise ValueError(f"No separate {name} for these classes")
                continue
            group = kitpages.sheet_group(sheet) or kitpages.KIT_CLASS.get(values[f"class {i+1}"])
            choices = kitpages.KITS.get(group, ())
            if changes[name] > len(choices):
                raise ValueError(f"{name} {changes[name]} is unavailable for these classes. "
                                 f"Choose 0 to {len(choices)}.")
            sheet[game.KIT_SHEET] = kitpages.kit_byte(sheet, i, changes[name])
        buffers[1][at] = sheet[game.KIT_SHEET]
    if changes.keys() & {"spell set", "class 1", "class 2", "class 3"} and values["spell set"]:
        if stock is not None and values["spell set"] not in stock.spell_sets.get(classes(values), {}):
            raise ValueError("Choose a stock spell set for these classes or 0 for none")
    for key in ("hp", "psp"):
        top = "max "+key
        if changes.keys() & {key, top} and values[key] > values[top]:
            raise ValueError(f"{key} exceeds its maximum")
    for i, buf in enumerate(buffers):
        records[i] = records[i]._replace(data=bytes(buf))
    if specs is not None:
        records[:] = with_specs(records, rav, specs)


def derived(values):
    """Class baselines, before gear, race, kit, effects or monster overrides."""
    classes = [(values[f"class {i}"], values[f"level {i}"]) for i in range(1, 4)]
    classes = [(c, level) for c, level in classes if c in tables.CLASS_GROUPS and 0 < level <= 30]
    # Both games' DSUN.EXE DEX table (SL 49156h, Wake 4D866h).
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
    from . import areacasts, areaeditnames, areaeditspells, areanames, editormenu
    records, _ = dataitems.records(chunk)
    rav = editor.stock.game == "wotr"
    lent = {k: v for k, v in actor.get("sheet", {}).items() if k in ("like", "specs")}
    records, _ = like(records, rav, lent, editor.stock)
    original = read(records, rav)
    menu = editor.menu
    window, body = menu.dialog(editor.window, "Character sheet")
    tabs = ttk.Notebook(body)
    tabs.pack()
    boxes = {}
    from . import areapowers
    defence = "damage resistance class" if rav else "monster kind"
    lists = {}
    try:
        lists[defence] = areapowers.protections(editor.stock)
        for key, rows in power_sets(editor.stock).items():
            lists[key] = dict(enumerate(rows))
    except (OSError, ValueError, IndexError, KeyError, struct.error):
        # A different executable must not prevent editing the other fields.
        pass
    names = {"race": areanames.races(editor.stock.game), "sex": areanames.SEXES, "alignment": areanames.ALIGNMENTS,
             "side": areanames.SIDES[editor.stock.game], **{f"class {i}": areanames.CLASSES for i in range(1, 4)},
             **{key: {0: "None"} for key in KITS}}
    details, spells = {}, list(actor.get("spells", []))
    for title in ("Abilities", "Combat", "Magic"):
        pane = tk.Frame(tabs, bg=editormenu.NIGHT)
        tabs.add(pane, text=title)
        keys = [k for k, f in FIELDS.items() if f.page == title and k in original]
        if title == "Abilities":
            keys.insert(0, "name")
        for i, key in enumerate(keys):
            col, row = divmod(i, 12)
            f = FIELDS.get(key)
            named = key in names or key in (defence, "spell set", "psionic set", "class flags")
            hint = "" if named else f"  {f.low}..{maximum(key, rav)}" if f else "  1..15 letters"
            menu.label(pane, key + hint).grid(row=row, column=col*2, sticky="w", padx=6, pady=3)
            value = actor.get("sheet", {}).get(key, original[key])
            if key in (defence, "spell set", "psionic set"):
                options = list(range(maximum(key, rav)+1))
                if key != defence and key in lists:
                    options = [i for i in options if not i or lists[key][i]]
                box = boxes[key] = ttk.Combobox(pane, width=8, state="readonly", values=options)
                box.set(value)
            elif key in names:
                box = boxes[key] = areaeditnames.Pick(pane, names[key], value)
            elif key == "class flags":
                box = boxes[key] = areaeditnames.Flags(menu, pane, "Class flags", areanames.CLASS_BITS, value)
            else:
                box = boxes[key] = menu.entry(pane, 15 if not f else 10)
                box.insert(0, value)
            box.grid(row=row, column=col*2+1, padx=4)

        if title == "Magic":
            for i, key in enumerate(("spell set", "psionic set", defence)):
                details[key] = tk.Label(pane, bg=editormenu.NIGHT, fg="#ffe0a0", wraplength=440,
                                        justify="left", anchor="w")
                details[key].grid(row=i*4, column=2, rowspan=4, padx=10, sticky="w")
            menu.button(pane, "Spells of its own", lambda: choose()).grid(
                row=12, column=0, columnspan=2, pady=8)

    from . import areaeditstory
    pane = tk.Frame(tabs, bg=editormenu.NIGHT)
    tabs.add(pane, text="Gear")
    hostile = actor.get("mood") == "hostile"
    menu.label(pane, "Drops on defeat" if hostile else "Appearance only. No loot or gifts.").grid(
        row=0, column=0, columnspan=4, pady=8)
    gear = {}
    for slot, name in enumerate(game.EQUIP_SLOTS):
        col, row = divmod(slot, 7)
        menu.label(pane, GEAR_WORDS.get(slot, name)).grid(row=row+2, column=col*2, padx=8, pady=4, sticky="w")
        worn = actor.get("gear", {}).get(str(slot))
        box = gear[str(slot)] = areaeditnames.Item(editor, pane, window, name.capitalize(), "" if worn is None else
                                                   areaeditstory.item_id(worn), EQUIPMENT[slot])
        box.grid(row=row+2, column=col*2+1, padx=4)

    baseline = [menu.label(body, " ") for _ in range(2)]
    for label in baseline:
        label.pack()

    def choose():
        try:
            values = {**original, **{k: int(v.get()) for k, v in boxes.items() if k != "name"}}
        except ValueError:
            values = original
        try:
            picked = areaeditspells.pick(menu, window, editor.stock, spells, areacasts.caster_level(values, rav))
        except (OSError, ValueError, IndexError, KeyError, struct.error) as error:
            messagebox.showerror("Spells of its own", str(error), parent=window)
            return
        if picked is not None:
            spells[:] = picked
            refresh()

    last = classes(original)

    def refresh(*_):
        nonlocal last
        group = tuple(int(boxes[f"class {i}"].get()) for i in range(1, 4))
        # The flags go with the classes, as the game's people have them, until somebody ticks others.
        if group != last and int(boxes["class flags"].get()) == areanames.class_flags(last):
            boxes["class flags"].set(areanames.class_flags(group))
        last = group
        values = {**original, "race": int(boxes["race"].get()), **{f"class {i+1}": n for i, n in enumerate(group)}}
        for i, key in enumerate(KITS):
            boxes[key].offer(areanames.kits(values, i))
        boxes["spell set"].configure(values=[0, *sorted(editor.stock.spell_sets.get(group, {}))])
        for key, widget in details.items():
            group = lists.get(key, {}).get(int(boxes[key].get()))
            desc = "List unavailable" if group is None else ", ".join(group) or "None"
            title = key.title() + " " + boxes[key].get()
            if key == "spell set":
                boxes[key].configure(state="disabled" if spells else "readonly")
                if spells:
                    title, desc = "Spells of its own", ", ".join(areacasts.names(editor.stock, spells))
            widget.configure(text=title + "\n" + desc)
        try:
            lines = derived({k: int(v.get()) for k, v in boxes.items() if k != "name"}).splitlines()
        except ValueError:
            lines = ["Enter whole numbers for the sheet"]
        for label, text in zip(baseline, lines + [" "]):
            menu.caption(label, text)

    for entry in boxes.values():
        entry.bind("<KeyRelease>", refresh)
        entry.bind("<<ComboboxSelected>>", refresh)
    refresh()

    def save():
        try:
            values = {k: v.get() if k == "name" else int(v.get()) for k, v in boxes.items()}
            changes = {k: v for k, v in values.items() if v != original[k] and not (spells and k == "spell set")}
            equipment = {k: areaeditstory.parse_item(v.get().strip()) for k, v in gear.items() if v.get().strip()}
            apply(records, rav, areacasts.changed({"sheet": changes, "spells": spells}), editor.stock)
        except ValueError as error:
            messagebox.showerror("Check sheet", str(error), parent=window)
            return
        if equipment or actor.get("gear") == {}:  # (an empty one, as opposed to none, is empty hands)
            actor["gear"] = equipment
        else:
            actor.pop("gear", None)
        actor["sheet"] = {**lent, **changes}
        if spells:
            actor["spells"] = spells
        else:
            actor.pop("spells", None)
        editor.note()
        window.destroy()

    menu.asks(window, lambda: ([box.get() for box in (*boxes.values(), *gear.values())], list(spells)))
    menu.button(body, "Keep changes", save).pack(pady=5)
    menu.show(window)


GEAR_WORDS = {3: "right hand", 4: "finger, first", 11: "finger, second"}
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


def outfit(records, rav):
    """Select a fitted donor by the local sheet, including Wake's shorter header."""
    from . import classoutfits
    values = read(records, rav)
    race = values["race"]
    figure = 298 + 2*race + int(values["sex"] == 2) if 1 <= race <= 6 else {7: 312, 8: 313}.get(race, 300)
    sheet = bytearray(71)
    sheet[game.SHEET_RACE] = race
    sheet[game.SHEET_CLASSES:game.SHEET_CLASSES+3] = bytes(values[f"class {i}"] for i in range(1, 4))
    return figure, classoutfits.for_sheet(sheet, classoutfits.MAP_OUTFITS.get(figure)) or "Warrior"


def stock_layers(imports, objects, gear, figure, role):
    """Only the pixels changed by the outfit renderer, never the donor's face or body."""
    from . import areastory, areaitems, art, ravdress, spritegear, sprites
    stock = imports.stock
    rav = stock.game == "wotr"
    if rav:
        if not hasattr(imports, "dresser"):
            try:
                folder = stock.other.folder
            except ValueError:
                return {}
            imports.dresser = ravdress.Sources.from_files(str(folder), str(stock.folder))
        sources = imports.dresser
        if not sources:
            return {}
        types = ravdress.gear_types(sources.sl, objects, sources.sl_table, sources.pairs)
    else:
        if not hasattr(imports, "dresser"):
            spritegear.set_palette(art.palette_colours(stock.scripts["PAL ", art.PORTRAIT_PALETTE]))
            imports.dresser = sprites.Pictures(stock.objects)
        table = stock.scripts["IT1R", 1]
        types = {i: (i, table[i*20+8] & 15) for i in range(len(table)//20)}
    worn, armour = {}, []
    for slot, obj in gear.items():
        item = areastory.item(objects, obj)
        kind = imports.inventory.get(str(obj), {}).get("base", areaitems.word(item, 10))
        if kind not in types:
            continue
        place = game.worn_slot_name(int(slot))
        if place in sprites.ARMOUR_SLOTS:
            armour.append(types[kind][0])
        elif place in sprites.HANDS:
            worn[sprites.HANDS[place]] = types[kind]
    if not (worn or armour):
        return {}

    def render(hands, suit):
        if rav:
            return sources.pictures(figure, role, hands, suit)
        return tuple(imports.dresser.build(figure, combat, hands, suit, role=role) for combat in (False, True))

    result = {}
    for combat, (plain, dressed) in enumerate(zip(render({}, ()), render(worn, tuple(armour)))):
        for frame in range(areaitems.word(plain, 4)):
            before = art.decode_frame(plain, frame)[2]
            after = art.decode_frame(dressed, frame)[2]
            result[combat, frame] = [[b if a != b else None for a, b in zip(r, s)] for r, s in zip(before, after)]
    return result


def fit_layer(rows, pixels, slot):
    """Fit the painted bounds inside the NPC frame. Party banks include extra margins."""
    cells = [(x, y, p) for y, row in enumerate(pixels) for x, p in enumerate(row) if p]
    if not cells:
        return
    w, h = len(rows[0]), len(rows)
    xs, ys, _ = zip(*cells)
    dx, dy = (w-len(pixels[0]))//2, (h-len(pixels))//2
    if slot == 9:
        dx = (w-1-min(xs)-max(xs))//2
        dy = (h*3//4-min(ys)-max(ys))//2
    elif slot == 10:
        cells = [(len(pixels[0])-1-x, y, c) for x, y, c in cells]
        xs = [x for x, _, _ in cells]
    dx = max(-min(xs), min(dx, w-1-max(xs)))
    dy = max(-min(ys), min(dy, h-1-max(ys)))
    for x, y, colour in cells:
        if x+dx < w and y+dy < h and (slot != 9 or rows[y+dy][x+dx]):
            rows[y+dy][x+dx] = colour


def costume(imports, made, objects, number, gear):
    """Composite the fitted Isles layers on a private copy, retaining the actor's own motion."""
    from . import areaitems, art, sprites
    layers = {int(k): imports.inventory.get(str(n), {}).get("worn") for k, n in gear.items()}
    rav = imports.stock.game == "wotr"
    figure, role = outfit(dataitems.records(made["RDFF", number])[0], rav)
    variant = "wr" if rav else "sl"
    native = {k: v for k, v in gear.items() if not layers[int(k)]}
    rendered = stock_layers(imports, objects, native, figure, role) if native else {}
    if not rendered and not any(layers.values()):
        return
    oj = bytearray(made["OJFF", number])
    original = areaitems.word(oj, 12)
    target = imports.allocate(f"worn by {number}", creature=True)
    for combat in (False, True):
        tag, off = ("CBMP", 0) if rav and combat else ("BMP ", int(combat))
        bank = objects.get((tag, original+off))
        if not bank:
            continue
        frames = []
        for index in range(areaitems.word(bank, 4)):
            w, h, rows = art.decode_frame(bank, index)
            # Isles use frame 10 for death, where party banks use 13.
            frame = 13 if combat and index == 10 and areaitems.word(bank, 4) == 11 else index
            if (combat, frame) in rendered:
                fit_layer(rows, rendered[combat, frame], None)
            for slot in (9, 3, 10):
                layer = layers.get(slot)
                if not layer:
                    continue
                pose = "combat" if combat else "walk"
                outfit_name = "Thri-kreen" if figure == 313 else role.replace("/", "-")
                name = f"{layer}-{pose}.chunk"
                extra = (areaitems.layer_bank(variant, f"{figure}/{outfit_name}/{name}") or
                         areaitems.layer_bank(variant, f"300/Warrior/{name}"))
                if extra and frame < areaitems.word(extra, 4):
                    fit_layer(rows, art.decode_frame(extra, frame)[2], slot)
            frames.append(rows)
        imports.chunks[tag, target+off] = sprites.encode_frames(frames)
    script = areaitems.word(oj, 14) or original
    if ("SCMD", script) in objects:
        imports.chunks["SCMD", target] = objects["SCMD", script]
        if not rav:
            areaitems.put(oj, 14, target)
    areaitems.put(oj, 12, target)
    made["OJFF", number] = bytes(oj)
