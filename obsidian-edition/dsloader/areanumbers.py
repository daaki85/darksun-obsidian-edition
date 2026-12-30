"""The numbers a new map's parts keep from one start to the next.

A save made on a new map holds numbers the Loader gave out: each talk and trigger by its row in the game's
table of script entries (GPLI), each person and thing by its object, what was searched by its bit of a saved
word, each item by its slot, a creature's own list of spells by its spell set. The Loader builds the maps anew at every start. Were the numbers given in building order, one
more map, person or trigger would move all that come after it, and a save would find another's talk or
goods in its place. So a number once given stays with its part, and is never given to another.

So that the maps that ship keep theirs whatever maps a player has, the two take from ranges of their own.

The numbers of the maps that ship are in areas/GAME-numbers.json with their file names, made by this module's command after a change
to a map and shipped with it. A player's own maps have theirs in the Loader's dos folder, and a copy beside the
saves that need them (fetch, leave): a new version of the Loader is a new folder.

    python -m dsloader.areanumbers GAMEFOLDER [--other OTHERFOLDER]
"""
import json
import os
from pathlib import Path

from . import gff, ownfiles

ENTRY, OBJECT, WORD, ITEM, FIND, LIST = KINDS = "entry", "object", "word", "item", "find", "list"
# Rows of the table of script entries. The game looks a row up by its number, so they need not follow on from its
# own, or from those of the Loader's other scripts, whose count moves with the Options tab.
SHIPPED_ENTRIES, OWN_ENTRIES = range(20000, 26000), range(26000, 32000)

# A player's own maps' objects, by the ranges the kinds of them are taken from: figures, scenery, scenery with a shade and
# scenery put on the game's own maps, Wake's fixtures and actors, gifts. The rest is the shipped maps'. A door's pairs are
# too few to be parted: the shipped maps take them from one end, a player's from the other (areastory.door_numbers).
OWN_OBJECTS = range(6500, 8000), range(14000, 16000), range(17000, 19000), range(26000, 29000)

# The shipped maps' items leave the low slots to the player's: 2.21.7, which shipped no map, gave a player's items 0, 1, 2
# and on, and a save's sword was one of ours then. An item with a type of its own needs a slot up to TYPED_LAST
# (areaitems.TYPE_FIRST and it are a byte), so ours take those from there down, and the others the ones after it. A
# player's go up from 0 to OWN_LAST, then on from 200.
TYPED_LAST, OWN_LAST = 84, 66
SHARED, OWN_SHARED = 0, -1  # The "areas" of the items and saved words that several maps share.
LEFT = -2  # ... and of the items, as "AREA/NAME", of a player's map whose area another map has now
UNUSED = "0/unused "  # An older Loader's list with a gap in it gave one slot twice: what fills it (reserved).


def shipped_file(game):
    from . import areas
    return areas.LAYOUTS / f"{game}-numbers.json"


def own_file(dos, game):
    return Path(dos) / f"{game}-area-numbers.json"


def whole(path):
    """The numbers in PATH: {area: {kind: {part: number}}}, and none where there is no such file. An OSError where it
    can't be read for now, a ValueError where it is damaged: other numbers given in the place of those would have a
    save find another map's talk and goods."""
    return _numbers(path, _data(path))


def _data(path):
    data = ownfiles.read(path)
    try:
        data = {} if data is None else json.loads(data)
        if not all(isinstance(kinds, dict) for kinds in data.values()):
            raise ValueError("no maps")
        return data
    except (ValueError, AttributeError) as e:
        raise ValueError(f"{path} is damaged") from e


def _numbers(path, data):
    try:
        return {str(int(area)): {kind: {part: int(n) for part, n in kinds.get(kind, {}).items()} for kind in KINDS}
                for area, kinds in data.items()}
    except (ValueError, AttributeError, TypeError) as e:
        raise ValueError(f"{path} is damaged") from e


def _files(path):
    """{area: the file of the map whose numbers PATH has for it}."""
    return {str(int(area)): kinds["file"] for area, kinds in _data(path).items() if isinstance(kinds.get("file"), str)}


def read(path):
    """whole, for who gives no numbers out by them: a damaged file has none."""
    try:
        return whole(path)
    except ValueError:
        return {}


