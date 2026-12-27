"""The world map's drawing: the land seen from above, with the places the party knows and dark dust over the rest.

The pictures are our own (art/world-map/, made by prototypes/world-map/draw.py, which says what each holds); this
lays them together for a party in plain Python. Another drawing replaces those pictures and this module alone:
worldmap.py knows the places by name, worldmapscreen.py asks for `picture`.
"""
import json
import math
import struct
import zlib
from functools import lru_cache
from pathlib import Path

from . import art, smallfont

FOLDER = Path(__file__).resolve().parents[1] / "art" / "world-map"
SIZES = ((304, 162), (464, 228))  # the picture's, on the 320 x 200 board and the wide one
SHADOW, ROAD = 50, 101  # in an items picture: what a place's shadow adds to its number, and the first road's number

INK, HALO, HERE = (255, 246, 214), (20, 10, 16), (85, 255, 255)  # names, their edge, the party's own place
CHOSEN = (255, 218, 128)  # ... and the one clicked
MARKER = {"k": (20, 10, 16), "w": (255, 255, 255), "c": HERE, "d": (0, 162, 182)}
MARKER_ROWS = ("...kkkkk...", "...kwcdk...", "...kwcdk...", "...kwcdk...", "kkkkwcdkkkk", "kwccwccccdk", ".kwcccccdk.", "..kwcccdk..",
               "...kwcdk...", "....kdk....", ".....k.....")  # pointing down, its tip the middle of the last row
CITIES = "Draj", "Gulg", "Nibenay", "Raam", "Tyr", "Urik"
# The storm of dust over land not yet seen, dark to light
DUST = ((40, 8, 20), (60, 12, 28), (64, 16, 32), (76, 32, 44), (105, 40, 32), (125, 56, 48))
COARSE = 4  # the dust's edge is worked out on every fourth point


def write_png(path, width, height, pixels, palette=None):
    """An 8-bit picture, its rows unfiltered; PALETTE's colours, or greys."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\0" + pixels[y * width:(y + 1) * width] for y in range(height))
    out = [b"\x89PNG\r\n\x1a\n", chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 0 if palette is None else 3, 0, 0, 0))]
    if palette is not None:
        out.append(chunk(b"PLTE", bytes(int(v) for colour in palette for v in colour)))
    Path(path).write_bytes(b"".join(out + [chunk(b"IDAT", zlib.compress(rows, 9)), chunk(b"IEND", b"")]))


def read_png(path):
    """A picture of write_png's: its rows of bytes, and its colours (None for greys)."""
    data, at, packed, colours = Path(path).read_bytes(), 8, [], None
    while at < len(data):
        size, kind = struct.unpack_from(">I4s", data, at)
        body = data[at + 8:at + 8 + size]
        at += size + 12
        if kind == b"IHDR":
            width, height = struct.unpack_from(">2I", body)
        elif kind == b"PLTE":
            colours = [tuple(body[i:i + 3]) for i in range(0, size, 3)]
        elif kind == b"IDAT":
            packed.append(body)
    raw = zlib.decompress(b"".join(packed))
    step = width + 1
    if len(raw) != step * height or any(raw[y * step] for y in range(height)):
        raise ValueError(f"{path}: not one of the world map's pictures")
    return [raw[y * step + 1:(y + 1) * step] for y in range(height)], colours


@lru_cache(maxsize=None)
def places():
    return json.loads((FOLDER / "places.json").read_text("utf-8"))


@lru_cache(maxsize=None)
def _layer(name):
    return read_png(FOLDER / f"{name}.png")


def warm(sequel, wide):
    """Read the pictures of a game's sheets, kept from then on."""
    size = "wide" if wide else "small"
    for name in ("wake",) if sequel else ("draj", "tablelands"):
        for part in ("land", "marks", "items", "owner"):
            _layer(f"{name}-{size}-{part}")
    _layer(f"dust-{size}-edge"), _layer(f"dust-{size}-tone")


def small_type():
    """The combat log's small type, with a plainer m."""
    font = smallfont.SmallFont()
    font._cells["m"] = smallfont._cell("00001a15151500")
    return font


