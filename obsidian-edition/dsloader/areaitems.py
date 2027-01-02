"""Area item definitions. Keep names in layouts and reserve build numbers across starts."""
from functools import lru_cache
import json
import re
import struct
from pathlib import Path

from . import dataitems, game, gff, isles, ownfiles, prices, ravager

ICONS = ("grey-scale", "floater-hide", "harpoon", "staff", "signet", "relic", "device", "cure",
         "grey-scale-helm", "halfling-bloom", "reagent-earth", "reagent-air", "reagent-fire", "reagent-water", "javelin",
         "displacement-cloak", "tally-cord", "mysk", "smoking-mirror", "maca", "fire-ring", "arachnida-cloak",
         "protection-cloak-2", "skimmer-key", "golem-heart", "stoneheart", "moonlight", "jaguar-helm",
         "moonscale-chest", "moonscale-arms", "moonscale-legs", "last-word", "braxat-shield",
         "founders-ring", "silk-robe", "ulars-collar")
WORN = ICONS[:4]
SHELLS = ("braxat-shield",)  # (the pictures of a shield drawn on an arm in shell, whatever its material: spritegear.SHELL)
PLAIN_CLOAK = 65
# SL type offsets. Wake omits four bytes before material and uses a byte for weight.
RULES = {"weight": (4, 65535), "material": (8, 15), "slot": (9, 12), "sides": (12, 100), "dice": (13, 20),
         "damage": (14, 127), "classes": (16, 65535), "ac": (18, 20)}
# "power": the spell a worn item puts on its wearer, kept as the game keeps it (the spell's number plus one,
# 0 for none: Resist Fire, Shattered Lands' 87, is 88; 250 to 255 add "charges" to STR, DEX, CON, INT, WIS, CHA). SL keeps it in the byte at 0Fh and the word at 2
# (worldgear.head_item); Wake in the words at 2 and 10h (ravgear.ITEM_SPELL, ITEM_POWER).
INSTANCE = {"value": (6, 65535), "charges": (14, 255), "bonus": (20, 127), "power": (15, 255)}
# "shine": a magic item's color (stillshine.SHINES), its picture's own or the nearest without it. "moves": how that moves
# on Recompiled, a glint running along it or its color's movement (shines.OWN_WAYS); by its kind without it (shines.way_of).
# A new item's object is OBJECT_FIRST + its slot (4600..4899 are unused in both stock object and resource picture
# tables). In Shattered Lands an item whose type the layout changes takes type TYPE_FIRST + its slot, and every new
# item the name SL_NAME_FIRST + its slot (finish). The party transfer reads them back (sl_made).
OBJECT_FIRST, TYPE_FIRST, SL_NAME_FIRST = 4600, 170, 400
# In Shattered Lands an item's picture on the ground has a number of its own, past every map's walls. The game keeps
# both in one store by number, and Draj's market, area 46, has walls 4600 to 4609: a Halfling Cure dropped
# there was drawn as a bit of wall (played, 2026-12-25). Items in a save name their object, so they take the new picture by themselves.
SL_PICTURE_FIRST = 28100

# "type": one of the Loader's own Shattered Lands types in place of the base's, so the item is that weapon, helm or
# cloak (a Cloak of Protection: its plus on AC and saves) or robe (robes.py: its plus says which robe's rules) everywhere (its dice, its kind for specialization, its look in a hand, its type in Wake after a
# transfer) and only its name and picture are the layout's.
LOADER_TYPES = {"javelin": game.JAVELIN_TYPE, "bone short sword": game.BONE_SHORT_SWORD_TYPE,
                "obsidian short sword": game.OBSIDIAN_SHORT_SWORD_TYPE, "metal short sword": game.METAL_SHORT_SWORD_TYPE,
                "bone helm": game.BONE_HELM_TYPE,
                "cloak of protection": game.CLOAK_TYPE, "robe": game.ROBE_TYPE, "moonlight": game.MOONLIGHT_TYPE}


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


