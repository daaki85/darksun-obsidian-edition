"""The party's shields: a round one's rim, face and boss, over spritegear.draw_shield's outline."""

from . import spritegear as sg, spriteparts as sp


def _rim(rows, body, hand, facing, colours, behind, scale=1):
    before = [a[:] for a in rows]
    sg.draw_shield(rows, body, hand, facing, colours, behind, scale)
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


def _shell(rows, before, hand, facing, scale):
    """The braxat's shell over a shield's outline: its rim light at the upper left, the plates lapped across its width with a
    dark seam under each, and the stump of a spike. From behind only the hollow side shows."""
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == before[y][x]:
                continue
            u, v = (x - hand[0]) / scale, (y - hand[1]) / scale + 2
            if c in (215, 217) and u + v < 0:
                row[x] = 170 if facing != sp.BACK else 64
            elif c in (18, 207):
                row[x] = 129 if u + v < 3 else 207
            elif facing == sp.BACK:
                row[x] = 128 if round(v) % 3 else 207
            elif round(v) % 3 == 1:
                row[x] = 207 if u < 1.5 else 129
            else:
                row[x] = 169 if u + v < -2 else 168 if u + v < 0 else 64 if u + v < 2.5 else 205
            if facing in (sp.FRONT, sg.SIDE_FAR) and (x, y) == (hand[0], round(hand[1] - 2 * scale)):
                row[x] = 172


def shield(mat, rows, body, hand, facing, colours, behind, scale=1, glint=False, shine=sg.GLINT):
    if mat not in RAMPS and mat != sg.SHELL:
        mat = 4
    before = [r[:] for r in rows]
    _rim(rows, body, hand, facing, colours, behind, scale)
    if mat == sg.SHELL:
        return _shell(rows, before, hand, facing, scale)  # (no glints: their violet and blue spoil the browns)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == before[y][x]:
                continue
            boss = (x, y) == (hand[0], round(hand[1] - 2 * scale))
            if mat in (0, 5):
                row[x] = _matte_shield(mat, c, x - hand[0], boss and facing in (sp.FRONT, sg.SIDE_FAR))
            elif facing == sp.FRONT and boss and mat != 4:
                row[x] = colours[2]
            elif mat != 4 and c != 217:
                row[x] = RAMPS[mat][
                    (
                        0
                        if c in (18, 207)
                        else 4 if c == 215 else 3 if c in (26, 28) else 2
                    )
                ]
    if glint:  # (a magic one's glints, where the outline has them)
        lit = [r[:] for r in before]
        sg.draw_shield(lit, body, hand, facing, colours, behind, scale, True, shine)
        for y, row in enumerate(lit):
            for x, c in enumerate(row):
                if c != before[y][x] and c in shine:
                    rows[y][x] = c
