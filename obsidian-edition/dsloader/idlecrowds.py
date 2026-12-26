"""Creatures that come in numbers, or that a breath alone doesn't suit, each with a movement of its own as idlebeasts.py's have:
the silt spawn's arms writhe, the soldier kank's feelers and jaws work, the spider's palps work and its hind part swells, the Sand Howler's
eyes blink one after another; in Wake of the Ravager the verini's tail sways and the mind flayer's tentacles stir."""

import struct
from itertools import islice
from typing import Callable, Dict, List, Sequence, Tuple

from . import gff, idle, idlebeasts
from .idlebeasts import Dots, Part, Point, Side, around, box, but, moved, own, painted, seconds
from .idlerounds import Rounds

Way = Tuple[int, int]  # (dots right and down)


def along(dots: Dots, part: Part, root: Point) -> Dict[Point, float]:
    """How far along the limb PART each of its dots is, from the ROOT (0) to the tip (1), as the limb goes."""
    left = {at for at in dots if part(*at)}
    start = min(left, key=lambda at: (at[0] - root[0]) ** 2 + (at[1] - root[1]) ** 2)
    far, edge, step = {start: 0}, [start], 0
    while edge:
        step += 1
        edge = [near for at in edge for near in around(*at) if near in left and far.setdefault(near, step) == step]
        edge = list(dict.fromkeys(edge))
    longest = max(far.values()) or 1
    return {at: n / longest for at, n in far.items()}


def bent(dots: Dots, *limbs: Tuple[Part, Point, Sequence[Way]]) -> Dots:
    """DOTS with soft LIMBS, (part, root, ways), bent: each is as many stretches long as it has WAYS, from the root on, and each
    stretch goes its own way. Two that follow each other should differ by a dot at most, or the limb breaks."""
    goes: Dict[Point, Way] = {}
    for part, root, ways in limbs:
        for at, far in along(dots, part, root).items():
            goes[at] = ways[min(len(ways) - 1, int(far * len(ways)))]
    return moved(dots, *((lambda x, y, way=way: goes.get((x, y)) == way, *way) for way in sorted(set(goes.values())) if any(way)))


def swept(dots: Dots, part: Part, far: Callable[[int, int], float], ways: Sequence[Way]) -> Dots:
    """DOTS with a thick tail, PART, bent as bent does, how FAR along it a dot is being plain from where it is (0 to 1)."""
    return moved(dots, *((lambda x, y, n=n: part(x, y) and min(len(ways) - 1, int(far(x, y) * len(ways))) == n, *way)
                         for n, way in enumerate(ways) if any(way)), drawn_out=False)


def ways(sides: Dict[int, Tuple[Point, Callable[[Dots], Sequence[Dots]], Sequence[Sequence[Tuple[int, float]]]]]) -> Callable:
    """The movement (idle.Figure's) of a creature drawn by SIDES, as idlebeasts.own's, but with several rounds a side, each
    (pose, seconds), of which chance picks the next: {stance: (its standing frame's size, its poses, the rounds)}."""
    timed = {slot: [seconds(*one) for one in rounds] for slot, (_, _, rounds) in sides.items()}
    drawing = own({slot: Side(size, poses, [step for one in timed[slot] for step in one]) for slot, (size, poses, _) in sides.items()})

    def move(picture: bytes, script: bytes):
        standing = {slot: idle.steps(script)[at][0] for slot, at in enumerate(struct.unpack_from(f"<{idle.SLOTS}H", script)) if slot in sides}
        picture, places, loops = drawing(picture, script)
        for slot, rounds in timed.items():
            left = iter(loops[slot])
            loops[slot] = Rounds(standing[slot], tuple(list(islice(left, len(one))) for one in rounds), late=True)
        loops[idle.WEST] = loops[idle.EAST]
        return picture, places, loops
    return move


