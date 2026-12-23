"""The party's armour on the map, worn over the class's own clothes (both games).

Nobody on Athas walks about in a whole suit of metal: heroes wear scavenged portions of it, and the rules count
a breast plate, two arms and two legs apart (Dark Sun Campaign Setting, Rules Book, page 72). The party's armour is
drawn so. A chest piece shows as its shoulder guards, an arm piece on the forearms and a leg piece on the shins,
while the torso, belt, skirt, hood and cape stay the class's. A Gladiator and a Fighter in the same plate are still
a Gladiator and a Fighter.

The kinds differ in shape as well as in shade. Leather and studs have small guards and the elbow bare. Scale and
plate have large ones standing off the shoulder, plate with a dark joint at the elbow. Ring and chain are sleeves
and leggings: they cover the whole bare arm and thigh.

fit() finds the body under the clothes (the hands, forearms, upper arms, shoulders and shins of this pose), and
paint() draws the pieces on it. Shoulder guards go on over a cape or hood, so armour shows from behind too."""

from bisect import bisect_left
from functools import lru_cache
from math import dist
import os
from typing import Callable, Dict, Iterable, List, NamedTuple, Optional, Set, Tuple

from . import classoutfits as co, partyweapons, spriteparts as sp
from .spriteskin import Skin

Cells = Set[sp.Point]
Row = Tuple[int, int]  # (the first column, and the one after the last)

CHEST, ARMS, LEGS = "chest", "arms", "legs"
HALF_GIANTS = (2072, 2074)
HALFLINGS = (2068, 2070)
NARROW = (2055, 2059, 2061, 2099) + HALFLINGS  # the shoulders of the women, the elves and the halflings
CALF = {2055: 3, 2053: 3, 2068: 3, 2070: 3, 2072: 0, 2074: 0}  # rows of a greave above the ankle, where not five
WHITE = 46
SHOULDERS, CAPS = (os.path.join(os.path.dirname(os.path.abspath(__file__)), name) for name in ("party-shoulders.txt", "party-caps.txt"))
ROUND = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))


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
    """One kind of armour: the ART of its shoulder caps in party-caps.txt, its SHADES, dark to light, the shades of
    its rings or studs (BITS), and whether a cap stands OFF the shoulder by a pixel."""
    art: str
    shades: tuple  # (of colours, or of tuples of them to be mixed)
    bits: tuple = ()
    off: bool = False


# The shades are those of the kinds' own pictures in the pack (objects 1022-1038). Where a step names two or three,
# they are mixed at random, as the games' artists mixed them.
LEATHER = Kind("leather", ((129, 204), (204, Shade(128, 222)), (Shade(128, 222), Shade(203, 221)), (Shade(128, 221), Shade(205, 220)),
                           (Shade(179, 219), Shade(205, 220)), (Shade(157, 218), Shade(179, 219)), (Shade(180, 217), Shade(157, 218)),
                           (Shade(168, 215), Shade(138, 216))))
STUDDED = Kind("studded", (254, (254, 129), 129, (129, 208), (208, 129), (207, 208)), (209, 210, 212, 214, 215))
RING = Kind("ring", (254, (254, Shade(207, 222)), (Shade(207, 222), Shade(207, 253)), (Shade(207, 253), Shade(205, 221)),
                     (Shade(205, 252), Shade(194, 220)), (Shade(194, 251), Shade(194, 219))), (209, 210, 211, 212, 213))
SCALE = Kind("scale", BONE, off=True)
# (Mail and plate as well in the shades of the mail the games' own people wear, picture 1484: never gray alone.)
CHAIN = Kind("chain", ((254, 48), (48, 69, 209), (69, 209, 48), (49, 210, 129), (210, 49, 24), (211, 24, 212), (212, 25), (213, 27),
                       (214, 28), (215, 31)))
PLATE = Kind("plate", (48, 209, 49, 210, 24, 211, 27, 213, 31, 52), off=True)
GREY_SCALE = SCALE._replace(shades=(17, 20, 22, 25, 28, 31, 52))
DRAKE = SCALE._replace(shades=(254, 188, 53, 54, 55, 56, 57))
SHIMMER = PLATE._replace(shades=(17, 20, 23, 26, 28, 31, 52, WHITE))


class Body(NamedTuple):
    """The figure under its clothes in one pose, as padded pixels (Frame.regions keep the native ones)."""
    torso: Cells
    shoulders: Cells
    hands: Cells
    forearms: Cells
    upper_arms: Cells  # (bare ones)
    sleeves: Cells
    thighs: Cells
    shins: Cells
    face: Cells
    head: Cells  # the face with a hood or cape's collar
    cape: Cells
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


