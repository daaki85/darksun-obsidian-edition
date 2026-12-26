"""The change into each beast, picture by picture (make.py writes them down). BEAST: its own pictures (Beast)."""
import math

from rig import (FX, FY, GREEN, GREEN_RIBS, HAIR, HIDE, IN_CLOTH, PIECE, SHELL, WAKE, Frame, inside, line, mark, piece, place,
                 pset, put, ragged, spines, tube, wing)

# The druid's own frames, the same in each of the party's figures: sideways, crouched, on one knee, a hand thrown forward
STANDING, CROUCHED, KNEELING, REACHING = (0, 2), (0, 11), (0, 12), (1, 7)
WINGS = {163, 202}  # (the wyvern's ribs and spines, left behind when its head is taken)
BONE = (202, 163)


class Beast:
    """The beast's walking and fighting pictures, a frame at a time as pixels that name their place."""

    def __init__(self, walk, fight):
        self.banks = walk, fight

    def __call__(self, bank, frame):
        return piece(self.banks[bank][frame], bank, frame)

    def colour(self, pixel):
        bank, frame, y, x = place(int(pixel))
        return self.banks[bank][frame][y][x]


def gather(seed, phase, puffs=2, middle=FX):
    """The first two: the druid as it stands, then crouched with the dust rising."""
    first, second = Frame(), Frame()
    first.stand(*STANDING, middle)
    second.stand(*CROUCHED, middle - 3.5)
    second.puffs(middle - 6, FY - 4, 12, puffs, 10, 2.2)
    second.dust(middle - 6, FY - 4, 5, 13, 12, .9, phase, 3, seed)
    return [first, second]


def scaled(c, src, x, y, k, part=None):
    """SRC, or the PART of it inside a polygon, at K of its size."""
    there = {(i, j) for j in range(src.shape[0]) for i in range(src.shape[1])
             if src[j, i] >= 0 and (part is None or inside(i + .01, j + .01, part))}
    (x0, x1), (y0, y1) = ((min(v), max(v)) for v in zip(*there))
    for j in range(int((y1 - y0 + 1) * k)):
        for i in range(int((x1 - x0 + 1) * k)):
            at = int(x0 + (i + .5) / k), int(y0 + (j + .5) / k)
            if at in there:
                pset(c, x + i, y + j, src[at[1], at[0]])


def tilted(c, src, x, y, pivot, degrees, floor):
    """SRC turned about PIVOT (its nose up), which comes to X, Y; nothing below FLOOR."""
    cos, sin = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    for v in range(floor):
        for u in range(c.shape[1]):
            du, dv = u - x, v - y
            i, j = round(pivot[0] + du * cos - dv * sin), round(pivot[1] + du * sin + dv * cos)
            if 0 <= j < src.shape[0] and 0 <= i < src.shape[1] and src[j, i] >= 0:
                c[v, u] = src[j, i]


def in_cloth(c, rags):
    """The beast's pixels of C inside one of RAGS in the druid's cloth."""
    for y in range(c.shape[0]):
        for x in range(c.shape[1]):
            if c[y, x] >= PIECE and any(inside(x + .01, y + .01, rag) for rag in rags):
                c[y, x] |= IN_CLOTH


def hair(c, strands):
    """The druid's hair blown back: STRANDS (x, y, how long) one over the other."""
    for q, (x0, y0, n) in enumerate(strands):
        for i in range(n):
            pset(c, x0 - i, y0 + int(i * (.12 + .13 * q) + (i > 5)), HAIR + (0, 1, 3, 0, 1, 0, 2, 1, 0, 0, 1)[(i + q * 2) % 11])


def last(beast, bank, frame, x, y):
    out = Frame()
    put(out.middle, beast(bank, frame), x, y)
    return out


