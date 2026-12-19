"""NPC studies. Each direction uses its own shoulder sockets and original costume."""

from source import *
import source as paint

# Front centre, profile shoulder, rear centre and shoulder heights relative to guard.
rig = {
    1252: (9, 6, 11, 7),
    1484: (10, 7, 11, 8),
    1669: (10, 6, 10, 7),
    1742: (10, 8, 12, 7),
    1781: (15, 8, 16, 11),
    2319: (10, 6, 10, 7),
    2329: (10, 7, 11, 7),
    384: (8, 5, 9, 7),
    559: (11, 7, 11, 9),
    563: (10, 7, 11, 8),
    2410: (6, 5, 7, 7),
    2411: (10, 7, 10, 7),
    2414: (10, 8, 11, 7),
    2420: (10, 7, 10, 7),
    2421: (11, 7, 10, 8),
    2427: (10, 9, 10, 7),
    2460: (7, 7, 7, 9),
    2474: (10, 7, 10, 7),
    3965: (10, 7, 10, 7),
    1179: (10, 7, 11, 8),
    258: (9, 7, 10, 6),
    980: (10, 9, 10, 8),
    630: (10, 9, 10, 8),
    246: (10, 7, 11, 8),
    2428: (10, 7, 10, 7),
    3964: (15, 9, 15, 11),
    2412: (10, 7, 10, 7),
    3963: (10, 7, 10, 7),
}
shields = ("leather", "wood", "metal")
staffs = ("quarterstaff", "lotulis", "trikal", "double-spear")
targets = set(
    duals
    + first
    + ["wake-2428-" + k for k in ("lotulis", "trikal", "double-spear", "great-axe")]
    + [
        "wake-2414-great-axe",
        "wake-3964-lotulis",
        "sl-980-short-sword-leather-shield",
        "sl-980-mace-wood-shield",
        "wake-2427-long-sword-leather-shield",
        "wake-2427-mace-wood-shield",
        "wake-2427-short-sword",
        "wake-2427-club",
    ]
)
# Elbow, hand and weapon bearing for each arm. Pose 6 is guard.
motion = [
    [
        ((-4, -2, -5, -6, -112), (3, 3, 4, 7, 57)),
        ((-4, 0, -6, 3, 150), (3, 4, 4, 7, 51)),
        ((-3, 4, -3, 7, 129), (4, 1, 5, -3, -52)),
        ((-2, 4, -2, 8, 108), (1, 4, -4, 6, 166)),
        ((-3, 3, -4, 6, 155), (4, 3, 3, 7, 37)),
        ((-3, 4, -4, 6, -119), (3, 4, 4, 6, -58)),
    ],
    [
        ((-4, -2, -5, -6, -121), (3, 3, 5, 6, 24)),
        ((5, 2, 10, 2, -5), (3, -2, 6, -3, -76)),
        ((2, 4, 6, 6, 20), (4, -1, 6, -5, -49)),
        ((1, 4, 4, 7, 46), (4, 1, 8, 2, 1)),
        ((1, 4, 5, 7, 55), (4, 3, 7, 5, 16)),
        ((1, 4, 6, 6, -40), (3, 1, 5, 2, -72)),
    ],
    [
        ((4, -2, 5, -6, -65), (-3, 3, -5, 6, 135)),
        ((4, 1, 5, 4, 24), (-3, 3, -4, 5, 156)),
        ((2, 4, 1, 7, 66), (-4, 1, -4, -3, -115)),
        ((2, 4, 2, 7, 65), (-4, -1, -3, -4, -82)),
        ((3, 4, 4, 7, 52), (-4, 2, -5, 4, 151)),
        ((3, 4, 4, 6, -57), (-3, 4, -4, 6, -119)),
    ],
]


def stretch(p):
    return (
        1.4 if p in (1781, 3964) else 0.84 if p in (384, 2319, 2410, 2460, 258) else 1
    )


def centre(p, d):
    return rig[p][d]


def frameids(tag, d):
    n, ps, s, _ = sources(tag)
    return list(steps(s, n, [20, 12, 4][d]))


def guard(tag, d):
    return sources(tag)[1][frameids(tag, d)[-1]][0]


