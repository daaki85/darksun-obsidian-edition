"""Heads that turn as a figure stands (idlepeople.py). A person is drawn from the front, from the side and from behind, and a head turned
halfway to one side is made of two of those: the face of the one, moved to the edge, and the hair, hood or helmet of the other.

facing.json holds the head shapes, measured by hand: the first and last column of the head in each row, seen from the front (f), the
side (e) and behind (b), and of the face in it (ff, ef), counted from the crown's first dot. No dot of the games is in it. A figure's shape
is known by the outline of its front view (outline). Under those rows, between the shoulders, come the chin and the beard (c), and other ones for
the heads that have them (beards, by digest): they go with the head too. Who has none of them moves the head aside as it is."""

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

HEADS: List[Dict[str, Any]] = json.loads((Path(__file__).parent / "facing.json").read_text())
CROWN = 5  # rows: the outline a shape is known by
UNLIKE = 18  # (dots of the side and the back that don't fit the shape: a snout, a beard)
FAR = 2  # (columns a face goes, one at a time: two eyes stand two apart, and one that went as far at once would seem to stay)
CHIN = 4  # rows: where the shoulders may show beside the head

Rows = Sequence[Sequence[Optional[int]]]
Span = Sequence[int]
Head = List[Dict[int, int]]  # by row: the colour at each column from the skull's middle


def corner(rows: Rows, one) -> Tuple[int, int]:
    """The crown's first dot in ROWS, of the figure idlepeople.build measured as ONE."""
    y = one.top
    while y not in one.body:
        y += 1
    return min(x for x in range(one.body[y][0], one.body[y][1] + 1) if rows[y][x] is not None), y


def outline(rows: Rows, one) -> List[List[int]]:
    left, top = corner(rows, one)
    return [[one.body[y][0] - left, one.body[y][1] - left] for y in range(top, top + CROWN) if y in one.body]


def unlike(rows: Rows, one, spans: Sequence[Span], beside: Sequence[int]) -> int:
    """How many dots of ROWS don't fit a head's SPANS: gaps in it, and dots BESIDE it (so many columns past its last one)."""
    left, top = corner(rows, one)

    def filled(x: int, y: int) -> bool:
        return top + y < len(rows) and 0 <= left + x < len(rows[0]) and rows[top + y][left + x] is not None
    return sum(not filled(x, y) for y, (a, b) in enumerate(spans) for x in range(a, b + 1)) + sum(
        filled(b + n if n > 0 else a + n, y) for y, (a, b) in enumerate(spans[:6]) for n in beside)


def known(bodies: Sequence[Rows], builds: Sequence) -> Optional[Dict[str, Any]]:
    """The head shape of a figure, by its three views (behind, side, front), if it is one of HEADS."""
    mine = outline(bodies[2], builds[2])
    shape = next((h for h in HEADS if h["outline"] == mine), None)
    if shape and unlike(bodies[1], builds[1], shape["e"], (1, 2, 3)) + unlike(bodies[0], builds[0], shape["b"], (-1, 1)) >= UNLIKE:
        return None
    return shape


def digest(front: Rows, at: Tuple[int, int], shape: Dict[str, Any]) -> str:
    """What tells one head of a SHAPE from the others."""
    left, top = at
    return hashlib.sha256(repr([list(front[top + y][left + a:left + b + 1]) for y, (a, b) in enumerate(shape["f"])]).encode()).hexdigest()[:12]


def hanging(front: Rows, at: Tuple[int, int], shape: Dict[str, Any]) -> Dict[int, Span]:
    """The rows of chin and beard under the head at AT of a FRONT view, with the first and last column of each."""
    return {int(y): span for y, span in shape.get("beards", {}).get(digest(front, at, shape), shape.get("c", {})).items()}


def along(rows: Rows, drawn: List[list], at: Tuple[int, int], hangs: Dict[int, Span], by: int) -> List[list]:
    """DRAWN, the places of ROWS (on), with what HANGS from the head gone BY columns with it. Where it was, the clothes beside it go on."""
    left, top = at
    for y, (a, b) in ((top + y, span) for y, span in hangs.items() if top + y < len(rows)):
        row, wide = rows[y], len(rows[y])

        def put(x: int, source: int) -> None:
            if 0 <= x < wide and 0 <= source < wide and row[source] is not None:
                drawn[y][x + 1] = source, y, row[source]
        first, last = left + a, left + b
        for x in range(first, first + by) if by > 0 else range(last + by + 1, last + 1):
            put(x, first - 1 if by > 0 else last + 1)
        for x in range(first, last + 1):
            put(x + by, x)
    return drawn


