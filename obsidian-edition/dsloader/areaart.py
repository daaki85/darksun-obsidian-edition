"""Resolve art references against the two installations. No editor or Pillow dependency."""
import math
import struct
from functools import cached_property, lru_cache

from . import areamade, areanumbers, art, dataitems, game, icons, isles, islesart, ravager, ravdress, ravitems, ravshine, ravtransfer, ssiart, wotrart

TITLES = {"sl": "Shattered Lands", "wotr": "Wake of the Ravager"}


def books(chunks):
    """The Tome of Understanding and the Manual of Quickness in Action where CHUNKS lack them: a shop may sell one."""
    from . import tome, worldgear
    header, made = worldgear.header_numbers(chunks).get(tome.SCROLL_TYPE, 0), {}
    for book in tome.BOOKS:
        if ("OJFF", book.object) not in chunks:
            made.update(tome.object_chunks({**chunks, **made}, header, book))
    return made


def modded(game_id, chunks):
    """What the mod draws anew or adds in its copy of the objects file (icons.py's and ravager.py's), so the
    editor shows, and a map of the other game borrows, what the player sees."""
    from . import celgor, champions, elvenevenings, messengers, monsters, npcgear, ravfigures, ravscripts, tyrfeyrs
    wake = game_id == "wotr"
    steps = ((ravfigures.object_chunks, lambda c: npcgear.object_chunks(c, wake=True), tyrfeyrs.object_chunks,
              lambda c: elvenevenings.object_chunks(c, wake=True), ravscripts.scenery) if wake else
             (our_people, celgor.figure_chunks, champions.body_chunks, elvenevenings.object_chunks, npcgear.object_chunks,
              monsters.object_chunks, messengers.object_chunks, books))
    made = {}
    for step in steps:
        try:
            made.update(step({**chunks, **made}))
        except (ravfigures.FigureError, KeyError, ValueError, IndexError, struct.error):
            pass  # A copy of the game without the pictures this one starts from: it keeps its own.
    return made


def our_people(chunks):
    """Shattered Lands' people of the mod's with numbers of their own: Alhena and the arena's seven champions, with
    the pictures of what they carry."""
    from . import champions, storyitems, worldgear
    made = {key: chunk for key, chunk in storyitems.object_chunks(chunks).items() if key[1] == storyitems.ALHENA}
    gear = worldgear.data_chunks(chunks, {})
    for obj in champions.OBJECTS:
        if ("RDFF", obj) not in gear:
            continue
        made.update((key, gear[key]) for key in (("RDFF", obj), ("OJFF", obj)))
        for row in dataitems.records(gear["RDFF", obj])[0]:
            if row.kind == dataitems.ITEM:
                item = -struct.unpack_from("<h", row.data)[0]
                if ("OJFF", item) in gear:
                    made["OJFF", item] = gear["OJFF", item]
                    picture = "BMP ", struct.unpack_from("<H", gear["OJFF", item], ravitems.OJFF_ICON)[0]
                    if picture in gear:
                        made[picture] = gear[picture]
    return made


def item_names(stock, resources):
    """The names items are given by number."""
    if stock.game == "wotr":
        return [b""] + resources.get(("TEXT", 1000), b"").splitlines()
    raw = stock.scripts.get(("NAME", 1), b"")
    size = game.ITEM_NAME_SIZE
    return [raw[i:i+size] for i in range(0, len(raw), size)]


def object_names(stock, resources):
    """Read just the root record. A chest's inventory is not its name."""
    from . import messengers
    rav = stock.game == "wotr"
    names = dict(enumerate(item_names(stock, resources)))
    if not rav:
        names.update(messengers.NAMES)  # (the count's letter, which the editor's stock has: modded)
    creature = ravager.creature_field(game.CREATURE_NAME) if rav else game.CREATURE_NAME
    item = ravitems.ITEM_NAME if rav else game.ITEM_NAME
    result = {}
    for (kind, obj), chunk in stock.objects.items():
        if kind != "RDFF" or len(chunk) < dataitems.HEADER.size:
            continue
        _, _, tag, _, _, length = dataitems.HEADER.unpack_from(chunk)
        data = chunk[dataitems.HEADER.size:][:length]
        name = b""
        if tag == 2:
            name = data[creature:creature+16]
        elif tag == dataitems.ITEM and len(data) >= item + 2:
            index, = struct.unpack_from("<H", data, item)
            name = names.get(index, b"")
        elif rav and tag == 5:
            name = data[5:21]
        text = name.split(b"\0", 1)[0].decode("cp437").strip()
        if text and text.isprintable():
            result[obj] = text
    return result


