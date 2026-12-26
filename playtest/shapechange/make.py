#!/usr/bin/env python3
"""Writes obsidian-edition/dsloader/shape-change.zip: how a druid grows into each beast (dsloader/shapeanim.py plays
it), drawn by beasts.py.

    python3 playtest/shapechange/make.py SHATTERED-LANDS-FOLDER WAKE-FOLDER [--sheets FOLDER]

The druid's own drawing and the beast's are only named in it, by frame and place, so the file holds nothing of the
games'. --sheets draws every figure and beast on a sheet for each game, to look at. Needs numpy (and Pillow for the sheet).
"""
import argparse
import os
import struct
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "obsidian-edition")]

import beasts  # noqa: E402
import rig  # noqa: E402
from dsloader import art, beastforms, gff, ravdress, ravfigures, shapeanim, spritegear  # noqa: E402
from dsloader.files import find_file  # noqa: E402

BEASTS = {"wyvern": (beasts.wyvern, 104, {}), "mastyrial": (beasts.mastyrial, 104, {}),
          "jaguar": (beasts.jaguar, 104, {"cloth_light": 300, "wake_foot": beasts.JAGUAR_STANDS}),
          "fire drake": (beasts.fire_drake, beasts.DRAKE_WIDE, {"wake_foot": beasts.DRAKE_STANDS})}
WHEN = (2026, 12, 26, 0, 0, 0)  # (the same file from the same drawing)


def read(folder, name):
    with open(find_file(folder, name), "rb") as f:
        return gff.read_gff(f.read())


def main():
    parse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parse.add_argument("folder")
    parse.add_argument("wake")
    parse.add_argument("--sheets")
    args = parse.parse_args()
    objects = read(args.folder, "SEGOBJEX.GFF")
    objects.update(beastforms.sl_chunks(objects))
    palette = art.palette_colours(read(args.folder, "GPLDATA.GFF")["PAL ", art.PORTRAIT_PALETTE])
    spritegear.set_palette(list(palette))
    resources = read(args.wake, "RESOURCE.GFF")
    resources.update(ravfigures.resource_chunks(resources))
    drake = [shapeanim.rows(resources[kind, beastforms.WAKE_FORMS["fire drake"].picture], mirrored=True) for kind in ("BMP ", "CBMP")]
    with zipfile.ZipFile(shapeanim.ART, "w", zipfile.ZIP_DEFLATED) as z:
        for name, (draw, wide, more) in BEASTS.items():
            rig.canvas(wide)
            frames = draw(beasts.Beast(*(drake if name == "fire drake" else shapeanim.beast_look(objects, name).shown)))
            z.writestr(zipfile.ZipInfo(name + ".json", WHEN), rig.written(frames, **more), zipfile.ZIP_DEFLATED)
    if args.sheets:
        shapeanim.drawings.cache_clear()
        sheet(shapeanim.chunks(objects), palette, os.path.join(args.sheets, "sl.png"))
        theirs = read(args.wake, "OBJEX.GFF")
        theirs.update(beastforms.wake_chunks(theirs, objects))
        sources = ravdress.Sources.from_files(args.folder, args.wake)
        made = shapeanim.wake_chunks(theirs, sources, resources)
        sheet(made, art.palette_colours(resources["PAL ", shapeanim.WAKE_PALETTE]), os.path.join(args.sheets, "wake.png"))


def sheet(made, palette, path, zoom=2):
    from PIL import Image
    lines = [n for figure in shapeanim.FIGURES for n in [shapeanim.picture(figure, name) for name in shapeanim.BEASTS]
             if ("BMP ", n) in made]
    wide, tall = beasts.DRAKE_WIDE, rig.H
    out = Image.new("RGB", (wide * shapeanim.FRAMES, tall * len(lines)), (150, 110, 70))
    for y, n in enumerate(lines):
        for x, rows in enumerate(shapeanim.rows(made["BMP ", n])):
            middle, foot = struct.unpack_from("<BB", made["SCMD", n], 2 * ravdress.SLOTS + ravdress.STEP * (
                next(k for k in range(1, 13) if made["SCMD", n][2 * ravdress.SLOTS + ravdress.STEP * k] == x)) + ravdress.FOOT)
            image = Image.new("RGBA", (len(rows[0]), len(rows)))
            image.putdata([(0, 0, 0, 0) if p is None else tuple(palette[p]) + (255,) for row in rows for p in row])
            out.paste(image, (x * wide + wide // 2 - middle, y * tall + rig.FY - foot), image)
    out.resize((out.width * zoom, out.height * zoom), Image.Resampling.NEAREST).save(path)


if __name__ == "__main__":
    main()
