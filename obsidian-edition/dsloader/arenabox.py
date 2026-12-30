"""The two who call the fights from the stone box over Draj's arena (area 42), moving as the gallery beside them does: the old
Announcer, whom the game painted into the box itself as one still picture without a script, and Papan, who has the box after the
war (art/grey-isles/scenery/sl/papan-box.chunk), one still picture too.

Each new frame is made here from the player's own picture: the chest rises, the face turns to one side of the gallery and the
other, and the Announcer lifts a hand to the crowd. The turned faces are drawn dot by dot (FACES, PAPAN_FACES), since a head only
moved aside doesn't look turned. Nothing of the stone is touched, for he stands behind the rim and in front of the dark.
Like the crowd (islesart.CROWD), and unlike the figures on the sand (idle.py), they move in DOSBox too: scenery with a round
of its own, played again and again."""

import struct
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import art, gff

OBJECT, PICTURE = 1203, 1860  # the box with the Announcer in it
SCRIPT = 21860  # (20000 and the picture's number, as idle.SCRIPTS: a saved game keeps it, so never renumber)
SIZE, FOOT = (64, 63), (31, 62)  # his picture's, and where it hangs
BLACK, INSIDE = 0xFE, 0x50  # behind him: the doorway, and the box's dark red wall
DOORWAY = 26  # (the doorway's last row; the wall is under it)
MAN = 35, 21, 57, 41  # (left, top, right, bottom: the rim begins under him)
WALL = frozenset((0x50, 0x51, 0x52, 0x53, BLACK))
ROBE = frozenset((0x35, 0xBC, 0xBD, 0xBE, 0xBF, 0xC0, 0xC1, 0xCF))
WAIST = 32  # (his)
HAND = 53, 33, 57, 38  # his left hand, from the cuff down
# His arm on its way up, from the shoulder to the cuff, over what is left of him: (first column, row, colours)
LOWERED = ((54, 30, (0x35,)), (52, 31, (0xBE, 0xC0, 0xBE, 0x35)), (51, 32, (0x35, 0xBD)), (51, 33, (0x35, 0x81, 0xCF)))
LIFTED = ((52, 31, (0xBE, 0xC0, 0x35)), (51, 32, (0xBD, 0xBE, 0xBF, 0xC0, 0x35)), (51, 33, (0x81, 0xCF, 0xBD, 0xBE, 0xBF)),
          (52, 34, (0x81, 0xCF, 0x35)))
# (held out to the side the hand is seen from its end: drawn here too, its cuff first)
HELD_OUT = ((52, 29, (0xBE, 0xBF, 0x35)), (52, 30, (0xBE, 0xC0, 0xBE, 0x35)), (51, 31, (0xBD, 0xBE, 0xBF, 0xBE, 0x35)),
            (51, 32, (0x35, 0xCF, 0xBD, 0x35)), (51, 33, (0x35, 0x81, 0xCF)),
            (55, 27, (0x93, 0x92)), (54, 28, (0xF9, 0x96, 0x98, 0x85)), (54, 29, (0xFA, 0x92, 0x96, 0x93)), (55, 30, (0x83, 0x85)))
RAISED = ((53, 28, (0xBE, 0xBF, 0xC0, 0x35)), (52, 29, (0xBF, 0xC0, 0xBE, 0xBF, 0x35)), (52, 30, (0xBD, 0xBF, 0xBE, 0x35)),
          (51, 31, (0xCF, 0xBD, 0xBE, 0x35)), (51, 32, (0x81, 0xCF, 0xBD, 0x35)), (51, 33, (0x35, 0x81, 0xCF)))
