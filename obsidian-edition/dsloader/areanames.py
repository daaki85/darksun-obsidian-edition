"""What the numbers in a creature's sheet, an item and a script stand for, by name, for the area editor's lists.

A layout keeps the number. Each list here is {number: name}, and a number it lacks is shown as it is."""
import struct

from . import areapowers, areas, dataitems, game, kitpages, monsters, ravager

ASIS = "As the base item"  # a rule the layout leaves to the item it is made from
SEXES = {0: "None", 1: "Male", 2: "Female"}
# The game's people have 1 to 8. The rest are read off its creatures: 12 takes in everything from a slave to a silt horror.
RACES = {0: "None", **{n: name.capitalize() for n, name in game.RACE_NAMES.items()}, 9: "Undead", 12: "Monster"}
RACES_OF = {"sl": {10: "Spider", 11: "Mastyrial", 13: "Wyvern", 14: "Elemental or planar"},
            "wotr": {14: "Elemental", 15: "Yuan-ti", 16: "Illithid"}}
CLASSES = {0: "None", **game.CLASS_NAMES, 18: "Defiler", 19: "Templar"}
ALIGNMENTS = {0: "None", **{n: words.capitalize() for n, (_, words) in monsters.ALIGNMENTS.items()}}
SIDES = {"sl": {1: "The party's", 2: "The foes'", 4: "Neutral"}, "wotr": {1: "The party's", 4: "Neutral", 7: "The foes'"}}
# The sheet's class flags, which scripts and items ask for: one for each bit.
CLASS_BITS = ("Cleric (air)", "Cleric (earth)", "Cleric (fire)", "Cleric (water)", "Druid", "Fighter", "Gladiator",
              "Preserver", "Psionicist", "Ranger", "Thief", "Defiler", "Templar")
EVERY_CLASS = (1 << len(CLASS_BITS)) - 1
MATERIALS = dict(enumerate(game.MATERIALS))
# An item type's equipment class (areasheet.EQUIPMENT has the class each slot takes).
SLOTS = {0: "Not worn", 5: "Hand", 12: "Missile weapon", 11: "Ammunition", 6: "Head", 7: "Neck", 1: "Chest", 3: "Arms",
         9: "Finger", 2: "Waist", 10: "Legs", 4: "Feet", 8: "Cloak"}
# An item's power is a spell's number plus one. The psionic powers come after the spells.
SPELLS = {"sl": 137, "wotr": 234}
PRIEST_FROM = {"sl": 69, "wotr": 115}  # Bless, the first priest spell
PSIONICS = 34
SCORES = {250: "STR", 251: "DEX", 252: "CON", 253: "INT", 254: "WIS", 255: "CHA"}  # (Shattered Lands' alone)


def races(which):
    return {n: name for n, name in sorted({**RACES, **RACES_OF[which]}.items())}


def class_flags(classes):
    """The flags that go with a sheet's CLASSES."""
    flags = 0
    for n in classes:
        name = CLASSES.get(n, "")
        base = name if name.startswith("Cleric") else name.partition(" (")[0]
        if base in CLASS_BITS:
            flags |= 1 << CLASS_BITS.index(base)
    return flags


def kits(values, place):
    """The kits open to class PLACE (0 to 2) of a sheet (areasheet.read's VALUES), none of them first."""
    from . import areasheet
    sheet = areasheet.kit_sheet(values, 0)
    oldest = kitpages.kit_place(sheet)
    if oldest is None or place > oldest:
        return {0: "None"}
    group = kitpages.sheet_group(sheet) or kitpages.KIT_CLASS.get(values[f"class {place + 1}"])
    return dict(enumerate(("None", *kitpages.KITS.get(group, ()))))


def powers(stock):
    """Every power an item can have."""
    last, found = SPELLS[stock.game], {0: "None"}
    for n in range(1, last + 1):
        found[n + 1] = areapowers.spell_name(stock, n)
    names = list(found.values())
    for n in range(1, last + 1):  # (Dispel Magic is a wizard's and a priest's)
        if names.count(found[n + 1]) > 1:
            found[n + 1] += " (priest)" if n >= PRIEST_FROM[stock.game] else " (wizard)"
    for n in range(PSIONICS):
        found[last + 2 + n] = areapowers.spell_name(stock, n, True) + " (psionic)"
    if stock.game == "sl":
        found.update({n: f"Adds its charges to {name}" for n, name in SCORES.items()})
    first = found.pop(0)
    return {0: first, **dict(sorted(((n, name) for n, name in found.items() if n < 256 and name.strip("0123456789")),
                                    key=lambda row: row[1].casefold()))}


def people(stock, area):
    """{object: name} of the people and creatures the game puts on map AREA."""
    found = {}
    if stock.filename(area) in stock.files:
        for *_, obj in areas.OBJECT.iter_unpack(stock.region(area).get(("ETAB", area), b"")):
            obj = abs(obj)
            try:
                if dataitems.records(stock.objects["RDFF", obj])[0][0].kind == 2:
                    found[obj] = stock.names.get(obj) or "No name"
            except (KeyError, IndexError, ValueError, struct.error):
                continue
    return dict(sorted(found.items(), key=lambda row: (row[1].casefold(), row[0])))


def item_type(stock, n):
    """Item N's record in the game's table of item types, and N's own."""
    record = dataitems.records(stock.objects["RDFF", n])[0][0].data
    table = stock.objects[ravager.TYPES_CHUNK] if stock.game == "wotr" else stock.scripts["IT1R", 1]
    size = 15 if stock.game == "wotr" else 20
    kind, = struct.unpack_from("<H", record, 10)
    return table[kind * size:(kind + 1) * size], record


def type_slot(stock, kind):
    """The equipment class of item type KIND, one of the mod's own with the rest."""
    from . import areamade
    wake = stock.game == "wotr"
    table, size = areamade.tables(stock, stock.made[1])[0], 15 if wake else 20
    return table[kind * size + (5 if wake else 9)]


def item_rules(stock, n):
    """What item N has where a new item leaves a rule to it: {"material", "slot", "power", "classes"}, by number."""
    typ, record = item_type(stock, n)
    wake = stock.game == "wotr"
    less = 4 if wake else 0  # (areaitems.RULES: Wake's types lack four bytes before the material)
    return {"material": typ[8 - less] & 15, "slot": typ[9 - less], "classes": struct.unpack_from("<H", typ, 16 - less)[0],
            "power": struct.unpack_from("<H", record, 16)[0] if wake else record[15]}