def _steps(start: sp.Point, within: Cells) -> Dict[sp.Point, int]:
    """How many pixels along WITHIN each is from START."""
    steps, edge = {start: 0}, {start}
    while edge:
        edge = (_near(edge, ROUND) & within) - set(steps)
        steps.update(dict.fromkeys(edge, max(steps.values()) + 1))
    return steps


def fit(pose, out, parts) -> Body:
    """Where the body's limbs are in this POSE. OUT is the padded, clothed drawing with nothing worn on it yet."""
    pad, costume = pose.pad, pose.costume
    from .spritegear import outfit_layer
    layer = outfit_layer(pose.model, pose.own)
    # The Fighter's clothes (the Warrior's on the human bodies) are cut the same on everyone: they show where
    # the torso ends and the limbs begin under any outfit.
    cut = co.frames("Warrior" if layer in (2095, 2099) else "Fighter", pose.combat, layer)[pose.frame]
    figure = {(x, y) for y, row in enumerate(out) for x, p in enumerate(row) if p is not None}

    def placed(cells):
        return {(x + pad, y + pad) for x, y in cells} & figure

    regions = {bit: placed(cells) for bit, cells in cut.regions.items()}
    head = placed(cut.head) | placed(costume.head) | placed(parts.hair)
    if parts.head and parts.shoulders:
        top, left, right, _ = parts.head
        head |= {(x, y) for x, y in figure
                 if top + pad <= y < parts.shoulders[0] + pad and left + pad - 1 <= x <= right + pad + 1}
    bow = placed(costume.regions[co.BOW])
    torso, shoulders, hips = regions[co.CHEST] - head, regions[co.ARMS] - head, regions[co.LEGS]
    feet = regions[co.LEFT_FOOT] | regions[co.RIGHT_FOOT]
    waist = parts.waist if parts.waist is not None else max((y for _, y in regions[co.CHEST]), default=14 + pad) - pad
    bare = {(x, y) for x, y in figure - head - torso - shoulders - hips - feet - bow - regions[co.FOREARM]
            if 0 <= y - pad < len(pose.rows) and 0 <= x - pad < len(pose.rows[0])
            and isinstance(pose.rows[y - pad][x - pad], int)}
    hands = _fists(pose, parts)
    fists = {(x, y) for x, y in figure - head - torso - shoulders - hips - feet - bow
             if any(abs(x - hx - pad) + abs(y - hy - pad) <= 2 for hx, hy in hands)}
    bare -= fists
    thighs = {(x, y) for x, y in bare if y > waist + pad}
    shins: Cells = set()
    for bit in (co.LEFT_FOOT, co.RIGHT_FOOT):
        sole = max((y for _, y in regions[bit]), default=0)
        shin = {(x, y) for x, y in regions[bit] if y < sole - 1}
        # The short bodies' boots end at the ankle: the greave goes on up the bare calf.
        calf = {(x, y) for x, y in thighs if sole - 1 - CALF.get(pose.model, 5) <= y < sole - 1}
        joined = _near(shin | regions[bit], ROUND) & calf
        while joined - shin:
            shin |= joined
            joined = _near(shin, ROUND) & calf
        shins |= shin
    thighs -= shins
    shins -= _hem(placed(costume.regions[co.LEGS]), 12 if pose.model in HALF_GIANTS else 7)
    cape = placed((x, y) for x, y, _ in costume.cloak) if costume.native_cloak else set()
    arm = (regions[co.FOREARM] | bare | fists | shoulders) - thighs - hips - feet - head - bow
    skin = {(x, y) for x, y in arm if isinstance(out[y][x], Skin)}
    # A dark stroke or a wristband on the bare arm belongs to it.
    arm = skin | {p for p in arm - shoulders - cape if len(_near((p,), ROUND) & skin) > 1}
    arm = _within_reach(pose, arm, hands)
    hands, forearms = _hands_and_forearms(pose.model, arm, torso, hips | head, hands, pad)
    return Body(torso, shoulders, hands, forearms, arm - hands - forearms - torso, shoulders - skin, thighs, shins,
                head - cape, head, cape, bow)


def _hem(cloth: Cells, leg: int) -> Cells:
    """The part of an outfit's CLOTH below the waist that hangs over the greaves: a robe or a skirt, wider than one
    LEG in one piece. A trouser leg goes under them."""
    return {p for p, (_, wide) in _runs(cloth, True).items() if wide >= leg}


def _fists(pose, parts) -> List[sp.Point]:
    """Both fists of this POSE, as measured for the weapons; with the bow or lying down, as found."""
    if partyweapons.pose_of(pose.frame, pose.combat) is None:
        return list(parts.hands.values())
    return [partyweapons.fist(pose.model, pose.frame, pose.combat, pose.own, second) for second in (False, True)]


