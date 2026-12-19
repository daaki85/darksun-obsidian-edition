from common import *
from functools import lru_cache
from collections import Counter
from pathlib import Path
from time import time
from multiprocessing import Pool

part = out / "party"
part.mkdir(exist_ok=True)
people = [
    "Human man",
    "Human woman",
    "Dwarf man",
    "Dwarf woman",
    "Elf man",
    "Elf woman",
    "Half-elf man",
    "Half-elf woman",
    "Half-giant man",
    "Half-giant woman",
    "Halfling man",
    "Halfling woman",
    "Mul",
    "Thri-kreen",
]
cases = [
    ("Long sword", 63, 4),
    ("Short sword", game.SHORT_SWORD_TYPE, 1),
    ("Dagger", 17, 3),
    ("Axe", 22, 4),
    ("Great axe", 2, 4),
    ("Mace", 20, 4),
    ("Club", 18, 0),
    ("Pick", 112, 2),
    ("Polearm", 19, 4),
    ("Staff", 3, 0),
    ("Gythka", 44, 4),
    ("Cahulaks", 21, 1),
    ("Sword + wood shield", 63, 4, (16, 0)),
    ("Axe + leather shield", 22, 1, (4, 5)),
    ("Mace + metal shield", 20, 2, (game.METAL_SHIELD_TYPE, 4)),
    ("Sword + dagger", 63, 4, (17, 1)),
    ("Twin axes", 22, 3, (22, 3)),
    ("Bone sword", 63, 1),
    ("Obsidian sword", 63, 3),
    ("Stone axe", 22, 2),
    ("Magic sword", 63, 4, None, sg.MAGIC),
    ("Flame blade", 29, 4),
    ("Kreenfang", 63, 4, None, "Kreenfang"),
    ("Shadowseeker", 63, 4, None, "Shadowseeker"),
    ("Bow + quiver", 1, 0),
    ("Sling", 0, 5),
    ("Chatkcha", 48, 3),
    ("Staff sling", game.STAFF_SLING_TYPE, 0),
    ("Great sword", game.TWOHAND_SWORD_TYPE, 4),
    ("Lotulis", game.LOTULIS_TYPE, 4),
    ("Double spear", game.DOUBLE_SPEAR_TYPE, 4),
    ("Trikal", game.TRIKAL_TYPE, 4),
    ("Javelin", game.JAVELIN_TYPE, 1),
    ("Darts", game.DARTS_TYPE, 4),
]


def outfit(name, typ, mat, other=None, magic=None):
    g = {"right": (typ, mat) + ((magic,) if magic else ())}
    if other:
        g["left"] = other
    if name in ("Bow + quiver", "Sling", "Chatkcha", "Staff sling", "Javelin", "Darts"):
        g = {"missile": (typ, mat)}
        if name == "Bow + quiver":
            g["ammo"] = (62, 0)
    return g


original = sg._weapon_pixels
origcarry = sg._draw_carried
origmat = sg.MATERIAL_COLOURS
newmat = {
    0: (207, 180, 194),
    1: (205, 62, 63),
    2: (208, 212, 215),
    3: (208, 18, 28),
    4: (20, 26, 217),
    5: (207, 205, 194),
}


def carried(pose, *args):
    global rear
    rear = pose.combat and pose.frame in (3, 4, 5)
    return origcarry(pose, *args)