# ---- the silt spawn: the body is in the silt; the arms writhe, each at its own time -----------------------------------
def spawn_toward(dots: Dots) -> List[Dots]:
    right, left, low = but(box(24, 0, 36, 12), box(24, 0, 24, 8)), box(0, 0, 11, 12), box(30, 12, 37, 20)
    def pose(r, l, w):
        return bent(dots, (right, (25, 10), r), (left, (11, 3), l), (low, (35, 20), w))
    return [pose([(0, 0), (1, 0), (1, 1), (0, 1), (-1, 1)], [(0, 0), (0, 0), (-1, 0), (-1, 0), (-1, 0)], [(0, 0), (0, 0), (-1, 0)]),
            pose([(0, 0), (1, 0), (1, 0), (0, 0), (0, -1)], [(0, 0), (0, 0), (0, 0), (0, 0), (1, 0)], [(0, 0), (0, 0), (0, -1)]),
            pose([(0, 0), (0, 0), (-1, 0), (-1, 0), (-1, -1)], [(0, 0), (0, 0), (0, 0), (0, 1), (1, 1)], [(0, 0), (0, 0), (1, 0)])]


def spawn_away(dots: Dots) -> List[Dots]:
    left, right, low = box(2, 0, 11, 12), box(27, 0, 37, 12), box(0, 12, 6, 20)
    def pose(l, r, w):
        return bent(dots, (left, (11, 10), l), (right, (27, 3), r), (low, (2, 20), w))
    return [pose([(0, 0), (-1, 0), (-1, 1), (0, 1), (1, 1)], [(0, 0), (0, 0), (1, 0), (1, 0), (1, 0)], [(0, 0), (0, 0), (1, 0)]),
            pose([(0, 0), (-1, 0), (-1, 0), (0, 0), (0, -1)], [(0, 0), (0, 0), (0, 0), (0, 0), (-1, 0)], [(0, 0), (0, 0), (0, -1)]),
            pose([(0, 0), (0, 0), (1, 0), (1, 0), (1, -1)], [(0, 0), (0, 0), (0, 0), (0, 1), (-1, 1)], [(0, 0), (0, 0), (-1, 0)])]


def spawn_side(dots: Dots) -> List[Dots]:
    left, right = box(0, 0, 10, 10), but(box(14, 0, 25, 12), box(14, 7, 21, 12), box(12, 0, 16, 12))
    def pose(l, r):
        return bent(dots, (left, (5, 10), l), (right, (17, 3), r))
    return [pose([(0, 0), (-1, 0), (-1, 0), (0, 0), (1, 0)], [(0, 0), (0, 0), (1, 0), (1, 0), (1, 1)]),
            pose([(0, 0), (-1, 0), (-1, -1), (0, -1), (0, -1)], [(0, 0), (0, 0), (0, 1), (0, 1), (0, 1)]),
            pose([(0, 0), (0, 0), (0, 1), (0, 1), (-1, 1)], [(0, 0), (0, 0), (0, 0), (0, 0), (-1, 1)])]


# ---- the soldier kank: the feelers sound the air, one and then the other, and the jaws open and shut ------------------
def kank_toward(dots: Dots) -> List[Dots]:
    left, right = box(12, 28, 13, 30), box(26, 28, 27, 30)
    jaw, other = box(14, 31, 19, 39), box(20, 31, 26, 39)
    return [moved(dots, (left, -1, -1), (right, 1, 0)), moved(dots, (left, -1, 0), (right, 1, -1)),
            moved(dots, (jaw, -1, 0), (other, 1, 0)), moved(dots, (jaw, 1, 0), (other, -1, 0))]


def kank_away(dots: Dots) -> List[Dots]:
    left, right = box(12, 0, 17, 6), box(22, 0, 27, 6)
    out, back = [(0, 0), (-1, 0), (-1, 0), (-1, 1)], [(0, 0), (0, 0), (1, 0), (1, 0)]
    def pose(one, two):
        return bent(dots, (left, (17, 6), one), (right, (22, 6), [(-x, y) for x, y in two]))
    return [pose(out, back), pose(back, out), pose([(0, 0), (0, 0), (0, -1), (0, -1)], [(0, 0), (0, 0), (0, -1), (0, -1)]),
            pose([(0, 0), (0, 0), (0, 0), (0, 1)], [(0, 0), (0, 0), (0, 0), (0, 1)])]


def kank_side(dots: Dots) -> List[Dots]:
    feeler, near, far = box(45, 4, 53, 8), box(47, 17, 54, 20), box(47, 11, 54, 15)
    return [bent(dots, (feeler, (45, 8), [(0, 0), (0, -1), (0, -2), (0, -3)])), bent(dots, (feeler, (45, 8), [(0, 0), (1, 0), (1, 1)])),
            moved(dots, (near, 0, 1), (far, 0, -1)), moved(dots, (box(50, 16, 54, 20), 0, -1))]


