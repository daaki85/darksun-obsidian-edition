"""The weapons in the party's hands on the map (both games).

The game's own armed people stand and strike in the party's poses, nearly to the pixel, so the party's
weapons are theirs: the sword of picture 246, the axe of 239, the club of 1742, the staff of 1179 and the
gythka of the thri-kreen 2331, each lifted from the frame of the same pose, but for the walk toward the viewer
and away (TOWARD, AWAY). The kinds no one of the game's carries (the mace, the pick, the polearm, the sequel's)
have their heads on those hafts. Half-giants have them larger, along the same lines, their swords solid blades
with a light and a gray edge, and the thri-kreen in their own claws.

DATA holds the drawings, one for each kind and pose: a line "kind: pose fist" (the fist's column and row in
the drawing), then its rows. 0-4 are the blade's or head's shades, dark to light, and a-e the wood's, both in
front of the body; 5-9 and A-E are the same behind it. Its last sections are for each figure. "fists": where
its fists are in each pose, the hand the game's people use first. "arms": the line of the arm that holds the
weapon in each pose, from the shoulder to the hand, and past a "/" any other arm on the shaft. "slide": how much
higher over the ground than in pose 0 the fist is, in each of the poses 0-10. "room": how much wider and taller
than the game's own frame each picture must be for the longest weapon; "small": how much taller the small figure
is. A shaft lies in the hand and goes behind that arm, never over it: drawn over the elbow or the wrist, it leaves
the hand loose in the air."""

import os
from functools import lru_cache
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import game, shines, spriteparts as sp

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "party-weapons.txt")
HIT = sp.WALK_FRAMES + 9  # (the poses: walking 0-14, fighting 15-23, then being hit)
HIT_FRAME = 12
# The game's own people hold their weapon in the hand to the right of the picture, whichever way they face: these
# poses' figures in their left, by the names the hand finder has for them (spritegrips), so that the right one is free
# for the shield, the torch or a second weapon. The thri-kreen, seen from the side, use an upper claw.
LEFT_HANDED = frozenset((0, 3, 4, 5, 6, 12, 16, 20))
KREEN_LEFT_HANDED = frozenset((2, 11, 12, 13, 14, 17, 20))
# Where the people's near arm is back at the hip (12), the half-giants' is still held out, as in the next step.
GIANTS_AS_NEXT = 12

ONE_HANDED = ("sword", "short sword", "dagger", "great sword", "axe", "mace", "club", "pick", "cahulaks")
TWO_HANDED = ("great sword",)  # (of those above: the rest are LONG)
LONG = ("staff", "great axe", "polearm", "gythka", "trikal", "lotulis", "spear", "javelin")
# Standing and walking toward the viewer (0, 3-6) or away (1, 7-10), people and half-giants carry a weapon one way
# in every step, so that it neither jumps nor goes: a long one upright, pose 0's drawing at one height over the ground
# however the hand swings, any other pose 0's or 1's in the swinging hand. (The game's own swordsman points his at the
# viewer, a white pixel or two at the fist, and from behind shows it in one step of four.) Seen from behind it is
# behind the figure.
TOWARD, AWAY = (0, 3, 4, 5, 6), (1, 7, 8, 9, 10)
# Item types with a drawing of their own, where spritegear.WEAPON_SHAPES has the nearest of the game's kinds
KINDS = {
    **dict.fromkeys((game.TWOHAND_SWORD_TYPE, game.METAL_TWOHAND_SWORD_TYPE, game.BONE_GREAT_SWORD_TYPE), "great sword"),
    **dict.fromkeys((game.LOTULIS_TYPE, game.METAL_LOTULIS_TYPE, game.OBSIDIAN_LOTULIS_TYPE), "lotulis"),
    **dict.fromkeys((game.JAVELIN_TYPE, game.METAL_JAVELIN_TYPE), "javelin"),
    game.DOUBLE_SPEAR_TYPE: "spear", game.TRIKAL_TYPE: "trikal",
}

# A walking picture's frame 0 is the member's small figure too (the inventory's party column), in a box 32 rows high
# that shows a taller one from the top, its feet cut off. So frame 0 keeps no more room above than the box has (the
# half-giants', taller than it, two rows), a long weapon's end cut, and the figure standing toward the viewer has a
# frame of its own after the game's (sprites.Pictures.build), which the party's script shows instead
# (sprites.standing_script).
SMALL, STANDING = 0, sp.WALK_FRAMES

