#!/usr/bin/env python3
"""Writes obsidian-edition/dsloader/shape-change.zip: how a druid grows into each beast (dsloader/shapeanim.py plays
it), drawn by beasts.py.

    python3 playtest/shapechange/make.py SHATTERED-LANDS-FOLDER [--sheet OUT.png]

The druid's own drawing and the beast's are only named in it, by frame and place, so the file holds nothing of the
games'. --sheet draws every figure and beast on one sheet, to look at. Needs numpy (and Pillow for the sheet).
"""
import argparse
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "obsidian-edition")]

import beasts  # noqa: E402
import rig  # noqa: E402
from dsloader import art, beastforms, gff, shapeanim, spritegear  # noqa: E402
from dsloader.files import find_file  # noqa: E402

BEASTS = {"wyvern": (beasts.wyvern, {}), "mastyrial": (beasts.mastyrial, {}),
          "jaguar": (beasts.jaguar, {"cloth_light": 300, "wake_foot": beasts.JAGUAR_STANDS})}
WHEN = (2026, 12, 26, 0, 0, 0)  # (the same file from the same drawing)


def read(folder, name):
    with open(find_file(folder, name), "rb") as f:
        return gff.read_gff(f.read())


def main():
    parse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parse.add_argument("folder")
    parse.add_argument("--sheet")
    args = parse.parse_args()
    objects = read(args.folder, "SEGOBJEX.GFF")
    objects.update(beastforms.sl_chunks(objects))
    palette = art.palette_colours(read(args.folder, "GPLDATA.GFF")["PAL ", art.PORTRAIT_PALETTE])
    spritegear.set_palette(list(palette))
    with zipfile.ZipFile(shapeanim.ART, "w", zipfile.ZIP_DEFLATED) as z:
        for name, (draw, more) in BEASTS.items():
            frames = draw(beasts.Beast(*shapeanim.beast_look(objects, name).shown))
            z.writestr(zipfile.ZipInfo(name + ".json", WHEN), rig.written(frames, **more), zipfile.ZIP_DEFLATED)
    if args.sheet:
        sheet(objects, palette, args.sheet)


def sheet(objects, palette, path, zoom=2):
    from PIL import Image
    shapeanim.drawings.cache_clear()
    made = shapeanim.chunks(objects, False)
    lines = [(figure, name) for figure in shapeanim.FIGURES for name in shapeanim.BEASTS
             if ("BMP ", shapeanim.picture(figure, name)) in made]
    out = Image.new("RGB", (rig.W * shapeanim.FRAMES, rig.H * len(lines)), (150, 110, 70))
    for y, (figure, name) in enumerate(lines):
        for x, rows in enumerate(shapeanim.rows(made["BMP ", shapeanim.picture(figure, name)])):
            image = Image.new("RGBA", (len(rows[0]), len(rows)))
            image.putdata([(0, 0, 0, 0) if p is None else tuple(palette[p]) + (255,) for row in rows for p in row])
            out.paste(image, (x * rig.W + rig.FX - image.width // 2, y * rig.H + rig.FY - image.height), image)
    out.resize((out.width * zoom, out.height * zoom), Image.Resampling.NEAREST).save(path)


if __name__ == "__main__":
    main()
