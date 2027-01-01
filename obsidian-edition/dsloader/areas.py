"""Build area layouts from stock art. The editor and the Loader use the same builder."""
import collections
import contextlib
import errno
import json
import struct
from functools import cached_property, lru_cache
from itertools import product
from typing import NamedTuple, Optional
from pathlib import Path

from . import (areaart, areamade, areamap, areanumbers, arearecast, dataitems, gff, gpl, idle, islesart, kalzith,
               npckits, ownfiles, picturelimit)
from .files import opened

LAYOUTS = Path(__file__).resolve().parents[1] / "areas"
STAGES = ("grey-isles",)  # campaigns whose unfinished maps wait in FOLDER/areas/<game>, out of the players' games
# The numbers past the games' own areas (45 and 69). Their programs load the people and things of areas up to 98
# (Shattered Lands 24C80h, the sequel 8925Dh), and the helpers open the Loader's copies of these (the RGN names in
# DSCLOG's and DSCLOG2's lists). The sequel's 74 and 92 to 98 stay out: other pictures have the numbers of their
# overhead maps (20100 + 25 times the area, and the view).
PAST = {"sl": {*range(46, 99)}, "wotr": {*range(70, 74), *range(75, 92)}}
SLOTS = {"sl": {*range(1, 46)} | PAST["sl"], "wotr": {1, *range(50, 70)} | PAST["wotr"]}
FREE = {"sl": {1, 12, 16, 17, 19, 21, 22, 23, 24, 25, 32, 36, 37} | PAST["sl"], "wotr": {53, 64} | PAST["wotr"]}
COLS, ROWS, SQ = 128, 98, 16
# What a layout with something wrong in it can raise while it is built.
ERRORS = (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, struct.error, OverflowError,
          RecursionError, gff.GffError, gpl.ScriptError)
OBJECT = struct.Struct("<hhbBh")


def number(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"Expected a number from {low} to {high}, got {value!r}")
    return value


def square(x, y):
    return number(y, 0, ROWS - 1) * COLS + number(x, 0, COLS - 1)


def filled(layout):
    """The ground of a map with "fill": one tile of the source map, or rows of them to repeat from the top left."""
    rows = layout["fill"] if isinstance(layout["fill"], list) else [[layout["fill"]]]
    if not rows or not all(isinstance(row, list) and row for row in rows):
        raise ValueError("Give the ground to fill with as rows of tiles")
    return bytes(number(rows[y % len(rows)][x % len(rows[y % len(rows)])], 1, 255) for y in range(ROWS) for x in range(COLS))


def anchor(record, refs=None):
    """How a layout names a placement elsewhere, as for its shadow: its pixel and its object."""
    obj = record[4]
    if isinstance(obj, int):
        obj = (refs or {}).get(abs(obj), abs(obj))
    return [record[0], record[1], obj]


@lru_cache(maxsize=16)
def regional_colours(source, target):
    """One mapping per pair of SL palettes, shared by the picker and map."""
    return areaart.colours(source, target, True, same_game=True)


@lru_cache(maxsize=16)
def wake_colours(source, target):
    return areaart.colours(source, target, False, same_game=True)


class Slot(NamedTuple):
    number: int
    reason: str
    path: Optional[Path]
    name: str
    both: bool = False

    @property
    def free(self):
        return not self.reason and self.path is None

    @property
    def state(self):
        if self.reason:
            return f"Not free in these files ({self.reason})"
        if self.path:
            title = f" ({self.name})" if self.name else ""
            prefix = "Staged in" if self.path.parent.parent != LAYOUTS else "Used by"
            return f"{prefix} {self.path.name}{title}" + (" - needs both games" if self.both else "")
        return "Free"


@lru_cache(maxsize=2)
def move_targets(path, modified, size):
    """Cache only the destinations, invalidated when GPLDATA changes."""
    scripts, fields = gpl.load_scripts(opened(path).read())
    targets = {}
    for (kind, n), script in scripts.items():
        for op in gpl.walk(gpl.decode(script, fields)):
            if op.code == 0x5E and op.args[1][0] == "n":
                targets.setdefault(op.args[1][1], f"{kind.strip()} {n} moves here")
    return targets


def layout_files(folder, sure=True):
    """The map files in FOLDER. SURE: an OSError where they can't be listed (Path.glob says there are none)."""
    try:
        return [folder / name for name in ownfiles.names(folder) if name.lower().endswith(".json")]
    except OSError:
        if sure:
            raise
        return []


def read_layout(path):
    data = ownfiles.read(path)
    if data is None:
        raise FileNotFoundError(errno.ENOENT, "no such map file", str(path))
    return json.loads(data)


@lru_cache(maxsize=64)
def _numbers_in(data):
    layout = json.loads(data)
    return {key: layout[key] for key in ("game", "area", "name", "door", "flags", "counters") if key in layout} if isinstance(layout, dict) else layout


def read_numbers(path):
    """What of the layout at PATH says which numbers it has, the same as read_layout's: only to be read, as one that is asked
    for again is the same. (Each talk and counter of a map asks for every map's: a start read them a thousand times.)"""
    data = ownfiles.read(path)
    if data is None:
        raise FileNotFoundError(errno.ENOENT, "no such map file", str(path))
    return _numbers_in(data)


def folders_in_play(game, staged=True):
    """The folders whose maps have numbers: the players', and the staged ones of the editor's."""
    return [LAYOUTS / game, *(LAYOUTS.parent / stage / "areas" / game for stage in STAGES if staged)]


def in_play(game, path):
    """A map at PATH is one of them. One saved elsewhere, a copy to keep or to give away, is not."""
    return Path(path).resolve().parent in {folder.resolve() for folder in folders_in_play(game)}