def wyvern(beast):
    side, rising = beast(0, 2), beast(1, 6)

    def hide_above(edge):
        return lambda x, y: HIDE if y > edge + ragged(x, y) else GREEN

    def head(c, x, y, roaring=False):
        src, box = (rising, (40, 34, 53, 45)) if roaring else (side, (41, 14, 57, 23))
        for j in range(box[1], box[3]):
            for i in range(box[0], box[2]):
                v = src[j, i]
                if v < 0 or not roaring and (beast.colour(v) in WINGS or j < 16 and (i < 44 or i > 51)):
                    continue
                pset(c, x + i - box[0], y + j - box[1], v)

    def sting(c, x, y):  # (the spade of its own tail, turned up)
        for j in range(31, 37):
            for i in range(0, 9):
                if side[j, i] >= 0:
                    pset(c, x + j - 31, y + 8 - i, side[j, i])

    def leg(c, hip, knee, foot, far=0):
        tube(c, [hip, knee], lambda t: 3.4 - 1.5 * t, HIDE, tex=.14, bias=-.12 * far)
        tube(c, [knee, foot], lambda t: 1.6 - .4 * t, HIDE, bias=-.1 - .1 * far)
        line(c, (foot[0] - 1, foot[1]), (foot[0] + 3, foot[1]), HIDE[2])
        for k in (-1, 1, 4):
            pset(c, foot[0] + k, foot[1] + 1, 129)
        pset(c, foot[0] + 5, foot[1] + 1, 254)

    def tail(c, pts, thick, thin):
        def size(t):
            return thick - thin * t
        tube(c, pts, size, HIDE, tex=.12)
        spines(c, pts, size, (163, 202), 6, -1, .1, .8)

    def neck(c, pts, thin, ramp_at=None):
        def size(t):
            return 3.8 - thin * t
        tube(c, pts, size, HIDE, tex=.14, ramp_at=ramp_at)
        spines(c, pts, size, (163, 202), 5, -1, .1, .9)

    out = gather(1, 2.4)

    f = Frame()  # on one knee, the sand climbing
    f.stand(*KNEELING, 48)
    f.puffs(46, FY - 4, 15, 5, 9, 2.2)
    f.dust(46, FY - 4, 16, 16, 13, 1.4, 1.0, 4.4, 2)
    f.grains(46, FY - 4, 20, 16, 13, 12, 3)
    out.append(f)

    f = Frame()  # the cape lifts, the staff bends into a tail
    wing(f.back, (52, 68), (52, 54), [(54, 43), (46, 45), (41, 51)], GREEN, GREEN_RIBS, .17)
    tube(f.middle, [(46, 80), (36, 83), (26, 81), (17, 74)], lambda t: 2.4 - 1.1 * t, [129, 133, 132, 138, 139, 139, 181], tex=.1)
    f.stand(*REACHING, 59)
    wing(f.middle, (50, 69), (41, 56), [(33, 44), (26, 54), (27, 65), (34, 75)], GREEN, GREEN_RIBS)
    f.dust(47, FY - 4, 18, 18, 15, 1.4, 2.7, 4.8, 3)
    f.grains(47, FY - 4, 30, 17, 14, 14, 4)
    out.append(f)

    f = Frame()  # hide creeping up the druid, the neck lengthening
    wing(f.back, (52, 66), (54, 47), [(58, 31), (49, 33), (42, 40)], GREEN, GREEN_RIBS, .17, ramp_at=hide_above(56), elbow=(55, 57))
    tube(f.middle, [(45, 80), (35, 84), (24, 82), (16, 75), (13, 67)], lambda t: 3 - 1.6 * t, HIDE, tex=.12)
    f.stand(*REACHING, 59, FY - 1, drop=[(59, 0, 104, 93), (51, 0, 104, FY - 19)], turned=(HIDE, 70, 190))
    tube(f.middle, [(51, 68), (56, 64), (56, 58), (58, 53)], lambda t: 3.6 - 1.1 * t, GREEN, tex=.14,
         ramp_at=lambda t: GREEN if t < .35 else HIDE)
    head(f.middle, 56, 46)
    strands = "56 48 0,55 48 1,58 47 0,57 47 2,56 47 0,59 46 1,58 46 3,57 46 1,55 47 3,54 49 0,53 48 1,60 46 3,60 47 1," \
           "59 47 0,61 47 1,56 49 0,55 49 1,52 49 0,54 48 3,57 49 1,55 50 0,53 50 1"
    for x, y, step in (map(int, spot.split()) for spot in strands.split(",")):
        pset(f.middle, x, y, HAIR + step)
    wing(f.middle, (51, 67), (42, 48), [(35, 31), (25, 41), (23, 54), (31, 69)], GREEN, GREEN_RIBS, ramp_at=hide_above(52), elbow=(48, 58))
    f.dust(47, FY - 4, 34, 19, 15, 2.2, .8, 5, 4)
    f.grains(47, FY - 4, 38, 19, 15, 18, 5)
    out.append(f)

    f = Frame()  # the beast's own head and hide
    wing(f.back, (52, 66), (57, 43), [(66, 25), (56, 27), (48, 34)], GREEN, GREEN_RIBS, .17, ramp_at=hide_above(46), elbow=(57, 55))
    tail(f.middle, [(44, 80), (33, 85), (21, 82), (13, 73), (12, 63)], 3.6, 2.3)
    sting(f.middle, 10, 55)
    leg(f.middle, (43, 79), (38, 84), (41, 88), 1)
    tube(f.middle, [(42, 80), (46, 74), (51, 67)], lambda t: 5.8 + .2 * t, HIDE, tex=.16, ramp_at=lambda t: HIDE if t < .45 else GREEN)
    leg(f.middle, (46, 79), (51, 83), (48, 88))
    neck(f.middle, [(51, 66), (57, 62), (58, 55), (61, 50)], 1.4, lambda t: GREEN if t < .2 else HIDE)
    head(f.middle, 59, 44)
    wing(f.middle, (52, 66), (45, 42), [(40, 20), (28, 31), (24, 45), (31, 62)], GREEN, GREEN_RIBS, ramp_at=hide_above(44), elbow=(51, 54))
    f.dust(47, FY - 4, 44, 21, 17, 2.5, 2.0, 5, 5, .1)
    f.grains(47, FY - 4, 48, 21, 17, 24, 6)
    out.append(f)

    f = Frame()  # it rears, the last of the cape at the wingtips
    wing(f.back, (52, 65), (60, 37), [(74, 18), (62, 18), (52, 26)], HIDE, BONE, .2, ramp_at=hide_above(27), elbow=(59, 52))
    tail(f.middle, [(43, 79), (32, 85), (20, 83), (11, 74), (9, 62)], 3.9, 2.6)
    sting(f.middle, 7, 54)
    leg(f.middle, (43, 78), (37, 83), (41, 88), 1)
    tube(f.middle, [(42, 79), (47, 72), (52, 65)], lambda t: 5.9 + .3 * math.sin(t * 3.1), HIDE, tex=.16)
    for q in range(5):  # (the belly's scales)
        pset(f.middle, 49 + q * 1.6, 79 - q * 2.6, 134)
        pset(f.middle, 50 + q * 1.6, 78 - q * 2.6, 133)
    leg(f.middle, (46, 78), (52, 82), (49, 88))
    neck(f.middle, [(52, 64), (60, 61), (61, 52), (66, 46)], 1.6)
    head(f.middle, 63, 40, True)
    wing(f.middle, (52, 64), (47, 35), [(46, 11), (32, 19), (23, 33), (27, 54)], HIDE, BONE, ramp_at=hide_above(26), elbow=(53, 49))
    f.dust(47, FY - 4, 50, 25, 24, 2.4, 3.4, 4.6, 6, .45)
    f.puffs(48, FY - 4, 20, 3, 10, 2.4)
    f.grains(47, FY - 4, 58, 25, 24, 40, 7)
    out.append(f)

    f = last(beast, 1, 6, FX - 24, FY - 59)  # up on its wings
    f.dust(48, FY - 4, 26, 30, 31, 1.3, .4, 3.6, 7, .7)
    f.puffs(48, FY - 4, 27, 7, 14, 2.8)
    f.grains(48, FY - 4, 50, 30, 30, 44, 8)
    out.append(f)
    f = last(beast, 0, 11, FX - 31, FY - 48)
    f.puffs(50, FY - 5, 33, 9, 20, 3.4, .2, 4)
    f.grains(50, FY - 4, 20, 34, 42, 44, 9, .2)
    out.append(f)
    f = last(beast, 0, 12, FX - 31, FY - 50)
    f.puffs(50, FY - 4, 40, 11, 16, 2.6, .13, 2)
    f.grains(50, FY - 4, 8, 40, 46, 34, 10, .12)
    out.append(f)
    f = last(beast, 0, 13, FX - 31, FY - 46)
    f.puffs(50, FY - 3, 45, 12, 9, 1.4, .09, 1)
    f.grains(50, FY - 3, 2, 42, 48, 16, 12, .09)
    return out + [f, last(beast, 0, 2, FX - 28, FY - 44)]