def _kept(path, read=whole):
    """What READ finds in a player's own PATH, or a LaunchError that says what to do."""
    from . import launch
    try:
        return read(path)
    except (OSError, ValueError) as e:
        why = "it is damaged" if isinstance(e, ValueError) else e
        raise launch.LaunchError(f"{path}, the numbers your saves know your own maps by, can't be read ({why}). Start "
                                 "again. If that doesn't help, put the file back from a backup. If you have no save on "
                                 "a map of your own, you can delete it.") from e


def shipped_layouts(game):
    """The file names of the maps that ship: a player's own map with the area of one of them gives way to it."""
    return {kinds["file"] for kinds in _data(shipped_file(game)).values() if "file" in kinds}


def shipped_words(game):
    """{saved number: (file, part)} of what the maps that ship took for themselves: their layouts don't name it.
    What they share has no file ("")."""
    path = shipped_file(game)
    data = _data(path)
    return {n: (data[area].get("file", ""), part) for area, kinds in _numbers(path, data).items() for part, n in kinds[WORD].items()}


def text(maps, files=None):
    out = {area: {kind: parts for kind, parts in maps[area].items() if parts} for area in sorted(maps, key=int)}
    for area, name in (files or {}).items():
        if area in out:
            out[area]["file"] = name
    return json.dumps(out, indent=1, sort_keys=True) + "\n"


def parted(own, ships):
    """OWN, the player's maps' numbers, with the items of a map whose area a shipped one has now put under LEFT."""
    out = {area: kinds for area, kinds in own.items() if area not in ships}
    for area in sorted(own.keys() & ships.keys() - {str(SHARED)}, key=int):
        left = out.setdefault(str(LEFT), {kind: {} for kind in KINDS})[ITEM]
        for part, n in own[area][ITEM].items():
            left.setdefault(f"{area}/{part}", n)
    return out


class Book:
    """The numbers of every map of one game: those that ship, and the player's own maps'."""

    def __init__(self, shipped=None, own=None, files=None):
        self.shipped = shipped or {}
        self.files = {area: name for area, name in (files or {}).items() if area not in self.shipped}  # the player's
        self.used = {}  # {area: the items its map has}, of the maps built
        self.stand = {}  # {file: its area} of the player's maps as they are now (settle)
        self.was = frozenset()  # the areas that those maps say they had before (settle)
        self.heirs = {}  # {an area under LEFT: the file of the player's map that had it} (recognise)
        self.odd = []  # an older Loader's list's items that have another slot here (load)
        self.maps = {**(own or {}), **{area: {kind: dict(parts) for kind, parts in kinds.items()}
                                       for area, kinds in self.shipped.items()}}

    def of(self, area):
        return Numbers(self, str(area))

    def own(self):
        return {area: kinds for area, kinds in self.maps.items() if area not in self.shipped}

    def owner(self, area):
        """The file of the player's map whose numbers AREA's are, or None."""
        return self.files.get(str(area))

    def recognise(self, maps, names, made=None):
        """Before settle: of several of the player's MAPS, {file: its layout}, that are or were on one area, the one its
        numbers belong to, by the items in them (NAMES, {slot: the item's name as last built}). The file noted for the area
        can have another's map by now, the player's own renamed, and an older Loader's list notes no file. Only where one
        alone has such an item, and no trigger or person of it is in the others: else one is a copy of it. A file that is
        still there with an item of that key can also be the player's own, the item given another name: from that one only a
        map that has an item just as it was last built takes them (MADE, {slot: its whole definition}, #1829)."""
        made = made or {}
        def parts(layout):
            return {json.dumps(row, sort_keys=True) for kind in ("triggers", "actors") for row in layout.get(kind, ())}
        groups = {(area, True): kinds.get(ITEM, {}) for area, kinds in self.own().items() if int(area) > 0}
        for part, n in self.maps.get(str(LEFT), {}).get(ITEM, {}).items():
            area, _, name = part.partition("/")
            groups.setdefault((area, False), {})[name] = n
        for (area, here), items in groups.items():
            on = {file: layout for file, layout in maps.items() if area in map(str, (layout["area"], *layout.get("was", ())))}
            noted = maps.get(self.files.get(area)) if here else None
            stays = noted is not None and str(noted["area"]) == area and noted.get("items", {}).keys() & items.keys()
            mine = [file for file, layout in on.items() if any(
                (n in made and layout.get("items", {}).get(name) == made[n]) if stays else
                (n in names and layout.get("items", {}).get(name, {}).get("name") == names[n]) for name, n in items.items())]
            if (len(on) > 1 and len(mine) == 1 and mine[0] not in self.files.values()
                    and all(parts(on[mine[0]]).isdisjoint(parts(on[file])) for file in on.keys() - {mine[0]})):
                (self.files if here else self.heirs)[area] = mine[0]

    def settle(self, areas, was=()):
        """AREAS, {file: its area} of the player's maps as they are now: each map's numbers go where it has gone. Its file
        says whose they are: another's put on its area, while it got a free one, took them for its own. WAS: the areas
        that any of them says it had before."""
        self.stand, self.was = dict(areas), frozenset(was)
        moves = {old: str(areas[name]) for old, name in self.files.items()
                 if name in areas and str(areas[name]) != old and str(areas[name]) not in self.shipped}
        gone = {old: (self.maps.pop(old, None), self.files.pop(old)) for old in moves}
        for old, (kinds, name) in gone.items():
            area = moves[old]
            if area in self.maps:  # (a map no longer there had it)
                left = self.maps.setdefault(str(LEFT), {kind: {} for kind in KINDS})[ITEM]
                for part, n in self.maps[area].get(ITEM, {}).items():
                    left.setdefault(f"{area}/{part}", n)
            if kinds is not None:
                self.maps[area], self.files[area] = kinds, name

    def turn(self, name, moved):
        """When the player's map in file NAME is built among those of theirs, as a key to sort by: first the maps whose
        numbers are known, as another that says it was on one's area (MOVED, inherit) may have only what that one leaves.
        A map on an area that is another's comes last: the saves know that other."""
        whose = self.owner(self.stand[name]) if name in self.stand else None
        return 0 if whose == name else 3 if whose else 1 + moved

    def held(self, area, but):
        """Whether a map is on AREA, other than the one on BUT, that isn't built (yet, or at all): its numbers are its own."""
        return area != but and area not in self.used and int(area) in self.stand.values()

    def reserved(self):
        """The items of the player's maps as an older Loader keeps them, should one be started here again. It gives a new
        one the slot after as many as it has: with none left out below the last, that is a free one."""
        out = {}
        for area, kinds in self.own().items():
            for part, n in kinds.get(ITEM, {}).items():
                out[part if area == str(LEFT) else f"{'shared' if area == str(OWN_SHARED) else area}/{part}"] = n
        gaps = set(range(max(out.values(), default=-1) + 1)) - set(out.values())
        return {**out, **{f"{UNUSED}{n}": n for n in sorted(gaps)}}


