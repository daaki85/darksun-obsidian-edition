"""Free numbers for a map whose own were taken since it was made: the maps that ship took most of the area numbers
an earlier version's editor gave out, and the first of its quest flags."""
import copy

from . import areas, areaset, areastory

AUTOMATIC = "Deaths: ", "Finds ", *areastory.TALK_WORDS  # (counters the build makes, and makes again)


def clashes(stock, layout, path):
    """(the file that has LAYOUT's area number or None, the names of its flags and counters that another map has, or
    that the Loader keeps for itself by now). PATH: its own file."""
    dst = layout["area"]
    owner = next((other.name for other, data in areas.saved_layouts(stock.game, path) if data["area"] == dst), None)
    taken = areastory.reservations(stock.game, path)
    names = [name for table in ("flags", "counters") for name, value in layout.get(table, {}).items()
             if name not in areastory.TALK_WORDS and not taken.keys().isdisjoint(areastory.spans(value, name))]
    names = list(dict.fromkeys([*names, *areastory.misplaced(layout), *areastory.outside(stock, layout)]))
    return owner if dst in areas.FREE[stock.game] else None, names


def renumbered(stock, layout, path):
    """A copy of LAYOUT with free numbers in place of those another map has."""
    owner, names = clashes(stock, layout, path)
    layout = copy.deepcopy(layout)
    if owner:
        free = [slot.number for slot in areas.slots(stock, path) if slot.free]
        if not free:
            raise ValueError("No free areas")
        move(layout, free[-1])
    taken = areastory.reservations(stock.game, path)
    tables = [layout.get(table, {}) for table in ("flags", "counters")]
    for name in areastory.TALK_WORDS:  # (2.21.7 gave each map two numbers for them: the build finds the pair all share)
        tables[1].pop(name, None)
    flags, counters = ({name: value for name, value in table.items() if name not in names} for table in tables)
    claims = areastory.validate_flags(stock, flags, taken, counters)
    for table in tables:
        for name in [name for name in table if name in names]:
            if name.startswith(AUTOMATIC):
                del table[name]
                continue
            if areastory.location(table[name])[1] is None:
                table[name] = areastory.free_counter(stock, taken, claims)
            else:
                free = areastory.free_flags(stock, {**taken, **claims})
                if not free:
                    raise ValueError(areastory.NO_FLAGS)
                table[name] = dict(zip(("number", "bit"), free[0]))
            claims.update(dict.fromkeys(areastory.slots(table[name], name), name))
    return layout


def move(layout, area):
    """LAYOUT on the free number AREA, with what it says of itself. It keeps the number it had ("was"), by which the
    saves' items from it are found again (areanumbers.inherit)."""
    old, layout["area"] = layout["area"], area
    layout["was"] = [*layout.get("was", []), old]
    for node in areaset.walk(layout):
        places = [node["move"]] if "move" in node else []
        if isinstance(node.get("send"), dict):
            places.append(node["send"].get("to"))
        for place in places:
            if isinstance(place, list) and place[:1] == [old]:
                place[0] = area
    for shift in layout.get("shifts", []):
        if shift.get("area") == old:
            shift["area"] = area
