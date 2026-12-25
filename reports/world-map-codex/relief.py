"""The stone, copper landscape and small illustration in the empty corner of the sea."""

from math import cos, hypot, pi, sin
from random import Random

from PIL import Image, ImageDraw


def wind(d, x, y, length, color, shade):
    points = [(x - length, y + 2), (x - length // 2, y + 2), (x - 5, y),
              (x, y), (x + 2, y - 2), (x + 2, y - 4), (x, y - 5),
              (x - 3, y - 5), (x - 4, y - 3), (x - 2, y - 3)]
    d.line([(px, py + 1) for px, py in points], shade)
    d.line(points, color)


def slate(im):
    d = ImageDraw.Draw(im)
    w, h = im.size
    r = Random(8)
    for _ in range(w * h // 42):
        x, y = r.randrange(w), r.randrange(h)
        d.line((x, y, x + r.randrange(1, 10), y - 1), r.choice([17, 18, 19]))
    for _ in range(w * h // 1600):
        x, y = r.randrange(w), r.randrange(h)
        wind(d, x, y, r.randrange(14, 40), 20, 17)


def rose(d, x, y, radius, light, mid, dark):
    for rad, c in [(radius, dark), (radius - 1, mid), (radius - 4, dark)]:
        d.ellipse((x - rad, y - rad, x + rad, y + rad), outline=c)
    for j in range(32):
        a = j * pi / 16
        dx, dy = cos(a), sin(a)
        d.line([(x + round(dx * t), y + round(dy * t))
                for t in (radius - 3, radius - 2)], light if j % 2 == 0 else mid)
    for j in (1, 3, 5, 7, 0, 2, 4, 6):
        a = j * pi / 4
        dx, dy = cos(a), sin(a)
        length = round(radius * (.81 if j % 2 else 1.36))
        tip = x + round(length * dx), y + round(length * dy)
        for sign in (1, -1):
            t = round(radius * .22)
            corner = x + round((dx + sign * dy) * t), y + round((dy - sign * dx) * t)
            d.polygon([(x, y), tip, corner], light if sign == 1 else dark)
        d.line((x, y, *tip), mid)
    d.ellipse((x - 4, y - 4, x + 4, y + 4), dark, mid)
    d.ellipse((x - 2, y - 2, x + 2, y + 2), light)


def peak(d, x, y, size, r):
    """A broken ridge with scree and a short southeast shadow."""
    a = size
    b = r.randint(a // 2, a)
    d.polygon([(x - b, y), (x, y - a), (x + b + a // 2, y + 1),
               (x + 2, y + 2)], 96)
    d.polygon([(x - b, y), (x, y - a), (x + b, y), (x + 1, y - 2)], 84)
    d.polygon([(x - b, y), (x, y - a), (x - 1, y - a // 2), (x, y - 2),
               (x - 3, y - 3)], 132)
    d.line([(x - b, y - 1), (x - b // 2, y - a * 2 // 3),
            (x - b // 3, y - a * 2 // 3), (x, y - a)], 146)
    d.line((x, y - a, x + 1, y - a + 2), 152)
    d.line((x + 1, y - a + 3, x + b - 1, y - 1), 86)
    for _ in range(a // 2):
        d.point((x + r.randint(-b, b), y + r.randint(0, 2)), r.choice([130, 85, 96]))


def grove(d, x, y, r):
    for _ in range(8):
        px, py = x + r.randint(-6, 6), y + r.randint(-3, 3)
        d.ellipse((px - 1, py - 2, px + 3, py + 2), 17)
        d.ellipse((px - 2, py - 3, px + 2, py + 1), 53)
        d.line((px - 1, py - 3, px + 1, py - 3), 55)
        d.point((px - 1, py - 2), r.choice([55, 43]))


def terrain(im, table, places, data, new):
    w, h = im.size
    sx, sy = (w - 16) / 304, (h - 36) / 164
    r = Random(1977)
    slate(im)
    if new and not table:
        rose(ImageDraw.Draw(im), w // 2, 83, 39, 22, 20, 17)

    # Build the coastline and discoveries as flat shapes first. Displace
    # the edges together so adjacent ground shares the same rock fractures.
    mask = Image.new('L', im.size)
    pen = ImageDraw.Draw(mask)

    def region(points, kind):
        pen.polygon([(round(8 + sx*x), round(16 + sy*y)) for x, y in points], kind)

    def patch(x, y, rx, ry, kind):
        a, b = round(sx * rx), round(sy * ry)
        pen.ellipse((x - a, y - b, x + a, y + b), kind)

    if table:
        pen.rectangle((0, 0, w, h), 1)
        region([(310, -5), (284, 17), (265, 37), (210, 53), (157, 57),
                (159, 63), (187, 72), (238, 86), (255, 97), (252, 108),
                (219, 124), (247, 137), (239, 151), (188, 171), (315, 175)], 2)
        region([(117, 174), (103, 158), (88, 149), (92, 135), (102, 131),
                (110, 143), (157, 174)], 2)
        region([(215, 17), (234, 7), (256, 4), (275, 11), (267, 25), (233, 27)], 2)
        region([(-6, -4), (73, -5), (51, 38), (32, 77), (58, 171), (-5, 170)], 3)
        region([(79, 9), (143, -10), (173, 33), (147, 65), (101, 89),
                (72, 91), (59, 66)], 5)
        region([(129, 115), (151, 94), (176, 104), (171, 131), (142, 135)], 3)
    elif not new:
        region([(113, -5), (153, 19), (187, 27), (211, 49), (199, 63),
                (191, 78), (181, 95), (154, 113), (137, 126), (114, 171),
                (317, 180), (317, -8)], 2)

    for name, (x, y, _, _) in places.items():
        ground = data[name].get('ground', '')
        if 'Isle' in name or name == 'Black Ruins':
            if name == 'Grey Isles':
                patch(x, y-1, 9, 4, 6)
                patch(x+9, y-4, 4, 2, 6)
            else:
                patch(x, y + 2, 17, 8, 3 if 'green' in ground else 1)
        elif not table:
            kind = {'green fields': 3, 'white salt flat': 4, 'red sand and rock': 5,
                    'pale sand': 6, 'cliffs and scrub': 7, 'brown mountains': 7}.get(ground, 1)
            patch(x, y, 30, 17, kind)
        elif name == 'Jann Oasis':
            patch(x, y, 14, 8, 3)

    # A narrow chiseled rim, a dark scarp, and streaks of suspended dust.
    m = mask.load()
    field = Image.new('L', im.size)
    f = field.load()
    for y in range(h):
        for x in range(w):
            dx = 2.4*sin(y*.21 + x*.06) + sin(y*.58) + r.uniform(-1.25, 1.25)
            dy = 1.5*cos(x*.17 + y*.1) + sin(x*.37) + r.uniform(-1, 1)
            f[x, y] = m[min(w-1, max(0, round(x+dx))), min(h-1, max(0, round(y+dy)))]
    pigments = {1: (86, 87, 89), 2: (97, 98, 99), 3: (69, 53, 54),
                4: (101, 103, 105), 5: (84, 132, 130), 6: (88, 90, 91), 7: (85, 86, 87)}
    p = im.load()
    for y in range(2, h-3):
        for x in range(2, w-2):
            k = f[x, y]
            if not k:
                continue
            if k == 2:
                light = sin(.04*x + .46*y + sin(.08*x)) + r.uniform(-.4, .4)
            else:
                light = sin(x*.06 + y*.15 + sin(.14*x + .04*y)) + r.uniform(-.6, .6)
            color = pigments[k][0 if light < -.68 else 2 if light > .78 else 1]
            if k != 2:
                if f[x+1, y+1] in (0, 2):
                    color = 84
                if f[x, y-1] in (0, 2) or f[x-1, y] in (0, 2):
                    color = 147
            elif f[x, y-1] not in (0, 2):
                color = 96
            elif f[x, y-2] not in (0, 2):
                color = 85
            p[x, y] = color

    d = ImageDraw.Draw(im)
    scatter = Random(22)
    for _ in range(w*h // 83):
        x, y = scatter.randrange(3, w-4), scatter.randrange(4, h-4)
        r.seed(x + w*y)
        k = f[x, y]
        if k == 2:
            if r.random() < .08:
                wind(d, x, y, r.randint(9, 23), 102, 98)
            else:
                d.line((x, y, x+r.randrange(2, 11), y), r.choice([99, 100, 98]))
        if k in (1, 5, 6) and r.random() < .68:
            c = {1: 90, 5: 146, 6: 93}[k]
            d.line([(x-4, y+1), (x, y-1), (x+2, y-1), (x+5, y)], c)
            d.line((x-1, y, x+3, y), pigments[k][0])
        if k == 3:
            grove(d, x, y, r)
        if k == 4:
            d.line((x, y, x+3, y), 107)
        if k == 7:
            peak(d, x, y, r.randint(5, 12), r)
    if table:
        r.seed(12)
        ranges = [(81, -3, 38, 77), (38, 77, 67, 171), (116, 167, 180, 88),
                  (161, 26, 198, 45), (201, 160, 231, 138), (92, 13, 132, 7)]
        for x1, y1, x2, y2 in ranges:
            n = round(hypot(x1-x2, y1-y2)*sx/3)
            for i in range(n):
                x = round(8 + sx * (x1 + (x2-x1)*i/n + r.uniform(-10, 10)))
                y = round(16 + sy * (y1 + (y2-y1)*i/n + r.uniform(-6, 6)))
                peak(d, x, y, r.randint(5, 14), r)
        if new:
            # The cities are common knowledge. Leave distant relief in slate,
            # and let warm stone show through only around the starting city.
            tx, ty = places['Tyr'][:2]
            grey = {17: 17, 96: 17, 84: 17, 85: 17, 86: 19, 87: 20, 89: 22,
                    90: 23, 146: 26, 147: 25, 152: 28, 132: 21, 130: 22,
                    69: 17, 53: 19, 54: 21, 55: 22, 43: 24}
            for j in range(h):
                for i in range(w):
                    radius = hypot(i-tx, 1.4*(j-ty))
                    if radius > 35 + 3*sin(i*.3) + 4*cos(j*.2) + r.randint(-3, 3):
                        p[i, j] = grey.get(p[i, j], p[i, j])


def skimmer(im):
    """A bone-rigged silt skimmer silhouetted against a striped setting sun."""
    w, h = im.size
    d = ImageDraw.Draw(im)
    x, y = w - 43, h - 36
    r = Random(40)
    rad = 18 if w == 320 else 30
    for i in range(-rad, rad):
        j = i + rad
        a = round((rad*rad-i*i)**.5)
        if i > 0 and i % 4 == 0:
            continue
        color = [67, 185, 183, 142, 140, 138, 132, 85][j*4//rad]
        d.line((x-a, y-rad+9+i, x+a, y-rad+9+i), color)
    for i in range(18):
        u, v = x + r.randint(-43, 27), y + r.randint(-16, 11)
        d.line((u, v, u+r.randint(3, 20), v), r.choice([99, 100, 101, 102]))

    def shape(c, *coords):
        d.polygon([(x+u, y+v) for u, v in coords], c)

    shape(17, (-32, -8), (-24, -4), (-17, -4), (-14, -2), (7, -2),
          (17, -5), (23, -12), (21, -5), (14, 1), (0, 4), (-21, 2))
    shape(85, (-25, -3), (-9, 0), (12, -1), (1, 2), (-17, 1))
    mast = -30 if w == 320 else -35
    d.line((x-4, y+mast, x-2, y-1), 17, 2)
    d.line((x-3, y+mast+3, x-25, y-3), 17)
    d.line((x-3, y+mast+2, x+17, y-5), 17)
    shape(17, (-6, -27), (-6, -8), (-24, -6), (-16, -14))
    shape(17, (-1, mast+5), (2, -9), (15, -7), (9, -14), (6, -21))
    shape(84, (-7, -22), (-7, -10), (-20, -8), (-14, -13))
    shape(84, (1, -23), (3, -11), (11, -9), (6, -15))
    shape(17, (-5, mast), (-12, mast), (-20, mast+3), (-13, mast+2), (-5, mast+3))
    for i in range(5):
        u = x - 22 + i*7
        d.line((u, y, u-6, y+6), 17)
        d.line((u-9, y+6, u-5, y+6), 17)
    for i in range(12):
        u, v = x+r.randint(-39, 21), y+r.randint(7, 12)
        d.line((u, v, u+r.randint(4, 19), v), r.choice([97, 102, 104]))
