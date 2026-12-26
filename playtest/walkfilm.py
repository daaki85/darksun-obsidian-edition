"""walkfilm.py: every walk and blow of the foes in a fight that is on, played by hand in the same order each time and filmed, so
that two builds can be set side by side (Dark Sun Recompiled, wide view).
  python3 walkfilm.py [--rav] film OUT.mp4 '{"Cipac": [928, 872], ...}' [COLUMN ROW]
        the first foe of each name put on its spot (its position on the map), the party on COLUMN ROW and beside it, out of the
        way, and nine seconds filmed: out and back to the south and north, out and back to the east and west, then the blows south,
        north, east and west. Start it in the party's turn. Each spot must come out as it went in: the end says so
  python3 walkfilm.py beside OUT.mp4 NAME X Y TITLE=FILM.mp4[+DX] ...
        the 264 by 336 dots of the screen round the figure standing at X, Y on each film, next to each other, at the game's speed and
        then at half. DX: how far that film's view lies to the right of the first one's

Memory edits: quick saves and autosaves off, never save after. A figure takes a step of its animation when its running flag
is off, so each step waits for the one before it: by the clock alone some were lost, and the figure ended elsewhere
(logs/2026-12-26-weapon-bearers.md)."""
import json, os, struct, subprocess, sys, time

import figfilm

SOUTH, NORTH, EAST, WEST = (35, 41), (1, 7), (18, 24), (52, 58)  # (the first step of the walk and of the blow: isles.motion's slots)
WALKS = ((SOUTH, NORTH, NORTH, SOUTH), (EAST, WEST, WEST, EAST))
SECONDS, START, A_WALK, A_BLOW = 9, 1.0, 1.65, .85
BUSY, ACTS, HIDDEN = 0x21, 0x01, 0x08  # (a map thing's flags)
WIDE, HIGH, ABOVE = 264, 336, 232
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def put(g, at, place, x, y):
    """The map thing at AT moved to X, Y, its picture with it."""
    ox, oy = struct.unpack('<HH', g.read(at + place, 4))
    left, top = struct.unpack('<HH', g.read(at + 3, 4))
    g.write(at + place, struct.pack('<HH', x, y))
    g.write(at + 3, struct.pack('<HH', left + x - ox & 0xFFFF, top + y - oy & 0xFFFF))


def film(kind, out, spots, party):
    g, ds, grid = figfilm.attach(kind)
    place = 9 if kind is figfilm.SL else 10
    thing = {c: ds + kind.things + c * kind.size for c in grid.combatants()}
    foes, left = {}, dict(spots)
    for c, creature in sorted(grid.combatants().items()):
        name = grid.creature_name(creature)
        if c < 4 and party:
            put(g, thing[c], place, party[0] + 24 * c, party[1])
        elif c >= 4 and name in left:
            foes[c] = name
            put(g, thing[c], place, *left.pop(name))
    if left:
        sys.exit(f'not in this fight: {", ".join(left)}')
    plays = [(START + A_WALK * n, [side[0] for side in walk]) for n, walk in enumerate(WALKS)]
    plays += [(START + A_WALK * len(WALKS) + A_BLOW * n, [side[1]]) for n, side in enumerate((SOUTH, NORTH, EAST, WEST))]
    camera = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', '30', '-video_size', '1920x1080',
                               '-i', os.environ['DISPLAY'] + '+5,28', '-t', str(SECONDS), '-c:v', 'libx264', '-preset', 'ultrafast',
                               '-crf', '8', '-pix_fmt', 'yuv444p', out])
    began, queue = time.time(), {c: [] for c in foes}
    while camera.poll() is None:
        while plays and time.time() - began >= plays[0][0]:
            _, asked = plays.pop(0)
            for c in queue:
                queue[c] = list(asked)
        for c, asked in queue.items():
            flags = g.read(thing[c], 1)[0]
            if asked and flags != 0xFF and not flags & BUSY:
                g.write(thing[c] + kind.frame + 6, bytes([asked.pop(0)]))
                g.write(thing[c] + kind.frame + 3, b'\0')  # (what is left of the wait of a figure that breathes)
                g.write(thing[c], bytes([flags & ~HIDDEN | ACTS]))
        time.sleep(.002)
    for c, name in foes.items():
        ended = list(struct.unpack('<HH', g.read(thing[c] + place, 4)))
        print(name, 'ended', 'where it began' if ended == list(spots[name]) else f'on {ended}, not {spots[name]}')


def beside(out, name, x, y, films):
    from PIL import Image, ImageDraw, ImageFont
    wide = 1920 // len(films)
    high = (wide - 8) * HIGH // WIDE
    head = Image.new('RGB', (1920, 220 + high + 36 & ~1), (24, 24, 24))
    draw = ImageDraw.Draw(head)
    draw.text((960, 62), name, font=ImageFont.truetype(FONT, 72), fill=(255, 220, 90), anchor='mm')
    asked, cut, laid = [], '', '[0:v]'
    for n, film_ in enumerate(films):
        title, _, path = film_.partition('=')
        path, _, off = path.partition('+')
        draw.text((n * wide + wide // 2, 160), title, font=ImageFont.truetype(FONT, 50), fill=(220, 220, 220), anchor='mm')
        asked += ['-ss', str(START - .2), '-i', path]
        cut += f'[{n + 1}:v]crop={WIDE}:{HIGH}:{x + int(off or 0) - WIDE // 2}:{y - ABOVE},scale={wide - 8}:-2:flags=neighbor[v{n}];'
        laid += f'[v{n}]overlay={n * wide + 4}:220:shortest=1' + (f'[a{n}];[a{n}]' if n < len(films) - 1 else ',')
    head.save(out + '.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', out + '.png', *asked, '-filter_complex',
                    cut + laid + 'split[s][h];[h]setpts=2*PTS,fps=30[h1];[s][h1]concat=n=2:v=1', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
    os.remove(out + '.png')


if __name__ == '__main__':
    asked = [a for a in sys.argv[1:] if a != '--rav']
    if asked[:1] == ['film'] and len(asked) in (3, 5):
        film(figfilm.RAV if '--rav' in sys.argv else figfilm.SL, asked[1], json.loads(asked[2]), [int(n) for n in asked[3:]])
    elif asked[:1] == ['beside'] and len(asked) > 5:
        beside(asked[1], asked[2], int(asked[3]), int(asked[4]), asked[5:])
    else:
        sys.exit(__doc__)