@lru_cache(None)
def stencil(shape, angle, scale, reverse, mode):
    if shape in sg.HIP_WEAPONS and scale < 0.8:
        return original(shape, angle, scale)
    rad = math.radians(angle)
    c = math.cos(rad)
    s = math.sin(rad)
    data = {}

    def pt(t, u=0):
        if reverse and shape == "axe":
            u = -u
        return round(c * t - s * u), round(s * t + c * u)

    def ink(t, u, col):
        x, y = pt(t, u)
        data[x, y] = (x, y, t, u, col)

    def bar(t, h, u, col):
        for j in range(t, h + 1):
            ink(j, u, col)

    def stroke(t, u, t2, u2, col):
        x, y = pt(t, u)
        X, Y = pt(t2, u2)
        n = max(abs(X - x), abs(Y - y), 1)
        for j in range(n + 1):
            i = round(x + (X - x) * j / n)
            k = round(y + (Y - y) * j / n)
            data[i, k] = (i, k, round(t + (t2 - t) * j / n), u, col)

    big = shape in ("staff", "gythka", "great axe", "polearm") or mode == "Great sword"
    n = round(
        {
            "dagger": 5,
            "short sword": 8,
            "sword": 12 if mode == "Great sword" else 10,
            "club": 8,
            "pick": 7,
            "mace": 8,
            "axe": 8,
            "great axe": 9,
            "staff": 10,
            "gythka": 9,
            "polearm": 12,
            "cahulaks": 7,
        }[shape]
        * scale
    )
    lo = -round((7 if shape in ("staff", "gythka") else 5 if big else 1) * scale)

    def haft(end):
        stroke(lo, 1, end, 1, 3)
        stroke(lo, 0, end, 0, 4)
        ink(lo, 0, 5)
        ink(end - 1, 0, 5)

    if shape in ("sword", "short sword", "dagger"):
        haft(1)
        stroke(1, 1, n - 1, 1, 0)
        stroke(1, 0, n, 0, 2)
        if shape != "dagger":
            stroke(2, -1, n - 3, -1, 1)
        r = 1 if shape == "dagger" else 2
        stroke(1, -r, 1, r, 0)
        stroke(1, 1 - r, 1, r, 1)
        ink(1, -r, 2)
        ink(lo, 0, 2)
    elif shape in ("great axe", "axe"):
        haft(n)
        for sign in [1, -1] if shape == "great axe" else [1]:
            # Sample each destination pixel, so a diagonal cheek has no holes.
            for x in range(-n - 4, n + 5):
                for y in range(-n - 4, n + 5):
                    t = x * c + y * s - n
                    u = (
                        (y * c - x * s)
                        * sign
                        * (-1 if reverse and shape == "axe" else 1)
                    )
                    if 0.45 <= u <= 4.5 and -2.0 - 0.58 * u <= t <= 0.37 + 0.32 * u:
                        col = (
                            2
                            if u >= 3.46 or (u > 2.7 and t > 0.55)
                            else 0
                            if t < -2.67 or u < 0.92
                            else 1
                        )
                        data[x, y] = (x, y, round(t + n), round(u) * sign, col)
        ink(n, 0, 5)
        ink(n - 1, 0, 0)
    elif shape == "pick":
        haft(n)
        stroke(n, -2, n, 2, 1)
        for d in (-1, 1):
            stroke(n, 2 * d, n - 2, 5 * d, 0)
            stroke(n + 1, 0, n, 3 * d, 2)
    elif shape in ("club", "mace", "cahulaks"):
        haft(n - 2)
        for off in (-1, 0, 1):
            stroke(n - 4, off, n, off, 1 - off)
        ink(n, 0, 2)
        ink(n + 1, 0, 0)
        if shape == "club":
            stroke(n - 3, -2, n - 1, -2, 1)
            ink(n - 2, 1, 1)
        else:
            for d in [-1, 1]:
                stroke(n - 3, 2 * d, n - 1, 2 * d, 0)
                if shape == "mace":
                    ink(n - 2, 2 * d, 2)
                    ink(n - 2, 3 * d, 0)
                else:
                    stroke(n - 2, 3 * d, n, 3 * d, 2)
                    ink(n, 2 * d, 1)
            stroke(n - 3, 0, n, 0, 2)
    else:
        haft(n - 2)
        for m, d in [(n, 1)] + ([(lo - 2, -1)] if shape in ("gythka", "staff") else []):
            stroke(m - 3 * d, 0, m, 0, 1)
            stroke(m - 2 * d, 1, m - d, 1, 0)
            if shape == "staff" and mode != "Double spear":
                stroke(m - 3 * d, 0, m, 0, 4)
                ink(m - d, 0, 5)
                ink(m, 0, 3)
            else:
                stroke(m - 3 * d, 0, m, 0, 2)
                if mode == "Trikal" or shape == "gythka":
                    for h in (-1, 1):
                        stroke(m - 4 * d, 0, m - 3 * d, 2 * h, 1)
                        stroke(m - 3 * d, 2 * h, m - d, 2 * h, 2)
                        if mode == "Lotulis":
                            ink(m - d, 3 * h, 1)
                elif shape == "polearm":
                    stroke(m - 4, 0, m - 2, 2, 1)
                    stroke(m - 2, 2, m, 0, 2)
    return tuple(data.values())


def pixels(shape, angle, scale):
    return stencil(shape, angle, scale, rear, mode)


import inspect