# The heads turned: half to the left, to the left, half to the right, to the right. ".." is nothing, "--" the dot of the head at rest.
# The face goes round inside the head: the far eye and cheek narrow away, the nose comes to the edge, and hair or hood fills the near side.
FACE_AT, FACES = (41, 21), ("""
    .. .. d5 ab aa d5 .. ..
    .. d5 9c aa d5 d5 18 ..
    d5 ab aa 90 d5 aa 3c d2
    3a c5 90 3d c2 d5 d2 d2
    .. 81 fe 82 fe 85 3c d2
    -- 92 97 92 92 85 81 18
    -- 84 90 d2 c2 84 81 fe
    -- -- 82 92 86 86 fe 81""", """
    .. .. d5 ab aa d5 .. ..
    .. d5 9c aa aa d5 18 ..
    d5 ab aa d5 aa 18 d5 d2
    3a 90 d2 3d d5 aa 3c d2
    .. fe 82 fe 85 90 d5 d2
    97 94 92 92 85 84 3c 18
    -- 90 d2 c2 84 85 81 fe
    -- 82 92 82 86 81 fe 81""", """
    .. .. d5 ab aa d5 .. ..
    .. d5 9c ab aa d5 d2 ..
    d5 ab aa d5 90 aa 3c d2
    d5 aa c5 90 d2 3d c2 d2
    .. 3c 85 82 fe 82 fe 18
    -- 81 85 92 94 97 92 fe
    -- -- 84 85 90 d2 c2 fe
    -- -- 81 86 82 92 86 81""", """
    .. .. d5 ab aa d5 .. ..
    .. d5 9c ab aa d5 d2 ..
    d5 ab 9c aa d5 aa 3c d2
    d5 aa d5 aa 90 d2 3d c2
    3c d5 90 85 92 fe 82 fe
    -- 3c 84 85 92 94 94 97
    -- -- 81 84 85 90 d2 c2
    -- -- -- 81 86 82 92 82""")
PAPAN_FACE_AT, PAPAN_FACES = (7, 3), ("""
    48 44 43 43 48 48 47 46 .. ..
    43 8b 8d 8b 89 42 47 47 46 ..
    81 84 8d 81 84 87 46 46 47 46
    8d 94 97 94 8b 87 46 45 47 46
    46 94 96 93 89 86 46 45 47 46
    50 85 4c 85 89 11 46 46 47 46
    50 94 8d 89 86 42 46 46 47 47
    50 50 89 89 87 86 11 46 47 47""", """
    49 44 43 43 48 48 47 46 .. ..
    43 8d 8b 89 42 48 47 47 46 ..
    8d 81 84 8b 87 42 47 46 47 46
    97 94 8d 8b 89 87 46 45 47 46
    96 94 93 8b 89 86 46 45 47 46
    50 4c 85 8d 89 11 46 46 47 46
    50 94 8d 89 86 42 46 46 47 47
    50 89 89 87 86 11 46 46 47 47""", """
    48 49 49 44 43 43 47 46 .. ..
    48 49 43 8b 8d 8b 89 42 46 ..
    47 48 81 84 8d 81 84 87 46 46
    47 47 8d 94 97 94 8b 87 46 46
    46 47 8d 94 96 93 89 86 46 46
    50 46 8d 85 4c 85 89 45 47 46
    50 46 89 94 8d 89 86 46 47 47
    50 50 45 89 89 87 86 46 47 47""", """
    48 49 49 48 44 43 43 46 .. ..
    48 49 48 43 89 8b 8d 43 46 ..
    47 49 47 46 87 81 84 8d 81 46
    47 48 47 45 89 8b 94 97 94 46
    46 48 47 45 89 8d 94 96 8d 46
    50 47 47 46 86 89 85 4c 85 46
    50 46 47 42 86 89 8d 94 46 47
    50 50 46 45 11 87 89 89 46 47""")

STAND, BREATH, HALF_LEFT, LEFT, HALF_RIGHT, RIGHT, LOW, LIFT, OUT, RAISE = range(10)
# (frame, how long it stands, in 96ths of a second). Lengths unlike the crowd's rounds, so they drift apart.
LOOK_LEFT = (HALF_LEFT, 10), (LEFT, 80), (HALF_LEFT, 10)
LOOK_RIGHT = (HALF_RIGHT, 10), (RIGHT, 80), (HALF_RIGHT, 10)
ROUND = ((STAND, 70), (BREATH, 60), (STAND, 60), *LOOK_LEFT, (STAND, 50), (BREATH, 60), (STAND, 40),
         (LOW, 8), (LIFT, 8), (OUT, 8), (RAISE, 45), (OUT, 9), (RAISE, 45), (OUT, 8), (LIFT, 8), (LOW, 8), (STAND, 60), *LOOK_RIGHT)
