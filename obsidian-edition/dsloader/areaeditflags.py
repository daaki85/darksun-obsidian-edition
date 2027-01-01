"""Flags and counters made where they are first named: on the Quest flags page, or by a script that uses a new one."""
import difflib
import json
from tkinter import messagebox

from . import areastory

DRAWN = {"tiles", "grid", "objects", "flags", "counters", "shared", "items", "sheet"}  # (they name no flags, and are long)

MADE = "Nightfall"  # the flag made for the lanes of that page


def reserved(name):
    """NAME is one the build keeps for itself."""
    return name.startswith(("Deaths: ", "Finds ")) or name in areastory.TALK_WORDS


def make(page, name, kind="flag"):
    """Add a "flag", a "counter" or a "visit" flag (a whole number, for Visits and the night) called NAME."""
    data = page.data
    flags, counters = data.setdefault("flags", {}), data.get("counters", {})
    if not name or name in flags or name in counters or name in data.get("shared", {}) or reserved(name):
        raise ValueError("Use a new name.")
    claims = areastory.validate_flags(page.stock, flags, page.taken, counters)
    if kind != "flag":
        data.setdefault("flags" if kind == "visit" else "counters", {})[name] = areastory.free_counter(page.stock, page.taken, claims)
        return name
    free = areastory.free_flags(page.stock, {**page.taken, **claims})
    if not free:
        raise ValueError(areastory.NO_FLAGS)
    word, bit = free[0]
    flags[name] = {"number": word, "bit": bit}
    return name


def unused(data, name):
    """NAME, or NAME 2 and so on if the map has one."""
    used = {*data.get("flags", {}), *data.get("counters", {}), *data.get("shared", {})}
    return next(words for n in range(1, len(used) + 2) if (words := name if n == 1 else f"{name} {n}") not in used)


def idle(data):
    """The flags of the map that nothing in it names yet."""
    words = json.dumps({key: value for key, value in data.items() if key not in DRAWN})
    return [name for name in data.get("flags", {}) if json.dumps(name) not in words]


def named(node, found=None):
    """{name: "flag" or "counter"} for each that NODE, a layout or a part of one, sets or tests."""
    found = {} if found is None else found
    if isinstance(node, list):
        for each in node:
            if isinstance(each, (dict, list)):
                named(each, found)
    elif isinstance(node, dict):
        for key, value in node.items():
            if key in DRAWN:
                continue
            if key in ("set", "clear", "if", "unless", "given", "done", "steps"):
                for test in value if isinstance(value, list) else [value]:
                    if isinstance(test, str):
                        found.setdefault(test, "flag")
                    elif isinstance(test, list) and test and isinstance(test[0], str):
                        found[test[0]] = "counter"  # (a quest's: [the counter, how many])
            elif key in ("add", "sub", "setcount", "count") and isinstance(value, list) and value and isinstance(value[0], str):
                found[value[0]] = "counter"
            if isinstance(value, (dict, list)):
                named(value, found)
    return found


def missing(data):
    """Those of `named` that nobody has made."""
    there = {*data.get("flags", {}), *data.get("counters", {}), *data.get("shared", {})}
    return {name: kind for name, kind in named(data).items() if name not in there and not reserved(name)}


def offer(page, known=()):
    """Ask about each flag and counter the scripts name and the map lacks, and make it. KNOWN: those missing since before.
    Raises if one is not to be made: its name is wrong, and the page stays."""
    for name, kind in missing(page.data).items():
        if name in known:
            continue
        there = [*page.data.get("flags" if kind == "flag" else "counters", {}), *(page.data.get("shared", {}) if kind == "flag" else ())]
        near = difflib.get_close_matches(name, there, 1)
        words = f'There is no {kind} called "{name}" yet. Make it?' + (f'\n\nThere is one called "{near[0]}".' if near else "")
        if not messagebox.askyesno(f"A new {kind}", words, parent=page.window):
            raise ValueError(f'Change "{name}" to a {kind} this map has.')
        make(page, name, kind)
