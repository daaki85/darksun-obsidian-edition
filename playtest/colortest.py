#!/usr/bin/env python3
"""Test colors for Dark Sun Recompiled: every picture of a game in a rainbow no palette holds, to see that a kind of picture can take more
colors than 256 (dsloader/colors.py).

    python3 colortest.py sl|wotr GAME_DIR DOS_DIR [KIND ...]

Writes COLORS.DAT (Wake of the Ravager: COLORS2.DAT) in DOS_DIR, the folder of the Loader's copies, already made. The file is made from the
game's pictures: never commit it. The Loader writes its own over it at the next start, so begin the game without one (play.sh's way in
RESEARCH-RECOMPILED.md). KIND: objects (figures, monsters, animals, spells), windows (stone, buttons, icons, paintings), talk (the faces), story (scenes and
films; story:1,7,2.0 with only these of its palettes, as colors.Colors.names has them, since
all of Shattered Lands' would be too long a file); without one, all of them. Each dot keeps its lightness; its hue goes round from left to right, and moving colors go round it too."""

import os
import struct
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "obsidian-edition"))
from dsloader import colors, files, gff  # noqa: E402


def rainbow(hue):
    """HUE (0 to 1) as red, green and blue, each 0 to 1."""
    return np.clip(np.abs((hue[..., None] + np.array([0, 2 / 3, 1 / 3])) % 1 * 6 - 3) - 1, 0.15, 1)


def painted(numbers, game, palette):
    """The frame NUMBERS (an array) as COLORS.DAT has it, in test colors."""
    height, width = numbers.shape
    size = struct.pack("<HH", width, height)
    yy, xx = np.nonzero(numbers)
    its = numbers[yy, xx]

    def paint(which, step):
        table = np.array([max(game.shown(n, palette, step)) for n in range(256)], float)
        light = table[its[which]] * 0.8 + 40
        hue = xx[which] / max(width, 1) + yy[which] / max(3 * height, 1) + step / 24
        return np.clip(light[:, None] * rainbow(hue), 1, 255).astype(np.uint8)
    out, moves = [paint(slice(None), 0).tobytes()], 0
    for i, run in enumerate(colors.RUNS[game.sequel]) if not palette else ():
        which = np.nonzero((its >= run[0]) & (its <= run[-1]))[0]
        if not len(which):
            continue
        steps = np.stack([paint(which, step) for step in range(len(run))], 1)
        places = yy[which] * width + xx[which]
        out += [struct.pack("<HBB", int(at), i, 0) + rgb.tobytes() for at, rgb in zip(places, steps)]
        moves += len(which)
    crc = zlib.crc32(size + numbers.tobytes())
    return colors.RECORD.pack(crc, width, height, palette, 0, moves, len(its)) + b"".join(out)


def frames(chunk):
    for rows in colors.decoded(chunk):
        width = max(map(len, rows), default=0)
        data = np.array([[p or 0 for p in row] + [0] * (width - len(row)) for row in rows], np.uint8)
        if data.any() and data.ndim == 2 and data.shape[0] <= colors.HEIGHT and data.shape[1] <= colors.WIDTH:
            yield data


def main(argv):
    if len(argv) < 3 or argv[0] not in colors.GAMES:
        print(__doc__)
        return 2
    sequel, game_dir, dos, kinds = argv[0] == "wotr", argv[1], argv[2], argv[3:] or ["objects", "windows", "talk", "story"]
    from dsloader import ravager
    game = colors.Game(sequel, game_dir, dos)
    # (each kind's file of the game's, and the Loader's copy of it)
    sources = {"objects": ("OBJEX.GFF", ravager.OBJECTS_COPY) if sequel else ("SEGOBJEX.GFF",) * 2,
               "windows": ("RESOURCE.GFF", ravager.RESOURCE_COPY if sequel else "RESOURCE.GFF"), "story": ("CINE.GFF",) * 2,
               "talk": ("GPLDATA.GFF", ravager.SCRIPT_COPY if sequel else "GPLDATA.GFF")}
    out = [colors.start(game.colors)]
    seen, size = set(), 0
    for kind in kinds:
        kind, _, only = kind.partition(":")
        chunks = [chunk for folder, name in zip((game_dir, dos), sources[kind]) if files.find_file(folder, name)
                  for chunk in colors._read(folder, name).items()]
        # (a scene's picture: once for each scene's palette it could be shown in, since CINE.GFF doesn't say which)
        palettes = [i for i, name in enumerate(game.colors.names) if i and (not only or name in only.split(","))] if kind == "story" else [0]
        for (tag, _), chunk in chunks:
            if tag not in ("BMP ", "CBMP", "ICON", "BMA ", "PORT") or len(chunk) < 10:
                continue
            try:
                for numbers in frames(chunk):
                    for palette in palettes:
                        its = painted(numbers, game, palette)
                        if its not in seen and size + len(its) < colors.MOST - (1 << 20):
                            seen.add(its)
                            out.append(its)
                            size += len(its)
            except (ValueError, IndexError, struct.error):  # (no picture after all)
                continue
        if kind == "story" and sequel:
            for name in colors.FILMS[:1]:
                names = [i for i, n in enumerate(game.colors.names) if n.startswith(name)]
                for i, (screen, palette) in enumerate(colors.film(game_dir, name)):
                    its = next((n for n in names if game.colors.palettes[n] == palette), 0)
                    if its and i < 400 and any(screen):
                        out.append(painted(np.frombuffer(screen, np.uint8).reshape(200, 320), game, its))
        print(kind, len(out) - 1, "frames so far")
    gff.write_atomic(os.path.join(dos, colors.SEQUEL if sequel else colors.FILE), b"".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
