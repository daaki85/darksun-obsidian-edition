"""The breath of a standing figure, made from its standing picture (idle.py plays it): the chest rises a dot, the head
after it, and the feet stay. So in the first new frame a dot of each column is left out at the neck and one is drawn twice
at the waist; in the second, a dot taller, only the waist's.

Which dot that is, each column has to itself: the seams across the neck and the waist run where the drawing is plain, round
an eye, a row of teeth, a buckle, a feeler or a blade, which stay whole (#1739, #1740, #1741, #1743: with a straight seam
they broke, went or came twice). What the party carries is drawn apart from them, moved whole with the hand."""

from typing import Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

from .idlewhole import Places, places, whole

Rows = List[List[Optional[int]]]
Seam = List[int]  # (a row for each column)
Point = Tuple[int, int]

# How far down a standing person's neck is, and the top of the legs; a seam goes REACH from there at the most
NECK, KNEES = .30, .62
REACH = .17
HEAD = .29  # how much of a person, standing, is the head and the neck, at the most (party figures, heads found by hand: .19 to .30)
CHEST = 3  # (the rows there are at least between the seams)
HOME = 1.5, 6.0  # what a seam pays in a column for being under its place, and over it (a head isn't cut), a figure's height off
OUTLINE = 1.5  # an edge of the figure, against two colours (.1 to 1)
RAMP = 8  # (the palette's ramps are runs of colours: this far apart they are two colours, however close)
FAR = 1e9
GROUND = .15  # (what comes this near the sole, of the figure's height, stands on the ground)


def apart(a: Optional[int], b: Optional[int]) -> float:
    """How different two dots look."""
    if a == b:
        return 0
    return OUTLINE if a is None or b is None else .1 + .9 * min(abs(a - b), RAMP) / RAMP


def detail(column: Sequence[Optional[int]]) -> List[float]:
    """What each dot of a COLUMN costs left out or drawn twice: the less, the longer the run of its colour, and the less
    that run differs from what is over or under it. An eye or a belt of one row is dear, plain cloth free."""
    costs, at = [], 0
    while at < len(column):
        end = at + 1
        while end < len(column) and column[end] == column[at]:
            end += 1
        over = apart(column[at - 1] if at else None, column[at])
        under = apart(column[end] if end < len(column) else None, column[at])
        costs += [4 * min(over, under) ** 2 / (end - at) ** 2] * (end - at)
        at = end
    return costs


def chin(top: int, sole: int) -> int:
    """The first row under the head of somebody who stands from row TOP to before row SOLE. Rather a row of the chest too many than
    a row of the face too few: the forehead went without the mouth, and back again."""
    return top + round((sole - top) * HEAD)


def seam(rows: Rows, about: float, tall: int, up: int, over: Optional[Seam] = None, fists: Sequence[Point] = (), under: int = 0) -> Seam:
    """The cheapest way across ROWS near row ABOUT of a figure TALL rows, not over row UNDER
    but where a fist is. UP: what is above it goes up a dot (1), or down (-1), beside what is below it. OVER: a seam it stays over. FISTS: what holds something, on the chest's side of it."""
    first, last = max(1, round(about - REACH * tall)), min(len(rows) - 2, round(about + REACH * tall))
    if over is not None:
        last = min(last, max(over) - CHEST)
    elif fists:
        last = min(len(rows) - 2, max(last, *(y + 2 for _, y in fists)))
    if last < first:
        raise ValueError("no room for a seam")
    places = range(first, last + 1)
    columns = list(zip(*rows))
    costs, ways = [0.0] * len(places), []
    for x, column in enumerate(columns):
        way = list(range(len(places)))
        if x:
            old = columns[x - 1]
            for n in range(1, len(places)):  # (the seam steps down past a row, which then has other neighbors)
                y = first + n
                price = costs[n - 1] + max(0.0, apart(old[y], column[y + up]) - apart(old[y], column[y]))
                if price < costs[n]:
                    costs[n], way[n] = price, way[n - 1]
            for n in range(len(places) - 2, -1, -1):  # (and up)
                y = first + n + 1
                price = costs[n + 1] + max(0.0, apart(old[y + up], column[y]) - apart(old[y], column[y]))
                if price < costs[n]:
                    costs[n], way[n] = price, way[n + 1]
        ways.append(way)
        own = detail(column)
        plain = not any(column[y] is not None for y in places)
        near = [y for at, y in fists if abs(at - x) <= 1]
        lowest = min([over[x] - CHEST, *(y - 2 for y in near)]) if over is not None else last
        highest = max(y + 1 for y in near) if near and over is None else first if near else min(max(first, under), lowest)
        for n, y in enumerate(places):
            costs[n] += FAR if not highest <= y <= lowest else own[y] + (
                0 if plain else HOME[y < about] * abs(y - about) / tall)
    at = min(range(len(costs)), key=costs.__getitem__)
    if costs[at] >= FAR:
        raise ValueError("no way across")
    found = []
    for way in reversed(ways):
        found.append(first + at)
        at = way[at]
    return found[::-1]