def read_book(path):
    """The items' book in PATH, {} if there is none. A ValueError if it is damaged."""
    data = ownfiles.read(path)
    if data is None:
        return {}
    data = json.loads(data)
    if not isinstance(data, dict) or not all(isinstance(data.get(key, {}), dict) for key in ("active", "reserved")):
        raise ValueError(f"{path.name} isn't the Loader's")
    return data


def read(root, game):
    """The items the last start built. A file cut short: none, as areanumbers.read (each start makes them again)."""
    try:
        return read_book(Path(root) / (game + "-area-items.json"))
    except ValueError:
        return {}


def mend(root, game, layouts):
    """An unreadable book put aside as FILE.bad, for the start to make a new one: the items' numbers are areanumbers'
    (#1518). An older Loader kept them in this book alone, so with items of the player's in LAYOUTS and no numbers
    file it is a ValueError, that no saved item becomes another."""
    from . import areanumbers
    path = Path(root) / (game + "-area-items.json")
    try:
        read_book(path)
    except ValueError:
        own = [layout for layout in layouts if layout.name not in areanumbers.shipped_layouts(game)]
        if ownfiles.gone(areanumbers.own_file(root, game)) and any(b'"items"' in layout.read_bytes() for layout in own):
            raise ValueError(f"{path} can't be read, and your saved games may need it for your own maps' items. Put it "
                             "back from a backup, or delete it if no save has such an item") from None
        for n in range(1, 1000):
            try:
                gff.put_new(str(path), f"{path}.bad{f'-{n}' if n > 1 else ''}")  # (no earlier one written over)
                break
            except FileExistsError:
                continue


def drawn(game, name):
    """One of the mod's own pictures (ICONS) for GAME."""
    return (isles.ROOT / "items" / ("wr" if game == "wotr" else "sl") / (name+".chunk")).read_bytes()


def icon(imports, selected, base, obj):
    from . import areaart, areamade, areas
    stock = imports.stock
    if selected in ICONS:
        return drawn(stock.game, selected)
    donor = stock
    if isinstance(selected, dict) and set(selected) == {"made"}:
        return areamade.icon(imports, selected["made"])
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


def shining(imports, picture, spec, record):
    """An item's PICTURE, with a shine if its RECORD is magic and it has none."""
    from . import art, ravitems, stillshine
    rav = imports.stock.game == "wotr"
    if not (ravitems.sequel_magic if rav else ravitems.sl_magic)(record):
        if spec.get("shine", "none") != "none" or "moves" in spec:
            raise ValueError("Only a magic item shines. Give it a bonus above 0 or a power, or leave its shine boxes alone.")
        return picture
    source, key = (imports.stock.resources, ("PAL ", 1000)) if rav else (imports.stock.scripts, ("PAL ", art.PORTRAIT_PALETTE))
    palette = art.palette_colours(source[key]) if key in source else []
    return stillshine.area_icon(picture, spec.get("icon"), palette, rav, spec.get("shine"), spec.get("moves"))


def elsewhere(game, data):
    """[(map file, key, definition)] of the items the other maps in the Loader's folders define: those that ship, and
    the player's own. One that several of them share comes once."""
    from . import areas
    here, found = data.get("items", {}), []
    for path, layout in areas.saved_layouts(game):
        if layout["area"] == data["area"]:
            continue
        for key, spec in (layout.get("items") or {}).items():
            if spec != here.get(key) and not any((key, spec) == row[1:] for row in found):
                found.append((path.name, key, spec))
    return found


def adopt(data, key, spec):
    """Define another map's item in the layout DATA. Returns its key here: a taken one gets a number."""
    here = data.setdefault("items", {})
    name, copy = key, 1
    while here.get(name, spec) != spec:
        copy += 1
        name = f"{key[:28]}-{copy}"
    here[name] = json.loads(json.dumps(spec))
    return name


def item_identity(layout, key, spec):
    """A name for a layout's item that is the same in every layout for a shared quest item (tests, reports)."""
    return ("shared" if spec.get("shared") else str(spec.get("of", layout["area"]))) + "/" + key