def _within_reach(pose, arm: Cells, fists: List[sp.Point]) -> Cells:
    """ARM without the bare chest or belly it touches: what lies between a fist and its shoulder, or by either."""
    shoulders = [(x, y) for x, y, _ in _shoulder_points(pose)]
    if not shoulders:
        return arm
    by, bend, longest = (6.5, 4, 21) if pose.model in HALF_GIANTS else (5, 2.5, 15)
    # (whatever is as high as the shoulders is a raised arm)
    high = min(y for _, y in shoulders) + 1
    kept = {p for p in arm if p[1] <= high or any(dist(p, shoulder) <= by for shoulder in shoulders)}
    for x, y in fists:
        fist = x + pose.pad, y + pose.pad
        shoulder = min(shoulders, key=lambda s: dist(s, fist))
        length = dist(shoulder, fist)
        kept |= {p for p in arm if (dist(p, fist) + dist(p, shoulder) <= length + bend if length <= longest else dist(p, fist) <= by)}
    return kept


def _hands_and_forearms(model, arm, torso, trunk, fists: List[sp.Point], pad) -> Tuple[Cells, Cells]:
    """Measure up each arm from the tip of its fist: the hand first, then the forearm to the elbow."""
    giant = model in HALF_GIANTS
    if not torso:
        return set(), set()
    top = min(y for _, y in torso)
    neck = sum(x for x, _ in torso) / len(torso), top
    steps: Dict[sp.Point, int] = {}

    def away(p):
        return (p[0] - neck[0]) ** 2 + (p[1] - neck[1]) ** 2
    for hx, hy in fists:
        fist = [(x, y) for x, y in sorted(arm) if abs(x - hx - pad) + abs(y - hy - pad) <= (5 if giant else 3)]
        if fist:
            for p, n in _steps(max(fist, key=away), arm).items():
                steps[p] = min(n, steps.get(p, n))
    for piece in _pieces(arm - set(steps) - torso):  # an arm with no fist to be found
        tip = max(sorted(piece), key=away)
        if len(piece) >= 8 and all(max(abs(tip[0] - x), abs(tip[1] - y)) >= 3 for x, y in trunk | torso):
            steps.update(_steps(tip, piece))
    wrist, elbow = (4, 11) if giant else (3, 9)
    hands: Cells = set()
    for piece in _pieces(set(steps)):  # (of an arm mostly out of sight, the hand takes no more than half)
        hand = {p for p in piece if steps[p] < min(wrist, (max(steps[q] for q in piece) + 1) / 2)}
        knuckles = sum(y for _, y in hand) / max(1, len(hand))
        if knuckles > top + 6:  # (the arm hangs: what is below the middle of the fist is the fist)
            hand |= {(x, y) for x, y in piece if y > knuckles}
        hands |= hand
    return hands, {p for p, n in steps.items() if n < elbow} - hands


def _runs(piece: Cells, across: bool) -> Dict[sp.Point, Tuple[int, int]]:
    """(the place in its run, the run's length) of each pixel of PIECE, along its row (ACROSS) or its column."""
    lines: Dict[int, List[int]] = {}
    for x, y in piece:
        lines.setdefault(y if across else x, []).append(x if across else y)
    runs = {}
    for line, places in lines.items():
        run: List[int] = []
        for place in sorted(places) + [None]:
            if run and place != run[-1] + 1:
                runs.update({((q, line) if across else (line, q)): (i, len(run)) for i, q in enumerate(run)})
                run = []
            run.append(place)
    return runs


def _round(piece: Cells) -> Dict[sp.Point, float]:
    """The light on a round limb, whichever way it lies: lit from the upper left, dark along its right or below."""
    rows, columns = _runs(piece, True), _runs(piece, False)
    light = {}
    for p in piece:
        (i, wide), (j, high) = rows[p], columns[p]
        across, down = 1.05 - abs((i + .5) / wide - .3) * 1.35, 1.05 - abs((j + .5) / high - .3) * 1.35
        part = high / (wide + high)  # (an upright limb is lit across, a level one from above)
        light[p] = max(0, min(1, part * across + (1 - part) * down))
    return light


def _whole(cells: Cells) -> Cells:
    """CELLS without the odd pixels at an ear's tip or past a robe's hem."""
    return set().union(*(piece for piece in _pieces(cells) if len(piece) > 2))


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
    return ("giant" if model in HALF_GIANTS else "small" if model in HALFLINGS else "slim" if model in NARROW else "man")


