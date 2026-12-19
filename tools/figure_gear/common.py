"""Shared floor tiles, frame references and deterministic review layouts."""

import math, os, sys, subprocess, io, struct
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops

root = Path(os.environ.get("FIGURE_REPO", Path.cwd())).resolve()
sys.path.insert(0, str(root / "obsidian-edition"))
from dsloader import (
    art,
    gff,
    doccreatures,
    ravfigures,
    worldgear,
    ravdress,
    ravitems,
    sprites,
    spritegear as sg,
    game,
)

out = Path(os.environ.get("FIGURE_OUT", root / "reports/figure-gear"))
for sub in ["five", "paired/outfits", "party"]:
    (out / sub).mkdir(exist_ok=True, parents=True)
base = "f03ec8256463dd434a3b4760fc4e0b488d9161de"


def asset(name):
    return Image.open(
        io.BytesIO(
            subprocess.check_output(
                ["git", "show", base + ":reports/figure-gear/" + name], cwd=root
            )
        )
    )


def load(name, w=0):
    return gff.read_gff(
        (Path(os.environ[["DSUN_SL", "DSUN_WOTR"][w]]) / (name + ".GFF")).read_bytes()
    )


def u(b, i):
    return struct.unpack_from("<H", b, i)[0]


sl = load("SEGOBJEX")
sl.update(worldgear.data_chunks(sl, {}))
_, wake = doccreatures.rav_mod_chunks(os.environ["DSUN_WOTR"])
regions = [load("RGN03"), load("RGN032", 1)]
palettes = [
    art.palette_colours(load("GPLDATA")["PAL ", 1]),
    art.palette_colours(regions[1]["PAL ", 50]),
]


def floor(w):
    ranks = []
    for (k, i), b in regions[w].items():
        if k != "TILE" or len(b) < 300:
            continue
        try:
            rows = doccreatures.rav_frame(b, 0)
        except (IndexError, ValueError, struct.error):
            continue
        if len(rows) != 16 or len(rows[0]) != 16:
            continue
        pixels = [palettes[w][x] for r in rows for x in r if x != None]
        if len(pixels) == 256:
            ranks.append(
                (
                    sum(
                        sum(
                            (z - y) ** 2
                            for z, y in zip(
                                p, (167, 136, 104) if not w else (169, 134, 121)
                            )
                        )
                        for p in pixels
                    ),
                    i,
                    pixels,
                )
            )
    t = Image.new("RGB", (16, 16))
    t.putdata(min(ranks)[2])
    bg = Image.new("RGB", (80, 76))
    for x in range(0, 80, 16):
        for y in range(0, 76, 16):
            bg.paste(t, (x, y))
    return bg


floors = [floor(w) for w in range(2)]


@lru_cache(None)
def font(n, b=False):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if b else "") + ".ttf",
        n,
    )


bg = "#171b23"
ink = "#f2e8d8"
gold = "#f2bf79"


def label(d, x, y, t, size=14, b=False, color=ink):
    d.text((x, y), t, font=font(size, b), fill=color)


def gifsave(frames, path, ms=160, palette_file=None):
    w, h = frames[0].size
    sample = Image.new("RGB", (w // 3, h // 3 * len(frames)))
    for i, v in enumerate(frames):
        sample.paste(v.resize((w // 3, h // 3), 0), (0, i * (h // 3)))
    pal = sample.quantize(255)
    tab = pal.getpalette()[:765]
    tab += tab[:3] * (256 - len(tab) // 3)
    pal.putpalette(tab)
    if palette_file:
        tab = Image.open(palette_file).getpalette()
        pal.putpalette(tab)
    result = []
    prev = None
    for v in frames:
        q = v.quantize(palette=pal, dither=Image.Dither.NONE).point([*range(255), 0])
        q.putpalette(tab)
        r = q.copy()
        if prev:
            r.paste(
                255,
                (0, 0, w, h),
                ImageChops.difference(q, prev).point([255] + [0] * 255, "L"),
            )
        result.append(r)
        prev = q
    result[0].save(
        path,
        save_all=True,
        append_images=result[1:],
        transparency=255,
        disposal=1,
        duration=ms,
        palette=bytes(tab),
        loop=0,
        optimize=False,
    )
    assert path.stat().st_size < 2000000, path


def add(p, q):
    return p[0] + q[0], p[1] + q[1]


def at(p, x, y):
    return p[0] + round(x), p[1] + round(y)


def mix(a, b, t):
    return at(a, (b[0] - a[0]) * t, (b[1] - a[1]) * t)


def ramp(im, box):
    crop = im.crop(box)
    cols = sorted(
        {c for c in crop.get_flattened_data() if c[3]}, key=lambda c: (sum(c[:3]), c)
    )
    return [cols[round(i * (len(cols) - 1) / 4)] for i in range(5)]


def limb(pen, A, B, C, col, width=3, trim=None, sleeve=None, bug=False):
    for n, (a, b) in enumerate(((A, B), (B, C))):
        colors = sleeve if not n and sleeve else col
        r = width - n if not bug else 2
        shift = (0, 1) if abs(a[0] - b[0]) >= abs(a[1] - b[1]) else (1, 0)
        for i in range(r):
            offset = tuple(z * (i - r // 2) for z in shift)
            pen.line(
                (add(a, offset), add(b, offset)),
                colors[0 if i == r - 1 else 3 if i == 0 else 2],
            )
    if trim:
        q = mix(B, C, 0.55)
        pen.line((at(q, -shift[0], -shift[1]), q), trim[0], 1 if width < 4 else 2)
        pen.point(q, trim[1])


def fingers(d, h, col, bug=False):
    x, y = h
    d.line((x - 1, y, x + 1, y), col[1], 2 if not bug else 1)
    d.line((x - 1, y - 1, x, y - 1), col[3])
    d.point(h, col[2])
