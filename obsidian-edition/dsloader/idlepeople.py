"""What a person does besides breathing while they stand (idle.py plays it): a look about, and a shift of the weight. The
poses are made by code from the standing frame, for everyone alike, so each keeps their own drawing: the head goes a dot
aside, whole, or everything over the hips does, with what is held.

What a person does isn't one round but four (rounds), and the game picks the next by chance (idlerounds.py). So two people of one
picture who stand side by side go their own ways, though they came to rest at the same moment."""

from collections import Counter
from itertools import product, zip_longest
from typing import Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

from . import facing
from .idlebreath import chin
from .idlerounds import LONGEST, Rounds, held
from .idlewhole import Places, around, places, together, whole

Rows = List[List[Optional[int]]]

POSES = 6  # (the frames of each side made here: the head one way and the other, and the weight shifted so and so)
FEWER = 3  # (without the last of them, for a picture with less room)
LOOK = 1  # (the first of them alone, for whom more would make the picture too large to be drawn: picturelimit.py)
MARGIN = 1  # dots of room at the left and the right of them, for what goes aside
SLOPE = 1  # (dots a row: how fast hair or a neck widens under the EARS, a share of the head down; what is wider there is a shoulder)
EARS = .6
HIPS = .40  # how high over the ground the hips are
BELLY = 11  # (dots over the ground: where the search for the head begins)
WIDE = 13  # (a stretch of dots as long as this is more than a head)
THIN = 3  # (dots across: no shaft is thicker)
BESIDE = 3  # (columns from its middle: as near a shaft the head's dots stay, or it would hang on nothing)
SHAFT = 6  # (rows: a shorter line is no shaft)
BLADE = 5  # (dots: how high over a shaft, and how far beside it, its blade goes)
HIDDEN = 8  # (rows: a hand and an arm before a shaft are no higher)
STEEP = .1  # (columns a row: a shaft with less of a slant is as good as upright)
FEET = 4  # (what ends higher than this over the ground hangs)
WISP = 1  # (columns: hair may stand out this far past that)
REACH = 8  # (the widest half of a head, or of the body under it, that is followed up)


class Build(NamedTuple):
    """How a figure is built: its lowest row and its crown, and the body's own dots, (left, right) by row, over the belly."""
    low: int
    top: int
    body: Dict[int, Tuple[int, int]]

    @property
    def height(self) -> int:
        return self.low - self.top + 1


def runs(row: Sequence[Optional[int]]) -> List[Tuple[int, int]]:
    """The unbroken stretches of drawn dots in ROW, (first, last)."""
    out: List[Tuple[int, int]] = []
    for x, dot in enumerate(row):
        if dot is not None:
            out = out[:-1] + [(out[-1][0], x)] if out and out[-1][1] == x - 1 else out + [(x, x)]
    return out


def build(rows: Rows, upright: bool = False) -> Build:
    """How the figure in ROWS is built: from the belly the body is followed up, a row at a time, to the crown. What is held
    beside it (a staff, a raised sword) is another stretch of dots, and stands over it without counting. UPRIGHT: where a row is
    wide (the shoulders, or a shield joined to the arm), the way up is over the feet, not over the row's own middle."""
    drawn = [y for y, row in enumerate(rows) if any(dot is not None for dot in row)]
    if not drawn or drawn[-1] - BELLY < drawn[0]:
        raise ValueError("nobody drawn, or someone too small")
    low, y, middle, body = drawn[-1], drawn[-1] - BELLY, len(rows[0]) / 2, {}
    found = runs(rows[y])
    if not found:
        raise ValueError("no belly")
    left, right = max(found, key=lambda run: run[1] - run[0] - abs((run[0] + run[1]) / 2 - middle) / 2)
    centre = (max(left, middle - REACH) + min(right, middle + REACH)) / 2
    while y >= drawn[0]:
        here = [run for run in runs(rows[y]) if run[0] - 1.5 <= centre <= run[1] + 1.5]
        if not here:
            break
        left, right = min(here, key=lambda run: abs((run[0] + run[1]) / 2 - centre))
        body[y] = max(left, int(centre - REACH)), min(right, int(centre + REACH))
        goal = middle if upright and right - left >= WIDE else (left + right) / 2
        centre += max(-2, min(2, goal - centre))
        y -= 1
    return Build(low, min(body), body)