oldback = sg.draw_back_gear
scope = vars(sg).copy()
exec(
    inspect.getsource(oldback).replace(
        "            for dx,dy,c in hip:",
        """            if mode=='Javelin':
                for t,(x1,y1) in enumerate(_line(start,end)):
                    mark(x1,y1,180 if t%3 else 207)
                    if t<4:mark(x1,y1,63 if t<3 else 205)
                    if t==2:mark(x1-1,y1,62);mark(x1+1,y1,205)
                hip=()
            elif mode=='Darts':
                hip=tuple((i,j,2 if j==3 else 1 if j==1 else 0) for i in (-1,1) for j in range(4))+((0,1,0),(0,0,1))
            elif missile_shape==CHATKCHA:
                hip=((0,0,2),(0,1,1),(-1,2,2),(0,2,1),(1,2,0),(-2,3,0),(2,3,2),(1,3,1),(-1,3,0))
            else:
                hip=((0,0,2),(-1,1,1),(1,1,1),(-1,2,0),(1,2,0),(0,3,2),(1,3,1),(0,4,0))
            for dx,dy,c in hip:""",
    ),
    scope,
)


def variant(on):
    scope.update(
        mode=mode,
        STAVE=(207, 180),
        STRING=215,
        QUIVER=(207, 180, 194),
        FLETCHING=(217, 196),
    )
    sg.draw_back_gear = scope["draw_back_gear"] if on else oldback
    sg._weapon_pixels = pixels if on else original
    sg.MATERIAL_COLOURS = newmat if on else origmat
    sg._draw_carried = carried if on else origcarry
    sg.STAVE, sg.STRING, sg.QUIVER, sg.FLETCHING = (
        ((207, 180), 215, (207, 180, 194), (217, 196))
        if on
        else ((207, 205), 213, (207, 205, 194), (215, 196))
    )


slpal = palettes[0]
sg.set_palette(slpal)
script = sl["SCMD", 174]
stable = ravitems.stable_colours(
    load("RESOURCE", 1), ravitems.region_palettes(os.environ["DSUN_WOTR"])
)
match = ravdress.Colours(slpal, stable)
luts = [
    {**{i: (*tuple(c), 255) for i, c in enumerate(pal)}, None: (0, 0, 0, 0)}
    for pal in (slpal, [palettes[1][match(i)] for i in range(256)])
]
floor0, floor1 = floors
keys = ["sl", "wake"]
names5 = ["Shattered Lands", "Wake of the Ravager"]
pics = sprites.Pictures(sl)


@lru_cache(None)
def get(obj):
    global mode, rear
    saved = []
    rear = False
    for case in cases:
        mode = case[0]
        g = outfit(*case)
        result = []
        for on in [False, True]:
            variant(on)
            result.append([pics.build(obj, combat, g, ()) for combat in (False, True)])
        saved.append(result)
    variant(False)
    return saved


