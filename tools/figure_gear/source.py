from common import *
from math import hypot
import json

first = [
    "sl-1179-long-sword-wood-shield",
    "sl-258-mace",
    "sl-980-long-sword-leather-shield",
    "sl-980-axe-wood-shield",
    "sl-630-quarterstaff",
    "sl-246-axe",
    "sl-563-dragonsbane-great-axe",
    "sl-563-long-sword-long-sword",
    "wake-2427-mace",
    "wake-2427-long-sword",
    "wake-2427-axe",
]


def spec(tag):
    g, p, k = tag.split("-", 2)
    for l in (
        "wood-shield",
        "leather-shield",
        "metal-shield",
        "great-axe",
        "short-sword",
        "long-sword",
        "axe",
        "mace",
        "dagger",
        "club",
    ):
        if k.endswith("-" + l) and k not in ("great-axe", "leather-shield"):
            return int(p), k[: -len(l) - 1], l.replace("-shield", "")
    return int(p), k, None


names = [
    "Wyvern Master",
    "Krikor",
    "Templar",
    "Templar",
    "Father Garyn",
    "Slaver Guard",
    "Kraxis",
    "Chahl",
    "Draxan",
    "Draxan",
    "Draxan",
]
weps = [
    "Long sword · wood",
    "Mace",
    "Long sword · leather",
    "Axe · wood",
    "Quarterstaff",
    "Axe",
    "Dragonsbane · axe",
    "Two long swords",
    "Mace",
    "Long sword",
    "Axe",
]

reg = json.loads(Path(__file__).with_name("registration.json").read_text())
duals = [f for f in sorted(reg) if spec(f)[2] not in (None, "metal", "wood", "leather")]


def steps(script, n, slot):
    for offset in range(72 + 8 * u(script, slot * 2), len(script), 8):
        b = script[offset : offset + 8]
        yield b[0] + (n if b[2] & 32 else 0)
        if b[2] & 2:
            break