def builds(sides: Sequence[Rows]) -> List[Build]:
    """How one person is built, seen from SIDES: followed up in the two ways that give the most even heights. One side that
    seems taller by far all the same has something behind the head."""
    ways = [(build(rows), build(rows, True)) for rows in sides]
    found = min(product(*ways), key=lambda tried: (max(one.height for one in tried) - min(one.height for one in tried),
                                                   -sum(one.height for one in tried)))
    least = min(one.height for one in found)
    return [one if one.height <= least * 1.12 + 1 else one._replace(top=one.low - least) for one in found]


def head(rows: Rows, one: Build) -> Set[Tuple[int, int]]:
    """The head's dots, (column, row), down to its chin (idlebreath.chin), without the shoulders beside it."""
    found: Set[Tuple[int, int]] = set()
    left, right, under = 0, len(rows[0]), chin(one.top, one.low + 1)
    for y in range(one.top, under):
        middle = one.body.get(y)
        if not middle:
            break
        first, last = next(run for run in runs(rows[y]) if run[0] <= middle[0] and middle[1] <= run[1])
        first, last = max(first, middle[0] - WISP), min(last, middle[1] + WISP)  # (a blade may touch it)
        if y - one.top > EARS * (under - one.top):
            first, last = max(first, left - SLOPE), min(last, right + SLOPE)
        left, right = first, last
        found.update((x, y) for x in range(first, last + 1))
    return found


def wider(rows: List[list]) -> List[list]:
    return [[None] * MARGIN + list(row) + [None] * MARGIN for row in rows]


def aside(rows: Rows, part: Set[Tuple[int, int]], right: int, down: int = 0) -> Places:
    """ROWS, with room round them, and PART of them gone RIGHT and DOWN, and with it, DOWN, a dot on its top that touches
    nothing else (a feather's tip). Where it leaves a gap between itself and what stays, the dot that was there stays."""
    dots = places(rows)
    out = wider(dots)
    goes = set(part)
    if down and part:
        drawn = {(x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot is not None}
        goes |= {at for at in drawn - goes if at[1] < min(y for _, y in part) + 2 and drawn.intersection(around(*at)) <= goes}
    for x, y in goes:
        out[y][x + MARGIN] = None
    for x, y in goes:
        if dots[y][x] is not None:
            out[y + down][x + MARGIN + right] = dots[y][x]
    out = together(rows, out)  # (before the gaps are filled: a feather's tip, an ear's, would hang on the dot that stays there)
    for x, y in sorted(goes, key=lambda at: at[::-1]):
        at = x + MARGIN
        stays = [(a, b) for a, b in ((x - right, y), (x, y - 1), (x, y + 1)) if (a, b) not in goes and 0 <= b < len(out)
                 and out[b][a + MARGIN] is not None]
        if out[y][at] is None and (stays and stays[0] == (x - right, y) and out[y][at + right] is not None
                                   or stays and 0 < y < len(out) - 1 and out[y - 1][at] is not None and out[y + 1][at] is not None):
            out[y][at] = dots[y][x]
    return out


def pieces(rows: Rows, first: int) -> List[Set[Tuple[int, int]]]:
    """The separate pieces of what is drawn in ROWS from row FIRST down, each as its dots, (column, row)."""
    left = {(x, y) for y in range(first, len(rows)) for x, dot in enumerate(rows[y]) if dot is not None}
    out = []
    while left:
        edge = [left.pop()]
        piece = set(edge)
        while edge:
            x, y = edge.pop()
            near = {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)} & left
            left -= near
            piece |= near
            edge += near
        out.append(piece)
    return out


class Shaft(NamedTuple):
    """A straight shaft (a staff, a spear) that stands beside somebody: its column at row 0 and the columns it goes a row, the last
    of its rows over the hips and its dots there, their colours, and those of the blade at its top."""
    at: float
    rise: float
    last: Tuple[int, int, int]
    colours: Set[int]
    blade: Set[int]

    def off(self, x: int, y: int) -> float:
        return abs(x - self.at - self.rise * y)


def nearest(line: Sequence[Tuple[int, int, int]]) -> Tuple[float, float]:
    """The straight line nearest to the middles of the runs in LINE (row, first and last column): its column at row 0, and the
    columns it goes a row."""
    half_way, middle = sum(y for y, _, _ in line) / len(line), sum((first + last) / 2 for _, first, last in line) / len(line)
    rise = (sum((y - half_way) * ((first + last) / 2 - middle) for y, first, last in line)
            / sum((y - half_way) ** 2 for y, _, _ in line))
    return middle - rise * half_way, rise