@lru_cache(None)
def costume(tag):
    p = spec(tag)[0]
    v = guard(tag, 0)
    v = v.crop(v.getbbox())
    x = centre(p, 0)
    y = rig[p][3]
    s = stretch(p)
    return ramp(v, (0, y, x - round(3 * s), y + round(8 * s))), ramp(
        v, (x - round(6 * s), y - 2, x - round(3 * s), y + 2)
    )


def torso(tag, d, j, walk=None):
    p = spec(tag)[0]
    s = stretch(p)
    q = guard(tag, d) if walk is None else walk
    box = q.getbbox()
    a = q.crop(box)
    cx = centre(p, d)
    y = rig[p][3]
    if walk is not None:
        # Centre the neck independently of the feet and of the old weapon.
        head = [
            x
            for h in range(2, y)
            for x in range(a.width)
            if a.getpixel((x, h))[3]
            and abs(x - a.width / 2) < 7
            and a.getpixel((x, h))[0] + a.getpixel((x, h))[1] < 395
        ]
        if head:
            cx = round(sum(head) / len(head)) - (2 if d == 1 else 0)
        y = max(5, min(y, a.height - round(18 * s)))
    side = d == 1
    back = d == 2
    # Keep the toes fixed. Advance the striking shoulder, then ease out of the lean.
    lean = [[-1, -2, 1, -2, -1, 0], [-2, 4, 2, 5, 2, 0], [1, 2, 0, -2, -1, 0]][d][j]
    bob = [-1, 1, 0, 1, 0, 0][j] if walk is None else 0
    x0 = 40 - cx
    y0 = 59 - a.height
    result = Image.new("RGBA", (80, 76))

    def where(x, h):
        f = max(0, min(1, (y + 10 * s - h) / (10 * s)))
        return x0 + x + round(lean * s * f), y0 + h + round(bob * f)

    for h in range(a.height):
        for x in range(a.width):
            c = a.getpixel((x, h))
            if not c[3]:
                continue
            delta = x - cx
            # Remove the old arm and weapon before either replacement arm is drawn.
            if h < y + round(9 * s):
                if side:
                    if delta > round((4 if h < y else 2) * s):
                        continue
                    if (
                        delta < -round((6 if p in (2427, 980, 630) else 4) * s)
                        and h < y + 4
                    ):
                        continue
                    if p == 1179 and h >= y + 5 and delta >= 2:
                        continue
                elif abs(delta) > round((4 if h < y else 4.4) * s):
                    continue
            if (
                p in (1179, 559)
                and delta > 5
                and h >= y + 6
                and c[0] > 1.35 * c[1]
                and c[2] < 0.79 * c[1]
            ):
                continue
            if (
                p in (563, 258, 246, 980, 630, 1252, 1484)
                and delta > 5
                and (c[2] > c[0] + 12 or min(c[:3]) > 150)
                and h < y + 12
            ):
                continue
            if (
                p == 1179
                and side
                and h > y + 6
                and delta >= 1
                and c[0] > 120
                and c[0] > 1.4 * c[1]
            ):
                continue
            if abs(delta) > round(8 * s) and h >= y + round(8 * s) and p != 3964:
                continue
            X, Y = where(x, h)
            result.putpixel((X, Y), c)
            if (
                h + 1 < a.height
                and a.getpixel((x, h + 1))[3]
                and where(x, h + 1)[1] > Y + 1
            ):
                result.putpixel((X, Y + 1), c)
    pivot = where(cx, y)
    positions = [(-4, 4), (-1, 1), (4, -4)][d]
    return result, pivot, [at(pivot, x * s, 0) for x in positions]


def blade(d, h, angle, k, s, back, other):
    t = math.radians(angle)
    dx, dy = math.cos(t), math.sin(t)
    if k == "mace":
        pt = at(h, 10 * s * dx, 10 * s * dy)
        d.line((at(h, -dx, -dy), pt), paint.deep, 2)
        d.line((h, pt), paint.amber)
        for j, row in enumerate(
            [
                "...a...",
                ".aabaa.",
                ".bdcba.",
                "abcdcba",
                ".abcba.",
                ".aabaa.",
                "...a...",
            ]
        ):
            for i, ch in enumerate(row):
                if ch != ".":
                    d.point(
                        at(pt, i - 3, j - 3),
                        dict(a=paint.deep, b=paint.mid, c=paint.light, d=paint.flash)[
                            ch
                        ],
                    )
    elif k == "axe" and back and not other:

        def pos(a, b):
            return at(h, s * (dx * a + dy * b), s * (dy * a - dx * b))

        d.line((pos(-1, 0), pos(9, 0)), paint.bark, 2)
        d.line((h, pos(9, 0)), paint.amber)
        d.polygon([pos(7, 0), pos(9, 0), pos(10, 4), pos(6, 4)], paint.mid)
        d.line((pos(10, 3), pos(9, 4), pos(6, 4)), paint.flash)
    else:
        paint.arm(d, h, (dx, dy), k, s)


