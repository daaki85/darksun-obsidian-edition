"""Creatures whose idle movement is their own, where a person's breath doesn't suit them (idle.py plays these frames as it
does its own): the beetle's jaws and legs, the floater's hover, the snake's tongue, flames that burn. Each pose is a
standing frame of the player's own picture with parts of it moved a dot or two: a rigid part (a shell, an eye, a claw)
whole, a soft one (a tentacle, a neck) along its length. Dots are (x, y) in the standing frame, from its corner."""

import struct
from typing import Callable, Dict, FrozenSet, List, NamedTuple, Optional, Sequence, Set, Tuple

from . import art, gff, idle, idlerounds

Point = Tuple[int, int]
Dots = Dict[Point, int]  # (each drawn dot's colour)
Part = Callable[[int, int], bool]


class Side(NamedTuple):
    """One side of a creature: its new POSES, and the ROUND they are shown in, (pose, wait) with 0 the standing frame and n
    the nth pose; a wait is in 96ths of a second (seconds)."""
    size: Point  # (its standing frame's, by which the picture is known)
    poses: Callable[[Dots], Sequence[Dots]]
    round: Sequence  # (or several of them, for chance to pick from)


def box(left: int, top: int, right: int, bottom: int) -> Part:
    return lambda x, y: left <= x <= right and top <= y <= bottom


def either(*parts: Part) -> Part:
    return lambda x, y: any(part(x, y) for part in parts)


def but(part: Part, *others: Part) -> Part:
    return lambda x, y: part(x, y) and not any(other(x, y) for other in others)


def moved(dots: Dots, *moves: Tuple[Part, int, int], drawn_out: bool = True) -> Dots:
    """DOTS with each part of MOVES, (part, right, down), moved: all at once, a later one over an earlier. Where a dot would
    leave a neighbour behind with a gap between them, its colour is drawn from its old place to the new one, unless DRAWN_OUT
    is off (for drops, and for ends that still touch what they hang from)."""
    by = {at: next(((n, right, down) for n, (part, right, down) in enumerate(moves, 1) if part(*at)), (0, 0, 0))
          for at in dots}
    goes = {(x, y): (x + by[x, y][1], y + by[x, y][2]) for x, y in dots}
    out = {goes[at]: dots[at] for at in sorted(dots, key=lambda at: by[at][0])}
    for (x, y), (right, down) in goes.items():
        if drawn_out and (x, y) not in out and any(max(abs(goes[near][0] - right), abs(goes[near][1] - down)) > 1
                                     for near in around(x, y) if near in goes):
            for n in range(max(abs(right - x), abs(down - y))):
                out.setdefault((x + n * sign(right - x), y + n * sign(down - y)), dots[x, y])
    return out


def sign(number: int) -> int:
    return (number > 0) - (number < 0)


def around(x: int, y: int) -> List[Point]:
    return [(x + right, y + down) for right in (-1, 0, 1) for down in (-1, 0, 1) if right or down]


def painted(dots: Dots, like: Dict[Point, Optional[Point]], source: Optional[Dots] = None) -> Dots:
    """DOTS with those of LIKE in the colour another place has (in SOURCE, or else in DOTS), or None: gone."""
    source, out = dots if source is None else source, dict(dots)
    for at, other in like.items():
        if other is None:
            out.pop(at, None)
        else:
            out[at] = source[other]
    return out


def strokes(*places: Point) -> Part:
    return lambda x, y: (x, y) in places


def drawn(rows: idle.Rows) -> Dots:
    return {(x, y): colour for y, row in enumerate(rows) for x, colour in enumerate(row) if colour is not None}


def framed(dots: Dots, size: Point, foot: Point) -> Tuple[idle.Rows, Point]:
    """DOTS as a frame, and where in it is the ground point FOOT of the standing frame of SIZE: as much room left as right,
    for the games set a frame down by its middle, and its last row the standing one's."""
    width, height = size
    side = max(0, -min(x for x, _ in dots), max(x for x, _ in dots) - width + 1)
    top, last = max(0, -min(y for _, y in dots)), max(height - 1, max(y for _, y in dots))
    rows = [[dots.get((x, y)) for x in range(-side, width + side)] for y in range(-top, last + 1)]
    return rows, (foot[0] + side, foot[1] + top)


