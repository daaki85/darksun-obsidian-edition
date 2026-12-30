"""TRIAL: turned faces for a few heads (HEADS, by the outline of the front view), each frame made of the player's own dots."""
import json
from pathlib import Path
from .idlebreath import chin
MARGIN = 1
HEADS = json.loads((Path(__file__).parent / 'facing.json').read_text())


def corner(rows, one):
    y = one.top
    while y not in one.body: y += 1
    return min(x for x in range(one.body[y][0], one.body[y][1] + 1) if rows[y][x] is not None), y


def outline(rows, one):
    x0, y0 = corner(rows, one)
    return [[one.body[y][0] - x0, one.body[y][1] - x0] for y in range(y0, y0 + 5) if y in one.body]


def known(rows, one):
    mine = outline(rows, one)
    return next((h for h in HEADS if h['outline'] == mine), None)


def wide(rows, moves, source):
    """ROWS as places with a margin, with the dots of MOVES {(x, y): colour}."""
    out = [[None] + [None if d is None else (x, y, d) for x, d in enumerate(row)] + [None] for y, row in enumerate(rows)]
    for (x, y), dot in moves.items():
        if 0 <= y < len(rows) and -1 <= x <= len(rows[0]): out[y][x + 1] = None if dot is None else (max(0, min(x, len(rows[0]) - 1)), y, dot)
    return out


def ints(d): return {int(k): v for k, v in d.items()}


def front(rows, h, at, way, step):
    X, Y = at; got, s = {}, 1 if step == 1 else h['full']; L, R = (n + X for n in h['edge']); face_rows = ints(h['front']); last = max(face_rows)
    def dot(x, y): return rows[y][x] if 0 <= x < len(rows[0]) else None
    for y, (a, b) in face_rows.items():
        a, b = a + X, b + X; chinrow = y == last; y0 = y; y += Y; hy = y - 1 if chinrow else y
        face = list(range(a, b + 1)) if way > 0 else list(range(b, a - 1, -1)); start = face[0]
        if step == 2: face = face[:-1]
        near = start - way; hair = dot(near, hy)
        if hair is None: hair = dot(start, hy)
        far = R if way > 0 else L
        for k in range(s):
            d = dot(near - way * (k % 2), hy); got[start + way * k, y] = hair if d is None else d
        end = None
        for k, x in enumerate(face):
            to = start + way * (s + k)
            if (to - far) * way > (1 if step == 2 and y0 == h['nose'] else 0): break
            got[to, y] = dot(x, y); end = to
        if step == 2 and y0 == h['nose'] and end is not None: got[end, y] = dot((a + b) // 2, y)
    return got


def side(rows, front_rows, h, at, fat, step):
    got = {}; fr = ints(h['front'])
    for y, (a, b) in ints(h['side']).items():
        if y + h['dy'] not in fr: continue
        fa, fb = (n + fat[0] for n in fr[y + h['dy']]); a, b = a + at[0], b + at[0]
        x0 = a - (0 if step == 1 else 1 if h['full'] == 2 else 2); n = b - x0 + 1
        for k, x in enumerate(list(range(fa, fb + 1))[:n - 1 if step == 1 else n]): got[x0 + k, y + at[1]] = front_rows[y + h['dy'] + fat[1]][x]
    return got


def hidden(rows, h, at, step):
    got = {}
    for y, (a, b) in ints(h['side']).items():
        a, b, y = a + at[0], b + at[0], y + at[1]; hair = [x for x in (a - 1, a - 2) if rows[y][x] is not None]
        for x in range(b, a - 1, -1): got[x, y] = rows[y][x - step] if x - step >= a else rows[y][hair[(a - (x - step) - 1) % len(hair)]]
    return got


def back(rows, one, front_rows, h, at, fat, way, step):
    """From behind a cheek comes round at the edge."""
    got = {}
    for y, (a, b) in ints(h['front']).items():
        if step == 1 and y != h['nose'] or y + at[1] not in one.body or y - min(ints(h['front'])) > 3: continue
        l, r = one.body[y + at[1]]
        if r - l > h['edge'][1] - h['edge'][0] + 1: continue
        got[r if way > 0 else l, y + at[1]] = front_rows[y + fat[1]][a + fat[0] + 1 if way < 0 else b + fat[0] - 1]
    return got


def looks(bodies, builds, h, n):
    """For the side numbered N (0 away, 1 east, 2 toward): [look, the other, half of each]."""
    ats = [corner(r, b) for r, b in zip(bodies, builds)]; rows = bodies[n]
    if n == 2: made = [front(rows, h, ats[2], w, s) for s in (2, 1) for w in (1, -1)]
    elif n == 1: made = [m for s in (2, 1) for m in (side(rows, bodies[2], h, ats[1], ats[2], s), hidden(rows, h, ats[1], s))]
    else: made = [back(rows, builds[0], bodies[2], h, ats[0], ats[2], w, s) for s in (2, 1) for w in (1, -1)]
    return [wide(rows, m, None) for m in made]
