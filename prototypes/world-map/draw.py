"""The world map's drawing, "the land from above": makes the pictures in obsidian-edition/art/world-map/.

    python3 draw.py SL_FOLDER WAKE_FOLDER

Needs Pillow and numpy, which players don't have: the Loader (dsloader/worldmapart.py) reads the finished
pictures. Everything here is our own drawing; the games' folders give the colours it may use and the width of
their type, never a picture. Each sheet and size has four pictures and its part of places.json:

    land    the ground with no place on it              marks   the same with every place and road
    items   which place (from 1), place's shadow (from 51) or road (from 101) a point of marks belongs to, 0 none
    owner   which place's land a point is, 0 nobody's

and each size two of the dark dust where the party has not been: how ragged its edge is, and its light and shade.
"""
import math
import random
import sys
from contextlib import contextmanager
from pathlib import Path
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SL, WAKE = map(Path, sys.argv[1:3])
MOD = Path(__file__).resolve().parents[2] / "obsidian-edition"
OUT = MOD / "art" / "world-map"
sys.path.insert(0, str(MOD))
from dsloader import art, calendarboard as board, worldmapart  # noqa: E402


def old(x, y):
    """A mainland point of the first sample's sheet, spread out a little for the names."""
    return (x - 27) * 1.08 + 20, min((y - 24) * 1.17 + 12, 150)


# ---- the two sheets, in units of a 304 x 164 map -------------------------------------------------------------
# name: x, y, kind (None: open land, with a name alone), ground
LANDS = {
    "Draj": (108, 149, "city", "city"), "Fields": (108, 125, "field", "scrub"), "Wagon Train": (150, 121, "camp", "red"),
    "White Sands": (110, 101, None, "white"), "Red Sands": (150, 99, None, "red"), "Salt Flats": (75, 101, None, "salt"),
    "Cedrilte": (24, 97, "village", "rock"), "Lava Fields": (56, 124, None, "lava"), "Undermountain": (27, 69, "cave", "brown"),
    "Castle": (24, 45, "castle", "brown"), "Salt Oasis": (77, 79, "oasis", "salt"), "Hot Springs": (75, 55, "oasis", "salt"),
    "Teaquetzl": (111, 78, "village", "white"), "Messenger Route": (111, 55, None, "white"), "Sand Oasis": (150, 78, "oasis", "white"),
    "Elven Pens": (149, 55, "camp", "white"), "Elven Caravan": (148, 32, "camp", "white"), "Gedron": (68, 33, "village", "cliff"),
    "Prison Camp": (66, 12, "camp", "cliff"), "Silt Sea": (116, 12, "ruin", "cliff"), "Ssurran Camp": (108, 33, "camp", "cliff"),
    "Ssurran Ruins": (183, 104, "ruin", "rock"), "Wyrm Temple": (186, 79, "cave", "white"), "Far Sands": (182, 53, None, "white"),
    "Cliff": (212, 48, "cave", "cliff"),
    "Merchants' Isle": (228, 20, "village", "isle"), "Ssurran Isle": (276, 22, "camp", "isle"), "Druid's Isle": (248, 66, "oasis", "green"),
    "Giants' Isle": (281, 94, "village", "isle"), "Black Ruins": (234, 122, "ruin", "dark"),
}
ISLES = ("Merchants' Isle", "Ssurran Isle", "Druid's Isle", "Giants' Isle", "Black Ruins")
WAYS = [("Draj", "Fields"), ("Fields", "White Sands"), ("Fields", "Wagon Train"), ("Wagon Train", "Red Sands"),
        ("White Sands", "Teaquetzl"), ("White Sands", "Salt Flats"), ("White Sands", "Red Sands"), ("Salt Flats", "Cedrilte"),
        ("Salt Flats", "Salt Oasis"), ("Cedrilte", "Undermountain"), ("Undermountain", "Castle"), ("Salt Oasis", "Hot Springs"),
        ("Hot Springs", "Gedron"), ("Hot Springs", "Messenger Route"), ("Messenger Route", "Ssurran Camp"),
        ("Messenger Route", "Elven Pens"), ("Gedron", "Prison Camp"), ("Gedron", "Ssurran Camp"), ("Elven Pens", "Elven Caravan"),
        ("Elven Pens", "Sand Oasis"), ("Sand Oasis", "Red Sands"), ("Red Sands", "Ssurran Ruins"), ("Ssurran Ruins", "Wyrm Temple"),
        ("Elven Pens", "Far Sands"), ("Far Sands", "Cliff"), ("Merchants' Isle", "Ssurran Isle"), ("Merchants' Isle", "Druid's Isle"),
        ("Druid's Isle", "Black Ruins")]


def at(px, py):
    """A place read off the 1991 box's region map (3 of these units to a mile), on our sheet."""
    return (px - 130) * .247 + 1, (py - 10) * .27 + 1


REGION = {
    "Tyr": (*at(370, 333), "city", "city"), "Urik": (*at(603, 160), "town", "city"), "Raam": (*at(864, 187), "town", "city"),
    "Draj": (*at(1070, 120), "town", "city"), "Nibenay": (*at(798, 407), "town", "city"), "Gulg": (*at(720, 464), "town", "city"),
    "Humbleton": (32, 112, "village", None), "El's Temple": (21, 80, "ruin", None), "Mines": (41, 70, "cave", None),
    "Volcano": (62, 42, "volcano", None), "Jann Oasis": (*at(1118, 384), "oasis", None), "Giants' Isles": (281, 103, "village", None),
}
# (the Jann: east of Tyr at the edge of the silt, GPL 40 and 41, and far closer to Ur Draxa than Tyr, the clue book's p. 67. Ur Draxa
# is some 540 miles east of Tyr by the 1992 map, so this is the shore's easternmost point on the way there)
SPOTS = {"isles": at(1128, 66)}  # where the flag stands with no place's picture there: the Grey Isles, off Draj
MOUNTAINS = [([(112, 6), (100, 20), (82, 34), (66, 54), (56, 72), (45, 95), (40, 118), (32, 138), (24, 160)], 46, 10),
             ([(192, 46), (204, 40), (208, 34)], 5, 5), ([(182, 112), (190, 104), (200, 98)], 7, 5), ([(124, 122), (120, 134)], 4, 4),
             ([(196, 14), (208, 8)], 3, 4)]
FOREST = [(0, 170), (0, 112), (12, 92), (10, 78), (30, 58), (50, 30), (68, 16), (76, 0), (106, 0), (92, 18), (74, 34), (58, 54),
          (46, 72), (38, 96), (34, 118), (26, 140), (18, 170)]


def sheets():
    x, y = zip(*[old(*p) for p in ((8, 12), (40, 15), (76, 11), (112, 14), (128, 27), (152, 38), (178, 40), (206, 43), (213, 55), (207, 70),
                                   (190, 76), (196, 90), (188, 104), (180, 116), (160, 126), (158, 138), (138, 152))])
    coast = [(px - 8 if px > 180 else px, py - 9 if py < 30 else py) for px, py in zip(x, y)]
    lands = [coast + [(138, 172), (320, 172), (320, -9), (-9, -9), (-9, 2)]]
    near = [at(*p) for p in ((1330, 20), (1262, 70), (1238, 100), (1204, 142), (1120, 168), (1040, 184), (980, 206), (880, 224), (780, 222),
                             (770, 236), (850, 268), (960, 304), (1080, 326), (1150, 352), (1160, 400), (1090, 440), (1010, 470),
                             (1130, 520), (1110, 570), (980, 640))]
    basin = [at(*p) for p in ((1040, 70), (1090, 34), (1160, 28), (1202, 50), (1190, 92), (1140, 98), (1096, 90))]
    fork = [at(*p) for p in ((512, 500), (536, 492), (580, 530), (650, 585), (700, 640), (640, 660), (560, 590))]
    return lands, [near + [(200, 172), (320, 172), (320, -9), (300, -9)], basin, fork]


def ring(x, y, rx, ry, rng, n=13):
    return [(x + rx * math.cos(a * math.tau / n) * rng.uniform(.82, 1.12), y + ry * math.sin(a * math.tau / n) * rng.uniform(.82, 1.12))
            for a in range(n)]


