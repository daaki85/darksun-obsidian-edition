"""Joint positions in native sprite pixels. Front right hands appear on screen left."""

from party import *
import party as en

# x,y shoulder on the extended stroke and top/bottom of the old forearm.
sidecuts = [
    (13, 9, 7, 13),
    (16, 9, 7, 13),
    (12, 7, 6, 11),
    (12, 7, 6, 11),
    (12, 9, 6, 12),
    (12, 9, 6, 12),
    (12, 9, 6, 12),
    (16, 9, 7, 13),
    (19, 14, 10, 19),
    (19, 14, 10, 19),
    (12, 7, 5, 11),
    (12, 8, 6, 12),
    (13, 9, 7, 14),
    (29, 9, 5, 14),
]
# Fingertip offsets for the resting arms on the undressed, cropped front guard.
ends = [
    (1, 14, 20, 14),
    (2, 14, 16, 13),
    (1, 10, 19, 10),
    (1, 10, 19, 10),
    (1, 14, 16, 14),
    (1, 13, 16, 13),
    (1, 14, 17, 14),
    (2, 14, 15, 13),
    (2, 22, 29, 22),
    (2, 22, 29, 22),
    (1, 10, 18, 10),
    (1, 11, 18, 11),
    (2, 15, 20, 15),
    (1, 9, 27, 11),
]


def extent(o, other):
    l, r, y, z = points[o - 300][0]
    x, h = ends[o - 300][2 * other : 2 * other + 2]
    return math.hypot(x - (r if other else l), h - y)


def scale(o):
    return 1.48 if o in (308, 309) else 0.78 if o in (302, 303, 310, 311) else 1


@lru_cache(None)
def colours(o, w, role):
    v = rgba(data(o, 0, 0, role), w)
    box = rgba(data(o, 0, 0), w).getbbox()
    v = v.crop(box)
    l, r, y, z = points[o - 300][0]
    skin = ramp(v, (0, y - 1, l + 1, z))
    trim = ramp(v, (0, y + 2, l + 1, z))
    sleeve = ramp(v, (l - 2, y - 1, l + 2, y + 3))
    return skin, (trim[0], trim[3]), sleeve


def kit(pen, H, angle, k, other, w, o, reverse=False, short=False):
    kind = "axe" if k == 16 else "dagger" if other else "sword"
    mat = 3 if k == 16 else 1 if other else 4
    pixels = stencil(
        kind, angle, {0.78: 0.70, 1: 0.8, 1.48: 1.08}[scale(o)], reverse, ""
    )
    for x, y, t, u, c in pixels:
        if short and t > 0:
            x -= round(t * 0.33 * math.cos(math.radians(angle)))
            y -= round(t * 0.33 * math.sin(math.radians(angle)))
        pen.point(add(H, (x, y)), luts[w][(newmat[mat] + newmat[0])[c]])


def lay(v, w):
    t = floors[w].crop((0, 0, 80, 70))
    t.paste(v, (0, 0), v)
    return t


def cropbody(o, c, i, role, w):
    v = rgba(data(o, c, i, role), w)
    box = rgba(data(o, c, i), w).getbbox()
    return v, box, centered(o, 0, v.crop(box)) - box[0], 54 - box[3]


def bodypose(w, o, d, j, role):
    t = Image.new("RGBA", (80, 70))
    s = scale(o)
    if d == 0:
        v, box, x, y = cropbody(o, 1, 7, role, w)
        ax, ay, lo, hi = sidecuts[o - 300]
        for Y in range(v.height):
            for X in range(v.width):
                xx, yy = X - box[0], Y - box[1]
                if xx > ax and lo <= yy <= hi:
                    continue
                if o == 313 and xx >= ax and yy < lo:
                    continue
                h = max(0, min(1, (v.height - Y - 9) * 0.1))
                px = X + x + round((0, 1, -1)[j] * s * h)
                py = Y + y - round((0, 0, 2)[j] * s * h)
                col = v.getpixel((X, Y))
                if col[3]:
                    t.putpixel((px, py), col)
                    if j == 2 and Y + 1 < v.height and v.getpixel((X, Y + 1))[3]:
                        h2 = max(0, min(1, (v.height - Y - 10) * 0.1))
                        if round(2 * s * h2) < round(2 * s * h):
                            t.putpixel((px, py + 1), col)
        a = x + box[0] + ax + round((0, 1, -1)[j] * s)
        b = y + box[1] + ay - round((0, 0, 2)[j] * s)
        return t, [(a - 2, b + 1), (a, b)]
    l, r, y, z = points[o - 300][d - 1]
    x0, y0, pix = core(o, d, role, w)
    if o == 313:
        v = rgba(data(o, 0, d - 1), w)
        box = v.getbbox()
        pix = []
        for Y in range(box[1], box[3]):
            for X in range(box[0], box[2]):
                x, h = X - box[0], Y - box[1]
                if (x < l or x > r) and 5 <= h <= (12 if d == 1 else 13):
                    continue
                if v.getpixel((X, Y))[3]:
                    pix.append((x, h, v.getpixel((X, Y))))
    lean = round(s * ([1, -1, 0] if d == 1 else [0, 1, 0])[j])

    def xy(x, h):
        f = min(1, max(0, (y + 8 * s - h) / (8 * s)))
        return x + x0 + round(f * lean), y0 + h + round(
            f * ([1, 1, 0][j] if o != 313 else 0)
        )

    for x, h, c in pix:
        t.putpixel(xy(x, h), c)
    return t, [xy(l, y), xy(r, y)] if d == 1 else [xy(r, y), xy(l, y)]


