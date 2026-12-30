"""TRIAL: whole heads turned. A figure is drawn from the front, the side and behind; a head that turns right round to one side is
the head of another of those drawings on this one's shoulders, and the half-turned one between them is made of both. HEADS: a few head
shapes, known by the outline of the front view."""
import json
from pathlib import Path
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


def middle(spans):
    """Twice the column the skull is round: the crown's rows alone, for hair and a chin reach out."""
    rows = spans[1:4]
    return round(sum(a + b for a, b in rows) / len(rows))


def cut(rows, at, spans):
    """The head as [row][dots from left to right], each (column from the skull's middle, colour)."""
    X, Y = at; m = middle(spans) // 2
    return [{x - m: rows[Y + y][X + x] for x in range(a, b + 1) if rows[Y + y][X + x] is not None} for y, (a, b) in enumerate(spans)]


def faces(spans, face):
    m = middle(spans) // 2
    return {int(y): (a - m, b - m) for y, (a, b) in face.items()}


def between(near, far, share=.5):
    """The outline halfway from one head to the other, by row."""
    out = []
    for y in range(max(len(near), len(far))):
        one, two = (h[y] if y < len(h) and h[y] else None for h in (near, far))
        if not one or not two: one = two = one or two
        if not one: break
        mid = lambda pick: round(pick(one) * (1 - share) + pick(two) * share)
        out.append((mid(min), mid(max)))
    return out


def three_quarter(front, side, front_face, side_face):
    """Half turned from the front to the right: the front's face gone to the edge without its far side, the side's hair behind it."""
    out = []
    for y, (left, right) in enumerate(between(front, side)):
        f = front[y] if y < len(front) else {}; e = side[y] if y < len(side) else {}; row = {}
        if y in front_face:
            a, b = front_face[y]; face = [f[x] for x in range(a, b) if x in f]; edge = right - (1 if y in side_face and side_face[y][1] < max(e or {0: 0}) else 0)
            for k, dot in enumerate(reversed(face)):
                if edge - k >= left: row[edge - k] = dot
            start = edge - len(face)
            hair = [e[x] for x in sorted(e) if not (y in side_face and side_face[y][0] <= x <= side_face[y][1])] or [f[min(f)]]
            near = [f[x] for x in sorted(f) if x < a]
            if len(near) > 3: row.update(stretched(dict(enumerate(near)), left, start))  # (long hair round the face: its near side)
            else: row.update({x: hair[min(k, len(hair) - 1)] for k, x in enumerate(range(left, start + 1))})
            for x in range(edge + 1, right + 1): row[x] = f[max(f)]
        else: row = stretched(e if y > max(front_face) else f, left, right)
        out.append(row)
    return out


def quarter(front, side, front_face, side_face):
    """A little turned from the front to the right: the outline barely changed, the face a dot over."""
    out = []
    for y, (left, right) in enumerate(between(front, side, .2)):
        f = front[y] if y < len(front) else {}
        row = stretched(f or (side[y] if y < len(side) else {}), left, right)
        if y in front_face and f:
            a, b = front_face[y]
            hair = [f[x] for x in sorted(f) if x < a]
            for x in range(left, right + 1):
                if a + 1 <= x <= b + 1 and x - 1 in f: row[x] = f[x - 1]
                elif x <= a: row[x] = hair[min(len(hair) - 1, max(0, x - left))] if hair else f[min(f)]
        out.append(row)
    return out


def stretched(row, left, right):
    xs = sorted(row); n = right - left + 1
    if not xs: return {}
    return {left + k: row[xs[min(len(xs) - 1, k * len(xs) // n)]] for k in range(n)}


def past(side, behind, side_face):
    """Half turned from the side to behind: hair but for one dot of cheek at the edge."""
    out = []
    for y, (left, right) in enumerate(between(side, behind)):
        b = behind[y] if y < len(behind) else {}; e = side[y] if y < len(side) else {}; row = stretched(b or e, left, right)
        if y in side_face:
            first, last = side_face[y]; cheek = [e[x] for x in range(first, last + 1) if x in e]; keep = cheek[:2]
            for k, dot in enumerate(reversed(keep)): row[right - k] = dot
        out.append(row)
    return out


def flipped(head):
    return [{-x: d for x, d in row.items()} for row in head]


def on(rows, at, spans, head):
    """ROWS (as places, with room round them) with HEAD where its own was. Where the shoulders were behind the old one and not behind the
    new one, the shoulder goes on."""
    X, Y = at; m = middle(spans) // 2; wide = len(rows[0])
    out = [[None] + [None if d is None else (x, y, d) for x, d in enumerate(row)] + [None] for y, row in enumerate(rows)]
    def put(x, y, d):
        if 0 <= y < len(rows) and -1 <= x <= wide: out[y][x + 1] = None if d is None else (max(0, min(wide - 1, x)), y, d)
    for y, (a, b) in enumerate(spans):
        new = head[y] if y < len(head) else {}; new = {x + X + m: d for x, d in new.items()}
        row = rows[Y + y]; under = Y + y + 1
        for x in range(X + a, X + b + 1):
            if x in new: continue
            left = next((q for q in range(X + a - 1, X + a - 3, -1) if 0 <= q and row[q] is not None), None)
            right = next((q for q in range(X + b + 1, X + b + 3) if q < wide and row[q] is not None), None)
            if y < len(spans) - 4 or left is None and right is None: put(x, Y + y, None); continue
            low = rows[Y + len(spans)][x] if Y + len(spans) < len(rows) else None  # (the shoulder under the chin, dot by dot)
            near = min(abs(x - q) for q in (left, right) if q is not None)
            put(x, Y + y, low if near <= 2 or left is not None and right is not None else None)
        for x, d in new.items(): put(x, Y + y, d)
    return out


def looks(bodies, builds, h, n):
    """For the side numbered N (0 away, 1 east, 2 toward): [look, the other, half of each]."""
    ats = [corner(r, b) for r, b in zip(bodies, builds)]
    spans = [h['b'], h['e'], h['f']]; B, E, F = (cut(bodies[k], ats[k], spans[k]) for k in range(3))
    ff, ef = faces(h['f'], h['ff']), faces(h['e'], h['ef'])
    T, K = three_quarter(F, E, ff, ef), past(E, B, ef)
    Q = quarter(F, E, ff, ef)
    # (A neck goes about halfway to the side: nobody shows a whole side of the face from the front, or any more of it from behind.)
    heads = {2: (T, flipped(T), Q, flipped(Q)), 1: (T, K, T, K), 0: (K, flipped(K), K, flipped(K))}[n]
    return [on(bodies[n], ats[n], spans[n], head) for head in heads]
