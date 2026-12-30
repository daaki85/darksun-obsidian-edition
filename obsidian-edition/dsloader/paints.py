"""Talk faces and inventory paintings in more colors than a palette holds, for Dark Sun Recompiled's windows.

ARCHIVE has what our painting changed, no picture: for each dot its painted color XOR the one the player's own game draws there. write
puts the two together from the player's files at each start, in FILE (SEQUEL for Wake of the Ravager) beside the Loader's copies. The
program knows a frame by the CRC-32 of its size and its numbers (runtime/paints.c), so the games and DOSBox go on drawing the numbers
they always did. A number that shimmers, or that an area has in another color, stays the game's own (`_steady`).

FILE: MAGIC, then for each frame its CRC, its width and height, and red, green and blue for each dot (all 0: the dot stays as it is).
ARCHIVE: a file for each of GROUPS, a record for each picture: the same 8 bytes, then the changes, all reds, all greens, all blues.

    python -m dsloader.paints export GAME_DIR WAKE_DIR FOLDER     (today's pictures, as PNGs, to paint over)
    python -m dsloader.paints import GAME_DIR WAKE_DIR FOLDER     (ARCHIVE anew from FOLDER's)

FOLDER has a folder for each of GROUPS, its PNGs named by PORT number (faces) or by the inventory's picture (figures)."""

import os
import struct
import sys
import zlib
from pathlib import Path
from typing import Dict, Iterator, Optional, Tuple
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo

from . import art, files, gff, inventoryart

FILE, SEQUEL = "PAINTS.DAT", "PAINTS2.DAT"
MAGIC = b"PAINTS1\0"
ARCHIVE = Path(__file__).with_name("paints.zip")
GROUPS = ("faces", "wake-faces", "figures")
Frame = Tuple[int, int, bytes]                    # (width, height, a number for each dot, 0 where there is none)
Tables = Tuple[bytes, bytes, bytes]               # (red, green and blue by number; 0 where the number isn't steady)
HEAD = 8


def _read(folder: Optional[str], name: str) -> gff.Chunks:
    with files.opened(files.find_file(folder or "", name)) as f:
        return gff.read_gff(f.read())


def _frame(rows) -> Frame:
    return len(rows[0]), len(rows), bytes(p or 0 for row in rows for p in row)


def head(frame: Frame) -> bytes:
    size = struct.pack("<HH", *frame[:2])
    return struct.pack("<I", zlib.crc32(size + frame[2])) + size


def _steady(base, others, cycled) -> Tables:
    """BASE's colors (768 bytes of them, 0 to 63) of the numbers that keep them in the palettes OTHERS and never shimmer."""
    colors = art.palette_colours(base)
    keep = [n and n not in cycled and all(p[3 * n:3 * n + 3] == base[3 * n:3 * n + 3] for p in others) for n in range(256)]
    return tuple(bytes(colors[n][k] if keep[n] else 0 for n in range(256)) for k in range(3))


def home_tables(scripts: gff.Chunks) -> Tables:
    from .owncolors import HOME_CYCLED
    areas = {n: p for (kind, n), p in scripts.items() if kind == "PAL " and len(p) >= 768}
    return _steady(areas[art.PORTRAIT_PALETTE], areas.values(), HOME_CYCLED)


def wake_tables(game_dir: str, resources: gff.Chunks) -> Tables:
    from . import ravitems, ravshine
    colors, stable = art.palette_colours(resources["PAL ", 1000]), dict(ravitems.stable_colours(resources, ravitems.region_palettes(game_dir)))
    return tuple(bytes(colors[n][k] if n in stable and n not in ravshine.CYCLED else 0 for n in range(256)) for k in range(3))


def faces(scripts: gff.Chunks) -> Dict[int, Frame]:
    from . import ravportraits
    return {n: _frame(ravportraits._rows(d) if b"PLNR" in d[10:24] else art.decode_frame(d)[2])
            for (kind, n), d in scripts.items() if kind == "PORT"}


def figures(resources: gff.Chunks) -> Dict[int, Frame]:
    """The inventory's paintings as RESOURCES (Shattered Lands' own, or its copy) makes them, by their pictures' numbers."""
    made = {key[1]: _frame(art.decode_frame(chunk)[2]) for key, chunk in inventoryart.chunks(resources).items()}
    for n in range(len(inventoryart.FIGURES)):
        stock = resources.get(("BMP ", art.FIGURE_FIRST + n))
        if stock:  # (with no class picked yet)
            made.setdefault(inventoryart.picture_id(n, ()), _frame(art.decode_frame(stock)[2]))
    return made


def _base(frame: Frame, tables: Tables) -> bytes:
    return b"".join(frame[2].translate(t) for t in tables)


def _xor(a: bytes, b: bytes) -> bytes:
    return (int.from_bytes(a, "little") ^ int.from_bytes(b, "little")).to_bytes(len(a), "little")


def _changes(group: str) -> Dict[bytes, bytes]:
    with ZipFile(ARCHIVE) as archive:
        data, out, i = archive.read(group), {}, 0
    while i < len(data):
        w, h = struct.unpack_from("<HH", data, i + 4)
        end = i + HEAD + 3 * w * h
        out[data[i:i + HEAD]] = data[i + HEAD:end]
        i = end
    return out


def painted(group: str, frames: Dict[int, Frame], tables: Tables) -> Iterator[Tuple[int, bytes]]:
    """The new colors (as FILE has them) of each of FRAMES that is a picture of GROUP as it was painted."""
    changes = _changes(group)
    for n, frame in frames.items():
        change = changes.get(head(frame))
        if change is not None:  # (else another picture is there now: it keeps its own colors)
            planes, size = _xor(change, _base(frame, tables)), len(frame[2])
            out = bytearray(3 * size)
            for k in range(3):
                out[k::3] = planes[k * size:(k + 1) * size]
            yield n, bytes(out)


