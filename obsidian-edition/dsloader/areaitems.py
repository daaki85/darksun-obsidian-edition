"""Area item definitions. Keep names in layouts and reserve build numbers across starts."""
from functools import lru_cache
import json
import re
import struct
from pathlib import Path

from . import dataitems, game as gamedata, gff, isles, prices, ravager

ICONS = ("grey-scale", "floater-hide", "harpoon", "staff", "signet", "relic", "device", "cure",
         "grey-scale-helm", "halfling-bloom", "reagent-earth", "reagent-air", "reagent-fire", "reagent-water", "javelin",
         "displacement-cloak", "smoking-mirror", "maca", "fire-ring", "arachnida-cloak",
         "protection-cloak-2")
WORN = ICONS[:4]
PLAIN_CLOAK = 65
# SL type offsets. Wake omits four bytes before material and uses a byte for weight.
RULES = {"weight": (4, 65535), "material": (8, 15), "slot": (9, 12), "sides": (12, 100), "dice": (13, 20),
         "damage": (14, 127), "classes": (16, 65535), "ac": (18, 20)}
# "power": the spell a worn item puts on its wearer, kept as the game keeps it (the spell's number plus one,
# 0 for none: Resist Fire, Shattered Lands' 87, is 88). SL keeps it in the byte at 0Fh and the word at 2
# (worldgear.head_item); Wake in the words at 2 and 10h (ravgear.ITEM_SPELL, ITEM_POWER).
INSTANCE = {"value": (6, 65535), "charges": (14, 255), "bonus": (20, 127), "power": (15, 255)}


def limits(key, rav):
    high = (RULES if key in RULES else INSTANCE)[key][1]
    if key == "weight" and rav:
        high = 255
    return (-128 if key in ("bonus", "damage") else 0), high


def word(record, offset):
    return struct.unpack_from("<H", record, offset)[0]


def put(buf, at, value):
    struct.pack_into("<H", buf, at, value)


def checked(key, value, rav):
    low, high = limits(key, rav)
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{key} must be {low} to {high}")
    return value


def read(root, game):
    path = Path(root) / (game + "-area-items.json")
    return json.loads(path.read_text()) if path.exists() else {}


def icon(imports, selected, base, obj):
    from . import areaart, areas
    stock = imports.stock
    if selected in ICONS:
        folder = "wr" if stock.game == "wotr" else "sl"
        return (isles.ROOT / "items" / folder / (selected+".chunk")).read_bytes()
    donor = stock
    if isinstance(selected, dict):
        if set(selected) != {"game", "object"} or selected["game"] != stock.other_game:
            raise ValueError("Choose an icon from the other game")
        donor, selected = stock.other, selected["object"]
    n = base if selected is None else areas.number(selected, 1, 32767)
    if dataitems.records(donor.objects["RDFF", n])[0][0].kind != 1:
        raise ValueError("Use an item as the icon source")
    bmp = donor.objects["BMP ", word(donor.objects["OJFF", n], 12)]
    if donor is stock:
        return bmp
    return areaart.picture(bmp, stock.mapping(imports.palette))


FIRST_NUMBER = 4600  # 4600..4899 are unused in both stock object and resource picture tables


def identity(area, key, shared):
    """An item's name in the book of reserved numbers: its layout's area, or "shared", and its key."""
    return ("shared" if shared else str(area)) + "/" + key


def reserve(root, game, layouts):
    """The object number of each of LAYOUTS' items by its identity, given out in the order prepare gives them and
    kept in the book, for the scripts written before the areas are built (alagorn.py)."""
    book = read(root, game)
    reserved = book.setdefault("reserved", {})
    before = len(reserved)
    for layout in layouts:
        definitions = layout.get("items")
        for key, spec in definitions.items() if isinstance(definitions, dict) else ():
            if isinstance(spec, dict):
                reserved.setdefault(identity(layout.get("area"), key, spec.get("shared")), len(reserved))
    if len(reserved) != before:
        gff.write_atomic(str(Path(root) / (game + "-area-items.json")), json.dumps(book).encode())
    return {name: FIRST_NUMBER + slot for name, slot in reserved.items()}


