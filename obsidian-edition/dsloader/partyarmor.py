"""The party's armour on the map, worn over the class's own clothes (both games).

Heroes on Athas wear scavenged portions of armour, and the rules count a breast plate, two arms and two legs apart
(Dark Sun Campaign Setting, Rules Book, page 72). The party's armour is drawn so, as caps on the shoulders with the
class's own clothes round them: a Gladiator and a Fighter in the same plate are still a Gladiator and a Fighter.

A chest piece shows as a cap on each shoulder. An arm piece shows as one cap, on the right shoulder, in the
place of the chest piece's there: worn alone it is a gladiator's single guard, and with armour of another kind both show.
A leg piece shows nothing: a gray shin looks like a sock.

The caps are drawn by hand for each kind of armour and each size of body (party-caps.txt) and placed by hand in each
pose (party-shoulders.txt). Metal plate, on the bodies listed in party-plates.txt, is not such a shape laid on top: the
figure's own pixels along its shoulder and upper arm become the metal, one rounded plate that turns with the arm and
keeps their light and dark. The caps lie over a cape and over hair that falls on the shoulder, never over the face, the
hands or the bow. fit() finds what must stay clear in this pose, and paint() draws the caps."""

from functools import lru_cache
import math
import os
from typing import Dict, Iterable, List, NamedTuple, Set, Tuple

from . import classoutfits as co, partyweapons, spriteparts as sp
from .spriteskin import Skin

Cells = Set[sp.Point]
Row = Tuple[int, int]  # (the first column, and the one after the last)

CHEST, ARMS, LEGS = "chest", "arms", "legs"
HUMAN_MAN = 2095  # (his caps are drawn to his own shoulders)
HALF_GIANTS = (2072, 2074)
HALFLINGS = (2068, 2070)
NARROW = (2055, 2059, 2061, 2099) + HALFLINGS  # the shoulders of the women, the elves and the halflings
WHITE = 46
SHOULDERS, CAPS, PLATES = (os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
                           for name in ("party-shoulders.txt", "party-caps.txt", "party-plates.txt"))
OWN_PAD = (61, 63, 155, 194, 199, 206)  # what an outfit's own shoulder pad or strap is drawn in
SUN = (-.42, -.62, .66)  # where the light on a plate comes from: the upper left, as on the bodies
ROUND = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))
# Which shade of a tuple a pixel takes, by its place, so that a mixed colour has no pattern to the eye.
MIX = ((0, 1, 0, 0, 1), (1, 0, 0, 1, 1), (0, 0, 1, 1, 0), (0, 1, 1, 0, 0), (1, 1, 0, 1, 0), (0, 0, 1, 0, 1), (1, 0, 1, 0, 0))


class Shade(int):
    """A Shattered Lands colour with its own twin in the sequel's palette, where the nearest one would mislead."""
    wake: int

    def __new__(cls, colour: int, wake: int):
        shade = super().__new__(cls, colour)
        shade.wake = wake
        return shade


# Old bone, yellower than the sand and than a Cleric's robe. The sequel's nearest colours to these are its skin.
BONE = ((Shade(207, 231),), (Shade(205, 229), Shade(204, 230)), (Shade(194, 228), Shade(205, 229)),
        (Shade(206, 228), Shade(205, 228)), (Shade(168, 227), Shade(206, 228)), (Shade(168, 226), Shade(61, 227)),
        (Shade(169, 226), Shade(199, 226)), (Shade(171, 225), Shade(199, 225)), (Shade(172, 224),))


class Kind(NamedTuple):
    """One kind of armour: the ART of its shoulder caps in party-caps.txt, its SHADES, dark to light, and the
    shades of its rings or studs (BITS)."""
    art: str
    shades: tuple  # (of colours, or of tuples of them to be mixed)
    bits: tuple = ()


# The shades are those of the kinds' own pictures in the pack (objects 1022-1038). Where a step names two or three,
# they are mixed at random, as the games' artists mixed them.
LEATHER = Kind("leather", (254, Shade(129, 223), (Shade(129, 223), Shade(204, 222)), (Shade(204, 222), Shade(128, 221)),
                           (Shade(128, 221), Shade(203, 220)), Shade(203, 219), Shade(179, 207), (Shade(180, 207), Shade(179, 207)),
                           Shade(157, 206), Shade(168, 205)))