PAPAN_ROUND = ((STAND, 80), (BREATH, 65), (STAND, 55), *LOOK_RIGHT, (STAND, 60), (BREATH, 65), (STAND, 70), *LOOK_LEFT)
# Papan's picture lies over the Announcer's, its corner here in that one's. In hers: the waist.
PAPAN_AT, PAPAN_WAIST = (35, 20), 15
# Where the Announcer ever is under her: the first column and the last by row (a hand in the air is a stretch of its own)
COVERS = (((8, 11),), ((7, 12),), ((6, 13), (21, 21)), *(((6, 13), (20, 22)),) * 2, ((5, 15), (19, 22)), ((3, 17), (19, 22)), ((2, 21),),
          *(((1, 22),),) * 2, *(((0, 21),),) * 7, ((1, 21),), ((2, 20),), ((2, 19),), ((2, 22),), ((2, 17),))
COVER = frozenset((x, y) for y, runs in enumerate(COVERS) for first, last in runs for x in range(first, last + 1))
Rows = List[List[Optional[int]]]
Point = Tuple[int, int]
Dots = Dict[Point, int]


def script(round_: Sequence[Tuple[int, int]], foot: Point) -> bytes:
    """SCMD for a picture that plays ROUND_ again and again from slot 0, hung by FOOT."""
    steps = [*((frame, wait, 0, 0, 0, *foot, 0) for frame, wait in round_), (0, 0, 1, 0, 0, *foot, 0)]
    return struct.pack("<36H", *[0] * 36) + b"".join(struct.pack("<BBBbbbbB", *step) for step in steps)


def dots(rows: Rows, box: Tuple[int, int, int, int]) -> Dots:
    left, top, right, bottom = box
    return {(x, y): rows[y][x] for y in range(top, bottom + 1) for x in range(left, right + 1) if rows[y][x] is not None}


def man(rows: Rows) -> Dots:
    """The Announcer without the box: on each row all from his first dot to his last (the shadows in his robe are the doorway's black)."""
    out: Dots = {}
    left, top, right, bottom = MAN
    for y in range(top, bottom + 1):
        own = [x for x in range(left, right + 1) if rows[y][x] not in WALL]
        out.update({(x, y): rows[y][x] for x in range(own[0], own[-1] + 1)})
    return out


def risen(figure: Dots, waist: int) -> Dots:
    """FIGURE with all over WAIST a dot higher, and that row drawn twice."""
    return {**{(x, y - 1): dot for (x, y), dot in figure.items() if y <= waist}, **{(x, y): dot for (x, y), dot in figure.items() if y >= waist}}


def turned(figure: Dots, at: Point, face: str) -> Dots:
    """FIGURE with the FACE drawn over its head, that one's corner AT."""
    out = dict(figure)
    for y, row in enumerate(face.split("\n")[1:], at[1]):
        for x, dot in enumerate(row.split(), at[0]):
            if dot == "..":
                out.pop((x, y), None)
            elif dot != "--":
                out[x, y] = int(dot, 16)
    return out


def armed(figure: Dots, sleeve: Sequence[Tuple[int, int, Sequence[int]]], wrist: Optional[Point] = None, up: bool = False) -> Dots:
    """The Announcer with his hand at WRIST (its cuff's first dot), fingers UP or down, and the SLEEVE that reaches it.
    Without a WRIST the hand is in SLEEVE."""
    left, top, right, bottom = HAND
    hand = {at: dot for at, dot in figure.items() if left <= at[0] <= right and top <= at[1] <= bottom}
    out = {at: dot for at, dot in figure.items() if at not in hand and not (at[0] >= 54 and at[1] >= 30)}
    out.update({(x + n, y): dot for x, y, row in sleeve for n, dot in enumerate(row)})
    if wrist is None:
        return out
    out.update({(wrist[0] + x - left, wrist[1] + (top - y if up else y - top)): dot for (x, y), dot in hand.items()
                if dot not in WALL and dot not in ROBE and dot != 0x81})
    return out


