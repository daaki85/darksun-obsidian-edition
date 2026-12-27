"""The Journal's quests of the area editor's maps: a layout's `quests`, read beside quests.py's own table."""
import json
import time

from . import areas, areastory, quests

CONDITIONS = ("given", "done", "steps")
PLAIN = {"name", "place", "told", "ended"}
LOOK = 2
_read = {}  # {a layout's path: ({it and each map whose flags it shares: time and size}, (area, name, quests))}
_maps = {}  # {game: (when, the folder, what maps gave)}


def names(node):
    """The flags and counters a quest reads."""
    return [test if isinstance(test, str) else test[0] for key in CONDITIONS for test in node.get(key, [])]


def condition(test, flags, counters):
    """What holds for a flag's name, or for ["a counter", at least]."""
    if isinstance(test, str):
        if test not in flags:
            raise ValueError(f'There is no flag called "{test}"')
        word, bit = areastory.location(flags[test])
        return quests.N(word, 1) if bit is None else quests.B(word, bit)
    if not (isinstance(test, list) and len(test) == 2 and isinstance(test[0], str)):
        raise ValueError("Give a flag's name, or a counter and a number")
    if test[0] not in counters:
        raise ValueError(f'There is no counter called "{test[0]}"')
    return quests.N(counters[test[0]], areas.number(test[1], 1, 32767))


def compiled(layout, file=""):
    """LAYOUT's quests as the Journal keeps them, or ValueError for one that it couldn't show."""
    nodes = layout.get("quests", [])
    if not isinstance(nodes, list):
        raise ValueError("Expected a list of quests")
    if not nodes:
        return ()
    flags = {**layout.get("flags", {}), **areastory.shared_flags(layout["game"], layout)}
    found = []
    for i, node in enumerate(nodes):
        if not isinstance(node, dict) or node.keys() - PLAIN - set(CONDITIONS):
            raise ValueError("A quest has a name, place, told, ended, given, done and steps")
        name = node.get("name")
        if not isinstance(name, str) or not name.strip() or any(not isinstance(node.get(k, ""), str) for k in PLAIN):
            raise ValueError("Give the quest a name")
        held = {}
        for key in CONDITIONS:
            tests = node.get(key, [])
            if not isinstance(tests, list):
                raise ValueError(f"{name}: expected a list of flags")
            try:
                held[key] = tuple(condition(test, flags, layout.get("counters", {})) for test in tests)
            except ValueError as error:
                raise ValueError(f"{name}: {error}") from None
        if not held["done"] or not node.get("ended"):
            raise ValueError(f"{name}: say what finishes the quest, and what the Journal says then")
        if held["given"] and not node.get("told"):
            raise ValueError(f"{name}: say what the Journal tells while the quest is open")
        found.append(quests.Quest(f"{file}/{i}", name, node.get("place") or layout.get("name") or "New map",
                                  node["ended"], node.get("told", ""), ours=True, **held))
    return tuple(found)


def _stamp(path):
    """A file's time and size, or None for one that isn't there."""
    try:
        info = path.stat()
    except OSError:
        return None
    return info.st_mtime_ns, info.st_size


def _owners(game, layout):
    """Where the maps whose flags LAYOUT shares are looked for (areastory.shared_flags)."""
    shared = layout.get("shared")
    return {folder / game / owner for owner in (shared.values() if isinstance(shared, dict) else ()) if isinstance(owner, str)
            for folder in (areas.LAYOUTS, *areastory.STAGED)}


def maps(game):
    """[(area, its name, its quests)] of every map in the Loader's areas folder, looked at again after LOOK
    seconds. A map with a quest that can't be shown has none."""
    when, folder, found = _maps.get(game, (None, None, ()))
    if when is not None and folder == areas.LAYOUTS and time.monotonic() - when < LOOK:
        return found
    found = []
    for path in sorted((areas.LAYOUTS / game).glob("*.json")):
        try:
            stamps = _read[path][0] if path in _read else {path: None}
            if stamps[path] is None or any(_stamp(file) != stamp for file, stamp in stamps.items()):
                stamps = {path: _stamp(path)}
                layout = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(layout, dict) or type(layout.get("area")) is not int or layout.get("game", game) != game:
                    continue
                stamps.update((owner, _stamp(owner)) for owner in _owners(game, layout))  # (before they are read)
                try:
                    made = compiled({"game": game, **layout}, path.stem)
                except (ValueError, TypeError, AttributeError, KeyError):
                    made = ()
                name = layout.get("name")
                _read[path] = stamps, (layout["area"], name if isinstance(name, str) else "", made)
        except (OSError, ValueError):
            continue
        found.append(_read[path][1])
    _maps[game] = time.monotonic(), areas.LAYOUTS, tuple(found)
    return _maps[game][2]


def table(game):
    return tuple(quest for _, _, made in maps(game) for quest in made)


def place(area, game):
    """The name of the added map that is AREA, or "" for one of the game's own."""
    return next((name for n, name, _ in maps(game) if n == area), "")
