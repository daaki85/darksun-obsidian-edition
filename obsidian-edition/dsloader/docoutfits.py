"""The pictures of OUTFITS.md (the manual's "Outfits and portraits"), drawn from the game's files by the Loader's
own code, as the game shows them: `python -m dsloader.docoutfits SL_FOLDER [WOTR_FOLDER]` writes docs/outfits/.

- `map-RACE.png`: every class outfit of the race on the map, the man and the woman side by side, standing
  facing the viewer (frame 0 of the walking picture, sprites.Pictures.build with no gear), on a sand floor.
- `portraits-RACE.png` (the elves' and half-elves' in three, `-1`, `-2` and `-3`, by the number of classes):
  every inventory painting of the race (inventoryart.chunks), on the inventory's parchment.
- `cilla.png`: Cilla's painting (the elf woman's Druid/Preserver/Thief) and her figure on the map, bare.
- `thri-kreen.png`: its picture in the game, its one painting for every build, and its map figure.
- `human-walk.gif`: both humans walking towards the viewer in the eight outfits (frames 3-6).
- With WOTR_FOLDER, `ravager-portraits-human.png` and `ravager-map-human.png`: the humans' paintings and
  outfits in Wake of the Ravager's colours (inventoryart.rav_chunks, ravdress.Sources), in its palette
  (RESOURCE.GFF's PAL 1000).

Each picture is drawn at its own size and shown twice as large (ZOOM), labelled in the game's own font, at most
WIDTH pixels across (the manual's column). A developer's tool, nothing the Loader runs imports it, and it needs
Pillow (for the GIF; imported only by `write`); the release zip leaves it out (.gitattributes). tests/test_docoutfits.py holds the page's
counts and pictures to the outfits' rosters."""

import os
import sys
from typing import List, Optional, Sequence, Tuple
from zipfile import ZipFile

from . import art, classoutfits, gff, inventoryart, sprites
from .files import find_file

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "outfits")
ZOOM = 2
WIDTH = 718 // ZOOM  # (the manual's column, 80ch)
FLOOR = (138, 121, 97, 255)  # (the slave pens' floor)
PARCHMENT = (255, 199, 154, 255)  # (the inventory's and the creation screen's)
LIGHT_LABEL = ((250, 236, 190), (30, 20, 10))  # (ink, shadow: on the floor)
DARK_LABEL = ((80, 40, 16), (255, 226, 190))  # (on the parchment)
NAMES = ("", "Cleric", "Druid", "Fighter", "Gladiator", "Preserver", "Psionicist", "Ranger", "Thief")
HUMAN_LAYERS = dict(enumerate(classoutfits.CLASSES))  # (the humans' outfits by the class's number: 1 "Priest" ...)
# (the race's name in the pictures' names, its man's and woman's party objects, its outfits by classes: None for
# the humans, whose outfit is the active class's)
RACES = (("human", 300, 301, None), ("dwarf", 302, 303, classoutfits.DWARF_ROLES),
         ("elf", 304, 305, classoutfits.ELF_ROLES), ("half-elf", 306, 307, classoutfits.HALF_ELF_ROLES),
         ("half-giant", 308, 309, classoutfits.HALF_GIANT_ROLES), ("halfling", 310, 311, classoutfits.HALFLING_ROLES),
         ("mul", 312, None, classoutfits.MUL_ROLES))
SPLIT = ("elf", "half-elf")  # (their paintings in three pictures, by the number of classes)
THRI_KREEN = 313
CILLA = (305, (2, 5, 8))  # (the ready-made party's elf: the elf woman, Druid/Preserver/Thief, a painting of her own)
WALK = (3, 4, 5, 6)  # (the walking picture's frames: walking towards the viewer)

Colour = Tuple[int, int, int]


def pictures(sequel: bool = True) -> List[str]:
    """The names `write` gives its pictures (with the sequel's: with WOTR_FOLDER), in its order."""
    out = []
    for race, _, _, _ in RACES:
        out.append(f"map-{race}.png")
        out += [f"portraits-{race}-{n}.png" for n in (1, 2, 3)] if race in SPLIT else [f"portraits-{race}.png"]
    out += ["cilla.png", "thri-kreen.png", "human-walk.gif"]
    return out + (["ravager-portraits-human.png", "ravager-map-human.png"] if sequel else [])


def builds(roles) -> List[Tuple[int, ...]]:
    """The race's class combinations, single classes first, then two and three, each in the classes' order."""
    combos = [(c,) for c in range(1, 9)] if roles is None else list(roles)
    return sorted(combos, key=lambda combo: (len(combo), combo))