def poses(figure: Dots, waist: int, at: Point, faces: Sequence[str]) -> List[Dots]:
    return [figure, risen(figure, waist), *(turned(figure, at, face) for face in faces)]


def announcer_poses(rows: Rows) -> List[Dots]:
    figure = man(rows)
    return [*poses(figure, WAIST, FACE_AT, FACES), armed(figure, LOWERED, (53, 32)), armed(figure, LIFTED, (53, 30)),
            armed(figure, HELD_OUT), armed(figure, RAISED, (54, 27), True)]


def behind(y: int) -> int:
    """What is seen behind them on row Y of the box's picture."""
    return BLACK if y <= DOORWAY else INSIDE


def announcer(picture: bytes) -> bytes:
    """The box's PICTURE with the frames of ROUND after its own."""
    from . import idle
    width, height, rows = art.decode_frame(picture, 0)[:3]
    if idle.frame_count(picture) != 1 or (width, height) != SIZE:
        raise ValueError("not the game's own box")
    figure, *moved = announcer_poses(rows)
    made = []
    for pose in moved:
        frame = [list(row) for row in rows]
        for x, y in figure:
            frame[y][x] = behind(y)
        for (x, y), dot in pose.items():
            frame[y][x] = dot
        made.append(frame)
    return idle.with_frames(picture, made)


def object_chunks(chunks: gff.Chunks) -> gff.Chunks:
    """The game's box with the Announcer moving in it ({} in a copy whose box is another)."""
    record, picture = chunks.get(("OJFF", OBJECT), b""), chunks.get(("BMP ", PICTURE), b"")
    if len(record) < 16 or struct.unpack_from("<HH", record, 12) != (PICTURE, 0):
        return {}
    try:
        moving = announcer(picture)
    except (ValueError, IndexError, struct.error):
        return {}
    return {("BMP ", PICTURE): moving, ("SCMD", SCRIPT): script(ROUND, FOOT),
            ("OJFF", OBJECT): record[:14] + struct.pack("<H", SCRIPT) + record[16:]}


def scripts(objects: gff.Chunks) -> Set[int]:
    """The numbers of their two scripts in OBJECTS (Papan's is given out with her picture's). A game saved while they were
    still has them at rest for good, till idle.Waker begins their round."""
    from . import islesart
    theirs = script(ROUND, FOOT), script(PAPAN_ROUND, islesart.BOX["papan-box"])
    return {n for (kind, n), data in objects.items() if kind == "SCMD" and data in theirs}


def papan(picture: bytes) -> bytes:
    """Papan's PICTURE with the frames of PAPAN_ROUND: her hands stay on the rim. What is behind her is drawn wherever she
    or the Announcer under her ever is (COVER), for he goes on moving there."""
    from .sprites import encode_frames
    _, _, rows = art.decode_frame(picture, 0)[:3]
    figure = {(x, y): dot for y, row in enumerate(rows) for x, dot in enumerate(row) if dot is not None and dot not in WALL}
    ground: Rows = [list(row) for row in rows]
    shown = poses(figure, PAPAN_WAIST, PAPAN_FACE_AT, PAPAN_FACES)
    for x, y in {*COVER, *(at for pose in shown for at in pose)}:
        if ground[y][x] is None or (x, y) in figure:
            ground[y][x] = behind(PAPAN_AT[1] + y)
    made = []
    for pose in shown:
        frame = [list(row) for row in ground]
        for (x, y), dot in pose.items():
            frame[y][x] = dot
        made.append(frame)
    return encode_frames(made)
