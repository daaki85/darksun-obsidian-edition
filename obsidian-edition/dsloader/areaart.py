"""Resolve art references against the two installations. No editor or Pillow dependency."""
import struct
from functools import cached_property, lru_cache

from . import art, dataitems, game, icons, isles, islesart, ravager, ravdress, ravitems, ravshine, ravtransfer, ssiart, wotrart

TITLES = {"sl": "Shattered Lands", "wotr": "Wake of the Ravager"}


def item_names(stock, resources):
    """The names items are given by number."""
    if stock.game == "wotr":
        return [b""] + resources.get(("TEXT", 1000), b"").splitlines()
    raw = stock.scripts.get(("NAME", 1), b"")
    size = game.ITEM_NAME_SIZE
    return [raw[i:i+size] for i in range(0, len(raw), size)]


def object_names(stock, resources):
    """Read just the root record. A chest's inventory is not its name."""
    rav = stock.game == "wotr"
    names = item_names(stock, resources)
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
            if index < len(names):
                name = names[index]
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
        if ssiart.key(value):
            return key in (None, "object") and ssiart.PICTURES[value["art"]][0] != game
        return ("game" in value and (key is None or key in value) and
                ("object" in value or "tile" in value)) or any(needs_other(v, key, game) for v in value.values())
    return isinstance(value, list) and any(needs_other(v, key, game) for v in value)


@lru_cache(maxsize=32)
def colours(source, target, reverse, same_game=False):
    cycling = {p for run, _ in ravshine.SL_RUNS for p in run} if reverse else ravshine.CYCLED
    stable = [(i, c) for i, c in enumerate(art.palette_colours(target)) if i and i not in cycling]
    mapper = ravdress.Colours(art.palette_colours(source), stable, reverse=reverse)
    if same_game:
        # Preserve the SL fire cycle and identical regional colours.
        mapper.cycle = lambda i: i if i in cycling or source[i*3:i*3+3] == target[i*3:i*3+3] else None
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
SAND = (9013, 9014, 9021, 9039, 9100, 9216)  # Cacti, rock and torch of the orange sands.
BRUSH = (9008,)
DRAWN_SHADE = {
    11: {CAVE: {(80, 86): 86}},
    30: {CAVE: {(80, 86): 98}},
    35: {CAVE: {(80, 86): 98}},
    7: {SAND: {(88, 96): 112}},
    9: {SAND: {(88, 96): 84}, BRUSH: {(119, 123): 103}},
}


def recoloured(layout):
    """{object: the area whose colours it was drawn for}, from the layout's "recolour".

    A negative area is one of the other game's."""
    return {n: int(area) for area, objects in layout.get("recolour", {}).items() for n in objects}


def pictures_only(stock, layout):
    """The other game's fixtures (shutters, a wall torch) that stand on the map with nothing asked of them.
    Given this game's record they would be a gem to pick up, so they come as plain scenery."""
    from . import areacheck

    def borrowed(rows):
        return {r[-1]["object"] for r in rows if r and isinstance(r[-1], dict) and "object" in r[-1]}
    standing = borrowed(row for _, row in layout.get("objects", []))
    standing -= borrowed(actor["at"] for actor in layout.get("actors", []))
    return {n for n in standing if ("RDFF", n) in stock.other.objects and areacheck.fixture(stock.other, n)}


def drawn_shade(source, obj):
    """The colour changes for one stock object on a map with this source's palette."""
    return {i: first + i - low for objects, runs in DRAWN_SHADE.get(source, {}).items() if obj in objects
            for (low, high), first in runs.items() for i in range(low, high)}


