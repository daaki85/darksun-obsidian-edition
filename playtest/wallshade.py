#!/usr/bin/env python3
"""Work out the walls' shade for the Wake of the Ravager areas that have none, and write it where DSCLOG2's
WALL SHADOWS and the area editor read it (obsidian-edition/dos/wall_shade.inc).

    python3 wallshade.py FOLDER          write the table from the game in FOLDER, as it was sold
    python3 wallshade.py FOLDER --check  only say whether the table is what the files give

The rules come from the study of Shattered Lands' own shadows (DEVELOPMENT-AREAS.md, Shadows). A wall shades
from the ground it stands on, not from its picture. That foot slides 45 degrees down and to the right, a pixel
at a time, and all it passes over is shade. How far it slides follows the wall's height: 32 pixels for these
walls, three squares tall, and less where one is broken down. Shade has about three quarters of the ground's
lightness and never turns greener. Where the palette has no such colour, two near ones take turns, pixel by
pixel, as the sequel's own artists did.
"""
import argparse
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "obsidian-edition"))
from dsloader import regionmap, wallshade  # noqa: E402

W, H = regionmap.W, regionmap.H
REACH = 32      # how far the shade of a whole wall goes
THICK = 12      # a wall seen from above
DOOR = 48       # a doorway is narrower than this
SLIT = 4        # gaps this narrow in the shade are closed ...
SLIVER = 3      # ... and strips this thin left out
SPECK = 12      # a piece has at least this many pixels
LEVEL = np.array((.77, .75, .72))   # a colour's shade, a channel: Shattered Lands' brown earth gives it


def span(*parts):
    return {n for part in parts for n in (range(part[0], part[1]+1) if isinstance(part, tuple) else (part,))}


class Area:
    """The pictures an area's walls are made of. A face is a wall seen from the front, solid from its top to the
    ground whatever window or door is in it. A side runs up the screen and shows only its top."""
    def __init__(self, height, faces, sides, own=(), empty=(), tones=None, slack=1, open_=False):
        self.height = height        # a face, in pixels, without its top
        self.faces, self.sides = faces, sides
        self.own = own              # squares (x, y, x, y) these walls don't shade: a floor with shade of its own, or
                                    # the desert beside the rooms in the tents
        self.empty = empty          # colours of the void round the rooms
        self.tones = tones or {}    # pairs chosen by eye over the nearest
        self.slack = slack          # how many pixels a piece may lie off a ragged edge
        self.open = open_           # doorways are bare from the lintel to the ground, not drawn in a wall's picture


AREAS = {
    0x01: Area(52, faces=span((9161, 9164), 9189, (9194, 9197), 9199, (9202, 9207)),
               sides=span(9153, 9155, 9158, 9167, 9179, 9187, 9193, 9201),
               tones={58: (59, 60), 59: (60, 219), 78: (79, 79), 79: (79, 72)}),
    0x32: Area(52, faces=span(1088, 1908, (2485, 2486), 2951, 2954, 2973, (9223, 9230), (9232, 9236), 9256,
                              (9283, 9285), 9290, (9300, 9302), (9312, 9315), (9325, 9329), (9334, 9335),
                              (9338, 9339), (9343, 9344), 9346, 9364, 9377, 9401, (9413, 9414), (9418, 9419),
                              (9430, 9431), 9443, (9448, 9449)),
               sides=span((9220, 9222), 9231, (9237, 9241), 9248, 9249, 9257, 9258, 9261, 9262, 9264, 9265, 9267,
                          9269, 9275, 9277, 9278, 9294, 9298, 9303, 9304, 9311, 9317, 9318, 9322, 9330, 9337, 9355,
                          9359, 9361, (9365, 9368), 9374, 9383, 9392, 9405, 9408, (9415, 9417), 9420, 9423, 9425,
                          (9427, 9429), 9432, 9434, 9436, 9438, 9439, (9445, 9447)),
               own=((2, 72, 20, 92),), tones={42: (43, 43), 230: (53, 252), 251: (252, 252), 252: (252, 252)}),
    0x37: Area(52, faces=span((9891, 9896), (9906, 9908), 9917, 9919, (9926, 9929), (9932, 9935), (9937, 9938)),
               sides=span(9890, 9897, 9905, 9909, 9910, 9915, 9916, 9930, 9939, 9940),
               tones={58: (59, 37), 59: (60, 200), 78: (79, 79), 79: (79, 72), 230: (42, 42)}),
    0x3B: Area(64, faces=span(10410, 10414, 10454, 10457, (10497, 10499), 10505, 10506, 10510, 10513, 10514, 10517,
                              10539, 10541),
               sides=span((10411, 10413), (10416, 10418), 10420, 10421, 10423, 10425, 10426, 10435, 10436, 10439,
                          10440, 10441, 10447, 10451, 10452, 10453, 10455, 10456, 10462, 10480, 10500, 10501, 10502,
                          10507, 10508, 10509, 10511, 10512, 10515, 10516, 10540, 10542, 10543),
               own=((41, 0, 128, 98),), empty=range(88, 96), slack=2, open_=True),
}


