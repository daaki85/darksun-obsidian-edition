# Ported from John Glassmyer's region-tool in dsun_music (https://github.com/JohnGlassmyer/dsun_music,
# MIT licence, Copyright (c) 2018 John Glassmyer): its reading of RMAP/MAP, TILE, ETAB, OJFF, BMP, WALL
# and the PLAN/PLNR frames, which he worked out from DSUN.EXE. Its pictures, like screenshots, may go in
# this repository (playtest/maps/); the game's own files never do.
import struct
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw

from . import gff
from .areas import COLS, ROWS, SQ
W, H = COLS * SQ, ROWS * SQ
WALL_BITS = 31


class Frame:
    """One picture frame: palette indexes and where it is drawn (mask)."""
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.pix = Image.new("L", (width, height))
        self.mask = Image.new("L", (width, height))


def _bits(data, pos, nbits):
    """A reader of NBITS-bit codes from DATA at POS, most significant bit first."""
    bit = pos * 8
    def read():
        nonlocal bit
        v = 0
        for _ in range(nbits):
            v = v << 1 | (data[bit >> 3] >> (7 - (bit & 7)) & 1)
            bit += 1
        return v
    return read


def _plnr(read):
    """PLNR's run coding over READ: a code, or 0 0 for a clear pixel, or 0 N to repeat the last N+2 times."""
    last, left = 0, 0
    def nxt():
        nonlocal last, left
        if left == 0:
            first = read()
            if first:
                last, left = first, 1
            else:
                second = read()
                last, left = (0, 1) if second == 0 else (last, second + 2)
        left -= 1
        return last
    return nxt


def decode_frame(chunk, at):
    """The frame at offset AT of a BMP/TILE/WALL chunk: rows of runs (Shattered Lands), or Ravager's
    planar PLAN and PLNR forms (a code size, a dictionary of colours, 0 clear)."""
    width, height = struct.unpack_from('<HH', chunk, at)
    f = Frame(width, height)
    tag = chunk[at + 5:at + 9]
    if chunk[at + 4] == 0xFF and tag in (b'PLAN', b'PLNR'):
        nbits = chunk[at + 9]
        if nbits == 0:
            return f
        size = 1 << nbits
        colours = chunk[at + 10:at + 10 + size]
        read = _bits(chunk, at + 10 + size, nbits)
        if tag == b'PLNR':
            read = _plnr(read)
        for y in range(height):
            for x in range(width):
                c = colours[read()]
                if c:
                    f.pix.putpixel((x, y), c)
                    f.mask.putpixel((x, y), 255)
        return f
    pos = at + 4
    while pos < len(chunk):
        y = chunk[pos]
        pos += 1
        if y == 0xFF:
            break
        while True:
            x, flags, length, packed = struct.unpack_from('<BBBB', chunk, pos)
            pos += 4
            if flags & 1:
                x += 256
            end, row = pos + packed, bytearray()
            while pos < end:
                c = chunk[pos]
                n = (c >> 1) + 1
                if c & 1:
                    row += bytes((chunk[pos + 1],)) * n
                    pos += 2
                else:
                    row += chunk[pos + 1:pos + 1 + n]
                    pos += 1 + n
            row = row[:length][:max(0, width - x)]
            if y < height and row:
                f.pix.paste(Image.frombytes("L", (len(row), 1), bytes(row)), (x, y))
                f.mask.paste(255, (x, y, x + len(row), y + 1))
            if flags & 0x80:
                break
    return f


@lru_cache(maxsize=2048)
def first_frame(chunk):
    return decode_frame(chunk, struct.unpack_from('<I', chunk, 6)[0])


class Files:
    """The region file, then the objects' and GPLDATA's files, looked up in that order (as the game)."""
    def __init__(self, paths=(), chunks=()):
        self.chunks = list(chunks) + [gff.read_gff(Path(p).read_bytes()) for p in paths]

    def get(self, ctype, num):
        for c in self.chunks:
            if (ctype, num) in c:
                return c[(ctype, num)]
        raise KeyError(f'no {ctype.strip()} {num}')

    def region(self):
        return self.chunks[0]


def colours(pal):
    return bytes(min(255, 4 * v) for v in pal[:768])


def picture(frame, pal):
    image = frame.pix.copy()
    image.putpalette(colours(pal))
    image = image.convert("RGBA")
    image.putalpha(frame.mask)
    return image


def object_frame(files, n):
    o = files.get("OJFF", abs(n))
    dx, dy = struct.unpack_from("<hh", o, 2)
    bmp, = struct.unpack_from("<H", o, 0x0C)
    return dx, dy, first_frame(files.get("BMP ", bmp))