STUDDED = LEATHER._replace(art="studded", bits=(209, 210, 212, 213))
RING = LEATHER._replace(art="ring", bits=(48, 49, 24, 27, 28))
SCALE = Kind("scale", BONE)
# (Mail and plate as well in the shades of the mail the games' own people wear, picture 1484: never gray alone.)
CHAIN = Kind("chain", (254, 48, (48, 69), (69, 49), (49, 210), (24, 49), (24, 210), (211, 24), (27, 24), 28))
PLATE = Kind("plate", (48, 209, 49, 210, 24, 211, 27, 213, 31, 52))
GREY_SCALE = SCALE._replace(shades=(17, 20, 22, 25, 28, 31, 52))
DRAKE = SCALE._replace(shades=(254, 188, 53, 54, 55, 56, 57))
SHIMMER = PLATE._replace(shades=(17, 20, 23, 26, 28, 31, 52, WHITE))


class Body(NamedTuple):
    """What a cap leaves clear in one pose, as padded pixels."""
    face: Cells
    head: Cells  # the face with a hood or a cape's collar
    hands: Cells
    bow: Cells


def _near(cells: Iterable[sp.Point], reach) -> Cells:
    return {(x + dx, y + dy) for x, y in cells for dx, dy in reach}


def _pieces(cells: Cells) -> List[Cells]:
    """The groups of touching CELLS."""
    left, pieces = set(cells), []
    for start in sorted(cells):
        if start not in left:
            continue
        piece, edge = {start}, {start}
        left.discard(start)
        while edge:
            edge = _near(edge, ROUND) & left
            left -= edge
            piece |= edge
        pieces.append(piece)
    return pieces


def _fighter(pose, layer: int):
    """The Fighter's clothes (the Warrior's on the human bodies) in this POSE, cut for the body LAYER."""
    return co.frames("Warrior" if layer in (2095, 2099) else "Fighter", pose.combat, layer)[pose.frame]


def fit(pose, out, parts) -> Body:
    """What a shoulder cap must leave clear in this POSE. OUT: the padded, clothed drawing with nothing worn on it."""
    from .spritegear import outfit_layer
    pad, costume = pose.pad, pose.costume
    layer = outfit_layer(pose.model, pose.own)
    cut = _fighter(pose, layer)  # (cut the same on everyone: it shows where the head ends under any outfit)
    figure = {(x, y) for y, row in enumerate(out) for x, p in enumerate(row) if p is not None}

    def placed(cells):
        return {(x + pad, y + pad) for x, y in cells} & figure

    head = placed(cut.head) | placed(costume.head) | placed(parts.hair)
    if parts.head and parts.shoulders:
        top, left, right, _ = parts.head
        head |= {(x, y) for x, y in figure
                 if top + pad <= y < parts.shoulders[0] + pad and left + pad - 1 <= x <= right + pad + 1}
    cape = placed((x, y) for x, y, _ in costume.cloak) if costume.native_cloak else set()
    reach = 3 if pose.model in HALF_GIANTS else 2
    hands = {(x, y) for x, y in figure - head if isinstance(out[y][x], Skin)
             and any(abs(x - hx - pad) + abs(y - hy - pad) <= reach for hx, hy in _fists(pose, parts))}
    return Body(head - cape, head, hands, placed(costume.regions[co.BOW]))


def _fists(pose, parts) -> List[sp.Point]:
    """Both fists of this POSE, as measured for the weapons; with the bow or lying down, as found."""
    if partyweapons.pose_of(pose.frame, pose.combat) is None:
        return list(parts.hands.values())
    return [partyweapons.fist(pose.model, pose.frame, pose.combat, pose.own, second) for second in (False, True)]


@lru_cache(None)
def _shoulder_table() -> Dict[Tuple[int, bool, int], Tuple[Tuple[int, int, int], ...]]:
    """party-shoulders.txt: (the body whose clothes it wears, fighting, the picture) -> its shoulders, by hand."""
    table = {}
    with open(SHOULDERS, encoding="utf-8") as lines:
        for line in lines:
            if line.strip() and not line.startswith("#"):
                body, stance, frame, *points = line.split()
                table[int(body), stance == "fight", int(frame)] = tuple(
                    (*map(int, point[1:].split(",")), "LSR".index(point[0]) - 1) for point in points)
    return table


def _shoulder_points(pose) -> List[Tuple[int, int, int]]:
    """(column, row, side) of the outer edge of each shoulder that shows: side -1 left, 1 right, 0 from the side."""
    from .spritegear import outfit_layer
    shoulders = _shoulder_table().get((outfit_layer(pose.model, pose.own), bool(pose.combat), pose.frame), ())
    return [(x + pose.pad, y + pose.pad, side) for x, y, side in shoulders]