def middle(spans: Sequence[Span]) -> int:
    """The column of the skull's middle (of two, the left one): by the rows under the crown's first alone, for hair and a chin reach out."""
    return twice(spans) // 2


def twice(spans: Sequence[Span]) -> int:
    rows = spans[1:4]
    return round(sum(a + b for a, b in rows) / len(rows))


def cut(rows: Rows, at: Tuple[int, int], spans: Sequence[Span]) -> Head:
    (left, top), mid = at, middle(spans)
    return [{x - mid: dot for x in range(a, b + 1) if (dot := rows[top + y][left + x]) is not None} for y, (a, b) in enumerate(spans)]


def faces(spans: Sequence[Span], face: Dict[str, Span]) -> Dict[int, Tuple[int, int]]:
    mid = middle(spans)
    return {int(y): (a - mid, b - mid) for y, (a, b) in face.items()}


def between(near: Head, far: Head, share: float) -> List[Tuple[int, int]]:
    """The outline SHARE of the way from one head to the other, by row."""
    out = []
    for y in range(max(len(near), len(far))):
        one, two = (head[y] if y < len(head) else {} for head in (near, far))
        one, two = one or two, two or one
        if not one:
            break
        out.append((round(min(one) * (1 - share) + min(two) * share), round(max(one) * (1 - share) + max(two) * share)))
    return out


def row_of(head: Head, y: int) -> Dict[int, int]:
    return head[y] if y < len(head) else {}


