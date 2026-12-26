"""The walls' shade in Wake of the Ravager's own areas: dos/wall_shade.inc, which DSCLOG2's WALL SHADOWS draws
from, read for the area editor's picture. playtest/wallshade.py makes it from the game's files.

Most of the game's areas have their walls' shade in the floor tiles. A second one on top greyed the sand, the
clouds and the walls' own tops, so those are in the table with no pieces. So are the tents: carpets cover most of
their floor, and a carpet stays lit in shade (Shattered Lands' do).
"""
from functools import lru_cache
from pathlib import Path
import re
import struct
import zlib

from .areas import COLS, ROWS, SQ

TABLE = Path(__file__).resolve().parents[1] / "dos" / "wall_shade.inc"
# Their floors have shade already, or show nothing that a wall could shade: caves, clouds, lava, the void, carpets.
OWN = (0x33, 0x34, 0x36, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x41, 0x42, 0x43, 0x44, 0x45, 0xFF)
RIGHT = 0x8000      # with a piece's x: this end moves a pixel right on every row
WALL = 0xC0         # a walk map's square with a wall, or more
HEADER, TAIL_SEG = 2146, 1834       # DSCLOG2's header: where WALL_AREAS is in its tail, and the tail's segment
ROW = 10            # a row of WALL_AREAS
GONE = 0x8000       # with a row's area: no area's number, so DSCLOG2 finds none


def marks(gmap):
    """A number for where a walk map has its walls."""
    return zlib.crc32(bytes(square >= WALL for square in gmap))


def table(shaded, walls):
    """The table's text, from {area: (pieces, tones)} for the areas that need shade and {area: its MARKS} for all."""
    def rows(values, per):
        return ["        " + line for line in (", ".join(values[i:i+per]) for i in range(0, len(values), per))]
    lines = ["; WALL SHADOWS' table (made by playtest/wallshade.py from the game's files: do not edit).",
             "; An area's number, where its pieces of shade are and how many, where its tones are and how many.",
             "; (walls: wallshade.marks of the game's own walk map)",
             "wall_areas:"]
    for number in sorted((*shaded, *OWN)):
        pieces, tones = shaded.get(number, ((), {}))
        where = f"ws_pieces_{number:02x}, {len(pieces)}, ws_tones_{number:02x}, {len(tones)}" if pieces else "0, 0, 0, 0"
        lines.append(f"        dw 0x{number:02X}, {where}    ; walls {walls[number]:08x}")
    lines.append("        dw 0")
    for number, (pieces, tones) in sorted(shaded.items()):
        lines += ["; A piece's top y, how many rows, its first and last x there (+8000h: a pixel further right on every row).",
                  f"ws_pieces_{number:02x}:"]
        lines += [f"        dw {y}, {count}, {a + RIGHT*da}, {b + RIGHT*db}" for y, count, a, b, da, db in pieces]
        lines += ["; A colour of the ground, and the two that take turns in its shade.", f"ws_tones_{number:02x}:"]
        lines += [f"        db {n}, {a}, {b}" for n, (a, b) in sorted(tones.items())]
    return "\n".join(lines) + "\n"


def own_walls(number, gmap):
    """Whether an area has a row in the table and the walls it was made for. One edited in place may not."""
    return bool(known := walls().get(number)) and known == marks(gmap)


@lru_cache(maxsize=1)
def walls():
    """{area: the MARKS of its walls as the game was sold}."""
    return {int(number, 16): int(value, 16)
            for number, value in re.findall(r"^        dw (0x\w+), .*; walls (\w+)$", TABLE.read_text(), re.M)}


@lru_cache(maxsize=1)
def areas():
    """{area: (pieces, tones)}, empty for one that needs no shade from us."""
    text = TABLE.read_text()
    blocks = {name: [[int(v, 0) for v in line.split(", ")] for line in re.findall(r"^        d[bw] (.+)$", body, re.M)]
              for name, body in re.findall(r"^(ws_\w+):\n((?:        .+\n)+)", text, re.M)}
    result = {}
    for number, pieces, tones in re.findall(r"^        dw (0x\w+), (\w+), \d+, (\w+), \d+ ", text, re.M):
        result[int(number, 16)] = (
            [(y, rows, a & ~RIGHT, b & ~RIGHT, a >> 15, b >> 15) for y, rows, a, b in blocks.get(pieces, ())],
            {n: (a, b) for n, a, b in blocks.get(tones, ())})
    return result


def draw(ground, number, dark):
    """Shade an area's picture (its colours' numbers) as DSCLOG2 does. DARK is WS_BUILD's table for the area."""
    from PIL import Image, ImageDraw
    pieces, tones = areas()[number]
    shade = Image.new("1", ground.size)
    pen = ImageDraw.Draw(shade)
    for y, rows, a, b, da, db in pieces:
        for n in range(rows):
            pen.line((a+n*da, y+n, b+n*db, y+n), fill=1)
    turn = Image.frombytes("1", (SQ, SQ), bytes((0x55, 0x55, 0xAA, 0xAA)*(SQ//2)))     # the odd pixels
    odd = Image.new("1", ground.size)
    for y in range(ROWS):
        for x in range(COLS):
            odd.paste(turn, (x*SQ, y*SQ))
    first, second = bytearray(dark), bytearray(dark)
    for n, (a, b) in tones.items():
        first[n], second[n] = a, b
    shaded = ground.point(bytes(first))
    shaded.paste(ground.point(bytes(second)), mask=odd)
    ground.paste(shaded, mask=shade)


def edited(folder, numbers):
    """Those of NUMBERS, areas made in the editor and now in FOLDER, that are the game's own with other walls."""
    from . import gff
    changed = set()
    for number in areas().keys() & set(numbers):
        copy = Path(folder) / f"RGN{number:03X}2.GFF"
        if copy.exists() and not own_walls(number, gff.read_gff(copy.read_bytes())["GMAP", number]):
            changed.add(number)
    return changed


class Table:
    """Takes the areas with other walls out of the helper's WALL_AREAS, so that their shade follows their walk maps."""
    def __init__(self):
        self._done = False

    def update(self, gd, hdr):
        changed = getattr(gd, "edited_walls", None)
        if self._done or not changed:
            return
        seg, = struct.unpack("<H", gd.guest.read(hdr + TAIL_SEG, 2))
        off, = struct.unpack("<H", gd.guest.read(hdr + HEADER, 2))
        for i, number in enumerate(sorted(areas())):
            at = seg * 16 + off + i * ROW
            if number in changed and gd.guest.read(at, 2) == struct.pack("<H", number):
                gd.guest.allow([(at, 2)])
                gd.guest.write(at, struct.pack("<H", number | GONE))
        self._done = True
