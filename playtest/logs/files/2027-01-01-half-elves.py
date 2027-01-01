"""docs/half-elves.png: a human, an elf and a half-elf side by side in the Fighter's and the Preserver's outfits, drawn
from the game's files as docs/outfits/ is. Run from obsidian-edition/: python3.12 ../playtest/logs/files/2027-01-01-half-elves.py SL_FOLDER"""
import sys
sys.path.insert(0, ".")
from PIL import Image
from dsloader import art, docoutfits as d, gff, spritegear, sprites
from dsloader.files import find_file

sl = sys.argv[1]
draw = d.Drawing(sl)
with open(find_file(sl, "SEGOBJEX.GFF"), "rb") as f:
    pictures = sprites.Pictures(gff.read_gff(f.read()))
spritegear.set_palette(list(draw.palette))


def figure(obj, classes, roles):
    role = d.HUMAN_LAYERS[classes[0]] if roles is None else roles[classes]
    return draw.image(art.decode_frame(pictures.build(obj, False, {}, (), role=role), 0)[2])


rows = []
for c in (3, 5):
    rows.append([(draw.side_by_side([figure(man, (c,), roles), figure(woman, (c,), roles)], 6), draw.text([race.capitalize()], d.LIGHT_LABEL))
                 for race, man, woman, roles in d.RACES if race in ("human", "elf", "half-elf")])
cell, tall = 84, 34
out = Image.new("RGBA", (cell * 3, (tall + 16) * 2 + 4), d.FLOOR)
for y, row in enumerate(rows):
    for x, (pic, text) in enumerate(row):
        out.alpha_composite(pic, (x * cell + (cell - pic.width) // 2, y * (tall + 16) + 4 + tall - pic.height))
        out.alpha_composite(text, (x * cell + (cell - text.width) // 2, y * (tall + 16) + 4 + tall + 2))
draw.save(out.resize((out.width * 4, out.height * 4), Image.NEAREST), "docs/half-elves.png")