def prepare(imports, layout):
    """Allocate before resolving references. Per-layout copies are discarded on failure."""
    from . import areas, areastory
    definitions = layout["items"]
    if not isinstance(definitions, dict):
        raise ValueError("Expected named item definitions")
    stock = imports.stock
    rav = stock.game == "wotr"
    if imports.objects is None:
        imports.objects = stock.objects
    for key, spec in definitions.items():
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", key):
            raise ValueError("Use a short lowercase item key without spaces")
        areastory.keys(spec, "base name edit icon worn quest shared protection " + " ".join((*RULES, *INSTANCE)))
        for option in ("edit", "quest", "shared", "protection"):
            if type(spec.get(option, False)) is not bool:
                raise ValueError(f"{option} must be true or false")
        base = areas.number(spec["base"], 1, 32767)
        areastory.item(stock.objects, base)
        name = areastory.words(spec["name"], 15 if rav else 24)
        worn = spec.get("worn")
        if worn and worn not in WORN:
            raise ValueError("Unknown equipment layer")
        shared = spec.get("shared")
        if shared and (not spec.get("quest") or spec.get("edit")):
            raise ValueError("Share only new quest items")
        slot = imports.reserved.setdefault(identity(layout["area"], key, shared), len(imports.reserved))
        areas.number(slot, 0, 299)
        number = FIRST_NUMBER + slot
        obj = base if spec.get("edit") else number
        if shared and str(obj) in imports.inventory:
            if imports.inventory[str(obj)].get("shared") != spec:
                raise ValueError(f"Conflicting definitions for shared item {key}")
            imports.item_ids[key] = obj
            continue
        if obj in imports.item_ids.values() or str(obj) in imports.inventory:
            raise ValueError(f"Item {obj} is already edited")
        if any((tag, number) in source for source in (imports.objects, stock.resources)
               for tag in ("BMP ", "CBMP", "SCMD", "OJFF", "RDFF")):
            raise ValueError(f"Item picture number {number} is occupied")
        imports.item_ids[key] = obj
        record = bytearray(areastory.item(imports.objects, base))
        put(record, 0, (-obj) & 65535)
        for field, (at, _) in INSTANCE.items():
            if field in spec:
                value = checked(field, spec[field], rav)
                if field == "value":
                    put(record, at, value)
                elif field == "power":
                    put(record, 2, value)
                    if rav:
                        put(record, 0x10, value)
                    else:
                        record[at] = value
                else:
                    record[at + (2 if rav and field == "bonus" else 0)] = value & 255
        if spec.get("quest"):
            # Both games accept a zero-price sale and take the item.
            put(record, 6, prices.NOT_FOR_SALE)
        if spec.get("protection"):
            # The mod's Cloak of Protection type: its plus counts for AC and saves, under that cloak's rules.
            if rav or word(record, 10) != PLAIN_CLOAK:
                raise ValueError("Only Shattered Lands' plain cloak can be a cloak of protection")
            put(record, 10, gamedata.CLOAK_TYPE)
        kind = word(record, 10)
        table = imports.objects[ravager.TYPES_CHUNK] if rav else stock.scripts["IT1R", 1]
        size = 15 if rav else 20
        typ = bytearray(table[size*kind:size*(kind+1)])
        if len(typ) != size:
            raise ValueError(f"Missing type {kind}")
        for field, (at, _) in RULES.items():
            if field in spec:
                value = checked(field, spec[field], rav)
                if rav:
                    at = 2 if field == "weight" else at-4
                if field == "classes" or field == "weight" and not rav:
                    put(typ, at, value)
                else:
                    typ[at] = value & 255
        flags = 11 if rav else 15
        if spec.get("quest"):
            typ[flags] &= ~2
        if worn:
            slot_class = typ[5 if rav else 9]
            if slot_class != (1 if worn in WORN[:2] else 5):
                raise ValueError("Choose a chest or hand item matching the worn layer")
        imports.inventory[str(obj)] = dict(name=name, worn=worn, base=kind, slot=slot)
        if shared:
            imports.inventory[str(obj)]["shared"] = spec
        # Write new type and name indices when the prepared tables are available.
        if typ != table[size*kind:size*(kind+1)]:
            imports.types[obj] = bytes(typ)
        oj = bytearray(imports.objects["OJFF", base])
        put(oj, 12, number)
        imports.chunks["OJFF", obj] = bytes(oj)
        imports.chunks["BMP ", number] = icon(imports, spec.get("icon"), base, obj)
        rows, end = dataitems.records(imports.objects["RDFF", base])
        rows[0] = rows[0]._replace(data=bytes(record))
        imports.chunks["RDFF", obj] = dataitems.chunk(rows, end)