def _caps(pose, out, body: Body, parts, kind: Kind) -> List[Dict[sp.Point, str]]:
    """The signs of each shoulder cap that shows in this pose, where they go."""
    # A cap goes over the hair that falls on a shoulder, but never over the face.
    face = body.face
    if parts.facing == sp.FRONT and parts.head:
        top, left, right, _ = parts.head
        face = {(x, y) for x, y in face if left + pose.pad <= x <= right + pose.pad}
    kept_clear = face | body.hands | body.bow
    points = _shoulder_points(pose)
    middle = sum(x for x, _, _ in points) / 2 if len(points) == 2 else None

    def drawn(x, y):
        return 0 <= y < len(out) and 0 <= x < len(out[0]) and out[y][x] is not None

    caps = []
    for edge, top, side in points:
        rows = _cap_art()[kind.art, _size(pose.model)][0 if side < 0 else 1 if side else 2]
        wide, off = len(rows[0]), int(kind.off)
        out_by = off + (1 if pose.model in HALF_GIANTS else 0)
        first = edge - out_by if side < 0 else edge + out_by - wide + 1 if side else edge - wide // 2
        cap = {(first + i, top - off + j): sign for j, row in enumerate(rows) for i, sign in enumerate(row) if sign != "."}
        cap = {(x, y): sign for (x, y), sign in cap.items() if (x, y) not in kept_clear
               and (middle is None or side * (x - middle) >= 1.5) and 0 <= x < len(out[0]) and 0 <= y < len(out)
               and (drawn(x, y) or drawn(x + 1, y) or drawn(x - 1, y) or drawn(x, y + 1))}
        if not side and cap:  # From the side it lies on the arm, in one piece, never on the hair behind it.
            whole = max(_pieces({p for p in cap if drawn(*p)}), key=len, default=set())
            cap = {p: cap[p] for p in whole}
        # (a lock of hair or a bow's tip is no shoulder)
        if len(cap) > 2 and sum(drawn(*p) for p in cap) * 3 >= len(cap):
            caps.append(cap)
    return caps


def _colour(kind: Kind, sign: str, x: int, y: int) -> int:
    if sign.isdigit():
        shade = kind.shades[round(int(sign) * (len(kind.shades) - 1) / 9)]
    else:
        shade = kind.bits["abcde".index(sign)]
    return shade[MIX[y % 7][x % 5] % len(shade)] if isinstance(shade, tuple) else shade


def _plates(cells: Cells, kind: Kind, out) -> None:
    """Small plates on CELLS: lit from the upper left, dark along the foot."""
    for piece in _pieces(cells):
        lit, bottom = _round(piece), max(y for _, y in piece)
        top = min(y for _, y in piece)
        for (x, y), light in lit.items():
            sign = str(max(1, min(7, round((.18 + .6 * light - (.4 if y == bottom else 0)) * 9))))
            if kind.bits and (x + y) % 2 and y != bottom:
                sign = "d" if light > .5 else "c"
            if kind.art == "chain":
                sign = str(max(0, min(9, int(sign) + (1 if (x + y) % 2 else -2))))
            out[y][x] = _colour(kind, sign, x, y)


def _lames(body: Body, caps: List[Cells], model: int) -> Cells:
    """The arm piece: a second plate on the upper arm, just under each cap."""
    arm = (body.upper_arms | body.forearms | body.sleeves) - body.torso
    found: Cells = set()
    for cap in caps:
        low = max(y for _, y in cap)
        left, right = min(x for x, _ in cap), max(x for x, _ in cap)
        found |= {(x, y) for x, y in arm - cap if low < y <= low + (3 if model in HALF_GIANTS else 2) and left - 1 <= x <= right + 1}
    return found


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


def paint(pose, out, source, body: Body, parts, worn: Dict[str, Kind], covered: Cells) -> Dict[str, Cells]:
    """Draw the pieces WORN ({CHEST, ARMS or LEGS: Kind}) on OUT. SOURCE: the clothed drawing before anything was
    worn. COVERED: what a cloak or bracers hide. Returns the pixels of each piece."""
    drawn: Dict[str, Cells] = {}
    caps = _caps(pose, source, body, parts, worn[CHEST]) if CHEST in worn else []
    shoulders = set().union(*caps)
    seats = caps or (_caps(pose, source, body, parts, worn[ARMS]) if ARMS in worn else [])
    if ARMS in worn:
        cells = _lames(body, [set(cap) for cap in seats], pose.model)
        drawn[ARMS] = _whole(cells - shoulders - body.cape - body.head - covered)
        _plates(drawn[ARMS], worn[ARMS], out)
    if LEGS in worn:  # (a leg piece shows nothing: a gray shin reads as a sock, not as armour)
        drawn[LEGS] = set()
    _cast_shadows(out, source, body, shoulders)
    for cap in caps:
        for (x, y), sign in cap.items():
            out[y][x] = _colour(worn[CHEST], sign, x, y)
    if CHEST in worn:
        drawn[CHEST] = shoulders
    return drawn