def own(sides: Dict[int, Side]) -> Callable:
    """The movement (idle.Figure's) of a creature drawn by SIDES: {idle.AWAY, EAST and TOWARD: how that side moves}."""
    def move(picture: bytes, script: bytes):
        slots, made = struct.unpack_from(f"<{idle.SLOTS}H", script), idle.steps(script)
        places, loops, frames = idle.feet(script, picture), {}, []
        first = idle.frame_count(picture)
        for slot, side in sides.items():
            standing = made[slots[slot]][0]
            width, height, rows = art.decode_frame(picture, standing)
            if (width, height) != side.size:
                raise ValueError(f"frame {standing} is {width}x{height}, not the {side.size} this movement was drawn for")
            begin = first + len(frames)
            for pose in side.poses(drawn(rows)):
                new, places[first + len(frames)] = framed(pose, side.size, places[standing])
                frames.append(new)
            several = isinstance(side.round, tuple)
            rounds = [[(begin + pose - 1 if pose else standing, wait) for pose, wait in one]
                      for one in (side.round if several else (side.round,))]
            loops[slot] = idlerounds.Rounds(standing, tuple(rounds), late=True) if several else rounds[0]
        loops[idle.WEST] = loops[idle.EAST]
        return idle.with_frames(picture, frames), places, loops
    return move


def up(part: Part) -> Tuple[Part, int, int]:
    return part, 0, -1


def above(row: int) -> Part:
    return lambda x, y: y < row


LONGEST = 99