# ---- the giant spider: its palps work, and the round hind part swells with its breath; the legs, a dot thick, stand -----
def flipped(ways: Sequence[Way]) -> List[Way]:
    return [(-x, y) for x, y in ways]


def spider_toward(dots: Dots) -> List[Dots]:
    palp, other, hind = box(24, 22, 26, 27), box(31, 22, 33, 27), box(22, 0, 35, 9)
    work = [(0, 0), (-1, 0), (-1, 0), (-1, -1)]
    return [bent(dots, (palp, (25, 21), work), (other, (32, 21), flipped(work))),
            bent(dots, (palp, (25, 21), flipped(work)), (other, (32, 21), work)), moved(dots, (hind, 0, -1))]


def spider_away(dots: Dots) -> List[Dots]:
    palp, other, hind = box(22, 6, 25, 9), box(28, 6, 31, 9), box(19, 20, 34, 27)
    work = [(0, 0), (-1, 0), (-1, 1)]
    return [bent(dots, (palp, (23, 10), work), (other, (30, 10), flipped(work))),
            bent(dots, (palp, (23, 10), [(0, 0), (0, 0), (1, 0)]), (other, (30, 10), [(0, 0), (0, 0), (-1, 0)])),
            moved(dots, (hind, 0, 1))]


def spider_side(dots: Dots) -> List[Dots]:
    palp, other, hind = box(29, 15, 37, 18), box(30, 19, 37, 22), box(1, 9, 14, 15)
    return [bent(dots, (palp, (28, 17), [(0, 0), (0, -1), (0, -1)]), (other, (29, 21), [(0, 0), (0, 0), (0, 1)])),
            bent(dots, (palp, (28, 17), [(0, 0), (0, 0), (-1, 0)]), (other, (29, 21), [(0, 0), (0, 0), (-1, -1)])),
            moved(dots, (hind, 0, -1))]


# ---- the Sand Howler: its four eyes shut and open by turns, the tail sways, and it breathes low over the ground --------
def shut(dots: Dots, *eyes: Point) -> Dots:
    """DOTS with those of its EYES (the top left dot of the four in each eye's middle) shut: the grey round it, and a darker line under."""
    return painted(dots, {place: like for x, y in eyes for place, like in (
        ((x, y), (x + 2, y)), ((x + 1, y), (x + 2, y)), ((x, y + 1), (x, y + 2)), ((x + 1, y + 1), (x + 1, y + 2)))})


def howler_toward(dots: Dots) -> List[Dots]:
    blue, top, green, red = (5, 15), (9, 12), (8, 18), (13, 16)
    return [shut(dots, blue), shut(dots, red, top), shut(dots, green), moved(dots, (lambda x, y: y < 22, 0, -1)), moved(dots, (lambda x, y: y < 11, 0, -1))]


def howler_side(dots: Dots) -> List[Dots]:
    blue, top, green, red = (37, 4), (41, 1), (40, 7), (45, 5)
    tail, back, head = box(0, 9, 3, 16), box(0, 0, 35, 10), box(36, 0, 52, 13)
    return [shut(dots, blue), shut(dots, red, top), bent(shut(dots, green), (tail, (3, 9), [(0, 0), (-1, 0), (-1, -1), (-1, -1)])),
            moved(dots, (back, 0, -1), (head, 0, -1)), moved(dots, (back, 0, -1))]


def howler_away(dots: Dots) -> List[Dots]:
    middle, left, right, tail = box(7, 0, 10, 3), box(3, 3, 5, 5), box(11, 2, 14, 5), box(7, 24, 10, 30)
    return [moved(dots, (left, -1, 0)), moved(dots, (right, 1, 0), (middle, 0, -1)),
            bent(dots, (tail, (8, 23), [(0, 0), (0, 0), (1, 0), (1, 0)])), moved(dots, (lambda x, y: y < 21, 0, -1)),
            moved(dots, (lambda x, y: 6 < y < 21, 0, -1))]


