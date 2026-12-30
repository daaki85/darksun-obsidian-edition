"""Some pictures of the windows painted in more colors than a palette holds, for Dark Sun Recompiled's wide view.

ARCHIVE has an entry for each painted picture, a talk face or an inventory painting: no picture, only how far each dot's color goes
from the one the player's own game draws there. write adds that to the player's pictures at each start and puts the outcome in FILE
(SEQUEL for Wake of the Ravager), beside the Loader's copies. The program knows a frame by the CRC-32 of its size and its numbers
(runtime/paints.c), so the games and DOSBox go on drawing the numbers they always did.

FILE: MAGIC, then for each frame its CRC, its width and height, and red, green and blue for each dot (all 0: the dot stays as it is).

    python -m dsloader.paints import GAME_DIR FOLDER

makes ARCHIVE from FOLDER's PNGs, each NAMED as in PICTURES and cut to its figure, with GAME_DIR Shattered Lands' own files."""

import os
import struct
import sys
import zlib
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo

from . import art, files, gff, inventoryart, owncolors

FILE, SEQUEL = "PAINTS.DAT", "PAINTS2.DAT"
MAGIC = b"PAINTS1\0"
ARCHIVE = Path(__file__).with_name("paints.zip")
# Each picture's name in ARCHIVE, by the PNG it was painted in: a face's number in GPLDATA.GFF's PORT, or a figure
# (inventoryart.FIGURES) and its classes
PICTURES = {
    "face-old-man-in-turban": ("face", 25, ()), "face-green-reptile": ("face", 29, ()),
    "face-red-haired-woman": ("face", 57, ()), "face-skull": ("face", 73, ()),
    "inventory-cleric": ("inventory", 0, (1,)), "inventory-druid": ("inventory", 0, (2,)),
    "inventory-fighter": ("inventory", 0, (3,)), "inventory-preserver": ("inventory", 0, (5,)),
    # (the stock thri-kreen sits otherwise, with straps: this is the one the mod shows)
    "inventory-thri-kreen-mod": ("inventory", inventoryart.KREEN, inventoryart.THRI_KREEN[0]),
}
Rows = List[List[Optional[int]]]
RGB = Tuple[int, int, int]


def _entry(kind: str, number: int, classes) -> str:
    return "/".join((kind, str(number), *("-".join(map(str, classes)),) * bool(classes)))


def _read(folder: str, name: str) -> gff.Chunks:
    with files.opened(files.find_file(folder, name)) as f:
        return gff.read_gff(f.read())


class Home:
    """Shattered Lands' own pictures, from its files in GAME_DIR, and its palette."""

    def __init__(self, game_dir: str):
        self.scripts, self.resources = _read(game_dir, "GPLDATA.GFF"), _read(game_dir, "RESOURCE.GFF")
        self.palette = art.palette_colours(self.scripts["PAL ", art.PORTRAIT_PALETTE])

    def rows(self, kind: str, number: int, classes) -> Optional[Rows]:
        if kind == "face":
            return art.decode_frame(self.scripts["PORT", number])[2]
        return inventoryart.figure_rows(self.resources["BMP ", art.FIGURE_FIRST + number], number, classes)


def _head(rows: Rows) -> bytes:
    return owncolors._head(rows)[0]


def painted(home: Home) -> Iterator[Tuple[Tuple[str, int, tuple], Rows, bytes]]:
    """Each picture of ARCHIVE that HOME's files have as it was when painted: which, its rows, and its dots' new colors."""
    with ZipFile(ARCHIVE) as archive:
        there = set(archive.namelist())
        for which in PICTURES.values():
            if _entry(*which) not in there:
                continue
            data = archive.read(_entry(*which))
            try:
                rows = home.rows(*which)
            except (KeyError, IndexError, ValueError, struct.error):
                continue  # (a game's file without it)
            if rows is None or data[:8] != _head(rows):
                continue  # (another picture there now: it keeps its own colors)
            flat = [p for row in rows for p in row]
            colors = bytearray(3 * len(flat))
            for i, p in enumerate(flat):
                if p:
                    new = [(c + d) & 255 for c, d in zip(home.palette[p], data[8 + 3 * i:11 + 3 * i])]
                    colors[3 * i:3 * i + 3] = bytes(new) if any(new) or not any(home.palette[p]) else b"\1\1\1"
            yield which, rows, bytes(colors)


def _sequels(resources: gff.Chunks, which, rows: Rows) -> Optional[Rows]:
    """The picture as Wake of the Ravager's copy RESOURCES has it, if each of its dots is one of ROWS'."""
    kind, number, classes = which
    chunk = resources.get(("BMP ", inventoryart.picture_id(number, classes))) if kind == "inventory" else None
    if not chunk:
        return None  # (the sequel has none of the first game's faces)
    theirs = art.decode_frame(chunk)[2]
    return theirs if [[bool(p) for p in row] for row in theirs] == [[bool(p) for p in row] for row in rows] else None


def write(folder: str, home_dir: Optional[str], copy: Optional[str] = None) -> int:
    """FILE written in FOLDER from Shattered Lands' files in HOME_DIR, or SEQUEL for the pictures of COPY, Wake of the Ravager's
    RESOURCE.GFF with the mod's: how many frames. Without what it needs the file is taken away, and the pictures look as they did."""
    path = os.path.join(folder, SEQUEL if copy else FILE)
    out: Dict[bytes, bytes] = {}
    try:
        resources = _read(*os.path.split(copy)) if copy else {}
        for which, rows, colors in painted(Home(home_dir or "")):
            shown = _sequels(resources, which, rows) if copy else rows
            if shown is not None:
                out[_head(shown)] = colors
        gff.write_atomic(path, MAGIC + b"".join(head + colors for head, colors in out.items()))
        return len(out)
    except (OSError, TypeError, KeyError, ValueError, IndexError, struct.error, zlib.error, BadZipFile, gff.GffError) as e:
        files.without(e)
        try:
            os.remove(path)
        except OSError:
            pass
        return 0


def _change(rows: Rows, palette, picture) -> bytes:
    """An entry's bytes: ROWS' head, and how far PICTURE (cut to its figure) goes from PALETTE's color at each dot."""
    dots = [(x, y) for y, row in enumerate(rows) for x, p in enumerate(row) if p is not None]
    left, top = min(x for x, _ in dots), min(y for _, y in dots)
    size = max(x for x, _ in dots) - left + 1, max(y for _, y in dots) - top + 1
    if size != picture.size:
        raise ValueError(f"{picture.size} dots, not {size}")
    out = bytearray()
    for y, row in enumerate(rows):
        for x, p in enumerate(row):
            new = picture.getpixel((x - left, y - top))[:3] if p else None
            out += bytes((n - c) & 255 for n, c in zip(new, palette[p])) if new else b"\0\0\0"
    return _head(rows) + bytes(out)


def main(argv: List[str]) -> int:
    if len(argv) != 3 or argv[0] != "import":
        print(__doc__)
        return 2
    from PIL import Image
    home = Home(argv[1])
    with ZipFile(ARCHIVE, "w", ZIP_DEFLATED) as archive:
        for name, which in PICTURES.items():
            rows = home.rows(*which)
            with Image.open(os.path.join(argv[2], name + ".png")) as picture:
                made = _change(rows, home.palette, (p := picture.convert("RGBA")).crop(p.getbbox()))
            archive.writestr(ZipInfo(_entry(*which)), made, ZIP_DEFLATED)
    print(f"{len(PICTURES)} pictures in {ARCHIVE}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