PEOPLE, HALF_GIANTS, THRI_KREEN = "people", "half-giants", "thri-kreen"
ARM_WIDTH = {PEOPLE: 2.6, HALF_GIANTS: 5.1, THRI_KREEN: 2.6}  # (half an arm's width, squared)
BODIES = {2072: HALF_GIANTS, 2074: HALF_GIANTS, sp.KREEN: THRI_KREEN}


class Held(NamedTuple):
    """A pose's drawing borrowed for another: POSE's, turned over (MIRRORED), in FRONT of the body or behind."""
    pose: int
    mirrored: bool
    front: bool


def _held(rows) -> Dict[int, Held]:
    return {pose: Held(source, bool(mirrored), bool(front)) for pose, (source, mirrored, front) in rows.items()}


# The second weapon, in the other fist: another pose's drawing at the angle that arm has.
_PEOPLE_SECOND = _held({
    **{pose: (0, 1, 1) for pose in TOWARD}, **{pose: (1, 1, 0) for pose in AWAY},
    2: (2, 0, 0), 11: (11, 0, 0), 12: (14, 0, 0), 13: (13, 0, 0), 14: (14, 0, 0),
    15: (20, 0, 1), 16: (20, 0, 1), 17: (21, 0, 1), 18: (17, 0, 1), 19: (20, 0, 1), 20: (17, 0, 0), 21: (22, 0, 1),
    22: (20, 0, 0), 23: (21, 0, 0), HIT: (2, 0, 1)})
SECOND = {
    PEOPLE: _PEOPLE_SECOND,
    HALF_GIANTS: {**_PEOPLE_SECOND, GIANTS_AS_NEXT: _PEOPLE_SECOND[GIANTS_AS_NEXT + 1]},
    THRI_KREEN: _held({
        0: (0, 1, 1), 1: (1, 1, 0), 2: (2, 0, 1), 3: (3, 1, 1), 4: (4, 1, 1), 5: (5, 1, 1), 6: (6, 1, 1), 7: (7, 1, 0),
        8: (8, 1, 0), 9: (9, 1, 0), 10: (10, 1, 0), 11: (11, 0, 1), 12: (12, 0, 1), 13: (13, 0, 1), 14: (14, 0, 1),
        15: (16, 0, 1), 16: (22, 0, 1), 17: (14, 0, 1), 18: (16, 0, 0), 19: (18, 0, 0), 20: (16, 0, 0), 21: (22, 0, 1),
        22: (22, 0, 1), 23: (21, 0, 1), HIT: (11, 0, 1)}),
}
# Being hit, the weapon trails from the low hand, and a second is flung up. The elf man alone stands to take it.
STRUCK = {PEOPLE: Held(17, False, True), HALF_GIANTS: Held(17, False, True), THRI_KREEN: Held(16, False, True)}
ELF_MAN = 2061
DWARF_WOMAN = 2053  # (the game has no picture of her raising a blow at the viewer: she stands in it, as in pose 0)
ELF_STRUCK, ELF_STRUCK_SECOND = Held(0, True, True), Held(0, False, True)

WOOD = (129, 136, 139, 141, 182)
# Each material's shades (game.MATERIALS), of a blade and of a heavier head
BLADES = {1: (207, 206, 62, 63, 156), 2: (210, 210, 212, 213, 215), 3: (17, 17, 20, 24, 28), 4: (20, 212, 214, 216, 46)}
HEADS = {0: WOOD, 1: (207, 206, 62, 63, 156), 2: (210, 211, 212, 213, 215), 3: (17, 18, 20, 24, 28), 4: (20, 22, 27, 214, 217)}
BONE, METAL = 1, 4
DARK_EDGE = 1

Point = Tuple[int, int]
Cell = Tuple[int, int, int, bool, bool]  # (across and down from the fist, the shade, wood, in front of the body)


class Paint(NamedTuple):
    """A weapon's colours: its HEAD's and its wood's shades, dark to light, and what a magic one's light shades
    shimmer in (none: it isn't magic)."""
    head: Sequence[int]
    wood: Sequence[int]
    shine: Sequence[int] = ()