def label(classes: Sequence[int], figure: Optional[int] = None) -> List[str]:
    """A build's name, a class a line ("Cleric/", "Fighter"), Cilla's (CILLA) under her name."""
    named = ["Cilla:"] if figure is not None and (figure, tuple(classes)) == CILLA else []
    return named + [NAMES[c] + ("/" if i < len(classes) - 1 else "") for i, c in enumerate(classes)]


class Drawing:
    """Pictures as Pillow images, in a palette, and the game's font."""

    def __init__(self, sl_dir: str):
        from PIL import Image
        self.Image = Image
        with open(find_file(sl_dir, "GPLDATA.GFF"), "rb") as f:
            self.palette = art.palette_colours(gff.read_gff(f.read())[("PAL ", art.PORTRAIT_PALETTE)])
        self.font = art.GameArt(sl_dir).font

    def image(self, rows, palette: Optional[Sequence[Colour]] = None):
        """ROWS of palette indexes as an image, cut to what is drawn."""
        palette = palette or self.palette
        out = self.Image.new("RGBA", (len(rows[0]) if rows else 0, len(rows)), (0, 0, 0, 0))
        pixels = out.load()
        for y, row in enumerate(rows):
            for x, p in enumerate(row):
                if p is not None:
                    pixels[x, y] = tuple(palette[p]) + (255,)
        box = out.getbbox()
        return out.crop(box) if box else out

    def text(self, lines: Sequence[str], colours: Tuple[Colour, Colour]):
        parts = []
        for line in lines:
            rows = self.font.render(line, *colours)
            part = self.Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
            part.putdata([p + (255,) if p is not None else (0, 0, 0, 0) for row in rows for p in row])
            parts.append(part)
        out = self.Image.new("RGBA", (max(p.width for p in parts), sum(p.height + 1 for p in parts) - 1), (0, 0, 0, 0))
        y = 0
        for part in parts:
            out.alpha_composite(part, ((out.width - part.width) // 2, y))
            y += part.height + 1
        return out

    def side_by_side(self, pictures, gap: int = 3):
        pictures = [p for p in pictures if p is not None]
        out = self.Image.new("RGBA", (sum(p.width for p in pictures) + gap * (len(pictures) - 1),
                                      max(p.height for p in pictures)), (0, 0, 0, 0))
        x = 0
        for p in pictures:
            out.alpha_composite(p, (x, out.height - p.height))
            x += p.width + gap
        return out

    def grid(self, cells, ground, colours, gap: int = 4, pad: int = 6):
        """CELLS ((picture, label lines)) in rows as many as WIDTH holds, each standing on the same line and
        its label under it, on GROUND, ZOOM times the size."""
        pictures = [picture for picture, _ in cells]
        labels = [self.text(lines, colours) for _, lines in cells]
        cell = max(max(p.width for p in pictures), max(t.width for t in labels)) + gap
        columns = max(1, min(len(cells), (WIDTH - 2 * pad) // cell))
        tall = max(p.height for p in pictures)
        rows = (len(cells) + columns - 1) // columns
        under = [max(t.height for t in labels[r * columns:(r + 1) * columns]) for r in range(rows)]
        tops = [pad + sum(tall + u + gap + 3 for u in under[:r]) for r in range(rows)]
        out = self.Image.new("RGBA", (columns * cell + 2 * pad, tops[-1] + tall + under[-1] + 3 + pad), ground)
        for i, (picture, text) in enumerate(zip(pictures, labels)):
            x, y = pad + (i % columns) * cell, tops[i // columns]
            out.alpha_composite(picture, (x + (cell - picture.width) // 2, y + tall - picture.height))
            out.alpha_composite(text, (x + (cell - text.width) // 2, y + tall + 2))
        return out.resize((out.width * ZOOM, out.height * ZOOM), self.Image.NEAREST)

    def save(self, picture, path: str) -> None:
        """PATH as a PNG, in a palette of its own colours (as few as it has: they are the game's)."""
        rgb = picture.convert("RGB")
        count = len(rgb.getcolors(1 << 16) or [])
        if 0 < count <= 256:
            rgb = rgb.quantize(colors=count, method=self.Image.Quantize.MEDIANCUT, dither=self.Image.Dither.NONE)
        rgb.save(path, optimize=True)


def write(sl_dir: str, wotr_dir: Optional[str] = None, out_dir: str = OUT) -> List[str]:
    """Every picture into OUT_DIR; their names."""
    draw = Drawing(sl_dir)
    with open(find_file(sl_dir, "SEGOBJEX.GFF"), "rb") as f:
        pictures = sprites.Pictures(gff.read_gff(f.read()))
    from . import spritegear
    spritegear.set_palette(list(draw.palette))  # (the half-elves' figures and the outfits' colours read it)
    with open(find_file(sl_dir, "RESOURCE.GFF"), "rb") as f:
        resources = gff.read_gff(f.read())
    paintings = inventoryart.chunks(resources)
    with ZipFile(inventoryart.ARCHIVE) as archive:
        painted = inventoryart.builds(archive.namelist())
    os.makedirs(out_dir, exist_ok=True)
    written = []

    def save(picture, name):
        draw.save(picture, os.path.join(out_dir, name))
        written.append(name)

    def outfit(classes, roles):
        return HUMAN_LAYERS[classes[0]] if roles is None else roles[classes]

    def figure(obj, role, frame=0):
        return draw.image(art.decode_frame(pictures.build(obj, False, {}, (), role=role), frame)[2])

    def painting(figure_number, classes, chunks=paintings, palette=None):
        key = ("BMP ", inventoryart.picture_id(figure_number, classes))
        return draw.image(art.decode_frame(chunks[key])[2], palette) if key in chunks else None

    for race, man, woman, roles in RACES:
        cells = [(draw.side_by_side([figure(man, outfit(c, roles))] + ([figure(woman, outfit(c, roles))] if woman else [])),
                  label(c)) for c in builds(roles)]
        save(draw.grid(cells, FLOOR, LIGHT_LABEL), f"map-{race}.png")
        numbers = [man - 300] + ([woman - 300] if woman else [])
        combos = builds({combo for n in numbers for combo in painted.get(n, [])})
        cells = [(draw.side_by_side([painting(n, c) for n in numbers], 4), label(c, woman), len(c)) for c in combos]
        groups = ([(f"portraits-{race}-{n}.png", [c for c in cells if c[2] == n]) for n in (1, 2, 3)] if race in SPLIT
                  else [(f"portraits-{race}.png", cells)])
        for name, group in groups:
            save(draw.grid([c[:2] for c in group], PARCHMENT, DARK_LABEL), name)

    her, classes = CILLA
    save(draw.grid([(painting(her - 300, classes), ["Inventory"]), (figure(her, None), ["On the map"])],
                   PARCHMENT, DARK_LABEL), "cilla.png")

    stock = draw.image(art.decode_frame(resources[("BMP ", art.FIGURE_FIRST + THRI_KREEN - 300)])[2])
    kreen = painting(THRI_KREEN - 300, inventoryart.THRI_KREEN[0])
    save(draw.grid([(stock, ["The game's own"]), (kreen, ["Every build"]), (figure(THRI_KREEN, None), ["On the map"])],
                   PARCHMENT, DARK_LABEL), "thri-kreen.png")

    steps = [[(draw.side_by_side([figure(300, HUMAN_LAYERS[c], f), figure(301, HUMAN_LAYERS[c], f)]), [NAMES[c]])
              for c in range(1, 9)] for f in WALK]
    wide = max(p.width for step in steps for p, _ in step)
    tall = max(p.height for step in steps for p, _ in step)
    frames = []
    for step in steps:  # (each step's pictures on one canvas size, so the figures stand still in their cells)
        cells = []
        for p, words in step:
            canvas = draw.Image.new("RGBA", (wide, tall), (0, 0, 0, 0))
            canvas.alpha_composite(p, ((wide - p.width) // 2, tall - p.height))
            cells.append((canvas, words))
        frames.append(draw.grid(cells, FLOOR, LIGHT_LABEL).convert("RGB"))
    frames[0].save(os.path.join(out_dir, "human-walk.gif"), save_all=True, append_images=frames[1:], duration=180,
                   loop=0, optimize=True)
    written.append("human-walk.gif")

    if wotr_dir:
        from . import ravager, ravdress
        with open(find_file(wotr_dir, ravager.RESOURCE_FILE), "rb") as f:
            sequel = gff.read_gff(f.read())
        palette = art.palette_colours(sequel[("PAL ", 1000)])
        theirs = inventoryart.rav_chunks(sequel, sl_dir, wotr_dir)
        cells = [(draw.side_by_side([painting(n, (c,), theirs, palette) for n in (0, 1)], 4), [NAMES[c]])
                 for c in range(1, 9)]
        save(draw.grid(cells, PARCHMENT, DARK_LABEL), "ravager-portraits-human.png")
        sources = ravdress.Sources.from_files(sl_dir, wotr_dir)

        def theirs_on_map(obj, c):
            return draw.image(art.decode_frame(sources.pictures(obj, HUMAN_LAYERS[c])[0], 0)[2], palette)
        cells = [(draw.side_by_side([theirs_on_map(300, c), theirs_on_map(301, c)]), [NAMES[c]]) for c in range(1, 9)]
        save(draw.grid(cells, FLOOR, LIGHT_LABEL), "ravager-map-human.png")
    return written


def main(argv: List[str]) -> int:
    if not argv or len(argv) > 2:
        print(__doc__.split("\n\n")[0])
        return 2
    for name in write(argv[0], argv[1] if len(argv) > 1 else None):
        print(os.path.join(OUT, name))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