def staff(d, pivot, A, s, k, direction, j, skin, sleeve, back, p):
    # Polearm centre, angle. The grip span stays constant.
    tx, ty, angle = [
        [(0, -11, 5), (1, 5, 25), (1, 5, 4), (0, 6, -15), (0, 5, -18), (0, 7, -5)],
        [(1, 6, 43), (6, 4, 0), (5, 4, 9), (6, 6, 10), (5, 6, -9), (5, 7, -14)],
        [(0, -11, -6), (0, 4, 4), (-2, 4, 12), (-2, 6, 16), (0, 5, -6), (0, 7, -5)],
    ][direction][j]
    if k == "great-axe" and j == 0 and direction == 1:
        angle = -134
    if back and j == 0:
        angle = 0
    if direction == 0 and j == 0:
        angle = -2
    centre = at(pivot, tx * s, ty * s)
    a = math.radians(angle)
    v = (math.cos(a), math.sin(a))
    if direction != 1 and j == 0:
        centre = (centre[0], min(centre[1], pivot[1] - rig[p][3] - 2))
    hands = [at(centre, t * s * v[0], t * s * v[1]) for t in (-3.5, 3.5)]
    if back:
        hands.reverse()
    if j == 0 and direction != 1:
        A = [at(a, 0, -round(2 * s)) for a in A]
    for i, (a, h) in enumerate(zip(A, hands)):
        elbow = at(
            mix(a, h, 0.5),
            (-2 if i == 0 else 2) * s,
            2 * s if j or direction == 1 else 0,
        )
        limb(d, a, elbow, h, skin, 3 if s <= 1 else 4, None, sleeve)
    if k == "great-axe":
        h = at(centre, 3 * s * v[0], 3 * s * v[1])
        d.line((at(centre, -5 * s * v[0], -5 * s * v[1]), h), paint.bark, 2)
        d.line((hands[0], hands[1]), paint.amber)
        paint.arm(d, h, v, k, s)
    else:
        paint.arm(d, centre, v, k, s, True)
    for h in hands:
        fingers(d, h, skin)


