"""The pictures on the ground of the mod's 9th-level priest spells in Wake of the Ravager (ravpriest): Codex's drawings
(2026-12-28), in palette numbers that no region changes and the game doesn't cycle, for the Loader's copy of OBJEX.GFF.

Wake draws no picture over 37,600 bytes (playtest/idle's picturelimit.py). The game sets many copies of a lasting area's one object side by side over it, and one of an instant spell's in its middle
(the area entry's +3, DSCLOG2's WW_SETUP).

- **stars-rain**: Shooting Stars, an instant one: one wide picture (`rain`) made of many of the drawing, over the whole area.
  Meteor Swarm's object and script (the script turns its four frames), its picture changed.
- **storm-acid, -lightning, -hail, -wind**: Storm of Vengeance, eight frames of each stage in one picture (`storm`): four of
  rain alone, and four with the cloud over it. A copy a square, all with their clouds, hid everyone under them (seen in
  play): so DSCLOG2's WW_DRAW gives the cloud to the area's back rows alone, high over the heads, and picks the frame by the
  stage, the time and the copy's place.
- **barrier-rock, barrier-rise**: Mountainous Barrier, four still crags, then the frames in which it breaks out of the
  ground. WW_DRAW gives each copy of the wall a crag by its place, once it has risen.

GRAPHICS holds each as JSON: its frames, a frame its rows, a row two hexadecimal digits a pixel (0 clear)."""

import functools
import json
import os
import struct
import zipfile
from typing import Dict, List, Tuple

from . import gff, icons, whirlart

GRAPHICS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "priest-graphics.zip")
STARS, STORM, BARRIER = 8435, 8436, 8437  # (each its object's number and its picture's)
METEOR_SWARM, STINKING_CLOUD, WALL_OF_STONE = 8209, 8416, 8417
LIKE = {STARS: METEOR_SWARM, STORM: STINKING_CLOUD, BARRIER: WALL_OF_STONE}  # (whose object each is a copy of)
DRAWN: Dict[int, Tuple[str, ...]] = {STARS: ("stars-rain",), BARRIER: ("barrier-rock", "barrier-rise"),
                                     STORM: ("storm-acid", "storm-lightning", "storm-hail", "storm-wind")}
FRAMES = 4  # (of each drawing)
RAIN_ACROSS, RAIN_DOWN = 5, 4  # (the wide rain's drawings, each row moved half a step from the last)
RAIN_STEP = (36, 38)
RISING = 3  # (barrier-rise's frames used: its last is a crag as it stands)
CLOUD, WIND_CLOUD = 14, 15  # (a storm drawing's rows of cloud, the wind's a torn one more; its rain below)
RAIN_ROWS = 30
STORM_FOOT = CLOUD + 2 * RAIN_ROWS - 1  # (the ground's row under a cloud: two drawings of rain, over the tallest head)
BOLT_FRAME = 1  # (storm-lightning's with the bolt)
BOLT = (14, 40, 42)  # (its rows: from, to, and to the end of its splash)
BOLT_PIECES = 4  # (from the cloud to the ground well inside the area)
STORM_ROWS = CLOUD + BOLT_PIECES * (BOLT[1] - BOLT[0]) + BOLT[2] - BOLT[1]


@functools.lru_cache(maxsize=None)
def frames(name: str) -> Tuple[icons.Rows, ...]:
    """Drawing NAME's frames as rows of palette numbers (None clear)."""
    with zipfile.ZipFile(GRAPHICS) as z:
        drawn = json.loads(z.read(name + ".json"))["frames"]
    return tuple([[p or None for p in bytes.fromhex(row)] for row in rows] for rows in drawn)


def rain() -> List[icons.Rows]:
    """Shooting Stars' four frames: the drawing over its area of 11 squares each way, each copy at its own frame."""
    drawn = frames("stars-rain")
    high, wide = len(drawn[0]), len(drawn[0][0])
    across, down = RAIN_STEP
    made: List[icons.Rows] = []
    for turn in range(FRAMES):
        rows: icons.Rows = [[None] * (across * (RAIN_ACROSS - 1) + across // 2 + wide)
                            for _ in range(down * (RAIN_DOWN - 1) + high)]
        for copy in range(RAIN_ACROSS * RAIN_DOWN):
            row, column = divmod(copy, RAIN_ACROSS)
            left, top = column * across + row % 2 * across // 2, row * down
            _put(rows, drawn[(turn + column + 2 * row) % FRAMES], left, top)
        made.append(rows)
    return made


def _put(rows: icons.Rows, drawn: icons.Rows, left: int, top: int) -> None:
    for y, line in enumerate(drawn):
        for x, colour in enumerate(line):
            if colour is not None:
                rows[top + y][left + x] = colour


def storm(name: str) -> List[icons.Rows]:
    """Storm of Vengeance's eight frames of stage NAME, all of one size: four of its rain on a square, then four of the
    cloud high over the square, its rain below; the lightning's bolt falls from the cloud alone."""
    drawn = frames(name)
    lightning = name == "storm-lightning"
    cloud = WIND_CLOUD if name == "storm-wind" else CLOUD
    made: List[icons.Rows] = []
    for clouded in (False, True):
        for turn in range(FRAMES):
            rows: icons.Rows = [[None] * len(drawn[0][0]) for _ in range(STORM_ROWS)]
            rain_of = drawn[BOLT_FRAME + 1 if lightning and turn == BOLT_FRAME else turn][-RAIN_ROWS + 1:]
            for top in (STORM_FOOT - 2 * RAIN_ROWS + 2, STORM_FOOT - RAIN_ROWS + 2)[not clouded:]:
                _put(rows, rain_of, 0, top)
            if clouded:
                if lightning and turn == BOLT_FRAME:
                    first, last, end = BOLT
                    for piece in range(BOLT_PIECES):
                        _put(rows, drawn[turn][first:end if piece == BOLT_PIECES - 1 else last], 0,
                             CLOUD + piece * (last - first))
                _put(rows, drawn[turn][:cloud], 0, 0)
            made.append(rows)
    return made


def _pictures(number: int) -> List[icons.Rows]:
    if number == STARS:
        return rain()
    if number == STORM:
        return [frame for name in DRAWN[STORM] for frame in storm(name)]
    rock, rise = DRAWN[BARRIER]
    return [*frames(rock), *frames(rise)[:RISING]]


def chunks(objects: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """The three objects, their pictures and Shooting Stars' script, from the game's own OBJECTS."""
    out: Dict[Tuple[str, int], bytes] = {}
    for number, like in LIKE.items():
        pictures = _pictures(number)
        record = bytearray(objects["OJFF", like])
        script = struct.unpack_from("<H", record, icons.OJFF_ICON)[0]
        struct.pack_into("<H", record, icons.OJFF_ICON, number)
        # (the rain's and the storm's middle on the place aimed at, a crag's foot)
        foot = {STARS: len(pictures[0]) // 2 + 20, STORM: STORM_FOOT}.get(number, len(pictures[0]) - 1)
        struct.pack_into("<hh", record, whirlart.ANCHOR, len(pictures[0][0]) // 2, foot)
        out["OJFF", number] = bytes(record)
        out["BMP ", number] = whirlart.encode_frames(pictures)
        if number == STARS:
            out["SCMD", number] = objects["SCMD", script]
    return out
