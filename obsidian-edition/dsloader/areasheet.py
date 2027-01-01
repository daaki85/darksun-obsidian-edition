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
SAVES = tuple(key for key in FIELDS if key.startswith("save "))
AS_CLASS = {18: 11, 19: 1}  # a defiler fights and saves as a preserver, a templar as a cleric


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


def class_numbers(values):
    """THAC0 and the five saves by class and level, {field: number}, before gear, race and kit. {} without a class."""
    found = [(AS_CLASS.get(c, c), level) for c, level in ((values[f"class {i}"], values[f"level {i}"]) for i in range(1, 4))]
    found = [(c, level) for c, level in found if c in tables.CLASS_GROUPS and 0 < level <= 30]
    if not found:
        return {}

    def thac0(c, level):
        group = tables.CLASS_GROUPS[c]
        return tables.priest_thac0(level) if group == 0 else 20 - (level-1) // {1: 1, 2: 3, 3: 2}[group]
    return {"thac0": min(thac0(*pair) for pair in found), **dict(zip(SAVES, tables.class_saves(found)))}


def armor_class(values):
    """The armor class with the DEX bonus. Both games' DSUN.EXE DEX table (SL 49156h, Wake 4D866h)."""
    dex, ac = values["DEX"], values["base ac"]
    if 1 <= dex <= 25:
        ac += min(5, max(0, 7-dex)) - min(4, max(0, dex-14)) - int(dex >= 21) - int(dex >= 24)
    return ac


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