def finish(imports, scripts):
    """Patch tables before a chest or a fighter copies any of the item records."""
    from . import itemtables
    rav = imports.stock.game == "wotr"
    source = imports.objects if rav else scripts
    tag = ravager.TYPES_CHUNK if rav else itemtables.TYPES_CHUNK
    size = 15 if rav else 20
    types = bytearray(source[tag])
    names = bytearray() if rav else bytearray(scripts[itemtables.NAMES_CHUNK])
    for obj in imports.item_ids.values():
        if ("RDFF", obj) not in imports.chunks:  # shared item already built by another layout
            continue
        spec = imports.inventory[str(obj)]
        slot = spec["slot"]
        rows, end = dataitems.records(imports.chunks["RDFF", obj])
        record = bytearray(rows[0].data)
        if obj in imports.types:
            kind = 170 + slot
            if kind >= 255:
                raise ValueError("No free area item types")
            types.extend(bytes(max(0, (kind+1)*size - len(types))))
            types[kind*size:(kind+1)*size] = imports.types[obj]
            put(record, 10, kind)
            rows[1] = rows[1]._replace(number=kind, data=imports.types[obj] if rav else b"")
        if rav:
            index = ravager.RAV_NAMES_FIRST - 1 - slot
            if index < ravager.KEEPSAKE_NAMES_FIRST + imports.kept:
                raise ValueError("No free Wake names after transferred items")
        else:
            index = 400 + slot
            names.extend(bytes(max(0, (index+1)*25 - len(names))))
            names[index*25:(index+1)*25] = spec["name"].encode("ascii").ljust(25, b"\0")
            rows[2] = rows[2]._replace(number=index)
        put(record, 20 if rav else 18, index)
        rows[0] = rows[0]._replace(data=bytes(record))
        imports.chunks["RDFF", obj] = dataitems.chunk(rows, end)
    if rav:
        if imports.types:
            imports.chunks[tag] = bytes(types)
    else:
        scripts[tag] = bytes(types)
        scripts[itemtables.NAMES_CHUNK] = bytes(names)


def active(copy_file, game):
    return read(Path(copy_file).parent, game).get("active", {}) if copy_file else {}


def dressed(items, inventory, slot_at):
    """Return native records for normal drawing and separate fitted layer keys."""
    native, layers = [], {}
    for index, item, typ in items:
        spec = inventory.get(str(-struct.unpack_from("<h", item)[0]))
        if spec:
            layer = spec["worn"]
            slot = item[slot_at]
            if layer and (slot == 9 if layer in WORN[:2] else slot in (3, 10)):
                layers["area-"+str(slot)] = layer
                continue
            item = bytearray(item)
            put(item, 10, spec["base"])
            item = bytes(item)
        native.append((index, item, typ))
    return native, layers


def overlay(rows, gear, figure, role, combat, frame, variant):
    from . import art
    for slot in (9, 3, 10):
        name = gear.get("area-"+str(slot))
        if name:
            outfit = "Thri-kreen" if figure == 313 else (role or "Warrior").replace("/", "-")
            pose = "combat" if combat else "walk"
            bank = layer_bank(variant, f"{figure}/{outfit}/{name}-{pose}.chunk")
            if bank:
                for row, layer in zip(rows, art.decode_frame(bank, frame)[2]):
                    for x, colour in enumerate(layer):
                        if colour and x < len(row):
                            row[x] = colour


@lru_cache(maxsize=64)
def layer_bank(variant, key):
    from zipfile import ZipFile
    with ZipFile(isles.ROOT / "items" / variant / "worn.zip") as archive:
        return archive.read(key) if key in archive.NameToInfo else None