def saved_layouts(game, exclude=None, *, staged=True, sure=True, read=read_layout):
    """Reserve staged numbers in the editor only. Installation reads active files alone. SURE: as layout_files, and for
    each file too: the numbers of one passed over would be given to another map. READ: read_numbers for them alone."""
    folders = folders_in_play(game, staged)
    # An active file and its staged replacement share a name within these
    # folders. A Save As elsewhere owns neither reservation.
    owner = None
    if exclude and in_play(game, exclude):
        owner = Path(exclude).resolve().name
    for path in (p for folder in folders for p in layout_files(folder, sure)):
        if owner and path.name == owner:
            continue
        try:
            data = read(path)
        except ValueError:
            continue
        except OSError:
            if sure:
                raise
            continue
        if isinstance(data, dict) and type(data.get("area")) is int and data.get("game", game) == game:
            yield path, data


def stock_slot_reasons(stock):
    """Check the installed files independently of any saved layouts."""
    files = {p.name.upper(): p for p in stock.folder.iterdir()}
    try:
        path = files["GPLDATA.GFF"]
        info = path.stat()
        targets = move_targets(path, info.st_mtime_ns, info.st_size)
    except (KeyError, OSError, gff.GffError, gpl.ScriptError, struct.error, IndexError):
        targets = dict.fromkeys(FREE[stock.game], "cannot check GPLDATA.GFF")
    reasons = {}
    for n in sorted(FREE[stock.game]):
        file = stock.filename(n)
        reasons[n] = file if file in files or file in stock.files else targets.get(n, "")
    return reasons


def slots(stock, exclude=None):
    used = {}
    for path, layout in saved_layouts(stock.game, exclude):
        used.setdefault(layout["area"], (path, layout.get("name") or "", areaart.needs_other(layout)))
    return [Slot(n, reason, *used.get(n, (None, ""))) for n, reason in stock_slot_reasons(stock).items()]


def check_slot(stock, layout, path):
    """Exclude the output path, never the input path of a Save as."""
    dst = layout["area"]
    for other, data in saved_layouts(stock.game, path):
        if data["area"] == dst:
            raise ValueError(f"Area {dst} is already used by {other.name}. Open that layout or choose a free number.")
    if dst in FREE[stock.game]:
        slot = next(s for s in slots(stock, path) if s.number == dst)
        if not slot.free:
            raise ValueError(f"Area {dst}. {slot.state}")


def region_file(game, n, copy=False):
    """Region N's file in the game's folder, or (COPY) the Loader's own of it in the dos folder."""
    return f"RGN{n:02X}.GFF" if game == "sl" else f"RGN{n:03X}{'2' if copy else ''}.GFF"