def mastyrial(beast):
    side = beast(0, 2)
    tail_part = [(0, 0), (41, 0), (41, 6), (24, 7), (12, 12), (6, 17), (6, 22), (12, 25), (20, 28), (20, 38), (0, 38)]
    upper_claw = [(37, 15), (38, 10), (44, 3), (58, 3), (58, 20), (44, 20), (41, 15)]
    lower_claw = [(40, 40), (39, 33), (45, 30), (58, 30), (58, 47), (42, 46)]
    barb = {168, 169, 172, 173, 181, 182, 183, 185, 186, 209, 254}

    def tail(c, pts, thick, thin):
        tube(c, pts, lambda t: thick + (thin - thick) * t, SHELL, seg=5, light=(-.2, -.95), bias=-.08)

    def sting(c, x, y, dx, dy):
        for k, v in enumerate((168, 169, 172, 172, 173)):
            pset(c, x + dx * k, y + dy * k, v)
        pset(c, x + dy, y + dx, 168)
        pset(c, x + dx + dy, y + dy + dx, 169)

    def small(c, part, x, y, k):
        scaled(c, side, x, y, k, part)

    def leg(c, hip, knee, foot, far=0):
        line(c, hip, knee, 209 if far else 211, 2)
        line(c, (hip[0], hip[1] + 2), (knee[0], knee[1] + 2), 208)
        n = foot[1] - knee[1]
        for i in range(n + 1):
            x = knee[0] + (foot[0] - knee[0]) * i / max(1, n)
            for k in range(3 if i < n * .6 else 2 if i < n - 1 else 1):
                pset(c, x + k, knee[1] + i, (209, 208, 254)[k] if far else (210, 209, 208)[k])

    out = gather(11, .6, 22)

    f = Frame()  # down on one knee, the cloak gone dark at the hem
    f.stand(*KNEELING, 48, turned=(SHELL, 76, 170))
    f.puffs(46, FY - 4, 16, 25, 9, 2.2)
    f.dust(46, FY - 4, 14, 17, 14, 1.3, 2.6, 4.4, 12)
    f.grains(46, FY - 4, 18, 16, 13, 12, 13)
    out.append(f)

    f = Frame()  # the staff climbs the druid's back in rings, a hand closes to a claw
    tail(f.back, [(44, 79), (34, 80), (25, 75), (20, 66), (20, 58)], 3.8, 1.6)
    sting(f.back, 20, 55, 0, -1)
    leg(f.back, (42, 78), (35, 75), (32, 87), 1)
    leg(f.back, (46, 78), (41, 76), (39, 88), 1)
    f.stand(*KNEELING, 48, turned=(SHELL, 73, 170))
    line(f.middle, (54, 71), (58, 71), 211, 2)
    small(f.middle, upper_claw, 57, 65, .55)
    leg(f.middle, (49, 79), (57, 76), (59, 88))
    f.dust(47, FY - 4, 17, 20, 18, 1.45, 2.2, 4.6, 13)
    f.grains(48, FY - 4, 26, 20, 17, 14, 14)
    out.append(f)

    f = Frame()  # half druid, half scorpion
    tail(f.back, [(45, 78), (34, 80), (24, 75), (18, 64), (20, 52), (28, 45)], 4.5, 1.7)
    sting(f.back, 30, 43, 1, 0)
    leg(f.back, (44, 78), (34, 73), (31, 87), 1)
    leg(f.back, (53, 78), (63, 75), (65, 87), 1)
    line(f.middle, (55, 66), (61, 64), 210, 3)
    line(f.middle, (60, 64), (62, 59), 211, 2)
    line(f.middle, (62, 64), (64, 59), 209, 2)
    small(f.middle, upper_claw, 62, 48, .78)
    tube(f.middle, [(50, 69), (50, 73), (49, 77)], lambda t: 4.0, SHELL, seg=5)
    f.stand(*REACHING, 59, FY - 7, drop=[(60, 0, 104, 93), (0, 78, 104, 93)], turned=(SHELL, 68, 150))
    tube(f.middle, [(43, 79), (49, 78), (53, 73)], lambda t: 4.8 - .6 * t, SHELL, seg=5)
    line(f.middle, (55, 71), (61, 73), 211, 3)
    line(f.middle, (55, 74), (61, 76), 209)
    small(f.middle, lower_claw, 60, 67, .78)
    leg(f.middle, (46, 80), (41, 76), (40, 88))
    leg(f.middle, (52, 79), (56, 77), (56, 89))
    f.dust(49, FY - 4, 26, 24, 22, 1.55, 2.0, 5, 14)
    f.grains(49, FY - 4, 36, 22, 20, 20, 15)
    out.append(f)

    f = Frame()  # the beast's own head and shell, rags of the cloak on it
    tail(f.back, [(44, 75), (33, 77), (24, 71), (19, 60), (21, 48), (29, 40), (39, 38)], 4.9, 1.8)
    put(f.back, side, 17, 36, lambda i, j: 22 <= i <= 40 and j <= 5 and beast.colour(side[j, i]) in barb)
    put(f.middle, side, FX - 29, FY - 51,
        lambda i, j: not any(inside(i + .01, j + .01, part) for part in (tail_part, upper_claw, lower_claw)))
    f.middle[FY:, :] = -1
    rags = [[(53, 65), (58, 66), (65, 67), (64, 71), (61, 75), (59, 71), (57, 79), (54, 73), (52, 70)],
            [(44, 70), (52, 69), (52, 76), (49, 73), (47, 79), (45, 75)]]
    in_cloth(f.middle, rags)
    hair(f.middle, ((56, 54, 9), (55, 55, 11), (54, 57, 9), (53, 59, 6)))  # (off the shell)
    small(f.middle, lower_claw, 61, 69, .88)
    small(f.middle, upper_claw, 59, 44, .88)
    f.dust(50, FY - 4, 40, 26, 25, 1.6, 2.1, 5, 15, .1)
    f.grains(50, FY - 4, 48, 25, 24, 28, 16)
    out.append(f)

    f = last(beast, 1, 6, FX - 37, FY - 67)  # it rears up out of the sand, tail thrown back
    f.dust(51, FY - 4, 46, 28, 28, 2.2, 2.4, 4.4, 16, .5)
    f.puffs(51, FY - 4, 24, 33, 12, 2.6)
    f.grains(51, FY - 4, 58, 28, 28, 44, 17)
    out.append(f)
    f = last(beast, 1, 8, FX - 29, FY - 37)  # the tail comes over, the claws snap
    f.dust(51, FY - 4, 20, 34, 36, 1.2, .3, 3.4, 17, .7)
    f.puffs(51, FY - 4, 31, 34, 16, 3.2, .22, 3)
    f.grains(51, FY - 4, 28, 34, 38, 40, 18, .2)
    out.append(f)
    f = last(beast, 0, 12, FX - 29, FY - 54)
    f.puffs(51, FY - 4, 39, 35, 14, 2.4, .17, 2)
    f.grains(51, FY - 4, 10, 38, 44, 30, 19, .16)
    out.append(f)
    f = last(beast, 0, 13, FX - 30, FY - 53)
    f.puffs(51, FY - 3, 44, 36, 8, 1.3, .09, 1)
    f.grains(51, FY - 3, 2, 42, 46, 14, 20, .09)
    return out + [f, last(beast, 0, 2, FX - 29, FY - 54)]


