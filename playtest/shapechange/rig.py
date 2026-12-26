"""The pen the change into a beast is drawn with (make.py): canvases whose pixels say where their colour comes from,
so that what is written down holds none of the games' own drawing.

A pixel is -1 (nothing), a colour of Shattered Lands' palette (0-255), a step of the druid's cloth or hair (CLOTH + step,
HAIR + step), a colour of Wake of the Ravager's (WAKE + it, for its own beast), or a pixel of the beast's own picture
(piece, with IN_CLOTH in the druid's cloth by its light).
"""
import json
import math
import random

import numpy as np
from dsloader.shapeanim import CLOTH, GREEN as CAPE, HAIR, WAKE, marked, ragged

W, H = 104, 93  # (Wake's drake is longer: canvas)
FY = 90  # the first row under the feet; W // 2 is the column they stand on
FX = W // 2
PIECE, IN_CLOTH = 1 << 24, 1 << 20

# Ramps, dark to light: hide, shell, and the dust in front and behind
HIDE = [129, 203, 179, 180, 181, 182, 183, 168, 170]
SHELL = [254, 208, 209, 209, 210, 210, 211, 213, 213, 214, 215]
DUST = [59, 60, 61, 199, 62, 63]
DUST_BEHIND = [58, 59, 60, 60, 61, 199]
GREEN = [CLOTH + step for step in range(len(CAPE))]
GREEN_RIBS = (CLOTH, CLOTH + 1)


def canvas(wide):
    """The width of the pictures drawn from here on."""
    global W
    W = wide


def blank():
    return -np.ones((H, W), int)


def piece(rows, bank, frame):
    """A frame of the beast's own picture (BANK 0 its walking one, 1 its fighting one) as pixels that name their place."""
    wide = max(len(r) for r in rows)
    out = -np.ones((len(rows), wide), int)
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v is not None:
                out[j, i] = PIECE | bank << 19 | frame << 14 | j << 7 | i
    return out


def place(pixel):
    """(bank, frame, y, x) of a beast's PIXEL."""
    return pixel >> 19 & 1, pixel >> 14 & 31, pixel >> 7 & 127, pixel & 127


def put(c, a, x, y, mask=None):
    for j in range(a.shape[0]):
        for i in range(a.shape[1]):
            v = a[j, i]
            if v >= 0 and (mask is None or mask(i, j)) and 0 <= y + j < H and 0 <= x + i < W:
                c[y + j, x + i] = v


def pset(c, x, y, v):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        c[y, x] = v


def line(c, p, q, v, w=1):
    n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]))) + 1
    for i in range(n + 1):
        x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        for k in range(w):
            pset(c, x, y + k, v)


def shade(ramp, v):
    """The step of RAMP for a light V (0 dark, 1 lit)."""
    return ramp[int(min(len(ramp) - 1, max(0, round(v * (len(ramp) - 1)))))]


def noise(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) % 997 / 997


def spline(pts, n=140):
    """N points of a smooth line through PTS, the way along it and how far each is from its start."""
    ends = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ends) - 2):
        a, b, c, d = (np.array(ends[i + k], float) for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, max(4, n // (len(pts) - 1)), endpoint=False):
            out.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    s = np.array(out + [np.array(pts[-1], float)])
    along = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s, axis=0).T))])
    way = np.gradient(s, axis=0)
    return s, way / np.maximum(np.hypot(way[:, 0], way[:, 1])[:, None], 1e-6), along


def tube(c, pts, r, ramp, seg=0, light=(-.45, -.9), bias=0, phase=0, ramp_at=None, tex=0):
    """A round limb along PTS, R(0 to 1) thick; SEG: ringed as a scorpion's tail; TEX: scales."""
    s, _, along = spline(pts)
    size = np.array([r(t) for t in along / along[-1]])
    m = int(size.max()) + 2
    for y in range(max(0, int(s[:, 1].min()) - m), min(H, int(s[:, 1].max()) + m + 1)):
        for x in range(max(0, int(s[:, 0].min()) - m), min(W, int(s[:, 0].max()) + m + 1)):
            out = np.hypot(s[:, 0] - x, s[:, 1] - y) - size
            k = int(out.argmin())
            if out[k] > 0:
                continue
            lit = ((np.array([x, y]) - s[k]) @ np.array(light)) / max(size[k], .8)
            v = .52 + .40 * lit
            if seg:
                q = ((along[k] + phase) % seg) / seg
                v += .22 * math.sin(q * math.pi) - .10
                if q < 1 / seg:
                    v -= .28
            if tex:
                v += tex * (noise(x, y) - .5) * 2 * (1 - .5 * abs(lit))
            c[y, x] = shade(ramp_at(along[k] / along[-1]) if ramp_at else ramp, v + bias)