@lru_cache(None)
def sources(tag):
    w = tag.startswith("wake")
    p = spec(tag)[0]
    gameobj = wake if w else sl
    n, count, x0, y0, x1, y1 = reg[tag]
    sheet = asset(tag + ".png").convert("RGB")
    w1 = x1 - x0
    h1 = y1 - y0
    ps = []
    for i in range(count):
        x = 18 + (i % 2) * (w1 * 6 + 34)
        y = 83 + (i // 2) * (h1 * 4 + 48) + 23
        pair = []
        for idx in range(2):
            xx = x + 2 * w1 - 2 + idx * (w1 + 4)
            tile = sheet.crop((xx, y, xx + w1, y + h1))
            mask = (
                ImageChops.difference(tile, floors[w].crop((x0, y0, x1, y1)))
                .convert("L")
                .point([0] + [255] * 255)
            )
            q = Image.new("RGBA", (80, 76))
            q.paste(tile, (x0, y0), mask)
            pair.append(q)
        ps.append(pair)
    return n, ps, gameobj.get(("SCMD", p if w else 2)), floors[w]


def roundshield(d, h, mat, side):
    x, y = h
    r = 3 if side else 5
    a, b, c, t = (
        (shade, mid, light, flash)
        if mat == "metal"
        else ((bark, wood, amber, gold) if mat == "wood" else (deep, bark, wood, amber))
    )
    for i in range(-r, r + 1):
        for j in range(-6, 7):
            q = (i / r) ** 2 + (j / 6) ** 2
            if q <= 1.06:
                ink = (
                    (deep if i + j > 0 else t)
                    if q > 0.73
                    else (
                        a
                        if i + j > 3 or (mat == "wood" and i in [-2, 1])
                        else (c if i + j < -2 else b)
                    )
                )
                if 0.52 < q < 0.72 and j % 3 == 0:
                    ink = light
                d.point((x + i, y + j), ink)
    x += int(side)
    d.ellipse((x - 2, y - 2, x + 1, y + 1), shade)
    d.rectangle((x - 1, y - 1, x, y), mid)
    d.point((x - 1, y - 1), flash)


two = {
    "great-axe",
    "great-sword",
    "quarterstaff",
    "staff",
    "double-spear",
    "trikal",
    "gythka",
    "lotulis",
    "polearm",
}


def arm(d, h, v, k, scale=1, both=False):
    x, y = h
    dx, dy = v
    r = hypot(dx, dy)
    dx /= r
    dy /= r

    def pt(t, s=0):
        return x + round(t * dx - s * dy), y + round(t * dy + s * dx)

    def line(t, u, c, s=0):
        d.line((pt(t, s), pt(u, s)), fill=c)

    def poly(c, *ps):
        d.polygon([pt(*q) for q in ps], c)

    n = round(
        scale
        * {
            "dagger": 6,
            "short-sword": 9,
            "long-sword": 12,
            "dragonsbane": 14,
            "great-sword": 16,
            "axe": 9,
            "great-axe": 11,
            "club": 9,
            "mace": 9,
            "pick": 10,
            "flail": 6,
        }.get(k, 14)
    )
    bot = (
        -9
        if both and k == "great-axe"
        else -15
        if both and k in ("lotulis", "double-spear", "gythka")
        else -13
        if both
        else -2
    )
    line(bot, n, bark, 1)
    line(bot, n, wood)
    line(2, n, amber)
    if "sword" in k or k == "dragonsbane":
        line(2, n, mid, 1)
        line(2, n, flash)
        line(3, n - 3, light, -1)
        if k == "dragonsbane":
            line(3, n - 2, mid, -1)
            line(2, n - 3, light, 1)
            line(3, n, flash)
        d.line(
            (pt(2, -2), pt(2, 2)),
            fill=gold if k in ("great-sword", "dragonsbane") else light,
        )
        d.point(pt(-2), gold)
    elif k == "dagger":
        line(2, n, flash)
        line(2, n - 1, mid, 1)
        d.line((pt(2, -1), pt(2, 1)), gold)
    elif k in ("axe", "great-axe", "pick"):
        if k == "pick":
            for j in [-1, 1]:
                d.line((pt(n - 1, 0), pt(n - 2, j * 4), pt(n - 4, 6 * j)), mid)
                d.line((pt(n, 0), pt(n - 1, j * 4)), light)
        else:
            for j in [1, -1] if k == "great-axe" else [1]:
                poly(
                    shade,
                    (n - 2, 0),
                    (n, 0),
                    (n + 1, 4 * j),
                    (n - 1, 5 * j),
                    (n - 4, 4 * j),
                )
                poly(mid, (n - 2, 0), (n, 1 * j), (n, 4 * j), (n - 3, 4 * j))
                d.line(
                    (
                        pt(n + 1, 3 * j),
                        pt(n, 4 * j),
                        pt(n - 2, 5 * j),
                        pt(n - 4, 4 * j),
                    ),
                    light,
                )
                d.point(pt(n + 1, 3 * j), flash)
                if k == "axe":
                    d.line(
                        (
                            pt(n - 4, 4 * j),
                            pt(n - 3, 5 * j),
                            pt(n, 5 * j),
                            pt(n + 1, 4 * j),
                        ),
                        flash,
                    )
                    d.line((pt(n - 1, 1), pt(n - 1, 3)), light)
            line(n - 3, n - 1, light, -1)
        d.point(pt(n), amber)
    elif k in ("club", "mace", "flail"):
        c, b, e = (wood, bark, amber) if k == "club" else (mid, shade, light)
        poly(b, (n - 4, 0), (n - 3, -2), (n, -2), (n + 1, 0), (n, 2), (n - 3, 2))
        line(n - 3, n, c)
        line(n - 3, n, e, -1)
        line(n - 3, n - 1, c, 1)
        if k == "mace":
            d.line((pt(n - 3, -2), pt(n, -2)), shade)
            d.line((pt(n - 3, 0), pt(n + 1, 0)), light)
            d.point(pt(n - 2, 3), shade)
            d.point(pt(n - 2, -3), light)
        if k != "club":
            d.point(pt(n - 2, -2), flash)
            d.point(pt(n - 2, 2), light)
            d.point(pt(n + 1), light)
            if k == "flail":
                d.line((pt(n - 2, -3), pt(n - 2, 3)), light)
    elif k == "net":
        for j in (-4, -2, 0, 2, 4):
            d.line((h, (x + j, y + 10)), amber)
        for j in range(3, 11, 2):
            d.line((x - j // 2, y + j, x + j // 2, y + j), wood)
    elif k in ("staff", "quarterstaff"):
        line(bot, bot + 2, amber)
        line(n - 2, n, light if k == "staff" else gold)
        line(-7, 0, amber)
    else:
        for j, m in [(1, n)] + (
            [(-1, bot)] if k in ("gythka", "lotulis", "double-spear") else []
        ):
            line(m - 2 * j, m, light)
            line(m, m + j * 4, flash)
            line(m, m + j * 2, mid, 1)
            if k in ("trikal", "lotulis", "gythka", "polearm"):
                for s in [-1, 1] if k != "polearm" else [1]:
                    d.line((pt(m - j), pt(m, 3 * s), pt(m + 3 * j, 3 * s)), light)
                    if k != "trikal":
                        d.line((pt(m, 2 * s), pt(m + 2 * j, 2 * s)), mid)
                    d.point(pt(m + 3 * j, 3 * s), flash)


def colors(w):
    global deep, shade, mid, light, flash, bark, wood, amber, gold, hand, glove
    deep, shade, mid, light, flash, bark, wood, amber, gold, hand, glove = map(
        lambda col: min(palettes[w], key=lambda c: math.dist(c, col)),
        [
            (38, 20, 30),
            (70, 66, 86),
            (119, 122, 150),
            (184, 189, 195),
            (248, 246, 240),
            (79, 31, 21),
            (149, 61, 26),
            (212, 104, 46),
            (235, 166, 52),
            (220, 128, 96),
            (131, 59, 46),
        ],
    )