arcs = [
    [
        ((1, 4, 5, 6, 14), (4, -1, 6, -5, -68)),
        ((0, 4, 4, 6, 30), (5, 1, 9, 2, 2)),
        ((1, 4, 4, 7, 64), (4, 3, 8, 5, 19)),
    ],
    [
        ((-2, 4, -3, 7, 149), (3, 2, 4, -2, -59)),
        ((-2, 4, -2, 8, 130), (2, 4, -4, 6, 156)),
        ((-3, 4, -3, 8, 114), (2, 4, 1, 8, 96)),
    ],
    [
        ((2, 4, 2, 7, 59), (-3, 2, -4, -2, -111)),
        ((2, 4, 2, 7, 64), (-4, 0, -3, -2, -52)),
        ((3, 4, 3, 7, 73), (-3, 4, -3, 6, 121)),
    ],
]


def fresh(w, o, k, d, j, role=None, raw=False, lower=False):
    if j == 3 and d == 0:
        v, box, x, y = cropbody(o, 0, 2, role, w)
        t = Image.new("RGBA", (80, 70))
        t.paste(v, (x, y))
        ax, ay = (
            (6, 9),
            (5, 8),
            (6, 7),
            (6, 7),
            (5, 8),
            (5, 8),
            (5, 8),
            (5, 8),
            (10, 13),
            (10, 13),
            (6, 6),
            (6, 7),
            (6, 9),
            (23, 11),
        )[o - 300]
        a, b = x + box[0] + ax, y + box[1] + ay
        anchors = [(a, b), (a + 1, b - 1)]
    else:
        t, anchors = bodypose(w, o, d, min(j, 2), role)
    torso = t.copy()
    s = scale(o)
    bug = o == 313
    skin, trim, sleeve = colours(o, w, role)
    pen = ImageDraw.Draw(t)
    for other in (1, 0) if d == 0 else (0, 1):
        A = anchors[other]
        ex, ey, x, y, angle = arcs[d][min(j, 2)][other]
        if lower and not other:
            angle = 143
        if j == 3:
            ex, ey, x, y, angle = (
                ((2, 4, 5, 7, 56), (3, 2, 6, 3, -22)),
                ((-3, 4, -4, 8, 110), (3, 4, 4, 8, 73)),
                ((3, 4, 4, 8, 72), (-3, 4, -4, 8, 110)),
            )[d][other]
        if d == 0 and j == 0 and k == 16 and other:
            angle = -51
        if d == 0 and j == 2 and not other:
            angle = 66
        if bug and d == 1 and j == 1 and other:
            x = -3
            y = 4
        B = at(A, ex * s, ey * s)
        H = at(A, x * s, y * s)
        limit = 1.3 * extent(o, other)
        while math.dist(A, H) > limit:
            dx, dy = H[0] - A[0], H[1] - A[1]
            H = (
                at(H, -math.copysign(1, dx), 0)
                if abs(dx) > abs(dy)
                else at(H, 0, -math.copysign(1, dy))
            )
        assert math.dist(A, H) <= limit
        limb(pen, A, B, H, skin, 4 if s > 1 else 3, trim, sleeve, bug)
        kit(
            pen,
            H,
            angle,
            k,
            other,
            w,
            o,
            (d == 1) != bool(other),
            other and j == 1 and d > 0,
        )
        fingers(pen, H, skin, bug)
    if d == 2:
        t.alpha_composite(torso)
    if raw:
        return t
    return lay(t, w)


@lru_cache(None)
def series(w, o, k, d, role=None):
    def view(idx, study):
        c = idx != 3
        i = (6, 0, 3)[d] + idx if c else (2, 0, 1)[d]
        v, box, x, y = cropbody(o, c, i, role, w)
        en.mode = cases[k][0]
        en.rear = False
        en.variant(study)
        q = rgba(
            art.decode_frame(
                pics.build(o, c, outfit(*cases[k]), (), role=role, only=i), 0
            )[2],
            w,
        )
        en.variant(False)
        t = Image.new("RGBA", (80, 70))
        t.paste(q, (x, y))
        return lay(t, w)

    old, three = [[view(j, on) for j in range(4)] for on in (False, True)]
    three[3] = fresh(w, o, k, d, 3, role)
    if d == 1 and k == 16 and o != 313:
        three[2] = fresh(w, o, k, d, 0, role, lower=True)
    return (
        old,
        three,
        three[:2] + [fresh(w, o, k, d, j, role) for j in range(3)] + three[-1:],
    )