class Numbers:
    """One map's numbers while it is built. Those it gives out are the book's once keep() is called: a map that
    can't be built leaves none behind."""

    def __init__(self, book=None, area="0"):
        self.parted = book is not None
        self.book = book or Book()
        self.area = area
        kinds = self.book.maps.get(area, {})
        self.parts = {kind: dict(kinds.get(kind, {})) for kind in KINDS}
        self.used = {kind: set() for kind in KINDS}
        self.shared = {}  # {(SHARED or OWN_SHARED, kind): {part: number}} it gave out for several maps, until keep()
        self.inherited = []  # the parts of LEFT's that are this map's now
        self.taken = []  # ... and those another area's numbers still had, as (area, part)
        self.others = {kind: {n for other, theirs in self.book.maps.items() if other != area
                              for n in theirs.get(kind, {}).values()} if kind != FIND else set() for kind in KINDS}
        # (a find is a bit in its own map's words)

    @property
    def ships(self):
        return self.area in self.book.shipped

    def take(self, kind, part, candidates, free=lambda n: True):
        """The number of PART: its own from before while that is still free, else the first of CANDIDATES that is
        free and no other part ever had. A second part of one name is "NAME #2". None when all are taken."""
        name, copy = part, 1
        while name in self.used[kind]:
            copy += 1
            name = f"{part} #{copy}"
        self.used[kind].add(name)
        number = self.parts[kind].get(name)
        if number is None or number in self.others[kind] or not free(number):
            given = self.others[kind] | set(self.parts[kind].values())
            number = next((n for n in self.placed(kind, candidates) if n not in given and free(n)), None)
            if number is not None:
                self.parts[kind][name] = number
        return number

    def placed(self, kind, candidates):
        """CANDIDATES, those of an object for this kind of map first (OWN_OBJECTS): with none of them left, the others."""
        if kind != OBJECT or not self.parted:
            return candidates
        candidates = list(candidates)
        mine = [n for n in candidates if any(n in own for own in OWN_OBJECTS) != self.ships]
        kept = set(mine)
        return [*mine, *(n for n in candidates if n not in kept)]

    def held(self, kind, *but):
        """The numbers that other maps have, and this one's other parts than BUT."""
        return self.others[kind] | {n for part, n in self.parts[kind].items() if part not in but}

    def apart(self, kind):
        """The numbers that several maps share, the shipped maps' and the player's, this build's own among them."""
        both = self.book.of(SHARED), self.book.of(OWN_SHARED)
        for numbers in both:
            numbers.parts[kind].update(self.shared.get((numbers.area, kind), {}))
        return both

    def common(self, kind, name):
        """The shared numbers that NAME belongs to: the shipped maps' when this map ships or they have it already."""
        shipped, own = self.apart(kind)
        return shipped if self.ships or name in shipped.parts[kind] and name not in own.parts[kind] else own

    def share(self, common, kind, name, number):
        """NUMBER is NAME's in COMMON, for every map, once this one is kept."""
        self.shared.setdefault((common.area, kind), {})[name] = number

    def item(self, name, shared=False, typed=False, was=()):
        """The slot of a map's new item, 0 to 299. A SHARED one has one slot for every map: the shipped maps' is
        kept under area 0, the player's under -1. TYPED: with a type of its own. The player's go up from 0, the
        shipped maps' have places of their own (TYPED_LAST). WAS: the areas the map had before (arearenumber.move)."""
        mine = self.common(ITEM, name) if shared else self
        given = {n for numbers in (self, *self.apart(ITEM)) if numbers.area != mine.area
                 for n in numbers.parts[ITEM].values()}
        typed_first = [*range(TYPED_LAST, -1, -1), *range(TYPED_LAST + 1, 300)]
        plain_first = [*range(TYPED_LAST + 1, 300), *range(TYPED_LAST, -1, -1)]
        own_first = [*range(OWN_LAST + 1), *(() if typed else range(200, 300)), *range(OWN_LAST + 1, 300 if typed else 200)]
        order = own_first if not self.ships else typed_first if typed else plain_first
        if not self.ships and not shared and name not in self.parts[ITEM]:
            self.inherit(name, was)
        slot = mine.take(ITEM, name, order, lambda n: n not in given)
        if shared and slot is not None:
            self.share(mine, ITEM, name, slot)
        return slot

    def inherit(self, name, was=()):
        """The slot that NAME had while its map was on an area that another map has now, if one is left: the editor
        gave the map another area, and the saves know the item by it. Two such maps can each have a NAME: WAS tells. A
        friend's map can say the same of its area, so what a map there now has stays with that one (Book.turn)."""
        for area in map(str, reversed(list(was))):  # (whose map there it was, no file told)
            theirs = self.book.maps.get(area, {}).get(ITEM, {})
            if (area not in self.book.shipped and name in theirs and name not in self.book.used.get(area, ())
                    and not self.book.held(area, self.area)):
                self.taken.append((area, name))
                self.parts[ITEM][name] = theirs[name]
                self.others[ITEM].discard(theirs[name])
                return
        left = self.book.maps.get(str(LEFT), {}).get(ITEM, {})
        parts = [part for part in sorted(left) if part.partition("/")[2] == name and part not in self.inherited
                 and self.book.stand.get(self.book.heirs.get(part.partition("/")[0])) in (None, int(self.area))]
        mine = [part for part in parts if part.partition("/")[0] in map(str, was)]
        # (one that doesn't say where it was: not what a map still waiting there for a free number had, nor one that says
        # it was there: a map made since the update would have its items)
        free = [] if was else [part for part in parts for area in [part.partition("/")[0]]
                               if area not in self.book.was and not self.book.held(area, self.area)]
        part = next(iter(mine or free), None)
        if part is not None:
            self.inherited.append(part)
            self.parts[ITEM][name] = left[part]
            self.others[ITEM].discard(left[part])

    def item_of(self, area, name):
        """The slot of map AREA's own item NAME, which another map holds too. None: it has none."""
        return self.book.maps.get(str(area), {}).get(ITEM, {}).get(name)

    def moved(self, kind, places):
        """The part names for PLACES, a list of (what it is, where it stands). One moved since keeps its number: a
        place not in the book takes over a name of the same thing whose own place is empty now."""
        names = [f"{what} @{where}" for what, where in places]
        parts, left = self.parts[kind], {}
        for name in parts:
            if name not in names and " @" in name:
                left.setdefault(name.rpartition(" @")[0], []).append(name)
        for (what, _), name in zip(places, names):
            if name not in parts and left.get(what):
                parts[name] = parts.pop(left[what].pop(0))
        return names

    def retired(self, kind):
        """The numbers of parts this build no longer has. A save can still name them."""
        return sorted(n for part, n in self.parts[kind].items() if part not in self.used[kind])

    def entries(self):
        return SHIPPED_ENTRIES if self.ships else OWN_ENTRIES

    def keep(self):
        self.book.maps[self.area] = self.parts
        self.book.used[self.area] = self.used[ITEM]
        for area, part in self.taken:
            self.book.maps[area][ITEM].pop(part, None)
        for part in self.inherited:
            self.book.maps[str(LEFT)][ITEM].pop(part, None)
        for (area, kind), parts in self.shared.items():
            self.book.maps.setdefault(area, {}).setdefault(kind, {}).update(parts)