def noise(shape, size, seed):
    """Smooth random hills, 0 to 1."""
    h, w = shape
    rng, total = np.random.default_rng(seed), np.zeros(shape)
    for k, weight in ((1, 1), (2, .5), (4, .25)):
        s = max(2, size // k)
        small = Image.fromarray((rng.random((h // s + 3, w // s + 3)) * 255).astype(np.uint8))
        total += np.asarray(small.resize(((w // s + 3) * s, (h // s + 3) * s), Image.BICUBIC))[:h, :w] / 255 * weight
    return (total - total.min()) / (total.max() - total.min())


class Look:
    """One picture: the sheet's shapes laid on a board of its size, then drawn by a style."""

    def __init__(self, game, sheet, wide):
        self.game, self.sheet, self.wide = game, sheet, wide
        folder = SL if game == "sl" else WAKE
        self.type = board.background(str(folder), wide)[1]
        pal = np.array(art.palette_colours(art.read_gff((folder / "RESOURCE.GFF").read_bytes())["PAL ", 1000])[:256], int)
        self.pal = pal[[i for i, c in enumerate(pal) if tuple(c) not in ((255, 0, 255), (255, 85, 255)) and not 240 <= i < 248]]
        self.w, self.h = worldmapart.SIZES[wide]
        self.sx, self.sy = self.w / 304, self.h / 164
        self.small = worldmapart.small_type()
        self.rng = random.Random(5)
        self.places = {k: (*self.t(v[0], v[1]), *v[2:]) for k, v in (LANDS if sheet == "lands" else REGION).items()
                       if game == "wake" or sheet == "lands" or v[2] == "town" or k == "Tyr"}
        self.shaded = set()
        self.shapes()

    def t(self, x, y):
        return x * self.sx, y * self.sy

    def line(self, points, wobble=1.4, step=5, closed=True):
        rng, out = self.rng, []
        points = [self.t(*p) for p in points]
        chain = points + points[:1] if closed else points
        for (x0, y0), (x1, y1) in zip(chain, chain[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            for i in range(n):
                k = wobble if i else 0
                out.append((x0 + (x1 - x0) * i / n + rng.uniform(-k, k), y0 + (y1 - y0) * i / n + rng.uniform(-k, k)))
        return out if closed else out + [chain[-1]]

    def fill(self, *polygons, holes=()):
        m = Image.new("L", (self.w, self.h))
        d = ImageDraw.Draw(m)
        for p in polygons:
            d.polygon(p, fill=255)
        for p in holes:
            d.polygon(p, fill=0)
        return np.asarray(m) > 0

    def shapes(self):
        lands, tablelands = sheets()
        shape = (self.h, self.w)
        yy, xx = np.mgrid[:self.h, :self.w]
        if self.sheet == "lands":
            seas = [self.line(p, 2) for p in lands]
            self.isles = {k: self.line(ring(LANDS[k][0], LANDS[k][1], 21, 11, self.rng), 1) for k in ISLES}
            holes = [self.isles[k] for k in ISLES]
            self.forest, self.mounts = np.zeros(shape, bool), []
            spots = [((4, 40), (10, 66), 5), ((34, 54), (40, 68), 3), ((186, 66), (194, 74), 3), ((184, 88), (180, 92), 2), ((70, 20), (80, 22), 2),
                     ((110, 42), (114, 46), 2), ((148, 66), (152, 68), 2), ((74, 66), (78, 68), 2), ((112, 90), (114, 92), 2), ((146, 114), (152, 116), 2)]
            chains = [([a, b], n, 5) for a, b, n in spots]
        else:
            seas = [self.line(p, 1.4) for p in tablelands]
            round_isles = [(*at(1128, 66), 9, 3.6), (252, 52, 8, 4), (262, 74, 5, 3), (281, 103, 15, 9), (244, 122, 7, 4)]
            self.isles = {i: self.line(ring(*p, self.rng, 9), .8) for i, p in enumerate(round_isles)}
            holes = list(self.isles.values())
            self.forest = self.fill(self.line(FOREST, 2.4))
            chains = MOUNTAINS
        self.sea, self.isle = self.fill(*seas, holes=holes), self.fill(*holes)
        self.mounts = []
        for chain, n, spread in chains:
            for _ in range(int(n * (1.7 if self.wide else 1))):
                u = self.rng.uniform(0, len(chain) - 1.001)
                (x0, y0), (x1, y1) = chain[int(u)], chain[int(u) + 1]
                x, y = self.t(x0 + (x1 - x0) * (u % 1) + self.rng.gauss(0, spread / 2), y0 + (y1 - y0) * (u % 1) + self.rng.gauss(0, spread / 3))
                h = self.rng.randint(6, 10)
                if 8 < x < self.w - 8 and h + 2 < y < self.h - 3 and all(
                        abs(x - p[0]) > 13 or not -8 < y - p[1] < 17 for p in self.places.values() if p[2]):
                    self.mounts.append((round(x), round(y), h))
        self.mounts.sort(key=lambda m: m[1])
        # whose ground each point is, and how surely it has been seen
        names = list(self.places)
        rough = (noise(shape, 14, 8) - .5) * 13, (noise(shape, 14, 9) - .5) * 13
        far = np.stack([np.hypot((xx + rough[0] - self.places[k][0]) / self.sx, (yy + rough[1] - self.places[k][1]) / self.sy * 1.5) for k in names])
        self.owner, self.reach = far.argmin(0), far.min(0)
        self.names = names
        self.near_enough = self.reach < (25 if self.sheet == "lands" else 30)
        ways = WAYS if self.sheet == "lands" else []
        self.roads = [[self.places[a][:2], self.places[b][:2]] for a, b in ways]
        if self.sheet == "lands":
            self.roads.append([self.t(*p) for p in ((92, 151), (70, 147), (44, 153), (0, 149))])
        else:
            town = {k: (v[0], v[1]) for k, v in REGION.items()} | {"SS": at(595, 355)}
            # (the 1991 map's road on south to Altaruk is left out: neither game goes there)
            for road in ([("Tyr"), at(430, 385), at(480, 380), "SS"], ["SS", at(610, 260), at(640, 215), "Urik"], ["SS", at(690, 280), "Raam"],
                         ["Urik", at(660, 145), at(760, 165), "Raam"], ["Raam", at(960, 190), at(1020, 160), "Draj"],
                         ["Draj", at(1160, 143), at(1220, 100), at(1290, 20)], ["Raam", at(760, 228), at(780, 330), "Nibenay"]):
                self.roads.append([self.t(*(town[p] if isinstance(p, str) else p)) for p in road])

    # colours
    def near(self, *rgb):
        return tuple(int(v) for v in self.pal[((self.pal - rgb) ** 2 * (3, 4, 2)).sum(1).argmin()])

    def match(self, px):
        """Every point in one of the game's own colours."""
        key = np.clip(px, 0, 255).astype(np.uint8) >> 2
        flat, back = np.unique(key.reshape(-1, 3), axis=0, return_inverse=True)
        best = ((flat[:, None].astype(int) * 4 + 2 - self.pal[None]) ** 2 * (3, 4, 2)).sum(2).argmin(1)
        return self.pal[best][back.reshape(-1)].reshape(px.shape).astype(np.uint8)

    def block(self, text, big=False):
        """The words as a mask, as the Loader sets them."""
        points, w, h = worldmapart.name_block(text.split("/"), big, self.type, self.small)
        out = np.zeros((h, w), bool)
        for x, y in points:
            out[y, x] = True
        return out

    def place_names(self, sizes, blocked, busy, big):
        """A spot for every name, clear of each picture, each other name and the panels."""
        names, options = [], {}
        icons = {}
        for k in self.places:
            x, y, kind = self.places[k][:3]
            w, h, up = sizes.get(k) or sizes[kind]
            icons[k] = (round(x) - w // 2, round(y) - up, round(x) - w // 2 + w, round(y) - up + h) if kind else (round(x), round(y), round(x), round(y))
        fixed = [b for k, b in icons.items() if self.places[k][2]] + list(blocked)
        centre = {k: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for k, b in icons.items()}
        for k in self.places:
            l, u, r, b = icons[k]
            found = []
            for text in dict.fromkeys((k, k.replace(" ", "/", 1))):
                m = self.block(text, big)
                h, w = m.shape
                cx, cy = centre[k]
                spots = [(cx - w / 2 + s, b + 2 + g, abs(s) * .5 + g * 1.5) for s in range(-18, 19, 2) for g in (0, 1, 2)]
                spots += [(cx - w / 2 + s, u - h - 2 - g, 3 + abs(s) * .5 + g * 1.5) for s in range(-18, 19, 2) for g in (0, 1, 2)]
                spots += [(r + 3 + g, cy - h / 2 + s, 2 + abs(s) + g * 1.5) for s in range(-7, 8) for g in (0, 1, 2)]
                spots += [(l - w - 3 - g, cy - h / 2 + s, 4 + abs(s) + g * 1.5) for s in range(-7, 8) for g in (0, 1, 2)]
                if not self.places[k][2]:
                    spots += [(cx - w / 2 + s, cy - h / 2 + g, abs(s) * .4 + abs(g) * .4 - 4) for s in range(-16, 17, 2) for g in range(-12, 13, 2)]
                for x, y, cost in spots:
                    x, y = round(x), round(y)
                    rect = (x - 2, y - 2, x + w + 2, y + h + 2)
                    if x < 4 or y < 4 or x + w > self.w - 4 or y + h > self.h - 4 or any(self.meet(rect, f) for f in fixed):
                        continue
                    mid = x + w / 2, y + h / 2
                    own = math.hypot(mid[0] - cx, (mid[1] - cy) * 1.4)
                    if any(math.hypot(mid[0] - c[0], (mid[1] - c[1]) * 1.4) < own - 1 for o, c in centre.items() if o != k):
                        cost += 30
                    gap = min([max(b[0] - rect[2], rect[0] - b[2], 0) + max(b[1] - rect[3], rect[1] - b[3], 0)
                               for o, b in icons.items() if o != k and self.places[o][2]], default=99)
                    mine = max(l - rect[2], rect[0] - r, 0) + max(u - rect[3], rect[1] - b, 0)
                    cost += max(0, min(mine + 5, 7) - gap) * 1.6
                    cost += busy[y:y + h, x:x + w].mean() * 14 + (1.5 if "/" in text else 0)
                    found.append((cost, x, y, (x - 4, y - 2, x + w + 4, y + h + 1), text, big))
            options[k] = sorted(found, key=lambda f: f[0])[:260]
            names.append(k)
        rng, best = random.Random(1), None
        order = sorted(names, key=lambda k: len(options[k]))
        table = {k: (np.array([f[3] for f in options[k]]).reshape(-1, 4), np.array([f[0] for f in options[k]])) for k in names}
        for turn in range(4000):
            taken, put, total, lost = np.zeros((0, 4)), {}, 0, []
            for k in order:
                r, cost = table[k]
                wide = (r[:, None, 0] < taken[None, :, 2]) & (taken[None, :, 0] < r[:, None, 2])
                gap = np.maximum(taken[None, :, 1] - r[:, None, 3], r[:, None, 1] - taken[None, :, 3])
                hit = (wide & (gap < 0)).any(1)
                cost = cost + (wide * np.clip(5 - gap, 0, 5)).sum(1) * 2 + hit * 1e6
                i = int(cost.argmin()) if len(cost) else -1
                if i >= 0 and not hit[i]:
                    taken = np.vstack([taken, r[i]])
                    put[k] = options[k][i]
                    total += cost[i]
                else:
                    lost.append(k)
            score = len(lost) * 1000 + total
            if best is None or score < best[0]:
                best, keep = (score, put, lost), list(order)
            order = lost + [k for k in keep if k not in lost]
            for _ in range(rng.randint(1, 4)):
                i, j = rng.randrange(len(order)), rng.randrange(len(order))
                order[i], order[j] = order[j], order[i]
        print(self.game, self.sheet, "wide" if self.wide else "", "names:", len(best[1]), "of", len(names), "left out:", best[2])
        rects = [f[3] for f in best[1].values()]
        assert not any(self.meet(a, b) for i, a in enumerate(rects) for b in rects[:i])
        assert not any(self.meet((a[0] + 2, a[1], a[2] - 2, a[3]), b) for a in rects for b in fixed)
        return {k: (f[1], f[2], f[4], f[5]) for k, f in best[1].items()}

    @staticmethod
    def meet(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def dab(self, px, x, y, mask, colour):
        ys, xs = np.nonzero(mask)
        ok = (ys + y >= 0) & (ys + y < px.shape[0]) & (xs + x >= 0) & (xs + x < px.shape[1])
        px[ys[ok] + y, xs[ok] + x] = colour

    # ---- 3. the land itself, from the games' own areas ---------------------------------------------------------
    # What stands for each place: a few points drawn by hand.
    LETTERS = {"k": (28, 12, 16), "Y": (252, 200, 96), "y": (200, 136, 60), "C": (252, 232, 212), "c": (232, 200, 180), "t": (196, 144, 112),
               "R": (232, 72, 48), "r": (144, 32, 0), "B": (176, 104, 44), "b": (108, 52, 20), "G": (0, 148, 0), "g": (0, 84, 20),
               "V": (160, 128, 140), "v": (92, 60, 68), "P": (128, 96, 104), "S": (208, 208, 212), "s": (124, 124, 148), "z": (72, 72, 96),
               "A": (156, 212, 224), "a": (36, 140, 176), "O": (252, 156, 44), "o": (208, 84, 20), "W": (252, 252, 252), "m": (72, 28, 32), "L": (160, 196, 60),
               "e": (176, 160, 136), "q": (120, 100, 84), "n": (64, 48, 44), "h": (150, 80, 216), "H": (230, 190, 255)}
    DRAWN = {
        "wagons": ("..CCCCC........", ".CWcWcWC..CCCC.", ".CWcWcWC.CWcWcC", ".CctctcC.CctctC", "yBBBBBBBybBBBBB", ".bbbbbbb..bbbbb", ".YyY.YyY.YyY.Yy", ".yky.yky.yky.yk", ".YyY.YyY.YyY.Yy"),
        "walls": (".....CCCCCC....", ".....cccccc.CC.", "CCCCCtkttkt.cc.", "cccccttkktt.tt.", "tkttktttttt.kt.", "ttkkttCCCCCCttC", "t.kk.tccccccccc", "C....CtkttttktC", "cCC.Cctttkktttc", "tttCttttkkkt.tt", "..ttt.t...tt.t."),
        "cave": ("....yy.....", "..yyBByy...", ".yBBBBBBy..", ".BBbkkbBBy.", "yBbkkkkbBBy", "BBkkkkkkbBB", "BbkkkkkkbbB", "bbkkkkkkbbb"),
        "castle": ("r....R....r", "V.V.RRR.V.V", "VVV.VVV.VVV", "VPV.VPV.VPV", "VPVVVVVVVPV", "VPVPVPVPVPV", "VPvPkkkPvPV", "vvvvkmkvvvv", "vvvvkmkvvvv"),
        "tents": ("...y.......", "..CyC...y..", "..CoC..CyC.", ".CoCoC.CoC.", ".CokoCCoCoC", "CCokoCCokoC", "CoCkCoCokoC", "....O......"),
        "red tents": (".RRRR......", "RRRRrr.....", "RRRrkrRRRR.", "RRrkkRRRRrr", ".....RRRrkr", ".RRRRRRrkkr", "RRRRrr.....", "RRRrkr.yOy.", "RRrkkr..o.."),
        "oasis": ("...n.y..y....", "..nnnPPn.y.y.", ".nPGGGGPnyYy.", ".PGGLGGGPn.y.", "yPGGGGLGGPn..", "YPPGGPPGGGPy.", "ynPGGGPGLGnY.", ".ynPPGGGGPny.", "..ynnPPPPn...", ".y..ynnnny..."),
        "mine": ("....SSSS.....", "..SSWWSSss...", ".SWSSsssSss..", ".SSskkkksss..", "SSskkkkkkszz.", "SsskkkkkkszSz", "sszkkkkkkzszz", "SszkkBBkkzSsz", "sszkBBBBkzszz", ".zz.BBBB..zz."),
        "tent violet": ("...y...", "..HhH..", ".HHhhh.", ".HHhhh.", "HHhkhhh", ".Hhkhh."), "tent pale": ("...W...", "..WWS..", ".WWWSS.", ".WWkSs.", "WWSkSss", ".AaaaA."),
        "tent red": ("...Y...", "..RRr..", ".RRYrr.", ".RRkrr.", "RRRkrrr", ".RRkrr."), "tent green": ("...y...", "..LLG..", ".LLLGG.", ".LLkGG.", "LLLkGGG", ".LGkGg."),
        "pool": ("...GGgg.....", ".gGgPPPGGg..", "GGPPAAPPPGg.", "gPPAAAaaPPGg", "GgPAaaaaPPgG", ".gGPPaaPPGg.", "..gGgGGgGg.."),
        "red tent": ("..RRR.", ".RRRrr", "RRRrrr", "rrrrr."), "tent": ("...y...", "..CyC..", "..CoC..", ".CoCoC.", ".CokoC.", "CCokoCC"),
        "pen": (".Y.Y.Y.", "Yy.y.yY", "y.bBb.y", "Yy.y.yY", ".y.y.y."),
        "skull": ("C.........C", "CC.......CC", ".CCcCCCcCC.", "..CCCCCCC..", "..CmmCmmC..", "..CrmCmrC..", "...CCkCC...", "..CkkkkkC..", "..CkCkCkC..", "sSScccccSSs"),
        "temple": ("....SSS....", "..SSSSSSS..", ".sssssssss.", ".S.S.k.S.S.", ".s.s.k.s.s.", ".s.s.k.s.s.", ".SSSSSSSSS.", "sssssssssss"),
        "door": (".yyyyyyyyy.", "yBBBBBBBBBy", "yBBBBBBBBBy", "bBSbkkkbSBb", "BbskkkkksbB", "bBskkkkksBb", "bbSkkkkkSbb", ".b.kkkkk.b."),
        "houses": ("VVVVV.VVVV.", "VccVV.VccV.", "PPkPP.PPkP.", "vvkvv.vvkv.", "....OO.....", "VVVV.o.VVVV", "VccV...VccV", "PkPP...PPkP", "vkvv...vvkv"),
        "farmhouses": ("..GGG..CCCC", ".GGgGG.tttt", ".GgGGg.tktt", "..ggg.CCCCC", "...b..ttttt", "CCCC..ttktt", "tttt..CCCC.", "tktt..tttt.", "......tktt."),
        "pens": ("..Y.Y.Y.Y..", ".YyyyyyyyY.", "Y.........Y", "y.bB..bB..y", "Y.b.b.b.b.Y", "y.........y", ".YyYyYyYyY.", "..y.y.y.y.."),
        "mill": (".BBBBB.", "BBBBBBB", "bBbBbBb", "sSskSsS", "zszkzsz"),
        "shrine": (".e.......e.", ".e.e...e.e.", ".q.e...e.q.", ".e.q.h.q.e.", ".e.ehHhe.e.", ".q.ehhhe.q.", ".SeeeeeeeS.", "eqqqqqqqqqe", "nnnnnnnnnnn"),
        "wagon": ("...CCCCCCC...", "..CcCcCcCcC..", ".y.G.O.R.A.y.", "yBBBBBBBBBBBy", ".BbBbBbBbBbB.", ".bbbbbbbbbbb.", ".yYy.....yYy.", "yYkYy...yYkYy", ".yYy.....yYy."),
        "springs": ("...cCCcc...", "..CRLLRRc..", ".cRLAAaLRc.", ".CLAAaaARLc", "tcRLaaARLct", "ttcRRLLRctt", ".tPctcctPt.", "..tPtPtPt.."),
        "marsh": ("...y..y....", ".y..PPPP.y.", "..PPLgPPP..", ".PgLGGgGGPy", "yPGGgGLGGgP", "PgGAGGGgGGP", "PPGGgGAGgPP", ".yPPPPPPP.y", "..y.y..y..."),
        "teepee": ("..y..", ".CoC.", ".CoC.", "CoCoC", "CokoC"),
        "hall": ("rRRRRRRRRRRr", "rRRRRRRRRRRr", "rRRRRRRRRRRr", "rrrrrrrrrrrr", "rmrrrrrrmrrr", "PVPVPVPVPVPV", "vPvPvkkvPvPv"),
        "lodge": ("rRRRRRr", "rRRRRRr", "rrrrrrr", "rrmrrrr", "PVPVPVP", "vPvkvPv"),
        "stall": ("RCR", "CRC", "b.b"), "stall blue": ("aCa", "CaC", "b.b"),
        "boat": ("...b...", "C..b..C", "BBCCCBB", ".bBBBb."), "pier": ("BbB", "bBb", "BbB", "bBb"),
        "column": ("SS", "Ss", "sz", "sz"), "statue": (".S.", "SsS", "Ssz", "sSz", "szz"),
        "ruin": ("SSSSSS", "Szzzzs", "S....s", "sz..zz"), "ruin low": ("SSSS.S", "zzzs.s", "...z.z"),
        "hamlet": ("....BBB.......", "...BBYBB......", "..BYBBBYB.BBB.", "...ccccc.BBYBB", "...ckkcc.BYBBB", ".AA......cccc.", "AaaAA....ckkc.", "aaaaaA........", ".aaaa........."),
    }
    MARKS = {
        "sl": {"Wagon Train": "wagons", "Cedrilte": "walls", "Undermountain": "cave", "Castle": "castle", "Teaquetzl": "houses", "Gedron": "farmhouses",
               "Prison Camp": "red tents", "Ssurran Camp": "tents", "Ssurran Ruins": "skull", "Wyrm Temple": "temple", "Cliff": "door", "Elven Pens": "pens",
               "Salt Oasis": "oasis", "Silt Sea": "shrine", "Lava Fields": None, "Hot Springs": "springs",
               "Sand Oasis": "marsh", "Elven Caravan": "wagon"},
        "wake": {"Mines": "mine", "El's Temple": "shrine", "Humbleton": "hamlet"},
    }
    # the plain grounds: the game's own colours for each, dark to light, and which of them is its middle
    PLAIN = {"sl": {"white": (((174, 141, 141), (186, 153, 153), (198, 165, 165), (214, 178, 178), (226, 190, 186), (238, 202, 202)), 2.7),
                    "red": (((129, 36, 12), (161, 24, 0), (190, 80, 40), (214, 64, 40), (222, 113, 56)), 2.1),
                    "orange": (((190, 80, 40), (206, 97, 48), (222, 113, 56), (238, 129, 68), (255, 145, 80)), 2.),
                    "salt": (((174, 141, 141), (198, 153, 145), (214, 178, 178), (226, 194, 161), (234, 202, 182), (255, 214, 178)), 3.2),
                    "ash": (((129, 97, 97), (161, 121, 133), (174, 141, 141), (198, 153, 145)), 1.4),
                    "rock": (((113, 85, 93), (133, 80, 89), (165, 113, 113), (174, 141, 141), (198, 153, 145)), 1.9),
                    "lava": (((36, 36, 48), (52, 52, 64), (72, 72, 84), (92, 92, 104)), 1.5),  # (cold rock, apart from the unseen land's burgundy)
                    "fire": (((214, 64, 40), (255, 145, 80), (255, 198, 97)), 1.),
                    "brown": (((89, 52, 60), (97, 64, 32), (109, 85, 89), (129, 97, 97), (145, 109, 121)), 2.2),
                    "cliff": (((89, 40, 4), (113, 44, 0), (145, 68, 0), (182, 97, 4), (206, 97, 48)), 2.1),
                    "sand": (((222, 113, 56), (238, 129, 68), (242, 153, 133), (246, 190, 129), (255, 198, 153), (255, 214, 178)), 3.),
                    "city": (((198, 153, 145), (242, 153, 133), (226, 194, 161), (234, 202, 182), (255, 214, 178)), 2.4),
                    "silt": (((129, 105, 121), (141, 117, 129), (157, 129, 133), (161, 121, 133), (174, 141, 141), (186, 153, 153), (198, 165, 165)), 2.9),
                    "pan": (((178, 178, 202), (210, 210, 210), (214, 214, 226), (246, 246, 246)), 1.2),
                    "violet": (((76, 32, 44), (89, 52, 60), (93, 60, 68), (101, 72, 80), (113, 85, 93), (129, 97, 105)), 2.9),
                    "green": (((0, 48, 64), (0, 68, 0), (0, 93, 64), (20, 117, 72)), 1.4)},
             "wake": {"white": (((222, 161, 105), (202, 202, 178), (242, 202, 174), (255, 234, 218)), 1.9),
                      "cliff": (((113, 60, 32), (133, 76, 40), (157, 93, 52), (178, 113, 64), (190, 121, 72)), 2.),
                      "path": (((190, 113, 60), (206, 137, 80), (222, 161, 105), (230, 174, 133), (242, 202, 174)), 2.),
                      "gold": (((222, 161, 105), (238, 186, 129), (255, 210, 157), (255, 234, 218)), 1.4),
                      "silt": (((121, 121, 145), (157, 157, 178), (198, 198, 214)), 1.),
                      "green": (((0, 16, 8), (0, 36, 12), (0, 56, 4), (4, 80, 0), (28, 101, 0)), 2.)}}
    # a cliff's face: its lit rim, then light, middle, dark and the foot
    FACE = {"violet": ((160, 128, 140), (128, 96, 104), (92, 60, 68), (80, 40, 52), (64, 16, 32)), "brown": ((230, 160, 64), (184, 120, 60), (144, 88, 44), (108, 52, 20), (64, 24, 8)),
            "red": ((236, 124, 60), (216, 92, 32), (156, 36, 0), (120, 24, 0), (68, 12, 0)), "pink": ((252, 228, 188), (236, 148, 128), (208, 96, 92), (160, 64, 60), (100, 56, 60)),
            "dark": ((116, 100, 108), (88, 56, 56), (64, 40, 40), (40, 24, 24), (24, 12, 16)), "pale": ((248, 220, 208), (176, 144, 128), (140, 108, 96), (116, 84, 76), (84, 56, 52))}

    WEAVE = {("sl", "cliff"): .22, ("sl", "ash"): .3, ("wake", "silt"): .2, ("wake", "white"): .28, ("wake", "gold"): .3, ("wake", "path"): .3}

    def grain(self, seed=0):
        """A plain ground's weave, about 0: short strokes leaning to the right, row on row, none quite like the next."""
        rng = np.random.default_rng(seed + 11)
        yy, xx = np.mgrid[:self.h, :self.w]
        stroke = np.sin((xx + yy * 1.5 + rng.integers(0, 2, (self.h // 3 + 1, 1)).repeat(3, 0)[:self.h] * 2) * math.tau / 4.6
                        + (noise((self.h, self.w), 9, seed + 12) - .5) * 5)
        fleck = rng.random((self.h, self.w // 2 + 1)).repeat(2, 1)[:, :self.w] - .5
        out = stroke * .75 + fleck * 1.7 + (rng.random((self.h, self.w)) - .5) * 1.1
        return np.clip((out - out.mean()) / out.std(), -2, 2)

    def paint(self, kinds, tone, weave=.4):
        """The ground: each kind in its own few colours, TONE steps lighter or darker."""
        out = np.zeros((self.h, self.w, 3))
        for i, kind in enumerate(np.unique(kinds)):
            ramp, middle = self.PLAIN[self.game][kind]
            here = kinds == kind
            step = np.clip(np.rint(middle + tone + self.grain(i) * self.WEAVE.get((self.game, kind), weave)), 0, len(ramp) - 1).astype(int)
            out[here] = np.array(ramp, float)[step][here]
        return out

    @staticmethod
    def blur(m, r):
        n = math.ceil(r * 2.5)
        k = np.exp(-(np.arange(-n, n + 1) / r) ** 2 / 2)
        a = np.pad(np.asarray(m, float), n, mode="edge")
        a = np.stack([np.convolve(row, k / k.sum(), "valid") for row in a])
        return np.stack([np.convolve(col, k / k.sum(), "valid") for col in a.T]).T

    def steps(self, mask, cw=8, ch=4):
        """A shape's edge in the games' own slanting steps."""
        yy, xx = np.mgrid[:self.h, :self.w]
        u, v = np.floor(xx / cw + yy / ch), np.floor(xx / cw - yy / ch)
        cx, cy = (u + v + 1) / 2 * cw, (u - v) / 2 * ch
        return mask[np.clip(np.rint(cy), 0, self.h - 1).astype(int), np.clip(np.rint(cx), 0, self.w - 1).astype(int)]

    def shore(self, mask, reach=5.):
        """A coast with small bays and points, in slanting steps."""
        shape = self.h, self.w
        yy, xx = np.mgrid[:self.h, :self.w]
        u, v = xx + (noise(shape, 13, 91) - .5) * reach * 2, yy + (noise(shape, 13, 92) - .5) * reach
        mask = self.steps(mask[np.clip(np.rint(v), 0, self.h - 1).astype(int), np.clip(np.rint(u), 0, self.w - 1).astype(int)], 6, 3)
        return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(5))) > 0

    def ragged(self, mask, spread=2.2, seed=0):
        """The same shape with a wind-blown edge."""
        rng = np.random.default_rng(seed + 40)
        yy, xx = np.mgrid[:self.h, :self.w]
        r = rng.random((self.h, self.w)) ** 1.6 * spread * rng.choice((-1, 1), (self.h, self.w))
        s = rng.random((self.h, self.w)) ** 1.6 * spread * .6 * rng.choice((-1, 1), (self.h, self.w))
        return mask[np.clip(np.rint(yy + s), 0, self.h - 1).astype(int), np.clip(np.rint(xx + r), 0, self.w - 1).astype(int)]

    def lift(self, top, high, stuff, names):
        """The ground seen from the south and above: what stands high hides what is behind it and shows its face.

        STUFF tells the face: 0 the ground's own colours (a slope), else one of NAMES, from 1."""
        more = ((0, 16), (0, 0))  # the ground goes on below the picture
        top, high, stuff = np.pad(top, (*more, (0, 0)), mode="reflect"), np.pad(high, more, mode="edge"), np.pad(stuff, more, mode="edge")
        h, w = high.shape
        hi, out = np.rint(high).astype(int), top.copy()
        soft = self.blur(high, 1.6)
        lean = np.gradient(soft, axis=1)  # above 0 it rises to the right, so its face looks left, into the light
        rng = np.random.default_rng(9)
        grain = np.repeat(rng.random((h, w // 2 + 1)), 2, 1)[:, :w] * .6 + rng.random((h, w)) * .4
        grain = np.repeat(grain[::3], 3, 0)[:h]
        ramps = np.array([(self.FACE["brown"])] + [self.FACE[n] for n in names], float)
        low = np.pad(hi, ((0, 1), (1, 1)), mode="edge")
        drop = np.maximum.reduce([hi - low[1:, 1:-1], hi - low[:-1, :-2], hi - low[:-1, 2:]])
        rim = (drop >= 2) & (stuff > 0) & (rng.random((h, w)) < .9)
        out_top = np.where(rim[..., None], ramps[stuff, np.where(hi > 2, 0, 1)], top)
        cols = np.arange(w)
        for y in range(h):
            z = hi[y]
            for d in range(int(z.max()) + 1):
                on = z >= d
                row = y - z + d
                on &= (row >= 0)
                if d == 0:
                    colour = out_top[y]
                else:
                    tone = 2.2 - lean[y] * 1.1 + (grain[y] - .5) * 2.6 + (d == z) * .9
                    i = np.clip(np.rint(tone), 1, 4).astype(int)
                    colour = np.where((stuff[y] > 0)[:, None], ramps[stuff[y], i], top[y])
                out[row[on], cols[on]] = colour[on]
        return out[:self.h]

    def shadow(self, high, reach=12, slope=.9):
        """Where the high ground keeps the morning light from the low."""
        dark = np.zeros((self.h, self.w), bool)
        for k in range(1, reach):
            dy = k // 3
            back = np.zeros_like(high)
            back[dy:, k:] = high[:self.h - dy, :self.w - k]
            dark |= back - high > k * slope + .3
        return dark

    def drawn(self, rows, more=()):
        letters = {**self.LETTERS, **dict(more)}
        w = max(map(len, rows))
        a, m = np.zeros((len(rows), w, 3), np.uint8), np.zeros((len(rows), w), bool)
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != ".":
                    a[y, x], m[y, x] = letters[c], True
        return a, m

    def outlined(self, px, piece, x, y, rim, fill=True):
        """The piece with a dark line round it, its middle on (x, y); gives back the box it covers."""
        a, m = piece
        h, w = m.shape
        big = np.zeros((h + 2, w + 2), bool)
        big[1:-1, 1:-1] = m
        ring = big.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ring |= np.roll(np.roll(big, dy, 0), dx, 1)
        left, up = round(x) - (w + 2) // 2, round(y) - (h + 2) // 2
        ys, xs = np.nonzero(ring)
        for sx, sy in ((1, 1), (2, 1), (3, 1)):  # its shadow on the ground
            for v, u in zip(ys + up + sy, xs + left + sx):
                if v > up + h * .55 and 0 <= v < self.h and 0 <= u < self.w and not (0 <= v - up < h + 2 and 0 <= u - left < w + 2 and ring[v - up, u - left]):
                    if (u, v) not in self.shaded:
                        self.shaded.add((u, v))
                        px[v, u] = px[v, u] * .72
        self.dab(px, left, up, ring, rim)
        ys, xs = np.nonzero(m)
        ok = (ys + up + 1 >= 0) & (ys + up + 1 < self.h) & (xs + left + 1 >= 0) & (xs + left + 1 < self.w)
        px[ys[ok] + up + 1, xs[ok] + left + 1] = a[ys[ok], xs[ok]]
        return left, up, left + w + 2, up + h + 2

    TOWNS = {  # wall, its face, street, roofs, the houses' faces, what stands in the middle
        "sl": {"Draj": ((200, 84, 40), (120, 32, 8), (232, 200, 180), ((240, 208, 180), (220, 176, 152), (208, 120, 72)), (136, 56, 28), "steps", ((216, 64, 32), (128, 24, 8))),
               "Urik": ((228, 176, 88), (152, 92, 32), (220, 176, 152), ((252, 220, 150), (232, 184, 96), (216, 92, 32)), (132, 68, 28), "keep", ((236, 196, 100), (152, 84, 28))),
               "Raam": ((212, 200, 200), (128, 108, 120), (220, 184, 176), ((248, 240, 236), (224, 200, 200), (176, 148, 160)), (120, 88, 104), "domes", ((240, 240, 248), (136, 128, 160))),
               "Nibenay": ((152, 152, 168), (84, 84, 108), (188, 164, 144), ((184, 184, 196), (152, 140, 140), (104, 132, 92)), (72, 68, 88), "keep", ((168, 172, 184), (76, 80, 104))),
               "Gulg": ((56, 140, 84), (0, 76, 44), (164, 112, 72), ((200, 136, 72), (176, 104, 48), (88, 148, 84)), (92, 48, 24), "tree", ((40, 160, 72), (0, 84, 48))),
               "Tyr": ((216, 168, 120), (136, 84, 56), (228, 196, 168), ((248, 220, 188), (216, 164, 120), (196, 112, 80)), (120, 64, 44), "steps", ((236, 188, 100), (148, 88, 40)))},
        "wake": {"Draj": ((196, 92, 48), (112, 36, 16), (216, 180, 136), ((232, 200, 160), (212, 152, 104), (184, 88, 44)), (112, 48, 24), "steps", ((208, 72, 32), (120, 28, 8))),
                 "Urik": ((228, 184, 92), (148, 96, 28), (204, 168, 116), ((248, 220, 140), (228, 184, 92), (200, 96, 40)), (120, 72, 24), "keep", ((244, 208, 104), (152, 96, 24))),
                 "Raam": ((216, 216, 208), (124, 120, 120), (200, 184, 160), ((248, 248, 244), (212, 204, 196), (168, 152, 160)), (112, 100, 108), "domes", ((248, 248, 252), (132, 132, 160))),
                 "Nibenay": ((152, 156, 148), (76, 80, 80), (176, 160, 132), ((188, 192, 184), (148, 140, 124), (112, 128, 68)), (68, 64, 60), "keep", ((172, 180, 176), (76, 84, 88))),
                 "Gulg": ((64, 125, 0), (4, 80, 0), (190, 121, 72), ((222, 161, 105), (206, 137, 80), (238, 186, 129)), (80, 44, 20), "tree", ((52, 194, 52), (0, 93, 0))),
                 "Tyr": ((230, 174, 133), (145, 85, 48), (255, 234, 218), ((242, 202, 174), (222, 161, 105), (198, 113, 109)), (125, 68, 36), "steps", ((206, 137, 80), (105, 56, 28)))}}

    SHAPES = {"Draj": ((.0, .12), (.12, .0), (.88, .0), (1., .12), (1., .88), (.88, 1.), (.12, 1.), (.0, .88)),
              "Urik": ((.06, .0), (.94, .0), (1., 1.), (.0, 1.)),
              "Raam": ((.0, .5), (.2, .0), (.8, .0), (1., .5), (.8, 1.), (.2, 1.)),
              "Nibenay": ((.0, .3), (.28, .0), (.72, .0), (1., .3), (1., .7), (.72, 1.), (.28, 1.), (.0, .7)),
              "Gulg": tuple((.5 + .5 * math.cos(i * math.tau / 12), .5 + .5 * math.sin(i * math.tau / 12)) for i in range(12)),
              "Tyr": ((.0, .4), (.22, .0), (.78, .0), (1., .4), (.86, 1.), (.14, 1.))}

    def town(self, name, w=23, h=16):
        """A walled town seen from the south and above, in the colours of the games' own streets."""
        wall, face, street, roofs, dark, heart, (hl, hd) = self.TOWNS[self.game][name]
        lit, deep = tuple(min(255, v + 30) for v in wall), tuple(int(v * .6) for v in face)
        rng = random.Random(name)
        wide, tall, up = w - 3, h - 7, 2  # the wall's round, its face and the towers' heads beyond it
        points = [(1 + round(x * wide), up + round(y * tall)) for x, y in self.SHAPES[name]]
        im = Image.new("L", (w, h))
        ImageDraw.Draw(im).polygon(points, 255, 255)
        floor = np.asarray(im) > 0
        def shift(m, dy, dx=0):
            out = np.zeros_like(m)
            out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
            return out
        inner = floor & shift(floor, 1) & shift(floor, -1) & shift(floor, 0, 1) & shift(floor, 0, -1)
        a, m = np.zeros((h, w, 3), np.uint8), floor.copy()
        for d in (3, 2, 1):
            low = shift(floor, d) & ~floor
            m |= low
            a[low] = face if d < 3 else deep
        a[floor] = wall
        a[floor & ~inner & (np.arange(w) % 3 == 0)] = lit
        a[inner] = street
        a[inner & ~shift(inner, 1)] = tuple(int(v * .7) for v in street)
        room = inner & shift(inner, 1) & shift(inner, -1) & shift(inner, 0, 1) & shift(inner, 0, -1)
        cx, cy = w // 2, up + tall // 2
        keep = np.zeros_like(floor)
        rx, ry = {"steps": (5, 9), "keep": (5, 5), "domes": (5, 5), "tree": (5, 5)}[heart]
        keep[max(0, cy - ry):cy + 4, cx - rx:cx + rx + 1] = True
        free = room & ~keep
        for i, y in enumerate(range(up + 1, up + tall, 3)):
            x = 1 + i % 2
            while x < w - 2:
                n = rng.choice((2, 2, 3) if w < 28 else (2, 3, 3))
                if free[y:y + 2, x:x + n].all() and x + n < w and y + 1 < h:
                    a[y, x:x + n] = rng.choice(roofs[:2] if rng.random() < .6 else roofs)
                    a[y + 1, x:x + n] = dark
                    x += n + 1
                else:
                    x += 1
        d = ImageDraw.Draw(im := Image.fromarray(a))
        md = ImageDraw.Draw(over := Image.fromarray((m * 255).astype(np.uint8)))
        ink = tuple(int(v * .5) for v in hd)
        if heart == "steps":
            for r, y in ((5, cy + 2), (4, cy), (3, cy - 2), (2, cy - 4)):
                d.rectangle((cx - r, y - 1, cx + r, y + 1), hl)
                d.line((cx - r, y + 1, cx + r, y + 1), hd)
                d.line((cx + r, y - 1, cx + r, y + 1), hd)
            d.line((cx, cy - 4, cx, cy + 3), tuple(min(255, v + 46) for v in hl))
            d.rectangle((cx - 1, cy - 7, cx + 1, cy - 6), ink)
            md.rectangle((cx - 1, cy - 7, cx + 1, cy), 255)
        elif heart == "keep":
            d.rectangle((cx - 4, cy - 2, cx + 4, cy), hl)
            d.rectangle((cx - 4, cy + 1, cx + 4, cy + 2), hd)
            for u in (-4, 0, 4):
                d.rectangle((cx + u - 1, cy - 4 - (u == 0), cx + u + 1, cy - 1), hl)
                d.line((cx + u + 1, cy - 3 - (u == 0), cx + u + 1, cy + 2), hd)
                d.line((cx + u - 1, cy - 4 - (u == 0), cx + u + 1, cy - 4 - (u == 0)), tuple(min(255, v + 40) for v in hl))
            d.rectangle((cx, cy + 1, cx, cy + 2), ink)
        elif heart == "domes":
            for u, r in ((-4, 1), (4, 1), (0, 3)):
                d.rectangle((cx + u - r, cy, cx + u + r, cy + 2), hd)
                d.ellipse((cx + u - r, cy - r - 1, cx + u + r, cy + r - 1 - (r > 1)), hl)
                d.line((cx + u + r, cy - 1, cx + u + r, cy), hd)
            d.point((cx, cy + 2), ink)
        else:
            for u, v, r in ((-3, 0, 2), (3, 0, 2), (0, -2, 3)):
                d.ellipse((cx + u - r, cy + v - r, cx + u + r, cy + v + r - 1), hd)
                d.ellipse((cx + u - r, cy + v - r, cx + u + r - 1, cy + v + r - 3 + (r < 3)), hl)
                d.point((cx + u - 1, cy + v - r + 1), tuple(min(255, v + 70) for v in hl))
        corners = points if heart != "tree" else points[::3]
        for x, y in corners:  # towers on the wall, the far ones low
            d.rectangle((x - 1, y - 1, x + 1, y), lit)
            d.rectangle((x - 1, y + 1, x + 1, y + (3 if y > cy else 1)), face)
            d.line((x + 1, y, x + 1, y + (3 if y > cy else 1)), deep)
            md.rectangle((x - 1, y - 1, x + 1, y + (3 if y > cy else 1)), 255)
        d.rectangle((cx - 2, up + tall, cx + 2, up + tall + 3), wall)
        d.rectangle((cx - 1, up + tall + 1, cx + 1, up + tall + 3), (28, 12, 16))
        return np.array(im), np.asarray(over) > 0

    def field(self, w=19, h=11):
        """Draj's fields: plots of grain and greens in brown earth, a green canal between them."""
        a = np.zeros((h, w, 3), np.uint8) + np.array((96, 48, 32), np.uint8)
        yy, xx = np.mgrid[:h, :w]
        cut, mid = w // 2 + 1, h // 2
        rows = (xx < cut - 1) & (yy < mid) & (yy % 2 == 0)
        a[rows] = (236, 176, 60)
        a[rows & (xx % 3 == 1)] = (176, 112, 36)
        rows = (xx > cut) & (yy < h - 3) & ((xx - cut) % 2 == 1)
        a[rows] = (64, 140, 48)
        a[rows & (yy % 3 == 1)] = (116, 180, 72)
        rows = (xx < cut - 1) & (yy > mid) & (xx % 2 == 0)
        a[rows] = (48, 116, 72)
        a[rows & (yy % 2 == 0)] = (100, 168, 96)
        rows = (xx > cut) & (yy >= h - 2)
        a[rows] = (236, 176, 60)
        a[rows & (xx % 2 == 0)] = (188, 128, 40)
        a[:, cut - 1:cut + 1] = (124, 128, 60)
        a[mid, :cut] = (176, 112, 68)
        a[h - 3, cut:] = (176, 112, 68)
        return a, np.ones((h, w), bool)

    @staticmethod
    def shrunk(m, rx, ry, up=0):
        """The shape less a border: room for something RX by RY round its middle, with UP more in front."""
        rx, ry = int(round(rx)), int(round(ry))
        a = np.pad((~m).astype(int), ((ry, ry + up), (rx, rx)), constant_values=0).cumsum(0).cumsum(1)
        a = np.pad(a, ((1, 0), (1, 0)))
        bh, bw = ry * 2 + up + 1, rx * 2 + 1
        return a[bh:, bw:] - a[:-bh, bw:] - a[bh:, :-bw] + a[:-bh, :-bw] == 0

    def scatter(self, where, gap, seed, tries=9000):
        """Points strewn over a shape, no two nearer than GAP."""
        rng, out, grid = random.Random(seed), [], {}
        for _ in range(tries):
            x, y = rng.randrange(1, self.w - 1), rng.randrange(1, self.h - 1)
            if not where[y, x]:
                continue
            cell = int(x // gap), int(y * 1.5 // gap)
            if any(math.hypot(x - u, (y - v) * 1.5) < gap for i in (-1, 0, 1) for j in (-1, 0, 1) for u, v in grid.get((cell[0] + i, cell[1] + j), ())):
                continue
            grid.setdefault(cell, []).append((x, y))
            out.append((x, y))
        return sorted(out, key=lambda p: p[1])

    def stamp(self, px, rows, x, y, colours):
        """A plant or stone of a few points, its foot at (x, y)."""
        for v, row in enumerate(rows):
            for u, c in enumerate(row):
                a, b = y - len(rows) + 1 + v, x - len(row) // 2 + u
                if c != "." and 0 <= a < self.h and 0 <= b < self.w:
                    px[a, b] = px[a, b] * .7 if c == "-" else colours[c]

    def living(self):
        return self.lands() if self.sheet == "lands" else self.table()

    def marks(self):
        """What stands for each place and the room it takes."""
        out, own = {}, {}
        for k in self.places:
            kind = self.places[k][2]
            if not kind or k in ISLES and self.sheet == "lands":
                continue
            what = self.MARKS[self.game].get(k)
            if kind in ("city", "town"):
                big = (31, 21) if k == "Draj" and self.sheet == "lands" or k == "Tyr" and self.game == "wake" else (19, 14) if k in ("Gulg", "Nibenay") else (23, 17)
                piece = self.town(k, *big)
            elif kind == "field":
                piece = self.field()
            elif what:
                piece = self.drawn(self.DRAWN[what])
            else:
                continue
            out[k] = piece
            h, w = piece[1].shape
            own[k] = (w + 2, h + 2, (h + 2) // 2)
        return out, own

    def plan(self, own, busy, more=()):
        """Where every name goes, before the ground is laid, so that nothing tall or leafy is put under one."""
        blocked = list(more)
        self.extra = []
        text, big, spot = ("Sea/of Silt", True, self.t(222, 62)) if self.sheet == "table" else ("To Raam", self.wide, (6, self.t(0, 138)[1]))
        m = self.block(text, big)
        x, y = map(round, spot)
        self.extra.append((x, y, text, big))
        blocked.append((x - 1, y - 1, x + m.shape[1] + 1, y + m.shape[0] + 1))
        put = self.place_names({None: (0, 0, 0), **own}, blocked, busy, self.wide)
        calm = np.zeros((self.h, self.w), bool)
        for x, y, m in [(x, y, self.block(t, b)) for x, y, t, b in [*put.values(), *self.extra]]:
            calm[max(0, y - 2):y + m.shape[0] + 2, max(0, x - 2):x + m.shape[1] + 2] = True
        self.words = put
        return calm

    def road_mask(self, width):
        m = Image.new("L", (self.w, self.h))
        d = ImageDraw.Draw(m)
        for road in self.roads:
            d.line(road, 255, width)
        return np.asarray(m) > 0

    def tracks(self, high, boxes):
        """The roads: long pale strokes with a dark edge above and below, plain on any ground."""
        pale, dark = self.near(255, 238, 190), self.near(84, 32, 24)
        for number, road in enumerate(self.roads):
            run, stroke = 0, []
            with self.item(101 + number):
                for (x0, y0), (x1, y1) in zip(road, road[1:]):
                    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
                    for i in range(n):
                        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
                        run += 1
                        if run % 8 > 5 or not (0 <= x < self.w and 0 <= y < self.h):
                            continue
                        y -= int(round(high[y, x]))
                        if y < 0 or any(l - 1 <= x < r + 1 and u - 1 <= y < b + 1 for l, u, r, b in boxes):
                            continue
                        stroke.append((x, y))
                for x, y in stroke:
                    self.px[max(0, y - 1):y + 2, x] = dark
                    self.px[y, max(0, x - 1):x + 2] = dark
                for x, y in stroke:
                    self.px[y, x] = pale

    def wind(self, seed, length=11, turn=1.5):
        """Threads of blown dust, 0 to 1: grains smeared along a slowly turning wind."""
        h, w = self.h, self.w
        pad = 24
        grains = np.random.default_rng(seed).random((h + pad * 2, w + pad * 2))
        way = (noise(grains.shape, 46, seed + 1) - .5) * turn * 2 - .35
        yy, xx = np.mgrid[:h + pad * 2, :w + pad * 2].astype(float)
        total = np.zeros_like(grains)
        for sign in (1, -1):
            u, v = xx.copy(), yy.copy()
            for _ in range(length):
                i, j = np.clip(np.rint(v), 0, h + pad * 2 - 1).astype(int), np.clip(np.rint(u), 0, w + pad * 2 - 1).astype(int)
                total += grains[i, j]
                u += np.cos(way[i, j]) * sign
                v += np.sin(way[i, j]) * sign * .75
        total = self.blur(total, .5)[pad:-pad, pad:-pad]
        return total.argsort(axis=None).argsort().reshape(h, w) / (h * w)

    def dunes(self, seed, size=7.):
        """Long crests of sand: 1 on the lit side, -1 on the far one, in patches."""
        shape = (self.h, self.w)
        yy, xx = np.mgrid[:self.h, :self.w]
        wave = (yy + xx * .22 + noise(shape, 26, seed) * 26 + noise(shape, 9, seed + 1) * 4) / size
        f, on = wave % 1, noise(shape, 30, seed + 2) > .52
        return np.where(on & (f < .16), 1, np.where(on & (f > .16) & (f < .4), -1, 0))

    ISLE_LOOK = {  # ground, its patches, the rim and faces of its cliffs, what stands on it (from 0 to 1 across and down)
        "Merchants' Isle": (((226, 190, 186), (214, 178, 178)), ((198, 165, 165), (186, 153, 153)), "violet",
                            (("hall", .3, .24), ("lodge", .78, .4), ("stall", .24, .56), ("stall blue", .37, .7), ("stall", .68, .68), ("pier", .5, .93), ("boat", .32, 1.02), ("boat", .7, 1.02)),
                            (("hall", .52, .16), ("stall blue", .56, .56), ("stall", .5, .74))),
        "Ssurran Isle": (((206, 97, 48), (190, 80, 40)), ((255, 198, 97), (255, 198, 97)), "brown",
                         (("teepee", .3, .3), ("teepee", .66, .32), ("teepee", .47, .52), ("teepee", .27, .68), ("teepee", .7, .66)),
                         (("teepee", .5, .26), ("teepee", .5, .78), ("teepee", .82, .5))),
        "Druid's Isle": (((56, 141, 85), (105, 165, 113)), ((165, 113, 113), (145, 109, 121)), "pink brown", (), ()),
        "Giants' Isle": (((198, 153, 145), (186, 153, 153)), ((214, 178, 178), (198, 165, 165)), "violet",
                         (("mill", .3, .36), ("mill", .66, .3), ("mill", .56, .7)), (("mill", .2, .66),)),
        "Black Ruins": (((76, 60, 80), (89, 72, 89)), ((165, 113, 113), (129, 64, 64)), "dark",
                        (("statue", .4, .17), ("statue", .6, .17), ("ruin", .24, .42), ("ruin low", .76, .4), ("column", .5, .44), ("ruin low", .28, .72), ("ruin", .7, .72), ("column", .5, .74)),
                        (("ruin", .4, .58), ("column", .86, .56), ("ruin low", .62, .56), ("column", .14, .56), ("column", .36, .86))),
    }

    CREST = ("...LLLL......", ".LLlllllLL...", "Lll..dddllL..", "...dddDDDdlL.", ".....DDDDDd..")  # a dune's lit crest and its lee

    def drifts(self, tone, where, gap, seed=6):
        """Dunes, stamped into the ground's light and shade."""
        rise = {"L": 1.6, "l": .8, "d": -.9, "D": -1.7}
        for i, (x, y) in enumerate(self.scatter(self.shrunk(where, 9, 6), gap, seed)):
            for n in range(1 + i % 3):
                left, top = x - 6 + (n * 9 - 5) * (n > 0), y - 2 + (n * 4 - 7) * (n > 0)
                for v, row in enumerate(self.CREST[:5 - i % 2]):
                    for u, c in enumerate(row if i % 5 else row[2:11]):
                        a, b = top + v, left + u
                        if c != "." and 0 <= a < self.h and 0 <= b < self.w and where[a, b]:
                            tone[a, b] = rise[c]
        return tone

    def little_isle(self, k):
        """A whole isle in little: its shape, its cliffs, and what stands on it."""
        w, h, form = {"Merchants' Isle": (33, 24, (.05, 2, .05, 5)), "Ssurran Isle": (30, 23, (.1, 3, .06, 7)), "Druid's Isle": (28, 20, (.07, 2, .08, 5)),
                      "Giants' Isle": (30, 20, (.09, 3, .05, 4)), "Black Ruins": (36, 26, (.07, 5, .06, 9))}[k]
        if self.wide:
            w, h = round(w * 1.4), round(h * 1.55)
        ground, patch, face, things, others = self.ISLE_LOOK[k]
        things = things + (others if self.wide else ())
        yy, xx = np.mgrid[:h, :w]
        turn = np.arctan2(yy - h / 2, xx - w / 2)
        m = np.hypot((xx - w / 2 + .5) / (w / 2), (yy - h / 2 + .5) / (h / 2)) * (1 + form[0] * np.cos(turn * form[1] + 1) + form[2] * np.cos(turn * form[3])) < .95
        rise = 3 if self.wide else 2
        rgb, solid = np.zeros((h + rise, w, 3), np.uint8), np.zeros((h + rise, w), bool)
        rng = np.random.default_rng(3)
        speck = rng.random((h, w))
        other = noise((h, w), 9, len(k)) > .62
        rgb[:h][m] = ground[0]
        rgb[:h][m & (speck < .3)] = ground[1]
        rgb[:h][m & other] = patch[0]
        rgb[:h][m & other & (speck < .3)] = patch[1]
        ramp = self.FACE.get(face) or ((198, 153, 145), (133, 80, 89), (101, 56, 72), (76, 32, 44), (64, 16, 32))
        below = np.zeros_like(solid)
        for d in range(1, rise + 1):
            low = np.zeros_like(solid)
            low[d:d + h] = m
            low[:h] &= ~m
            low &= ~below
            below |= low
            tone = np.clip(np.rint(1.1 + d * .7 + (np.repeat(rng.random((h + rise, w // 2 + 1)), 2, 1)[:, :w] - .5) * 1.8 + (xx.max() * .5 < np.arange(w)) * .5), 1, 4).astype(int)
            rgb[low] = np.array(ramp, np.uint8)[tone][low]
        edge = m.copy()
        edge[:-1] &= ~m[1:]
        rgb[:h][edge & (speck < .85)] = ramp[0]
        solid[:h] = m
        solid |= below
        px = rgb.astype(float)
        size = self.h, self.w
        self.h, self.w = px.shape[:2]
        inner = self.shrunk(m, 1, 1, 1)
        green = {"G": (20, 117, 72), "g": (0, 93, 64)}
        if k == "Druid's Isle":  # the hedge round the druid's clearing, and trees over all the isle
            r = np.hypot((xx - w * .5) / (w * .3), (yy - h * .52) / (h * .3))
            clear = (r < .55) | (np.abs(xx - w * .5) < 1.6) & (yy > h * .55)
            px[:h][clear & m] = (198, 153, 145)
            self.stamp(px, self.DRAWN["column"], w // 2 + 1, round(h * .55) + 1, {**self.LETTERS})
            for x, y in self.scatter(np.pad(inner & (r > .8), ((0, rise), (0, 0))), 4.2, 5, 3000):
                self.tree(px, x, y + 1, True, 2 if r[y, x] < 1.25 else 0)
        else:
            for x, y in self.scatter(np.pad(inner & (np.hypot((xx - w / 2) / w * 2, (yy - h / 2) / h * 2) > .6), ((0, rise), (0, 0))), 4.5, 6, 600):
                if k != "Black Ruins":
                    self.stamp(px, ("G.", "Gg"), x, y, green)
                elif rng.random() < .5:
                    self.stamp(px, ("S", "z"), x, y, self.LETTERS)
            for what, u, v in sorted(things, key=lambda t: t[2]):
                piece = self.drawn(self.DRAWN[what])
                a, q = piece
                x, y = round(u * w - a.shape[1] / 2), round(v * h - a.shape[0] / 2)
                self.dab(px, x + 1, y + 1, q & np.repeat((np.arange(len(q)) > len(q) // 2)[:, None], q.shape[1], 1), (76, 32, 44))
                ys, xs = np.nonzero(q)
                ok = (ys + y >= 0) & (ys + y < self.h) & (xs + x >= 0) & (xs + x < self.w)
                px[ys[ok] + y, xs[ok] + x] = a[ys[ok], xs[ok]]
                solid[ys[ok] + y, xs[ok] + x] = True
            if k == "Black Ruins":
                for u, v in ((.74, .24), (.78, .28), (.5, .6)):
                    px[round(v * h), round(u * w)] = (255, 125, 0)
        self.h, self.w = size
        return np.clip(px, 0, 255).astype(np.uint8), solid

    def lands(self):
        shape, wide = (self.h, self.w), self.wide
        k0 = 1.35 if wide else 1
        yy, xx = np.mgrid[:self.h, :self.w]
        pieces, own = self.marks()
        isles = {k: self.little_isle(k) for k in ISLES}
        for k, (_, m) in isles.items():
            own[k] = (m.shape[1] + 2, m.shape[0] + 2, (m.shape[0] + 2) // 2)
        roads = self.road_mask(1)
        busy = roads * 1.
        calm = self.plan(own, busy)
        # whose ground: only of places seen
        seen = [k for k in self.names if k in self.places and k not in ISLES]
        rough = (noise(shape, 16, 8) - .5) * 16, (noise(shape, 16, 9) - .5) * 14
        far = np.stack([np.hypot((xx + rough[0] - self.places[k][0]) / self.sx, (yy + rough[1] - self.places[k][1]) / self.sy * 1.45) for k in seen])
        owner = far.argmin(0)
        ground = np.array([self.places[k][3] for k in seen])[owner]
        ground = self.ragged(ground, 3.4)
        land = self.shore(~self.sea & ~self.isle, 6 * k0)
        n1, n2, n3 = noise(shape, 26, 61), noise(shape, 12, 62), noise(shape, 34, 63)
        threads = self.wind(41, 9)
        kinds = np.where(land, np.where(ground == "scrub", "city", ground), "silt").astype(object)
        spots = self.ragged(n2 + (threads - .5) * .2 > .68, 2, 3) & land
        for kind, other in (("red", "orange"), ("salt", "ash"), ("cliff", "ash"), ("city", "sand")):
            kinds[spots & (ground == kind)] = other
        kinds[self.ragged(np.abs(n3 - .5) < .035, 1.6, 5) & (ground == "salt") & land] = "pan"
        kinds[(np.abs(noise(shape, 13, 41) - .5) < .022) & (ground == "lava") & land] = "fire"  # streams between the rock
        tone = np.where(land, (noise(shape, 30, 64) - .5) * 1.6 + self.dunes(71) * np.isin(ground, ("white", "red", "city")) * .9, 0)
        # the high ground
        high = np.where(land, 2., 0)
        stuff = np.where(land, 1, 0)
        names = ["brown", "violet", "red", "pink", "dark", "pale"]
        free = ~self.road_mask(7) & ~calm
        for k in self.places:
            if self.places[k][2] and k not in ISLES:
                w, h, up = own[k]
                x, y = round(self.places[k][0]), round(self.places[k][1])
                free[max(0, y - up - 2):y - up + h + 9, max(0, x - w // 2 - 3):x + w // 2 + 4] = False
        free[round(self.t(0, 134)[1]):] = False  # the road to Raam runs through open ground
        rises = {"lava": ("red", 5), "white": ("violet", 6), "red": ("red", 4), "rock": ("pink", 4), "brown": ("violet", 6), "cliff": ("brown", 5)}
        for kind in (*rises, "salt"):
            stuff[land & (ground == kind)] = names.index({"white": "violet", "red": "red", "salt": "pale", "rock": "violet"}.get(kind, "brown")) + 1
        rng = random.Random(12)
        room = lambda rx, ry, up: self.shrunk(free & land, rx + 1, ry + 1, up)
        rocks = np.zeros(shape, bool)
        for rx, ry, gap in ((15, 7, 15), (11, 5, 13), (8, 4, 12), (6, 3, 10)):
            rx, ry = rx * k0, ry * k0
            for x, y in self.scatter(self.shrunk(free & land & ~rocks, rx * .8, ry * .8, 6), gap * k0, 14 + int(rx), 1500):
                kind = ground[y, x]
                if kind not in rises or rng.random() < .25:
                    continue
                face, up = rises[kind]
                turn = np.arctan2((yy - y) / ry, (xx - x) / rx)
                far_ = np.hypot((xx - x) / rx, (yy - y) / ry) * (1 + .2 * np.cos(turn * 3 + rng.random() * 6) + .1 * np.cos(turn * 5 + rng.random() * 6))
                here = self.steps(far_ < .92, 6, 3) & free & land & ~rocks
                here[max(0, y - 1):y + 2, max(0, x - 2):x + 3] = True
                rocks |= here
                high[here] += up
                stuff[here] = names.index(face) + 1
                if face == "violet":
                    kinds[here] = "violet"
        # the cliffs' country: flats of brown rock with silt between them
        silt = self.steps((n2 < .4) & (ground == "cliff") & free) & land
        high[silt], stuff[silt] = 0, 0
        kinds[silt] = "silt"
        self.drifts(tone, free & (kinds == "white") & (high == 2), 17 * k0)
        tone[self.shadow(high)] -= 1.5
        tone = self.water(tone, high)
        top = self.paint(kinds, tone)
        tufts = (kinds == "violet") & (n2 + np.random.default_rng(6).random(shape) * .4 > .84)
        top[tufts] = (20, 117, 72)
        top[tufts & (np.random.default_rng(16).random(shape) < .3)] = (56, 141, 85)
        px = self.lift(top, high, stuff, names)
        level = np.rint(high)
        # what grows
        plants = land & ~calm & ~self.road_mask(3)
        boxes = []
        for k, (w, h, up) in own.items():
            x, y = round(self.places[k][0]), round(self.places[k][1])
            boxes.append((x - w // 2 - 1, y - up - 1, x - w // 2 + w + 2, y - up + h + 2))
            plants[max(0, boxes[-1][1]):boxes[-1][3] + 4, max(0, boxes[-1][0]):boxes[-1][2]] = False
        rng = random.Random(3)
        cactus = {"G": (20, 132, 72), "g": (0, 92, 64)}
        clumps = []
        for x, y in self.scatter(plants, 13, 4):
            kind = ground[y, x]
            for _ in range(rng.choice((1, 1, 2, 3)) if kind != "city" and kind != "scrub" else rng.choice((1, 2, 4))):
                u, v = x + round(rng.gauss(0, 3.4)), y + round(rng.gauss(0, 2))
                if 0 < u < self.w and 0 < v < self.h and plants[v, u] and all(abs(u - c[0]) > 2 or abs(v - c[1]) > 1 for c in clumps[-4:]):
                    clumps.append((u, v))
        for x, y in sorted(clumps, key=lambda c: c[1]):
            kind, v = ground[y, x], y - int(level[y, x])
            if kind in ("white", "red", "cliff", "brown") and level[y, x] <= 2:
                c = cactus if kind != "red" else {"G": (97, 64, 32), "g": (64, 32, 0)}
                self.stamp(px, rng.choice((("G..", "Gg.", "GgG", "Gg-"), ("G.", "Gg", "g-"), (".G.", "GgG", "GgG", "gg-"))), x, v, c)
            elif kind == "salt":
                self.stamp(px, (".A", "Aa", "a-"), x, v, {"A": (157, 214, 226), "a": (48, 125, 145)})
            elif kind in ("scrub", "city") or kind == "rock" and rng.random() < .4:
                self.tree(px, x, v, True)
        self.start(px)
        self.tracks(high, boxes)
        for k in ISLES:
            self.mark(k, isles[k], self.near(96, 60, 72))
        for k in sorted(pieces, key=lambda k: self.places[k][1]):
            self.mark(k, pieces[k], self.near(30, 10, 16))

    # ---- the pictures' stages: the bare land, then each road and place over it --------------------------------
    def start(self, px):
        self.land, self.px = px, px.copy()
        self.items = np.zeros((self.h, self.w), np.uint8)

    @contextmanager
    def item(self, number):
        """What is drawn meanwhile belongs to this place or road."""
        before = self.px.copy()
        yield
        self.items[(self.px != before).any(2)] = number

    def number(self, name):
        return list(self.places).index(name) + 1

    def mark(self, name, piece, rim, dx=0, dy=0):
        x, y = self.places[name][:2]
        before = set(self.shaded)
        with self.item(self.number(name)):
            self.outlined(self.px, piece, x + dx, y + dy, rim)
        for u, v in self.shaded - before:
            if np.allclose(self.px[v, u], self.land[v, u] * .72):
                self.items[v, u] = worldmapart.SHADOW + self.number(name)

    def pictures(self):
        """land, marks, items and owner, and what places.json says of the sheet."""
        land, marks = self.match(self.land), self.match(self.px)
        owner = np.where(self.near_enough & ~(self.isle if self.sheet == "lands" else np.zeros_like(self.isle)), self.owner + 1, 0).astype(np.uint8)
        places = []
        for name, (x, y, kind, _) in self.places.items():
            ys, xs = np.nonzero(self.items == self.number(name))
            box = [int(v) for v in (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)] if kind else None
            word = self.words.get(name)
            places.append({"name": name, "at": [round(x), round(y)], "box": box, "isle": self.sheet == "lands" and name in ISLES,
                           "text": word and word[2].split("/"), "text_at": word and list(word[:2])})
        info = {"places": places, "roads": [list(map(self.number, r)) for r in WAYS] if self.sheet == "lands" else [],
                "words": [{"text": t.split("/"), "text_at": [x, y], "big": bool(b)} for x, y, t, b in self.extra],
                "spots": {} if self.sheet == "lands" else {k: [round(v) for v in self.t(*p)] for k, p in SPOTS.items()}}
        return land, marks, self.items, owner, info

    def dust(self):
        """The storm of dark dust over land not yet seen: how ragged its front is, and its light and shade (0 to 5)."""
        shape = self.h, self.w
        threads, puff, big = self.wind(7), noise(shape, 15, 27), noise(shape, 34, 28)
        ragged = (big - .5) * .3 + (puff - .5) * .3 + (threads - .5) * .32
        swell = self.blur(puff * .6 + big * .4, 1.5)
        light = np.gradient(swell, axis=0) * -7 + np.gradient(swell, axis=1) * -5
        return ragged, .1 + swell * 2.2 + (threads - .5) * 1.5 + light

    def water(self, tone, high):
        """Silt: paler along the shore, slow swells farther out."""
        yy, xx = np.mgrid[:self.h, :self.w]
        silt = np.rint(high) == 0
        near = self.blur(~silt, 3.5)
        swell = (yy + xx * .15 + noise(silt.shape, 30, 81) * 26) / 7 % 1
        some = silt & (near < .1) & (noise(silt.shape, 20, 82) > .45)
        few = .45 if self.game == "wake" else 1  # Wake has fewer greys to go by
        tone = np.where(silt, (noise(silt.shape, 36, 83) - .5) * 1.2 * few, tone)
        tone[some & (swell < .16)] += .3 + .7 * few
        tone[some & (swell > .16) & (swell < .4)] -= .7 * few
        tone[silt] += np.clip(near[silt] * 5 - .6, 0, 2 * few + .1)
        return tone

    def range(self, peaks, seed=4):
        """Mountains as heights: sharp heads with spurs running down from them."""
        yy, xx = np.mgrid[:self.h, :self.w]
        high, rng = np.zeros((self.h, self.w)), random.Random(seed)
        for x, y, h in peaks:
            wide, n, p, q = h * rng.uniform(1., 1.25), rng.choice((3, 4, 5)), rng.random() * 6, rng.random() * 6
            dx, dy = xx - x, (yy - y) * 1.7
            turn = np.arctan2(dy, dx)
            r = np.hypot(dx, dy) * (1 + .26 * np.cos(turn * n + p) + .13 * np.cos(turn * (n * 2 + 1) + q)) / wide
            high = np.maximum(high, h * np.clip(1 - r, 0, 1) ** 1.05)
        return high

    def slopes(self, high, ramp, seed=5):
        """The colours of a mountain's sides, by how they lie to the light."""
        rng = np.random.default_rng(seed)
        shape = high.shape
        gx, gy = np.gradient(high, axis=1), np.gradient(high, axis=0)
        grain = rng.random(shape) * .5 + noise(shape, 4, seed) * .5
        tone = 2.1 - (gx * 2.1 + gy * .55) + (grain - .5) * 1.1
        crest = np.zeros(shape, bool)
        crest[:, 1:-1] = (high[:, 1:-1] - high[:, :-2] > .25) & (high[:, 1:-1] - high[:, 2:] > .1)
        tone[crest] = 0
        return np.array(ramp, float)[np.clip(np.rint(tone), 0, len(ramp) - 1).astype(int)]

    TREES = {"sl": [((116, 196, 116), (56, 140, 84), (20, 116, 72), (0, 64, 48)), ((88, 164, 96), (40, 124, 76), (0, 92, 64), (0, 52, 40)), ((60, 140, 88), (20, 116, 72), (0, 84, 56), (0, 44, 32))],
             "wake": [((170, 170, 0), (109, 145, 0), (64, 125, 0), (0, 56, 4)), ((109, 145, 0), (64, 125, 0), (28, 101, 0), (0, 36, 12)), ((64, 125, 0), (28, 101, 0), (4, 80, 0), (0, 36, 12))]}

    def tree(self, px, x, y, small=False, kind=None):
        c = self.TREES[self.game][random.Random(x * 991 + y).randrange(3) if kind is None else kind]
        form = (".ab.", "abbc", "bbcd", ".cd-") if small or (x * 7 + y) % 3 == 0 else (".abb.", "abbbc", "bbbcc", "bbccd", ".cdd-") if (x + y * 3) % 5 else (".bbb..", "babbbc", "bbbbcc", "bbbccd", ".ccdd-")
        self.stamp(px, form, x, y, dict(zip("abcd", c)))

    def table(self):
        shape, sl = (self.h, self.w), self.game == "sl"
        yy, xx = np.mgrid[:self.h, :self.w]
        pieces, own = self.marks()
        fire = self.places.get("Volcano")
        if fire:
            pieces["Volcano"] = self.volcano()
            h, w = pieces["Volcano"][1].shape
            own["Volcano"] = (w + 2, h + 2, (h + 2) // 2)
        isle = self.steps(self.isle, 6, 3)
        lone = []  # the room every isle takes, its cliffs too: no name on any
        for i, ring_ in self.isles.items():
            m = np.zeros(shape, bool)
            x, y = np.mean(ring_, 0)
            rx, ry = np.ptp(ring_, 0) / 2 + 3
            m[max(0, round(y - ry)):round(y + ry), max(0, round(x - rx)):round(x + rx)] = True
            ys, xs = np.nonzero(m & isle)
            box = xs.min(), ys.min() - 3, xs.max() + 1, ys.max() + 1
            place = self.places.get("Giants' Isles")
            if place and box[0] < place[0] < box[2] and box[1] < place[1] < box[3]:
                half = math.ceil(max(place[0] - box[0], box[2] - place[0]))
                own["Giants' Isles"] = (half * 2, box[3] - box[1], round(place[1]) - box[1])
            else:
                lone.append(tuple(map(int, box)))
        if "Jann Oasis" in self.places:
            pieces["Jann Oasis"] = self.oasis()
            h, w = pieces["Jann Oasis"][1].shape
            own["Jann Oasis"] = (w + 2, h + 2, (h + 2) // 2)
        busy = self.road_mask(1) * 1.
        for x, y, h in self.mounts:
            busy[np.hypot((xx - x) / h, (yy - y + h * .5) / h) < 1] = .3
        calm = self.plan(own, busy, lone)
        land = self.shore(~self.sea & ~self.isle, 4)
        a, b, c = noise(shape, 44, 21), noise(shape, 30, 23), noise(shape, 22, 24)
        blow = (self.wind(41, 12, 1.2) - .5) * .22
        patches = (("salt", a > .55), ("sand", b > .66), ("rock", a < .22), ("orange", c > .84)) if sl else (("gold", a > .55), ("path", b > .64), ("cliff", c > .86))
        kinds = np.where(land, "white", "silt").astype(object)
        for i, (kind, where) in enumerate(patches):
            field = {"salt": a - .55, "sand": b - .66, "rock": .22 - a, "orange": c - .84, "gold": a - .55, "path": b - .64, "cliff": c - .86}[kind]
            kinds[land & self.ragged(field + blow > 0, 2.2, i)] = kind
        tone = np.where(land, (noise(shape, 26, 64) - .5) * 1.4 + self.dunes(71), 0)
        names = ["brown", "violet", "pale", "dark"]
        high, stuff = np.where(land, 2., 0), np.where(land, 2 if sl else 1, 0)
        kinds[isle] = "cliff"
        high[isle], stuff[isle] = 3, 1
        # the ranges
        blocks = np.zeros(shape, bool)
        for k, (w, h, up) in own.items():
            x, y = round(self.places[k][0]), round(self.places[k][1])
            blocks[max(0, y - up - 2):y - up + h + 2, max(0, x - w // 2 - 2):x - w // 2 + w + 2] = True
        rng = random.Random(8)
        peaks = []
        for chain, n, spread in MOUNTAINS:
            long = [math.dist(self.t(*p), self.t(*q)) for p, q in zip(chain, chain[1:])]
            for i in range(round(sum(long) / 2.6) if n > 9 else 13):
                u = rng.uniform(0, sum(long))
                for (p, q), d in zip(zip(chain, chain[1:]), long):
                    if u <= d:
                        break
                    u -= d
                (x0, y0), (x1, y1) = self.t(*p), self.t(*q)
                off = rng.gauss(0, .5), rng.gauss(0, .5)
                x = round(x0 + (x1 - x0) * u / d + off[0] * (spread * 1.5 if n > 9 else 13))
                y = round(y0 + (y1 - y0) * u / d + off[1] * (spread if n > 9 else 6))
                h = max(4.5, rng.uniform(9, 13) - math.hypot(*off) * 5)
                r = round(h * .8)
                if 2 < x < self.w - 2 and h < y < self.h + 4 and not (blocks[max(0, y - round(h) - 2):y + r // 2 + 1, max(0, x - r):x + r].any() or calm[max(0, y - round(h * .7)):y + 2, max(0, x - r // 2):x + r // 2].any()):
                    peaks.append((x, y, h))
        hills = self.range(peaks) * land * ~blocks
        ramp = ((196, 176, 172), (160, 128, 140), (112, 84, 92), (80, 40, 52), (56, 16, 28)) if sl else ((228, 172, 100), (184, 120, 60), (140, 80, 40), (100, 48, 20), (56, 24, 12))
        on = hills > .6
        high = np.where(on, high + hills, high)
        stuff[on] = 0
        self.drifts(tone, land & ~on & ~calm & ~blocks & ~self.forest & ~self.road_mask(3) & (kinds == "white"), 34)
        tone[self.shadow(np.where(land | isle, high, 0), 14, .8) & ~on] -= 1.3
        top = self.paint(kinds, self.water(tone, high))
        top[on] = self.slopes(hills, ramp)[on]
        px = self.lift(top, high, stuff, names)
        level = np.rint(high)
        # the forest, crown by crown
        glade = np.zeros(shape, bool)
        for k in ("El's Temple", "Humbleton", "Mines"):
            if k in self.places:
                x, y = self.places[k][:2]
                glade |= np.hypot((xx - x) / 10, (yy - y - 1) / 7.5) < 1
        glade = self.ragged(glade, 2, 12)
        woods = self.forest & land & ~on & ~glade
        edge = self.ragged(woods & ~blocks, 3, 9)
        leaf = self.paint(np.full(shape, "green", object), tone * 0)
        for y, x in zip(*np.nonzero(self.ragged(woods, 2, 10) & land & ~on & ~glade)):  # the shade under the leaves
            px[max(0, y - int(level[y, x])), x] = leaf[y, x]
        for x, y in self.scatter(edge & land & ~on, 3., 7, 16000):
            self.tree(px, x, y - int(level[y, x]) + 1, kind=2 if calm[y, x] else None)
        for k in self.names:  # each city's own green belt
            if self.places[k][2] in ("city", "town"):
                x, y = self.places[k][:2]
                belt = (np.hypot((xx - x) / 21, (yy - y) / 15) + (c - .5) * .5 < 1) & land & ~on & ~blocks & ~calm & ~self.road_mask(3)
                for u, v in self.scatter(belt, 3.6 if k != "Gulg" else 3., 9, 1500):
                    self.tree(px, u, v - int(level[v, u]) + 1, True)
        boxes = []
        for k, (w, h, up) in own.items():
            x, y = round(self.places[k][0]), round(self.places[k][1])
            boxes.append((x - w // 2 - 1, y - up - 1, x - w // 2 + w + 2, y - up + h + 2))
        self.start(px)
        self.tracks(high, boxes)
        rim = self.near(30, 10, 16)
        for k in sorted(pieces, key=lambda k: self.places[k][1]):
            self.mark(k, pieces[k], rim)
        if fire:
            x, y = fire[0], fire[1] - 7
            r = np.hypot(xx - x, (yy - y) * 1.15)
            warm = np.clip(1.1 - r / 13, 0, 1)[..., None] * .62
            own_ = self.items == self.number("Volcano")
            with self.item(self.number("Volcano")):
                self.px = np.where(own_[..., None], self.px, self.px * (1 - warm) + np.array((255, 125, 20)) * warm)
        if "Giants' Isles" in self.places:
            mill = self.drawn(self.DRAWN["mill"])
            self.mark("Giants' Isles", mill, rim, -5, -5)
            self.mark("Giants' Isles", mill, rim, 5, -1)

    def oasis(self):
        """The jann's tents round their pool."""
        w, h = 32, 25
        a, m = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)
        def put(piece, x, y):
            p, q = piece
            v, u = np.nonzero(q)
            ok = (v + y >= 0) & (v + y < h) & (u + x >= 0) & (u + x < w)
            a[v[ok] + y, u[ok] + x], m[v[ok] + y, u[ok] + x] = p[v[ok], u[ok]], True
        for what, x, y in (("pool", 9, 9), ("tent green", 12, 1), ("tent violet", 22, 4), ("tent red", 2, 4), ("tent violet", 0, 12), ("tent red", 23, 14), ("tent pale", 11, 18)):
            put(self.drawn(self.DRAWN[what]), x, y)
        return a, m

    def volcano(self, w=31, h=25):
        """A burning mountain: its crater open to us, fire running down its sides."""
        a, m = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)
        ramp = np.array(((206, 137, 80), (157, 93, 52), (113, 60, 32), (72, 36, 16), (40, 20, 12)), np.uint8)
        fire = np.array(((255, 255, 0), (255, 206, 8), (255, 161, 20), (242, 133, 20), (226, 97, 24), (170, 44, 8)), np.uint8)
        cx, rim, rng = w // 2, 6, np.random.default_rng(4)
        for y in range(rim, h):
            half = 6 + (w / 2 - 6.5) * ((y - rim) / (h - 1 - rim)) ** 1.25
            for x in range(w):
                u = (x - cx) / half
                if abs(u) <= 1:
                    spur = math.sin(u * 11 + math.sin(y * .35) * .8)
                    tone = 1.7 + u * 1.5 + spur * .9 + (rng.random() - .5) * .7
                    a[y, x], m[y, x] = ramp[int(np.clip(round(tone), 0, 4))], True
        yy, xx = np.mgrid[:h, :w]
        r = np.hypot((xx - cx) / 6.4, (yy - rim) / 3.1)
        a[r < 1.12], m[r < 1.12] = (230, 174, 133), True
        a[(r < 1.12) & (xx > cx + 2)] = (145, 85, 48)
        a[r < .86] = (85, 4, 0)
        lake = np.hypot((xx - cx) / 5., (yy - rim - .7) / 2.)
        a[lake < 1] = (242, 133, 20)
        a[lake < .72] = (255, 206, 8)
        a[lake < .4] = (255, 255, 0)
        for start, lean, end, turn in ((-3, -.42, h - 4, .0), (1, .1, h - 1, 1.5), (4, .42, h - 8, 3.)):  # the streams
            for y in range(rim + 2, end):
                x = cx + start + lean * (y - rim - 2) + math.sin(y * .7 + turn) * .9
                i = int(np.clip((y - rim - 2) / (h - rim - 2) * 5.4, 0, 5))
                for u in range(2 if y < rim + 7 or start == 1 and y < h - 4 else 1):
                    if m[y, min(w - 1, round(x) + u)]:
                        a[y, round(x) + u] = fire[min(5, i + u)]
        return a, m


def save(name, pixels, palette=None):
    """An 8-bit PNG with its rows unfiltered, all worldmapart.py reads."""
    im = Image.fromarray(np.asarray(pixels, np.uint8), "P" if palette is not None else "L")
    if palette is not None:
        im.putpalette(np.asarray(palette, np.uint8).tobytes())
    worldmapart.write_png(OUT / f"{name}.png", im.width, im.height, im.tobytes(), palette)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheets_ = {}
    for game, sheet, name in (("sl", "lands", "draj"), ("sl", "table", "tablelands"), ("wake", "table", "wake")):
        for wide in (False, True):
            look = Look(game, sheet, wide)
            look.living()
            land, marks, items, owner, info = look.pictures()
            size = "wide" if wide else "small"
            colours, index = np.unique(np.concatenate([land, marks]).reshape(-1, 3), axis=0, return_inverse=True)
            assert len(colours) <= 256
            index = index.reshape(2, look.h, look.w)
            save(f"{name}-{size}-land", index[0], colours)
            save(f"{name}-{size}-marks", index[1], colours)
            save(f"{name}-{size}-items", items)
            save(f"{name}-{size}-owner", owner)
            if sheet == "lands":
                ragged, tone = look.dust()
                save(f"dust-{size}-edge", np.clip(np.rint(ragged * 200 + 128), 0, 255))
                save(f"dust-{size}-tone", np.clip(np.rint(tone * 40), 0, 255))
            sheets_[f"{name}-{size}"] = info
    lines = ",\n".join(json.dumps(k) + ": " + json.dumps(v) for k, v in sheets_.items())
    (OUT / "places.json").write_text("{\n" + lines + "\n}\n", "utf-8")


if __name__ == "__main__":
    main()