COAT = [208, 129, 128, 205, 201, 201, 168, 169, 170]
SPOTS = "spots", 208
JAGUAR_STANDS = FX + 4, FY - 3  # (the foot point of its sideways stance: isles.bank)


def jaguar(beast):
    side = beast(0, 2)
    left, top = FX - 29, FY - 21  # where it stands
    hind, fore = [(-1, -1), (31, -1), (35, 8), (30, 22), (-1, 22)], [(38, 13), (56, 13), (56, 22), (38, 22)]

    def part(c, x, y, *parts):
        put(c, side, x, y, lambda i, j: any(inside(i + .01, j + .01, p) for p in parts))

    out = gather(21, 1.4, 32)

    f = Frame()  # on one knee, gold creeping up the druid's legs
    f.stand(*KNEELING, 48, turned=(COAT, 77, 170), marks=SPOTS)
    f.puffs(46, FY - 4, 16, 35, 9, 2.2)
    f.dust(46, FY - 4, 13, 17, 14, 1.3, .2, 4.4, 22)
    f.grains(46, FY - 4, 18, 16, 13, 12, 23)
    out.append(f)

    f = Frame()  # it leans on its hands, a tail behind it
    tail = [(46, 77), (37, 81), (29, 79), (23, 72), (21, 66)]
    tube(f.middle, tail, lambda t: 1.9 - .5 * t, COAT, seg=4)
    tube(f.middle, tail[3:], lambda t: 1.4, [254, 208, 208, 252])
    f.stand(*REACHING, 59, turned=(COAT, 69, 170), marks=SPOTS)
    f.dust(47, FY - 4, 15, 21, 19, 1.4, 1.2, 4.7, 24)
    f.grains(48, FY - 4, 26, 21, 17, 14, 25)
    out.append(f)

    f = Frame()  # half druid, half cat: the hind legs and forepaws are the beast's
    part(f.middle, left + 2, top, hind, fore)
    tube(f.middle, [(53, 76), (60, 72), (64, 68)], lambda t: 6.5 - 1.5 * t, COAT, tex=.2)
    mark(f.middle, *SPOTS, COAT[3:])
    f.stand(*REACHING, 64, FY - 6, drop=[(0, 80, 104, 93), (0, 74, 50, 93)], turned=(COAT, 71, 170), marks=SPOTS)
    f.dust(51, FY - 4, 20, 27, 24, 1.5, 2.4, 4.8, 26)
    f.grains(51, FY - 4, 34, 24, 21, 20, 27)
    out.append(f)

    f = Frame()  # the beast's own head and coat, the cape still on its back
    put(f.middle, side, left, top)
    in_cloth(f.middle, [[(43, 66), (70, 66), (71, 75), (68, 72), (65, 81), (61, 75), (58, 79), (55, 73), (51, 78), (49, 72), (44, 74), (47, 70)]])
    hair(f.middle, ((72, 69, 9), (71, 70, 11), (70, 72, 8)))
    f.dust(52, FY - 4, 28, 30, 28, 1.7, 2.6, 4.8, 28, .1)
    f.grains(52, FY - 4, 40, 28, 25, 28, 29)
    out.append(f)

    f = last(beast, 1, 7, FX - 30, FY - 35)  # it springs out of the sand
    f.dust(52, FY - 4, 32, 30, 32, 1.9, 2.9, 4.2, 30, .5)
    f.puffs(50, FY - 4, 25, 36, 13, 2.6)
    f.grains(52, FY - 4, 46, 30, 30, 44, 31)
    out.append(f)
    f = last(beast, 1, 8, FX - 29, FY - 21)  # and lands
    f.dust(52, FY - 4, 12, 36, 38, 1.2, .6, 3.2, 32, .7)
    f.puffs(51, FY - 4, 31, 37, 17, 3.2, .22, 3)
    f.grains(51, FY - 4, 22, 34, 40, 40, 33, .2)
    out.append(f)
    f = last(beast, 1, 6, FX - 28, FY - 19)
    f.puffs(51, FY - 4, 39, 38, 15, 2.6, .16, 2)
    f.grains(51, FY - 4, 10, 38, 45, 32, 34, .15)
    out.append(f)
    f = last(beast, 0, 12, FX - 28, FY - 21)
    f.puffs(51, FY - 3, 43, 39, 11, 1.8, .11, 1)
    f.grains(51, FY - 3, 4, 40, 47, 20, 35, .11)
    out.append(f)
    f = last(beast, 0, 14, FX - 29, FY - 21)
    f.puffs(51, FY - 3, 46, 40, 7, 1.1, .08, 1)
    f.grains(51, FY - 3, 2, 43, 48, 10, 36, .08)
    return out + [f, last(beast, 0, 2, left, top)]