@lru_cache(None)
def _cap_art() -> Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]]:
    """party-caps.txt: (a kind's art, the body's size) -> the rows of its left, right and side cap."""
    table: Dict[Tuple[str, str], List[List[str]]] = {}
    with open(CAPS, encoding="utf-8") as lines:
        for line in lines:
            if not line.strip() or line.startswith("#"):
                continue
            words = line.split()
            if len(words) == 2:
                rows = table.setdefault((words[0], words[1]), [])
            else:
                rows.append(words)
    return {key: tuple(zip(*rows)) for key, rows in table.items()}


def _size(model: int) -> str:
    return ("human" if model == HUMAN_MAN else "giant" if model in HALF_GIANTS else
            "small" if model in HALFLINGS else "slim" if model in NARROW else "man")


def _shoulder_line(out, body: Body, edge: int, top: int, side: int, wide: int) -> Dict[int, int]:
    """The WIDE columns a cap covers, from the shoulder's outer EDGE to the neck (from the side, round its middle),
    each with the row its shoulder begins on, so that the cap follows the slope the body is drawn with."""
    def drawn(x, y):
        return 0 <= y < len(out) and 0 <= x < len(out[0]) and out[y][x] is not None

    def begins(x):
        if side and any((x, y) in body.head and drawn(x, y) for y in (top, top + 1)):
            return top  # (hair or a hood falls on the shoulder: the cap lies over it)
        return next((y for y in range(top - 2, top + 4) if drawn(x, y) and (x, y) not in body.head), None)

    def shoulder(x):
        row = begins(x)
        return row is not None and row <= top + 1
    if side:
        first = next((x for x in (edge, edge - side, edge - 2 * side) if shoulder(x)), edge)
        if shoulder(first + side):
            first += side
        columns = range(first, first - side * wide, -side)
    else:
        columns = range(edge - wide // 2, edge - wide // 2 + wide)
    line, last = {}, None
    for x in columns:
        row = begins(x)
        if row is None:
            row = top if last is None else last
        elif last is not None and abs(row - last) > 1:  # (an arm's or a cape's step, not the shoulder's slope)
            row = last + (1 if row > last else -1)
        while (x, row) in body.face and row < top + 2:  # (a dwarf's head lies on his shoulder from the side)
            row += 1
        last = line[x] = row
    return line


class Plate(NamedTuple):
    """A metal plate along one shoulder and upper arm, in one picture."""
    side: int  # (-1 left, 1 right, 0 from the side)
    neck: Tuple[float, float]
    arm: Tuple[float, float]
    wide: float  # (half its width)

    def along(self, x, y) -> Tuple[float, float]:
        """How far (X, Y) is down the arm from the neck's end, and how far to its side."""
        dx, dy = x - self.neck[0], y - self.neck[1]
        ux, uy = self.way
        return dx * ux + dy * uy, dy * ux - dx * uy

    @property
    def long(self) -> float:
        return math.dist(self.neck, self.arm)

    @property
    def way(self) -> Tuple[float, float]:
        return (self.arm[0] - self.neck[0]) / self.long, (self.arm[1] - self.neck[1]) / self.long


@lru_cache(None)
def _plate_table() -> Dict[Tuple[int, bool, int], Tuple[Plate, ...]]:
    """party-plates.txt: (the body whose clothes it wears, fighting, the picture) -> its plates, by hand."""
    def plate(word):
        side, place = word.split(":")
        line, wide = place.split("/")
        neck, arm = (tuple(map(float, end.split(","))) for end in line.split(">"))
        return Plate("LSR".index(side) - 1, neck, arm, float(wide))
    table = {}
    with open(PLATES, encoding="utf-8") as lines:
        for line in lines:
            if line.strip() and not line.startswith("#"):
                body, stance, frame, *words = line.split()
                table[int(body), stance == "fight", int(frame)] = tuple(map(plate, words))
    return table


def _plates(pose, out, body: Body, parts, kind: Kind) -> List[Tuple[int, Dict[sp.Point, str]]]:
    """As _caps, for a body with plates of its own: the figure's own pixels along each shoulder, turned to metal."""
    from .spritegear import outfit_layer
    figure = {(x, y): p for y, row in enumerate(out) for x, p in enumerate(row) if p is not None}
    face = body.face
    if parts.facing != sp.SIDE:  # (over the hair on a shoulder)
        face = _near({p for p in face if isinstance(figure.get(p), Skin)}, ROUND) & face
    body_clothes = outfit_layer(pose.model, pose.own)
    pads = {p for p, colour in figure.items() if colour in OWN_PAD and not isinstance(colour, Skin)} - body.hands - body.bow
    if pose.costume is not _fighter(pose, body_clothes):
        pads = set()  # (only the Fighter's clothes have a pad: these are a robe's light folds)
    found = []
    for plate in _plate_table()[body_clothes, bool(pose.combat), pose.frame]:
        def place(p):
            return plate.along(p[0] - pose.pad, p[1] - pose.pad)

        def covers(p):
            down, across = place(p)
            round_end = math.sqrt(max(0, 1 - (down / 1.6) ** 2)) if down < 0 else 1
            return down <= plate.long + .35 and abs(across) <= plate.wide * round_end + .05
        cells = {p for p in set(figure) - face - body.hands - body.bow if covers(p)}
        if not cells:
            continue
        cells = max(_pieces(cells), key=len)
        for _ in range(2):  # The outfit's own pad beside it becomes part of it, and no hole or notch is left.
            for p in _near(cells, ROUND) & pads - cells:
                down, across = place(p)
                if -2.6 <= down <= plate.long + .4 and abs(across) <= plate.wide + 1.6:
                    cells.add(p)
        for _ in range(2):
            cells |= {(x, y) for x, y in set(figure) - cells - face - body.bow
                      if sum(p in cells for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))) >= 3}
        if len(cells) >= 7:  # (less is a fleck, not a plate)
            found.append((plate.side, _shine(figure, {p: place(p) for p in cells}, plate.way, kind)))
    return found


