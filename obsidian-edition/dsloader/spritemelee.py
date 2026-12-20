"""Party melee equipment. Rasterise in the local frame of the original grip.

A dot in a head stencil is transparent. Digits run from shadow to highlight.
All offsets are measured along and across the shaft before rotation.
"""

from math import cos, sin, radians
import math
from . import spritegear as sg, spriteparts as sp, game
from .spriterelease import spear


def push(rows, x, y, c, behind, body, covered=()):
    x, y = round(x), round(y)
    if not (0 <= y < len(rows) and 0 <= x < len(rows[0])):
        return
    sg._put(rows, x, y, c, behind, body, covered)


def _head(rows, body, hand, angle, kind, behind, scale, covered, sheath, combat, frame):
    x, y = hand
    theta = math.radians(angle)
    dx, dy = math.cos(theta), math.sin(theta)

    def put(t, s, c):
        a, b = round(dx * t - dy * s), round(dy * t + dx * s)
        if combat and a * a + b * b <= 1 and body[y + b][x + a] is not None:
            return
        push(rows, x + a, y + b, c, behind, body, covered)

    if kind == 0:
        L = round(9 * scale) - int((scale < 0.9 and frame == 8) or (scale > 1.2 and frame == 0))
        for t in range(1, L):
            put(t, 0.82, 20)
            put(t, 0, 28 if t % 4 else 26)
        for t in range(2, L):
            put(t, -0.43, 217 if t % 5 else 215)
        put(L, 0, 217)
        for s in (-2, -1, 1, 2):
            put(1, s, 181 if abs(s) == 1 else 207)
        put(1, 0, 184)
        # The dwarf woman's raised hand ends flush with the grip.
        if not (combat and frame == 0 and scale == 0.9 and x + round(-2 * dx) == 10):
            put(-2, 0, 181)
        return
    L = round([0, 5, 6, 5][kind] * scale)
    small = scale < 0.9
    if small and combat and frame == 8:
        L -= 1
    if kind == 2 and scale > 1.2 and combat and frame < 2:
        L -= 1
    for t in range(-3 if small and kind == 2 else -4 if kind == 2 else 1 if sheath else -1, L + 2):
        put(t, 0.85, 207)
    for t in range(-3 if small and kind == 2 else -4 if kind == 2 else 1 if sheath else -1, L + 2):
        put(t, 0, 181 if t in (L - 2, -4) else 180)
    put(L - 1, 0, 184)
    if kind == 3:
        cx = x + round((L + 1) * dx)
        cy = y + round((L + 1) * dy)
        for j, row in enumerate(
            [".aaa.", "acbca", "aceba", "abcba", ".aaa."]
            if small
            else ["..aa..", ".acda.", "adbeca", "acbdba", ".abba.", "..aa.."]
        ):
            for i, h in enumerate(row):
                if h != ".":
                    push(
                        rows,
                        cx + i - 2,
                        cy + j - 2,
                        dict(a=18, b=24, c=28, d=215, e=217)[h],
                        behind,
                        body,
                        covered,
                    )
        return
    sign = -1 if combat and frame < 3 else 1
    # The socket and the outer bevels are separate. Rasterise into the rotated local frame.
    pat = (
        ["..aaa..", "..bca..", ".abbba.", ".acbba.", "abcccba", "dcccccd", ".deeed."]
        if kind == 1
        else [".deeed.", "ecbbbbe", "abcccba", ".ababa.", "..bcb..", ".ababa.", "abcccba", "ecbbbbe", ".deeed."]
    )
    table = dict(a=18, b=26, c=29, d=31, e=217)
    if small:
        pat = (
            [".aaa.", ".acb.", ".abb.", "dcccd", ".ded."]
            if kind == 1
            else [".ded.", "dcbcd", ".aba.", ".aca.", "dcbcd", ".ded."]
        )
    for j in range(-7, 8):
        for i in range(-7, 8):
            t = i * dx + j * dy
            s = (-i * dy + j * dx) * sign
            col = round(t + len(pat[0]) // 2)
            row = (
                math.floor(s + 3.00001) if small and kind == 2 else round(s + (1 if kind == 1 else len(pat) // 2))
            )
            if 0 <= row < len(pat) and 0 <= col < len(pat[0]) and pat[row][col] != ".":
                push(
                    rows, x + round(L * dx) + i, y + round(L * dy) + j, table[pat[row][col]], behind, body, covered
                )


def _rim(rows, body, hand, facing, colours, behind, scale=1, glint=False, shine=sg.GLINT):
    before = [a[:] for a in rows]
    sg.draw_shield(rows, body, hand, facing, colours, behind, scale, glint, shine)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == before[y][x]:
                continue
            u = (x - hand[0]) / scale
            v = (y - hand[1]) / scale + 2
            d = (u / 3.4) ** 2 + (v / 4.4) ** 2
            if facing == sp.SIDE:
                col = 18 if c == 22 else 215 if v < 0 else 26
            elif facing == sp.BACK:
                col = 207 if c == 22 and d < 0.6 else 18 if c == 22 else 25
            elif d > 0.63:
                col = 215 if u + v < -2 else 18
            elif u * u + v * v < 2.1:
                col = 217 if u + v < 0 else 181 if u == v == 0 else 20
            else:
                col = 28 if u + v < -1 else 26 if u + v < 1 else 24
            row[x] = col


RAMPS = {
    0: [207, 205, 181, 182, 184],
    1: [207, 206, 62, 63, 217],
    2: [18, 210, 212, 213, 215],
    3: [17, 18, 20, 24, 28],
    4: [18, 24, 28, 31, 217],
    5: [204, 207, 205, 194, 206],
}


def weapon(
    typ,
    mat,
    combat,
    frame,
    offhand,
    pad,
    source_height,
    rows,
    body,
    hand,
    angle,
    shape,
    colours,
    behind,
    scale=1,
    blade=None,
    glint=False,
    shine=sg.GLINT,
    covered=(),
    sheath=False,
):
    # Fit to the final cel even when drawing on a larger working canvas.
    side, top = (sg.COMBAT_MARGIN,) * 2 if combat else (sg.WALK_SIDE, sg.WALK_TOP)
    inset = max(0, pad - side)
    ceiling = max(0, pad - top)
    floor = pad + source_height

    def inside(x, y, margin=0):
        return (inset + margin <= x < len(rows[0]) - inset - margin
                and ceiling + margin <= y < floor - margin)

    if typ == game.JAVELIN_TYPE:

        def paint(x, y, col, t):
            if 0 <= x < len(rows[0]) and 0 <= y < len(rows) and (abs(t) > 1.55 or body[y][x] is None):
                push(rows, x, y, col, behind, body, covered)

        spear(*hand, math.radians(angle), round(13 * scale), round(9 * scale), len(rows[0]), len(rows), paint)
        return
    great_swords = (game.TWOHAND_SWORD_TYPE, game.METAL_TWOHAND_SWORD_TYPE, game.BONE_GREAT_SWORD_TYPE)
    if shape in ("axe", "great axe", "mace") or shape == "sword" and typ not in great_swords:
        kind = {"axe": 1, "great axe": 2, "mace": 3, "sword": 0}[shape]
        old = [r[:] for r in rows]
        if shape == "mace" and offhand and combat and frame == 1 and scale != 1:
            dx, dy = cos(radians(angle)), sin(radians(angle))
            L = 7 if scale > 1 else 4
            for t in range(1, L):
                push(rows, hand[0] + dx * t, hand[1] + dy * t, 181 if t < L - 1 else 185, behind, body, covered)
            for j, line in enumerate([".02.", "0230", "0310", ".00."]):
                for i, h in enumerate(line):
                    if h != ".":
                        push(
                            rows,
                            hand[0] + round(L * dx) + i - 1,
                            hand[1] + round(L * dy) + j - 2,
                            RAMPS[mat][int(h)],
                            behind,
                            body,
                            covered,
                        )
            return
        _head(rows, body, hand, angle, kind, behind, scale, covered, sheath, combat, frame)
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if not inside(x, y, int(shape == "axe" and combat)):
                    row[x] = old[y][x]
                    continue
                if c == old[y][x] or c not in (18, 20, 24, 26, 28, 29, 31, 215, 217):
                    continue
                grade = {18: 0, 20: 0, 24: 1, 26: 1, 28: 2, 29: 2, 31: 3, 215: 3, 217: 4}[c]
                if glint and grade >= 3 and (x + y) % 2 == 0:
                    row[x] = shine[(x + 2 * y) % len(shine)]
                elif mat != 4:
                    row[x] = RAMPS[mat][grade]
        return
    X, Y = hand
    dx, dy = cos(radians(angle)), sin(radians(angle))
    ramp = RAMPS[mat]
    if blade:
        ramp = [blade[0], blade[1], blade[2], blade[2], blade[2]]

    def pos(t, h):
        return X + round(t * dx - h * dy), Y + round(t * dy + h * dx)

    def fits(t, h):
        x, y = pos(t, h)
        return inside(x, y, 1)

    def dot(t, h, col):
        x, y = pos(t, h)
        if not fits(t, h):
            return
        if combat and abs(t) <= 1 and shape != sg.CLUB and body[y][x] is not None:
            return
        push(rows, x, y, col, behind, body, covered)

    def shade(t, h, j):
        if glint and j >= 3 and (round(t) + round(h)) % 2 == 0:
            return shine[round(t + h) % len(shine)]
        return ramp[j]

    def bar(a, b, wood=True):
        for h in (0.84, 0):
            for i in range(a * 2, b * 2 + 1):
                t = i / 2
                col = (207 if h else 181 if round(t) % 4 else 182) if wood else shade(t, h, 0 if h else 2)
                dot(t, h, col)

    def limit(L, s=1, wide=0):
        while L > 2 and not all(fits(L * s, h) for h in range(-wide, wide + 1)):
            L -= 1
        return L

    def stamp(mid, pattern, sign=1, flip=1):
        for j in range(-6, 7):
            for i in range(-6, 7):
                t = (dx * i + dy * j) * sign
                h = (-dy * i + dx * j) * sign * flip
                a = round(t) + len(pattern[0]) // 2
                b = round(h) + len(pattern) // 2
                if 0 <= a < len(pattern[0]) and 0 <= b < len(pattern) and pattern[b][a] != ".":
                    x, y = pos(mid, 0)
                    x += i
                    y += j
                    if inside(x, y, 1) and (abs(mid + sign * t) > 1 or not combat):
                        push(rows, x, y, shade(mid + sign * t, h, int(pattern[b][a])), behind, body, covered)

    if shape in ("dagger", "short sword", "sword"):
        L = limit(round({"dagger": 5, "short sword": 7, "sword": 12}[shape] * scale))
        bar(1, L - 1, False)
        for t in range(2, L):
            dot(t, -0.54, shade(t, 0, 4))
            if shape == "sword":
                dot(t, 1.5, shade(t, 1, 1))
        dot(L, 0, shade(L, 0, 3))
        for h in [-1, 1] if shape == "dagger" else [-2, -1, 1, 2]:
            dot(1, h, 184 if abs(h) == 1 else 207)
        dot(-1, 0, 207)
        dot(-2, 0, 183)
        return
    if shape in ("club", "pick", "cahulaks"):
        L = limit(round(5 * scale) + 2, 1, 2) - 2
        bar(1 if sheath else -1, L)
        dot(L - 2, 0, 184)
        stamp(
            L,
            {
                "club": [".000.", "13431", "12220", ".110.", "....."],
                "pick": ["..10.", "..30.", ".140.", ".13..", "02...", "4....", "....."],
                "cahulaks": [".042.", "..10.", "13432", "..10.", ".240."],
            }[shape],
            1,
            -1 if combat and frame < 3 else 1,
        )
        return
    # The Loader maps several distinct Athasian heads to the same grip.
    if typ in (game.OBSIDIAN_LOTULIS_TYPE, game.METAL_LOTULIS_TYPE):
        typ = game.LOTULIS_TYPE
    if typ not in (game.LOTULIS_TYPE, game.DOUBLE_SPEAR_TYPE, game.TRIKAL_TYPE):
        typ = shape
    tip = 8 if typ == sg.GYTHKA else 11 if typ in (sg.POLEARM, game.TRIKAL_TYPE) else 9
    double = typ in (sg.GYTHKA, game.LOTULIS_TYPE, game.DOUBLE_SPEAR_TYPE)
    front = limit(round(tip * scale), 1, 1)
    back = limit(round((tip if double else 7 if typ == sg.STAFF else 5) * scale), -1, 1)
    bar(-back, front)
    for s, l in [(1, front), (-1, back)]:
        if typ == sg.STAFF or s == -1 and not double:
            for j, col in enumerate([206, 207, 184, 207]):
                dot(s * (l - j), 0, shine[(l + j) % len(shine)] if glint and j == 2 else col)
            continue
        pattern = {
            sg.POLEARM: [".00..", "1343.", "02224", ".01..", "0...."],
            sg.GYTHKA: [".0344", "0232.", "12...", "00...", "....."],
            game.LOTULIS_TYPE: ["...34", "..131", ".021.", "..131", "...34"],
            game.DOUBLE_SPEAR_TYPE: [".10..", "13434", ".10.."],
            game.TRIKAL_TYPE: [".134.", ".10..", "13434", ".10..", ".134."],
        }[typ]
        dot((l - 4) * s, 0, 185)
        stamp((l - 2) * s, pattern, s)


def _matte_shield(mat, shade, x, boss):
    # The weapon ramps end in gold. Keep the rim in the same browns as
    # the face and reserve one muted highlight for the centre of the boss.
    if boss:
        return sg.MATERIAL_COLOURS[mat][2]
    if shade in (215, 217):
        return 205
    if shade in (18, 20, 207):
        return 204 if mat == 0 else 129
    if mat == 0:
        return 205 if x % 3 == 1 else 207  # grain follows the shield as the wrist moves
    return 205 if shade == 28 else 128


def shield(mat, rows, body, hand, facing, colours, behind, scale=1, glint=False, shine=sg.GLINT):
    if mat not in RAMPS:
        mat = 4
    before = [r[:] for r in rows]
    _rim(rows, body, hand, facing, colours, behind, scale, glint, shine)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == before[y][x]:
                continue
            boss = (x, y) == (hand[0], round(hand[1] - 2 * scale))
            if mat in (0, 5):
                row[x] = _matte_shield(mat, c, x - hand[0], boss and facing in (sp.FRONT, sg.SIDE_FAR))
            elif facing == sp.FRONT and boss and mat != 4:
                row[x] = colours[2]
            elif glint and c in (215, 217) and (x + y) % 2 == 0:
                row[x] = shine[(x + y) % len(shine)]
            elif mat != 4 and c != 217:
                row[x] = RAMPS[mat][
                    (
                        0
                        if c in (18, 207)
                        else 4 if c == 215 else 3 if c in (26, 28) else 2
                    )
                ]


def finish(pose, base, rows, original):
    """Keep the fitted gear inside the picture and reuse the original glints.

    Work before trimming. The source body and the locations of the hands
    are immutable. If an edge cannot carry its shine, use the old cel.
    """
    _, model, frame, combat, pad, own, costume, registered = pose
    height, width = len(rows), len(rows[0])
    bottom = (
        model in (2053, 2055)
        and ((combat and frame == 8) or (not combat and frame == 11))
        or model == 2093
        and combat
        and frame == 1
        or model == 2070
        and combat
        and frame in (0, 3)
    )
    right = model == 2074 and combat and frame == 7
    if bottom or right:
        # Compact the last few rows of a low head, or columns of a long thrust.
        def point(t, h):
            return (h, t) if right else (t, h)

        end, span = (width, height) if right else (height, width)
        edge = None
        bands = []
        for t in range(end - 1, end - 6, -1):
            band = set()
            for h in range(span):
                y, x = point(t, h)
                if rows[y][x] is None or rows[y][x] == base[y][x]:
                    continue
                if edge is None or edge.intersection((h - 1, h, h + 1)):
                    band.add(h)
            if not band:
                break
            bands.append((t, band))
            edge = band
        for t, band in reversed(bands):
            for h in band:
                y, x = point(t, h)
                v, u = point(t - 1, h)
                rows[v][u] = rows[y][x]
                rows[y][x] = base[y][x]
    if original is None:
        return

    # Preserve the number, palette run and phase of the visible highlights.
    def glowing(c):
        return c is not None and (1 <= c <= 15 or 240 <= c <= 248)

    old = {}
    surface = set()
    lit = set()
    for y in range(0 if combat else max(0, pad - 2), height):
        inset = 0 if combat else max(0, pad - 6)
        for x in range(inset, width - inset):
            source = base[y][x]
            a = original[y][x]
            b = rows[y][x]
            if a != source and glowing(a):
                old[y, x] = a
            if b is not None and b != source:
                surface.add((y, x))
                if glowing(b):
                    lit.add((y, x))
    if old.keys() == lit and all(rows[y][x] == c for (y, x), c in old.items()):
        return
    for y, x in lit:
        rows[y][x] = 215
    for y, x in sorted(old, key=lambda p: p not in lit):

        def distance(p):
            return (p[0] - y) ** 2 + (p[1] - x) ** 2

        target = min(surface, key=lambda p: (distance(p), p not in lit, p), default=None)
        if target is None or distance(target) > 25:
            rows[:] = original
            return
        v, u = target
        rows[v][u] = old[y, x]
        surface.remove(target)