def render(files, walls=False, grid=False, tint_alpha=90, *, wake_shadows=False):
    """The region's picture (an RGB PIL image)."""
    rgn = files.region()
    num = next(k[1] for k in rgn if k[0] == 'GMAP')
    gmap = rgn[('GMAP', num)]
    pal = files.get('PAL ', num)
    canvas = Image.new("L", (W, H))
    drawn = Image.new("L", (W, H))

    def put(f, x, y, mirrored=False):
        pix, mask = f.pix, f.mask
        if mirrored:
            pix = pix.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            mask = mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        canvas.paste(pix, (x, y), mask)
        drawn.paste(mask, (x, y), mask)

    # One tile number per square, RMAP in SL and MAP in Ravager.
    mkey = next(k for k in rgn if k[0] in ('RMAP', 'MAP '))
    ground = rgn[mkey]
    tiles = {}
    for r in range(ROWS):
        for c in range(COLS):
            t = ground[r * COLS + c]
            if t == 0:
                continue
            if t not in tiles:
                tiles[t] = first_frame(rgn[('TILE', t)]) if ('TILE', t) in rgn else None
            if tiles[t]:
                put(tiles[t], c * SQ, r * SQ)

    if wake_shadows and mkey[0] == "MAP ":
        # Match DSCLOG2's floor pass before objects cover it. The game's own areas have a table. A map
        # made in the editor, or with its walls changed there, gets a square of shade beside each blocked square.
        from . import areashadows, wallshade
        dark = areashadows.darker("wotr", bytes(pal))
        if wallshade.own_walls(num, gmap):
            wallshade.draw(canvas, num, dark)
        else:
            shade = Image.new("1", (W, H))
            stamps = {}
            for i, mask in areashadows.walls(gmap, wake=True).items():
                if mask not in stamps:
                    stamps[mask] = Image.frombytes("1", (SQ, SQ), mask.to_bytes(32, "little"), "raw", "1;R")
                shade.paste(stamps[mask], (i % COLS * SQ, i // COLS * SQ))
            canvas.paste(canvas.point(dark), mask=shade)

    # The objects (ETAB, 8 bytes each: x, y, a height, bit 80h of byte 5 mirrored, the OJFF number)
    # and the walls (GMAP's low five bits, WALL region x 100 + n - 1), row by row as DSUN.EXE draws them.
    etab = files.get('ETAB', num)
    objs = sorted(struct.iter_unpack("<hhbBh", etab), key=lambda obj: obj[1])
    ojff, wallart, i = {}, {}, 0
    for r in range(ROWS):
        while i < len(objs) and objs[i][1] // SQ <= r:
            x, y, lift, flags, n = objs[i]
            n = abs(n)
            if n not in ojff:
                try:
                    ojff[n] = object_frame(files, n)
                except KeyError:
                    ojff[n] = None
            if ojff[n]:
                dx, dy, f = ojff[n]
                put(f, x - dx, y - dy - lift, bool(flags & 0x80))
            i += 1
        for c in range(COLS):
            w = gmap[r * COLS + c] & WALL_BITS
            if w:
                wn = num * 100 + w - 1
                if wn not in wallart:
                    try:
                        wallart[wn] = first_frame(files.get('WALL', wn))
                    except KeyError:
                        wallart[wn] = None
                f = wallart[wn]
                if f:
                    put(f, c * SQ + 8 - f.w // 2, r * SQ + 16 - f.h)

    canvas.putpalette(colours(pal))
    img = Image.new("RGB", (W, H))
    img.paste(canvas.convert("RGB"), (0, 0), drawn)
    if walls:
        tint = Image.new('RGBA', img.size)
        d = ImageDraw.Draw(tint)
        for r in range(ROWS):
            for c in range(COLS):
                v = gmap[r * COLS + c]
                colour = (255, 0, 0, tint_alpha) if v >= 192 else (255, 220, 0, tint_alpha) if 64 <= v < 96 \
                    else (0, 120, 255, tint_alpha) if v & WALL_BITS else None
                if colour:
                    d.rectangle([c * SQ, r * SQ, c * SQ + SQ - 1, r * SQ + SQ - 1], fill=colour)
        img = Image.alpha_composite(img.convert('RGBA'), tint).convert('RGB')
    if grid:
        d = ImageDraw.Draw(img)
        for c in range(0, COLS, 8):
            d.line([(c * SQ, 0), (c * SQ, H)], fill=(255, 255, 255), width=1)
            d.text((c * SQ + 2, 2), str(c), fill=(255, 255, 0))
        for r in range(0, ROWS, 8):
            d.line([(0, r * SQ), (W, r * SQ)], fill=(255, 255, 255), width=1)
            d.text((2, r * SQ + 2), str(r), fill=(255, 255, 0))
    return img
