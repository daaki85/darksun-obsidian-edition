"""Pieces of the games' own maps: a house, a ruin or a stretch of cliff, set down on a layout.

A piece is only references: each square's area and tile number, its blocking and wall picture, and the
scenery that stands on it. Nothing of the game's art is stored. People, chests, loose items and scripts
stay behind. Once down, the piece is ordinary tile, blocking and object edits, so everything can change it.

    piece = lift(stock, 11, (40, 30, 12, 10)).trimmed()   # area, (column, row, width, height) in squares
    put = place(stock, layout, piece, 60, 44)              # a new layout. LAYOUT itself is not touched
    put.squares, put.tiles, put.left                       # what changed, tiles added, numbers still free

A negative area is one of the other game's. To count before deciding, call place and drop the result.
"""
import copy
import struct
from dataclasses import dataclass, field, replace

from PIL import Image

from . import areaart, areacheck, arearecast, areas, areastory, islesart, regionmap as art
from .areas import COLS, OBJECT, ROWS, SQ, anchor

WALL = 31  # The grid byte's low bits: which of the area's wall pictures stands there.
MOST = 255  # Tile pictures one map can hold.
BLACK = 0  # A square with no tile. Set down, it takes the Isles tunnel bank's black one.
DARKNESS = {game: {"art": "grey-isles/tunnel", "tile": n} for game, n in (("sl", 130), ("wotr", 82))}


