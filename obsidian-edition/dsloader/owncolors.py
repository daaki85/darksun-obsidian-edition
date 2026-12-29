"""Shattered Lands' own colors for the figures its art gives Wake of the Ravager, for Dark Sun Recompiled.

Wake of the Ravager has 256 colors for the whole screen, so the party's figures and the beasts of a druid are drawn there in the
nearest of its colors (ravdress.Colours). Recompiled can show more: FILE, beside the Loader's copies, says for each such frame
which of Shattered Lands' colors every dot had. The program knows a frame by the CRC-32 of its size and its numbers
(runtime/own_colors.c), so neither the game nor DOSBox sees any of this.

FILE: MAGIC, Shattered Lands' palette (256 times red, green, blue), Wake's colors no region changes and none that shimmers (256 times 1 or 0, red, green,
blue: by them the program follows a fade), then for each frame its CRC, its width and height, and a byte for each dot, Shattered
Lands' number or 0. A figure dressed anew while the game runs is added at the end; the program looks
again for one it doesn't find."""

import contextlib
import os
import struct
import zlib
from typing import Dict, List, Optional, Sequence, Tuple

from . import gff

FILE = "OWNCOLOR.DAT"
SCREENS = "OWNSCRN.DAT"  # (the same for the pictures of the windows, made with the copy of RESOURCE.GFF)
MAGIC = b"OWNCOL1\0"
HEAD = len(MAGIC) + 768 + 1024
MOST = 1 << 26  # (what the program reads)
Rows = Sequence[Sequence[Optional[int]]]


class Own(int):
    """A number of Wake's palette that stands for Shattered Lands' OWN. A shift by a plain number (shapeanim.WAKE's) keeps it."""
    own: int

    def __new__(cls, number: int, own: int):
        made = super().__new__(cls, number)
        made.own = own
        return made

    def __add__(self, by):
        return Own(int(self) + by, self.own)

    __radd__ = __add__

    def __sub__(self, by):
        return Own(int(self) - by, self.own)


_frames: Optional[Dict[bytes, bytes]] = None  # (each frame's head, with its dots' own colors; None: nobody keeps them)


@contextlib.contextmanager
def kept():
    """While the Loader's copy is made: the frames encoded in here are kept, for write."""
    global _frames
    before, _frames = _frames, {}
    try:
        yield
    finally:
        _frames = before


def _head(rows: Rows) -> Tuple[bytes, int]:
    width = max(map(len, rows), default=0)
    size = struct.pack("<HH", width, len(rows))
    numbers = b"".join(bytes(p or 0 for p in row).ljust(width, b"\0") for row in rows)
    return struct.pack("<I", zlib.crc32(size + numbers)) + size, width


def note(rows: Rows) -> None:
    """The frame ROWS kept, if any of its dots has a color of its own; and, for shines, if any shines."""
    from . import shines
    shines.note(rows)
    if _frames is None or not any(isinstance(p, Own) and p.own for row in rows for p in row):
        return
    head, width = _head(rows)
    _frames[head] = b"".join(bytes(p.own if isinstance(p, Own) else 0 for p in row).ljust(width, b"\0") for row in rows)


def restored(rows: Rows) -> List[List[Optional[int]]]:
    """ROWS as decoded from a picture, with the own colors note kept of it."""
    if not _frames:
        return [list(row) for row in rows]
    head, width = _head(rows)
    own = _frames.get(head)
    if own is None:
        return [list(row) for row in rows]
    return [[Own(p, own[y * width + x]) if p and own[y * width + x] else p for x, p in enumerate(row)]
            for y, row in enumerate(rows)]


def paired(picture: bytes, theirs: bytes) -> None:
    """The frames of PICTURE kept, each with the colors of the frame of the same shape in THEIRS, the picture drawn for
    Shattered Lands (which can have more frames)."""
    from . import art
    if _frames is None:
        return

    def frames(chunk):
        return (art.decode_frame(chunk, i)[2] for i in range(struct.unpack_from("<H", chunk, 4)[0]))

    def shape(rows):
        return tuple(tuple(map(bool, row)) for row in rows)
    from .ravshine import CYCLED
    drawn = {shape(rows): rows for rows in frames(theirs)}
    for rows in frames(picture):
        other = drawn.get(shape(rows))
        if other is not None:  # (a shimmering color goes on shimmering)
            note([[Own(p, own) if p and p not in CYCLED else p for p, own in zip(*both)] for both in zip(rows, other)])


def _start(palette, stable) -> bytes:
    from . import ravshine
    steady = {n: c for n, c in stable if n not in ravshine.CYCLED}
    return (MAGIC + b"".join(bytes(c) for c in palette)
            + b"".join(bytes((1, *steady[n])) if n in steady else bytes(4) for n in range(256)))


def write(folder: str, palette, stable, name: str = FILE) -> None:
    """NAME (FILE or SCREENS) written anew in FOLDER with the frames kept: PALETTE Shattered Lands' colors, STABLE Wake's (number, color)."""
    gff.write_atomic(os.path.join(folder, name),
                     _start(palette, stable) + b"".join(head + own for head, own in (_frames or {}).items()))


def there(folder: str, name: str = FILE) -> bool:
    """Whether FOLDER has a NAME (FILE or SCREENS) the program can read."""
    try:
        with open(os.path.join(folder, name), "rb") as f:
            return f.read(len(MAGIC)) == MAGIC and os.fstat(f.fileno()).st_size >= HEAD
    except OSError:
        return False


def _read(data: bytes) -> Tuple[Dict[bytes, bytes], int]:
    """The frames in DATA, a FILE's, and where the last whole one ends."""
    frames, at = {}, HEAD
    while at + 8 <= len(data):
        width, height = struct.unpack_from("<HH", data, at + 4)
        end = at + 8 + width * height
        if end > len(data):
            break
        frames[data[at:at + 8]] = data[at + 8:end]
        at = end
    return frames, at


class Added:
    """Adds the frames encoded from here on to FOLDER's FILE, while the game runs."""

    def __init__(self, folder: str):
        global _frames
        self.path = os.path.join(folder, FILE)
        self.size, self.count = -1, 0  # (FILE's bytes and the frames kept, when they last had the same)
        if _frames is None:
            _frames = {}

    def add(self) -> None:
        """Every frame kept that FILE hasn't, at its end, and FILE's kept too (for restored). The program looks for more a few
        times a second. Nothing without a FILE: the figures have Wake's colors then."""
        global _frames
        try:
            if self.count == len(_frames) and os.path.getsize(self.path) == self.size:
                return
            with open(self.path, "r+b") as f:
                data = f.read()
                if not data.startswith(MAGIC) or len(data) < HEAD:
                    return
                theirs, end = _read(data)
                more = b"".join(head + own for head, own in _frames.items() if head not in theirs)
                if end + len(more) <= MOST:
                    f.seek(end)
                    f.write(more)
                    f.truncate()
                    end += len(more)
            _frames = {**theirs, **_frames}
            self.size, self.count = end, len(_frames)
        except OSError:
            pass
