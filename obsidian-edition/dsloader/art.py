"""The game's own portraits and font, read from the installed game at run time.

Nothing of the game's is copied into the Loader: the pictures come from
the player's own install (GOG release), and when it can't be found the window
simply does without them.

  * Portraits: GPLDATA.GFF, PORT chunks (the number the dialogue window shows,
    1 to 120; and Kalzith's, which the Loader makes from one of them), in the
    colours of GPLDATA's first palette (PAL 1: 256 VGA colours, 6 bits a channel).
  * Font: RESOURCE.GFF, FONT 100: the game's 9-pixel font with a shadow.
  * Figures: RESOURCE.GFF, BMP 20000-20013: the full-length figure the
    character creation screen shows for each race and sex (male then female
    for human, dwarf, elf, half-elf, half-giant and halfling; then mul and
    thri-kreen, one each), dressed for a character's classes with the mod's
    own pictures (inventoryart's layers), as the inventory shows it.

Picture chunks ("BMP" in the game's terms): u32 size, u16 frame count, u32
offset of each frame. A frame is u16 width, u16 height, then rows until a
0xFF: u8 y, then the row's spans: u8 x, u8 flags (0x80: the row's last
span), u8 pixel count, u8 byte count, then that many bytes of runs: a byte c,
then (c >> 1) + 1 pixels, as that many literal bytes (c even) or one byte
repeated (c odd). Pixels outside the spans are clear.

Font chunk: u16 character count, u8 height, 6 bytes, a 256-byte character
map, then a u16 offset per character; at each offset u8 width, u8 (0), then
height rows of width bytes: 0 is clear, 254 the letter and 20 its shadow.
"""

import os
import struct
import zipfile
from typing import Dict, List, Optional, Tuple

from .gff import GffError, read_gff
from .files import find_file, opened, without

Pixels = List[List[Optional[Tuple[int, int, int]]]]  # rows of RGB, None where clear

FONT_ID = 100
FONT_INK, FONT_SHADOW = 254, 20
PORTRAIT_PALETTE = 1
FIGURE_FIRST = 20000
FIGURE_RACES_WITH_SEXES = 6  # human to halfling have a figure for each sex


def figure_id(race: int, sex: int) -> Optional[int]:
    """The creation screen's figure for a race (1 human ... 8 thri-kreen) and sex (1 male, 2 female)."""
    if 1 <= race <= FIGURE_RACES_WITH_SEXES:
        return FIGURE_FIRST + (race - 1) * 2 + (1 if sex == 2 else 0)
    if race in (7, 8):
        return FIGURE_FIRST + 2 * FIGURE_RACES_WITH_SEXES + (race - 7)
    return None


PIXELS_MOST = 1 << 20  # (the games' largest picture is a screen, 320x200; a made-up size asked for gigabytes)


def checked_size(width: int, height: int) -> Tuple[int, int]:
    """A picture's size as its chunk gives it; ValueError for one no picture of the games has."""
    if width * height > PIXELS_MOST:
        raise ValueError(f"no picture is {width}x{height}")
    return width, height