def _shine(figure, places: Dict[sp.Point, Tuple[float, float]], way, kind: Kind) -> Dict[sp.Point, str]:
    """The sign of each pixel of one plate: a rounded piece of metal lit by SUN, with the FIGURE's own light and dark
    on it. PLACES: each pixel's place down and across the arm, whose direction is WAY."""
    from .spritegear import _LIGHT

    def spread(values):
        return (min(values) + max(values)) / 2, (max(values) - min(values)) / 2 + .5
    own = {p: _LIGHT.get(getattr(figure[p], "shade", figure[p]), 0) for p in places}
    mean = sum(own.values()) / len(own)
    spare = max(12, math.sqrt(sum((v - mean) ** 2 for v in own.values()) / len(own)))
    (down_middle, half_long), (across_middle, half_wide) = (spread(axis) for axis in zip(*places.values()))
    levels = {}
    for p, (down, across) in places.items():
        a, b = (down - down_middle) / half_long, (across - across_middle) / half_wide
        x, y = a * way[0] - b * way[1], a * way[1] + b * way[0]
        z = math.sqrt(1 - min(.98, x * x + y * y))
        light = max(0, x * SUN[0] + y * SUN[1] + z * SUN[2])
        level = round(9 * light + .55 * max(-1.5, min(1.5, (own[p] - mean) / spare)))
        rim = (p[0], p[1] - 1) not in figure
        levels[p] = max(0, min(5 if rim else 9, level))
    order = sorted(range(10), key=lambda sign: _LIGHT.get(_colour(kind, str(sign), 0, 0), 0))
    # One glint, two bright pixels by it, and plain steel round them.
    brightest = sorted(levels, key=lambda p: (-levels[p], p))
    return {p: str(order[min(levels[p], 9 if i < 1 else 8 if i < 3 else 7)]) for i, p in enumerate(brightest)}