def has_art(value):
    if isinstance(value, dict):
        return ("art" in value and "tile" not in value) or any(has_art(v) for v in value.values())
    return isinstance(value, list) and any(has_art(v) for v in value)


def needs_other(value, key=None, game=None):
    if isinstance(value, dict):
        game = game or value.get("game")
        if name := ssiart.key(value):
            return name in ssiart.PICTURES and key in (None, "object") and ssiart.PICTURES[name][0] != game
        return ("game" in value and (key is None or key in value) and
                ("object" in value or "tile" in value)) or any(needs_other(v, key, game) for v in value.values())
    return isinstance(value, list) and any(needs_other(v, key, game) for v in value if isinstance(v, (dict, list)))


# How far apart, in Lab over a run, two areas' ripples can be and still pass for the same ground. The game's own
# areas' are under 8 apart or over 12: mauve silt and the beaches' sand are 24, and one moved to the other glitters.
ALIKE = 10


def ripples(source, target):
    """The colours of Shattered Lands' ripples that can keep their numbers in another area's palette."""
    def apart(run):
        return sum(math.dist(*(ravdress._lab(art.palette_colours(p)[i]) for p in (source, target))) for i in run)
    return {i for run in ravshine.SL_RIPPLES if apart(run) <= ALIKE*len(run) for i in run}


@lru_cache(maxsize=32)
def colours(source, target, reverse, same_game=False):
    """{a colour of SOURCE: the nearest in TARGET}. A still colour never takes one the game cycles: all the pixels
    that did would brighten and dim together."""
    cycling = ravshine.SL_CYCLED if reverse else ravshine.CYCLED
    stable = [(i, c) for i, c in enumerate(art.palette_colours(target)) if i and i not in cycling]
    mapper = ravdress.Colours(art.palette_colours(source), stable, reverse=reverse)
    if same_game:
        # Preserve the SL fire cycle, a ripple of the same ground and identical regional colours.
        kept = cycling.difference(*ravshine.SL_RIPPLES) | ripples(source, target) if reverse else cycling
        mapper.cycle = lambda i: i if i in kept or (i not in cycling and
                                                    source[i*3:i*3+3] == target[i*3:i*3+3]) else None
    return {i: mapper(i) for i in range(256)}


def picture(chunk, mapping):
    """Packed sequel frames need transparency restored before encoding for SL."""
    from .sprites import encode_frames
    count, = struct.unpack_from("<H", chunk, 4)
    offsets = struct.unpack_from(f"<{count}I", chunk, 6)
    tags = [chunk[pos+4:pos+9] for pos in offsets]
    if not any(tag in (art.PLANAR, wotrart.PLNR) for tag in tags):
        return icons.recolour_frames(chunk, mapping)
    frames = []
    for i, tag in enumerate(tags):
        if tag == wotrart.PLNR:
            rows = wotrart.decode_plnr(chunk, i)
        elif tag == art.PLANAR:
            rows = art.decode_packed(chunk, i)[2]
        else:
            rows = art.decode_frame(chunk, i)[2]
        frames.append([[mapping[p] if p else None for p in row] for row in rows])
    return encode_frames(frames)


def animation(script, reverse):
    if not reverse:
        return ravdress.wr_script(script, b"")
    slots = struct.unpack_from(f"<{ravdress.SLOTS}H", script)
    out = bytearray(script)
    for i, slot in enumerate(slots):
        if slot == ravdress.WR_NONE:
            struct.pack_into("<H", out, i*2, 0)
    for i in range(ravdress.SLOTS*2 + 2, len(out), ravdress.STEP):
        out[i] &= ~ravdress.WR_PARTY_FLAG
    return bytes(out)


