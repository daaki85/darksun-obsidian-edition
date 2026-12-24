"""The items the mod makes, for a layout's lists: read from the finished objects file, so a new one shows by itself."""
from __future__ import annotations

import os
import re
import struct
import tempfile
from typing import NamedTuple

from . import areanumbers, dataitems, game, gff, ravager, ravitems

SCENERY = 0x20  # the item type's flag of a thing that is part of the place (usable.SCENERY)
WORN = {1: ("chest",), 3: ("arms", "arm", "bracers"), 10: ("legs", "leg")}  # equipment class: what its names say
# Made and taken away by the Loader as a Spellarcher shoots, so nobody can keep one.
FLEETING = ("Fine Bow", "Chill Arrows", "Shocking Arrows", "Vampiric Arrows")
# A layout names an item by its label and the kind it is, {"made": "Drakejaw +1, bone"}. The label is made from the item
# alone, never from what else there is, so it stays the same when the mod gains items.

HELD = 7  # an item type's flags of a melee weapon, a missile weapon and a shield (restrict.MELEE and on)
OBJECTS = {"sl": "SEGOBJEX.GFF", "wotr": "OBJEX.GFF"}
END = bytes((dataitems.END,)) + bytes(dataitems.HEADER.size - 1)


class Made(NamedTuple):
    label: str
    record: bytes  # as an object's data has it
    picture: int  # the object whose picture it shows
    kind: int


def write_finished(stock, dest):
    """The objects file as the Loader makes it with everything switched on."""
    from . import icons, kraxis
    source = str(stock.files[OBJECTS[stock.game]])
    if stock.game == "wotr":
        ravager.write_objects(str(stock.folder), dest, frozenset(), other_folder(stock))
    else:
        pair = kraxis.prepare(source, str(stock.files["GPLDATA.GFF"]))
        icons.write_objects(source, dest, {}, commander=pair[0] if pair else None)


def other_folder(stock):
    try:
        return str(stock.other.folder)
    except (OSError, ValueError):
        return None  # (only this game is here: the mod makes what it can without the other)


def finished(stock):
    """Made once, then kept with the start's own copies until the game's files or the mod change."""
    from . import isles, launch, prepcache
    name = OBJECTS[stock.game]
    # (a folder of its own: the party's own items from a transfer lie in dos and would be taken for the mod's)
    dest = os.path.join(launch.DOS_DIR, "editor", name)
    made_from = prepcache.key((str(stock.folder), other_folder(stock)), name,
                              prepcache.code_digest(str(isles.ROOT)))
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        prepcache.built(dest, made_from, lambda: write_finished(stock, dest))
        with open(dest, "rb") as f:
            return gff.read_gff(f.read())
    except OSError:  # (a folder that can't be written to, or a full disk)
        with tempfile.TemporaryDirectory() as folder:
            dest = os.path.join(folder, name)
            write_finished(stock, dest)
            with open(dest, "rb") as f:
                return gff.read_gff(f.read())


def tables(stock, objects):
    """(item types, names) with the mod's own."""
    from . import areaart, itemtables
    names = areaart.item_names(stock, stock.resources)
    if stock.game == "wotr":
        own = ravager.item_names()
        room, width = ravager.NAMES_ROOM, ravager.NAME_KEPT
        names = names[:ravager.NAMES_GAME]
        names += [b""] * (ravager.NAMES_GAME - len(names)) + [own[i * width:(i + 1) * width] for i in range(room - 1)]
        names.append(own[(room - 1) * width:])  # (the last has two places: ravager.item_names)
        return objects[ravager.TYPES_CHUNK], names
    raw = itemtables.names_chunk(stock.scripts[itemtables.NAMES_CHUNK])
    size = itemtables.NAME_SIZE
    return itemtables.types_chunk(stock.scripts[itemtables.TYPES_CHUNK]), [raw[i:i + size] for i in range(0, len(raw), size)]


def loose(record, wake):
    """An item's record in no list and no slot."""
    data = bytearray(record)
    data[4:6] = data[8:10] = bytes(2)  # (its next item and its contents)
    data[0x13 if wake else 0x11] = 0xFF
    return bytes(data)


