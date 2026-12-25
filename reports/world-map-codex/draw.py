"""Draw the seven review PNGs, with Pillow. Run from the repository root:

    python3 -B reports/world-map-codex/draw.py /tmp/world-map-brief/places.json GAMES OUT

GAMES is the output directory of .github/scripts/ci_games.sh. OUT is outside
the checkout. No extracted pictures or fonts are saved.
"""

import json
import sys
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

from landmarks import PIGMENTS, TILES
from relief import rose, skimmer, terrain

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'obsidian-edition'))
from dsloader import art, smallfont  # noqa: E402

# Centre of the miniature followed by centre x and top y of its inscription.
# Each sheet is typeset separately, including the smaller islands to the east.
DRAJ = {
    'Prison Camp': (69, 26, 33, 22),
    'Gedron': (69, 42, 43, 38),
    'Ssurran Camp': (119, 43, 107, 29),
    'Elven Caravan': (168, 43, 172, 29),
    'Castle': (23, 63, 22, 49),
    'Hot Springs': (69, 67, 70, 51),
    'Messenger Route': (119, 67, 119, 74),
    'Elven Pens': (172, 68, 158, 52),
    'Far Sands': (215, 65, 210, 50),
    'Cliff': (236, 62, 263, 60),
    'Undermountain': (26, 89, 39, 74),
    'Salt Oasis': (69, 90, 62, 98),
    'Teaquetzl': (119, 88, 118, 96),
    'Sand Oasis': (172, 89, 174, 97),
    'Wyrm Temple': (222, 90, 222, 74),
    'Cedrilte': (23, 114, 25, 122),
    'Salt Flats': (69, 114, 72, 123),
    'White Sands': (119, 114, 127, 122),
    'Red Sands': (172, 114, 181, 122),
    'Ssurran Ruins': (215, 117, 240, 125),
    'Fields': (119, 140, 92, 137),
    'Wagon Train': (172, 140, 181, 149),
    'Draj': (126, 164, 151, 162),
    "Merchants' Isle": (239, 38, 188, 19),
    'Ssurran Isle': (294, 40, 283, 18),
    "Druid's Isle": (281, 78, 285, 87),
    'Black Ruins': (268, 106, 282, 115),
}
WIDE = {
    'Prison Camp': (90, 32, 48, 29),
    'Gedron': (90, 63, 58, 60),
    'Ssurran Camp': (157, 63, 148, 43),
    'Elven Caravan': (220, 63, 221, 43),
    'Castle': (34, 94, 33, 74),
    'Hot Springs': (90, 95, 94, 76),
    'Messenger Route': (157, 95, 157, 106),
    'Elven Pens': (223, 95, 223, 76),
    'Far Sands': (283, 91, 281, 73),
    'Cliff': (331, 85, 340, 96),
    'Undermountain': (37, 129, 40, 109),
    'Salt Oasis': (90, 128, 90, 138),
    'Teaquetzl': (157, 127, 157, 138),
    'Sand Oasis': (223, 128, 223, 138),
    'Wyrm Temple': (292, 129, 298, 139),
    'Cedrilte': (34, 161, 34, 172),
    'Salt Flats': (90, 161, 90, 172),
    'White Sands': (157, 161, 157, 172),
    'Red Sands': (223, 161, 223, 172),
    'Ssurran Ruins': (283, 165, 286, 176),
    'Fields': (157, 197, 123, 194),
    'Wagon Train': (223, 199, 228, 210),
    'Draj': (167, 230, 198, 228),
    "Merchants' Isle": (354, 48, 303, 26),
    'Ssurran Isle': (433, 51, 434, 30),
    "Druid's Isle": (407, 105, 416, 117),
    'Black Ruins': (375, 159, 381, 172),
}