def files(folder, number):
    folder = Path(folder)
    return regionmap.Files([folder/f"RGN{number:03X}.GFF", folder/"OBJEX.GFF", folder/"GPLDATA.GFF"])


def walls(game, number):
    """Which pixels a wall's picture takes, first as if it had no openings, then as it is drawn."""
    area, solid, drawn = AREAS[number], np.zeros((H, W), bool), np.zeros((H, W), bool)
    kept = {}
    for x, y, lift, flags, obj in struct.iter_unpack("<hhbBh", game.get("ETAB", number)):
        obj = abs(obj)
        if obj not in area.faces and obj not in area.sides:
            continue
        if obj not in kept:
            left, top, frame = regionmap.object_frame(game, obj)
            mask = np.asarray(frame.mask) > 0
            kept[obj] = left, top, mask, np.maximum.accumulate(mask, 0) if obj in area.faces else mask
        left, top, mask, whole = kept[obj]
        if flags & 0x80:
            mask, whole = mask[:, ::-1], whole[:, ::-1]
        x, y = x-left, y-top-lift
        a, b = max(x, 0), max(y, 0)
        c, d = min(x+mask.shape[1], W), min(y+mask.shape[0], H)
        if a < c and b < d:
            part = slice(b-y, d-y), slice(a-x, c-x)
            solid[b:d, a:c] |= whole[part]
            drawn[b:d, a:c] |= mask[part]
    return solid, drawn


def feet(solid, height):
    """How far each pixel of ground under a wall slides, 0 where none stands.

    A wall's picture is its foot drawn again and again, up to its height. So ground is a wall's foot when
    the picture reaches unbroken from there up to the height, and at its lower edge a lower piece counts
    for the height it has left.
    """
    run, column = np.zeros(solid.shape, np.int32), np.zeros(W, np.int32)
    for y in range(H):
        run[y] = column = np.where(solid[y], column+1, 0)
    edge = solid.copy()
    edge[:-THICK] &= ~solid[THICK:]
    left = np.clip((run-THICK)*REACH//height, 0, REACH)
    return np.maximum(np.where(run > height, REACH, 0), np.where(edge, left, 0))


def doorways(drawn):
    """The openings no wider than a door, with wall on both sides."""
    beside = np.zeros((2, *drawn.shape), bool)
    for n in range(1, DOOR):
        beside[0, :, n:] |= drawn[:, :-n]
        beside[1, :, :-n] |= drawn[:, n:]
    return beside[0] & beside[1] & ~drawn


def slide(foot):
    shade, before = np.zeros(foot.shape, bool), np.zeros(W, np.int64)
    for y in range(H):
        now = np.zeros_like(before)
        now[1:] = np.maximum(before[:-1]-1, 0)
        shade[y] = now > 0
        before = np.maximum(now, foot[y])
    return shade


def close(mask, gap):
    """Fill the gaps up to GAP pixels across, then those as high."""
    for turn in range(2):
        mask = mask.copy()
        for wide in range(1, gap+1):
            both = mask[:, :-wide-1] & mask[:, wide+1:]
            for n in range(1, wide+1):
                mask[:, n:W-(wide+1-n) if not turn else H-(wide+1-n)] |= both
        mask = mask.T
    return mask


def ends(row):
    edge = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(np.int8), [0]])))
    return [(int(a), int(b)-1) for a, b in zip(edge[::2], edge[1::2])]


