"""The Dragon of Dark Sun Online: Crimson Sands (SSI, 1996), for maps made in the area editor.

Nothing of that game is here. Its picture is read from the player's own copy each time a map with the Dragon is made,
and somebody without one sees the mod's braxat in its place (STAND_IN), with the same name and numbers.

The game drew the same Dragon twice. Version 1.0 has all 24 frames in one bank: three that stand, nine that strike and twelve that
walk. The last version has the walk after the standing ones, the blows in a bank of their own as Wake of the Ravager has
them, and the front and back drawn again a quarter taller, as tall as the side. An older copy's front and back
are stretched to the same size (SIZES), so both versions give one figure.

Neither has the picture of a creature that is hit, nor of one that has fallen: `hurt` and `fallen` make both from the side.
"""
import os
import struct
from functools import lru_cache
from typing import Iterator, List, Optional, Tuple

from . import art, gff
from .files import find_file, opened

SETTING = "crimson_dir"  # (the Loader's settings: the folder the player chose)
TITLE = "Dark Sun Online: Crimson Sands"
OBJECTS = "OBJEX.GFF"
DRAGON = 4856
STAND_IN = "braxat"
NAMED = ("crimson", "dark sun online", "darksun online")  # (how a folder beside one of the games may be called)
# Each frame's size in the last version, and its foot point in it: three standing, the walks and the blows, four and three
# to a facing (south, north, east).
SIZES = ((39, 61), (39, 62), (48, 61),
         (31, 61), (34, 61), (29, 61), (33, 61), (37, 62), (36, 62), (37, 62), (37, 62), (46, 63), (49, 60), (45, 63), (50, 62),
         (35, 61), (33, 61), (36, 61), (40, 62), (37, 62), (35, 62), (50, 59), (54, 63), (48, 59))
FEET = ((19, 58), (18, 51), (23, 58),
        (13, 58), (15, 58), (14, 58), (16, 58), (18, 51), (16, 51), (17, 51), (18, 51), (23, 60), (23, 57), (23, 60), (23, 59),
        (16, 58), (16, 58), (17, 58), (18, 51), (17, 51), (17, 51), (23, 56), (23, 60), (23, 56))
BASE, FRAMES = 15, 24  # (frames in the last version's first bank, and in all)
STRIDE, OPEN = 13, 23  # (the side view with its legs together, and with its mouth open)
# Its colours in numbers that are the same on every map. Wake of the Ravager has all but the two purples; Shattered Lands has no
# olive, so the skin is its plain greens there, light to dark.
WAKE = {166: 151, 175: 151}
SHATTERED_LANDS = {112: 43, 113: 55, 114: 250, 115: 189, 116: 188, 117: 188, 118: 208, 143: 53, 166: 174, 175: 17,
                   186: 222, 187: 222, 188: 202, 189: 202, 228: 212, 229: 207, 230: 207, 231: 208, 232: 217, 233: 31,
                   234: 28, 235: 26, 236: 23, 237: 20, 238: 17, 239: 254, 250: 210, 251: 209, 254: 254}
Rows = List[List[Optional[int]]]


def _places(folder: str) -> Iterator[str]:
    """FOLDER, and those in it: a zip's files are often a folder further down."""
    yield folder
    try:
        inner = sorted(os.listdir(folder))
    except OSError:
        return
    yield from filter(os.path.isdir, (os.path.join(folder, name) for name in inner))


def objects_in(folder: str) -> Optional[str]:
    """The file with the Dragon in FOLDER, or in a folder inside it; None without one."""
    for place in _places(folder):
        path = find_file(place, OBJECTS)
        if path and _frames(path):
            return path
    return None


def find() -> Optional[str]:
    """The player's file with the Dragon: in the folder chosen in the area editor, else in one beside either game's that is
    named for Crimson Sands."""
    from . import launch, wotrart
    settings = launch.load_settings()
    chosen = settings.get(SETTING)
    path = objects_in(chosen) if isinstance(chosen, str) and chosen else None
    if path:
        return path
    for game in filter(None, (settings.get("game_dir"), settings.get(wotrart.SETTING))):
        for folder in wotrart.folders_beside(game):
            if any(name in os.path.basename(folder).lower() for name in NAMED):
                path = objects_in(folder)
                if path:
                    return path
    return None


