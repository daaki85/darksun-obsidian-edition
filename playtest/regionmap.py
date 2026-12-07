# regionmap.py [--rav] [--grid] [--walls] REGION|all OUT: a picture of a whole region straight from the
# game's files, with no game running (mapshot.py needs the party there): the ground, the walls and every
# object the region file places, one map unit a pixel (2048 x 1568, 128 x 98 squares of 16).
# REGION is the region's number in hex as its file name has it (02, 1A; Ravager 001, 03A); with "all",
# OUT is a folder and every region goes in it as RGNxx.png. The game folder is $DS_GAME, else
# $PLAYTEST_WORK/inst (--rav: $PLAYTEST_WORK/rav). --grid draws the squares every 8 with their numbers
# (column, row, as route.py and ravjump.py take them); --walls tints the squares the region's grid
# (GMAP) blocks: red walls (192 and up), yellow things (64-95), blue edges and doorways (1-31).
# Objects are drawn as the region file places them before its scripts run: what a story step adds,
# moves or removes (a fight's foes, a door the script opens) can differ in the game, and an animated
# colour shows its first look.
#
# Ported from John Glassmyer's region-tool in dsun_music (https://github.com/JohnGlassmyer/dsun_music,
# MIT licence, Copyright (c) 2018 John Glassmyer): its reading of RMAP/MAP, TILE, ETAB, OJFF, BMP, WALL
# and the PLAN/PLNR frames, which he worked out from DSUN.EXE. Its pictures, like screenshots, may go in
# this repository (playtest/maps/); the game's own files never do.
import argparse, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'obsidian-edition'))
from dsloader import gff  # noqa: E402

COLS, ROWS, SQ = 128, 98, 16
W, H = COLS * SQ, ROWS * SQ
WALL_BITS = 31


class Frame:
    """One picture frame: palette indexes and where it is drawn (mask)."""
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.pix = np.zeros((height, width), np.uint8)
        self.mask = np.zeros((height, width), bool)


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
                    f.pix[y, x], f.mask[y, x] = c, True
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
                f.pix[y, x:x + len(row)] = np.frombuffer(bytes(row), np.uint8)
                f.mask[y, x:x + len(row)] = True
            if flags & 0x80:
                break
    return f


def first_frame(chunk):
    return decode_frame(chunk, struct.unpack_from('<I', chunk, 6)[0])


class Files:
    """The region file, then the objects' and GPLDATA's files, looked up in that order (as the game)."""
    def __init__(self, paths):
        self.chunks = [gff.read_gff(open(p, 'rb').read()) for p in paths]

    def get(self, ctype, num):
        for c in self.chunks:
            if (ctype, num) in c:
                return c[(ctype, num)]
        raise KeyError(f'no {ctype.strip()} {num}')

    def region(self):
        return self.chunks[0]


def render(files, walls=False, grid=False):
    """The region's picture (an RGB PIL image)."""
    rgn = files.region()
    num = next(k[1] for k in rgn if k[0] == 'GMAP')
    gmap = rgn[('GMAP', num)]
    pal = files.get('PAL ', num)
    palette = np.array([[min(255, 4 * pal[i + j]) for j in range(3)] for i in range(0, 768, 3)], np.uint8)
    canvas = np.zeros((H, W), np.uint8)
    drawn = np.zeros((H, W), bool)

    def put(f, x, y, mirrored=False):
        pix, mask = (f.pix[:, ::-1], f.mask[:, ::-1]) if mirrored else (f.pix, f.mask)
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + f.w, W), min(y + f.h, H)
        if x0 >= x1 or y0 >= y1:
            return
        p = pix[y0 - y:y1 - y, x0 - x:x1 - x]
        m = mask[y0 - y:y1 - y, x0 - x:x1 - x]
        canvas[y0:y1, x0:x1][m] = p[m]
        drawn[y0:y1, x0:x1] |= m

    # The ground: MAP (RMAP in Ravager), a tile number a square.
    mkey = next(k for k in rgn if k[0] in ('RMAP', 'MAP '))
    ground = rgn[mkey]
    tiles = {}
    for r in range(ROWS):
        for c in range(COLS):
            t = ground[r * COLS + c]
            if t not in tiles:
                tiles[t] = first_frame(rgn[('TILE', t)]) if ('TILE', t) in rgn else None
            if tiles[t]:
                put(tiles[t], c * SQ, r * SQ)

    # The objects (ETAB, 8 bytes each: x, y, a height, bit 80h of byte 5 mirrored, the OJFF number)
    # and the walls (GMAP's low five bits, WALL region x 100 + n - 1), row by row as DSUN.EXE draws them.
    etab = files.get('ETAB', num)
    objs = [struct.unpack_from('<hhbBh', etab, o) for o in range(0, len(etab) - 7, 8)]
    ojff, wallart, i = {}, {}, 0
    for r in range(ROWS):
        while i < len(objs) and objs[i][1] // SQ <= r:
            x, y, lift, flags, n = objs[i]
            n = abs(n)
            if n not in ojff:
                o = files.get('OJFF', n)
                dx, dy = struct.unpack_from('<hh', o, 2)
                bmp, = struct.unpack_from('<H', o, 0x0C)
                try:
                    ojff[n] = (dx, dy, first_frame(files.get('BMP ', bmp)))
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

    rgb = palette[canvas]
    rgb[~drawn] = 0
    img = Image.fromarray(rgb, 'RGB')
    if walls:
        tint = Image.new('RGBA', img.size)
        d = ImageDraw.Draw(tint)
        for r in range(ROWS):
            for c in range(COLS):
                v = gmap[r * COLS + c]
                colour = (255, 0, 0, 90) if v >= 192 else (255, 220, 0, 90) if 64 <= v < 96 \
                    else (0, 120, 255, 90) if v & WALL_BITS else None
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


def region_files(game, rav):
    objects = 'OBJEX.GFF' if rav else 'SEGOBJEX.GFF'
    names = {n.upper(): n for n in os.listdir(game)}
    need = [objects, 'GPLDATA.GFF']
    missing = [n for n in need if n not in names]
    if missing:
        sys.exit(f'{game}: no {", ".join(missing)} (--rav for Wake of the Ravager?)')
    regions = sorted(n for n in names if n.startswith('RGN') and n.endswith('.GFF'))
    return names, [os.path.join(game, names[n]) for n in need], regions


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('region')
    ap.add_argument('out')
    ap.add_argument('--rav', action='store_true')
    ap.add_argument('--grid', action='store_true')
    ap.add_argument('--walls', action='store_true')
    a = ap.parse_args()
    work = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
    game = os.environ.get('DS_GAME') or os.path.join(work, 'rav' if a.rav else 'inst')
    names, others, regions = region_files(game, a.rav)
    if a.region.lower() == 'all':
        os.makedirs(a.out, exist_ok=True)
        todo = [(n, os.path.join(a.out, n[:-4] + '.png')) for n in regions]
    else:
        n = f'RGN{a.region.upper()}.GFF'
        if n not in names:
            sys.exit(f'{game}: no {n} (regions: {" ".join(r[3:-4] for r in regions)})')
        todo = [(n, a.out)]
    for n, out in todo:
        try:
            img = render(Files([os.path.join(game, names[n])] + others), a.walls, a.grid)
        except KeyError as e:
            print(f'{n}: skipped, {e.args[0]}')
            continue
        img.save(out)
        print(n, '->', out, flush=True)


if __name__ == '__main__':
    main()