def runs(shade, drawn, slack):
    """A row's stretches of shade, each as how far left and right its first and its last pixel may lie.
    A wall's picture hides what is under it, and SLACK pixels off the edge don't show."""
    seen = ends(shade & ~drawn)
    joined = []
    for a, b in seen:
        if joined and (shade | drawn)[joined[-1][1]:a].all():
            joined[-1] = joined[-1][0], b
        else:
            joined.append((a, b))
    result = []
    for n, (a, b) in enumerate(joined):
        low = (joined[n-1][1]+a)//2+1 if n else 0
        high = (joined[n+1][0]+b)//2 if n+1 < len(joined) else W-1
        left, right = a, b
        while left > low and drawn[left-1]:
            left -= 1
        while right < high and drawn[right+1]:
            right += 1
        within = min(slack, (b-a)//2)
        result.append(((max(low, left-slack), a+within), (b-within, min(high, right+slack))))
    return result


def pieces(shade, drawn, slack):
    """The shade as pieces that never overlap: (y, rows, first x, last x, and whether each end moves a pixel
    right with every row). Rows of which nothing shows are left out."""
    done, live = [], []
    for y in range(H):
        left, still = runs(shade[y], drawn[y], slack) if shade[y].any() else [], []
        for top, rows, fits in live:
            for run in left:
                # What still fits every row, by which of the ends move.
                now = {}
                for step, (first, last) in fits.items():
                    both = [(max(lo, new[0]-rows*move), min(hi, new[1]-rows*move))
                            for (lo, hi), new, move in zip((first, last), run, step)]
                    if all(lo <= hi for lo, hi in both):
                        now[step] = both
                if now:
                    still.append((top, rows+1, now))
                    left.remove(run)
                    break
            else:
                done.append((top, rows, fits))
        live = still + [(y, 1, {step: run for step in ((0, 0), (0, 1), (1, 0), (1, 1))}) for run in left]
    result = []
    for top, rows, fits in done+live:
        step, (first, last) = next(iter(fits.items()))
        a, b = max(first[0], first[1]-slack), min(last[1], last[0]+slack)
        if rows*(b-a+1) >= SPECK:
            result.append((top, rows, a, b, *step))
    return sorted(result)


def lab(colours):
    c = np.asarray(colours, float)/63
    linear = np.where(c > .04045, ((c+.055)/1.055)**2.4, c/12.92)
    xyz = linear @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / (.9505, 1, 1.089)
    f = np.where(xyz > .008856, np.cbrt(xyz), 7.787*xyz+16/116)
    return np.stack([116*f[..., 1]-16, 500*(f[..., 0]-f[..., 1]), 200*(f[..., 1]-f[..., 2])], -1)


def tones(palette, used, chosen):
    """{a colour of the ground: the two its shade is made of}, one colour twice where it fits."""
    colours = np.frombuffer(bytes(palette[:768]), np.uint8).reshape(256, 3).astype(float)
    seen = {}
    for n in range(32, 256):    # (1 to 31 move by themselves)
        seen.setdefault(tuple(colours[n]), n)
    a, b = np.meshgrid(list(seen.values()), list(seen.values()), indexing="ij")
    a, b = a[a <= b], b[a <= b]
    look = lab(colours)
    middle, apart = lab((colours[a]+colours[b])/2), np.linalg.norm(look[a]-look[b], axis=1)
    result = {}
    for n in used:
        light = look[n][0]
        if n in chosen:
            result[n] = chosen[n]
        elif light < 5:
            result[n] = n, n    # as good as black already
        else:
            off = np.linalg.norm(middle-lab(colours[n]*LEVEL), axis=1) + .35*apart
            if light >= 9:
                off = np.where(np.maximum(look[a][:, 0], look[b][:, 0]) > light*.97, np.inf, off)
            k = int(np.argmin(off))
            result[n] = tuple(sorted((int(a[k]), int(b[k])), key=lambda c: -look[c][0]))
    return result


def area(game, number):
    """The pieces and the tones of one of AREAS."""
    ground = np.zeros((H, W), np.uint8)
    stock = game.region()
    for i, tile in enumerate(game.get("MAP ", number)[:128*98]):
        if tile and ("TILE", tile) in stock:
            y, x = divmod(i, 128)
            ground[y*16:y*16+16, x*16:x*16+16] = np.asarray(regionmap.first_frame(stock["TILE", tile]).pix)
    this = AREAS[number]
    solid, drawn = walls(game, number)
    foot = feet(solid, this.height)
    shade = slide(foot) & ~(doorways(drawn) & ((foot > 0) | this.open))     # (a threshold is under the wall)
    for x0, y0, x1, y1 in this.own:
        shade[y0*16:y1*16, x0*16:x1*16] = False
    shade &= ~np.isin(ground, list(this.empty))
    shade = ~close(~close(shade, SLIT), SLIVER)
    seen = shade & ~drawn
    count = np.bincount(ground[seen], minlength=256)
    used = [n for n in range(32, 256) if count[n] > seen.sum()/5000]
    return pieces(shade, drawn, this.slack), tones(game.get("PAL ", number), used, this.tones)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = wallshade.table({n: area(files(args.folder, n), n) for n in AREAS})
    if args.check:
        same = wallshade.TABLE.read_text() == text
        print("the table is what the files give" if same else "the table DIFFERS from what the files give")
        return not same
    wallshade.TABLE.write_text(text)
    print(wallshade.TABLE)


if __name__ == "__main__":
    sys.exit(main())