# Palette indices used as inks on the first sheet and their Wake counterparts.
WAKE = {
    254: 0, 17: 238, 18: 238, 19: 237, 20: 237, 21: 237, 22: 236, 23: 236,
    24: 236, 25: 235, 26: 235, 27: 235, 28: 234, 29: 234, 30: 233, 31: 233,
    52: 232, 53: 117, 54: 116, 55: 114, 43: 113, 41: 152, 73: 29, 69: 119,
    70: 143, 66: 110, 67: 109, 68: 106, 77: 186, 84: 223, 85: 222, 86: 221,
    87: 219, 88: 218, 89: 215, 90: 213, 93: 203, 96: 231, 97: 238, 98: 237,
    99: 236, 100: 236, 101: 235, 102: 234, 103: 234, 104: 233, 105: 233,
    107: 232, 130: 197, 132: 199, 138: 179, 140: 177, 142: 176, 146: 205,
    147: 194, 152: 192, 164: 184, 173: 96, 183: 19, 185: 111, 220: 136, 46: 255,
}


def lettering(font, text, spacing=1):
    """Trim only the side bearings. Keep the original bitmap and baseline."""
    out = []
    advance = 0
    for ch in text:
        width, bitmap = font.glyph(ch)
        dots = [(i % width, i // width) for i, c in enumerate(bitmap) if c == art.FONT_INK]
        if not dots:
            advance += 4
            continue
        start = min(x for x, y in dots)
        out.extend((advance+x-start, y) for x, y in dots)
        advance += max(x for x, y in dots) - start + 1 + spacing
    return out


def stamp(d, dots, x, y, color, outline=254):
    x -= max(u for u, v in dots) // 2
    if outline is not None:
        for u, v in dots:
            d.rectangle((x+u-1, y+v-1, x+u+1, y+v+1), outline)
    d.point([(x+u, y+v) for u, v in dots], color)


def miniature(name, kind, x, y):
    tile = TILES[name if name in TILES else kind].strip().splitlines()
    return {(x + i - len(row)//2, y + j - len(tile)//2): PIGMENTS[ink]
            for j, row in enumerate(tile) for i, ink in enumerate(row) if ink != '.'}


def jewel(d, x, y, radius, top, side, shade):
    d.polygon([(x, y-radius), (x+radius, y), (x, y+radius), (x-radius, y)], shade)
    d.polygon([(x, y-radius+1), (x+radius-1, y), (x-radius+1, y)], side)
    d.line((x-radius+1, y, x, y-radius+1), top)
    d.point((x-1, y-1), 46)


def marker(d, x, y):
    # Winged turquoise spear. The socket touches the landmark, not its name.
    y -= 13
    for sign in (-1, 1):
        def path(*points):
            return [(x+u*sign, y+v) for u, v in points]
        d.polygon(path((0, -7), (6, -2), (13, -5), (10, 1), (5, 3), (0, 10)), 254)
        d.polygon(path((4, 0), (11, -3), (8, 0), (4, 2)), 220)
        d.line(path((1, -5), (5, -1), (1, 6)), 220)
        d.line(path((7, 2), (10, 1)), 41)
    d.polygon([(x, y-5), (x+3, y-1), (x, y+7), (x-3, y-1)], 70)
    d.line((x, y-4, x, y+6), 46)
    d.line((x-2, y-1, x+2, y-1), 46)
    d.point((x, y+7), 220)


def road(a, b, sea, blocked):
    x, y = a
    u, v = b
    n = max(abs(x-u), abs(y-v))
    # Leave clear ground around the inscription, including its shadow.
    for i in range(n):
        if n >= 31 and i % (4 if sea else 5) >= (1 if sea else 3):
            continue
        bend = (0, 1, 2, 2, 1, 0, -1, -1)[i*8//n]
        px = x + round((u-x)*i/n) + (bend if abs(y-v) == n else 0)
        py = y + round((v-y)*i/n) + (bend if abs(y-v) != n else 0)
        if (px, py) not in blocked:
            yield px, py


def labels(places, party):
    font = smallfont.SmallFont()
    boxes = {}
    lines = {}
    for name, (_, _, x, y) in places.items():
        if name == 'Grey Isles':
            continue
        dots = lettering(font, name)
        half = max(u for u, v in dots)//2
        left = x-half
        right = left+max(u for u, v in dots)
        bottom = y+max(v for u, v in dots)
        box = {(i, j) for i in range(left-2, right+3) for j in range(y-2, bottom+3)}
        for other, previous in boxes.items():
            if box & previous:
                raise ValueError(f'Crowded names: {name}, {other}')
        boxes[name] = box
        color = 220 if party == name else 173
        lines[name] = (dots, x, y, color)
    return set().union(*boxes.values()), lines


def frame(im, font, title, party, wake, table):
    w, h = im.size
    d = ImageDraw.Draw(im)
    r = Random(30)
    # Polished lip, pitted face, shadow inside the recess.
    for i, c in enumerate([254, 27, 23, 20, 17, 254]):
        d.rectangle((i, i, w-1-i, h-1-i), outline=c)
    for y1, y2 in [(2, 14), (h-22, h-3)]:
        d.rectangle((2, y1, w-3, y2), 21)
        for _ in range(w*2):
            x, y = r.randrange(2, w-6), r.randrange(y1, y2)
            d.line((x, y, x+r.randint(0, 3), y), r.choice([20, 22, 23]))
        d.line((3, y1, w-4, y1), 26)
        d.line((3, y2-1, w-4, y2-1), 18)
        d.line((3, y2, w-4, y2), 254)
    cx = w//2
    dots = lettering(font, title, 2)
    a = max(u for u, v in dots)//2 + 10
    for s in (-1, 1):
        def side(*coords):
            return [(cx+s*u, v) for u, v in coords]
        d.polygon(side((a-5, 2), (a+9, 7), (a-5, 13)), 17)
        d.line(side((a+10, 7), (cx-10, 7)), 17)
        d.line(side((a+10, 8), (cx-10, 8)), 26)
        for i in range(3):
            d.line(side((a+12+i*5, 6), (a+15+i*5, 4)), 67)
            d.line(side((a+12+i*5, 9), (a+15+i*5, 11)), 140)
        jewel(d, cx+s*(a+4), 7, 5, 173, 183, 132)
        for y in (7, h-12):
            jewel(d, cx+s*(cx-7), y, 6, 31, 25, 17)
    d.rectangle((cx-a+5, 2, cx+a-5, 12), 17)
    stamp(d, dots, cx, 3, 67)

    def button(x, width, text, active=False):
        y = h-20
        d.rectangle((x, y, x+width, y+15), 18 if active else 22, 254)
        for i, light, shade in [(1, 29, 17), (2, 25, 19)]:
            if active:
                light, shade = shade, light
            d.line([(x+i, y+15-i), (x+i, y+i), (x+width-i, y+i)], light)
            d.line([(x+i, y+15-i), (x+width-i, y+15-i), (x+width-i, y+i)], shade)
        stamp(d, lettering(font, text), x+width//2, y+3, 67 if active else 52, 17)

    if not wake:
        button(14, 41, 'DRAJ', not table)
        button(58, 76, 'TABLELANDS', table)
    button(w-63, 49, 'DONE')
    x = 14 if wake else 138
    d.rectangle((x, h-19, w-67, h-6), 17, 19)
    d.line((x, h-5, w-67, h-5), 25)
    center = (x + w-67)//2
    label = lettering(font, party)
    jewel(d, center-max(u for u, v in label)//2-6, h-12, 5, 46, 220, 70)
    stamp(d, label, center+6, h-17, 220)


def tablelands(data, w, h, wake, new):
    result = {}
    for n, spec in data.items():
        if spec['what'] != 'city':
            if n == 'Grey Isles':
                if wake:
                    continue
            elif not wake or new:
                continue
        x = round(8 + spec['x'] * (w-16)/304)
        y = round(16 + spec['y'] * (h-36)/164)
        if n == 'Grey Isles':
            y += 5
        if n == "Giants' Isles":
            y -= 9
            x -= 7
        dx, dy = {
            'Mines': (-6, -16), 'Tyr': (24, -3), 'Volcano': (0, -17),
            'Jann Oasis': (0, 9), 'Gulg': (0, 9), 'Nibenay': (16, 10),
            'Humbleton': (0, 9), "El's Temple": (2, 9), "Giants' Isles": (0, -16),
        }.get(n, (0, 10))
        result[n] = (x, y, x+dx, y+dy)
    return result


def draw(name, book, games, output):
    wide = name.endswith('wide')
    wake = name.startswith('wake')
    table = wake or name == 'sl-tablelands'
    new = 'new' in name
    sheet = book['tablelands' if table else 'shattered_lands']
    data = sheet['places']
    game = games / ('rav' if wake else 'sl')
    chunks = art.read_gff((game / 'RESOURCE.GFF').read_bytes())
    colors = art.palette_colours(chunks['PAL ', 1000])
    font = art.Font(chunks['FONT', 100])
    w, h = (480, 270) if wide else (320, 200)
    im = Image.new('L', (w, h), 18)
    d = ImageDraw.Draw(im)
    if table:
        places = tablelands(data, w, h, wake, new)
        party = ('Tyr' if new else 'Jann Oasis') if wake else 'Grey Isles'
    else:
        party = 'Draj' if new else "Merchants' Isle"
        visible = 'new_party_has_been_there' if new else 'late_party_has_been_there'
        places = {n: pos for n, pos in (WIDE if wide else DRAJ).items() if data[n][visible]}
        assert set(places) == {n for n in data if data[n][visible]}
    terrain(im, table, places, data, new)
    ornament = Image.new('L', im.size)
    details = ImageDraw.Draw(ornament)
    if table:
        rose(details, w-33, h-48, 14, 68, 140, 17)
        stamp(details, lettering(smallfont.SmallFont(), 'N'), w-33, h-75, 68)
        stamp(details, lettering(font, 'Sea of Silt'), w-73, round(h*.40), 31)
    elif not new:
        skimmer(ornament)
    blocked, lines = labels(places, party)
    assert not any(ornament.getpixel(point) for point in blocked), name
    im.paste(ornament, mask=ornament.point(lambda p: 255 if p else 0))
    clearance = {(i+dx, j+dy) for i, j in blocked for dx in (-1, 1) for dy in (-1, 1)}
    icons = {}
    for n, (x, y, _, _) in places.items():
        if n == 'Grey Isles':
            continue
        tile = miniature(n, data[n]['what'], x, y)
        if tile.keys() & clearance:
            raise ValueError(f'{n} too close to lettering: {tile.keys() & clearance}')
        icons.update(tile)

    if not table:
        silhouettes = {(x+dx, y+dy) for x, y in icons for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        routes = {}
        for group in ('on_foot_hours', 'joined_with_no_set_hours', 'by_silt_skimmer_hours'):
            sea = group.startswith('by_silt')
            for a, b, _ in sheet[group]:
                if a in places and b in places:
                    path = list(road(places[a][:2], places[b][:2], sea, blocked))
                    assert set(path) - silhouettes, (a, b)
                    routes.update(dict.fromkeys(path, 31 if sea else 67))
        if not new:
            dest = (8, h-32)
            routes.update(dict.fromkeys(road(places['Draj'][:2], dest, False, blocked), 67))
            stamp(d, lettering(smallfont.SmallFont(), 'To Raam'), 30, h-44, 67)
        for x, y in routes:
            if (x, y) not in clearance:
                d.rectangle((x-1, y-1, x+1, y+1), 96)
        for xy, ink in routes.items():
            d.point(xy, ink)
    for x, y in icons:
        d.rectangle((x-1, y-1, x+1, y+1), 254)
    for xy, ink in icons.items():
        d.point(xy, ink)
    pointer = Image.new('L', im.size)
    marker(ImageDraw.Draw(pointer), *places[party][:2])
    assert not any(pointer.getpixel(point) for point in blocked), name
    im.paste(pointer, mask=pointer.point(lambda p: 255 if p else 0))
    for args in lines.values():
        stamp(d, *args)
    frame(im, font, sheet['title'], party, wake, table)
    if wake:
        assert all(index in WAKE for _, index in im.getcolors())
    im.putpalette([v for i in range(256) for v in colors[WAKE.get(i, 0) if wake else i]])
    im.convert('RGB').save(output / (name + '.png'))


if __name__ == '__main__':
    source, games, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    book = json.loads(source.read_text())
    for name in ['sl-late', 'sl-new', 'sl-tablelands', 'wake-new', 'wake-late',
                 'sl-late-wide', 'wake-late-wide']:
        draw(name, book, games, out)