def tile5(w, obj, k, side, c, i, b=None):
    if side and k in (15, 16) and ((c and i < 9) or (not c and i < 3)):
        from hands import series

        facing = (1, 2, 0)[i // 3] if c else (1, 2, 0)[i]
        t = series(w, obj, k, facing)[1][i % 3 if c else 3]
        return t if b else t.crop((8, 2, 72, 66))
    blob = get(obj)[k][side][c]
    assert struct.unpack_from("<H", blob, 4)[0] == (14 if c else 15)
    rows = art.decode_frame(blob, i)[2]
    lut = luts[w]
    v = Image.new("RGBA", (len(rows[0]), len(rows)))
    v.putdata([lut[q] for line in rows for q in line])
    if side and obj == 313 and k == 10 and c and i in (3, 4, 5):
        # Pass the near antennae and neck in front of the lower fork.
        insect = rgba(data(obj, True, i), w)
        x, y, _, _ = insect.getbbox()
        left, right = [(0, 13), (0, 15), (10, 24)][i - 3]
        mask = insect.crop((x + left, y, x + right, y + 15))
        v.paste(mask, (x + left, y), mask)
    tile = [floor0, floor1][w].copy()
    if b:
        px, py = sprites.room(c)
        x, y = 27 - b[5] - px, 35 - b[6] - py
        u, t, U, T = v.getbbox()
        y = 54 - T
        assert min(x + u, y + t, 80 - x - U, 70 - y - T) >= 0, (
            obj,
            i,
            x + u,
            y + t,
            x + U,
            y + T,
        )
        tile.paste(v, (x, y), v)
        return tile.crop((0, 0, 80, 70))
    assert v.width <= 64 and v.height <= 64
    tile.paste(v, (40 - v.width // 2, 67 - v.height), v)
    return tile.crop((8, 3, 72, 67))


def sheet(j):
    w, obj = j
    count = 34
    im = Image.new("RGB", (2056, 85 + 134 * count), bg)
    d = ImageDraw.Draw(im)
    label(
        d,
        12,
        8,
        names5[w] + "   /   " + str(obj) + "   " + people[obj - 300] + "    •    1×",
        20,
        True,
        gold,
    )
    for i in range(29):
        if i in (0, 15, 18, 21, 24, 27, 28):
            label(
                d,
                184 + i * 64,
                40,
                {
                    0: "Walk",
                    15: "Front",
                    18: "Rear",
                    21: "Side",
                    24: "Missile",
                    27: "Hit",
                    28: "Down",
                }[i],
                13,
                True,
            )
        label(d, 184 + i * 64, 60, str(i if i < 15 else i - 15), 12)
    for k in range(count):
        y = 81 + 134 * k
        label(d, 10, y + 10, cases[k][0], 13, True, gold)
        for side in (0, 1):
            label(d, 10, y + 33 + 64 * side, ["Current", "Study"][side], 13)
            for i in range(29):
                im.paste(
                    tile5(w, obj, k, side, int(i >= 15), i % 15),
                    (184 + 64 * i, y + 64 * side),
                )
    im.save(part / (keys[w] + "-" + str(obj) + ".png"))
    print(j, flush=True)


def gallery(w):
    n = 34
    im = Image.new("RGB", (1260, 52 + 224 * ((n + 2) // 3)), bg)
    d = ImageDraw.Draw(im)
    label(d, 15, 12, names5[w] + "   /   Current and study   •   3×", 20, True, gold)
    for k in range(n):
        obj = 300 + k % 14
        x, y = 14 + 420 * (k % 3), 52 + 224 * (k // 3)
        label(d, x, y, cases[k][0], 15, True, gold)
        label(d, x + 198, y, people[obj - 300], 14)
        c, i = (0, 1) if k in (24, 25, 26, 27, 32, 33) else (1, 7)
        for side in (0, 1):
            im.paste(
                tile5(w, obj, k, side, c, i).resize((192, 192), 0),
                (x + side * 198, y + 24),
            )
    im.save(part / (keys[w] + "-detail.png"))


def film(w):
    group = [
        [(300, 3), (312, 12), (303, 5), (313, 10)],
        [(305, 31), (308, 4), (307, 29), (310, 15)],
    ][w]
    frames = []
    for slot in [8, 9, 12, 12, 16, 17, 20, 20, 0, 1, 4, 4, 8]:
        for off in range(72 + 8 * u(script, 2 * slot), len(script), 8):
            b = script[off : off + 8]
            c = int(bool(b[2] & 32))
            idx = b[0]
            im = Image.new("RGB", (670, 50 + 219 * 4), bg)
            d = ImageDraw.Draw(im)
            label(
                d,
                12,
                14,
                ("Side", "Front", "Rear")[[1, 2, 0].index(slot // 8)],
                16,
                True,
                gold,
            )
            for side in (0, 1):
                label(d, 245 + side * 246, 13, ["Current", "Study"][side], 18, True)
            for h, (obj, k) in enumerate(group):
                y = 46 + 219 * h
                label(d, 9, y + 19, people[obj - 300], 15, True)
                label(d, 9, y + 46, cases[k][0], 13, True, gold)
                for side in (0, 1):
                    t = tile5(w, obj, k, side, c, idx, b)
                    im.paste(t, (5 + 81 * side, y + 98))
                    im.paste(t.resize((240, 210), 0), (173 + 246 * side, y))
            frames.append(im)
            if b[2] & 2:
                break
    gifsave(frames, part / (keys[w] + ".gif"))


from dsloader import classoutfits as co


def roles(o):
    if o == 313:
        return []
    if o < 302:
        return co.CLASSES[1:]
    return sorted(
        set(
            (
                {
                    302: co.DWARF_ROLES,
                    303: co.DWARF_ROLES,
                    304: co.ELF_ROLES,
                    305: co.ELF_WOMAN_ROLES,
                    306: co.HALF_ELF_ROLES,
                    307: co.HALF_ELF_ROLES,
                    308: co.HALF_GIANT_ROLES,
                    309: co.HALF_GIANT_ROLES,
                    310: co.HALFLING_ROLES,
                    311: co.HALFLING_ROLES,
                    312: co.MUL_ROLES,
                }[o]
            ).values()
        )
    )


@lru_cache(None)
def data(o, c, i, role=None):
    blob = pics.build(o, c, {}, (), only=i, role=role)
    return art.decode_frame(blob, 0)[2]


def rgba(rows, w):
    v = Image.new("RGBA", (len(rows[0]), len(rows)))
    v.putdata([luts[w][q] for line in rows for q in line])
    return v


def centered(o, d, v):
    bottom = v.crop(
        (0, v.height - (8 if o in [308, 309] else 5), v.width, v.height)
    ).getbbox()
    return 36 - round((bottom[0] + bottom[2]) / 2)


points = [
    ((5, 15, 6, 16), (7, 15, 7, 14)),
    ((4, 12, 7, 15), (5, 13, 7, 13)),
    ((5, 15, 5, 13), (6, 14, 6, 12)),
    ((5, 15, 5, 13), (6, 14, 6, 12)),
    ((4, 12, 6, 16), (5, 13, 7, 13)),
    ((4, 12, 6, 16), (5, 13, 7, 13)),
    ((4, 13, 6, 16), (5, 13, 7, 13)),
    ((4, 12, 7, 15), (5, 13, 7, 13)),
    ((8, 23, 10, 25), (9, 21, 11, 21)),
    ((8, 22, 10, 25), (9, 21, 11, 21)),
    ((5, 15, 5, 13), (6, 14, 6, 12)),
    ((5, 15, 6, 14), (6, 14, 6, 13)),
    ((6, 16, 7, 17), (7, 15, 7, 14)),
    ((9, 19, 10, 14), (6, 14, 12, 14)),
]


@lru_cache(None)
def core(o, d, role, w):
    i = d - 1
    b = rgba(data(o, 0, i), w)
    box = b.getbbox()
    u = rgba(data(o, 0, i, role), w)
    l, r, y, z = points[o - 300][i]
    x0 = centered(o, d, b.crop(box))
    y0 = 54 - (box[3] - box[1])
    keep = set()
    arm = set()
    if role:
        m = o if o in [306, 307] else pics.model(o)
        f = co.frames(role, False, m)[i]
        keep.update((x + 6 - box[0], y + 2 - box[1]) for x, y, *_ in f.cloak)
        for key in [co.ARMS, co.FOREARM]:
            arm.update((x + 6 - box[0], y + 2 - box[1]) for x, y in f.regions[key])
    pixels = []
    for yy in range(u.height):
        for xx in range(u.width):
            c = u.getpixel((xx, yy))
            if not c[3]:
                continue
            x = xx - box[0]
            h = yy - box[1]
            outer = x < l or x > r
            clear = outer and y - 1 <= h < z
            if o == 313:
                if d == 1 and h <= 13 and (x < 9 or x > 19):
                    clear = True
                if d == 2 and ((x >= 16 and 11 <= h <= 17) or (x < 6 and 7 <= h <= 13)):
                    clear = True
            if d == 1 and o in [302, 303, 310, 311, 312] and outer and h == z:
                clear = True
            if o in [301, 307] and x < l and d == 1 and x >= 2:
                clear = False
            if (
                d == 2
                and o in [301, 305, 307, 309, 311]
                and x > r
                and x <= r + 2
                and h > y + 1
            ):
                clear = False
            if role and outer:
                if (x, h) in keep and (x, h) not in arm:
                    clear = False
                if (x, h) in arm and y <= h < z + 1:
                    clear = True
            if not clear:
                pixels.append((x, h, c))
    return x0, y0, pixels


def pilot(w):
    im = Image.new("RGB", (1184, 88 + 3 * 241), bg)
    d = ImageDraw.Draw(im)
    label(d, 15, 14, "Party  /  " + names5[w], 19, True, gold)
    for j, txt in enumerate(("Rear", "Side", "Front")):
        label(d, 135 + j * 350, 43, txt, 14, True)
        label(d, 135 + j * 350, 64, "Current", 13)
        label(d, 307 + j * 350, 64, "Study", 13, True, gold)
    for r, (obj, k) in enumerate([(300, 3), (312, 0), (300, 5)]):
        top = 87 + 241 * r
        label(d, 12, top + 38, cases[k][0], 16, True, gold)
        label(d, 12, top + 64, people[obj - 300], 14)
        label(d, 12, top + 105, "3×", 14)
        label(d, 12, top + 195, "1×", 14)
        for col, i in enumerate([5, 7, 2]):
            for side in range(2):
                v = tile5(w, obj, k, side, 1, i).crop((4, 4, 60, 60))
                x = 129 + 350 * col + side * 172
                im.paste(v.resize((168, 168), 0), (x, top + 2))
                im.paste(v, (x + 56, top + 177))
    im.save(out / (keys[w] + "-party-study.png"))


def render():
    for obj in range(300, 314):
        for w in range(2):
            sheet((w, obj))
    for w in range(2):
        gallery(w)
        film(w)
        pilot(w)