def seconds(*steps: Tuple[int, float]) -> List[Tuple[int, int]]:
    """A round, its waits in seconds, as a script has them: 96ths, no more than 99 a step (the games take a higher number
    for ten times as long), so a longer wait is several steps of the same pose."""
    out = []
    for pose, time in steps:
        ticks = round(96 * time)
        parts = -(-ticks // LONGEST)
        out += [(pose, (ticks + n) // parts) for n in range(parts)]
    return out


# ---- Shattered Lands' screamer beetle: the shell is still; the jaws work, and a leg feels about -----------------------
def beetle_toward(dots: Dots) -> List[Dots]:
    jaws = (strokes((10, 23), (11, 23), (11, 24), (12, 24)), -1, 0), (strokes((16, 23), (15, 23), (15, 24), (14, 24)), 1, 0)
    leg, feeler = (box(3, 21, 6, 26), -1, -1), (box(24, 6, 26, 8), -1, -1)
    return [moved(dots, *jaws), moved(dots, leg), moved(dots, feeler), moved(dots, (box(20, 21, 23, 26), 1, -1))]


def beetle_away(dots: Dots) -> List[Dots]:
    jaws = (strokes((11, 1), (12, 1)), -1, 0), (strokes((15, 1), (14, 1)), 1, 0)
    return [moved(dots, *jaws), moved(dots, (box(4, 0, 6, 2), -1, -1)), moved(dots, (box(24, 18, 26, 20), 1, -1)),
            moved(dots, (box(20, 0, 22, 2), 1, -1))]


def beetle_side(dots: Dots) -> List[Dots]:
    jaws = (strokes((31, 7), (33, 7), (30, 8), (31, 8), (32, 8)), 0, 1), (strokes((30, 4), (31, 3)), 0, -1)
    return [moved(dots, *jaws), moved(dots, (box(29, 11, 33, 13), 1, -1)), moved(dots, (box(2, 1, 4, 2), -1, -1)),
            moved(dots, up(box(1, 13, 6, 14)))]


CLICKS = seconds((0, 1.4), (1, .1), (0, .1), (1, .14), (0, .9), (2, .22), (0, .1), (2, .3), (0, 1.7), (1, .12), (0, .5),
                 (3, .25), (0, .8), (4, .3))
BEETLE = own({idle.TOWARD: Side((27, 27), beetle_toward, CLICKS), idle.AWAY: Side((27, 28), beetle_away, CLICKS),
              idle.EAST: Side((34, 17), beetle_side, CLICKS)})


# ---- the Isles' wall-walker: the sting is held ready, curls and settles, and a foreleg shifts -------------------------
def walker_toward(dots: Dots) -> List[Dots]:
    curled = moved(dots, (either(box(20, 4, 26, 7), box(22, 8, 25, 8)), -1, 0))
    raised = moved(dots, up(either(box(8, 0, 26, 3), box(21, 4, 26, 7), box(22, 8, 25, 8))))
    raised = painted(raised, {(x, 8): None for x in range(22, 26)})
    return [curled, raised, moved(dots, (box(7, 20, 10, 27), -1, -1))]


def walker_away(dots: Dots) -> List[Dots]:
    tail = box(10, 0, 18, 3)
    return [moved(dots, (tail, 1, 0)), moved(dots, up(tail)), moved(dots, (box(7, 16, 10, 21), -1, -1))]


def walker_side(dots: Dots) -> List[Dots]:
    curled = moved(dots, (box(12, 4, 17, 7), 1, 0))
    raised = moved(dots, up(either(box(1, 0, 17, 4), box(12, 5, 17, 7))))
    raised = painted(raised, {(x, 7): None for x in range(14, 18)})
    return [curled, raised, moved(dots, up(box(25, 19, 28, 24)))]


STING = seconds((0, 1.5), (2, .45), (1, .14), (2, .5), (0, 1.9), (3, .25), (0, 1.1), (1, .16), (0, .2), (1, .3))
WALKER = own({idle.TOWARD: Side((33, 28), walker_toward, STING), idle.AWAY: Side((33, 22), walker_away, STING),
              idle.EAST: Side((31, 26), walker_side, STING)})


# ---- the Isles' floater: it rises a dot and sinks, whole, and what hangs from it follows ------------------------------
def hovering(bell: int, ends: Sequence[Tuple[Part, int]]) -> Callable[[Dots], List[Dots]]:
    """Up with the bell, whose last row is over BELL: first it, then what hangs from it to its lower half; then the bell
    sinks and the ENDS (part, right) are left behind a moment, spread. The longest end stays, and the shadow with it."""
    def poses(dots: Dots) -> List[Dots]:
        return [moved(dots, up(above(bell))), moved(dots, up(above(bell + 3)), *(up(part) for part, _ in ends)),
                moved(dots, *((part, right, -1) for part, right in ends), drawn_out=False)]
    return poses


HOVER = seconds((0, .8), (1, .35), (2, 1.2), (3, .35))
FLOATER_ENDS = ((box(1, 22, 3, 24), -1), (box(5, 24, 6, 27), -1), (strokes((7, 29), (8, 29), (8, 30)), -1),
                (box(14, 27, 16, 30), 1), (box(18, 24, 19, 27), 1), (box(19, 23, 22, 24), 1))
FLOATER_SIDE_ENDS = ((box(0, 22, 2, 24), -1), (box(3, 24, 5, 27), -1), (strokes((4, 29), (5, 29), (6, 29), (5, 30)), -1),
                     (box(11, 27, 13, 30), 1), (box(16, 24, 18, 27), 1), (box(19, 23, 21, 24), 1))
FLOATER = own({idle.TOWARD: Side((27, 34), hovering(23, FLOATER_ENDS), HOVER),
               idle.AWAY: Side((27, 34), hovering(23, FLOATER_ENDS), HOVER),
               idle.EAST: Side((28, 34), hovering(23, FLOATER_SIDE_ENDS), HOVER)})


# ---- the Isles' erdlu: the head goes about as a bird's does, quickly, and is still between ----------------------------
def erdlu_toward(dots: Dots) -> List[Dots]:
    head, beak = box(3, 0, 11, 6), strokes((6, 5), (7, 5), (8, 5), (7, 6))  # (the beak goes on ahead: the head turns)
    return [moved(dots, (head, -1, 0), (beak, -2, 0)), moved(dots, (head, 1, 0), (beak, 2, 0)), moved(dots, (head, 0, 1))]


def erdlu_away(dots: Dots) -> List[Dots]:
    head, light = box(4, 0, 10, 5), strokes((7, 2))
    return [moved(dots, (head, -1, 0), (light, -2, 0)), moved(dots, (head, 1, 0), (light, 2, 0)), moved(dots, (head, 0, 1))]


def erdlu_side(dots: Dots) -> List[Dots]:
    head, neck = either(box(20, 0, 31, 5), box(24, 6, 31, 8)), box(18, 6, 24, 8)
    beak = strokes((26, 6), (26, 7), (27, 7), (27, 8), (28, 8))
    nod = moved(dots, (neck, 1, 0), (head, 1, 1))
    return [moved(dots, up(beak)), nod, moved(dots, (either(head, neck, box(18, 9, 24, 9)), -1, 0))]


PECKS = seconds((0, 1.6), (1, .7), (0, .5), (2, 1.1), (0, 1.3), (3, .14), (0, .16), (3, .14))
SIDE_PECKS = seconds((0, 1.5), (1, .14), (0, .2), (1, .14), (0, 1.0), (2, .45), (0, .9), (3, .8))
ERDLU = own({idle.TOWARD: Side((16, 37), erdlu_toward, PECKS), idle.AWAY: Side((16, 37), erdlu_away, PECKS),
             idle.EAST: Side((32, 36), erdlu_side, SIDE_PECKS)})


# ---- Draj's braxat: the chest fills under the shell, then lifts shell, head and club, each whole ----------------------
def braxat_toward(dots: Dots) -> List[Dots]:
    club = either(box(0, 14, 13, 30), box(12, 31, 20, 38), lambda x, y: y > 19 and x < 29 and x + y < 53)
    arm = box(55, 21, 63, 42)
    return [moved(dots, up(club), up(arm)), moved(dots, up(either(above(35), club, arm)))]


def braxat_away(dots: Dots) -> List[Dots]:
    arm, club = box(0, 24, 7, 45), either(box(40, 24, 50, 41), box(49, 16, 62, 41))
    legs = either(box(8, 36, 14, 57), box(30, 44, 40, 57))
    shell = but(above(44), legs)
    return [moved(dots, up(arm), up(club)), moved(dots, up(either(shell, arm, club)))]


def braxat_side(dots: Dots) -> List[Dots]:
    chest = either(box(17, 25, 30, 39), box(31, 26, 50, 39))  # (and not the jaw)
    return [moved(dots, up(chest)), moved(dots, up(either(above(35), chest)))]


HEAVES = seconds((0, 1.6), (1, .25), (2, 1.0), (1, .25))
BRAXAT = own({idle.TOWARD: Side((64, 55), braxat_toward, HEAVES), idle.AWAY: Side((63, 58), braxat_away, HEAVES),
              idle.EAST: Side((51, 53), braxat_side, HEAVES)})


# ---- Wake of the Ravager's giant snake: the coils lie still; the head sways over them, and the tongue tastes the air --
def tongue(dots: Dots, *places: Point) -> Dots:
    """The tongue at PLACES, the fork's two tips last."""
    return {**dots, **{at: TONGUE for at in places[:-2]}, **{at: TIP for at in places[-2:]}}


TONGUE = 188  # (a dark red that is the same in every place of the sequel)
TIP = 209  # (light, for the dark red is lost on an orange coil; the same in every place too)


def snake_toward(dots: Dots) -> List[Dots]:
    head = box(4, 0, 9, 3)
    left = painted(moved(dots, (head, -1, 0)), {(9, 0): None, (9, 1): (10, 1), (9, 2): (10, 2), (9, 3): (10, 3)}, dots)
    return [left, moved(dots, (head, 1, 0)), tongue(dots, (7, 4), (7, 5), (6, 6), (8, 6)),
            tongue(left, (6, 4), (6, 5), (5, 6), (7, 6))]


def snake_away(dots: Dots) -> List[Dots]:
    head, neck = box(3, 0, 10, 3), box(5, 4, 9, 7)
    left = moved(dots, (neck, -1, 0), (head, -1, 0))
    return [left, moved(dots, (neck, 1, 0), (head, 1, 0)), tongue(dots, (7, -1), (7, -2), (6, -3), (8, -3)),
            tongue(left, (6, -1), (6, -2), (5, -3), (7, -3))]


def snake_side(dots: Dots) -> List[Dots]:
    head, neck = box(19, 0, 26, 4), box(18, 5, 22, 6)
    out = moved(dots, (neck, 0, 0), (head, 1, 0))
    return [out, moved(dots, up(head)), tongue(dots, (27, 3), (28, 3), (29, 2), (29, 4)),
            tongue(out, (28, 3), (29, 3), (30, 2), (30, 4))]


# (One flick, or two, or none. The second step of a flick shows it whole: the first is the wide view's glide to it.)
FLICK = .11
TASTES = tuple(seconds(*steps) for steps in (
    ((0, 1.0), (3, FLICK), (3, FLICK), (0, 1.0), (1, .9), (0, .6)),
    ((1, .8), (4, FLICK), (4, FLICK), (1, .12), (4, FLICK), (4, FLICK), (0, .9)),
    ((0, 1.2), (2, 1.2), (0, 1.0)),
    ((0, 1.0), (3, FLICK), (3, FLICK), (0, .12), (3, FLICK), (3, FLICK), (0, 1.0))))
SNAKE = own({idle.TOWARD: Side((25, 17), snake_toward, TASTES), idle.AWAY: Side((26, 25), snake_away, TASTES),
             idle.EAST: Side((27, 20), snake_side, TASTES)})


# ---- Wake of the Ravager's yuan-ti: the arms and then the body rise, over coils that lie still ------------------------
def yuan_ti_toward(dots: Dots) -> List[Dots]:
    left, right = box(8, 9, 12, 18), box(28, 5, 34, 25)
    body = but(either(above(9), box(8, 9, 22, 18)), box(0, 7, 8, 8))
    return [moved(dots, up(left), up(right)), moved(dots, up(either(body, right)))]


def yuan_ti_away(dots: Dots) -> List[Dots]:
    arms = either(box(0, 3, 11, 14), box(22, 6, 32, 14))
    return [moved(dots, up(arms)), moved(dots, up(either(above(15), box(13, 15, 21, 18))))]


def yuan_ti_side(dots: Dots) -> List[Dots]:
    return [moved(dots, up(above(9))), moved(dots, up(either(above(9), box(10, 9, 36, 19))))]


BREATHS = seconds((0, .85), (1, .17), (2, .6), (1, .17))
YUAN = own({idle.TOWARD: Side((35, 29), yuan_ti_toward, BREATHS), idle.AWAY: Side((33, 32), yuan_ti_away, BREATHS),
            idle.EAST: Side((37, 28), yuan_ti_side, BREATHS)})


# ---- Wake's Rybochka, a jellyfish: the bell draws in and lifts it, and what hangs from it is drawn after --------------
def pulsing(left: int, right: int, before: int, after: int) -> Callable[[Dots], List[Dots]]:
    """The bell is what is over row 10, and the blue right under that. Its dome, from LEFT to RIGHT, is what lifts; its rim, all
    BEFORE and AFTER those columns, is what stays up a moment longer: each cut where the outline has no step made worse."""
    def poses(dots: Dots) -> List[Dots]:
        bell = {at for at in dots if at[1] < 10}
        for row in range(10, 14):
            bell |= {(x, row) for x in range(51) if (x, row - 1) in bell and dots.get((x, row)) in BELL}
        dome = {(x, y) for x, y in bell if left <= x <= right}
        middle = (left + right) // 2
        lifted = moved(dots, up(lambda x, y: (x, y) in dome))
        follows = moved(dots, up(lambda x, y: (x, y) in bell or y < 18))
        spread = moved(dots, up(lambda x, y: (x, y) in bell and not before <= x <= after),
                       (lambda x, y: y > 14 and x < middle - 3, -1, 0), (lambda x, y: y > 14 and x > middle + 3, 1, 0))
        return [lifted, follows, spread]
    return poses


BELL = frozenset(range(128, 136))
PULSE = seconds((0, .7), (1, .3), (2, 1.0), (3, .4))
RYBOCHKA = own({idle.TOWARD: Side((51, 22), pulsing(13, 36, 12, 37), PULSE), idle.AWAY: Side((51, 22), pulsing(12, 37, 14, 35), PULSE),
                idle.EAST: Side((51, 22), pulsing(18, 43, 18, 43), PULSE)})


# ---- the greater water elemental, a breaking wave: the foam runs along its lip, which curls over and draws back -------
FOAM = frozenset((24, 25, 26, 27, 28, 224, 233, 242))
EDGE = FOAM | {236, *range(243, 251)}  # (and the dark dots right under it)


def running(dots: Dots, lip: Part, right: int, down: Callable[[int], int] = lambda x: 0,
            colours: FrozenSet[int] = FOAM) -> Dots:
    """DOTS with those of COLOURS along the LIP gone RIGHT, and DOWN by as much as it says for a column. Where nothing of
    the foam comes, what was there stays."""
    foam = {at for at, colour in dots.items() if colour in colours and lip(*at)}
    out = dict(dots)
    for x, y in dots:
        place = (x - right, y - down(x))
        if place in foam and (down(x) or (x, y) in foam):
            out[x, y] = dots[place]
    return out


def wave_toward(dots: Dots) -> List[Dots]:
    lip = but(box(16, 5, 47, 17), box(32, 8, 36, 10))  # (a gleam behind it)
    def curled(right: int, middle: int, ends: int) -> Dots:
        return running(dots, lip, right, lambda x: middle if 28 <= x <= 35 else ends if 22 <= x <= 39 else 0, EDGE)
    return [curled(1, 1, 0), curled(0, 2, 1), running(dots, lip, -1)]


def wave_side(dots: Dots) -> List[Dots]:
    lip, tip, end = box(11, 3, 37, 17), box(29, 5, 37, 17), box(33, 8, 37, 17)
    drops = strokes((15, 2), (26, 0), (27, 0), (27, 2), (29, 2))  # (over the crest, whose top is rows 0 to 2)
    def blown(right: int, down: int) -> Dots:
        return moved(dots, (drops, right, down), drawn_out=False)
    return [moved(running(blown(1, 0), lip, 1), (tip, 1, 0), (box(20, 0, 25, 1), 1, 0)),
            moved(running(blown(2, 1), lip, 2), (tip, 1, 0), (end, 1, 1), (box(20, 0, 25, 1), 2, 0), (box(20, 2, 25, 2), 1, 0)),
            running(blown(0, -1), lip, -1)]


def wave_away(dots: Dots) -> List[Dots]:
    lip = either(box(0, 0, 47, 7), box(0, 8, 13, 16), box(34, 8, 47, 16))
    crest = box(20, 0, 33, 3)
    return [running(dots, lip, 1), moved(running(dots, lip, 2), up(crest)), running(dots, lip, -1)]


SURGE = seconds((0, .35), (1, .2), (2, .55), (1, .2), (0, .3), (3, .4))
WAVE = own({idle.TOWARD: Side((48, 35), wave_toward, SURGE), idle.AWAY: Side((48, 39), wave_away, SURGE),
            idle.EAST: Side((38, 43), wave_side, SURGE)})


# ---- both games' fire elemental: the flames burn, tips and sparks each at their own time, and the body breathes -------
RUNNING = frozenset(range(240, 249))  # (Shattered Lands' fire, whose colours the game itself has run)
FLAME = RUNNING | {18, 20, 100, 176, 186}  # (and Wake's)


def burning(waist: int, hands: Part) -> Callable[[Dots], List[Dots]]:
    """The body, down to the row WAIST, and its HANDS breathe; under it is the tail of fire."""
    def poses(dots: Dots) -> List[Dots]:
        risen = moved(dots, up(either(above(waist), hands)))
        return [flames(dots, waist, 1), flames(dots, waist, 2)] + [flames(risen, waist - 1, time) for time in (3, 4, 5)]
    return poses


def burnt(fire: Set[Point], dots: Dots) -> Set[Point]:
    """What of FIRE burns on the body, or on fire that does: the rest are sparks in the air."""
    held, new = set(), {at for at in fire if any(near in dots and near not in fire for near in around(*at))}
    while new:
        held |= new
        new = {near for at in new for near in around(*at) if near in fire} - held
    return held


def flames(dots: Dots, waist: int, time: int) -> Dots:
    """DOTS with their fire as it is at TIME, 1 and on: over the row WAIST tips and sparks, under it the tail."""
    fire = {at for at, colour in dots.items() if colour in FLAME}
    out = {at: colour for at, colour in dots.items() if at not in fire or at[1] >= waist}
    held = burnt(fire, dots)
    for x, y in fire:
        if y >= waist:
            continue
        if (x, y) in held:
            beat = (3 * x + 5 * time) % 7
            tip = (x, y - 1) not in dots
            if not (tip and beat > 4 and (x, y + 1) in fire):  # (some tips sink)
                out[x, y] = dots[x, y]
            if tip and beat < 2:  # (and some leap)
                out[x, y - 1] = dots[x, y]
        else:  # (a spark goes up, a little aside, and out)
            age = (x + y + time) % 4
            at = (x + (sign(x % 2 * 2 - 1) if age == 1 else 0), y - age)
            if age < 3 and at not in dots:
                out[at] = dots[x, y]
    columns: Dict[int, List[int]] = {}
    for x, y in sorted(at for at in fire if at[1] >= waist and dots[at] not in RUNNING):
        columns.setdefault(x, []).append(y)
    for x, ys in columns.items():
        for n, y in enumerate(ys):
            out[x, y] = dots[x, ys[(n + 2 * time) % len(ys)]]
    return out


BURNS = seconds((0, .12), (1, .1), (2, .14), (1, .09), (0, .13), (2, .1), (1, .12), (3, .1), (4, .13), (5, .1), (3, .14),
                (5, .09), (4, .12), (3, .1), (5, .13), (4, .1))
FIRE = own({idle.TOWARD: Side((33, 48), burning(31, either(box(0, 27, 6, 33), box(27, 27, 32, 34))), BURNS),
            idle.AWAY: Side((32, 48), burning(31, box(0, 0, 0, 0)), BURNS),
            idle.EAST: Side((25, 49), burning(31, box(0, 0, 0, 0)), BURNS)})


# ---- which creature is which ------------------------------------------------------------------------------------------
NUMBERED = (
    idle.Figure(2079, 0, BEETLE),
    *(idle.Figure(0, number, SNAKE) for number in (1756, 1757, 1758)),
    *(idle.Figure(0, number, YUAN) for number in (1755, 2843, 2844, 2895)),
    idle.Figure(0, 3855, RYBOCHKA),
    idle.Figure(0, 3955, WAVE),
    idle.Figure(1077, 2540, FIRE),
    idle.Figure(2109, 0, idle.breathing),  # (the air elemental, which breathes in the sequel by the common rule)
)
# Our own, known by their drawing: each map with one gives its picture a number, and so does a player's own map.
DRAWN = {"floater": FLOATER, "wall-walker": WALKER, "erdlu": ERDLU, "braxat": BRAXAT}


def figures(objects: gff.Chunks, wake: bool, numbered=NUMBERED, drawn=DRAWN) -> List[idle.Figure]:
    """The creatures of OBJECTS, a copy with the Isles' figures in it, that move in a way of their own: those of
    NUMBERED by their picture's number, those of DRAWN by the picture itself."""
    from . import isles
    known = {isles.picture(name, "base", wake): move for name, move in drawn.items()}
    found = [(number, known[data]) for (kind, number), data in sorted(objects.items()) if kind == "BMP " and data in known]
    return [*(figure for figure in numbered if ("BMP ", figure.wake if wake else figure.sl) in objects),
            *(idle.Figure(0, number, move) if wake else idle.Figure(number, 0, move) for number, move in found)]