def local_art(layout):
    """Stock scenery that needs a copy in this map's own colours."""
    placed = {row[-1] for _, row in layout.get("objects", []) if row and isinstance(row[-1], int)}
    listed = {n for n, area in recoloured(layout).items() if area > 0}
    if layout["game"] == "wotr":
        return placed & (FOUNTAINS.keys() | listed)
    # Placements are negative here, and the actors on them name the plain number.
    return {sign for n in placed if abs(n) in listed or drawn_shade(layout["source"], abs(n)) for sign in (n, -n)}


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
        self.reserved = {}
        self.inventory = {}
        self.types = {}
        self.kept = 0
        self.reverse = stock.game == "sl"
        self.source = None  # The map whose palette the layout takes.
        self.inert = set()  # The other game's objects taken for their picture alone (pictures_only).
        self.rims = {}  # Wake's cliff rims: {picture: object} (arearecast.rims).
        self.donors = {}  # Objects drawn for another map's palette (recoloured).

    def resolve(self, value):
        if isinstance(value, dict):
            if set(value) == {"item"}:
                if value["item"] not in self.item_ids:
                    raise ValueError(f"Unknown area item {value['item']}")
                return self.item_ids[value["item"]]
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
        records = [r for r in records if r.level == 1 or r.level == dataitems.ATTRIBUTE and r.of == 0]
        records[0] = root._replace(data=bytes(data))
        self.chunks["RDFF", obj] = dataitems.renumbered(dataitems.chunk(records, end), obj)

    def allocate(self, creature=False, retrofit=False, shaded=False):
        if self.objects is None:
            self.objects = self.stock.objects
        # Allocate room for SL's adjacent combat picture. Leave 20000+ to scripted actors.
        # Both engines search RESOURCE before the object file (BMP 12000 is a menu frame).
        candidates = range(5000, 8000, 2) if creature else range(12000, 20000, 2)
        if retrofit:
            # Leave low IDs stable for the rest of an existing campaign.
            candidates = reversed(candidates)
        elif shaded:
            candidates = range(16000, 18000, 2)  # Clear of both ends, so neither moves.
        obj = next((i for i in candidates
                    if all((kind, j) not in self.stock.resources and (kind, j) not in self.objects
                           and (kind, j) not in self.chunks
                           for kind, j in (("OJFF", i), ("RDFF", i), ("BMP ", i),
                                           ("BMP ", i+1), ("CBMP", i), ("SCMD", i)))), None)
        if obj is None:
            raise ValueError("No free picture numbers for borrowed objects")
        return obj

    def fountain(self, original):
        """Wake fountains use the regional colours of Tyr and the baths."""
        if original not in self.fountains:
            art = fountain_art(self.stock, self.palette, original)
            if not art:
                return original
            obj = self.allocate()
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
            obj = self.allocate(shaded=True)
            oj = bytearray(self.objects["OJFF", n])
            pic, = struct.unpack_from("<H", oj, 12)
            shade = drawn_shade(source, n)
            if donor := self.donors.get(n):
                drawn_for = self.stock.palette(donor)
                shade = {**colours(drawn_for, self.palette, self.reverse, same_game=True), **shade}
                self.chunks["BMP ", obj] = picture(self.objects["BMP ", pic], shade)
            else:
                self.chunks["BMP ", obj] = icons.recolour_frames(self.objects["BMP ", pic], shade)
            # Wake finds an animation by its picture's number.
            if not self.reverse and (steps := self.objects.get(("SCMD", pic))):
                self.chunks["SCMD", obj] = steps
            struct.pack_into("<H", oj, 12, obj)
            self.chunks["OJFF", obj] = bytes(oj)
            if rdff := self.objects.get(("RDFF", n)):
                self.chunks["RDFF", obj] = dataitems.renumbered(rdff, obj)
            self.fountains[n] = obj
            self.refs[obj] = n
        return self.fountains[n]

    def copy(self, n):
        other = self.stock.other
        obj = self.allocate()
        oj = bytearray(other.objects["OJFF", n])
        pic, script = struct.unpack_from("<HH", oj, 12)
        mapping = self.stock.mapping(self.palette, -self.donors[n] if self.donors.get(n, 0) < 0 else None)
        self.chunks["BMP ", obj] = picture(other.objects["BMP ", pic], mapping)
        steps = other.objects.get(("SCMD", pic if self.reverse else script))
        if steps:
            self.chunks["SCMD", obj] = animation(steps, self.reverse)
        struct.pack_into("<HH", oj, 12, obj, obj if steps and self.reverse else 0)
        self.chunks["OJFF", obj] = bytes(oj)
        rdff = other.objects.get(("RDFF", n))
        if rdff and n not in self.inert:
            kind = dataitems.HEADER.unpack_from(rdff)[2]
            self.rules(n, obj, kind)
            if kind in (2, 5):
                combat = other.objects.get(("CBMP", pic) if self.reverse else ("BMP ", pic + 1))
                if combat:
                    key = ("BMP ", obj+1) if self.reverse else ("CBMP", obj)
                    self.chunks[key] = picture(combat, mapping)
        return obj