FOUNTAINS = {2951: 50, 908: 67}


def fountain_art(stock, palette, original=None):
    """Remap regional colours for the picker or one placed object."""
    result = {}
    if stock.game == "wotr":
        for obj, area in FOUNTAINS.items():
            if original is not None and obj != original:
                continue
            source = stock.region(area)["PAL ", area]
            if source != palette:
                pic, = struct.unpack_from("<H", stock.objects["OJFF", obj], 12)
                key = ("BMP ", pic)
                result[key] = picture(stock.objects[key], colours(source, palette, False, same_game=True))
    return result


# Shattered Lands scenery has the shade it throws drawn in, in the colours of its own region's ground.
# On a map with another palette those numbers are green, pink or cream. Each set moves whole runs of
# them, (first, past the last): new first, to the colours of that map's shaded ground.
CAVE = (10149, 10158, 10159, 10160, 10162, 10165)  # Pillars and slabs of region 31.
# Cacti and their loose shadow (9009), tufts, rocks, broken pillars and torch of the orange sands.
SAND = (9004, 9007, 9009, 9010, 9013, 9014, 9021, 9039, 9054, 9093, 9099, 9100, 9216, 9238)
BRUSH = (9008,)
DRAWN_SHADE = {
    11: {CAVE: {(80, 86): 86}},
    30: {CAVE: {(80, 86): 98}},
    35: {CAVE: {(80, 86): 98}},
    7: {SAND: {(88, 104): 112}},
    9: {SAND: {(88, 96): 84}, BRUSH: {(119, 123): 103}},
}


def recoloured(layout):
    """{object: the area whose colours it was drawn for}, from the layout's "recolour".

    A negative area is one of the other game's."""
    return {n: int(area) for area, objects in layout.get("recolour", {}).items() for n in objects}


def borrowed(rows):
    return {r[-1]["object"] for r in rows if r and isinstance(r[-1], dict) and "object" in r[-1]}


def standing(stock, layout):
    """The other game's fixtures (a torch, shutters, a well) that stand on the map and have nothing written
    for them. Each takes a fixture's record of this game (Imports.fixture), for an item's would make it a
    gem to pick up."""
    from . import areacheck
    asked = [a["at"] for a in layout.get("actors", []) if not a.keys() & {"use", "switch", "water", "rest"}]
    found = borrowed(row for _, row in layout.get("objects", [])) - borrowed(asked)
    return {n for n in found if ("RDFF", n) in stock.other.objects and areacheck.fixture(stock.other, n)}


WATER = {"sl": {1250, 1332, 1340, 1376, 1377}, "wotr": {2951}}  # Wells and fountains.
CAMPS = {"sl": 1310, "wotr": 1317}  # The fire ring a look at which offers rest. The engine knows it by number.


def at_home(stock, layout):
    """LAYOUT with the use its wells and borrowed fire rings have in their own game: a drink, and a rest.
    There a script or the engine sees to it, and neither comes along with the picture."""
    objects = [row for _, row in layout.get("objects", []) if row]
    taken = [a["at"] for a in layout.get("actors", [])]
    closed = layout.get("rest", {}).get("allowed") is False
    added = []
    for row in objects:
        ref = row[-1]
        foreign = isinstance(ref, dict)
        if foreign and ref.get("game") != stock.other_game:
            continue
        game, n = (ref["game"], ref.get("object")) if foreign else (stock.game, abs(ref))
        use = ({"water": {}} if n in WATER[game] else
               {"rest": True} if foreign and n == CAMPS[game] and not closed else None)
        at = [*row[:2], ref if foreign else n]
        if use and at not in taken:
            added.append({"at": at, **use})
    return dict(layout, actors=[*layout.get("actors", []), *added]) if added else layout


