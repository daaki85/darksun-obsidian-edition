"""wings.py SL_DIR: writes obsidian-edition/dsloader/wing-beats.zip, the drawings between the wyvern's own as it hovers.

The game has four of each side: wings down, up, coming down, level. Between them its wings leap up to 40 dots. For each
drawing between two, the wings of one of its own frames are bent to where points of them (the wrist, the tips of the
fingers) should be, by moving least squares, and laid over the body of the frame nearest to it. What is written is
where each dot comes from (frame, column, row), and no colour: dsloader/idle.py makes the frames from the player's own
picture, in either game. SL_DIR: Shattered Lands. Needs numpy. The four own frames stay as they are.
"""
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "obsidian-edition"))
from dsloader import art, gff, idle  # noqa: E402

WYVERN = 1204
FINE = 4  # (a dot is looked at in 4 x 4 places)
NEAR = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


class Frames:
    """The wyvern's own frames, -1 where nothing is drawn."""

    def __init__(self, picture):
        self.picture = picture
        self.rows = [np.array([[-1 if p is None else p for p in row] for row in art.decode_frame(picture, n)[2]])
                     for n in range(idle.frame_count(picture))]

    def __getitem__(self, n):
        return self.rows[n]

    def dots(self, n, part=None):
        """(x, y) of what is drawn of frame N, or of PART of it."""
        rows, columns = np.where(self[n] >= 0 if part is None else part & (self[n] >= 0))
        return [(int(x), int(y)) for x, y in zip(columns, rows)]


def bend(before, after, at):
    """Where the points AT go when the points BEFORE go to AFTER: moving least squares, each place turned and sized as
    those near it are (Schaefer, McPhail and Warren, 2006)."""
    before, after = np.array(before, float), np.array(after, float)
    shape, at = at.shape, at.reshape(-1, 2)
    weight = 1 / (((at[:, None] - before[None]) ** 2).sum(-1) + 1e-4) ** 1.6
    total = weight.sum(1, keepdims=True)
    from_, to = weight @ before / total, weight @ after / total
    p, q, x = before[None] - from_[:, None], after[None] - to[:, None], at - from_
    size = (weight * (p ** 2).sum(-1)).sum(1)
    a = (weight[..., None] * p * q).sum((1, 2)) / size
    b = (weight * (p[..., 0] * q[..., 1] - p[..., 1] * q[..., 0])).sum(1) / size
    return (np.stack([a * x[:, 0] - b * x[:, 1], b * x[:, 0] + a * x[:, 1]], 1) + to).reshape(shape)


def bent(frames, n, part, before, after, size):
    """{(x, y): (N, column, row)}: PART of frame N with its points BEFORE at AFTER, on a sheet of SIZE."""
    width, height = size
    step = (np.arange(FINE) + .5) / FINE - .5
    x, y = np.meshgrid(np.arange(width), np.arange(height))
    places = np.stack([x[..., None, None] + np.tile(step, (FINE, 1)), y[..., None, None] + np.tile(step, (FINE, 1)).T], -1)
    source, rows = np.rint(bend(after, before, places)).astype(int), frames[n]
    sx, sy = source[..., 0], source[..., 1]
    inside = (sx >= 0) & (sx < rows.shape[1]) & (sy >= 0) & (sy < rows.shape[0])
    sx, sy = np.clip(sx, 0, rows.shape[1] - 1), np.clip(sy, 0, rows.shape[0] - 1)
    drawn = inside & part[sy, sx] & (rows[sy, sx] >= 0)
    out = {}
    for y, x in zip(*np.where(drawn.sum((2, 3)) >= FINE * FINE / 2)):
        seen = [(int(a), int(b)) for a, b in zip(sx[y, x][drawn[y, x]], sy[y, x][drawn[y, x]])]
        colour = Counter(int(rows[b, a]) for a, b in seen).most_common(1)[0][0]
        out[int(x), int(y)] = (n, *Counter(at for at in seen if rows[at[1], at[0]] == colour).most_common(1)[0][0])
    return out