class Stock:
    def __init__(self, folder, game, other_folder=None):
        self.other_folder = other_folder
        self.other_game = "sl" if game == "wotr" else "wotr"
        self.game = game
        self.folder = Path(folder)
        self.files = {p.name.upper(): p for p in Path(folder).iterdir()}
        self.ground = "MAP " if game == "wotr" else "RMAP"
        self.regions = {}
        self.neighbours = {}  # {the number of an added map: its layout, the files that draw it} (areapiece.shown)

    def filename(self, n, copy=False):
        return region_file(self.game, n, copy)

    def region(self, n):
        if n not in self.regions:
            self.regions[n] = gff.read_gff(opened(self.files[self.filename(n)]).read())
        return self.regions[n]

    @cached_property
    def objects(self):
        """The game's objects and pictures as the mod shows them: redrawn figures, carried weapons, its own people."""
        name = "OBJEX.GFF" if self.game == "wotr" else "SEGOBJEX.GFF"
        chunks = gff.read_gff(opened(self.files[name]).read())
        return {**chunks, **areaart.modded(self.game, chunks)}

    @cached_property
    def made(self):
        """({name: item} of what the mod makes, the finished objects they are in). Takes some seconds to read."""
        return areamade.added(self)

    @cached_property
    def spell_sets(self):
        from . import areasheet
        return areasheet.spell_sets(self)

    @cached_property
    def scripts(self):
        return gff.read_gff(opened(self.files["GPLDATA.GFF"]).read())

    @cached_property
    def other(self):
        from . import launch, ravager
        folder = self.other_folder
        if folder is None:
            folder = launch.sl_files_dir() if self.game == "wotr" else ravager.find_dir(str(self.folder))
        if folder and Path(folder).is_dir():
            stock = Stock(folder, self.other_game)
            if ("SEGOBJEX.GFF" if self.game == "wotr" else "OBJEX.GFF") in stock.files:
                return stock
        raise ValueError(f"Needs {areaart.TITLES[self.other_game]} as well")

    @cached_property
    def resources(self):
        return gff.read_gff(opened(self.files["RESOURCE.GFF"]).read())

    @cached_property
    def names(self):
        return areaart.object_names(self, self.resources)

    @cached_property
    def homes(self):
        """{object: the area that holds the most of it}: the area whose colours it was drawn for."""
        held = collections.defaultdict(collections.Counter)
        for n in range(1, 255):  # (255 is the engine's own store)
            if self.filename(n) not in self.files:
                continue
            region = gff.read_gff(opened(self.files[self.filename(n)]).read())
            if ("PAL ", n) not in (self.scripts if self.game == "sl" else region):
                continue
            for *_, obj in OBJECT.iter_unpack(region.get(("ETAB", n), b"")):
                held[abs(obj)][n] += 1
        return {obj: counts.most_common(1)[0][0] for obj, counts in held.items()}

    def palette(self, n):
        """The colours one of this game's own areas is drawn in."""
        return self.scripts["PAL ", n] if self.game == "sl" else self.region(n)["PAL ", n]

    def recolour(self, chunk, area, palette):
        """A picture of one of this game's areas in another palette's colours."""
        own = self.palette(area)
        if own == palette:
            return chunk
        return areaart.picture(chunk, (regional_colours if self.game == "sl" else wake_colours)(own, palette))

    def mapping(self, palette, area=None):
        if self.game == "sl":
            n = area or 50
            source = self.other.region(n)["PAL ", n]
        else:
            source = self.other.scripts["PAL ", area or 1]
        return areaart.colours(source, palette, self.game == "sl")

    def tiles(self, layout):
        """Negative area keys distinguish foreign donors in memory only."""
        for edit in layout.get("tiles", []):
            if len(edit) == 3:
                x, y, ref = edit
                if isinstance(ref, dict) and set(ref) == {"art", "tile"}:
                    if not isinstance(ref["art"], str):
                        raise ValueError("Tile art must be a string")
                    donor = islesart.DONORS.get(ref["art"].removeprefix("grey-isles/"))
                    if not donor or not ref["art"].startswith("grey-isles/"):
                        raise ValueError("Unknown Isles tile set")
                    yield x, y, donor, ref["tile"]
                    continue
                if ref["game"] != self.other_game or len(ref) != 3:
                    raise ValueError("Expected a tile from the other game")
                yield x, y, -number(ref["area"], 1, 255), ref["tile"]
            else:
                x, y, a, t = edit
                yield x, y, number(a, 1, 255), t

    def tile(self, a, t, palette, remap=False):
        if a >= 256:
            return islesart.tile(self.game, a, t, palette)
        source = self.other if a < 0 else self
        chunk = source.region(abs(a))["TILE", number(t, 1 if source.game == "sl" else 0, 255)]
        if a < 0:
            return areaart.picture(chunk, self.mapping(palette, -a))
        # Regional indices can mean pink sand on one map and ochre rock
        # on the next. Preserve index-based imports for older layouts.
        return self.recolour(chunk, a, palette) if remap else chunk

    def ground_tile(self, ref, palette):
        """One tile a layout names, [area, tile] or {"art", "tile"}, in the palette's colours."""
        (_, _, area, tile), = self.tiles({"tiles": [[0, 0, *(ref if isinstance(ref, list) else [ref])]]})
        return self.tile(area, tile, palette, True)

    def grounds(self, layout):
        """The repeating 2 by 2 blocks that show through an Isles bank's clear colours.

        "grounds": {"druid": [[33, 166, 167, 175, 176], ...]} lists a block for each of the bank's "clear"
        colours: the area, then its top left, top right, bottom left and bottom right tiles. The game
        lays its own plain ground so."""
        blocks = {}
        for bank, rows in layout.get("grounds", {}).items():
            if bank not in islesart.DONORS:
                raise ValueError(f"Unknown Isles tile set {bank}")
            donor = islesart.DONORS[bank]
            if len(rows) != len(islesart.tiles("sl", donor).get("clear", [])) or any(len(r) != 5 for r in rows):
                raise ValueError(f"Give one area and four tiles for each ground of {bank}")
            blocks[donor] = [(number(area, 1, 255), [number(t, 1, 255) for t in block]) for area, *block in rows]
        return blocks

    def build(self, layout, base=None, borrowed=None):
        """Return the region and preview art. Pass Imports to collect object overrides separately."""
        if layout["game"] != self.game or layout["version"] != 1:
            raise ValueError("Wrong game or layout version")
        from . import areaweather
        areaweather.settings(layout)
        from . import areamusic
        areamusic.settings(self, layout)
        src = number(layout["source"], 1, 255)
        dst = number(layout["area"], 1, 255)
        if dst not in SLOTS[self.game] or (dst != src and dst not in FREE[self.game]):
            raise ValueError(f"Area {dst} must be the source or a free slot")
        if src in FREE[self.game] or src not in SLOTS[self.game]:
            raise ValueError(f"Unknown source area {src}")
        region = dict(base if base is not None else self.region(src))
        art = {}
        recasts = arearecast.load(self, layout)
        if self.game == "sl":
            art["PAL ", dst] = self.scripts["PAL ", src]
            for w in range(1, 32):
                chunk = self.scripts.get(("WALL", src * 100 + w - 1))
                if chunk:
                    art["WALL", dst * 100 + w - 1] = chunk
            for w, donor, picture in layout.get("walls", []):
                key = ("WALL", dst * 100 + number(w, 1, 31) - 1)
                if not donor:  # (left empty: the game keeps walls and creatures in one store, by number)
                    art.pop(key, None)
                    continue
                chunk = arearecast.wall_picture(self, number(donor, 1, 45), number(picture, 1, 255))
                art[key] = (recasts[donor].wall(picture, chunk) if donor in recasts else
                            self.recolour(chunk, donor, self.palette(src))
                            if layout.get("remap tiles") or picture > 31 else chunk)
        else:
            if "name" in layout:
                name = layout["name"].encode("cp437")
                if not 1 <= len(name) <= 15 or b"\0" in name:
                    raise ValueError("Use 1 to 15 characters for the area name")
                region["RNME", src] = name + b"\0"
            palette = bytearray(region["PAL ", src])
            for i, r, g, b in layout.get("palette", []):
                at = 3 * number(i, 0, 255)
                palette[at:at+3] = bytes(number(v, 0, 63) for v in (r, g, b))
            region["PAL ", src] = bytes(palette)

        palette = art["PAL ", dst] if self.game == "sl" else region["PAL ", src]
        preview = borrowed is None
        borrowed = borrowed or areaart.Imports(self)
        borrowed.palette = palette
        borrowed.area = dst
        borrowed.source = src
        borrowed.donors = areaart.recoloured(layout)
        borrowed.shades = areaart.shades(layout)
        borrowed.rims = {}
        if layout.get("items"):
            from . import areaitems
            areaitems.prepare(borrowed, layout)
            layout = dict(layout)
            del layout["items"]
        layout = areaart.at_home(self, layout)
        if areaart.needs_other(layout, "object"):
            borrowed.fixtures = areaart.standing(self, layout)
        if borrowed.item_ids or areaart.has_art(layout) or areaart.needs_other(layout, "object") or areamade.used(layout):
            layout = borrowed.resolve(layout)
        local = areaart.local_art(layout)
        if local:
            def remap(row):
                if not row or row[-1] not in local:
                    return row
                return [*row[:-1], borrowed.local(row[-1], src)]
            layout = dict(layout, objects=[[i, remap(row)] for i, row in layout["objects"]],
                          actors=[dict(a, at=remap(a["at"])) for a in layout.get("actors", [])])
        borrowed.layout = layout
        if preview:
            art.update(borrowed.chunks)
        ground = bytearray(region[self.ground, src])
        # A new map can use just the template's palette and tile bank.
        if "fill" in layout:
            ground[:] = filled(layout)
            for t in set(ground):
                self.tile(src, t, palette)
        # Reserve every tile still needed before reusing an unused id on a full map.
        edits = {square(x, y): (a, t) for x, y, a, t in self.tiles(layout)}
        used = {t for i, t in enumerate(ground) if i not in edits}
        redrawn = recasts[src].kit["land"].keys() | recasts[src].kit["shade"].keys() if src in recasts else ()
        used.update(t for a, t in edits.values() if a == src and t not in redrawn)
        blocks, imports, keys = self.grounds(layout), {}, {}
        # Ravager has TILE 0, but DSUN.EXE clears squares numbered zero.
        available = [i for i in range(1, 256) if i not in used]
        for i, (a, t) in edits.items():
            number(t, 0, 255 if a < 256 else 999)  # An Isles bank may hold more designs than one map can.
            if a != src or t in redrawn:
                shown = islesart.clear_colours(self.game, a, t) if a in blocks else []
                phase = (islesart.phase(self.game, a, t, i % COLS, i // COLS, [blocks[a][n][1] for n in shown])
                         if shown else recasts[a].phase(t, i % COLS, i // COLS) if a in recasts else None)
                key = keys[i] = (a, t) if phase is None else (a, t, phase)
                if key not in imports:
                    if not available:
                        raise ValueError("No tile numbers left in this area")
                    imports[key] = available.pop(0)
                    remap = layout.get("remap tiles")
                    chunk = recasts[a].tile(t, phase) if a in recasts else self.tile(a, t, palette, remap)
                    if shown:
                        chunk = islesart.over(self.game, a, t, chunk, {
                            n: self.tile(blocks[a][n][0], blocks[a][n][1][phase], palette, remap) for n in shown})
                    region["TILE", imports[key]] = chunk
                t = imports[key]
            else:
                self.tile(a, t, palette)
            ground[i] = t
        # Use spare TILE slots only after every explicit import has a number.
        # Alternate along runs, including the second row of a diagonal edge.
        variants = {}
        for i, key in edits.items():
            a, t = key
            if a < 256 or len(keys.get(i, ())) == 3 or str(t) not in islesart.bank(self.game, a, t).get("alternates", {}):
                continue
            y, x = divmod(i, COLS)
            along = y if edits.get(i - COLS) == key or edits.get(i + COLS) == key else x
            if along % 2:
                if key not in variants and available:
                    variants[key] = available.pop(0)
                    region["TILE", variants[key]] = islesart.tile(self.game, a, t, palette, alternate=True)
                if key in variants:
                    ground[i] = variants[key]
        region[self.ground, src] = bytes(ground)
        grid = bytearray(region["GMAP", src])
        if "fill" in layout:
            grid[:] = bytes([0 if layout.get("open") else 192]) * len(grid)
        # Recompute the footprint on every build so a move or deletion leaves no
        # invisible barrier. Explicit grid strokes can open a passage through it.
        for _, placement in layout.get("objects", []):
            if placement is None:
                continue
            x, y, _, _, obj = placement
            name = islesart.scenery(borrowed.refs.get(abs(obj)))
            if name in islesart.DOORS and any(a.get("at") == [x, y, abs(obj)] and "door" in a
                                              for a in layout.get("actors", [])):
                # Keep a clear approach at the foot of the glyph door.
                row = y // SQ - int(name == "glyph-door")
                for col in range(x // SQ - 1, x // SQ + 2):
                    grid[square(col, row)] = 64
            elif name and name != "cleared" and name not in islesart.CROSSING and name not in islesart.ANCHORS:
                half, = struct.unpack_from("<h", borrowed.chunks["OJFF", abs(obj)], 2)
                for col, row in islesart.footprint(x, y, half):
                    if 0 <= col < COLS:
                        grid[square(col, row)] = 64
        for x, y, value in layout.get("grid", []):
            grid[square(x, y)] = number(value, 0, 255)
        region["GMAP", src] = bytes(grid)

        objects = list(OBJECT.iter_unpack(region["ETAB", src]))
        count = len(self.region(src)["ETAB", src]) // OBJECT.size
        for index, record in layout.get("objects", []):
            if record is not None:
                x, y, height, flags, obj = record
                number(x, 0, COLS * SQ - 1)
                number(y, 0, ROWS * SQ - 1)
                number(flags, 0, 255)
                if abs(obj) in borrowed.item_ids.values():
                    raise ValueError("Place an area item in a chest or on a hostile foe, not on the ground")
                if number(obj, -32767, 32767) in borrowed.refs:
                    if not flags & 0x7f and ("RDFF", obj) in borrowed.chunks:
                        kind = dataitems.HEADER.unpack_from(borrowed.chunks["RDFF", obj])[2]
                        flags |= (4 if self.game == "wotr" else 12) | (2 if kind == 2 else 0)
                    record = [x, y, height, flags, -obj if self.game == "sl" else obj]
                elif ("OJFF", abs(obj)) not in self.objects:
                    raise ValueError(f"Unknown object {obj}")
                number(height, -128, 127)
                if self.game == "sl" and not record[3] & 8:
                    # Every stock SL row has 08h. The game stops reading an
                    # area's things at the first row without it.
                    record = [*record[:3], record[3] | 8, record[4]]
            if index is None:
                if record is None:
                    raise ValueError("An added placement needs an object")
                objects.append(record)
            else:
                objects[number(index, 0, count - 1)] = record
        rims = arearecast.rims(self, layout, recasts, borrowed)
        objects += rims
        if layout.get("objects") or rims:
            # Stock MAS and GPL scripts address entities by their ETAB index.
            # Keep moves and additions from changing anyone else's number.
            objects = list(filter(None, objects))
            if src != dst:
                objects.sort(key=lambda o: o[1])
            rows = islesart.cut(borrowed, objects)
            if src != dst:
                rows.sort(key=lambda o: o[1])
            region["ETAB", src] = b"".join(OBJECT.pack(*o) for o in rows)
        if "shadows" in layout:
            from . import areashadows
            # When an imported design has alternate pictures, explicit shade
            # takes priority over the extra variation on a crowded map.
            primary = {ground[i]: imports[key] for i, key in keys.items()
                       if key in imports and ground[i] != imports[key]}
            areashadows.apply(layout["shadows"], region, src, palette, objects, borrowed, primary, edits)
        from . import areatiles
        borrowed.folded = areatiles.fold(region, (self.ground, src), palette)
        return {(k, i if k in ("GFFI", "TILE") else dst): v for (k, i), v in region.items()}, art


def apply_art(chunks, layout, art):
    """A new SL map replaces the slot's entire wall set, including unused banks."""
    dst = layout["area"]
    if layout["game"] == "sl" and layout["source"] != dst:
        for w in range(31):
            chunks.pop(("WALL", dst * 100 + w), None)
    chunks.update(art)
    if layout["game"] == "sl":  # (the sequel's are all built with the story: areahooks.build)
        from . import areaanswers
        for question in layout.get("questions", []):
            areaanswers.extend(chunks, question)


def _command(code, *args):
    return gpl.encode_op((code, [("n", arg) for arg in args]))


def doors(layout):
    """The layout's drawn doors: `door` is one of them, or a list."""
    found = layout.get("door") or []
    return found if isinstance(found, list) else [found]


def put_doors(layout, found):
    """The doors FOUND in LAYOUT: one alone is no list, as the first Loaders with doors read it."""
    layout.pop("door", None)
    if found:
        layout["door"] = found if len(found) > 1 else found[0]


def with_door(layout, index, door):
    """A copy of LAYOUT with DOOR in place of the one at INDEX, or added. The saves know a door by its `id`, so the
    others keep theirs as one goes. The first has none (1)."""
    found = list(doors(layout))
    if index < len(found):
        old = found[index]
        # ("cleanup", which the editor doesn't show, is for that neighbour)
        found[index] = {**(old if old.get("from") == door["from"] else {k: v for k, v in old.items() if k == "id"}), **door}
    else:
        number = 1 + max((each.get("id", 1) for each in found), default=0)
        found.append({**door, "id": number} if number > 1 else door)
    layout = dict(layout)
    put_doors(layout, found)
    return layout


def added(game, area):
    """The saved layout of the map AREA, or None."""
    path = next((path for path, data in saved_layouts(game, sure=False, read=read_numbers) if data["area"] == area), None)
    return path and read_layout(path)


def entered(layout, others):
    """LAYOUT with the squares where the doors of the maps OTHERS bring the party among its arrivals."""
    squares = [door["leave"] for other in others if other.get("area") != layout["area"]
               for door in doors(other) if door.get("from") == layout["area"] and door.get("leave")]
    return {**layout, "arrivals": [*layout.get("arrivals", []), *squares]} if squares else layout


def master(chunks, game, area):
    """A map script for AREA if it has none."""
    if ("MAS ", area) in chunks:
        return
    setup = b""
    if game == "wotr":
        # As on the streets of Tyr, set full view bounds and finish the
        # region transition. Without request 37 the screen stays white.
        def request(kind, first, last):
            return gpl.encode_op((0x22, [("n", kind), ("var", 0x89, 40),
                                        ("n", first), ("n", last)]))
        setup = (request(37, 0, 0) + request(33, 0, 128098) +
                 request(34, 0, 0) + request(37, 0, 1))
    chunks["MAS ", area] = setup + b"\x31"


def within(at, rect):
    return rect[0] <= at[0] < rect[0] + rect[2] and rect[1] <= at[1] < rect[1] + rect[3]


def ends(layout, here, there):
    """(the map, what the door has on it) for each door of LAYOUT: its HERE on this map, its THERE on the one it leads to
    (its two boxes, or its two arrival squares). An unfinished door has none."""
    return [(area, door[key]) for door in doors(layout) if isinstance(door, dict)
            for area, key in ((layout.get("area"), here), (door.get("from"), there))
            if isinstance(door.get(key), list) and len(door[key]) == (4 if key in ("inside", "outside") else 2)]


def apart(layout, others=None):
    """Refuse LAYOUT if a door brings the party onto a door another map has there, its own or that map's: it would be
    sent straight on. OTHERS: the other maps (the saved ones)."""
    if others is None:
        others = [data for _, data in saved_layouts(layout["game"], sure=False, read=read_numbers)] if doors(layout) else ()
    boxes, arrivals = ends(layout, "inside", "outside"), ends(layout, "enter", "leave")
    for other in others:
        if other.get("area") == layout["area"]:
            continue
        name = other.get("name") or f"map {other['area']}"
        for (area, (x, y)), (there, rect) in product(arrivals, ends(other, "inside", "outside")):
            if area == there and within((x, y), rect):
                raise ValueError(f"The arrival square {x}, {y} on map {area} is in a door of {name}. Choose one outside it")
        for (area, (x, y)), (there, rect) in product(ends(other, "enter", "leave"), boxes):
            if area == there and within((x, y), rect):
                raise ValueError(f"A door of {name} brings the party to {x}, {y} on map {area}, in this map's door. Move that door")


def doorway(chunks, layout, numbers=None, find=None):
    """Register two 6Ah rectangles for each door. Append moves so existing GPL offsets stay put. FIND: the layout
    with an area number, for a door to an added map (the saved ones)."""
    from . import areastory  # (it imports this module)
    game, dst = layout["game"], layout["area"]
    master(chunks, game, dst)
    found = doors(layout)
    ids = [door.get("id", 1) for door in found]
    if len(set(ids)) != len(ids) or any(type(n) is not int or n < 1 for n in ids):
        raise ValueError("Give each door its own id")
    for door in found:
        other = number(door["from"], 1, 255)
        if other == dst or other not in SLOTS[game]:
            raise ValueError("Choose another map for the doorway")
        there = (find(other) if find else added(game, other)) or {}  # (one of the game's own that a map changes, too)
        if other in FREE[game]:
            if not there:
                raise ValueError(f"A door leads to map {other}, which isn't there. Save that map first, or remove the door")
            master(chunks, game, other)
        if any("repeat_after" in encounter for encounter in areastory.encounters(there)):
            raise ValueError(f"Area {other} has a repeat encounter, which needs scripted exits. Use a trigger with a move")
        near = [each for each in found if each["from"] == other]
        for arrival, rects in (("enter", [each["inside"] for each in found]),
                               ("leave", [each["outside"] for each in near])):
            if any(within(door[arrival], rect) for rect in rects):
                raise ValueError("Choose an arrival square outside the doorway")
        _door(chunks, layout, door, there, numbers)


def _door(chunks, layout, door, there, numbers):
    from . import areahooks, areastory  # (they import this module)
    dst, other = layout["area"], door["from"]
    # Use short, existing travel scripts with room at the end for the moves.
    script = 80 if layout["game"] == "sl" else 39
    part = f" {door['id']}" if door.get("id", 1) > 1 else ""
    for area, side, target, arrival in ((other, "outside", dst, "enter"), (dst, "inside", other, "leave")):
        x, y, width, height = door[side]
        square(x, y)
        number(width, 1, COLS - x)
        number(height, 1, ROWS - y)
        tx, ty = door[arrival]
        square(tx, ty)
        body = chunks["GPL ", script]
        offset = number(len(body), 1, 32767)
        trigger = x, y, width, height, offset, script, 0
        areahooks.register(chunks, ("MAS ", area), _command(0x6A, *trigger))
        # A save stores the GPLI entry number, not the script offset.
        entries = chunks[kalzith.ENTRIES]
        entry = areastory.entry_number(numbers or areanumbers.Numbers(), chunks, f"door {side}{part}")
        chunks[kalzith.ENTRIES] = entries + kalzith.ENTRY.pack(entry, offset, script)
        travel = b""
        if side == "outside" and door.get("cleanup"):
            # SL's west exit from the Elven Slavers runs this before the move.
            # GPL 99 checks flag 189 itself and needs the old area number.
            if layout["game"] != "sl" or other != 20:
                raise ValueError("Encounter cleanup requires the Elven Slavers exit")
            travel = _command(0x14, 1, 99)
        left = layout if side == "inside" else there  # (its encounters may roll again next time)
        if visits := [encounter["visit"] for encounter in areastory.encounters(left)]:
            flags = {**areastory.shared_flags(layout["game"], left), **left.get("flags", {})}
            for visit in visits:
                travel += gpl.encode_op((0x16, areastory.flag_write(flags[visit], False)))
        chunks["GPL ", script] = body + travel + _command(0x5E, 0x7FFE, target, tx, ty, 0) + b"\x31"


# what the last install left out, each "the area in FILE (why)": the Loader names them in its
# "Started without" line and starts the game with the rest (a player's layout never stops a start)
LEFT_OUT = []


def item_numbers(game):
    """The object number of each item the shipped layouts make, by "AREA/KEY" (areanumbers' book keeps them)."""
    from . import areaitems, areanumbers
    return {f"{area}/{key}": areaitems.OBJECT_FIRST + slot
            for area, kinds in areanumbers.read(areanumbers.shipped_file(game)).items()
            for key, slot in kinds[areanumbers.ITEM].items()}


def install(folder, dos, game, other_folder=None):
    """Apply layouts after the normal copies. A layout that can't be built is left out (LEFT_OUT) and
    the others still go in; returns None, or why none could (the game then starts without them)."""
    del LEFT_OUT[:]
    try:
        _install(folder, Path(dos), game, other_folder)
    except ERRORS as e:
        LEFT_OUT.append(f"the new areas ({e})")
        return f"Could not build {game} areas: {e}"
    from . import areatest
    if areatest.CURRENT and areatest.CURRENT.game == game:
        areatest.CURRENT.install(dos)
    return None


def layouts_of(paths):
    """{file: its layout} of those in PATHS, but for any that can't be read or is half written (said as they are built)."""
    out = {}
    for path in paths:
        with contextlib.suppress(*ERRORS):
            layout = read_layout(path)
            for area in (layout["area"], *layout.get("was", ())):
                number(area, 1, 255)
            if not (all(isinstance(spec, dict) for spec in layout.get("items", {}).values()) and
                    all(isinstance(layout.get(kind, []), list) for kind in ("triggers", "actors"))):
                raise ValueError("Unfinished")
            out[path.name] = layout
    return out


def _install(folder, dos, game, other_folder, paths=None):
    from . import areacasts, arealights, arealimits, areastory, areaweather, icons, prepcache, ravager, worldgear
    ours = areanumbers.shipped_layouts(game)
    if paths is None:
        # (the maps that ship first: a player's own with one's area would leave out all that need it)
        paths = sorted(layout_files(LAYOUTS / game), key=lambda p: (p.name not in ours, p.name))
    marker = dos / (game + "-areas.json")
    from . import areaitems, areamusic, carried, messengers, ravitems
    item_path = dos / (game + "-area-items.json")
    areaitems.mend(dos, game, paths)
    book = areaitems.read(dos, game)
    before_numbers = {"reserved": book["reserved"]} if "reserved" in book else {}  # (an older Loader's: areanumbers)
    names = {**book.get("names", {}), **{str(row["slot"]): row["name"] for row in book.get("active", {}).values()}}
    if names:  # (the items' names as last built, kept while their map is left out: areanumbers.Book.recognise)
        before_numbers["names"] = names
    made_as = book.get("made", {})  # (... and the whole of each, as its map had it)
    if made_as:
        before_numbers["made"] = made_as
    inventory = {}
    numbers = areanumbers.load(dos, game)
    theirs = [p for p in layout_files(LAYOUTS / game) if p.name not in ours]  # (those left out too)
    layouts = layouts_of(theirs)
    was = {name: set(map(str, layout.get("was", ()))) for name, layout in layouts.items()}
    numbers.recognise(layouts, *({int(n): what for n, what in kept.items()} for kept in (names, made_as)))
    numbers.settle({name: layout["area"] for name, layout in layouts.items()}, set().union(*was.values()))
    paths = sorted(paths, key=lambda p: numbers.turn(p.name, bool(was.get(p.name))) if p.name not in ours else -1)
    if Path(folder).resolve() == dos.resolve():
        raise ValueError("The game folder must be separate from the Loader's dos folder")
    if book.get("active"):
        gff.write_atomic(str(item_path), json.dumps(before_numbers).encode())
    areamusic.clear(dos, game)
    # Normal overrides have already been refreshed or removed by the Loader. Any other region's copy is an
    # earlier start's layout, listed in the marker or not (a marker lost or cut short left the map in, #1477).
    normal = (set(ravager.region_copies()) if game == "wotr" else
              {kalzith.REGION_FILE, *(worldgear.region_file(n) for n in worldgear.regions(
                  worldgear.GIFTS + worldgear.MAGIC))})
    for n in SLOTS[game]:
        if region_file(game, n) not in normal:
            (dos / region_file(game, n, True)).unlink(missing_ok=True)
    marker.unlink(missing_ok=True)
    if not paths:
        return
    stock = Stock(folder, game, other_folder)
    scripts = dos / (ravager.SCRIPT_COPY if game == "wotr" else kalzith.SCRIPTS_FILE)
    raw = scripts.read_bytes()
    chunks = gff.read_gff(raw)
    object_path = dos / (ravager.OBJECTS_COPY if game == "wotr" else icons.OBJECTS_FILE)
    objects = object_data = None
    undone, plain = {}, {}
    objects_changed = False
    taken, built, weather, music = {}, {}, {}, {}
    casters = 0
    # The game's files as they are now: a slot that was free at Save can have been filled since (a region
    # added, or a script moving the party there; PR #1062), so it is checked again here.
    reasons = stock_slot_reasons(stock)
    dependencies = {}
    standing = []  # (the maps built so far)
    owners = {}  # {area number: (file, layout)} of the maps to build, for the doors between them
    for name, layout in layouts_of(paths).items():
        owners.setdefault(layout["area"], (name, layout))
    for path in paths:
        # each layout on a copy of the scripts: one that fails leaves no half-made doorway behind
        trial = dict(chunks)
        try:
            layout = read_layout(path)
            src, dst = layout["source"], layout["area"]
            if dst in built:
                raise ValueError(f"it repeats area {dst}: give it a free number in the area editor")
            if reasons.get(dst):
                raise ValueError(f"area {dst} is not free in these files ({reasons[dst]})")
            name = stock.filename(number(src, 1, 255))
            override = dos / stock.filename(src, True)
            original = override if src == dst and name in normal and not ownfiles.gone(override) else stock.files[name]
            data = opened(original).read()
            if areaart.needs_other(layout):
                stock.other  # Fail this layout before touching either prepared file.
            # (the map goes in the Loader's copy of the objects file, which the game searches for pictures
            # too; a folder without that copy or RESOURCE.GFF keeps the old empty map)
            overhead = (game == "sl" and "RESOURCE.GFF" in stock.files and not ownfiles.gone(object_path)
                        and areamap.needed(stock.resources, dst))
            # (its own actors, or the ones the builder adds for its wells and borrowed fire rings, #1329)
            acted = "actors" in areaart.at_home(stock, layout)
            if objects is None and (overhead or areaart.local_art(layout) or "rest" in layout or layout.get("rims") or
                                    layout.get("items") or areamade.used(layout) or acted or areaart.has_art(layout) or
                                    areaart.needs_other(layout, "object") or
                                    not ownfiles.gone(object_path) and areaart.uneven(stock, layout)):
                object_data = object_path.read_bytes()
                objects = gff.read_gff(object_data)
                # An addition of the mod's that is switched off (Tyr's feyrs) can still stand on a map.
                if game == "sl":
                    objects.update(areaart.books(objects))  # (their pictures have numbers of their own)
                    # (people without their kits and specs: a map's own sheets say which its people have)
                    plain = npckits.without(objects, stock.objects)
                    undone = {key: objects[key] for key in plain}
                    objects.update(plain)
                absent = {n for kind, n in stock.objects if kind == "OJFF" and ("OJFF", n) not in objects}
                objects.update((key, chunk) for key, chunk in stock.objects.items() if key[1] in absent)
            borrowed = areaart.Imports(stock, objects)
            borrowed.installing, borrowed.dos = True, str(dos)
            borrowed.numbers = numbers.of(dst)
            borrowed.inventory = dict(inventory)
            if game == "wotr" and layout.get("items"):
                borrowed.kept = len(ravager.read_added(str(dos)).get(ravitems.NAMES_CHUNK, b"").splitlines())
            region, art = stock.build(layout, gff.read_gff(data), borrowed)
            apply_art(trial, layout, art)
            doorway(trial, layout, borrowed.numbers, lambda n: owners.get(n, (None, None))[1])
            apart(layout, standing)  # (the maps that are in already stay: the ones that ship, then the older)
            flags = layout.get("flags", {})
            areastory.validate_flags(stock, flags, taken, layout.get("counters", {}))
            if misplaced := areastory.misplaced({**layout, "game": game}):
                raise ValueError(f"The number of {misplaced[0]} is the hour's. Open the map in the area editor: it offers a free one")
            edits = borrowed.chunks
            if acted or "triggers" in layout or "rest" in layout or borrowed.item_ids or \
                    layout.keys() & {"hooks", "questions", "shifts", "obelisk"}:
                edits.update(areastory.compile_story(borrowed, region, trial, taken))
            if objects is not None:
                own = set(OBJECT.iter_unpack(stock.region(src)["ETAB", src])) if src == dst else ()
                region["ETAB", dst] = b"".join(OBJECT.pack(*row) for row in borrowed.level(
                    OBJECT.iter_unpack(region["ETAB", dst]), own))
            key = "BMP ", areamap.picture_number(dst)
            if overhead and key not in edits and key not in objects:
                # M opens picture 20120 + the area; a free slot has none (an empty map, an hourglass).
                # (a layout's own art numbered there keeps it: the map stays empty, as before)
                edits[key] = areamap.overview(region, dst, art["PAL ", dst])
            claims = areastory.validate_flags(stock, flags, taken, borrowed.layout.get("counters", {}))
            if game == "sl":
                messengers.readable(trial, ("MAS ", dst))
            else:
                carried.readable(trial, ("MAS ", dst))
            arealimits.require_room(arealimits.measure(borrowed, region, trial, edits))
            areastory.retire_entries(borrowed.numbers, trial)
            required = layout.get("requires", [])
            if not isinstance(required, list) or not all(isinstance(f, str) for f in required):
                raise ValueError("Expected a list of required layout filenames")
            required = [*required, *(owners[door["from"]][0] for door in doors(layout)
                                      if door["from"] in FREE[game] and door["from"] in owners)]
            climate = areaweather.settings(layout)
            timed = [obj for obj, ref in borrowed.refs.items() if islesart.scenery(ref) in islesart.TIMED]
            if timed:
                sky, night, *more = climate or [None, None]
                climate = [sky, night, timed, *more[1:]]
            climate = areacasts.marked(arealights.marked(climate, borrowed.lights), borrowed.casts)
            if casters + len(borrowed.casts) > areacasts.ROWS:
                raise ValueError(f"the maps have more than {areacasts.ROWS} creatures with spells of their own")
            made = gff.write_gff(data, region)
        except ERRORS as e:
            LEFT_OUT.append(f"the area in {path.name} ({e})")
            continue
        taken.update({word: areastory.owner(name, path.name) for (word, bit), name in claims.items()
                      if word not in areastory.CLOCK_WORDS[game].values()})
        if edits:
            objects.update(edits)
            objects_changed = True
        borrowed.numbers.keep()
        numbers.files[str(dst)] = path.name
        casters += len(borrowed.casts)
        inventory = borrowed.inventory
        dependencies[path.name] = set(required)
        weather[dst] = climate
        music[dst] = *areamusic.settings(stock, layout), src
        built[dst] = made
        standing.append(layout)
        chunks = trial
    # A route into an absent map can strand the party. Drop incomplete
    # groups and rebuild the remaining scripts from the clean input once.
    keep = set(dependencies)
    while True:
        missing = {name for name in keep if dependencies[name] - keep}
        if not missing:
            break
        for name in sorted(missing):
            need = ", ".join(sorted(dependencies[name] - keep))
            LEFT_OUT.append(f"the area in {name} (requires {need})")
        keep -= missing
    if not keep:
        return
    if len(keep) != len(dependencies):
        return _install(folder, dos, game, other_folder, [p for p in paths if p.name in keep])
    packed = gff.write_gff(raw, chunks)
    writes = []  # (file, data): the scripts last, and all or none of them (PR #1062: a failed script write
    # once left the new map in place without its doorway)
    if objects_changed:
        objects.update(npckits.again(objects, undone, plain))
        objects.update(idle.again(objects, game == "wotr"))  # (the maps' own people move while they stand too)
        objects = picturelimit.within(gff.read_gff(object_data), objects, game == "wotr")  # (none too large to be drawn)
        # Dressers rewrite the party banks in place. Packing away the reserved
        # space silently replaces larger outfits with plain figures.
        packed_objects = gff.write_gff(object_data, objects, preserve_room=("BMP ", "CBMP", "SCMD"))
        writes.append((object_path, packed_objects))
    reserved = before_numbers.get("reserved", {}) if numbers.odd else numbers.reserved()
    if inventory or reserved:
        for name in keep & layouts.keys():
            here = numbers.maps[str(layouts[name]["area"])][areanumbers.ITEM]
            made_as = {**made_as, **{str(here[key]): spec for key, spec in layouts[name].get("items", {}).items() if key in here}}
        names, made_as = ({n: what for n, what in kept.items() if int(n) in reserved.values()} for kept in (names, made_as))
        writes.append((item_path, json.dumps({**({"reserved": reserved} if reserved else {}), "active": inventory,
                                              **({"names": names} if names else {}),
                                              **({"made": made_as} if made_as else {})}).encode()))
    writes.append((marker, json.dumps(weather if any(weather.values()) else list(built)).encode()))
    writes += [(dos / stock.filename(n, True), data) for n, data in built.items()]
    writes += areamusic.files(stock, dos, music)
    writes.append((scripts, packed))
    areanumbers.save(numbers, dos, game)
    before = [(f, ownfiles.read(f)) for f, _ in writes]
    done = []
    try:
        for f, data in writes:
            if f == object_path or (f == scripts and game == "wotr"):
                prepcache.forget(str(f))
            gff.write_atomic(str(f), data)
            done.append(f)
    except OSError:
        for f, old in before:
            if f not in done:
                continue
            try:  # back as it was: an override that was there before stays, a new one goes
                if old is None:
                    f.unlink(missing_ok=True)
                else:
                    gff.write_atomic(str(f), old)
            except OSError:
                pass
        raise