def drawn_shade(source, obj):
    """The colour changes for one stock object on a map with this source's palette."""
    return {i: first + i - low for objects, runs in DRAWN_SHADE.get(source, {}).items() if obj in objects
            for (low, high), first in runs.items() for i in range(low, high)}


def shades(layout):
    """{object: {a colour of its picture: this map's}}, from the layout's "drawn shade".

    A map can have ground the source's own palette table knows nothing of. Each row names objects, the
    first colour of the shade in their pictures, and what that colour and the ones after it become."""
    result = {}
    for objects, first, new in layout.get("drawn shade", []):
        if not objects or not 0 < first <= 256 - len(new) or not all(type(v) is int and 0 < v < 256 for v in new):
            raise ValueError("A drawn shade needs objects, their first shade colour and the map's colours, 1 to 255")
        for n in objects:
            result.setdefault(n, {}).update(zip(range(first, 256), new))
    return result


def uneven(stock, layout):
    """Whether the layout lays one of the game's things at another height than its record's (Imports.level)."""
    return any(record and record[10:11] != struct.pack("b", row[2]) for _, row in layout.get("objects", [])
               if row and isinstance(row[4], int) for record in [stock.objects.get(("OJFF", abs(row[4])))])


def local_art(layout):
    """Stock scenery that needs a copy in this map's own colours."""
    placed = {row[-1] for _, row in layout.get("objects", []) if row and isinstance(row[-1], int)}
    listed = {n for n, area in recoloured(layout).items() if area > 0} | shades(layout).keys()
    if layout["game"] == "wotr":
        return placed & (FOUNTAINS.keys() | listed)
    # Placements are negative here, and the actors on them name the plain number.
    return {sign for n in placed if abs(n) in listed or drawn_shade(layout["source"], abs(n)) for sign in (n, -n)}


# An item type's flags (areacheck.item_flags, USES): what USE does by itself.
WORKS, OPENS = 1, 8  # Plays the object's animation, as a torch lit and put out. Shows its contents.
# A plain record of each kind: SL's torch, chest and junk, and Wake's shutters, chest and switch.
FIXTURES = {"sl": {"works": 1233, "opens": 1326, "stands": 2029}, "wotr": {"works": 1088, "opens": 2232, "stands": 1337}}
# What Look calls a thing whose name this game lacks.
NAMED = {"Bones": "Animal Bones", "Body": "Dead Body", "Bust": "Human sculpture", "Campfire": "Fire equipment",
         "Gate": "Portculis", "Sarcophagus": "Ancient coffin", "Switch": "Lever", "Wall": "A Wall",
         "A Wall": "Wall", "Ancient coffin": "Sarcophagus", "Animal Bones": "Bones", "Curtain": "Tapestry",
         "Dead Body": "Body", "Fire equipment": "Campfire", "Human sculpture": "Statue", "Lever": "Switch",
         "Plank bridge": "Bridge", "Portculis": "Gate", "Unusual Fountain": "Fountain", "Wall banner": "Tapestry",
         "Wardrobe": "Cabinet", "Well": "Fountain", "ceramic pot": "Pot"}


