"""The pictures on the ground of the mod's 9th-level priest spells in Wake of the Ravager (ravpriest): Codex's drawings
(2026-12-28), in palette numbers that no region changes and the game doesn't cycle, for the Loader's copy of OBJEX.GFF.

The game sets many copies of a lasting area's one object side by side over it, and one of an instant spell's in its middle
(the area entry's +3, DSCLOG2's WW_SETUP).

- **stars-rain**: Shooting Stars, an instant one: one wide picture (`rain`) made of many of the drawing, over the whole area.
  Meteor Swarm's object and script (the script turns its four frames), its picture changed.
- **storm-acid, -lightning, -hail, -wind**: Storm of Vengeance, four frames of each stage in one picture. DSCLOG2's WW_DRAW
  picks the frame, by the stage, the time and the copy's place.
- **barrier-rock**: Mountainous Barrier, four still crags. WW_DRAW gives each copy of the wall one by its place.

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
DRAWN: Dict[int, Tuple[str, ...]] = {STARS: ("stars-rain",), BARRIER: ("barrier-rock",),
                                     STORM: ("storm-acid", "storm-lightning", "storm-hail", "storm-wind")}
FRAMES = 4  # (of each drawing)
RAIN_ACROSS, RAIN_DOWN = 5, 4  # (the wide rain's drawings, each row moved half a step from the last)
RAIN_STEP = (36, 38)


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
            for y, line in enumerate(drawn[(turn + column + 2 * row) % FRAMES]):
                for x, colour in enumerate(line):
                    if colour is not None:
                        rows[top + y][left + x] = colour
        made.append(rows)
    return made


def chunks(objects: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """The three objects, their pictures and Shooting Stars' script, from the game's own OBJECTS."""
    out: Dict[Tuple[str, int], bytes] = {}
    for number, like in LIKE.items():
        pictures = rain() if number == STARS else [frame for name in DRAWN[number] for frame in frames(name)]
        record = bytearray(objects["OJFF", like])
        script = struct.unpack_from("<H", record, icons.OJFF_ICON)[0]
        struct.pack_into("<H", record, icons.OJFF_ICON, number)
        foot = len(pictures[0]) // 2 + 20 if number == STARS else len(pictures[0]) - 1  # (the rain's middle on the place aimed at)
        struct.pack_into("<hh", record, whirlart.ANCHOR, len(pictures[0][0]) // 2, foot)
        out["OJFF", number] = bytes(record)
        out["BMP ", number] = whirlart.encode_frames(pictures)
        if number == STARS:
            out["SCMD", number] = objects["SCMD", script]
    return out