def _caps(pose, out, body: Body, parts, kind: Kind) -> List[Tuple[int, Dict[sp.Point, str]]]:
    """(the shoulder's side, the signs of its cap where they go) of each cap of KIND that shows in this pose."""
    from .spritegear import outfit_layer
    if kind.art == "plate" and (outfit_layer(pose.model, pose.own), bool(pose.combat), pose.frame) in _plate_table():
        return _plates(pose, out, body, parts, kind)
    # A cap goes over the hair that falls on a shoulder, but never over the face.
    face = body.face
    if parts.facing != sp.SIDE and pose.model != HUMAN_MAN:
        face = _near({(x, y) for x, y in face if isinstance(out[y][x], Skin)}, ROUND) & face
    elif parts.facing == sp.FRONT and parts.head:
        top, left, right, _ = parts.head
        face = {(x, y) for x, y in face if left + pose.pad <= x <= right + pose.pad}
    kept_clear = face | body.hands | body.bow
    points = _shoulder_points(pose)
    middle = sum(x for x, _, _ in points) / 2 if len(points) == 2 else None

    def drawn(x, y):
        return 0 <= y < len(out) and 0 <= x < len(out[0]) and out[y][x] is not None

    caps = []
    size = _size(pose.model)
    for edge, top, side in points:
        rows = _cap_art()[kind.art, size][0 if side < 0 else 1 if side else 2]
        wide = len(rows[0])
        if size == "human":  # (drawn for his own shoulders, so placed as it is)
            first = edge - 1 if side < 0 else edge + 2 - wide if side else edge - wide // 2
            line = dict.fromkeys(range(first, first + wide), top)
        else:
            line = _shoulder_line(out, body, edge, top, side, wide)
        cap = {(x, line[x] - 1 + j): row[i] for i, x in enumerate(sorted(line)) for j, row in enumerate(rows)
               if row[i] != "."}
        cap = {(x, y): sign for (x, y), sign in cap.items() if (x, y) not in kept_clear
               and (middle is None or side * (x - middle) >= 1.5) and 0 <= x < len(out[0]) and 0 <= y < len(out)
               and (drawn(x, y) or drawn(x, y + 1) or size == "human" and (drawn(x + 1, y) or drawn(x - 1, y)))}
        if side and size != "human":  # No single pixel stands up from the rest.
            highest = min((y for _, y in cap), default=0)
            if sum(y == highest for _, y in cap) == 1:
                cap = {(x, y): sign for (x, y), sign in cap.items() if y != highest}
        if not side and cap:  # From the side it lies on the arm, in one piece, never on the hair behind it.
            whole = max(_pieces({p for p in cap if drawn(*p)}), key=len, default=set())
            cap = {p: cap[p] for p in whole}
        # (a lock of hair or a bow's tip is no shoulder)
        if len(cap) > 2 and sum(drawn(*p) for p in cap) * 3 >= len(cap):
            caps.append((side, cap))
    return caps


def _colour(kind: Kind, sign: str, x: int, y: int) -> int:
    if sign.isdigit():
        shade = kind.shades[round(int(sign) * (len(kind.shades) - 1) / 9)]
    else:
        shade = kind.bits["abcde".index(sign)]
    return shade[MIX[y % 7][x % 5] % len(shade)] if isinstance(shade, tuple) else shade


def _cast_shadows(out, source, body: Body, caps: Cells) -> None:
    """The shadow each shoulder cap throws on what lies under it: the skin's or the cloth's own darker shade."""
    from .spritegear import _LIGHT

    def light(p):
        return _LIGHT.get(getattr(p, "shade", p), 0)
    for x, y in {(x, y + 1) for x, y in caps} - caps - body.face - body.hands - body.bow:
        if not (0 <= y < len(source)) or source[y][x] is None:
            continue
        skin = isinstance(source[y][x], Skin)
        near = [source[v][u] for v in range(y - 1, y + 3) for u in range(x - 2, x + 3)
                if 0 <= v < len(source) and 0 <= u < len(source[0]) and source[v][u] is not None
                and isinstance(source[v][u], Skin) == skin and (u, v) not in body.head]
        darker = sorted((p for p in near if light(p) <= light(source[y][x])), key=light)
        if darker:
            out[y][x] = darker[len(darker) // 4]


def _right_shoulder(side: int, facing) -> bool:
    """Whether the shoulder on this SIDE of the picture is the figure's right one: on the picture's left as the figure
    faces the viewer, on its right from behind, and the near one from the side."""
    return side == 0 or side == (1 if facing == sp.BACK else -1)


def paint(pose, out, source, body: Body, parts, worn: Dict[str, Kind]) -> Dict[str, Cells]:
    """Draw the pieces WORN ({CHEST, ARMS or LEGS: Kind}) on OUT. SOURCE: the clothed drawing before anything was
    worn. Returns the pixels of each piece."""
    caps = {}
    for piece in (CHEST, ARMS):  # (the arm piece's cap in the place of the chest piece's)
        if piece in worn:
            caps.update({side: (piece, cap) for side, cap in _caps(pose, source, body, parts, worn[piece])
                         if piece == CHEST or _right_shoulder(side, parts.facing)})
    _cast_shadows(out, source, body, {p for _, cap in caps.values() for p in cap})
    drawn: Dict[str, Cells] = {piece: set() for piece in worn}
    for piece, cap in caps.values():
        drawn[piece] |= set(cap)
        for (x, y), sign in cap.items():
            out[y][x] = _colour(worn[piece], sign, x, y)
    return drawn