@lru_cache(maxsize=1)
def _data() -> Dict[str, str]:
    """DATA's sections, by name."""
    with open(DATA, encoding="ascii") as f:
        sections = f.read().split("\n# ")[1:]
    return dict(section.split("\n", 1) for section in sections)


@lru_cache(maxsize=None)
def drawings(body: str) -> Dict[Tuple[str, int], Tuple[Cell, ...]]:
    """{(kind, pose): the weapon's pixels round the fist} for BODY."""
    out = {}
    for drawing in _data()[body].strip().split("\n\n"):
        head, *rows = drawing.split("\n")
        kind, rest = head.split(": ")
        pose, fist = rest.split(" ")
        fx, fy = map(int, fist.split(","))
        out[kind, int(pose)] = tuple(
            (x - fx, y - fy, (ord(c.lower()) - ord("a")) if c.isalpha() else int(c) % 5, c.isalpha(),
             c.islower() if c.isalpha() else c < "5")
            for y, row in enumerate(rows) for x, c in enumerate(row) if c != ".")
    if body != THRI_KREEN:
        for pose in TOWARD + AWAY:
            for kind in LONG:
                out[kind, pose] = tuple((*cell, front and pose in TOWARD) for *cell, front in out[kind, 0])
            for kind in ONE_HANDED:
                if pose > 1:
                    out[kind, pose] = out[kind, 0] if pose in TOWARD else tuple((*cell, False) for *cell, _ in out[kind, 1])
    if body == HALF_GIANTS:
        out.update({(kind, GIANTS_AS_NEXT): out[kind, GIANTS_AS_NEXT + 1] for kind in ONE_HANDED + LONG})
    return out


@lru_cache(maxsize=1)
def _arms() -> Dict[int, List[List[List[Point]]]]:
    """{model: in each pose, the line of the arm that holds the weapon, then any other arm on the shaft}."""
    arms = {}
    for line in _data()["arms"].split("\n"):
        if line:
            model, *poses = line.split(" ")
            arms[int(model)] = [[[tuple(map(int, p.split(","))) for p in arm.split("-")] for arm in pose.split("/")]
                                for pose in poses]
    return arms


@lru_cache(maxsize=1)
def _slides() -> Dict[int, Dict[int, int]]:
    """{model: how much further up an upright shaft than in pose 0 the hand is, in each pose that has one}."""
    rows = (list(map(int, line.split())) for line in _data()["slide"].split("\n") if line)
    return {model: dict(enumerate(slides)) for model, *slides in rows}


@lru_cache(maxsize=1)
def _figures() -> Tuple[Dict[Tuple[int, str], List[Point]], Dict[int, List[Point]]]:
    """({(model, "main" or "second"): the fist in each pose}, {figure: the room round each frame})."""
    def points(text):
        return [tuple(map(int, p.split(","))) for p in text.split()]
    fists = {}
    for line in _data()["fists"].split("\n"):
        if line:
            model, hand, text = line.split(" ", 2)
            fists[int(model), hand] = points(text)
    rooms = {}
    for line in _data()["room"].split("\n"):
        if line:
            figure, text = line.split(" ", 1)
            rooms[int(figure)] = points(text)
    return fists, rooms


@lru_cache(maxsize=1)
def _small() -> Dict[int, int]:
    """{figure: the room above its small picture}."""
    return {int(figure): int(top) for figure, top in (line.split() for line in _data()["small"].split("\n") if line)}


def pose_of(model: int, frame: int, combat: bool) -> Optional[int]:
    """The pose of MODEL's walking or COMBAT picture's FRAME; None where the hands hold nothing (the bow's, the
    fallen)."""
    if not combat:
        return frame
    if model == DWARF_WOMAN and frame == 0:
        return 0
    return HIT if frame == HIT_FRAME else sp.WALK_FRAMES + frame if frame < 9 else None


def left_handed(model: int, frame: int, combat: bool) -> bool:
    """Whether the weapon is in the hand spritegrips finds as the left."""
    pose = pose_of(model, frame, combat)
    if BODIES.get(model) == HALF_GIANTS and pose == GIANTS_AS_NEXT:
        return False
    return pose in (KREEN_LEFT_HANDED if model == sp.KREEN else LEFT_HANDED)