def load(dos, game):
    """An OSError or a ValueError where a file of them can't be read: then no map is built (areas.install says so)."""
    ships = whole(shipped_file(game))
    own = parted(whole(own_file(dos, game)), ships)
    from . import areaitems
    before, odd = bool(own), []
    kept = {n for kinds in own.values() for n in kinds[ITEM].values()}
    for name, slot in areaitems.read(dos, game).get("reserved", {}).items():  # (as an older Loader kept them)
        area, _, item = name.partition("/")
        if name.startswith(UNUSED):
            continue
        if area in ships:
            area, item = str(LEFT), name
        kinds = own.setdefault(str(OWN_SHARED) if area == "shared" else area, {kind: {} for kind in KINDS})
        if before and area != str(LEFT) and kinds[ITEM].get(item, slot) != slot:
            odd.append(name)
        if slot not in kept:  # (else taken in at an earlier start, its map on another area by now perhaps)
            kinds[ITEM].setdefault(item, slot)
            kept.add(slot)
    book = Book(ships, own, _files(own_file(dos, game)))
    book.odd = odd
    return book


def save(book, dos, game):
    path = own_file(dos, game)
    own = book.own()
    data, there = text(own, book.files).encode(), ownfiles.read(path)
    if there != data and (own or there is not None):
        gff.write_atomic(str(path), data)


