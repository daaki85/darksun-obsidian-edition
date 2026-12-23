"""What the party throws or slings, in the hand as it leaves: drawn over the game's three shooting frames, whose
bow is painted out. A javelin has the wood and the head of the one held in a fight (partyweapons)."""

import math
from math import cos, sin
from . import classoutfits, game, partyweapons, spritegear as sg, spritemissiles, spriteparts as sp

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
    sp.KREEN: [(5, 20), (13, 4), (31, 12)],
}
# Which way a javelin points in each: down to the right, then up; the thri-kreen facing the viewer throws to the left.
AIM = (0.64, -0.52, -0.48)
KREEN_AIM = (math.pi - 0.64, -0.52, -0.48)


def bow(rows, model, frame, costume, own):
    """The pixels of the bow painted in a shooting FRAME, None for a figure whose bow can't be told."""
    if costume:
        return costume.regions[classoutfits.BOW]
    if model != sp.KREEN:
        return None
    found = spritemissiles.native_bow(rows, model, frame, own)
    if frame == 11:  # (its arms are the bow's colours: only the limbs above and below its claw)
        found = {(x, y) for x, y in found if x >= 25 and not 9 < y < 15}
    return found


def _closed(rows, holes):
    """HOLES, the bow's pixels painted out, given the figure's own colours where the bow crossed the figure: those
    with some of it close by on both sides."""
    def near(x, y, dx, dy):
        for step in (1, 2):
            X, Y = x + dx * step, y + dy * step
            if 0 <= Y < len(rows) and 0 <= X < len(rows[Y]) and rows[Y][X] is not None:
                return step, rows[Y][X]
        return None

    filled = {}
    for x, y in holes:
        for ways in (((-1, 0), (1, 0)), ((0, -1), (0, 1))):
            sides = [near(x, y, *way) for way in ways]
            if all(sides):
                filled[x, y] = min(sides)[1]
                break
    for (x, y), colour in filled.items():
        rows[y][x] = colour


def spear(x, y, a, reach, tail, width, height, colours, paint):
    head, wood, shine = colours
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
                wood[0]
                if shadow
                else wood[1] if round(t) in (reach - 5, reach - 4) else wood[3] if round(t) % 5 else wood[2]
            )
            paint(*loc(t, shadow), col, t)
    for u in range(-5, 6):
        for v in range(-5, 6):
            X, Y = loc(reach - 2, 0)
            p = u * dx + v * dy
            h = v * dx - u * dy
            if -2.35 <= p <= 2.2 and abs(h) < (1.9 - 0.55 * abs(p + 0.75)):
                shade = 1 if h > 0.48 or h < -1.18 else 3 if h < -0.04 else 2
                glint = shine and shade == 3
                paint(X + u, Y + v, shine[(u + 2 * v) % len(shine)] if glint else head[shade], reach - 2 + p)
    for j in range(4):
        paint(*loc(reach - j, 0), head[(4, 4, 3, 4)[j]], reach - j)


def release(rows, layer, frame, item, mask, pad):
    """ITEM thrown or slung on ROWS, a shooting FRAME of LAYER's padded by PAD, in place of its bow (MASK: bow)."""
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
    z = rows
    whole = [list(row) for row in rows]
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
    _closed(z, [(x, y) for y, row in enumerate(z) for x, c in enumerate(row) if c is None and whole[y][x] is not None])
    px, py = GRIPS[layer][d]
    px += pad
    py += pad
    a = (KREEN_AIM if layer == sp.KREEN else AIM)[d]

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
            partyweapons.paint_of(item),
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