def letters(font, text):
    """The words' points as (x, y), the letters set one point apart, and their width."""
    out, left = [], 0
    for ch in text:
        width, data = font.glyph(ch)
        ink = [(i % width, i // width) for i, v in enumerate(data) if v == art.FONT_INK]
        if ink:
            first = min(x for x, _ in ink)
            out += [(left + x - first, y) for x, y in ink]
            left += max(x for x, _ in ink) - first + 2
        else:
            left += 3
    return out, left - 1


def block(font, lines, step):
    """Lines of words under one another, centred: their points from the upper left one, their width and height."""
    set_ = [letters(font, line) for line in lines]
    wide = max(w for _, w in set_)
    points = [(x + (wide - w) // 2, y + i * step) for i, (line, w) in enumerate(set_) for x, y in line]
    left, top = min(x for x, _ in points), min(y for _, y in points)
    points = [(x - left, y - top) for x, y in points]
    return points, max(x for x, _ in points) + 1, max(y for _, y in points) + 1


def name_block(lines, big, big_type, small=None):
    """A name on the map: the wide board has the game's own type, the other the small one."""
    return block(big_type, lines, 10) if big else block(small or small_type(), lines, 8)


class _Canvas:
    def __init__(self, rows):
        self.rows, self.h, self.w = rows, len(rows), len(rows[0])

    def dots(self, points, x, y, colour):
        for u, v in points:
            if 0 <= y + v < self.h and 0 <= x + u < self.w:
                self.rows[y + v][x + u] = colour

    def words(self, points, x, y, colour):
        self.dots({(u + i, v + j) for u, v in points for i in (-1, 0, 1) for j in (-1, 0, 1)}, x, y, HALO)
        self.dots(points, x, y, colour)


def _clear(sheet, w, h, owner, seen):
    """How surely each fourth point has been seen, 0 to 1.5, its edges soft."""
    cw, ch = (w + COARSE - 1) // COARSE, (h + COARSE - 1) // COARSE
    known = {i + 1 for i, p in enumerate(sheet["places"]) if p["name"] in seen}
    field = [[float(owner[y * COARSE][x * COARSE] in known) for x in range(cw)] for y in range(ch)]
    for a, b in sheet["roads"]:
        if a in known and b in known:  # a road walked is known all along
            (x0, y0), (x1, y1) = (sheet["places"][i - 1]["at"] for i in (a, b))
            n = max(abs(x1 - x0), abs(y1 - y0)) // 3 + 1
            for i in range(n + 1):
                cx, cy = round((x0 + (x1 - x0) * i / n) / COARSE), round((y0 + (y1 - y0) * i / n) / COARSE)
                for y in range(max(0, cy - 1), min(ch, cy + 2)):
                    for x in range(max(0, cx - 1), min(cw, cx + 2)):
                        field[y][x] = 1.
    for _ in range(2):
        field = [[(row[max(0, x - 1)] + row[x] * 2 + row[min(cw - 1, x + 1)]) / 4 for x in range(cw)] for row in field]
        field = [[(field[max(0, y - 1)][x] + field[y][x] * 2 + field[min(ch - 1, y + 1)][x]) / 4 for x in range(cw)] for y in range(ch)]
    scale = w / SIZES[0][0]
    spots = [(p["at"], (27, 20) if p["isle"] else (15, 11)) for p in sheet["places"] if p["name"] in seen]
    spots += [(at, (15, 11)) for name, at in sheet["spots"].items() if name in seen]
    for (px, py), (rx, ry) in spots:
        for y in range(ch):
            dy = (y * COARSE - py) / ry / scale
            if abs(dy) < 1.9:
                for x in range(cw):
                    d = math.hypot((x * COARSE - px) / rx / scale, dy)
                    field[y][x] = max(field[y][x], 1.5 - d * .8)
    return field


def _relief(colour):
    """The dust's colours over a point of the land, darker over its mountains, coasts and seas."""
    light = (colour[0] * 3 + colour[1] * 5 + colour[2] * 2) / 10
    share = max(.45, min(1.1, 1 + (light - 185) / 170))
    return tuple(tuple(min(255, round(c * share)) for c in dust) for dust in DUST)


def _storm(rows, field, edge, tone, faint):
    """The rows under a storm of dark dust for all that has not been seen, its front torn and thin. FAINT: the
    land's shape shows through."""
    cw, ch = len(field[0]), len(field)
    thin, shape = {}, {}
    for y, row in enumerate(rows):
        v, fy = y // COARSE, y % COARSE / COARSE
        above, below = field[v], field[min(ch - 1, v + 1)]
        line = [a + (b - a) * fy for a, b in zip(above, below)]
        line.append(line[-1])
        ragged, shade = edge[y], tone[y]
        for x, colour in enumerate(row):
            u = x // COARSE
            seen = line[u] + (line[u + 1] - line[u]) * (x % COARSE) / COARSE + (ragged[x] - 128) / 200
            if seen > .62:
                continue
            if seen > .5:  # the land seen through the dust
                new = thin.get(colour)
                if new is None:
                    new = thin[colour] = tuple((c * 62 + d * 38) // 100 for c, d in zip(colour, DUST[4]))
                row[x] = new
            else:
                dust = DUST
                if faint:
                    dust = shape.get(colour) or shape.setdefault(colour, _relief(colour))
                row[x] = dust[max(0, min(5, round(shade[x] / 40 + max(0., seen + .05) * 4.2)))]


def _marker(sheet, here, shown, names, w, h):
    """The points of the party's marker: at whichever side of its place it hides the least."""
    place = next((p for p in sheet["places"] if p["name"] == here), None)
    if place is None and here not in sheet["spots"]:
        return []
    down = [(u - 5, v - 10, c) for v, row in enumerate(MARKER_ROWS) for u, c in enumerate(row) if c != "."]
    if place is None:
        x, y = sheet["spots"][here]
        l, t, r, b = x, y, x, y
    else:
        x, y = place["at"]
        l, t, r, b = place["box"] or names.get(here) or (x - 3, y - 2, x + 3, y + 2)
        y = y if place["box"] else (t + b) // 2
        x = (l + r) // 2
    boxes = [(p["box"], 1) for p in sheet["places"] if p["box"] and p["name"] in shown] + [(name, 4) for name in names.values()]
    best = None
    for cost, tip_x, tip_y, turn in ((0, x, t, lambda u, v: (u, v)), (6, r, y, lambda u, v: (-v, u)), (6, l - 1, y, lambda u, v: (v, u)),
                                     (12, x, b, lambda u, v: (u, -v)), (60, x, t + 4, lambda u, v: (u, v))):
        points = [(tip_x + turn(u, v)[0], tip_y + turn(u, v)[1], c) for u, v, c in down]
        for px, py, _ in points:
            cost += 0 if 0 <= px < w and 0 <= py < h else 20
            cost += sum(weight for (bl, bt, br, bb), weight in boxes if bl <= px < br and bt <= py < bb)
        if best is None or cost < best[0]:
            best = cost, points
    return best[1]


def grips(name, wide, visited, big_type):
    """Where a click on the picture means a place: the name of each of VISITED, and its drawing's and its name's edges."""
    small = small_type()
    for place in places()[f"{name}-{'wide' if wide else 'small'}"]["places"]:
        if place["name"] in visited:
            if place["box"]:
                yield place["name"], tuple(place["box"])
            if place["text"]:
                _, w, h = name_block(place["text"], wide, big_type, small)
                x, y = place["text_at"]
                yield place["name"], (x - 2, y - 2, x + w + 1, y + h + 1)


def picture(name, wide, visited, here, big_type, chosen=None):
    """The rows of one sheet ("draj", "tablelands" or "wake"): VISITED the names of the places the party has been to,
    HERE the one it is at (or one of the sheet's spots, or None), CHOSEN one clicked. The great cities are named on the Tablelands
    before the party has seen them, on land still under the dust."""
    size = "wide" if wide else "small"
    sheet = places()[f"{name}-{size}"]
    w, h = SIZES[wide]
    seen = set(visited) if sheet["roads"] else set(visited) | set(CITIES)
    known = {i + 1 for i, p in enumerate(sheet["places"]) if p["name"] in seen}
    shown = known | {ROAD + i for i, (a, b) in enumerate(sheet["roads"]) if a in known and b in known}
    shown |= set(range(ROAD + len(sheet["roads"]), 256))  # (the trade roads between the cities, known to everyone)
    (land, colours), (marks, _), (items, _) = (_layer(f"{name}-{size}-{part}") for part in ("land", "marks", "items"))
    rows = [[colours[p] for p in row] for row in land]
    owner, edge, tone = (_layer(n)[0] for n in (f"{name}-{size}-owner", f"dust-{size}-edge", f"dust-{size}-tone"))
    field = _clear(sheet, w, h, owner, visited)
    if sheet["roads"]:
        for y, line in enumerate(items):  # the roads end where the dust begins, the places lie over it
            for x, item in enumerate(line):
                if item >= ROAD and item in shown:
                    rows[y][x] = colours[marks[y][x]]
    _storm(rows, field, edge, tone, not sheet["roads"])
    been = {i + 1 for i, p in enumerate(sheet["places"]) if p["name"] in visited}
    shown |= {n + SHADOW for n in been}  # (none on the dust)
    for y, line in enumerate(items):
        for x, item in enumerate(line):
            if item in shown and not ROAD <= item < ROAD + len(sheet["roads"]):
                rows[y][x] = colours[marks[y][x]]
    canvas, small, names = _Canvas(rows), small_type(), {}
    for word in sheet["words"]:
        points, _, _ = name_block(word["text"], word["big"], big_type, small)
        canvas.words(points, *word["text_at"], INK)
    for place in sheet["places"]:
        if place["name"] in seen and place["text"]:
            points, pw, ph = name_block(place["text"], wide, big_type, small)
            x, y = place["text_at"]
            canvas.words(points, x, y, {here: HERE, chosen: CHOSEN}.get(place["name"], INK))
            names[place["name"]] = x - 1, y - 1, x + pw + 1, y + ph + 1
    for x, y, c in _marker(sheet, here, seen, names, w, h):
        canvas.dots([(0, 0)], x, y, MARKER[c])
    return rows