def beside(game_dir, game):
    """The copy of the player's own maps' numbers that goes with the saves of the game in GAME_DIR."""
    from . import ownsaves
    base = os.environ.get(ownsaves.SAVES_ENV)  # (as ownsaves.folder, which has to look which game it is)
    return own_file(os.path.join(base, ownsaves.NAMES[game == "wotr"]) if base else game_dir, game)


def fetch(game_dir, dos, game):
    """Before the maps are built: the numbers kept beside the saves brought into DOS, the Loader's folder. They go
    first, as the saves were made with them (#1517). Where the saves have a folder of their own, the game folder's come next,
    for its saves are brought there (ownsaves.bring). Another Loader folder can have given one of them to another
    part: that part gets a new one."""
    from . import launch
    try:
        ships = whole(shipped_file(game))
    except (OSError, ValueError) as e:
        raise launch.LaunchError(f"{e}. Start again. If that doesn't help, unpack Obsidian Edition again over this folder") from e
    maps, by_the_saves = {}, list(dict.fromkeys([beside(game_dir, game), own_file(game_dir, game)]))
    for path in by_the_saves:
        _add(maps, parted(_kept(path, read if maps else whole), ships))
    here = _kept(own_file(dos, game), read if maps else whole)
    if not maps:
        return
    _add(maps, parted(here, ships))
    if maps != here:
        files = {}
        for path in [own_file(dos, game), *reversed(by_the_saves)]:
            files.update(_known(path))
        gff.write_atomic(str(own_file(dos, game)), text(maps, files).encode())


def _add(maps, more):
    """The parts of MORE that MAPS lacks put in it, but for those whose number another part has there."""
    given = {kind: {n for kinds in maps.values() for n in kinds[kind].values()} for kind in KINDS}
    for area, kinds in more.items():
        mine = maps.setdefault(area, {kind: {} for kind in KINDS})
        for kind, parts in kinds.items():
            taken = set(mine[kind].values()) if kind == FIND else given[kind]  # (a find is a bit in its own map's words)
            mine[kind].update({part: n for part, n in parts.items() if part not in mine[kind] and n not in taken})