def edited_type(typ, spec, rav):
    """The item type record TYP (the game's, of the item's base) with SPEC's changes (RULES; a quest item's
    flag of a thing that can be sold taken off)."""
    typ = bytearray(typ)
    for field, (at, _) in RULES.items():
        if field in spec:
            value = checked(field, spec[field], rav)
            if rav:
                at = 2 if field == "weight" else at-4
            if field == "classes" or field == "weight" and not rav:
                put(typ, at, value)
            else:
                typ[at] = value & 255
    if spec.get("quest"):
        typ[11 if rav else 15] &= ~2
    return typ


def prepare(imports, layout):
    """Allocate before resolving references. Per-layout copies are discarded on failure."""
    from . import areas, areastory, ravtransfer, stillshine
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
        areastory.keys(spec, "base name edit icon worn quest shared of type shine moves " + " ".join((*RULES, *INSTANCE)))
        loader_type = spec.get("type")
        if loader_type is not None:
            if loader_type not in LOADER_TYPES:
                raise ValueError(f"Unknown item type {loader_type}: use one of {', '.join(LOADER_TYPES)}")
            if rav or any(k in spec for k in (*RULES, "worn", "quest", "edit")):
                raise ValueError("One of the mod's kinds is for Shattered Lands, and can't have a worn look, quest, edit stock or rules of its own")
        for option in ("edit", "quest", "shared"):
            if type(spec.get(option, False)) is not bool:
                raise ValueError(f"{option} must be true or false")
        for option, known in ("shine", stillshine.SHINES), ("moves", stillshine.MOVES):
            if option in spec and spec[option] not in known:
                raise ValueError(f"{option} must be one of {', '.join(known)}")
        base = areas.number(spec["base"], 1, 32767)
        areastory.item(stock.objects, base)
        name = areastory.words(spec["name"], 15 if rav else 24)
        worn = spec.get("worn")
        if worn and worn not in WORN:
            raise ValueError("Unknown equipment layer")
        shared = spec.get("shared")
        if shared and (not spec.get("quest") or spec.get("edit")):
            raise ValueError("Share only new quest items")
        # "of": another map's item, by that map's number, under the same key and with the same words here (the braxat's
        # shield, which one of them carries in the arena or out in the fields): one object, whoever has it.
        home = spec.get("of")
        if home is not None and (shared or spec.get("edit") or spec.get("quest")):
            raise ValueError("Another map's item is a plain new one there")
        slot = None if home is None else imports.numbers.item_of(areas.number(home, 1, 255), key)
        if slot is None:  # (a map built by itself, without the numbers' book: as its own)
            typed = loader_type is None and (bool(spec.get("quest")) or any(field in spec for field in RULES))
            slot = imports.numbers.item(key, shared, typed, layout.get("was", ()))
        if slot is None:
            raise ValueError("No item numbers left")
        number = OBJECT_FIRST + slot
        picture = number if rav else SL_PICTURE_FIRST + slot
        obj = base if spec.get("edit") else number
        if shared and str(obj) in imports.inventory:
            if imports.inventory[str(obj)].get("shared") != spec:
                raise ValueError(f"Conflicting definitions for shared item {key}")
            imports.item_ids[key] = obj
            continue
        if home is not None and str(obj) in imports.inventory:
            if imports.inventory[str(obj)]["name"] != name:
                raise ValueError(f"Map {home} has another {key}")
            imports.item_ids[key] = obj
            continue
        if obj in imports.item_ids.values() or str(obj) in imports.inventory:
            raise ValueError(f"Item {obj} is already edited")
        if any((tag, n) in source for source in (imports.objects, stock.resources) for n in {number, picture}
               for tag in ("BMP ", "CBMP", "SCMD", "OJFF", "RDFF")):
            raise ValueError(f"Item picture number {number} is occupied")
        imports.item_ids[key] = obj
        shine = {option: spec[option] for option in ("shine", "moves") if option in spec}  # (for the figures, and shines.write)
        record = bytearray(areastory.item(imports.objects, base))
        put(record, 0, (-obj) & 65535)
        for field, (at, _) in INSTANCE.items():
            if field in spec:
                value = checked(field, spec[field], rav)
                if field == "value":
                    put(record, at, value)
                elif field == "power":
                    # (an ability score's is at 0Fh alone, as the game's El's Ring has it: no spell to put on)
                    put(record, 2, 0 if not rav and value in ravtransfer.SL_SCORE_POWERS else value)
                    if rav:
                        put(record, 0x10, value)
                    else:
                        record[at] = value
                else:
                    record[at + (2 if rav and field == "bonus" else 0)] = value & 255
        if spec.get("quest"):
            # Both games accept a zero-price sale and take the item.
            put(record, 6, prices.NOT_FOR_SALE)
        if loader_type is not None:
            kind = LOADER_TYPES[loader_type]
            put(record, 10, kind)
            imports.inventory[str(obj)] = dict(name=name, worn=None, base=kind, slot=slot, **shine)
            oj = bytearray(imports.objects["OJFF", base])
            put(oj, 12, picture)
            imports.chunks["OJFF", obj] = bytes(oj)
            imports.chunks["BMP ", picture] = shining(imports, icon(imports, spec.get("icon"), base, obj), spec, record)
            rows, end = dataitems.records(imports.objects["RDFF", base])
            rows[0] = rows[0]._replace(data=bytes(record))
            rows[1] = rows[1]._replace(number=kind)
            imports.chunks["RDFF", obj] = dataitems.chunk(rows, end)
            continue
        kind = word(record, 10)
        table = imports.objects[ravager.TYPES_CHUNK] if rav else stock.scripts["IT1R", 1]
        size = 15 if rav else 20
        if len(table[size*kind:size*(kind+1)]) != size:
            raise ValueError(f"Missing type {kind}")
        typ = edited_type(table[size*kind:size*(kind+1)], spec, rav)
        if worn:
            slot_class = typ[5 if rav else 9]
            if slot_class != (1 if worn in WORN[:2] else 5):
                raise ValueError("Choose a chest or hand item matching the worn layer")
        imports.inventory[str(obj)] = dict(name=name, worn=worn, base=kind, slot=slot, **shine)
        if spec.get("icon") in SHELLS:
            imports.inventory[str(obj)]["shell"] = True
        if shared:
            imports.inventory[str(obj)]["shared"] = spec
        # Write new type and name indices when the prepared tables are available.
        if typ != table[size*kind:size*(kind+1)]:
            imports.types[obj] = bytes(typ)
        oj = bytearray(imports.objects["OJFF", base])
        put(oj, 12, picture)
        imports.chunks["OJFF", obj] = bytes(oj)
        imports.chunks["BMP ", picture] = shining(imports, icon(imports, spec.get("icon"), base, obj), spec, record)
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
            kind = TYPE_FIRST + slot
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
            index = SL_NAME_FIRST + slot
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