def item_records(chunks, wake):
    """The record of every item in an objects file, carried ones and chests' too."""
    size = len(ravitems.ITEM_RECORD) if wake else game.ITEM_SIZE
    for (kind, _), chunk in sorted(chunks.items()):
        if kind != "RDFF":
            continue
        try:
            rows, _ = dataitems.records(chunk)
        except (ValueError, struct.error):
            continue
        for row in rows:
            # (a value of 1 in no list: only there to show a picture, ravitems.item_records)
            if row.kind == dataitems.ITEM and len(row.data) == size and not (
                    wake and row.data[4:10] == ravitems.ITEM_RECORD[4:10]):
                yield loose(row.data, wake)


def items(objects, types, names, wake):
    """{label: Made} of the items in OBJECTS that lie, are carried or are held in a chest."""
    from . import ravgear
    spellbooks = {book.object: key.rpartition(" ")[0] for key, book in ravgear.BOOKS.items()}
    size = ravager.TYPE_SIZE if wake else game.ITEM_TYPE_SIZE
    found = {}
    for record in item_records(objects, wake):
        kind, = struct.unpack_from("<H", record, ravitems.ITEM_TYPE)
        index, = struct.unpack_from("<H", record, ravitems.ITEM_NAME if wake else ravitems.SL_ITEM_NAME)
        picture = -struct.unpack_from("<h", record)[0]
        typ = types[kind * size:(kind + 1) * size]
        if index >= len(names) or len(typ) < size or picture <= 0 or ("OJFF", picture) not in objects:
            continue
        name = names[index].split(b"\0", 1)[0].decode("cp437").strip()
        if not name or not name.isprintable() or name in FLEETING or typ[4 if wake else 8] & SCENERY:
            continue
        plus, = struct.unpack_from("b", record, ravitems.ITEM_PLUS if wake else ravitems.SL_ITEM_PLUS)
        slot = typ[5 if wake else 9]
        material = ravitems.wotr_material(types, kind) if wake else ravitems.sl_material(types, kind)
        label = name + (f" {plus:+}" if plus else "")
        if slot in WORN:
            if not set(WORN[slot]).intersection(re.findall(r"[a-z]+", name.lower())):
                label += ", " + WORN[slot][0]
        elif typ[8 if wake else 12] and material in range(len(game.MATERIALS)):  # (it has damage dice: a weapon)
            label += ", " + game.MATERIALS[material].lower()
        if wake and picture in spellbooks:
            label += ", " + spellbooks[picture]
        found.setdefault(label, Made(label, record, picture, kind))
    return found


def given(stock, objects, types, names):
    """{label: Made} of the items the Loader gives in Wake of the Ravager as it is played (ravgear.GIVEN), which are in
    no pack. None in a copy made without the new items."""
    from . import ravgear
    # (a transferred party's items bring pictures too, with the new items off as well: only the mod's own drawings tell)
    if not any(("OJFF", ravgear.picture_object(key)) in objects for key in ravgear.drawn()):
        return {}
    shell = {k: v for k, v in objects.items() if k[0] == "OJFF"}
    for n, key in enumerate(ravgear.GIVEN, 1):
        record = ravgear.item_record(key, objects, stock.resources["TEXT", 1000])
        shell["RDFF", n] = dataitems.chunk([dataitems.Record(1, 0, dataitems.ITEM, 0, 0, record)], END)
    return items(shell, types, names, True)


def added(stock):
    """{label: Made} of what the mod makes, and the finished objects their pictures are in."""
    raw = gff.read_gff(stock.files[OBJECTS[stock.game]].read_bytes())
    wake = stock.game == "wotr"
    objects = finished(stock)
    types, names = tables(stock, objects)
    made = items(objects, types, names, wake)
    if wake:
        made = {**given(stock, objects, types, names), **made}
    old = items(raw, types, names, wake)
    return {label: item for label, item in made.items() if label not in old}, objects