def _known(path):
    try:
        return _files(path)
    except ValueError:  # (damaged: read has none of it either)
        return {}


def leave(game_dir, dos, game):
    """After a start has built the maps: its numbers for the player's own copied beside the saves. A folder that
    can't be written to stops no start, as the Loader's folder has them: what to tell the player then, or of an older
    Loader's list that was put in later and says otherwise (load), or of saves made with other numbers (mixed), else None."""
    said = mixed(game_dir, dos, game)
    try:
        odd = load(dos, game).odd
        if odd:
            said = (f"{said} " if said else "") + (
                    f"This version gave {len(odd)} items on your own maps different numbers from the ones in "
                    f"dos/{game}-area-items.json. The game uses this version's numbers. If items in your saves "
                    f"have turned into others, close the game and the Loader, delete {own_file(dos, game)} and "
                    f"{beside(game_dir, game)}, and start again. The Loader then uses the numbers in that file.")
    except (OSError, ValueError):
        pass  # (what couldn't be read is said as the maps are built)
    try:
        maps, path = read(own_file(dos, game)), beside(game_dir, game)
        if maps and read(path) != maps:
            gff.write_atomic(str(path), text(maps, _known(own_file(dos, game))).encode())
    except OSError as e:
        return ("The Loader couldn't copy the numbers of the items and people on your own maps beside your saves "
                f"({e.strerror or e}). The game you are starting still has the right numbers, and the next start "
                "tries the copy again. Until that works, a new Loader folder would give them other numbers.")
    return said


def mixed(game_dir, dos, game):
    """What to tell the player of saves just copied to a folder of the saves' own (ownsaves.bring) that were made with
    another mod folder, which gave parts of the player's maps other numbers: one number can be two people's. Else None."""
    from . import ownsaves
    saves = [name for name in ownsaves.BROUGHT if name.endswith(".SAV")]
    if not saves or beside(game_dir, game) == own_file(game_dir, game):
        return None
    try:
        ships = whole(shipped_file(game))
        theirs, ours = (parted(whole(own_file(folder, game)), ships) for folder in (game_dir, dos))
    except (OSError, ValueError):
        return None  # (what couldn't be read is said as the maps are built)
    if all(ours.get(area, {}).get(kind, {}).get(part) == n
           for area, kinds in theirs.items() for kind, parts in kinds.items() for part, n in parts.items()):
        return None
    return (f"These saves were copied from the game's folder: {', '.join(saves)}. They were made with another folder of the "
            "mod, which numbered the people and things on your own maps in another way. On those maps somebody can have another's talk "
            "or goods in them. The saves in the game's folder are as they were: play those with the mod's folder that made them.")


def record(game, folder, other=None):
    """The shipped maps' numbers brought up to date: the game's copies made in a folder of their own, as a start
    makes them. The numbers already given stay. Returns the file's text."""
    import tempfile
    from unittest import mock
    from . import areanumbers, areas, launch, ravager  # (itself: run as a command, this is another copy)
    path = shipped_file(game)
    maps = read(path)
    files = {}
    for layout_file, layout in areas.saved_layouts(game, staged=False):
        files[str(layout["area"])] = layout_file.name
        maps.setdefault(str(layout["area"]), {kind: {} for kind in KINDS})
    made = []
    with tempfile.TemporaryDirectory() as dos, mock.patch.object(launch, "DOS_DIR", dos), \
            mock.patch.object(areanumbers, "load", lambda *_: Book(maps)), \
            mock.patch.object(areanumbers, "save", lambda book, *_: made.append(book)):  # (the one the maps were built with)
        problem = (ravager.prepare(folder, dos, {}, other) if game == "wotr" else
                   launch.prepare_patched_game(folder, {}))
        if problem or areas.LEFT_OUT:
            raise SystemExit(problem or "\n".join(areas.LEFT_OUT))
    return text(made[-1].maps if made else maps, files)


def main():
    import argparse
    from . import ravager
    parser = argparse.ArgumentParser(description="Bring the shipped maps' numbers up to date.")
    parser.add_argument("folder")
    parser.add_argument("--other")
    args = parser.parse_args()
    game = "wotr" if ravager.is_wotr_dir(args.folder) else "sl"
    shipped_file(game).write_text(record(game, args.folder, args.other), encoding="utf-8", newline="\n")
    print(shipped_file(game))


if __name__ == "__main__":
    main()