def around(x, y):
    return {(x+i, y+j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j}


def beside(x, y):
    return (x+1, y), (x-1, y), (x, y+1), (x, y-1)


def spread(starts, inside, step=beside):
    """The squares of INSIDE that STARTS reach."""
    found, todo = set(), list(starts)
    while todo:
        pos = todo.pop()
        if pos in inside and pos not in found:
            found.add(pos)
            todo.extend(step(*pos))
    return found


@dataclass(frozen=True)
class Piece:
    area: int
    rect: tuple
    ground: dict  # {(across, down): tile}
    grid: dict  # {(across, down): grid byte}
    things: tuple  # ETAB rows, their pixels counted from the piece's corner
    behind: tuple  # for each of the things, the squares its picture covers
    left_out: int  # people, chests and loose items that stayed behind

    def trimmed(self):
        """Without the open ground round it, and without the ends of other things the rectangle cut off.

        The ground goes as far in from the edge as three squares abreast can walk, so a doorway keeps
        a room. Shade and ragged borders right beside the piece stay with it."""
        _, _, w, h = self.rect
        cells = {(x, y) for y in range(h) for x in range(w)}
        clear = {pos for pos in cells if self.open(pos)}
        rim = {(x, y) for x, y in cells if x in (0, w-1) or y in (0, h-1)}

        def block(x, y):
            return around(x, y) | {(x, y)}
        # The middles of open 3 by 3 blocks. Past the edge counts as open, so the walk starts there.
        todo = [(x, y) for x in range(-1, w+1) for y in range(-1, h+1) if x in (-1, w) or y in (-1, h)]
        seen, walked = set(), set()
        while todo:
            pos = todo.pop()
            if pos in seen or block(*pos) & cells - clear:
                continue
            seen.add(pos)
            walked |= block(*pos) & cells
            todo.extend(p for p in around(*pos) if -1 <= p[0] <= w and -1 <= p[1] <= h)
        plain = {self.ground.get(pos) for pos in rim & walked}
        solid = cells - clear
        gone = {pos for pos in walked if self.ground.get(pos) in plain or not around(*pos) & solid}
        # Past an indoor map's walls there is only black.
        gone |= spread(rim, {pos for pos in cells if self.ground.get(pos) == BLACK})
        # What is left falls into groups. Drop the cut ends: those on the edge, but for the largest group.
        groups, left = [], cells - gone
        while left:
            groups.append(spread([min(left)], left, around))
            left -= groups[-1]
        for group in sorted(groups, key=len)[:-1]:
            if group & rim:
                gone |= group
        # Wake's walls are pictures two squares high that may stand on open ground. Those that reach the
        # piece belong to it, and the ground behind them shows in their windows.
        kept = cells - gone
        stacked = not any(v & WALL for v in self.grid.values())  # (Shattered Lands' walls are in its grid)
        walls, waiting = [], [i for i in range(len(self.things)) if self.behind[i]]

        def reaches(i):
            x, y = self.foot(i)
            return self.behind[i] & kept or stacked and kept & {(x, y), (x, y+1), (x, y+2)}
        while joined := [i for i in waiting if reaches(i)]:
            walls += joined
            waiting = [i for i in waiting if i not in joined]
            kept = kept.union(*(self.behind[i] for i in joined))
        gone -= {pos for pos in kept if self.ground.get(pos) != BLACK}
        # Close the holes inside it.
        return self.without(spread(rim, gone), walls)

    def foot(self, i):
        return self.things[i][0]//SQ, self.things[i][1]//SQ

    def open(self, pos):
        value = self.grid[pos]
        return areacheck.open_square(value) and not value & WALL

    def without(self, squares, keep=()):
        """The piece with some squares left off, and the scenery that stands on them but for KEEP's."""
        kept = [i for i in range(len(self.things)) if i in keep or self.foot(i) not in squares]
        return replace(self, ground={p: t for p, t in self.ground.items() if p not in squares},
                       grid={p: v for p, v in self.grid.items() if p not in squares},
                       things=tuple(self.things[i] for i in kept), behind=tuple(self.behind[i] for i in kept))

    def toggled(self, piece, pos):
        """PIECE, a part of this one, with a square left out or put back, and what stands on it."""
        if pos in piece.ground:
            return piece.without({pos})
        kept = {*piece.ground, pos}
        things = {*piece.things, *(r for i, r in enumerate(self.things) if self.foot(i) == pos)}
        return self.without(self.ground.keys() - kept, [i for i, r in enumerate(self.things) if r in things])


@dataclass
class Placed:
    layout: dict
    squares: list
    tiles: list  # (area, tile) pictures the map didn't hold before
    left: int  # tile numbers still free
    things: int
    notes: list = field(default_factory=list)


def donor(stock, area):
    return stock.other if area < 0 else stock


def stays(source, n, foreign):
    """Whether an object stays behind: a person, a chest or a loose item. A torch or a well comes along, and
    so does a door within its own game. From the other game it would never open."""
    return ("RDFF", n) in source.objects and (not areacheck.fixture(source, n) or foreign and door(source.game, n))


def door(game, n):
    """A number the engine opens and shuts as a door. Under any other number it would stay as it is."""
    return any(first <= n <= last for first, last in areastory.DOOR_NUMBERS[game])


def covered(source, row):
    """The squares a thing's picture stands before, its windows and doorways filled in."""
    x, y, height, flags, obj = row
    try:
        dx, dy, frame = art.object_frame(art.Files(chunks=[source.objects]), obj)
    except (KeyError, struct.error):
        return frozenset()
    mask = frame.mask.convert("L")
    if flags & 0x80:
        mask = mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    # Fill each column from its top to its foot.
    solid = Image.new("L", mask.size)
    for column in range(frame.w):
        if box := mask.crop((column, 0, column+1, frame.h)).getbbox():
            solid.paste(255, (column, box[1], column+1, box[3]))
    left, top = x - dx, y - dy - height
    found = set()
    for col in range(left // SQ, (left + frame.w - 1) // SQ + 1):
        for row in range(top // SQ, (top + frame.h - 1) // SQ + 1):
            part = solid.crop((col*SQ - left, row*SQ - top, (col+1)*SQ - left, (row+1)*SQ - top))
            if part.histogram()[255] * 3 >= 2*SQ*SQ:
                found.add((col, row))
    return frozenset(found)


def blacks(source, n):
    """The tiles of an area that are nothing but black: past an indoor map's walls."""
    region, colours = source.region(n), art.colours(source.palette(n))
    found = {0}
    for (kind, t) in region:
        if kind == "TILE":
            used = art.first_frame(region[kind, t]).pix.getcolors()
            if used and all(not any(colours[3*i:3*i+3]) for _, i in used):
                found.add(t)
    return found


def lift(stock, area, rect):
    """The piece of one of the game's own maps inside RECT, (column, row, width, height) in squares."""
    source, n = donor(stock, area), abs(area)
    col, row, w, h = rect
    if w < 1 or h < 1 or col < 0 or row < 0 or col+w > COLS or row+h > ROWS:
        raise ValueError("The piece must lie inside the map")
    region = source.region(n)
    ground, grid = region[source.ground, n], region["GMAP", n]
    cells = {(x, y): areas.square(col+x, row+y) for y in range(h) for x in range(w)}
    things, left_out = [], 0
    for x, y, height, flags, obj in OBJECT.iter_unpack(region["ETAB", n]):
        x, y = x - col*SQ, y - row*SQ
        if not (0 <= x < w*SQ and 0 <= y < h*SQ):
            continue
        if stays(source, abs(obj), area < 0):
            left_out += 1
        elif ("OJFF", abs(obj)) in source.objects:
            things.append((x, y, height, flags, obj))
    black = blacks(source, n)
    tiles = {pos: BLACK if ground[i] in black or ("TILE", ground[i]) not in region else ground[i]
             for pos, i in cells.items()}
    return Piece(area, tuple(rect), tiles, {pos: grid[i] for pos, i in cells.items()}, tuple(things),
                 tuple(covered(source, row) for row in things), left_out)


def designs(stock, layout):
    """The different tile pictures a layout's map holds, as the build counts them."""
    src = layout["source"]
    region = stock.region(src)
    base = bytes([layout["fill"]]) * (COLS*ROWS) if "fill" in layout else region[stock.ground, src]
    blocks = stock.grounds(layout)
    edits = {areas.square(x, y): (a, t) for x, y, a, t in stock.tiles(layout)}
    recasts = arearecast.load(stock, layout)
    found = {(src, t) for i, t in enumerate(base) if i not in edits}
    for i, (a, t) in edits.items():
        if a in blocks and (shown := islesart.clear_colours(stock.game, a, t)):
            found.add((a, t, islesart.phase(stock.game, a, t, i % COLS, i // COLS, [blocks[a][n][1] for n in shown])))
        else:
            redrawn = a in recasts and (a != src or t in recasts[a].kit["land"] or t in recasts[a].kit["shade"])
            found.add((a, t, recasts[a].phase(t, i % COLS, i // COLS)) if redrawn else (a, t))
    return found


def regional(source, obj, own, target):
    """Whether an object's picture uses colours that differ between two palettes."""
    try:
        frame = art.object_frame(art.Files(chunks=[source.objects]), obj)[2]
    except (KeyError, struct.error):
        return False
    counts = frame.pix.histogram(frame.mask.convert("L"))
    return any(counts[i] and own[3*i:3*i+3] != target[3*i:3*i+3] for i in range(1, 256))


def recolour(stock, layout, area, objects):
    """Have the builder redraw an area's scenery in the map's colours, where its own differ there."""
    source = donor(stock, area)
    own, target = source.palette(abs(area)), arearecast.palette_of(stock, layout)
    if own == target:
        return
    listed = areaart.recoloured(layout)
    fresh = [n for n in objects if n not in listed and not (area > 0 and door(stock.game, n))
             and regional(source, n, own, target)]
    if fresh:
        table = layout.setdefault("recolour", {})
        table[str(area)] = sorted({*table.get(str(area), []), *fresh})


def walls(stock, layout, piece):
    """{the piece's wall numbers: this map's}, adding the wall pictures the map lacks to LAYOUT."""
    wanted = {v & WALL for v in piece.grid.values() if v & WALL}
    if wanted and stock.game == "wotr":
        raise ValueError("This piece has Shattered Lands wall pictures. Wake of the Ravager has nowhere to put them")
    return wall_numbers(stock, layout, piece.area, wanted)


def wall_numbers(stock, layout, area, wanted):
    """{an area's wall numbers: this map's} for the WANTED ones, adding the pictures the map lacks to LAYOUT."""
    if not wanted:
        return {}
    src = layout["source"]
    holds = {w: (src, w) for w in range(1, 32) if ("WALL", src*100 + w - 1) in stock.scripts}
    holds.update({w: (a, picture) for w, a, picture in layout.get("walls", [])})
    grid = stock.build(layout)[0]["GMAP", layout["area"]]
    used = {v & WALL for v in grid}
    numbers = {}
    for w in sorted(wanted):
        if w <= WALL and ("WALL", area*100 + w - 1) not in stock.scripts:
            numbers[w] = 0
            continue
        same = next((n for n, picture in holds.items() if picture == (area, w)), None)
        if same is None:
            free = [n for n in range(1, 32) if n not in used and n not in numbers.values()]
            if not free:
                raise ValueError("No wall numbers left on this map. It can hold 31 wall pictures")
            # Keep the map's own spare pictures for as long as there are empty numbers.
            same = min(free, key=lambda n: (n in holds, n))
            layout["walls"] = [r for r in layout.get("walls", []) if r[0] != same] + [[same, area, w]]
            holds[same] = area, w
        numbers[w] = same
    return numbers


def wall_value(stock, layout, area, value):
    """A grid value of an area's as this map holds it: the wall picture may have another number here."""
    return value & ~WALL | wall_numbers(stock, layout, area, {value & WALL})[value & WALL]


def cleared(stock, layout, squares):
    """Take the scenery the layout itself added off these squares. People, chests and anything a script
    uses stay, and so does what the source map came with: its scripts count those places."""
    acting = {(a["at"][0], a["at"][1]) for a in layout.get("actors", [])}

    def goes(index, record):
        if index is not None or not record or tuple(record[:2]) in acting or (
                record[0]//SQ, record[1]//SQ) not in squares:
            return False
        ref = record[4]
        if isinstance(ref, dict) and "art" in ref:
            return bool(islesart.scenery(ref))
        source, n = (stock.other, ref["object"]) if isinstance(ref, dict) else (stock, abs(ref))
        return not stays(source, n, source is not stock)
    rows = layout.get("objects", [])
    kept = [row for row in rows if not goes(*row)]
    gone = [anchor(record) for index, record in rows if goes(index, record)]
    shadows = layout.get("shadows", {})
    if gone and "scenery" in shadows:
        # Another decoration may stand at the same pixel, the source map's own too. Its shadow stays with it.
        src = layout["source"]
        own = dict(enumerate(OBJECT.iter_unpack(stock.region(src)["ETAB", src])))
        own.update((index, record) for index, record in kept if index is not None)
        left = [anchor(record) for record in own.values() if record]
        left += [anchor(record) for index, record in kept if index is None]
        shadows["scenery"] = [at for at in shadows["scenery"] if at not in gone or at in left]
    if gone:
        layout["objects"] = kept
    return len(gone)


def place(stock, layout, piece, col, row, clear=True):
    """A copy of LAYOUT with the piece's corner at a square, as a Placed. Raises ValueError if the
    piece runs off the map or needs more tile or wall numbers than the map has left. CLEAR takes away
    the scenery the layout had on the squares it covers."""
    _, _, w, h = piece.rect
    kept = list(piece.ground) + [(x//SQ, y//SQ) for x, y, *_ in piece.things]
    if any(not (0 <= col+x < COLS and 0 <= row+y < ROWS) for x, y in kept):
        raise ValueError("The piece runs off the map there")
    before = designs(stock, layout)
    layout = copy.deepcopy(layout)
    notes = []
    source, src = donor(stock, piece.area), layout["source"]
    target = stock.palette(src) if "palette" not in layout else stock.build(layout)[0]["PAL ", layout["area"]]
    own = source.palette(abs(piece.area))
    changes = own != target
    if changes and piece.area > 0 and not layout.get("remap tiles"):
        old = {a for _, _, a, _ in stock.tiles(layout) if 0 < a < 256 and a != src and stock.palette(a) != target}
        if old or layout.get("walls"):
            notes.append("Its colours may be off: this map's older imported tiles keep their own colour numbers")
        else:
            layout["remap tiles"] = True

    # An import that is the same picture as one of the map's own takes that number.
    region = stock.region(src)
    local = {} if piece.area < 0 or changes else {chunk: t for (kind, t), chunk in region.items() if kind == "TILE" and t}
    pictures = source.region(abs(piece.area))
    tiles = {(r[0], r[1]): r for r in layout.get("tiles", [])}
    for (x, y), t in piece.ground.items():
        pos = col+x, row+y
        if t == BLACK:
            ref = [DARKNESS[stock.game]]
        elif piece.area < 0:
            ref = [{"game": source.game, "area": -piece.area, "tile": t}]
        elif pictures["TILE", t] in local:
            ref = [src, local[pictures["TILE", t]]]
        else:
            ref = [piece.area, t]
        tiles[pos] = [*pos, *ref]
    layout["tiles"] = list(tiles.values())
    after = designs(stock, layout)
    if len(after) > MOST:
        raise ValueError(f"This piece needs {len(after) - len(before)} new tile pictures and the map has "
                         f"room for {max(0, MOST - len(before))}")

    numbers = walls(stock, layout, piece)
    squares = {(col+x, row+y) for x, y in piece.ground}
    if clear and (removed := cleared(stock, layout, squares)):
        notes.append(f"Took away {removed} pieces of your scenery it covers")
    # A cliff's rim is part of the ground: Wake lists it, Shattered Lands has it in the grid.
    if rims := [r for r in layout.pop("rims", []) if (r[0], r[1]) not in squares]:
        layout["rims"] = rims
    grid = {(r[0], r[1]): r for r in layout.get("grid", [])}
    for (x, y), v in piece.grid.items():
        if 0 <= col+x < COLS and 0 <= row+y < ROWS and ((x, y) in piece.ground or v):
            grid[col+x, row+y] = [col+x, row+y, v & ~WALL | numbers.get(v & WALL, 0)]
    layout["grid"] = list(grid.values())

    for x, y, height, flags, obj in piece.things:
        ref = {"game": source.game, "object": abs(obj)} if piece.area < 0 else obj
        layout.setdefault("objects", []).append(
            [None, [col*SQ + x, row*SQ + y, height, flags & 0x80 if piece.area < 0 else flags, ref]])
    recolour(stock, layout, piece.area, {abs(row[4]) for row in piece.things})

    standing = sum((x//SQ, y//SQ) in squares for x, y, *_ in
                   OBJECT.iter_unpack(stock.build({**layout, "rims": []})[0]["ETAB", layout["area"]]))
    if standing > len(piece.things):
        notes.append(f"{standing - len(piece.things)} things already on your map stand in the same squares")
    if piece.left_out:
        notes.append(f"Stayed behind: {piece.left_out} (people, chests, loose items)")
    return Placed(layout, sorted(squares), sorted((k[0], k[1]) for k in after - before), MOST - len(after),
                  len(piece.things), notes)


def drawn(stock, layout):
    """(what LAYOUT borrows, its region, the files that draw it)."""
    borrowed, n = areaart.Imports(stock), layout["area"]
    region, extra = stock.build(layout, borrowed=borrowed)
    if stock.game == "wotr":
        extra.update(areaart.fountain_art(stock, region["PAL ", n]))
    return borrowed, region, art.Files(chunks=[region, extra, borrowed.chunks, stock.objects])


def shown(stock, area):
    """The files that draw a map that isn't open: one of the game's own, or an added one as its file was saved."""
    if area not in areas.FREE[stock.game]:
        return art.Files(chunks=[stock.region(area), stock.objects, stock.scripts])
    layout = areas.added(stock.game, area)
    if layout is None:
        raise ValueError(f"No map has the number {area}")
    before = stock.neighbours.get(area)
    if not before or before[0] != layout:
        before = stock.neighbours[area] = layout, drawn(stock, layout)[2]
    return before[1]


def pictured(stock, area):
    """A map as a picture, for choosing it or a piece of it."""
    return art.render(shown(donor(stock, area), abs(area)), tint_alpha=0)