# ---- the verini of Wake of the Ravager: the tail sways, and it breathes and looks about as a person does ---------------
def verini_toward(dots: Dots) -> List[Dots]:
    tail, face = but(box(10, 0, 18, 8), box(0, 3, 14, 8), box(14, 6, 15, 8)), box(5, 3, 13, 11)
    return [moved(dots, (lambda x, y: 11 < y < 17, 0, -1)), moved(dots, (lambda x, y: y < 17, 0, -1)),
            bent(dots, (tail, (18, 8), [(0, 0), (0, 0), (-1, 0), (-1, 0), (-1, 0)])),
            bent(dots, (tail, (18, 8), [(0, 0), (1, 0), (1, 0), (1, 0), (1, -1)])), moved(dots, (face, -1, 0))]


def verini_away(dots: Dots) -> List[Dots]:
    tail, face = box(7, 28, 13, 40), box(6, 0, 13, 4)
    def down(_x: int, y: int) -> float:
        return (y - 28) / 13
    return [moved(dots, (box(0, 6, 18, 16), 0, -1)), moved(dots, (lambda x, y: y < 17, 0, -1)),
            swept(dots, tail, down, [(0, 0), (0, 0), (-1, 0), (-1, 0), (-1, 0)]),
            swept(dots, tail, down, [(0, 0), (0, 0), (1, 0), (1, 0), (1, 0)]), moved(dots, (face, 1, 0))]


def verini_side(dots: Dots) -> List[Dots]:
    tail, face = box(18, 9, 35, 18), box(0, 2, 7, 8)
    def along_it(x: int, _y: int) -> float:
        return (x - 18) / 18
    return [moved(dots, (box(7, 0, 17, 14), 0, -1)), moved(dots, (box(0, 0, 17, 14), 0, -1)),
            swept(dots, tail, along_it, [(0, 0), (0, 0), (0, -1), (0, -1), (0, -1)]),
            swept(dots, tail, along_it, [(0, 0), (0, 0), (0, 1), (0, 1), (0, 1)]), moved(dots, (face, 0, 1))]


# ---- the mind flayer: the tentacles round the mouth stir, and the fingers; the robe rises a little with its breath -----
def flayer_toward(dots: Dots) -> List[Dots]:
    left, right = box(11, 18, 16, 22), box(20, 19, 24, 21)
    hand, other = box(4, 27, 5, 28), box(32, 27, 33, 28)
    down, up_ = [(0, 0), (0, 1), (0, 1)], [(0, 0), (0, 0), (0, -1)]
    return [bent(dots, (left, (16, 19), down), (right, (20, 19), up_), (hand, (5, 27), [(0, -1)])),
            bent(dots, (left, (16, 19), up_), (right, (20, 19), down), (other, (32, 27), [(0, -1)])),
            moved(dots, (lambda x, y: y < 27, 0, -1))]


def flayer_away(dots: Dots) -> List[Dots]:
    left, right, sleeve, other = box(8, 14, 10, 15), box(20, 14, 22, 15), box(3, 20, 8, 25), box(24, 20, 28, 25)
    return [moved(dots, (left, -1, 0), (sleeve, 0, -1)), moved(dots, (right, 0, -1), (other, 0, -1)),
            moved(dots, (lambda x, y: y < 27, 0, -1))]


def flayer_side(dots: Dots) -> List[Dots]:
    hanging, strands, hand, low = box(10, 18, 13, 24), box(8, 12, 11, 13), box(2, 17, 6, 19), box(2, 28, 6, 30)
    return [bent(dots, (hanging, (12, 18), [(0, 0), (0, 0), (-1, 0), (-1, 0)]), (strands, (11, 13), [(0, 1)]), (hand, (6, 17), [(0, 0), (0, -1)])),
            bent(dots, (hanging, (12, 18), [(0, 0), (1, 0), (1, 0), (1, -1)]), (strands, (11, 13), [(-1, 0)]), (low, (6, 28), [(0, 0), (0, -1)])),
            moved(dots, (lambda x, y: y < 27, 0, -1))]


# ---- the rounds, (pose, seconds), and which creature is which ---------------------------------------------------------
WRITHES = (((0, .4), (1, .35), (2, .35), (1, .3), (0, .3)), ((0, .3), (3, .4), (0, .25), (2, .4), (0, .3)),
           ((2, .35), (1, .4), (0, .3), (3, .45), (0, .5)), ((0, .9), (1, .5), (0, .45), (3, .4)))