def shafts(rows: Rows, one: Build) -> List[Shaft]:
    """The shafts that stand free beside the body of ONE somewhere over the hips."""
    hips, lines, going = one.low - round(one.height * HIPS), [], []
    for y in range(hips + 1):
        body, now = one.body.get(y), []
        for first, last in runs(rows[y]) if y < hips else ():
            if last - first >= THIN or body and first <= body[1] and last >= body[0]:
                continue
            line = next((line for line in going if abs(sum(line[-1][1:]) - first - last) <= 3), [])
            line.append((y, first, last))
            now.append(line)
        lines += [line for line in going if not any(line is other for other in now) and len(line) >= SHAFT]
        going = now
    out = []
    for line in lines:
        at, rise = nearest(line)
        straight = [(y, first, last) for y, first, last in line if abs((first + last) / 2 - at - rise * y) <= .5]
        if len(straight) >= SHAFT:  # (without a crook or a barb at its top, which would tilt it)
            at, rise = nearest(straight)
        colours = {rows[y][x] for y, first, last in line for x in range(first, last + 1)}
        top = line[0][0]
        blade = {dot for y in range(max(0, top - BLADE), top) for x, dot in enumerate(rows[y]) if abs(x - at - rise * y) <= BLADE}
        thick = Counter(last - first for _, first, last in line).most_common(1)[0][0]
        lowest = next(run for run in reversed(line) if run[2] - run[1] == thick)
        out.append(Shaft(at, rise, lowest, colours, blade - colours - {None}))
    return out