def actor(tag, d, j, walk=None, three=False):
    p, k, l = spec(tag)
    s = stretch(p)
    colors(tag.startswith("wake"))
    b, pivot, anchors = torso(tag, d, j, walk)
    skin, sleeve = costume(tag)
    back = d == 2
    side = d == 1
    front = Image.new("RGBA", b.size)
    rear = Image.new("RGBA", b.size)
    near = ImageDraw.Draw(front)
    far = ImageDraw.Draw(rear)
    if k in staffs or k == "great-axe":
        staff(
            near if not back or j == 0 else far,
            pivot,
            anchors,
            s,
            k,
            d,
            j,
            skin,
            sleeve,
            back,
            p,
        )
        if side and j == 0:
            # The far end passes behind the hood while the near end stays visible.
            x, y = pivot
            for X in range(x - round(8 * s), x + round(5 * s)):
                for Y in range(max(0, y - round(12 * s)), y + round(2 * s)):
                    if b.getpixel((X, Y))[3]:
                        front.putpixel((X, Y), (0, 0, 0, 0))
    else:
        for other, kind in ((1, l), (0, k)):
            A = anchors[other]
            ex, ey, hx, hy, angle = motion[d][j][other]
            if d == 0 and k == "dragonsbane" and j == 1:
                ex, ey, hx, hy, angle = (
                    (-4, 0, -5, -3, -131) if not other else (3, 4, 4, 7, 48)
                )
            if side and j == 5 and other and kind and not kind in shields:
                ex, ey, hx, hy, angle = 3, 0, 6, -4, -77
            if side and j == 5 and k == "mace" and not other:
                angle = -12
                hy = 7
            if side and j == 1 and not other:
                hx = 8
            if d == 0 and other and j == 3 and not three:
                ex, ey, hx, hy, angle = 1, 4, -3, 5, 126
            if d == 0 and not other and j == 3:
                ex, ey, hx, hy, angle = -3, 3, -3, 7, 153
            if back and j == 1 and other:
                ex, ey, hx, hy, angle = -3, 3, -4, 6, 122
            if back and j == 1 and not other:
                ex, ey, hx, hy, angle = 3, 1, 3, 4, 49
            if back and j == 3 and other:
                ex, ey, hx, hy, angle = -4, 1, -3, -1, -39
            if back and j == 1 and k == "mace" and not other:
                hx, hy, angle = 1, 3, 64
            if back and three and j == 3 and other:
                ex, ey, hx, hy, angle = -4, 1, -5, 4, 139
            if back and kind == "axe" and j == 0 and not other:
                ex, ey, hx, hy, angle = 4, -2, 5, -6, -70
            shield = kind in shields
            if shield:
                ex, ey, hx, hy = [(2, 4, 1, 4), (3, 4, 5, 4), (-3, 3, -4, 4)][d]
                if j == 1:
                    hx += 1
            if not l and not other and j == 3:
                ex, ey, hx, hy, angle = [
                    (-2, 4, 3, 6, 49),
                    (2, 4, 6, 5, -17),
                    (3, 4, 5, 2, -41),
                ][d]
            if not kind:
                if back:
                    continue
                ex, ey, hx, hy = (2, 4, 3, 7) if not side else (2, 4, 3, 6)
            B = at(A, ex * s, ey * s)
            H = at(A, hx * s, hy * s)
            if kind and not shield:
                limit = 1.30 * round(7 * s)
                while math.dist(A, H) > limit:
                    H = mix(A, H, 0.89)
            layer = (
                far if (back and (shield or j in (1, 3))) or (side and other) else near
            )
            if kind and side and j in (0, 1, 2) and other:
                layer = far
            limb(layer, A, B, H, skin, 4 if s > 1 else 3, None, sleeve)
            if shield:
                roundshield(layer, H, kind, side)
            else:
                if kind:
                    blade(layer, H, angle, kind, s, back, other)
                fingers(layer, H, skin)
    rear.alpha_composite(b)
    rear.alpha_composite(front)
    # Discard isolated old weapon flecks only.
    left, top, right, bottom = rear.getbbox()
    for x in range(left, right):
        for y in range(top, bottom):
            if rear.getpixel((x, y))[3] and not any(
                rear.getpixel((x + i, y + k))[3]
                for i in (-1, 0, 1)
                for k in (-1, 0, 1)
                if i or k
            ):
                rear.putpixel((x, y), (0, 0, 0, 0))
    return rear


@lru_cache(None)
def read(tag):
    n, src, s, t = sources(tag)
    ps = [list(pair) for pair in src]
    if tag in targets:
        for d, sl in enumerate([16, 8, 0]):
            frames = frameids(tag, d)
            for i in steps(s, n, sl + 1):
                if i not in frames:
                    ps[i][1] = actor(tag, d, 5, src[i][0])
            for i, j in zip(frames, [0, 1, 3, 5]):
                # Untouched one-handed attack keys stay on the original drawing.
                p, k, l = spec(tag)
                if j < 2 and tag not in duals:
                    if p == 246 and d != 2:
                        continue
                    if (
                        p == 2427
                        and k in ("long-sword", "axe", "short-sword", "club")
                        and d != 2
                        and j == 0
                    ):
                        continue
                    if p == 630 and j == 1:
                        continue
                ps[i][1] = actor(tag, d, j, three=True)
    return n, ps, None, s, t


def tile(tag, v):
    t = floors[tag.startswith("wake")].copy()
    t.paste(v, (0, 0), v)
    return t.crop((0, 0, 80, 70))


def attack(tag, d):
    n, ps, _, s, t = read(tag)
    indices = frameids(tag, d)
    old, three = [[tile(tag, ps[i][side]) for i in indices] for side in (0, 1)]
    five = three[:2] + [tile(tag, actor(tag, d, j)) for j in (2, 3, 4)] + three[3:]
    return old, three, five