def decode_frame(chunk: bytes, index: int = 0) -> Tuple[int, int, List[List[Optional[int]]]]:
    """(width, height, rows of palette indexes or None) for one frame of a picture chunk."""
    count, = struct.unpack_from("<H", chunk, 4)
    if not 0 <= index < count:
        raise ValueError(f"no frame {index}")
    offset, = struct.unpack_from("<I", chunk, 6 + 4 * index)
    width, height = checked_size(*struct.unpack_from("<HH", chunk, offset))
    rows: List[List[Optional[int]]] = [[None] * width for _ in range(height)]
    pos = offset + 4
    if chunk[pos:pos + len(PLANAR)] == PLANAR:  # (Wake of the Ravager's labels: planar_frame)
        planes, = struct.unpack_from("<H", chunk, pos + len(PLANAR))
        pos += len(PLANAR) + 2
        size = (width * height + 7) // 8
        for _ in range(planes):
            colour, bits = chunk[pos], chunk[pos + 1:pos + 1 + size]
            pos += 1 + size
            for i in range(width * height):
                if bits[i >> 3] >> (7 - (i & 7)) & 1:
                    rows[i // width][i % width] = colour
        return width, height, rows
    while pos < len(chunk) and chunk[pos] != 0xFF:
        y = chunk[pos]
        pos += 1
        while True:
            x, flags, _, length = struct.unpack_from("<BBBB", chunk, pos)
            x |= (flags & 1) << 8  # (a run past column 255, in a full-screen picture)
            pos += 4
            x |= (flags & 1) << 8  # (a run right of x 255)
            end, row = pos + length, []
            while pos < end:
                c = chunk[pos]
                n = (c >> 1) + 1
                if c & 1:
                    row += [chunk[pos + 1]] * n
                    pos += 2
                else:
                    row += chunk[pos + 1:pos + 1 + n]
                    pos += 1 + n
            if y < height and x < width:
                row = row[:width - x]
                rows[y][x:x + len(row)] = row
            if flags & 0x80:
                break
    return width, height, rows


# Wake of the Ravager's labels are planar: after the width and height, FFh "PLAN", a word the planes, and
# each plane its colour and its bits (MSB first, the rows run on with no padding, the last byte filled out)
PLANAR = b"\xffPLAN"


def planar_frame(rows: List[List[Optional[int]]]) -> bytes:
    """One frame in the planar form (decode_frame reads it): a plane for each colour in ROWS."""
    height, width = len(rows), len(rows[0]) if rows else 0
    colours = sorted({p for r in rows for p in r if p is not None})
    out = bytearray(struct.pack("<HH", width, height) + PLANAR + struct.pack("<H", len(colours)))
    for colour in colours:
        bits = bytearray((width * height + 7) // 8)
        for i in range(width * height):
            if rows[i // width][i % width] == colour:
                bits[i >> 3] |= 0x80 >> (i & 7)
        out += bytes((colour,)) + bits
    return bytes(out)


def planar_frames(frames: List[List[List[Optional[int]]]]) -> bytes:
    """A picture chunk of FRAMES in the planar form, laid out as the sequel's own (its length, the count,
    each frame's offset, then the frames)."""
    data = [planar_frame(f) for f in frames]
    at = 6 + 4 * len(data)
    head = bytearray(struct.pack("<IH", 0, len(data)))
    for d in data:
        head += struct.pack("<I", at)
        at += len(d)
    out = head + b"".join(data)
    struct.pack_into("<I", out, 0, len(out))
    return bytes(out)



# Wake of the Ravager's own pictures (its psionicists' window's marble, its icons) are mostly in the PLNR form
# (wotrart.decode_plnr reads it): after the width and height, FFh "PLNR", a byte BITS, a colour map of 2**BITS
# palette numbers, then codes of BITS bits, the highest first; code 0 an escape: 0 then 0 a pixel of the map's
# colour 0, 0 then k the last code k + 2 more times. Smaller than the planar form where runs are long.
PLNR = b"\xffPLNR"


def plnr_frame(rows: List[List[Optional[int]]]) -> bytes:
    """One frame in the PLNR form (wotrart.decode_plnr reads it; None a pixel of colour 0)."""
    from . import owncolors
    owncolors.note(rows)
    height, width = len(rows), len(rows[0]) if rows else 0
    colours = [0] + sorted({p for r in rows for p in r if p})
    bits = max(1, (len(colours) - 1).bit_length())
    where = {c: i for i, c in enumerate(colours)}
    pixels = [where[p or 0] for r in rows for p in r]
    codes: List[int] = []
    most = (1 << bits) - 1 + 2  # (a run's repeats in one escape: k up to the largest code)
    i = 0
    while i < len(pixels):
        code = pixels[i]
        if code == 0:
            codes += [0, 0]
            i += 1
        else:
            codes.append(code)
            i += 1
        run = 0
        while i + run < len(pixels) and pixels[i + run] == code and run < most:
            run += 1
        if run >= 3:
            codes += [0, run - 2]
            i += run
    data = bytearray((len(codes) * bits + 7) // 8)
    for n, v in enumerate(codes):
        for b in range(bits):
            if v >> (bits - 1 - b) & 1:
                k = n * bits + b
                data[k >> 3] |= 0x80 >> (k & 7)
    palette = colours + [0] * ((1 << bits) - len(colours))
    return struct.pack("<HH", width, height) + PLNR + bytes((bits,)) + bytes(palette) + bytes(data)


def plnr_frames(frames: List[List[List[Optional[int]]]]) -> bytes:
    """A picture chunk of FRAMES in the PLNR form, laid out as planar_frames'."""
    data = [plnr_frame(f) for f in frames]
    at = 6 + 4 * len(data)
    head = bytearray(struct.pack("<IH", 0, len(data)))
    for d in data:
        head += struct.pack("<I", at)
        at += len(d)
    out = head + b"".join(data)
    struct.pack_into("<I", out, 0, len(out))
    return bytes(out)

# Wake of the Ravager's carved buttons (SAVE 18108, LOAD 18102, DROP 18106, EXIT 18109, DELETE 18110) have
# the same FFh "PLAN" mark in a packed form: a byte BITS, a palette of 2**BITS colours, then each pixel's index
# into it, BITS a pixel (MSB first, the rows run on unpadded); colour 0 is clear. A one-colour planar_frame
# reads the same either way (bits 1, the palette 0 and its colour).
def decode_packed(chunk: bytes, index: int = 0) -> Tuple[int, int, List[List[Optional[int]]]]:
    """(width, height, rows) for one frame of a picture chunk in the packed form (ValueError if not)."""
    count, = struct.unpack_from("<H", chunk, 4)
    if not 0 <= index < count:
        raise ValueError(f"no frame {index}")
    offset, = struct.unpack_from("<I", chunk, 6 + 4 * index)
    width, height = struct.unpack_from("<HH", chunk, offset)
    pos = offset + 4
    if chunk[pos:pos + len(PLANAR)] != PLANAR:
        raise ValueError("not the packed form")
    bits = chunk[pos + len(PLANAR)]
    if bits == 0:
        return width, height, [[None] * width for _ in range(height)]
    pos += len(PLANAR) + 1
    palette = chunk[pos:pos + (1 << bits)]
    pos += 1 << bits
    rows: List[List[Optional[int]]] = []
    for y in range(height):
        row: List[Optional[int]] = []
        for x in range(width):
            i, v = (y * width + x) * bits, 0
            for b in range(bits):
                v = v << 1 | chunk[pos + ((i + b) >> 3)] >> (7 - ((i + b) & 7)) & 1
            row.append(palette[v] or None)
        rows.append(row)
    return width, height, rows


def packed_frame(rows: List[List[Optional[int]]]) -> bytes:
    """One frame in the packed form (decode_packed reads it): the fewest bits for its colours and clear."""
    from . import owncolors
    owncolors.note(rows)
    height, width = len(rows), len(rows[0]) if rows else 0
    colours = [0] + sorted({p for r in rows for p in r if p})
    bits = max(1, (len(colours) - 1).bit_length())
    palette = colours + [0] * ((1 << bits) - len(colours))
    where = {c: i for i, c in enumerate(colours)}
    data = bytearray((width * height * bits + 7) // 8)
    for n, p in enumerate(p for r in rows for p in r):
        v = where[p or 0]
        for b in range(bits):
            if v >> (bits - 1 - b) & 1:
                i = n * bits + b
                data[i >> 3] |= 0x80 >> (i & 7)
    return struct.pack("<HH", width, height) + PLANAR + bytes((bits,)) + bytes(palette) + bytes(data)


def packed_frames(frames: List[List[List[Optional[int]]]]) -> bytes:
    """A picture chunk of FRAMES in the packed form, laid out as planar_frames'."""
    data = [packed_frame(f) for f in frames]
    at = 6 + 4 * len(data)
    head = bytearray(struct.pack("<IH", 0, len(data)))
    for d in data:
        head += struct.pack("<I", at)
        at += len(d)
    out = head + b"".join(data)
    struct.pack_into("<I", out, 0, len(out))
    return bytes(out)


def palette_colours(chunk: bytes) -> List[Tuple[int, int, int]]:
    """A VGA palette chunk (6 bits a channel) as 256 RGB colours."""
    scale = lambda v: (v & 0x3F) * 255 // 63
    return [(scale(chunk[i]), scale(chunk[i + 1]), scale(chunk[i + 2])) for i in range(0, 768, 3)]


class Font:
    """The game's bitmap font."""

    def __init__(self, chunk: bytes):
        self.chunk = chunk
        self.height = chunk[2]
        self.offsets = struct.unpack_from("<256H", chunk, 0x108)

    def whole(self) -> bool:
        """Every glyph's width and pixels inside the chunk (the game's own font: all 256 are): a font damaged
        there is no font to draw with (GameArt: as one missing, Codex's #937)."""
        size = len(self.chunk)
        return all(offset < size and offset + 2 + self.chunk[offset] * self.height <= size
                   for offset in self.offsets)

    def glyph(self, ch: str) -> Tuple[int, bytes]:
        code = ord(ch) if ord(ch) < 256 else ord("?")
        offset = self.offsets[code]
        width = self.chunk[offset]
        return width, self.chunk[offset + 2:offset + 2 + width * self.height]

    def render(self, text: str, ink: Tuple[int, int, int], shadow: Tuple[int, int, int]) -> Pixels:
        """`text` in the game's font (one line), clear where nothing is drawn."""
        rows: Pixels = [[] for _ in range(self.height)]
        colours = {FONT_INK: ink, FONT_SHADOW: shadow}
        for ch in text:
            width, data = self.glyph(ch)
            for y in range(self.height):
                rows[y] += [colours.get(b) for b in data[y * width:(y + 1) * width]]
        return rows


_ART: Dict[str, "GameArt"] = {}  # (GameArt.of's: each install's, once)


class GameArt:
    """Portraits and the font from a Shattered Lands install (each piece is None if missing)."""

    def __init__(self, game_dir: Optional[str]):
        self.portraits: Dict[int, bytes] = {}
        self.figures: Dict[int, bytes] = {}
        self.colours: Optional[List[Tuple[int, int, int]]] = None
        self.font: Optional[Font] = None
        self._cache: Dict[Tuple[str, object], Optional[Pixels]] = {}
        if not game_dir:
            return
        for name, load in (("GPLDATA.GFF", self._load_gpl), ("RESOURCE.GFF", self._load_resource)):
            path = find_file(game_dir, name)
            if not path:
                continue
            try:
                with opened(path) as f:
                    load(read_gff(f.read()))
            except (OSError, GffError, struct.error, IndexError) as e:
                without(e)  # an odd install: do without

    @classmethod
    def of(cls, game_dir: Optional[str]) -> "GameArt":
        """The art of GAME_DIR, read once a run (the window, the combat log panel's font and the
        floating names' each asked for it; the files are the game's, never changed)."""
        key = os.path.abspath(game_dir) if game_dir else ""
        if key not in _ART:
            _ART[key] = cls(game_dir)
        return _ART[key]

    def _load_gpl(self, chunks) -> None:
        self.portraits = {cid: data for (kind, cid), data in chunks.items() if kind == "PORT"}
        from . import kalzith  # the Loader's own: Kalzith's face, made from one of the game's
        face = kalzith.portrait_chunk(chunks)
        if face:
            self.portraits.setdefault(kalzith.PORTRAIT, face)
        from . import celgor  # (and Celgor's)
        self.portraits.setdefault(celgor.FACE, celgor.face_chunk())
        from . import isles  # (and those of the people on our own maps)
        for name in isles.FACES:
            self.portraits.setdefault(isles.face_number(name), isles.chunk(f"sl/{name}/talk.chunk", False))
        palette = chunks.get(("PAL ", PORTRAIT_PALETTE))
        if palette and len(palette) >= 768:
            self.colours = palette_colours(palette)

    def _load_resource(self, chunks) -> None:
        chunk = chunks.get(("FONT", FONT_ID))
        if chunk and len(chunk) > 0x308:
            font = Font(chunk)
            self.font = font if font.whole() else None  # (a damaged one: the Loader's own letters instead)
        for n in range(FIGURE_FIRST, FIGURE_FIRST + 2 * FIGURE_RACES_WITH_SEXES + 2):
            if ("BMP ", n) in chunks:
                self.figures[n] = chunks[("BMP ", n)]

    def _picture(self, kind: str, number: int, chunks: Dict[int, bytes]) -> Optional[Pixels]:
        key = (kind, number)
        if key not in self._cache:
            pixels = None
            if number in chunks and self.colours:
                try:
                    _, _, rows = decode_frame(chunks[number])
                    pixels = [[None if i is None else self.colours[i] for i in row] for row in rows]
                except (ValueError, struct.error, IndexError):
                    pixels = None
            self._cache[key] = pixels
        return self._cache[key]

    def portrait(self, number: int) -> Optional[Pixels]:
        """Portrait `number` (as the dialogue window names it) in RGB, or None."""
        return self._picture("portrait", number, self.portraits)

    def figure(self, race: int, sex: int, classes: Tuple[int, ...] = ()) -> Optional[Pixels]:
        """The full-length figure for a race and sex, or None: dressed for CLASSES (class groups 1-8, a
        human's active class alone: inventoryart.sheet_classes) as the mod's inventory and creation screen
        show it in both games, else the game's own creation-screen figure."""
        number = figure_id(race, sex)
        if number is None:
            return None
        if number in self.figures and self.colours:
            key = ("dressed", (number, tuple(classes)))
            if key not in self._cache:
                from . import inventoryart  # (the mod's own pictures, layered over the game's figure)
                try:
                    rows = inventoryart.figure_rows(self.figures[number], number - FIGURE_FIRST, tuple(classes))
                except (OSError, ValueError, struct.error, IndexError, zipfile.BadZipFile) as e:
                    without(e)
                    rows = None  # (a garments archive damaged or empty, too: the game's own figure)
                self._cache[key] = None if rows is None else [
                    [None if i is None else self.colours[i] for i in row] for row in rows]
            if self._cache[key]:
                return self._cache[key]
        return self._picture("figure", number, self.figures)


SEQUEL_PORTRAIT_PALETTE = ("PAL ", 1000)  # (Wake of the Ravager's portraits' colours, in its RESOURCE.GFF: ravportraits.PALETTE)
_SEQUEL: Dict[str, Tuple[Dict[int, bytes], Optional[List[Tuple[int, int, int]]], Dict[int, Optional[Pixels]]]] = {}


def sequel_portrait(resources: Optional[str], number: int) -> Optional[Pixels]:
    """Wake of the Ravager's portrait NUMBER (the game's own, without speakers.RAV_PORTRAITS) in RGB, framed as the
    sequel's talk window shows it, from the install whose RESOURCE.GFF is RESOURCES (wotrart.find_resources): its
    GPLDATA.GFF's PORT pictures (PLNR, 72 by 72) in its RESOURCE.GFF's palette. None without them. Read once a run."""
    if not resources:
        return None
    key = os.path.abspath(resources)
    if key not in _SEQUEL:
        faces: Dict[int, bytes] = {}
        colours = None
        try:
            with opened(resources) as f:
                palette = read_gff(f.read()).get(SEQUEL_PORTRAIT_PALETTE)
            colours = palette_colours(palette) if palette and len(palette) >= 768 else None
            scripts = find_file(os.path.dirname(resources), "GPLDATA.GFF")
            if scripts:
                with opened(scripts) as f:
                    faces = {cid: data for (kind, cid), data in read_gff(f.read()).items() if kind == "PORT"}
        except (OSError, GffError, struct.error, IndexError) as e:
            without(e)  # an odd install: do without
        _SEQUEL[key] = (faces, colours, {})
    faces, colours, made = _SEQUEL[key]
    if number not in made:
        pixels = None
        if number in faces and colours:
            from . import wotrart
            try:
                pixels = [[colours[i] for i in row] for row in wotrart.decode_plnr(faces[number])]
            except (ValueError, struct.error, IndexError):
                pixels = None
        made[number] = pixels
    return made[number]


def photo(master, pixels: Pixels, zoom: int = 1, background: Optional[str] = None):
    """A tk.PhotoImage of `pixels`, `zoom` times its size (whole pixels, so it stays sharp).
    Clear pixels stay transparent, or take `background`."""
    import tkinter as tk
    height = len(pixels)
    width = max((len(r) for r in pixels), default=0)
    image = tk.PhotoImage(master=master, width=max(width, 1), height=max(height, 1))
    rows = []
    for row in pixels:
        cells = [background if c is None else "#%02x%02x%02x" % c for c in row] + [background] * (width - len(row))
        rows.append(cells)
    if background is not None or all(c is not None for row in pixels for c in row):
        image.put(" ".join("{" + " ".join(r) + "}" for r in rows))
    else:
        for y, row in enumerate(rows):  # leave the clear pixels transparent
            x = 0
            while x < width:
                if row[x] is None:
                    x += 1
                    continue
                start = x
                while x < width and row[x] is not None:
                    x += 1
                image.put("{" + " ".join(row[start:x]) + "}", to=(start, y))
    if zoom > 1:
        image = image.zoom(zoom, zoom)
    return image