def _shape(frame: Frame) -> Tuple[int, int, bytes]:
    return (*frame[:2], frame[2].translate(b"\0" + b"\1" * 255))


def write(folder: str, home_dir: Optional[str], sequel_dir: Optional[str] = None) -> int:
    """FILE written in FOLDER, the Loader's copies of Shattered Lands in HOME_DIR beside it; or SEQUEL, for Wake of the Ravager in
    SEQUEL_DIR: how many frames. Without what it needs the file is taken away, and the pictures look as they did."""
    path = os.path.join(folder, SEQUEL if sequel_dir else FILE)
    out: Dict[bytes, bytes] = {}

    def copied(copy: str, game_dir: Optional[str], name: str) -> gff.Chunks:
        return _read(folder, copy) if os.path.isfile(os.path.join(folder, copy)) else _read(game_dir, name)
    try:
        home = _read(home_dir, "GPLDATA.GFF")
        tables, ours = home_tables(home), figures(_read(home_dir, "RESOURCE.GFF"))
        if sequel_dir:
            from . import ravager
            shown = {}
            resources = copied(ravager.RESOURCE_COPY, sequel_dir, "RESOURCE.GFF")
            for n, colors in painted("figures", ours, tables):
                chunk = resources.get(("BMP ", n))
                frame = chunk and _frame(art.decode_frame(chunk)[2])
                if frame and _shape(frame) == _shape(ours[n]):  # (the same drawing in the sequel's numbers)
                    shown[head(frame)] = colors
            out.update(shown)
            scripts, tables = faces(copied(ravager.SCRIPT_COPY, sequel_dir, "GPLDATA.GFF")), wake_tables(sequel_dir, _read(sequel_dir, "RESOURCE.GFF"))
            out.update((head(scripts[n]), colors) for n, colors in painted("wake-faces", scripts, tables))
        else:
            talk = faces(copied("GPLDATA.GFF", home_dir, "GPLDATA.GFF"))
            for group, frames in (("faces", talk), ("figures", ours)):
                out.update((head(frames[n]), colors) for n, colors in painted(group, frames, tables))
        gff.write_atomic(path, MAGIC + b"".join(top + colors for top, colors in out.items()))
        return len(out)
    except (OSError, TypeError, KeyError, ValueError, IndexError, struct.error, zlib.error, BadZipFile, gff.GffError) as e:
        files.without(e)
        try:
            os.remove(path)
        except OSError:
            pass
        return 0


def sources(home_dir: str, sequel_dir: str) -> Dict[str, Tuple[Dict[int, Frame], Tables]]:
    """Each group's pictures and the colors they are drawn in, as the games show them: the Loader's copies must have been made."""
    from . import ravager
    dos = str(Path(__file__).parent.parent / "dos")
    tables = home_tables(_read(home_dir, "GPLDATA.GFF"))
    return {"faces": (faces(_read(dos, "GPLDATA.GFF")), tables),
            "wake-faces": (faces(_read(dos, ravager.SCRIPT_COPY)), wake_tables(sequel_dir, _read(sequel_dir, "RESOURCE.GFF"))),
            "figures": (figures(_read(home_dir, "RESOURCE.GFF")), tables)}


def _pack(frame: Frame, tables: Tables, pixels) -> bytes:
    """FRAME's record: PIXELS its painted dots, RGBA. A dot clear there stays the game's own."""
    planes = [bytearray(len(frame[2])) for _ in range(3)]
    for i, (dot, number) in enumerate(zip(pixels, frame[2])):
        if number and dot[3]:
            color = dot[:3]
            if not any(color) and any(table[number] for table in tables):
                color = 1, 1, 1  # (all 0 would leave it as it is)
            for plane, c in zip(planes, color):
                plane[i] = c
    for plane, table in zip(planes, tables):
        for i, number in enumerate(frame[2]):
            plane[i] ^= table[number]
    return head(frame) + b"".join(planes)


def _dots(picture):
    data = picture.convert("RGBA").tobytes()
    return [data[i:i + 4] for i in range(0, len(data), 4)]


def main(argv) -> int:
    if len(argv) != 4 or argv[0] not in ("export", "import"):
        print(__doc__)
        return 2
    from PIL import Image
    groups = {}
    for group, (frames, tables) in sources(argv[1], argv[2]).items():
        folder, records = Path(argv[3], group), {}
        for n, frame in frames.items():
            path = folder / f"{n}.png"
            if argv[0] == "export":
                folder.mkdir(parents=True, exist_ok=True)
                rgb = list(zip(*(frame[2].translate(t) for t in tables)))
                picture = Image.new("RGBA", frame[:2])
                picture.putdata([(*c, 255 if any(c) else 0) for c in rgb])
                picture.save(path)
            elif path.is_file():
                with Image.open(path) as picture:
                    if picture.size != frame[:2]:
                        raise ValueError(f"{path}: {picture.size} dots, not {frame[:2]}")
                    records[head(frame)] = _pack(frame, tables, _dots(picture))
        groups[group] = records
        print(group, len(frames), "pictures,", len(records), "painted")
    if argv[0] == "import":
        with ZipFile(ARCHIVE, "w", ZIP_DEFLATED, compresslevel=9) as archive:
            for group, records in groups.items():
                archive.writestr(ZipInfo(group), b"".join(records.values()), ZIP_DEFLATED, 9)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
