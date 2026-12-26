# tilesheet.py: what the game's page of ground pictures holds now, 20 to a row: the region's TILE numbers, "-" for a
# place with none of them. Rows 0 to 11 are whole; a picture in row 12 is cut off after its first 8 lines, and every
# square with it shows a flat bar (areatiles.py keeps our maps to rows 0 to 11). Shattered Lands in DOSBox only. The page
# fills as the view moves over the map: run mapfast.py first to see every picture of the area in it.
import os, re, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'live.py')
exec(open(__file__).read())
from dsloader import art, gff
PAGE = 0x7E80 * 4  # (segment A7E8h, less A000h, four planes to a byte: DOSBox keeps them side by side)

picture = os.path.join(WORK, 'tilesheet.png')
subprocess.run(['sh', os.path.join(HERE, 'shot.sh'), picture], check=True)
row = Image.open(picture).crop((40, 60, 200, 61)).tobytes()  # (a row of the screen, to find the video memory by)
region = f'RGN{gd.region():02X}.GFF'
folder = os.path.join(REPO, 'obsidian-edition', 'dos')
source = next(p for p in (os.path.join(folder, region), os.path.join(GAME, region)) if os.path.exists(p))
chunks = gff.read_gff(open(source, 'rb').read())
numbers = {}
for (kind, n), chunk in chunks.items():
    if kind == 'TILE':
        numbers.setdefault(bytes(p or 0 for line in art.decode_frame(chunk)[2][:8] for p in line), n)
best = None
with open(f'/proc/{_pid()}/mem', 'rb', 0) as memory:
    for line in open(f'/proc/{_pid()}/maps'):
        span, rest = line.split(' ', 1); low, high = (int(v, 16) for v in span.split('-'))
        if 'rw' not in rest or not 0x40000 <= high - low < 0x20000000:
            continue
        memory.seek(low)
        try:
            data = memory.read(high - low)
        except OSError:
            continue
        for found in re.finditer(re.escape(row), data):
            for screen in (0, 0x10000):  # (the screen shown is the page at A000h or the one at A400h)
                page = found.start() - 60 * 320 - 40 - screen + PAGE
                if page < 0 or page + 320 * 208 > len(data):
                    continue
                places = [[numbers.get(b''.join(data[page + (r*16+y)*320 + c*16:][:16] for y in range(8)), '-')
                           for c in range(20)] for r in range(13)]
                held = sum(p != '-' for line in places for p in line)
                if best is None or held > best[0]:
                    best = held, places
print(source, '-', len({n for k, v in chunks.items() if k[0] == 'RMAP' for n in v} - {0}), 'pictures on the map')
for r, line in enumerate(best[1] if best else []):
    print(f'{r:2}', *(f'{p:>3}' for p in line), '  (cut off)' if r == 12 and any(p != '-' for p in line) else '')