def _frames(path: str) -> Optional[Tuple[Rows, ...]]:
    """The 24 drawings in PATH, in the order of SIZES; None where they aren't the Dragon's."""
    try:
        stat = os.stat(path)
        return _read(path, stat.st_size, stat.st_mtime_ns)
    except (OSError, gff.GffError, ValueError, struct.error, IndexError):
        return None


@lru_cache(maxsize=8)
def _read(path: str, size: int, mtime: int) -> Optional[Tuple[Rows, ...]]:
    with opened(path) as f:
        chunks = gff.read_gff(f.read())
    banks = [_decoded(chunks[kind, DRAGON]) for kind in ("BMP ", "CBMP") if (kind, DRAGON) in chunks]
    if [len(bank) for bank in banks] == [FRAMES]:  # (version 1.0: the blows before the walk)
        first, = banks
        frames = first[:3] + first[12:] + first[3:12]
    elif [len(bank) for bank in banks] == [BASE, FRAMES - BASE]:
        frames = banks[0] + banks[1]
    else:
        return None
    # (another picture may have the number, as in Wake of the Ravager's own file: the side views are the same in both versions)
    if any((len(rows[0]), len(rows)) != SIZES[i] for i, rows in enumerate(frames) if i in (2, *range(11, 15), *range(21, 24))):
        return None
    return tuple(stretched(rows, *SIZES[i]) for i, rows in enumerate(frames))


def _decoded(chunk: bytes) -> List[Rows]:
    count, = struct.unpack_from("<H", chunk, 4)
    return [art.decode_frame(chunk, i)[2] for i in range(count)]


def stretched(rows: Rows, width: int, height: int) -> Rows:
    """ROWS in WIDTH by HEIGHT, each dot the one of theirs that its middle falls in."""
    w, h = len(rows[0]), len(rows)
    return [[rows[(2*y + 1)*h // (2*height)][(2*x + 1)*w // (2*width)] for x in range(width)] for y in range(height)]


def hurt(rows: Rows) -> Rows:
    """The side view thrown back: each row further back the higher it is, the feet where they were."""
    height, lean = len(rows), 8
    shift = [lean * (height - 1 - y)**2 // (height - 1)**2 for y in range(height)]
    return [[None] * (lean - by) + list(row) + [None] * by for by, row in zip(shift, rows)]


def fallen(rows: Rows) -> Rows:
    """The side view lying on its side: turned a quarter, its back away from us, and a third flatter, as the games look
    down on the ground."""
    turned = [[rows[y][x] for y in reversed(range(len(rows)))] for x in range(len(rows[0]))]
    return stretched(turned, len(turned[0]), len(turned) * 2 // 3)


def points():
    """{bank: each frame's foot point}, as isles.bank."""
    lean = len(hurt([[None]] * SIZES[OPEN][1])[0]) - 1
    flat = fallen([[None] * SIZES[STRIDE][0]] * SIZES[STRIDE][1])
    x, y = FEET[OPEN]
    return {"base": list(FEET[:BASE]),
            "combat": [*FEET[BASE:], (x + lean, y), (len(flat[0]) // 2, len(flat) * 3 // 4)]}


def picture(part: str, rav: bool) -> bytes:
    """The bank PART ("base" or "combat") in a game's colours, as isles.picture."""
    from .sprites import encode_frames
    path = find()
    frames = path and _frames(path)
    if not frames:
        raise ValueError(f"The Dragon's picture needs {TITLE}")
    frames = frames[:BASE] if part == "base" else (*frames[BASE:], hurt(frames[OPEN]), fallen(frames[STRIDE]))
    colours = WAKE if rav else SHATTERED_LANDS
    return encode_frames([[[p if p is None else colours.get(p, p) for p in row] for row in rows] for rows in frames])


def stamp():
    """What the start's copies are kept by (prepcache): the file read, if any."""
    from . import prepcache
    return prepcache.file_stamp(find())