def stand_in(stock, item):
    """A stock item to hand out while the new items are off: of the same kind, else of that name, else worn or held
    the same way."""
    from . import worldgear
    kind = item.kind
    wake = stock.game == "wotr"
    size, at = (ravager.TYPE_SIZE, 5) if wake else (game.ITEM_TYPE_SIZE, 9)
    raw = gff.read_gff(stock.files[OBJECTS[stock.game]].read_bytes())
    types, names = tables(stock, {**raw, ravager.TYPES_CHUNK: ravager.mod_types_table(
        raw[ravager.TYPES_CHUNK][:ravager.GAME_TYPES * ravager.TYPE_SIZE])} if wake else raw)
    if not wake and kind in (game.TORCH_TYPE, game.LANTERN_TYPE):
        return 1233  # the game's own torch
    kinds = (kind, kind if wake else worldgear.BASE_TYPES.get(kind, kind))
    named = best = None
    for (tag, n), chunk in sorted(raw.items()):
        if tag != "RDFF" or n not in stock.names:
            continue
        root = dataitems.records(chunk)[0][0]
        if root.kind != dataitems.ITEM or root.data[2:4] != bytes(2):
            continue
        its, = struct.unpack_from("<H", root.data, ravitems.ITEM_TYPE)
        typ = types[its * size:(its + 1) * size]
        if len(typ) < size or typ[4 if wake else 8] & SCENERY or \
                root.data[ravitems.ITEM_PLUS if wake else ravitems.SL_ITEM_PLUS]:
            continue
        if its in kinds:
            return n
        if named is None and re.match(re.escape(stock.names[n]) + "[ ,]", item.label):
            named = n
        if best is None and typ[at] == types[kind * size + at] and (
                wake or typ[0] & HELD == types[kind * size] & HELD):
            best = n
    return named or best or (950 if wake else 1347)  # a gem


def used(value):
    """Whether a layout names an item of the mod's anywhere."""
    if isinstance(value, dict):
        return set(value) == {"made"} or any(map(used, value.values()))
    return isinstance(value, list) and any(map(used, value))


def place(imports, label):
    """The object that is one of item LABEL, for a list, a pack or a script of the map being built."""
    stock = imports.stock
    if label in imports.made:
        return imports.made[label]
    if imports.objects is None:
        imports.objects = stock.objects
    objects = imports.objects
    if imports.installing:
        types, names = tables(stock, objects)
        wake = stock.game == "wotr"
        item = items(objects, types, names, wake).get(label)
        if item is None and wake:
            item = given(stock, objects, types, names).get(label)
        source = objects
    else:
        item, source = None, None
    if item is None:
        known, source = stock.made
        if label not in known:
            raise ValueError(f"The mod makes no item called {label}")
        item = known[label]
        if imports.installing:  # (New items is off)
            imports.made[label] = stand_in(stock, item)
            return imports.made[label]

    def free(n):
        return not any((tag, n) in where for tag in ("OJFF", "RDFF") for where in (objects, imports.chunks))
    obj = imports.numbers.take(areanumbers.OBJECT, f"made {label}", range(29999, 20000, -1), free)
    if obj is None:
        raise ValueError("No object numbers left")
    imports.chunks["OJFF", obj] = source["OJFF", item.picture]
    imports.chunks["RDFF", obj] = alone(stock, objects, item, obj)
    imports.made[label] = obj
    imports.shown[obj] = -item.picture
    return obj


def icon(imports, label):
    """The inventory picture of the mod's item LABEL."""
    obj = place(imports, label)
    source = imports.chunks if ("OJFF", obj) in imports.chunks else imports.objects
    number, = struct.unpack_from("<H", source["OJFF", obj], ravitems.OJFF_ICON)
    if ("BMP ", number) in imports.objects:
        return imports.objects["BMP ", number]
    return imports.stock.made[1]["BMP ", number]


def alone(stock, objects, item, obj):
    """An object of its own for ITEM. Its record names its picture's object, by which the games know what it is."""
    if stock.game == "sl":
        from . import worldgear
        return dataitems.item_object(item.record, worldgear.header_numbers(objects).get(item.kind, 0))
    at = item.kind * ravager.TYPE_SIZE
    table = ravager.mod_types_table(objects[ravager.TYPES_CHUNK][:ravager.GAME_TYPES * ravager.TYPE_SIZE])
    rows, end = dataitems.records(ravitems.item_records(obj, 0, table[at:at + ravager.TYPE_SIZE], item.kind, 0, 0))
    return dataitems.chunk([rows[0]._replace(data=item.record), *rows[1:]], end)