def stretched(row: Dict[int, int], left: int, right: int) -> Dict[int, int]:
    """ROW's dots over the columns LEFT to RIGHT."""
    xs, wide = sorted(row), right - left + 1
    return {left + n: row[xs[n * len(xs) // wide]] for n in range(wide)} if xs else {}


def swung(row: Dict[int, int], left: int, right: int, by: int) -> Dict[int, int]:
    """ROW's dots gone BY columns to the right, over the columns LEFT to RIGHT: what goes over the edge is hidden, and the two outermost on the
    near side show more of the same."""
    xs = sorted(row)
    out = {x + by: dot for x, dot in row.items() if left <= x + by <= right}
    out.update({x: row[xs[(xs[0] + by - x) % min(2, len(xs))]] for x in range(left, min(xs[0] + by, right + 1))})
    out.update({x: row[xs[-1]] for x in range(max(left, xs[-1] + by + 1), right + 1)})
    return out


def turned(front: Head, side: Head, front_face: Dict[int, Tuple[int, int]], side_face: Dict[int, Tuple[int, int]], share: float, by: int, both_eyes: bool = True) -> Head:
    """Turned from the front to the right, the outline SHARE of the way to the side's: every dot of the face goes BY columns, the eyes
    with the rest of it, and what goes over the edge is hidden (of the face, no more than its last
    column, for BOTH_EYES to stay in sight). The hair opens behind it and closes before it; halfway, none is left beyond the face."""
    out: Head = []
    last = None
    for y, (left, right) in enumerate(between(front, side, share)):
        f, e = row_of(front, y), row_of(side, y)
        if f and y in front_face:
            far = front_face[y][1] + by
            right = min(right, far) if share >= .5 else min(right, last + 1) if last is not None and y >= CROWN - 2 else right
            right = max(right, min(far - 1, max(f))) if both_eyes else right
        last = right
        if y not in front_face or not f:
            out.append(swung(f, left, right, by) if f else stretched(e, left, right))
            continue
        a = front_face[y][0]
        start, near = a + by, {x: dot for x, dot in f.items() if x < a}
        hair = [e[x] for x in sorted(e) if not (y in side_face and side_face[y][0] <= x <= side_face[y][1])]
        if near and (len(near) > 3 or not hair or share < .5):  # (long hair round the face: its near side)
            row = stretched(near, left, start - 1) if start > left else {}
        else:
            row = {x: (hair or [f[min(f)]])[min(n, len(hair or [0]) - 1)] for n, x in enumerate(range(left, start))}
        row.update({x + by: dot for x, dot in f.items() if x >= a and x + by <= right})
        row.update({x: f[max(f)] for x in range(max(f) + by + 1, right + 1)})
        out.append({x: dot for x, dot in row.items() if left <= x <= right})
    return out


def past(side: Head, behind: Head, side_face: Dict) -> Head:
    """Turned halfway from the side to behind: hair, but for a little of the cheek at the edge."""
    out = []
    for y, (left, right) in enumerate(between(side, behind, .5)):
        e = row_of(side, y)
        row = stretched(row_of(behind, y) or e, left, right)
        if y in side_face:
            cheek = [e[x] for x in range(side_face[y][0], side_face[y][1] + 1) if x in e][:2]
            row.update({right - n: dot for n, dot in enumerate(reversed(cheek))})
        out.append(row)
    return out


def flipped(head: Head, spans: Sequence[Span]) -> Head:
    """HEAD the other way round, on a skull of SPANS."""
    return [{twice(spans) % 2 - x: dot for x, dot in row.items()} for row in head]


def on(rows: Rows, at: Tuple[int, int], spans: Sequence[Span], head: Head) -> List[list]:
    """ROWS as places (idlebreath.py), a column wider on each side, with HEAD where the head of SPANS was. A dot the old head hid and the new
    one doesn't is the shoulder's under the chin, or nothing."""
    (left, top), mid, wide = at, middle(spans), len(rows[0])
    out: List[list] = [[None, *(None if dot is None else (x, y, dot) for x, dot in enumerate(row)), None] for y, row in enumerate(rows)]

    def put(x: int, y: int, dot: Optional[int]) -> None:
        if 0 <= y < len(rows) and -1 <= x <= wide:
            out[y][x + 1] = None if dot is None else (max(0, min(wide - 1, x)), y, dot)
    chin = top + len(spans)
    for n, (a, b) in enumerate(spans):
        y, new = top + n, {x + left + mid: dot for x, dot in row_of(head, n).items()}

        def beside(columns: Sequence[int]) -> Optional[int]:
            return next((x for x in columns if 0 <= x < wide and rows[y][x] is not None), None)
        first, last = left + a, left + b
        near = [x for x in (beside((first - 1, first - 2)), beside((last + 1, last + 2))) if x is not None]
        for x in range(first, last + 1):
            if x not in new:
                shoulder = n >= len(spans) - CHIN and near and (len(near) == 2 or abs(x - near[0]) <= 2)
                put(x, y, rows[chin][x] if shoulder and chin < len(rows) else None)
        for x, dot in new.items():
            put(x, y, dot)
    return out


def looks(bodies: Sequence[Rows], builds: Sequence, shape: Dict[str, Any], side: int) -> List[List[list]]:
    """The turned heads on the view numbered SIDE (0 behind, 1 the side, 2 the front) of a figure with the head SHAPE: one way, the other,
    and the smaller step on the way to each. A neck goes about halfway: nobody shows a whole side of the face over shoulders
    seen from the front (Daaki, 2026-12-30)."""
    ats = [corner(rows, one) for rows, one in zip(bodies, builds)]
    spans = [shape["b"], shape["e"], shape["f"]]
    behind, aside, front = (cut(*each) for each in zip(bodies, ats, spans))
    front_face, side_face = faces(shape["f"], shape["ff"]), faces(shape["e"], shape["ef"])
    odd, by = twice(shape["f"]) % 2, FAR
    mirrored = {y: (odd - b, odd - a) for y, (a, b) in front_face.items()}

    def both(share: float, by: int) -> Tuple[Head, Head]:
        """One way and the other. The other is made the other way round and turned back, so that the light stays on its side."""
        return (turned(front, aside, front_face, side_face, share, by),
                flipped(turned(flipped(front, shape["f"]), aside, mirrored, side_face, share, by), shape["f"]))
    half, step = both(.5, by), both(.2, 1)
    toward = turned(front, aside, front_face, side_face, .5, by, both_eyes=False)  # (from the side: no wider than a head halfway is)
    away = past(aside, behind, side_face), flipped(past(aside, flipped(behind, shape["b"]), side_face), shape["b"])
    heads: Dict[int, Tuple[Head, ...]] = {2: half + step, 1: (toward, away[0]) * 2, 0: away * 2}
    made = [on(bodies[side], ats[side], spans[side], head) for head in heads[side]]
    if side == 2:
        hangs = hanging(bodies[2], ats[2], shape)
        made = [along(bodies[2], drawn, ats[2], hangs, way) for drawn, way in zip(made, (by, -by, 1, -1))]
    return made
