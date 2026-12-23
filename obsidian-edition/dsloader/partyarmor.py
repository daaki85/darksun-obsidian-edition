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
SHOULDERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "party-shoulders.txt")
ROUND = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))


# How each kind catches the light: (x, y, the piece's first column and row, the light there from 0 to 1) ->
# (the place in its shades from 0 to 1, or a colour of its own).
Tone = Tuple[float, Optional[int]]


def _plain(x, y, left, top, light) -> Tone:
    return light * .95, None


def _studs(x, y, left, top, light) -> Tone:
    stud = (y - top) % 2 == 1 and (x - left + (y - top) // 2 * 2) % 4 == 1
    return .1 + .8 * light, (214 if light > .6 else 213 if light > .3 else 211) if stud else None


def _rings(x, y, left, top, light) -> Tone:
    # Iron rings on dark leather: iron where the light falls, leather in the shade, never in an even pattern.
    return 1.05 * light - .06 + GRAIN[y % 5][x % 7] * .05, None


def _scales(x, y, left, top, light) -> Tone:
    # Bands of scales, too small to tell one from the next: two rows of bone, then the shadow under them.
    return .12 + .76 * light - (.4 if (y - top) % 3 == 2 else 0), None


def _big_scales(x, y, left, top, light) -> Tone:
    # At a half-giant's size: scales four pixels wide, a dark line under each.
    row, line = divmod(y - top, 3)
    across = (x - left + 2 * (row % 2)) % 4
    return .18 + .72 * light - (.4 if line == 2 and across else .2 if line < 2 and not across else 0), None


def _chain(x, y, left, top, light) -> Tone:
    # The links catch the light where it falls and go dark on the far side, as the mail of the pens' Kurzak does.
    grain = GRAIN[y % 5][x % 7]
    link = 0 if light < .3 or grain == 1 else .2 if (x + y) % 2 == 0 else -.16
    return .06 + .72 * light + link + grain * .05, None


def _plate(x, y, left, top, light) -> Tone:
    # Beaten metal: dents and a dark far side.
    return (.8 * light + GRAIN[y % 5][x % 7] * .03 if light > .3 else .4 * light + .04), None


MIX = ((0, 1, 0, 0, 1), (1, 0, 0, 1, 1), (0, 0, 1, 1, 0), (0, 1, 1, 0, 0), (1, 1, 0, 1, 0), (0, 0, 1, 0, 1), (1, 0, 1, 0, 0))
# The unevenness of the games' own mail (picture 1484), brighter and darker than the light alone would have it.
GRAIN = ((0, 1, -1, 0, 2, -2, 0), (-1, 0, 2, -1, 0, 0, 1), (1, -2, 0, 1, -1, 2, 0), (0, 1, -1, 0, 1, -1, -2), (2, 0, 1, -2, 0, 0, -1))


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
    """One kind of armour: its SHADES, dark to light, its TONE, its shoulder GUARD's rows, whether it is MAIL (sleeves
    and leggings) and whether it stands OFF the shoulder by a pixel."""
    shades: tuple  # (of colours, or of tuples of them to be mixed)
    tone: Callable[..., Tone]
    guard: Tuple[Row, ...]
    mail: bool = False
    off: bool = False


# A shoulder guard's rows, counted from its outer edge: it hangs over the shoulder, lower on the outside.
SMALL_GUARD = ((1, 3), (0, 4), (0, 3))
SCALE_GUARD = ((2, 4), (1, 5), (0, 5), (0, 3))
# The shades are those of the kinds' own pictures in the pack (objects 1022-1038). Where a step names two or three,
# they are mixed at random, as the games' artists mixed them.
LEATHER = Kind(((129, 204), (204, Shade(128, 222)), (Shade(128, 222), Shade(203, 221)), (Shade(128, 221), Shade(205, 220)),
                (Shade(179, 219), Shade(205, 220)), (Shade(157, 218), Shade(179, 219)), (Shade(180, 217), Shade(157, 218)),
                (Shade(168, 215), Shade(138, 216))), _plain, SMALL_GUARD)
STUDDED = Kind(((254, 129), (129, 74, 129), (74, 129), (207, 74), (74, 205), (205, 74), (205, 207)), _studs, SMALL_GUARD)
# (In the sequel this leather's olive is the floors' and its browns are skin: there it is dark gray and brown.)
RING = Kind((254, (254, Shade(207, 222)), (Shade(207, 222), Shade(207, 253)), (Shade(207, 253), Shade(205, 221)),
             (Shade(205, 252), Shade(194, 220)), (Shade(194, 251), Shade(194, 219)), (Shade(206, 250), Shade(211, 219)),
             (Shade(212, 249), Shade(212, 250)), Shade(213, 246)), _rings, SMALL_GUARD, mail=True)
SCALE = Kind(BONE, _scales, SCALE_GUARD, off=True)
# (Mail and plate as well in the shades of the mail the games' own people wear, picture 1484: never gray alone.)
CHAIN = Kind(((254, 48), (48, 69, 209), (69, 209, 48), (49, 210, 129), (210, 49, 24), (211, 24, 212), (212, 25), (213, 27),
              (214, 28), (215, 31)), _chain,
             ((1, 3), (0, 4), (0, 4), (0, 3)), mail=True)
PLATE = Kind(((254, 48), (48, 209), (49, 210), (210, 24), (24, 211), (25, 212), (27, 213), (28, 214), (31, 215)), _plate, ((2, 4), (1, 5), (0, 5), (0, 5), (0, 3)), off=True)
GREY_SCALE = SCALE._replace(shades=(17, 20, 22, 25, 28, 31, 52))
DRAKE = SCALE._replace(shades=(254, 188, 53, 54, 55, 56, 57))
SHIMMER = PLATE._replace(shades=(17, 20, 23, 26, 28, 31, 52, WHITE), tone=_plain)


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


def _light(piece: Cells, source) -> Dict[sp.Point, float]:
    """_round's light with some of the drawing's own light and shade in it."""
    return {p: min(.88, light) for p, light in _folded(_round(piece), source, .5).items()}


def _folded(lit: Dict[sp.Point, float], source, much: float) -> Dict[sp.Point, float]:
    """LIT with MUCH of the folds of the SOURCE under it, so no two pieces are alike."""
    from .spritegear import _LIGHT
    own = {(x, y): _LIGHT.get(int(source[y][x]), 0) if source[y][x] is not None else 0 for x, y in lit}
    order = sorted(own.values())
    return {p: max(0, min(1, light + much * (bisect_left(order, own[p]) / max(1, len(order) - 1) - .5)))
            for p, light in lit.items()}


def _dome(guard: Cells) -> Dict[sp.Point, float]:
    """The light on a rounded shoulder GUARD, brightest at its upper left."""
    left, top = min(x for x, _ in guard), min(y for _, y in guard)
    width, height = max(x for x, _ in guard) - left + 1, max(y for _, y in guard) - top + 1
    return {(x, y): max(0, 1 - 1.3 * (((x - left - .4 * (width - 1)) / width) ** 2
                                      + ((y - top - .34 * (height - 1)) / height) ** 2) ** .5) for x, y in guard}


def _whole(cells: Cells) -> Cells:
    """CELLS without the odd pixels at an ear's tip or past a robe's hem."""
    return set().union(*(piece for piece in _pieces(cells) if len(piece) > 2))


def _lay(out, cells: Cells, kind: Kind, light: Callable[[Cells], Dict[sp.Point, float]]) -> None:
    last = len(kind.shades) - 1
    for piece in _pieces(cells):
        left, top = min(x for x, _ in piece), min(y for _, y in piece)
        for (x, y), value in light(piece).items():
            place, own = kind.tone(x, y, left, top, value)
            shade = own if own is not None else kind.shades[max(0, min(last, round(place * last)))]
            out[y][x] = shade[MIX[y % 7][x % 5] % len(shade)] if isinstance(shade, tuple) else shade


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


def _guard(kind: Kind, model: int) -> List[Row]:
    """KIND's shoulder guard at MODEL's size."""
    widest = max(end for _, end in kind.guard)
    if model in HALF_GIANTS:
        rows = [row for i, row in enumerate(kind.guard) for _ in range(2 if i == 1 else 1)]
        return [(start, end + 2) for start, end in rows]
    if model in NARROW and widest > 4:
        rows, less = (3, 2) if model in HALFLINGS else (4, 1)
        return [(start, end - less) for start, end in kind.guard[:rows]]
    return list(kind.guard)


def _guards(pose, out, body: Body, parts, kind: Kind) -> List[Cells]:
    rows, off = _guard(kind, pose.model), int(kind.off)
    width = max(end for _, end in rows)
    kept_clear = body.face | body.hands | body.bow
    points = _shoulder_points(pose)
    middle = sum(x for x, _, _ in points) / 2 if len(points) == 2 else None

    def drawn(x, y):
        return 0 <= y < len(out) and 0 <= x < len(out[0]) and out[y][x] is not None

    def guard_at(edge, top, side) -> Cells:
        guard = set()
        for y, (start, end) in enumerate(rows):
            if not side:  # (seen from the side it lies level)
                start, end = (width - end + start) // 2, (width + end - start) // 2
            guard |= {(edge - off + x if side < 0 else edge + off - x if side else edge - width // 2 + x, top - off + y)
                      for x in range(start, end)}
        guard = {(x, y) for x, y in guard - kept_clear
                 if (middle is None or side * (x - middle) >= 1.5) and 0 <= x < len(out[0]) and 0 <= y < len(out)
                 and (drawn(x, y) or drawn(x + 1, y) or drawn(x - 1, y) or drawn(x, y + 1))}
        if parts.facing != sp.FRONT:  # A cape hangs over the guard: no more than its rim shows, past the cloth's edge.
            guard = {(x, y) for x, y in guard if (x, y) not in body.cape or not (drawn(x - 1, y) and drawn(x + 1, y))}
        if not side and guard:  # From the side it lies on the arm, in one piece, never on the hair behind it.
            guard = max(_pieces({(x, y) for x, y in guard if drawn(x, y)}), key=len, default=set())
        # (a lock of hair or a bow's tip is no shoulder)
        return guard if len(guard) > 2 and sum(drawn(x, y) for x, y in guard) > len(guard) / 2 else set()

    return [guard for guard in (guard_at(*point) for point in points) if guard]


def _yoke(pose, body: Body, parts) -> Cells:
    """The middle of a tunic's shoulders: the class's collar and lacing stay over the mail, and the bare back between
    locks of hair stays bare."""
    if parts.facing not in (sp.FRONT, sp.BACK) or not parts.shoulders:
        return set()
    _, left, right = parts.shoulders
    half = (right - left) * (.36 if pose.model in HALFLINGS else .28)
    return {(x, y) for x, y in body.sleeves | body.upper_arms if abs(x - pose.pad - (left + right) / 2) < half}


def _cast_shadows(out, source, body: Body, guards: Cells, worn: Dict[str, Kind], sleeves: Cells) -> None:
    """The shadow each shoulder guard throws on the arm below it, in the arm's own darkest shade."""
    from .spritegear import _LIGHT
    arm = (body.upper_arms | body.forearms | body.sleeves) - guards - body.cape
    below = {(x, y + 1) for x, y in guards} & arm
    for limb in _pieces(arm):
        skin = sorted((source[y][x] for x, y in limb if isinstance(source[y][x], Skin)), key=lambda p: _LIGHT.get(p.shade, 0))
        for x, y in limb & below:
            if (x, y) in sleeves:
                out[y][x] = 209 if worn[ARMS].tone is _plate else 254 if worn[ARMS].tone is _chain else 129
            elif skin and isinstance(source[y][x], Skin):
                out[y][x] = skin[len(skin) // 4]


def paint(pose, out, source, body: Body, parts, worn: Dict[str, Kind], covered: Cells) -> Dict[str, Cells]:
    """Draw the pieces WORN ({CHEST, ARMS or LEGS: Kind}) on OUT, by the light of SOURCE, the clothed drawing
    before anything was worn. COVERED: what a cloak or bracers hide. Returns the pixels of each piece."""
    drawn: Dict[str, Cells] = {}
    if pose.model in HALF_GIANTS:
        worn = {piece: kind._replace(tone=_big_scales) if kind.tone is _scales else kind for piece, kind in worn.items()}

    ink = [(x, y) for y, row in enumerate(source) for x, p in enumerate(row) if p is not None and (x, y) not in body.bow]
    left, right = min(x for x, _ in ink), max(x for x, _ in ink)
    top, bottom = min(y for _, y in ink), max(y for _, y in ink)

    def across(lit):
        # The games' light falls from the upper left, over the whole figure.
        return {(x, y): max(0, min(1, light + .13 - .16 * (x - left) / (right - left + 1) - .12 * (y - top) / (bottom - top + 1)))
                for (x, y), light in lit.items()}

    def light(piece):
        return across(_light(piece, source))

    def mail_light(piece):
        return across(_folded(_round(piece), source, .25))

    guards = _guards(pose, source, body, parts, worn[CHEST]) if CHEST in worn else []
    shoulders = set().union(*guards)
    whole = sum(end - start for start, end in _guard(worn[CHEST], pose.model)) if guards else 0
    if LEGS in worn:
        cells = set(body.shins)
        if worn[LEGS].mail:
            cells |= {(x, y) for x, y in body.thighs if isinstance(source[y][x], Skin)}
        drawn[LEGS] = _whole(cells - body.cape - covered)
        _lay(out, drawn[LEGS], worn[LEGS], mail_light if worn[LEGS].mail else light)
    if ARMS in worn:
        kind, cells = worn[ARMS], body.forearms - body.cape
        if kind.mail:
            cells |= (body.upper_arms | body.sleeves) - _yoke(pose, body, parts) - body.cape - body.head
        else:
            # The elbow stays free between the shoulder and the forearm's guard: bare, or plate's dark joint.
            above = shoulders or body.sleeves
            if kind.tone is _plate:
                cells |= body.upper_arms - _yoke(pose, body, parts) - body.cape - body.head
            elbow = (cells & _near(above, ROUND)) - above
            if len(cells - elbow - above) >= (12 if pose.model in HALF_GIANTS else 4):
                cells -= elbow
            if kind.tone is _plate:
                for x, y in elbow - covered:
                    out[y][x] = 209
        drawn[ARMS] = _whole(cells - shoulders - covered)
        _lay(out, drawn[ARMS], kind, mail_light if kind.mail else light)
    _cast_shadows(out, source, body, shoulders, worn, drawn.get(ARMS, set()))
    for guard in guards:
        dome = across(_folded(_dome(guard), source, .3))
        _lay(out, guard, worn[CHEST], lambda piece: {p: dome[p] for p in piece})
        if worn[CHEST].tone is _plate and len(guard) > max(9, .6 * whole):
            # Its glint: one bright pixel, and a paler one beside it.
            x, y = min(guard, key=lambda p: (-_dome(guard)[p], p))
            out[y][x] = 52
            if (x + 1, y) in guard:
                out[y][x + 1] = 31
    if CHEST in worn:
        drawn[CHEST] = shoulders
    return drawn