def tidy(dots):
    """DOTS without loose ones (three or fewer on their own), and with one-dot holes shut."""
    dots, left = dict(dots), set(dots)
    pieces = []
    while left:
        todo = [left.pop()]
        piece = set(todo)
        while todo:
            x, y = todo.pop()
            for at in ((x + i, y + j) for i, j in NEAR):
                if at in left:
                    left.remove(at)
                    piece.add(at)
                    todo.append(at)
        pieces.append(piece)
    for piece in pieces:
        if len(piece) <= 3 and len(pieces) > 1:
            for at in piece:
                del dots[at]
    for x, y in sorted({(x + i, y + j) for x, y in dots for i, j in NEAR} - set(dots)):
        if all((x + i, y + j) in dots for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            dots[x, y] = dots[x + 1, y]
    return dots


# Every place below is counted from the body: across from its middle and down from the head's top (from behind) or its
# eye (the others). A drawing between two: the frame its wings come from, the one its body comes from, where the points go.

class Behind:
    """Seen from behind. The points: shoulder, wrist, knuckle, three tips, the thumb's end, hip."""
    MIDDLE, SHEET = (36, 26), (73, 72)
    AXIS, HEAD, LEGS = {7: 20, 8: 23, 9: 31, 10: 31}, {7: 0, 8: 20, 9: 7, 10: 0}, {7: 22, 8: 39, 9: 25, 10: 19}
    POINTS = {7: [(2, 8), (9, 14), (14, 16), (20, 33), (18, 36), (14, 30), (9, 27), (3, 21)],
              8: [(5, 8), (9, 4), (11, -6), (21, -18), (23, -12), (21, 0), (13, 15), (4, 18)],
              9: [(3, 7), (11, 5), (17, 0), (31, -7), (31, -1), (31, 8), (13, 15), (4, 17)],
              10: [(3, 8), (11, 12), (20, 14), (31, 14), (31, 20), (23, 22), (12, 20), (3, 19)]}
    ROUND = (
        ("nearly down", 10, 10, [(3, 8), (10.5, 13), (18.5, 15.5), (29, 22), (29, 28), (21, 26), (11, 23), (3, 19)]),
        ("lower", 7, 7, [(3, 8), (9.5, 14), (16, 15.5), (25.5, 27.5), (24, 31), (18, 28), (10, 25.5), (3, 20)]),
        7,
        ("lifting", 7, 7, [(2, 8), (10, 11), (16, 12), (25, 28), (23, 32), (18, 29), (11, 25), (3, 21)]),
        ("half up", 10, 10, [(3, 8), (11, 8), (18.5, 8), (28, 14.5), (28, 20.5), (21, 22), (13, 21), (3, 19)]),
        ("nearly up", 9, 8, [(4, 8), (10, 5), (15, -1), (28, -5), (29, 1), (26, 10), (13, 18), (4, 18)]),
        8,
        ("opening", 8, 8, [(5, 8), (9.5, 4), (13, -4.5), (25, -15.5), (27, -9), (25, 2), (13, 15), (4, 18)]),
        ("wide", 9, 9, [(4, 7), (10.5, 4.5), (15, -2), (29, -11.5), (30, -5), (29, 5), (13, 15), (4, 17)]),
        9,
        ("sinking", 9, 9, [(3, 7), (11, 8.5), (18.5, 6.5), (32, 3), (32, 9), (29, 16), (13, 17.5), (4, 18)]),
        10)
    RISE = (36, 36, 37, 37, 36, 35, 35, 34, 34, 34, 34, 35)  # (how high over the ground the head's top is)

    def __init__(self, frames):
        self.frames = frames

    def own(self, n):
        return self.laid(n, self.frames.dots(n))

    def laid(self, n, dots):
        return {(x - self.AXIS[n] + self.MIDDLE[0], y - self.HEAD[n] + self.MIDDLE[1]): (n, x, y) for x, y in dots}

    def between(self, _, wings, body, points):
        axis, head = self.AXIS[body], self.HEAD[body]
        dots = [(abs(x - axis), x, y) for x, y in self.frames.dots(body)]
        out = self.laid(body, [(x, y) for off, x, y in dots
                               if y >= self.LEGS[body] and off <= 8 or off <= 2 and y >= head + 7])
        axis, head = self.AXIS[wings], self.HEAD[wings]
        rows, columns = np.mgrid[:self.frames[wings].shape[0], :self.frames[wings].shape[1]]
        for side in (-1, 1):
            off = (columns - axis) * side
            part = (off >= 2) & ~((rows >= self.LEGS[wings]) & (off <= (2 if wings == 7 else 7)))
            part &= ~((rows < head + 7) & (off <= 5))
            if wings == 7:
                part &= ~((rows >= 23) & (off <= 7))  # (its claws)
            before = [(axis + side * x, head + y) for x, y in self.POINTS[wings]] + [(axis, head + 8), (axis, head + 19)]
            after = [(self.MIDDLE[0] + side * x, self.MIDDLE[1] + y) for x, y in points + [(0, 8), (0, 19)]]
            out.update((at, dot) for at, dot in bent(self.frames, wings, part, before, after, self.SHEET).items()
                       if abs(at[0] - self.MIDDLE[0]) > 1)
        head = self.HEAD[body]
        out.update(self.laid(body, [(x, y) for off, x, y in dots if off <= 1 or y < head + 7 and off <= 5]))
        return out


class Before:
    """Seen from the front. The points: the wing's root behind, its first finger's end, the wrist, its root before, three
    tips from behind to the front, the thumb."""
    MIDDLE, SHEET = (36, 46), (73, 62)
    AXIS, FOOT, EYE = {3: 24.5, 4: 22.5, 5: 30.5, 6: 30.5}, {3: 24, 4: 23, 5: 31, 6: 31}, {3: 28, 4: 41, 5: 23, 6: 24}
    CLAWS = {3: (20, 7), 4: (31, 7), 5: (16, 7), 6: (17, 8)}  # (from which row, how far from the middle)
    POINTS = {3: [(2.5, -18), (10.5, -15), (9.5, -6), (3, -11), (20.5, -9), (24.5, 5), (22.5, 9), (13.5, 3)],
              4: [(2.5, -19), (11.5, -27), (9.5, -13), (3.5, -11), (18.5, -37), (21.5, -41), (22.5, -36), (15.5, -18)],
              5: [(2.5, -15), (12.5, -18), (11.5, -3), (2.5, -8), (24.5, -20), (29.5, -19), (30.5, -13), (21.5, -3)],
              6: [(2.5, -16), (12.5, -15), (10.5, -2), (2.5, -9), (23.5, -12), (28.5, -7), (30.5, 3), (18.5, 5)]}
    ROUND = (
        ("nearly down", 6, 6, [(2.5, -16.5), (12, -15), (10.5, -3), (2.5, -9), (23, -10.5), (28, -2), (29, 7), (17.5, 6)]),
        ("lower", 3, 3, [(2.5, -17.5), (11, -15), (10, -5), (3, -10.5), (21.5, -10), (26.5, 3), (25.5, 8), (15, 4.5)]),
        3,
        ("lifting", 3, 3, [(2.5, -18), (11.5, -17), (10, -8), (3, -11), (21.5, -13), (26.5, 0), (25.5, 4.5), (15.5, 0)]),
        ("half up", 6, 4, [(2.5, -17), (12.5, -19.5), (10.5, -6), (2.5, -9), (22.5, -19), (28, -14), (30, -5), (18.5, -2)]),
        ("nearly up", 5, 4,
         [(2.5, -18.5), (12.5, -24), (10.5, -10), (3, -11), (22.5, -29), (27.5, -30), (28.5, -23), (19.5, -9)]),
        4,
        ("opening", 4, 4, [(2.5, -18), (12, -24), (10, -10), (3, -10), (21.5, -33), (25.5, -36), (27, -30), (18, -14)]),
        ("wide", 5, 4, [(2.5, -16), (12.3, -21), (11, -6), (2.5, -8.5), (24, -27), (29, -28), (30.5, -22), (21, -8)]),
        5,
        ("sinking", 5, 5,
         [(2.5, -15.5), (12.5, -16.5), (11, -2.5), (2.5, -8.5), (24.5, -16), (29.5, -14), (31, -6.5), (21, 0)]),
        6)
    RISE = (8, 8, 9, 9, 8, 7, 7, 6, 6, 6, 6, 7)  # (the eye's)

    def __init__(self, frames):
        self.frames = frames

    def own(self, n):
        return self.laid(n, self.frames.dots(n))

    def laid(self, n, dots):
        return {(x - self.FOOT[n] + self.MIDDLE[0], y - self.EYE[n] + self.MIDDLE[1]): (n, x, y) for x, y in dots}

    def between(self, _, wings, body, points):
        dots = [(x - self.FOOT[body], x, y) for x, y in self.frames.dots(body)]
        row, far = self.CLAWS[body]
        out = self.laid(body, [(x, y) for off, x, y in dots if abs(off) <= far and y >= row])
        axis, eye, shift = self.AXIS[wings], self.EYE[wings], self.AXIS[wings] - self.FOOT[wings]
        rows, columns = np.mgrid[:self.frames[wings].shape[0], :self.frames[wings].shape[1]]
        row, far = self.CLAWS[wings]
        for side in (-1, 1):
            off = (columns - axis) * side
            part = (off >= 1.5) & ~((rows >= row) & (off <= far + (2 if wings > 4 else 0))) & ~((rows >= eye - 4) & (off <= 6))
            part &= ~((off < 4) & (rows < eye + self.POINTS[wings][0][1]))  # (the tail)
            before = [(axis + side * x, eye + y) for x, y in self.POINTS[wings]] + [(axis, eye - 17), (axis, eye - 9)]
            after = [(self.MIDDLE[0] + shift + side * x, self.MIDDLE[1] + y) for x, y in points + [(0, -17), (0, -9)]]
            out.update((at, dot) for at, dot in bent(self.frames, wings, part, before, after, self.SHEET).items()
                       if (at[0] - self.MIDDLE[0] - shift) * side > 1)
        eye = self.EYE[body]
        out.update(self.laid(body, [(x, y) for off, x, y in dots
                                    if -2 <= off <= (2 if body == 3 else 1) and y <= eye - 4 or y > eye - 4 and abs(off) <= 6]))
        return out


class Beside:
    """Seen from the side: the far wing, the body before it, the near wing before both. A wing's points have names, and one
    that isn't named in a drawing between two stays where its frame has it."""
    MIDDLE, SHEET = (31, 40), (66, 64)
    EYE = {11: 12, 12: 35, 13: 36, 14: 20}
    NECK = [(39, 2.6), (44, 4.4), (53, 10.5), (53, 12.6), (48, 12.6), (43.6, 9), (40, 5)]  # (11's: before the near wing)
    NEAR = {11: [(19.5, 4.6), (38.6, 4.6), (40, 7.6), (43, 9.6), (47, 12.5), (52, 12.6), (54, 16), (57, 32), (43, 36),
                 (24, 31), (20.5, 20), (20.5, 18), (24, 16.5), (23, 14.6), (21.6, 11), (19.5, 8.4)],
            12: [(24.5, 17.5), (29.5, 17.5), (29.5, 19.5), (42, 19.6), (42.6, 16.5), (46, 16.6), (50, 14), (54, 10.4),
                 (58, 16.5), (49, 24.6), (45, 25.6), (42, 26.6), (34, 29.6), (24, 31), (26.5, 22)],
            13: [(43.5, 24.5), (46, 24.5), (50, 26), (59.5, 20.4), (61, 20.5), (61, 23), (52, 30), (48, 31.6), (44.5, 31.6),
                 (40.5, 28.6), (38, 29), (38, 27.6), (43.5, 26)],
            14: [(19.5, 17.6), (32, 15.5), (38.6, 15.5), (40, 18.5), (53.5, 18.6), (54, 23.5), (63, 22.4), (60, 26),
                 (57, 27.5), (50, 27.5), (47, 30), (30, 30.5), (29, 28), (22.5, 24.6), (27, 22), (22.6, 20.6)]}
    FAR = {11: [(42.4, -1), (50, -1), (57.6, 6), (57, 7.6), (50, 4.6), (46, 3.6), (45, 4.6), (41.6, 4.4), (41.6, 2.6),
                (42.4, 1.6)],
           12: [(-1, -1), (64, -1), (64, 19.5), (-1, 19.5)], 13: [(18.5, -1), (64, -1), (64, 25.5), (18.5, 25.5)],
           14: [(23.5, -1), (64, -1), (64, 12.5), (23.5, 12.5)]}
    NEAR_POINTS = {
        11: {"front": (38, -6), "back": (24, -5), "wrist": (44, 2), "thumb": (21, 7), "third": (25, 17), "second": (43, 21),
             "first": (55, 19)},
        12: {"front": (42, -8), "back": (26, -5), "wrist": (43, -13), "thumb": (25, -17), "first": (54, -24),
             "lower": (57, -18)},
        13: {"front": (39, -8), "wrist": (45, -9), "elbow": (45, -5), "second": (44, -11), "first": (60, -15)},
        14: {"front": (38, -3), "back": (24, 0), "wrist": (46, 0), "thumb": (23, 4), "third": (30, 9), "second": (46, 9),
             "first": (61, 3)}}
    FAR_POINTS = {
        11: {"root": (43, -10), "middle": (47, -11), "first": (56, -6)},
        13: {"front": (37, -10), "back": (28, -10), "wrist": (40, -15), "thumb": (20, -11), "third": (26, -22),
             "second": (44, -32), "first": (57, -36), "lower": (54, -22)},
        14: {"front": (38, -8), "back": (26, -8), "third": (34, -16), "second": (49, -20), "first": (60, -20),
             "lower": (58, -13)}}
    # (the frame of the near wing and of the body, the near wing's points, the far wing's frame, its points)
    ROUND = (
        ("nearly down", 14, {"wrist": (45.5, 1), "thumb": (22.5, 5), "third": (28.5, 12), "second": (45, 13.5), "first": (60, 8)},
         14, {"third": (35, -13.5), "second": (49, -16), "first": (60, -15), "lower": (57.5, -10.5)}),
        ("lower", 11, {"wrist": (44.5, 1.5), "thumb": (21.5, 6), "third": (27, 15), "second": (44, 18), "first": (58, 14.5)},
         11, {"middle": (48, -12.5), "first": (58, -9)}),
        11,
        ("lifting", 11, {"wrist": (44, 0), "thumb": (21.5, 5), "third": (27, 14), "second": (44, 17), "first": (57, 15)},
         11, {"middle": (48, -13), "first": (58, -10)}),
        ("half up", 14, {"front": (38, -4.5), "wrist": (45.5, -4), "thumb": (23, 1.5), "third": (31.5, 5), "second": (46.5, 4),
                         "first": (60.5, 2)},
         14, {"front": (38, -10), "third": (33, -18), "second": (47.5, -21), "first": (58.5, -21), "lower": (57, -15)}),
        ("nearly up", 13, {"wrist": (44.7, -10), "elbow": (45, -6), "second": (43.5, -12.5), "first": (59.5, -14)},
         13, {"wrist": (41, -15.5), "thumb": (21, -12), "third": (26, -20.5), "second": (43, -29), "first": (57, -31),
              "lower": (54, -19)}),
        12,
        ("opening", 12, {"wrist": (43.5, -12), "thumb": (26, -15), "first": (56, -21), "lower": (58.5, -16)},
         13, {"wrist": (41.5, -15.5), "thumb": (21, -13), "third": (26, -22.5), "second": (43.5, -32), "first": (56.5, -36),
              "lower": (53, -22)}),
        13,
        ("sinking", 13, {"wrist": (45, -7), "elbow": (45, -3.5), "second": (44, -9), "first": (61, -10)},
         13, {"wrist": (39.5, -13.5), "thumb": (20.5, -10), "third": (28, -19), "second": (46, -27), "first": (58.5, -31),
              "lower": (55.5, -19)}),
        ("nearly level", 14, {"front": (38, -4), "wrist": (45.7, -2), "thumb": (23, 2), "third": (31, 4.5),
                              "second": (45.5, 4.5), "first": (61.5, -1)},
         14, {"front": (38, -10), "third": (32.5, -18.5), "second": (48, -24), "first": (60, -26), "lower": (57.5, -17)}),
        14)
    RISE = (14, 14, 15, 15, 14, 13, 13, 12, 12, 12, 12, 13)  # (the eye's)

    def __init__(self, frames):
        self.frames = frames
        self.near = {n: self.inside(n, corners) for n, corners in self.NEAR.items()}
        self.near[11] &= ~self.inside(11, self.NECK)
        self.far = {n: self.inside(n, corners) & ~self.near[n] for n, corners in self.FAR.items()}

    def inside(self, n, corners):
        """The dots of frame N in the area CORNERS go round."""
        rows, columns = np.mgrid[:self.frames[n].shape[0], :self.frames[n].shape[1]]
        part = np.zeros(rows.shape, bool)
        for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
            if ay != by:
                part ^= ((ay > rows) != (by > rows)) & (columns < (bx - ax) * (rows - ay) / (by - ay) + ax)
        return part

    def own(self, n):
        return self.laid(n, self.frames.dots(n))

    def laid(self, n, dots):
        return {(x, y - self.EYE[n] + self.MIDDLE[1]): (n, x, y) for x, y in dots}

    def wing(self, n, part, before, after):
        return bent(self.frames, n, part, [(x, y + self.EYE[n]) for x, y in before.values()],
                    [(x, y + self.MIDDLE[1]) for x, y in {**before, **after}.values()], self.SHEET)

    def between(self, _, near, near_points, far, far_points):
        out = self.wing(far, self.far[far], self.FAR_POINTS[far], far_points)
        body = self.frames.dots(near, ~self.near[near] & ~self.far[near])
        out.update(self.laid(near, body))
        out.update(self.wing(near, self.near[near], self.NEAR_POINTS[near], near_points))
        out.update(self.laid(near, [(x, y) for x, y in body if x >= 51 and y >= self.EYE[near] - 3]))  # (its head)
        return out


def rounds(frames):
    """{side: [(an own frame's number or a drawing's name, its dots, its foot point)]}"""
    out = {}
    for name, view in (("away", Behind), ("toward", Before), ("side", Beside)):
        view, beats = view(frames), []
        for what, rise in zip(view.ROUND, view.RISE):
            dots = view.own(what) if isinstance(what, int) else tidy(view.between(*what))
            left, top = min(x for x, _ in dots), min(y for _, y in dots)
            beats.append((what if isinstance(what, int) else what[0], {(x - left, y - top): dot for (x, y), dot in dots.items()},
                          (view.MIDDLE[0] - left, view.MIDDLE[1] + rise - top)))
        out[name] = beats
    return out


def runs(dots):
    """DOTS as [row, column, frame, its row, its column, how many side by side]."""
    out = []
    for (x, y), (n, sx, sy) in sorted(dots.items(), key=lambda dot: dot[0][::-1]):
        if out and out[-1][0] == y and out[-1][1] + out[-1][5] == x and out[-1][2:4] == [n, sy] and out[-1][4] + out[-1][5] == sx:
            out[-1][5] += 1
        else:
            out.append([y, x, n, sy, sx, 1])
    return out


def main():
    objects = gff.read_gff(Path(sys.argv[1], "SEGOBJEX.GFF").read_bytes())
    picture = objects["BMP ", WYVERN]
    made = {"frames": [idle.frame_size(picture, n) for n in range(idle.frame_count(picture))]}
    for side, beats in rounds(Frames(picture)).items():
        made[side] = [{"frame": what, "foot": foot} if isinstance(what, int) else
                      {"name": what, "foot": foot, "size": [max(x for x, _ in dots) + 1, max(y for _, y in dots) + 1], "runs": runs(dots)}
                      for what, dots, foot in beats]
    out = REPO / "obsidian-edition" / "dsloader" / "wing-beats.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("wyvern.json", (2026, 1, 1, 0, 0, 0)), json.dumps(made, separators=(",", ":")),
                   zipfile.ZIP_DEFLATED)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