def sl_made(dos, sl_objects, sl_table):
    """What Shattered Lands' new items are, for the party transfer (ravitems): the item types the layouts made
    (TYPE_FIRST on: each its base's type, None where that isn't known, and its record) and the names (SL_NAME_FIRST
    on), which the game's own tables don't hold. Read from the layouts and the slots the book in DOS (the Loader's
    dos folder) keeps for their items, then the book's items of the last start, then the Loader's copy of
    GPLDATA.GFF there (the tables the game had), each later one winning. An OSError where one of them is there and
    can't be read: the transfer would take an item of a layout's for one it doesn't know. SL_OBJECTS and SL_TABLE are Shattered
    Lands' objects and item types (the base's)."""
    from . import areanumbers, areas, kalzith
    try:
        book = read(dos, "sl")
    except (ValueError, TypeError, AttributeError):
        book = {}
    # (the item slots the area numbers give out: the player's own maps', then the shipped maps', which win)
    maps = {**areanumbers.read(areanumbers.own_file(dos, "sl")), **areanumbers.read(areanumbers.shipped_file("sl"))}

    def slot_of(layout, key, spec):
        areas_of = ((str(areanumbers.SHARED), str(areanumbers.OWN_SHARED)) if spec.get("shared")
                    else (str(spec.get("of", layout["area"])),))
        return next((maps[a][areanumbers.ITEM][key] for a in areas_of
                     if key in maps.get(a, {}).get(areanumbers.ITEM, {})), None)
    bases, records, names = {}, {}, {}
    for path in areas.layout_files(areas.LAYOUTS / "sl"):
        try:
            layout = areas.read_layout(path)
            items = dict(layout.get("items") or {})
        except (ValueError, TypeError, AttributeError):
            continue  # (a damaged layout: it builds nothing either)
        for key, spec in items.items():
            try:
                slot = slot_of(layout, key, spec)
                if type(slot) is not int:
                    continue
                names[SL_NAME_FIRST + slot] = spec["name"].encode("ascii")
                rows = dataitems.records(sl_objects["RDFF", spec["base"]])[0]
                kind = word(rows[0].data, 10)
                typ = sl_table[20*kind:20*(kind+1)]
                if len(typ) == 20 and edited_type(typ, spec, False) != typ:
                    bases[TYPE_FIRST + slot] = kind
                    records[TYPE_FIRST + slot] = bytes(edited_type(typ, spec, False))
            except (KeyError, IndexError, TypeError, ValueError, AttributeError, struct.error, UnicodeError):
                continue  # (an item the layout can't build; or no objects given: its name alone)
    active = book.get("active") if isinstance(book, dict) else None
    for spec in (active if isinstance(active, dict) else {}).values():  # (a list cut or written wrong: none)
        try:
            slot = spec["slot"]
            names[SL_NAME_FIRST + slot] = spec["name"].encode("ascii")
            bases[TYPE_FIRST + slot] = spec["base"]
        except (KeyError, TypeError, AttributeError, UnicodeError):
            continue
    copy = ownfiles.read(Path(dos) / kalzith.SCRIPTS_FILE)
    if copy is not None:
        from . import gff, itemtables
        try:
            chunks = gff.read_gff(copy)
        except (gff.GffError, struct.error):
            chunks = {}
        table, text = chunks.get(itemtables.TYPES_CHUNK, b""), chunks.get(itemtables.NAMES_CHUNK, b"")
        for kind in range(TYPE_FIRST, min(255, len(table) // 20)):
            if any(table[20*kind:20*(kind+1)]):
                records[kind] = table[20*kind:20*(kind+1)]
        for entry in range(SL_NAME_FIRST, len(text) // 25):
            name = text[25*entry:25*(entry+1)].split(b"\0")[0]
            if name:
                names[entry] = name
    return {kind: (bases.get(kind), records[kind]) for kind in records}, names


def active(copy_file, game):
    return read(Path(copy_file).parent, game).get("active", {}) if copy_file else {}


def dressed(items, inventory, slot_at):
    """Return native records for normal drawing and separate fitted layer keys."""
    from . import spritegear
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
            if spec.get("shell"):  # (the sequel's drawing takes no type record: ravdress.worn reads it)
                at = RULES["material"][0]
                typ = typ[:at] + bytes((spritegear.SHELL,)) + typ[at+1:]
        native.append((index, item, typ))
    return native, layers


WORN_ROOM = {False: (6, 2), True: (10, 10)}  # (the room worn.zip's layers keep round the game's own frame: each side, above)


def overlay(rows, gear, figure, role, combat, frame, variant, room):
    """The areas' own things in GEAR over ROWS, a finished frame of FIGURE's that keeps ROOM (each side, above)."""
    from . import art
    right, down = (kept - theirs for kept, theirs in zip(room, WORN_ROOM[combat]))
    for slot in (9, 3, 10):
        name = gear.get("area-"+str(slot))
        if name:
            outfit = "Thri-kreen" if figure == 313 else (role or "Warrior").replace("/", "-")
            pose = "combat" if combat else "walk"
            bank = layer_bank(variant, f"{figure}/{outfit}/{name}-{pose}.chunk")
            if bank:
                for row, layer in zip(rows[down:], art.decode_frame(bank, frame)[2]):
                    for x, colour in enumerate(layer, right):
                        if colour and x < len(row):
                            row[x] = colour


@lru_cache(maxsize=64)
def layer_bank(variant, key):
    from zipfile import ZipFile
    with ZipFile(isles.ROOT / "items" / variant / "worn.zip") as archive:
        return archive.read(key) if key in archive.NameToInfo else None
