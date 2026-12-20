"""Party equipment pixels. The outfit renderer supplies hands, depth and angles.

The footprints use the game's indexed palette. Keep the original blade and
shield painters for controls, spells, scabbards and the exact glint budget.
"""

import math
from math import cos, sin
from . import game, spritegear as sg, classoutfits

# Fitted layer -> release fist in front, back and profile, before padding.
GRIPS = {
    2095: [(12, 14), (11, 2), (21, 9)],
    2099: [(11, 13), (8, 2), (18, 9)],
    2055: [(11, 12), (7, 2), (19, 8)],
    2053: [(11, 12), (7, 2), (19, 8)],
    2061: [(11, 13), (8, 2), (19, 9)],
    2059: [(11, 13), (8, 2), (19, 9)],
    306: [(11, 13), (8, 2), (20, 9)],
    307: [(11, 13), (8, 2), (18, 9)],
    2072: [(18, 20), (13, 3), (32, 14)],
    2074: [(18, 20), (13, 3), (32, 14)],
    2068: [(11, 12), (7, 2), (19, 8)],
    2070: [(14, 12), (9, 2), (20, 8)],
    2093: [(11, 12), (8, 2), (19, 8)],
}


def spear(x, y, a, reach, tail, width, height, paint):
    dx, dy = math.cos(a), math.sin(a)

    def loc(t, h):
        return round(x + dx * t - dy * h), round(y + dy * t + dx * h)

    def fits(t):
        u, v = loc(t, 0)
        return 1 <= u < width - 1 and 1 <= v < height - 1

    while reach > 5 and not fits(reach):
        reach -= 1
    while tail > 2 and not fits(-tail):
        tail -= 1
    for shadow in [1, 0]:
        for j in range(-tail * 3, (reach - 3) * 3 + 1):
            t = j / 3
            col = (
                207
                if shadow
                else (
                    185
                    if round(t) == reach - 5
                    else (
                        179
                        if round(t) == reach - 4
                        else 215 if round(t) == -tail else 182 if round(t) % 5 else 181
                    )
                )
            )
            paint(*loc(t, shadow), col, t)
    for u in range(-5, 6):
        for v in range(-5, 6):
            X, Y = loc(reach - 2, 0)
            p = u * dx + v * dy
            h = v * dx - u * dy
            if -2.35 <= p <= 2.2 and abs(h) < (1.9 - 0.55 * abs(p + 0.75)):
                paint(X + u, Y + v, 18 if h > 0.48 or h < -1.18 else 215 if h < -0.04 else 26, reach - 2 + p)
    for j in range(4):
        paint(*loc(reach - j, 0), [31, 217, 215, 29][j], reach - j)


def release(rows, layer, frame, item, costume, pad):
    """Replace only the painted bow in the three native shooting cels."""
    typ = item[0]
    if typ in (game.JAVELIN_TYPE, game.METAL_JAVELIN_TYPE):
        kind = "javelin"
    elif typ == game.STAFF_SLING_TYPE:
        kind = "staff sling"
    elif typ == game.DARTS_TYPE:
        kind = "dart"
    elif sg.WEAPON_SHAPES.get(typ) == sg.SLING:
        kind = "sling"
    elif sg.WEAPON_SHAPES.get(typ) == sg.CHATKCHA:
        kind = "chatkcha"
    else:
        return
    d = frame - 9
    big = layer in (2072, 2074)
    small = layer in (2068, 2070)
    mask = costume.regions[classoutfits.BOW]
    z = rows
    if not big:
        for x, y in mask:
            z[y + pad][x + pad] = None
    else:
        # Giant strings extend outside the costume's bow mask. The forearm
        # crosses the profile bow in rows 12..15 and must stay in front.
        for y, row in enumerate(z):
            for x, h in enumerate(row):
                u = x - pad
                r = y - pad
                if d == 0 and (
                    (u >= 20 and r <= 22)
                    or (0 <= u <= 19 and 22 <= r <= 26 and (u, r) in mask)
                    or (17 <= u <= 19 and r in [23, 24])
                ):
                    row[x] = None
                if d == 1 and (
                    (u >= 15 and r <= 3) or ((u, r) in mask and u < 10 and h in (179, 180, 181, 182, 183, 207))
                ):
                    row[x] = None
                if d == 2 and ((r <= 11 and u >= 23) or (16 <= r <= 25 and u >= 26)):
                    row[x] = None
    px, py = GRIPS[layer][d]
    px += pad
    py += pad
    a = [0.64, -0.52, -0.48][d]

    def paint(x, y, col, t):
        if (
            0 < x < len(z[0]) - 1
            and 0 < y < len(z) - 1
            and (z[y][x] is None or abs(t) > 2 and d != 1 or d == 1 and t > 2)
        ):
            z[y][x] = col

    if kind == "javelin":
        spear(
            px,
            py,
            a,
            [14, 16, 13][d] + (2 if big else -2 if small else 0),
            13 if big else 9 if small else 11,
            len(z[0]),
            len(z),
            paint,
        )
        return
    x, y, width = px, py, len(z[0])

    def point(u, v, c):
        paint(x + u, y + v, c, math.hypot(u, v))

    def line(u, v, U, V, colour):
        count = max(abs(u - U), abs(v - V), 1)
        for j in range(count + 1):
            point(round(u + (U - u) * j / count), round(v + (V - v) * j / count), colour)

    if kind == "chatkcha":
        for b, row in enumerate(["...4...", "..32...", "..21...", "4320124", "..12...", "..23...", "...4..."]):
            for h, c in enumerate(row):
                if c != ".":
                    point(h - 2, b - 4, [17, 18, 24, 28, 215][int(c)])
    elif kind == "dart":
        D, E = cos(a), sin(a)
        for j in range(-4, 7):
            for h in (1, 0):
                point(
                    round(j * D - h * E),
                    round(j * E + h * D),
                    207 if h else 215 if j >= 5 else 184 if j == 4 else 181,
                )
        for s in [-1, 1]:
            point(round(-4 * D - s * E), round(-4 * E + s * D), 206)
    else:
        u, v = 0, 0
        if kind == "staff sling":
            u, v = [(5, -9), (6, -6), (4, -9)][d]
            for h, c in [(1, 207), (0, 182)]:
                line(-round(u * 0.55) + h, -round(v * 0.55), u + h, v, c)
            point(u, v, 184)
        U, V = min(u + 5, width - x - 4), v + (5 if kind == "staff sling" or d == 1 else -6)
        for h, c in [(0, 207), (2, 205)]:
            line(u, v, u + 3 + h, (v + V) // 2, c)
            line(u + 3 + h, (v + V) // 2, U, V, c)
        for j, row in enumerate([".00.", "0120", ".00."]):
            for h, c in enumerate(row):
                if c != ".":
                    point(U + h - 1, V + j - 1, [207, 205, 213][int(c)])