def spines(c, pts, r, cols, every=4, side=1, t0=0, t1=1):
    s, way, along = spline(pts)
    q = every / 2
    while q < along[-1] * t1:
        if q >= along[-1] * t0:
            k = int(np.searchsorted(along, q))
            n = np.array([way[k][1], -way[k][0]]) * side
            e = s[k] + n * (r(along[k] / along[-1]) - .1)
            pset(c, e[0], e[1], cols[0])
            pset(c, e[0] + n[0] - way[k][0] * .8, e[1] + n[1] - way[k][1] * .8, cols[1])
        q += every


def inside(x, y, poly):
    r, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            r = not r
        j = i
    return r


def _from_line(x, y, p, q):
    px, py = q[0] - p[0], q[1] - p[1]
    t = max(0, min(1, ((x - p[0]) * px + (y - p[1]) * py) / (px * px + py * py or 1)))
    return math.hypot(x - p[0] - t * px, y - p[1] - t * py)


def _curve(a, b, pull, n=7):
    m = ((a[0] + b[0]) / 2 + pull[0], (a[1] + b[1]) / 2 + pull[1])
    return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * b[1]) for t in np.linspace(0, 1, n)]


def wing(c, shoulder, wrist, tips, ramp, ribs, dark=0, sag=.25, ramp_at=None, elbow=None):
    """An arm from SHOULDER to WRIST, a rib to each of TIPS (the leading one first), the web sagging between."""
    pts = list(tips) + [shoulder]
    size = max(math.hypot(t[0] - wrist[0], t[1] - wrist[1]) for t in tips)
    for a, b in zip(pts, pts[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        poly = [wrist] + _curve(a, b, ((wrist[0] - mx) * sag * 2, (wrist[1] - my) * sag * 2))
        xs, ys = zip(*poly)
        for y in range(int(min(ys)), int(max(ys)) + 2):
            for x in range(int(min(xs)), int(max(xs)) + 2):
                if not (0 <= x < W and 0 <= y < H) or not inside(x + .01, y + .01, poly):
                    continue
                e = min(_from_line(x, y, wrist, a), _from_line(x, y, wrist, b))
                far = math.hypot(x - wrist[0], y - wrist[1]) / size
                wide = max(2.2, math.hypot(a[0] - b[0], a[1] - b[1]) * .42 * max(.25, far))
                v = .10 + .52 * min(1, far * 1.05) * min(1, .35 + e / wide) + .22 * min(1, e / wide) - dark
                c[y, x] = shade(ramp_at(x, y) if ramp_at else ramp, v)
    for k, t in enumerate(tips):
        line(c, wrist, t, ribs[0 if k else 1])
    if elbow is None:
        line(c, shoulder, wrist, ribs[1], 2)
    else:
        for a, b in ((shoulder, elbow), (elbow, wrist)):
            line(c, a, b, ribs[1])
            line(c, (a[0] + 1, a[1]), (b[0] + 1, b[1]), ribs[0])
    pset(c, wrist[0] + 1, wrist[1] - 1, ribs[1])
    pset(c, wrist[0] + 1, wrist[1] - 2, ribs[0])


def blob(c, x, y, r, ramp, flat=.7):
    for j in range(-int(r) - 1, int(r) + 2):
        for i in range(-int(r) - 1, int(r) + 2):
            if (i / r) ** 2 + (j / (r * flat)) ** 2 <= 1.0:
                pset(c, x + i, y + j, shade(ramp, .55 - .4 * j / (r * flat) - .15 * i / r))


def coil(behind, front, cx, base, h, r0, r1, turns, phase, thick=5, seed=1, gaps=.0, depth=.34, wob=1.2):
    """A band of blown sand winding up: its far half BEHIND, its near half in FRONT; streaked along its run, ragged at
    its ends."""
    rnd = random.Random(seed)
    n = int(turns * 420)
    off = [rnd.random() * 6.28 for _ in range(12)]
    for i in range(n + 1):
        t = i / n
        a = phase + t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t + wob * math.sin(a * 1.7 + seed)
        x, y = cx + r * math.cos(a), base - h * t + r * depth * math.sin(a)
        near = math.sin(a) > -.1
        body = min(1, t * turns * 2.2, (1 - t) * turns * 1.7)
        k = max(1, int(round(thick * (.35 + .65 * body) * (1 if near else .75))))
        for j in range(k):
            q = 1 - (j + .5) / k
            streak = math.sin(a * (3.1 + j % 3) + off[j % 12])
            if body < .75 and noise(int(x), int(y), seed) > .35 + body:
                continue
            if (j == 0 or j == k - 1) and streak > .45 - gaps:
                continue  # (a ragged edge)
            if gaps and math.sin(a * 5.3 + off[1]) + .35 * streak > 1.25 - gaps:
                continue
            v = (.04 if near else .0) + .92 * q + .16 * streak + (.06 if math.cos(a) < 0 else -.10)
            pset(front if near else behind, x, y + j - k / 2, shade(DUST if near else DUST_BEHIND, v))


def grains(c, cx, base, h, r0, r1, n, seed, depth=.34):
    rnd = random.Random(seed)
    for _ in range(n):
        t, a = rnd.random(), rnd.random() * 2 * math.pi
        r = (r0 + (r1 - r0) * t) * (1 + .35 * rnd.random())
        x, y = cx + r * math.cos(a), base - h * t + r * depth * math.sin(a)
        step = rnd.randrange(1, len(DUST))
        pset(c, x, y, DUST[step])
        if rnd.random() < .4:
            pset(c, x - 1 if math.sin(a) > 0 else x + 1, y + (rnd.random() < .4), DUST[max(0, step - 1)])


def ring(behind, front, cx, base, r, seed, n=14, size=2.2, depth=.30, lift=0):
    """Puffs of dust round the feet."""
    rnd = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * (i + rnd.random() * .6) / n
        x, y = cx + r * math.cos(a), base + r * depth * math.sin(a) - lift * rnd.random()
        near = math.sin(a) > 0
        blob(front if near else behind, x, y, size * (.6 + .6 * rnd.random()), DUST if near else DUST_BEHIND)


def mark(c, kind, colour, among):
    """Spots or stripes of COLOUR on what is drawn in one of AMONG's."""
    for y, x in zip(*np.nonzero(np.isin(c, among))):
        if marked(kind, int(x), int(y)):
            c[y, x] = colour


def over(*layers):
    c = blank()
    for layer in layers:
        c = np.where(layer >= 0, layer, c)
    return c


class Frame:
    """One picture of the change: what is behind the druid, the druid, and what is in front. Drawn on BACK, MIDDLE and
    FRONT; the druid (its own drawing is only named here) goes over what MIDDLE holds when it is asked for."""

    def __init__(self):
        self.back, self.middle, self.front = blank(), blank(), blank()
        self.under, self.druid = blank(), None

    def stand(self, bank, frame, middle, bottom=FY, **rules):
        """The druid's own FRAME of BANK (0 walking, 1 fighting), its bottom edge's MIDDLE there. DROP: boxes (x0, y0,
        x1, y1) left out. TURNED (ramp, y, light): below Y (a human man's: shapeanim.TALL) in RAMP by its own light, LIGHT the ramp's last step."""
        self.under, self.middle = self.middle, blank()
        self.druid = dict(bank=bank, frame=frame, middle=middle, bottom=bottom, **rules)

    def dust(self, *args, **kw):
        coil(self.back, self.front, *args, **kw)

    def puffs(self, *args, **kw):
        ring(self.back, self.front, *args, **kw)

    def grains(self, *args, **kw):
        grains(self.front, *args, **kw)

    def written(self):
        out = {"behind": runs(over(self.back, self.under)), "front": runs(over(self.middle, self.front))}
        return dict(out, druid=self.druid) if self.druid else out


def runs(c):
    """A canvas as rows of runs: [y, x, colours] of drawn pixels, [y, x, count, bank, frame, y, x, in cloth] of the
    beast's."""
    out = []
    for y in range(H):
        x = 0
        while x < W:
            v = int(c[y, x])
            n = 1
            if v >= PIECE:
                while x + n < W and int(c[y, x + n]) == v + n:
                    n += 1
                out.append([y, x, n, *place(v), int(bool(v & IN_CLOTH))])
            elif v >= 0:
                while x + n < W and 0 <= c[y, x + n] < PIECE:
                    n += 1
                out.append([y, x, [int(p) for p in c[y, x:x + n]]])
            x += n
    return out


def written(frames, cloth_light=170, **more):
    return json.dumps({"size": [W, H], "foot": [W // 2, FY], "cloth_light": cloth_light, "frames": [frame.written() for frame in frames], **more},
                      separators=(",", ":"))