def room(layer: int, combat: bool, frame: int) -> Tuple[int, int]:
    """The room FRAME of a picture keeps round the game's own for LAYER's (a model's, or a half-elf's figure's)
    weapons: (each side, above). The same whatever is held, so that a figure stands where it stood when its gear
    changes."""
    rooms = _figures()[1].get(layer)
    if not rooms:
        return (10, 10) if combat else (6, 2)
    if combat:
        return rooms[sp.WALK_FRAMES + frame]
    if frame == SMALL:
        return rooms[0][0], _small()[layer]
    return rooms[0 if frame == STANDING else frame]


def fist(model: int, frame: int, combat: bool, own=None, second: bool = False) -> Point:
    """The fist the weapon is in on MODEL's FRAME, or the one a SECOND is in. OWN: a half-elf's own figure
    (spritegear.Own)."""
    x, y = _figures()[0][model, "second" if second else "main"][pose_of(model, frame, combat)]
    return (x if own is None else own.at(x, y)), y


def _apart(at: Point, a: Point, b: Point) -> float:
    """How far AT is from the line A to B, squared."""
    (x, y), (ax, ay), (bx, by) = at, a, b
    dx, dy = bx - ax, by - ay
    along = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / ((dx * dx + dy * dy) or 1)))
    return (ax + along * dx - x) ** 2 + (ay + along * dy - y) ** 2


def arms(model: int, frame: int, combat: bool, own=None) -> List[List[Point]]:
    """The line of the arm that holds the weapon in MODEL's FRAME, from its shoulder to its fingers, then those of
    any other arm on the shaft."""
    lines = _arms()[model][pose_of(model, frame, combat)]
    return lines if own is None else [[(own.at(x, y), y) for x, y in line] for line in lines]


def _in_hand(cells: Sequence[Cell], hand: Point) -> List[Cell]:
    """CELLS moved until the shaft lies in the HAND (counted from the fist), which is wrapped round it: sideways or
    up and down, whichever is less."""
    x, y = hand

    def off(past: Sequence[int]) -> int:
        return max(0, min(past)) + min(0, max(past)) if past else 99
    dx = off([cx - x for cx, cy, _, wood, _ in cells if wood and cy == y])
    dy = off([cy - y for cx, cy, _, wood, _ in cells if wood and cx == x])
    dx, dy = (dx, 0) if abs(dx) <= abs(dy) else (0, dy)
    return cells if 99 in (dx, dy) else [(cx - dx, cy - dy, *rest) for cx, cy, *rest in cells]


def _on(lines: Sequence[Sequence[Point]], model: int) -> Callable[[int, int], bool]:
    """Whether a pixel is on one of the arms drawn round LINES."""
    width = ARM_WIDTH[BODIES.get(model, PEOPLE)]
    return lambda x, y: any(_apart((x, y), a, b) <= width for line in lines for a, b in zip(line, line[1:]))


def kind_of(item_type: int) -> Optional[str]:
    """Which drawing an item type held in the hand has, or None (a shield, a bow, a sling)."""
    from .spritegear import WEAPON_SHAPES
    kind = KINDS.get(item_type) or WEAPON_SHAPES.get(item_type)
    return kind if kind in ONE_HANDED or kind in LONG else None


def paint_of(item: Tuple) -> Paint:
    """ITEM's colours (spritegear.armed's: type, material, a name or MAGIC, a glow)."""
    from . import spritegear as sg
    kind, material = kind_of(item[0]), item[1]
    whole = sg.FLAME if item[0] == sg.FLAME_BLADE else sg._whole(sg.SPELL_WEAPONS[item[0]]) if item[0] in sg.SPELL_WEAPONS else None
    if whole:  # (made by a spell: it glows all over)
        dark, body, light = whole
        shades = (dark, dark, body, light, light)
        return Paint(shades, shades)
    ramps = BLADES if kind in ("sword", "short sword", "dagger", "great sword") else HEADS
    head = ramps.get(material, ramps[METAL])
    named = sg.BLADE_COLOURS.get(item[2]) if len(item) > 2 else None
    if named:
        dark, body, light = named
        head = (dark, dark, body, light, light)
    return Paint(head, WOOD, sg._glow(item) if named or sg._magic(item) else ())