def risen(rows: Places, waist: Seam, neck: Optional[Seam] = None) -> Places:
    """ROWS with everything over the WAIST a dot higher (the dot there is drawn twice), or, with a NECK, only what is
    below that (the dot there is left out)."""
    made = []
    for x, column in enumerate(zip(*rows)):
        low = waist[x]
        made.append(column[:low + 1] + column[low:] if neck is None else
                    column[:neck[x]] + column[neck[x] + 1:low + 1] + column[low:])
    return [list(row) for row in zip(*made)]


class Load(NamedTuple):
    """What a figure carries: the picture without any of it (BARE), and with what hangs on it but nothing in its HANDS (how
    many things those hold); its FISTS, the first one's thing the first."""
    bare: Rows
    hung: Rows
    hands: int
    fists: Sequence[Point]


def breath(rows: Rows, top: int, sole: int, load: Optional[Load] = None) -> List[Rows]:
    """The two new frames of a person standing in ROWS from row TOP (a raised weapon stands over it) to before row SOLE:
    the chest risen, and the head after it, a dot taller; its LOAD whole."""
    body, tall, fists = load.bare if load else rows, sole - top, load.fists if load and load.hands else ()
    waist = seam(body, top + tall * KNEES, tall, 1, fists=fists)
    neck = seam(body, top + tall * NECK, tall, -1, waist, fists, chin(top, sole))
    made = [risen(places(body), waist, neck), risen(places(body), waist)]
    if load:
        for over, under, pieces in ((load.hung, load.bare, hung(load.hung, load.bare, waist, neck)),
                                    (rows, load.hung, held(rows, load, sole - round(tall * GROUND)))):
            made = [put(frame, places(over), under, [(piece, up[n]) for piece, up in pieces], n) for n, frame in enumerate(made)]
    return [whole(rows, frame) for frame in made]


def stands(rows: Rows) -> Tuple[int, int]:
    """The row a figure's head starts at and the one under its feet: what is only at its sides, a raised weapon, doesn't
    count for the head."""
    drawn = [(x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot is not None]
    if not drawn:
        raise ValueError("a figure that can't be seen")
    middle, wide = sorted(x for x, _ in drawn)[len(drawn) // 2], len({x for x, _ in drawn})
    return min(y for x, y in drawn if 6 * abs(x - middle) <= wide), max(y for _, y in drawn) + 1


def pieces(rows: Rows, bare: Rows) -> List[Set[Point]]:
    """What ROWS have over the BARE figure, each piece by itself."""
    left = {(x, y) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot is not None and dot != bare[y][x]}
    found: List[Set[Point]] = []
    while left:
        piece, todo = set(), [left.pop()]
        while todo:
            x, y = at = todo.pop()
            piece.add(at)
            near = {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)} & left
            left -= near
            todo += near
        found.append(piece)
    return found


def held(rows: Rows, load: Load, ground: int) -> List[Tuple[Set[Point], Point]]:
    """What the hands hold, all of a thing together (an arm or a leg before it cuts it in two), and how far up it goes in the
    two frames: with the hand, or not at all where it stands on the ground (row GROUND or under it)."""
    things: Dict[int, Set[Point]] = {}
    for piece in pieces(rows, load.hung):
        hand = 0 if load.hands < 2 else min(range(len(load.fists)), key=lambda n: min(
            (x - load.fists[n][0]) ** 2 + (y - load.fists[n][1]) ** 2 for x, y in piece))
        things.setdefault(hand, set()).update(piece)
    return [(thing, (0, 0) if max(y for _, y in thing) >= ground else (1, 1)) for thing in things.values()]


def hung(rows: Rows, bare: Rows, waist: Seam, neck: Seam) -> List[Tuple[Set[Point], Point]]:
    """What hangs on the figure, on its back or at its hip, and how far up each goes in the two frames: as most of the body
    beside it."""
    found = []
    for piece in pieces(rows, bare):
        beside = [(x + dx, y + dy) for x, y in piece for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                  if 0 <= y + dy < len(bare) and 0 <= x + dx < len(bare[0]) and bare[y + dy][x + dx] is not None]
        legs, head = sum(y > waist[x] for x, y in beside), sum(y < neck[x] for x, y in beside)
        found.append((piece, (0, 0) if 2 * legs > len(beside) else (0, 1) if 2 * head > len(beside) else (1, 1)))
    return found


def put(figure: Places, rows: Places, bare: Rows, pieces: Sequence[Tuple[Set[Point], int]], taller: int) -> Places:
    """The breathing FIGURE with the PIECES of ROWS that the BARE one carries, each so far up. TALLER: how many rows it has
    over them."""
    frame = [list(row) for row in figure]
    for piece, up in pieces:
        for x, y in piece:
            at = y + taller - up
            if not 0 <= at < len(frame):
                continue
            before = any(bare[b][a] is not None for a, b in ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                         if (a, b) in piece)
            if figure[at][x] is None or bare[y][x] is not None or up and before:  # (else the figure has moved before it)
                frame[at][x] = rows[y][x]
            for way in (-1, 1):  # (it goes on behind the figure, which has moved off it: its last dot is drawn on)
                if (x, y + way) not in piece and 0 <= y + way < len(rows) and bare[y + way][x] is not None \
                        and 0 <= at + way < len(frame) and frame[at + way][x] is None:
                    frame[at + way][x] = rows[y][x]
    return frame