class Imports:
    """Private numbers live only in the build. Keep refs for editing the sorted ETAB."""
    def __init__(self, stock, objects=None):
        self.stock = stock
        self.objects = objects
        self.chunks = {}
        self.refs = {}
        self.ids = {}
        self.fountains = {}
        self.figures = {}
        self.sheets = {}
        self.ambush_rows = []
        self.largest_routine = 0
        self.item_ids = {}
        self.installing = False
        self.dos = None  # The Loader's folder a start builds in (else launch.DOS_DIR).
        self.made = {}  # The mod's own items the layout names (areamade): {name: object}...
        self.shown = {}  # ... and {object: the number the games know its item by}, its picture's.
        self.numbers = areanumbers.Numbers()  # What a save knows the map's parts by.
        self.inventory = {}
        self.types = {}
        self.kept = 0
        self.reverse = stock.game == "sl"
        self.area = 0
        self.source = None  # The map whose palette the layout takes.
        self.fixtures = set()  # The other game's objects that stand on the map as part of the place (standing).
        self.rims = {}  # Wake's rims: {(area, picture): object} (arearecast.rims).
        self.cut_parts = {}  # A large piece laid as several pictures: {(object, top, left): object} (islesart.cut).
        self.levelled = {}  # {(object, height): its copy that stands at one height on every visit} (level).
        self.lights = {}  # {object: the torch or lantern that person carries} (arealights).
        self.casts = {}  # {a spell set: the spells of the creatures with it} (areacasts).
        self.donors = {}  # Objects drawn for another map's palette (recoloured).
        self.shades = {}  # The colours their drawn shade takes here (shades).
        self.folded = {}  # Ground pictures shown as another one, on a map with too many (areatiles.fold).

    def resolve(self, value):
        if isinstance(value, dict):
            if set(value) == {"item"}:
                if value["item"] not in self.item_ids:
                    raise ValueError(f"Unknown area item {value['item']}")
                return self.item_ids[value["item"]]
            if set(value) == {"made"}:
                return areamade.place(self, value["made"])
            if "art" in value and "tile" in value:
                return value
            if "art" in value:
                for obj, ref in self.refs.items():
                    if ref == value:
                        return obj
                if ssiart.key(value):
                    obj = ssiart.build(self, value)
                elif name := islesart.scenery(value):
                    obj = islesart.build(self, name)
                else:
                    obj = isles.build(self, value)
                self.refs[obj] = value
                return obj
            if "object" in value and "game" in value:
                n = value["object"]
                if (value["game"] != self.stock.other.game or type(n) is not int or
                        not 1 <= n <= 32767 or len(value) != 2):
                    raise ValueError(f"Invalid borrowed object {value}")
                if n not in self.ids:
                    obj = self.copy(n)
                    self.ids[n] = obj
                    self.refs[obj] = value
                return self.ids[n]
            return {k: self.resolve(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self.resolve(v) for v in value]
        return value

    @cached_property
    def counterparts(self):
        rav = self.stock.other if self.reverse else self.stock
        pairs = ravtransfer.counterparts(rav.files["ITEMS.BIN"].read_bytes())
        return {v: k for k, v in reversed(list(pairs.items()))} if self.reverse else pairs

    def rules(self, n, obj, kind):
        """Use only native records. No foreign inventory, scripts, spell or quest ids."""
        other = self.stock.other
        creature = kind in (2, 5)
        name = other.names.get(n, "")
        if creature:
            native = 183 if self.reverse else 124  # local humanoid, two records
        else:
            native = self.counterparts.get(n)
            if not native or ("RDFF", native) not in self.objects:
                native = next((i for i, text in self.stock.names.items()
                               if text.casefold() == name.casefold() and
                               dataitems.HEADER.unpack_from(self.stock.objects["RDFF", i])[2] == dataitems.ITEM),
                              1347 if self.reverse else 950)  # an ordinary gem
        records, end = dataitems.records(self.objects["RDFF", native])
        root = records[0]
        if root.kind != (2 if creature else dataitems.ITEM):
            raise ValueError(f"No compatible local record for borrowed object {n}")
        data = bytearray(root.data)
        if creature:
            at = game.CREATURE_NAME if self.reverse else ravager.creature_field(game.CREATURE_NAME)
            data[at:at+16] = name.encode("cp437")[:15].ljust(16, b"\0")
            data[0x1d if self.reverse else 0x15] = 4 if self.reverse else 1
            if kind == 2:
                data[:2] = dataitems.records(other.objects["RDFF", n])[0][0].data[:2]
        self.record(records, data, end, obj)

    def record(self, records, data, end, obj):
        """The object's record: DATA in place of a donor's own, without what the donor holds."""
        kept = [r for r in records if r.level == 1 or r.level == dataitems.ATTRIBUTE and r.of == 0]
        kept[0] = records[0]._replace(data=bytes(data))
        self.chunks["RDFF", obj] = dataitems.renumbered(dataitems.chunk(kept, end), obj)

    def fixture(self, n, obj):
        """This game's record for a fixture: USE works a torch or opens a chest as at home, and Look names it.
        A door stays a picture. The engine opens doors by their own numbers alone."""
        from . import areacheck, areastory
        other = self.stock.other
        if any(first <= n <= last for first, last in areastory.DOOR_NUMBERS[other.game]):
            return
        does = areacheck.item_flags(other, n, areacheck.USES)
        donor = FIXTURES[self.stock.game]["works" if does & WORKS else "opens" if does & OPENS else "stands"]
        records, end = dataitems.records(self.objects["RDFF", donor])
        data = bytearray(records[0].data)
        name = other.names.get(n, "")
        at, number = (game.ITEM_NAME, 9999) if self.reverse else (ravitems.ITEM_NAME, 0)  # Both show no name.
        known = [text.split(b"\0", 1)[0].decode("cp437") for text in item_names(self.stock, self.stock.resources)]
        number = next((known.index(text) for text in (name, NAMED.get(name)) if text and text in known), number)
        struct.pack_into("<H", data, at, number)
        if self.reverse:  # Shattered Lands' Look box reads the name from a record of its own.
            records = [r._replace(number=number) if r.level == dataitems.ATTRIBUTE and r.kind == dataitems.NAME else r
                       for r in records]
        self.record(records, data, end, obj)

    def allocate(self, part, creature=False, retrofit=False, shaded=False, fixture=False):
        """A free object number for PART, the one it had at the last start if it had one."""
        if self.objects is None:
            self.objects = self.stock.objects
        # Allocate room for SL's adjacent combat picture. Leave 20000+ to scripted actors.
        # Both engines search RESOURCE before the object file (BMP 12000 is a menu frame).
        candidates = range(5000, 8000, 2) if creature else range(12000, 20000, 2)
        if fixture and not self.reverse:
            # Wake gives no use to a thing numbered 12000 to 12999 (played, 2026-12-22).
            candidates = range(25000, 27000, 2)
        elif retrofit:
            # Leave low IDs stable for the rest of an existing campaign.
            candidates = reversed(candidates)
        elif shaded:
            candidates = range(16000, 18000, 2)  # Clear of both ends, so neither moves.
        obj = self.numbers.take(areanumbers.OBJECT, part, candidates, lambda i: all(
            (kind, j) not in self.stock.resources and (kind, j) not in self.objects and (kind, j) not in self.chunks
            for kind, j in (("OJFF", i), ("RDFF", i), ("BMP ", i), ("BMP ", i+1), ("CBMP", i), ("SCMD", i))))
        if obj is None:
            raise ValueError("No free picture numbers for borrowed objects")
        return obj

    def fountain(self, original):
        """Wake fountains use the regional colours of Tyr and the baths."""
        if original not in self.fountains:
            art = fountain_art(self.stock, self.palette, original)
            if not art:
                return original
            obj = self.allocate(f"fountain {original}")
            oj = bytearray(self.objects["OJFF", original])
            self.chunks["BMP ", obj], = art.values()
            struct.pack_into("<H", oj, 12, obj)
            self.chunks["OJFF", obj] = bytes(oj)
            self.chunks["RDFF", obj] = dataitems.renumbered(self.objects["RDFF", original], obj)
            self.fountains[original] = obj
            self.refs[obj] = original
        return self.fountains[original]

    def local(self, original, source):
        """The private copy of one stock object that local_art lists."""
        if self.stock.game == "wotr" and original not in self.donors:
            return self.fountain(original)
        return self.shaded(original, source)

    def shaded(self, original, source):
        """A copy of stock scenery in this map's colours: its drawn shade, or all of it."""
        n = abs(original)
        if n not in self.fountains:
            obj = self.allocate(f"shaded {n}", shaded=True)
            oj = bytearray(self.objects["OJFF", n])
            pic, = struct.unpack_from("<H", oj, 12)
            shade = {**drawn_shade(source, n), **self.shades.get(n, {})}
            if donor := self.donors.get(n):
                drawn_for = self.stock.palette(donor)
                shade = {**colours(drawn_for, self.palette, self.reverse, same_game=True), **shade}
                drawn = picture(self.objects["BMP ", pic], shade)
            else:
                drawn = icons.recolour_frames(self.objects["BMP ", pic], shade)
            number = self.number(self.stock.game, pic, obj, drawn)
            self.chunks["BMP ", number] = drawn
            # Wake finds an animation by its picture's number.
            if not self.reverse and (steps := self.objects.get(("SCMD", pic))):
                self.chunks["SCMD", number] = steps
            struct.pack_into("<H", oj, 12, number)
            self.chunks["OJFF", obj] = bytes(oj)
            if rdff := self.objects.get(("RDFF", n)):
                self.chunks["RDFF", obj] = dataitems.renumbered(rdff, obj)
            self.fountains[n] = obj
            self.refs[obj] = n
        return self.fountains[n]

    def level(self, rows, own=()):
        """The map's ROWS with nothing laid at another height than its record's. The games take the record's height
        off on the first visit only, so such a thing hung in the air then and stood right on every later one (Draj's
        dragon heads, 64 pixels). The map's own copies lose their height, and the game's things are laid as a copy
        without one. Rows of the game's OWN stay as they are."""
        out = []
        for row in rows:
            x, y, height, flags, obj = row
            n, private = abs(obj), ("OJFF", abs(obj)) in self.chunks
            record = self.chunks.get(("OJFF", n)) or (self.objects or self.stock.objects).get(("OJFF", n))
            if (n, height) not in self.levelled and record and row not in own and record[10:11] != struct.pack("b", height):
                copy = n if private else self.allocate(f"level {n} {height}")
                foot, = struct.unpack_from("<h", record, 4)
                self.chunks["OJFF", copy] = record[:4] + struct.pack("<h", foot + height) + record[6:10] + b"\0" + record[11:]
                if not private and ("RDFF", n) in self.objects:
                    self.chunks["RDFF", copy] = dataitems.renumbered(self.objects["RDFF", n], copy)
                self.levelled[n, height] = copy
            if copy := row not in own and self.levelled.get((n, height)):
                row = x, y, 0, flags, copy if obj > 0 else -copy
            out.append(row)
        return out

    def number(self, game_id, pic, obj, drawn):
        """The number for a copied picture: the object's, or for a light the one that tells the Loader to
        let it shine (worldlights.copied)."""
        from . import worldlights
        light = worldlights.copied(game_id, pic, self.area)
        # Two objects may share a light's picture. If their colours differ here, the second stays unlit.
        return obj if light is None or self.chunks.get(("BMP ", light), drawn) != drawn else light

    def copy(self, n):
        other = self.stock.other
        obj = self.allocate(f"borrowed {n}", fixture=n in self.fixtures)
        oj = bytearray(other.objects["OJFF", n])
        pic, script = struct.unpack_from("<HH", oj, 12)
        mapping = self.stock.mapping(self.palette, -self.donors[n] if self.donors.get(n, 0) < 0 else other.homes.get(n))
        drawn = picture(other.objects["BMP ", pic], mapping)
        number = self.number(other.game, pic, obj, drawn)
        self.chunks["BMP ", number] = drawn
        steps = other.objects.get(("SCMD", pic if self.reverse else script))
        if steps:
            self.chunks["SCMD", number] = animation(steps, self.reverse)
        struct.pack_into("<HH", oj, 12, number, number if steps and self.reverse else 0)
        self.chunks["OJFF", obj] = bytes(oj)
        rdff = other.objects.get(("RDFF", n))
        if n in self.fixtures:
            self.fixture(n, obj)
        elif rdff:
            kind = dataitems.HEADER.unpack_from(rdff)[2]
            self.rules(n, obj, kind)
            if kind in (2, 5):
                combat = other.objects.get(("CBMP", pic) if self.reverse else ("BMP ", pic + 1))
                if combat:
                    key = ("BMP ", obj+1) if self.reverse else ("CBMP", obj)
                    self.chunks[key] = picture(combat, mapping)
        return obj