SCALES = [WAKE + p for p in (182, 181, 180, 179, 178, 178, 177, 177, 176)]
STRIPES = "stripes", WAKE + 222
DRAKE_WIDE = 144
DRAKE_STANDS = DRAKE_WIDE // 2 - 24, FY  # (46 from the picture's left: the game turns it round, but not that point)


def fire_drake(beast):
    """Drawn in Wake's own colours, on a wider canvas, from the mod's own drake (dsloader/ravfigures.py), which the
    game shows; its pictures face west, and are turned round here."""
    middle, side = DRAKE_WIDE // 2, beast(0, 20)
    left, top = middle - 70, FY - 47  # where it stands
    haunch = [(-1, 12), (60, 11), (80, 12), (85, 18), (90, 34), (90, 48), (-1, 48)]

    out = gather(41, 2.0, 42, middle)

    f = Frame()  # on one knee, red scales creeping up the druid's legs
    f.stand(*KNEELING, middle - 4, turned=(SCALES, 77, 170), marks=STRIPES)
    f.puffs(middle - 6, FY - 4, 16, 45, 9, 2.2)
    f.dust(middle - 6, FY - 4, 15, 17, 14, 1.4, 1.8, 4.4, 42)
    f.grains(middle - 6, FY - 4, 20, 16, 13, 12, 43)
    out.append(f)

    f = Frame()  # a long tail behind it
    tube(f.back, [(66, 78), (54, 80), (42, 76), (32, 67)], lambda t: 4.2 - 3.4 * t, SCALES, tex=.08)
    f.stand(*REACHING, middle + 7, turned=(SCALES, 70, 170), marks=STRIPES)
    f.dust(middle - 5, FY - 4, 19, 21, 18, 1.45, .6, 4.8, 44)
    f.grains(middle - 5, FY - 4, 32, 19, 16, 16, 45)
    out.append(f)

    f = Frame()  # half druid, half drake: it stands on the beast's haunches
    scaled(f.back, side, middle - 50, FY - 26, .72, haunch)
    f.stand(*REACHING, middle + 10, FY - 11, drop=[(0, 73, 60, 93), (0, 77, 144, 93)], turned=(SCALES, 66, 170), marks=STRIPES)
    f.dust(middle - 1, FY - 4, 32, 25, 21, 2.0, 2.2, 5, 46)
    f.grains(middle - 1, FY - 4, 40, 23, 20, 22, 47)
    out.append(f)

    f = Frame()  # the beast's own head and hide, rags of the cape on it
    scaled(f.middle, side, middle - 60, FY - 41, .86)
    in_cloth(f.middle, [[(60, 62), (74, 57), (87, 59), (92, 64), (88, 70), (84, 66), (80, 75), (75, 69), (70, 77), (66, 70), (60, 73)]])
    hair(f.middle, ((95, 50, 9), (94, 51, 11), (93, 53, 9), (92, 55, 6)))
    f.dust(middle + 2, FY - 4, 44, 32, 28, 2.3, 2.4, 5, 48, .1)
    f.grains(middle + 2, FY - 4, 54, 30, 27, 32, 49)
    out.append(f)

    f = Frame()  # it rears up out of the sand
    tilted(f.middle, side, middle - 2, FY - 25, (70, 24), 24, FY)
    f.dust(middle + 3, FY - 4, 54, 36, 34, 2.4, 3.2, 4.6, 50, .45)
    f.puffs(middle, FY - 4, 28, 46, 14, 2.8)
    f.grains(middle + 3, FY - 4, 66, 34, 32, 48, 51)
    out.append(f)
    f = last(beast, 1, 11, middle - 62, FY - 42)  # and roars
    f.dust(middle, FY - 4, 26, 42, 46, 1.3, .4, 3.8, 52, .7)
    f.puffs(middle, FY - 4, 38, 47, 18, 3.4, .2, 3)
    f.grains(middle, FY - 4, 42, 42, 46, 52, 53, .2)
    out.append(f)
    f = last(beast, 1, 12, middle - 64, FY - 42)
    f.puffs(middle, FY - 5, 48, 48, 20, 3.2, .15, 3)
    f.grains(middle, FY - 4, 18, 48, 56, 44, 54, .15)
    out.append(f)
    f = last(beast, 1, 13, middle - 68, FY - 47)
    f.puffs(middle, FY - 4, 55, 49, 16, 2.4, .11, 2)
    f.grains(middle, FY - 4, 7, 54, 62, 32, 55, .11)
    out.append(f)
    f = last(beast, 1, 9, left, top)
    f.puffs(middle, FY - 3, 60, 50, 9, 1.4, .08, 1)
    f.grains(middle, FY - 3, 2, 58, 66, 16, 56, .08)
    return out + [f, last(beast, 0, 20, left, top)]