def lower(rows: Rows, shaft: Shaft) -> Set[Tuple[int, int]]:
    """The dots, (column, row), of SHAFT under its last row, followed down a row at a time to where nothing is drawn: a slanted
    one is drawn in steps, and the line through the few rows over the hips points past its foot."""
    colours, thick = set(shaft.colours), shaft.last[2] - shaft.last[1] + 1

    def dot(x: int, y: int) -> Optional[int]:
        return rows[y][x] if 0 <= x < len(rows[y]) else None

    def seen(left: int, y: int) -> Set[int]:
        """The columns where it shows in row Y, LEFT being its first, when a cloak or a leg covers a part of it: its edge where
        nothing is drawn beside it, and what else has a colour of its own. None if nothing there has one."""
        drawn = [x for x in range(left, left + thick) if dot(x, y) is not None]
        edges = {x for x, beside in ((left, left - 1), (left + thick - 1, left + thick)) if x in drawn and dot(beside, y) is None}
        own = {x for x in drawn if dot(x, y) in colours}
        return edges | own if edges and own else set()

    slant = (shaft.rise > 0) - (shaft.rise < 0)
    for first in (True, False):  # (first for its colours: a leg may touch it where it has one that comes free further down)
        (last, left, _), found, hidden, learnt = shaft.last, set(), 0, set()
        for y in range(last + 1, len(rows)):
            shows = seen(left, y)
            stays = not slant or shows and abs(shaft.rise) < STEEP
            for start in [left] if stays else range(left, left + slant * (2 + (y - last) // 4), slant):
                dots = {dot(x, y) for x in range(start, start + thick)}
                alone = dot(start - 1, y) is dot(start + thick, y) is None
                if None not in dots and (dots <= colours or alone and dots & colours):
                    break
            else:
                hidden += not shows
                if hidden > HIDDEN or all(dot(x, y) is None for x in range(left, left + thick)):
                    break
                continue
            if alone and y == last + 1:  # (not a finger's)
                learnt |= dots
            for row in range(last + 1, y):
                ways = [seen(place, row) for place in range(min(left, start), max(left, start) + 1)]
                shown = max(ways, key=lambda some: sum(dot(x, row) in colours for x in some))
                if shown and start == left and y == last + 2:  # (another shade in one row alone is no cloak)
                    shown = set(range(left, left + thick))
                found |= {(x, row) for x in shown}
            found |= {(x, y) for x in range(start, start + thick)}
            last, left, hidden = y, start, 0
        if first:
            colours |= learnt
    return found


def leaning(rows: Rows, one: Build, right: int) -> Places:
    """ROWS, with room round them, and the weight shifted: everything over the hips a dot to the RIGHT (-1: left), with what
    hangs or is held there down to its end (a hand, a shaft and the blade on it), so that it stays whole. The legs, or a robe,
    stay."""
    hips, held = one.low - round(one.height * HIPS), shafts(rows, one)
    goes = {(x, y) for y in range(hips) for x, dot in enumerate(rows[y]) if dot is not None}
    shaft_dots = set().union(*(lower(rows, shaft) for shaft in held))
    for piece in pieces(rows, hips):
        lowest = max(y for _, y in piece)
        on = piece & shaft_dots | {(x, y) for x, y in piece for shaft in held
                                   if shaft.off(x, y) <= BLADE and rows[y][x] in shaft.blade}
        hangs = min(y for _, y in piece) == hips and lowest < one.low - FEET
        goes |= piece if hangs or len(on) > len(piece) / 2 else on
    out = wider([[None if dot and dot[:2] in goes else dot for dot in row] for row in places(rows)])
    for x, y in goes:
        out[y][x + MARGIN + right] = x, y, rows[y][x]
    for x, y in goes:  # (the leg behind a shaft that has gone on)
        if y >= hips and out[y][x + MARGIN] is None and out[y][x + MARGIN - right] is not None:
            out[y][x + MARGIN] = out[y][x + MARGIN - right] if (x - right, y) not in goes else None
    return out


def poses(rows: Rows, one: Build, side: bool) -> List[Places]:
    """The new frames of one SIDE of a person: the head turned one way and the other (from the side:
    drawn back, and bowed), and the weight shifted, the way the first of them looks and the other. Nobody whose head
    may lie outside the build we measured turns it. A shaft that touches the head stays where it is."""
    face = head(rows, one)
    for shaft in shafts(rows, one):
        for y in {y for _, y in face}:
            x, columns = shaft.at + shaft.rise * y, [x for x, row in face if row == y]
            left = abs(x - min(columns)) < abs(x - max(columns))
            face -= {(column, y) for column in columns if (column < x + BESIDE if left else column > x - BESIDE)}
    if min(one.body) < one.top:  # (the figure goes on over what builds takes for its crown: a slaad's snout, a thri-kreen's head)
        face = set()
    looks = [aside(rows, face, -1), aside(rows, face, 1, 1)] if side else [aside(rows, face, 1), aside(rows, face, -1)]
    return [*looks, *(leaning(rows, one, -way if side else way) for way in (1, -1))]


def carrying(pose: Places, rows: Rows, bare: Rows, right: int) -> Places:
    """POSE, made of the BARE figure, with what the figure carries in ROWS put on whole, gone RIGHT with the body."""
    out = [list(row) for row in pose]
    for y, row in enumerate(rows):
        for x, dot in enumerate(row):
            if dot is not None and dot != bare[y][x]:
                out[y][x + MARGIN + right] = x, y, dot
    for y, row in enumerate(rows):
        for x, dot in enumerate(row):  # (a gap in the body between the two: what was there stays)
            at = x + MARGIN
            if dot is not None and dot == bare[y][x] and out[y][at] is None and None not in (out[y][at - 1], out[y][at + 1]):
                out[y][at] = x, y, dot
    return out


def wide_places(rows):
    return wider(places(rows))


def stirring(sides: Sequence[Rows], side: int, bare: Sequence[Optional[Rows]] = ()) -> List[List[Rows]]:
    """The new frames for each of SIDES, a person's standing frames; the one numbered SIDE is seen from the side. BARE: them without
    what the figure carries, where it carries anything. Someone whose head isn't found stands still in them."""
    bodies = [body or rows for rows, body in zip_longest(sides, bare)]
    try:
        found = builds(bodies)
        made = [[*poses(rows, one, n == side), wide_places(rows), wide_places(rows)] for n, (rows, one) in enumerate(zip(bodies, found))]
        head = facing.known(bodies[2], found[2]) if len(bodies) == 3 else None
        if head:
            for n in range(3):
                one, other, *halves = facing.looks(bodies, found, head, n)
                made[n] = [one, other, *made[n][2:4], *halves]
    except ValueError:
        return [[wider(rows)] * POSES for rows in sides]
    return [[whole(rows, pose if rows is body else carrying(pose, rows, body, right)) for pose, right in zip(frames, (0, 0, -1, 1, 0, 0) if n == side else (0, 0, 1, -1, 0, 0))]
            for n, (frames, rows, body) in enumerate(zip(made, sides, bodies))]


class Pace(NamedTuple):
    """How fast a person goes about it, in 96ths of a second: the wait on the way of a breath, on the full chest, and between two."""
    rise: int
    full: int
    rest: int


# (RISE is as long as Dark Sun Recompiled takes to glide a figure from step to step, its runtime/wide_ease.h, or the chest
# and the head would rise in two jerks.)
ALERT, PEACEFUL, HUGE = Pace(28, 42, 69), Pace(28, 58, 172), Pace(28, 80, 170)

# Who goes about it in which way, by their pictures (Shattered Lands', Wake's); everyone else, those with a weapon drawn first of
# all, is ALERT. EMPTY_HANDED: townspeople, traders, captives and slaves. GIANTS: the half-giants too, the party's with them.
EMPTY_HANDED = (
    frozenset((150, 354, 384, 424, 493, 676, 924, 987, 1118, 1342, 2219, 5004, 5006, 5018, 5030, 5042, 5068, 5082, 5084, 5092, 5096, 5100,
               5124, 5150, 5166, 5168, 5234, 5236, 5242, 5250, 5286, 5288, 5290, 5294, 5296, 5300, 7408, 7454)),
    frozenset((691, 2408, 2412, 2414, 2415, 2417, 2419, 2420, 2422, 2423, 2430, 2431, 2432, 2433, 2434, 2435, 2436, 2437, 2438, 2439, 2454,
               2456, 2462, 2466, 2473, 2475, 3960, 3965, 3967, 3973, 3974, 7532, 7538)))
GIANTS = (frozenset((48, 2466, 2468, 3174, 5152, 5156, 7400, 7402, 7462, 7464, 7536, 7538, 7568)),
          frozenset((598, 692, 914, 1412, 2429, 2469, 2470, 2472, 7404, 7544, 7572)))
# Those who only breathe: their shape has no head to turn or no feet to shift (elementals, snakes, outlines), or nobody is in it.
ONLY_BREATHE = (frozenset((1077, 2109, 2171, *range(2403, 2417, 2))),
                frozenset((849, 915, 1755, 1756, 1757, 1758, 1759, 2394, 2537, 2538, 2540, 2843, 2844, 2846, 2895, 3238, 3855, 3954, 3955,
                           3957, 3958, 3959, 4000, 7000, 7556, 7560, 7562)))


def manner(picture: int, wake: bool) -> Tuple[Pace, int]:
    """How the figure drawn with PICTURE goes about it: (its pace, the poses of a side it has besides the breath)."""
    pace = HUGE if picture in GIANTS[wake] else PEACEFUL if picture in EMPTY_HANDED[wake] else ALERT
    return pace, 0 if picture in ONLY_BREATHE[wake] else POSES


def party_poses(obj: int, wake: bool) -> int:
    """The poses of a side that the party's figure OBJ has: one for the sequel's half-giants, who may hold a great weapon in each
    hand. With all of them they would not be drawn then."""
    return LOOK if wake and obj in (308, 309) else 4 if wake and obj == 313 else POSES


def rounds(stand: int, half: int, full: int, poses: Sequence[int], own: int, pace: Pace = ALERT) -> Rounds:
    """The four things a person does: a smaller breath, a deep one and a rest; a look one way, a moment's stand and a deep breath;
    the weight shifted one way and the other, the head first, with a stand between; a rest, a look the other way and a smaller
    breath. So no deep breath follows another at once. Each can begin at its second step too, so that two who set out together part.
    OWN: the picture's number, for a pace of its own. With one of the POSES alone it is a look one way, for a moment or longer."""
    breath = [(half, pace.rise), (full, pace.full + own % 17), (half, pace.rise)]
    rest = held(stand, pace.rest + own % 14)
    if len(poses) == POSES:
        one, other, shifted, back, half_one, half_other = poses
        return Rounds(stand, (
            [(half, 2 * pace.rise), (stand, 80), *breath, *rest],
            [(half_one, 14), (one, LONGEST), (one, 20 + own % 50), (half_one, 14), (stand, 80 + own % 19), (half, 2 * pace.rise), (stand, 60)],
            [(stand, LONGEST), (half_one, 14), (shifted, LONGEST), (stand, 80 + own % 19), (half_other, 14), (back, LONGEST), (stand, LONGEST)],
            [*held(stand, 60 + own % 39), (half_other, 14), (other, LONGEST), (other, 20 + own % 40), (half_other, 14), (stand, 80)]), late=True)
    one, other, shifted, back = (*poses, stand)[:4] if len(poses) >= FEWER else (poses[0], stand, poses[0], stand)
    return Rounds(stand, (
        [(half, 2 * pace.rise), (stand, 80), *breath, *rest],
        [*held(one, 110 + own % 50), (stand, 80 + own % 19), *breath],
        [(stand, LONGEST), (one, 18), (shifted, LONGEST), (stand, 80 + own % 19), (other, 18), (back, LONGEST), (stand, LONGEST)],
        [*held(stand, min(2 * pace.rest + own % 40, 3 * LONGEST)), (other, 70 + own % 30), (stand, 80), (half, 2 * pace.rise)]), late=True)