SPAWN = ways({idle.TOWARD: ((38, 23), spawn_toward, WRITHES), idle.AWAY: ((38, 23), spawn_away, WRITHES),
              idle.EAST: ((26, 26), spawn_side, WRITHES)})
SOUNDS = (((0, .8), (1, .35), (2, .35), (1, .3), (0, .5)), ((0, .5), (3, .3), (4, .14), (3, .2), (4, .14), (0, .7)),
          ((2, .4), (0, .2), (1, .3), (0, 1.0)), ((0, 1.9), (3, .4), (0, .4)))
KANK = ways({idle.TOWARD: ((40, 41), kank_toward, SOUNDS), idle.AWAY: ((40, 44), kank_away, SOUNDS), idle.EAST: ((55, 37), kank_side, SOUNDS)})
FEELS = (((0, .9), (1, .16), (2, .16), (1, .16), (0, .6)), ((0, .5), (3, .7), (0, .8), (3, .7), (0, .4)),
         ((3, .6), (0, .4), (2, .2), (0, .9)), ((0, 1.6), (1, .2), (0, .3), (3, .7)))
SPIDER = ways({idle.TOWARD: ((57, 35), spider_toward, FEELS), idle.AWAY: ((55, 36), spider_away, FEELS), idle.EAST: ((42, 42), spider_side, FEELS)})
BREATH = ((5, .2), (4, .5), (5, .2))  # (the back first, then the head with it)
BLINKS = (((0, .7), *BREATH, (0, .3), (1, .16), (0, .4)), ((0, .5), (2, .18), (0, .5), *BREATH, (0, .3)),
          (*BREATH, (0, .6), (3, .2), (0, .5)), ((1, .15), (2, .15), (3, .15), (0, .5), *BREATH))
STIRS = (((0, .7), *BREATH, (0, .3), (1, .5), (0, .4)), ((0, .5), (2, .5), (0, .5), *BREATH, (0, .3)),
         (*BREATH, (0, .6), (3, .4), (0, .5)), ((3, .3), (0, .2), (3, .3), (0, .5), *BREATH))
HOWLER = ways({idle.TOWARD: ((19, 34), howler_toward, BLINKS), idle.AWAY: ((18, 34), howler_away, STIRS), idle.EAST: ((53, 25), howler_side, BLINKS)})
SWAYS = (((0, .9), (1, .17), (2, .55), (1, .17), (0, .4)), ((3, .4), (0, .2), (4, .45), (0, .2), (3, .35), (0, .8)),
         ((5, 1.3), (0, .5), (1, .17), (2, .55), (1, .17)), ((0, 1.6), (4, .4), (0, .3), (3, .4), (0, .5)))
VERINI = ways({idle.TOWARD: ((19, 28), verini_toward, SWAYS), idle.AWAY: ((19, 41), verini_away, SWAYS), idle.EAST: ((36, 26), verini_side, SWAYS)})
CURLS = (((0, .6), (1, .3), (2, .3), (1, .3), (0, .5)), ((3, .7), (0, .9)), ((2, .35), (0, .25), (1, .35), (0, .3), (3, .7), (0, .5)),
         ((0, 1.8), (3, .7), (0, .4)))
FLAYER = ways({idle.TOWARD: ((37, 42), flayer_toward, CURLS), idle.AWAY: ((32, 42), flayer_away, CURLS), idle.EAST: ((27, 42), flayer_side, CURLS)})

NUMBERED = (
    idle.Figure(1312, 0, SPIDER),
    idle.Figure(2151, 0, HOWLER),
    *(idle.Figure(0, number, VERINI) for number in (2850, 2852, 2853, 2854, 2855, 2858, 2859, 2860, 2861, 2863)),
    *(idle.Figure(0, number, FLAYER) for number in (2884, 2885, 2887, 2888, 2889, 2890, 2891)),
)
DRAWN = {"silt-spawn": SPAWN, "kank": KANK}


def figures(objects: gff.Chunks, wake: bool) -> List[idle.Figure]:
    """Those of them OBJECTS, a copy with the Isles' figures in it, has."""
    return idlebeasts.figures(objects, wake, NUMBERED, DRAWN)