def _shining(cells: Sequence[Cell]) -> set:
    """The pixels of a magic weapon that shimmer: every other one of its blade's or head's light shades, or, on one
    all of wood, small glints spaced along it."""
    metal = [(x, y) for x, y, shade, wood, _ in cells if not wood and shade >= 3 and (x + y) % 2 == 0]
    if metal or any(not wood for _, _, _, wood, _ in cells):
        return set(metal)
    lit = sorted(((x * x + y * y, x, y) for x, y, shade, _, _ in cells if shade >= 2))
    return {(x, y) for _, x, y in lit[2::4]}


def _hold(out, body, at: Point, cells: Sequence[Cell], paint: Paint, reach: int, kreen: bool,
          arm: Callable[[int, int], bool] = lambda x, y: False) -> None:
    """CELLS drawn on OUT round the fist AT; BODY: the figure before its weapons. The fingers stay in front, and
    all of the ARM."""
    shining = _shining(cells) if paint.shine else ()
    drawn, wooden = [], all(wood for _, _, _, wood, _ in cells)
    for dx, dy, shade, wood, front in cells:
        x, y = at[0] + dx, at[1] + dy
        if not (0 <= y < len(out) and 0 <= x < len(out[y])):
            continue
        under = body[y][x]
        if under is not None and (not front or dx * dx + dy * dy <= reach and (kreen or 128 <= under <= 154)
                                  or arm(x, y)):
            continue
        out[y][x] = paint.shine[(x + 2 * y) % len(paint.shine)] if (dx, dy) in shining else (paint.wood if wood else paint.head)[shade]
        if wooden or not wood:
            drawn.append((x, y))
    shines.mark(out, drawn, paint.shine, at)


def _edged(cells: Sequence[Cell]) -> List[Cell]:
    """CELLS with the blade or head light but for a dark lower right side: bone is as pale as the desert's sand, where
    the mixed light shades of a steel blade leave nothing to see. The light ones run unbroken from hand to tip; the
    handle past them is dark, not a row of light dots."""
    head = {(x, y): shade for x, y, shade, wood, _ in cells if not wood}

    def light(x, y):
        beside = [head.get(at, 0) for at in ((x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1))]
        return head[x, y] > 2 or head[x, y] == 2 and max(beside) > 2 and not (beside[0] and not beside[2] or
                                                                              beside[1] and not beside[3])
    return [(x, y, shade if wood else max(shade, 3) if light(x, y) else DARK_EDGE, wood, front)
            for x, y, shade, wood, front in cells]


def _moved(cells: Sequence[Cell], held: Held) -> List[Cell]:
    return [(-x if held.mirrored else x, y, shade, wood, held.front) for x, y, shade, wood, _ in cells]


def draw(out, model: int, frame: int, combat: bool, items: Sequence[Tuple], pad: int, own=None) -> None:
    """The weapons in ITEMS (the first in the hand the game's people use, a second in the other) drawn on OUT, a
    FRAME of MODEL's padded by PAD. OWN: a half-elf's own figure (spritegear.Own)."""
    pose = pose_of(model, frame, combat)
    if pose is None or not items:
        return
    kind_of_body = BODIES.get(model, PEOPLE)
    shapes = drawings(kind_of_body)
    before = [list(row) for row in out]
    for n in reversed(range(min(len(items), 2))):
        held = SECOND[kind_of_body][pose] if n else STRUCK[kind_of_body] if pose == HIT else None
        if pose == HIT and model == ELF_MAN:
            held = ELF_STRUCK_SECOND if n else ELF_STRUCK
        kind = kind_of(items[n][0])
        cells = shapes[kind, held.pose if held else pose]
        cells = _moved(cells, held) if held else cells
        if items[n][1] == BONE:
            cells = _edged(cells)
        x, y = fist(model, frame, combat, own, second=n > 0)
        lines = arms(model, frame, combat, own) if kind in LONG + TWO_HANDED and not n else []
        if lines and kind in LONG:
            hand = lines[0][-1]
            cells = _in_hand(cells, (hand[0] - x, hand[1] - y))
            up = _slides().get(model, {}).get(pose, 0)
            cells = [(cx, cy + up, *rest) for cx, cy, *rest in cells]
        _hold(out, before, (x + pad, y + pad), cells, paint_of(items[n]),
              5 if kind_of_body == HALF_GIANTS else 2, kind_of_body == THRI_KREEN,
              _on([[(ax + pad, ay + pad) for ax, ay in line] for line in lines], model))
